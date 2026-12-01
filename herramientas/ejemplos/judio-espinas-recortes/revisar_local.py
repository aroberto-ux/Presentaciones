#!/usr/bin/env python3
"""Revisión LOCAL sin navegador (cuando no hay Chrome/Playwright para validar.py ni vista.py).

Hace dos cosas:

1) revisar  — comprobaciones geométricas y del limpiador replicadas en Python puro:
   · cada elemento tiene left/top/width/height al principio del style (lo exige desplazar/vibración)
   · ningún atributo SVG llega a 2000 caracteres (el limpiador los BORRA → pieza invisible)
   · sin ids ni url(#…) en SVG (se rompen en fotogramas ocultos)
   · sin etiquetas/atributos que el limpiador quita (script, foreignObject, on*, javascript:)
   · fuentes dentro de las que carga la página
   · piezas muy fuera del lienzo 1280×720 (probable error de posición)
   · límites de pagina.py (300 diapositivas, bytes por diapositiva, exp, fps)
   · fluidez: px por cuadro entre fotogramas seguidos del mismo id (como velocidad.py)

       python3 revisar_local.py salida/*.json

2) svg      — escribe un SVG por instante con el HTML real dentro de <foreignObject>: se abre en
   cualquier navegador y se ve IGUAL que en la página (para mirar las composiciones a mano).

       python3 revisar_local.py svg salida/Parte1.json --t 0,5,12 --salida hojas/
"""
import argparse
import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from comun import pagina as PAG  # noqa: E402

W, H = 1280, 720
FUENTES_OK = {'inter', 'poppins', 'montserrat', 'playfair display', 'lora', 'roboto slab', 'space grotesk',
              'caveat', 'sans-serif', 'serif', 'monospace', 'system-ui', 'cursive', 'comic sans ms', 'arial',
              'georgia', 'helvetica', 'courier new', 'times new roman', 'verdana', 'trebuchet ms',
              'comic relief', 'chalkboard se'}
TAGS_SVG_OK = {'svg', 'g', 'path', 'circle', 'rect', 'ellipse', 'line', 'polyline', 'polygon', 'text',
               'tspan', 'defs', 'lineargradient', 'radialgradient', 'stop', 'clippath'}
_pos = re.compile(r'^position:absolute;left:(-?[\d.]+)px;top:(-?[\d.]+)px;width:([\d.]+)px;height:([\d.]+)px')
# los elementos de texto no llevan height en el style (el texto se autoajusta): es correcto
_pos_texto = re.compile(r'^position:absolute;left:(-?[\d.]+)px;top:(-?[\d.]+)px;width:([\d.]+)px')


def _style(h):
    m = re.search(r'style="([^"]*)"', h)
    return m.group(1) if m else ''


def _caja(h):
    """(x, y, w, h) del primer style, o None si no empieza como debe. Los textos no llevan height."""
    st = _style(h)
    m = _pos.search(st)
    if m:
        return tuple(float(g) for g in m.groups())
    if 'data-t="texto"' in h:
        mt = _pos_texto.search(st)
        if mt:
            x, y, w = (float(g) for g in mt.groups())
            return (x, y, w, 0.0)   # altura desconocida (texto); no se chequea
    return None


def revisar_archivo(ruta):
    err, aviso = [], []
    obj = json.load(open(ruta))
    if obj.get('formato') != 'presentaciones-v1':
        err.append('falta formato presentaciones-v1')
    diap = obj.get('diapositivas') or []
    anim = obj.get('anim') or {}
    fps = anim.get('fps', 12)
    exp_def = anim.get('exp', 2)
    if fps not in PAG.FPS_VALIDOS:
        err.append(f'fps {fps} no válido')
    if len(diap) > PAG.MAX_DIAPOSITIVAS:
        err.append(f'{len(diap)} diapositivas (> {PAG.MAX_DIAPOSITIVAS})')
    pesos = [len(json.dumps(d, ensure_ascii=False).encode()) for d in diap]
    grandes = [(i + 1, p // 1000) for i, p in enumerate(pesos) if p > PAG.LIMITE_BYTES]
    if grandes:
        err.append(f'diapositivas > {PAG.LIMITE_BYTES // 1000} KB: {grandes[:5]}')
    malos_exp = [i + 1 for i, d in enumerate(diap) if 'exp' in d and not (1 <= d['exp'] <= PAG.EXP_MAX)]
    if malos_exp:
        err.append(f'exp fuera de 1..{PAG.EXP_MAX}: {malos_exp[:8]}')
    cuadros = sum(d.get('exp', exp_def) for d in diap)
    lab = anim.get('labios')
    if lab and len(lab) < cuadros:
        aviso.append(f'pista de labios cubre {len(lab)}/{cuadros} cuadros')
    todo = ''
    sin_pos = []
    svg_largo = []
    fuera = []
    for i, d in enumerate(diap):
        els = d['el'].values() if isinstance(d['el'], dict) else d['el']
        for e in els:
            h = e['h']
            todo += h
            c = _caja(h)
            if c is None:
                sin_pos.append(i + 1)
            else:
                x, y, w, hh = c
                es_texto = 'data-t="texto"' in h
                # fuera del lienzo SOLO en fotogramas de pausa (exp>=4): en movimiento las entradas
                # arrancan fuera a propósito. Y no contamos piezas de entrada muy lejanas.
                quieto = d.get('exp', exp_def) >= 4
                if quieto and not es_texto and (x + w < 0 or x > W or y + hh < 0 or y > H):
                    if -400 < x < W + 400:
                        fuera.append((i + 1, round(x), round(y)))
            for mm in re.finditer(r'\b[a-zA-Z-]+="([^"]{1,})"', h):
                if '<svg' in h and len(mm.group(1)) >= PAG.ATRIBUTO_SVG_MAX + 1:
                    svg_largo.append((i + 1, len(mm.group(1))))
    # limpiador
    bad_tags = sorted({t.lower() for t in re.findall(r'<([a-zA-Z][\w-]*)', todo)
                       if t.lower() in ('script', 'foreignobject', 'iframe')})
    if bad_tags:
        err.append(f'etiquetas prohibidas: {bad_tags}')
    if re.search(r'\son\w+=', todo) or 'javascript:' in todo:
        err.append('hay eventos on* o javascript:')
    if re.search(r'<(?:svg|g|path|rect|circle|ellipse|polygon|text)\b[^>]*\sid=', todo, re.I) or 'url(#' in todo:
        err.append('ids o url(#…) en SVG (se rompen en fotogramas ocultos)')
    if sin_pos:
        err.append(f'elementos sin position/left/top/width/height al inicio del style: diapositivas {sorted(set(sin_pos))[:8]}')
    if svg_largo:
        err.append(f'atributos SVG de 2000+ caracteres (el limpiador los borra): {svg_largo[:5]}')
    if fuera:
        aviso.append(f'piezas que arrancan fuera del lienzo (revisa posición): {fuera[:8]}')
    fuentes = {f.strip().strip(chr(39) + chr(34)).lower() for m in re.findall(r'font-family:([^;"]+)', todo) for f in m.split(',')}
    raras = sorted(f for f in fuentes - FUENTES_OK if f)
    if raras:
        aviso.append(f'fuentes que la página no carga: {raras[:6]}')
    # fluidez (px por cuadro) entre fotogramas seguidos, por id de elemento
    picos = revisar_fluidez(diap, exp_def)
    if picos:
        aviso.append(f'saltos bruscos de posición (px/cuadro altos): {picos[:6]}')
    # texto que probablemente se sale de su ancho (estimación por número de caracteres)
    desb = revisar_texto(diap)
    if desb:
        aviso.append(f'texto que quizá no cabe en su ancho (revisa): {desb[:6]}')
    dur = cuadros / fps
    print(f'{os.path.basename(ruta)}: {len(diap)} fotogramas · {cuadros} cuadros a {fps} fps = {PAG.mmss(dur)} · '
          f'mayor diapositiva {max(pesos, default=0) // 1000} KB · {os.path.getsize(ruta) / 1e6:.2f} MB')
    for e in err:
        print(f'   ✗ {e}')
    for a in aviso:
        print(f'   ⚠ {a}')
    if not err and not aviso:
        print('   ✓ sin problemas detectados en la revisión local')
    return not err


def revisar_fluidez(diap, exp_def, umbral=90):
    """Mayor desplazamiento px/cuadro de un mismo id entre dos fotogramas seguidos (como velocidad.py)."""
    picos = []
    prev = None
    for i, d in enumerate(diap):
        exp = d.get('exp', exp_def)
        els = d['el'] if isinstance(d['el'], dict) else {f'z{z}': e for z, e in enumerate(d['el'])}
        pos = {}
        for k, e in els.items():
            c = _caja(e['h'])
            if c:
                pos[k] = (c[0], c[1])
        if prev is not None and d.get('exp', exp_def) <= 3:  # solo fotogramas de movimiento
            for k, (x, y) in pos.items():
                if k in prev:
                    dx, dy = x - prev[k][0], y - prev[k][1]
                    v = (dx * dx + dy * dy) ** 0.5 / max(1, prevexp)
                    if v > umbral:
                        picos.append((i + 1, round(v)))
        prev, prevexp = pos, exp
    # solo los más altos, sin repetir diapositiva
    vistos = {}
    for d_i, v in picos:
        vistos[d_i] = max(vistos.get(d_i, 0), v)
    return sorted(((v, d_i) for d_i, v in vistos.items()), reverse=True)[:10] and \
        [f'f{d_i}:{v}px' for v, d_i in sorted(((v, d_i) for d_i, v in vistos.items()), reverse=True)[:10]]


def _marco(d, nivel):
    els = sorted(d['el'].values() if isinstance(d['el'], dict) else d['el'], key=lambda e: e.get('z', 0))
    cuerpo = ''
    for e in els:
        h = e['h']
        mb = re.search(r'data-boca="(\d)"', h)
        if mb and mb.group(1) != str(nivel):
            continue
        cuerpo += h
    return cuerpo


def revisar_texto(diap):
    """Estimación: una línea de texto (sin <br>) cuyo ancho estimado supera su width por mucho.
    Ancho ≈ caracteres × font-size × 0.56 (fuente ancha tipo Comic Sans)."""
    malos = {}
    for i, d in enumerate(diap):
        els = d['el'].values() if isinstance(d['el'], dict) else d['el']
        for e in els:
            h = e['h']
            if 'data-t="texto"' not in h:
                continue
            m = re.search(r'style="([^"]*)"', h)
            st = m.group(1) if m else ''
            mw = re.search(r'width:([\d.]+)px', st)
            ms = re.search(r'font-size:([\d.]+)px', st)
            if not mw or not ms:
                continue
            w = float(mw.group(1))
            size = float(ms.group(1))
            mc = re.search(r'>(.*)</div>\s*$', h, re.S)
            inner = re.sub(r'<[^>]+>', '\n', mc.group(1)) if mc else ''
            inner = re.sub(r'&[a-z]+;', 'x', inner)
            lineas = [ln.strip() for ln in inner.split('\n') if ln.strip()]
            peor = max((len(ln) for ln in lineas), default=0)
            ancho_est = peor * size * 0.56
            if ancho_est > w * 1.12:   # 12 % de margen para la estimación
                malos[i + 1] = f'f{i + 1}:"{lineas[0][:22]}"~{ancho_est / w:.1f}×'
    return list(malos.values())


def exportar_svg(ruta, instantes, carpeta):
    """Escribe una HOJA DE CONTACTO en un solo HTML (el HTML real dentro de recuadros a escala).
    Ábrela en un navegador: se ve IGUAL que en la página. También deja un SVG por instante."""
    obj = json.load(open(ruta))
    anim = obj.get('anim', {})
    fps, exp_def, lab = anim.get('fps', 12), anim.get('exp', 2), anim.get('labios', '')
    D = obj['diapositivas']
    inicio, c = [], 0
    for d in D:
        inicio.append(c)
        c += d.get('exp', exp_def)
    total = c
    os.makedirs(carpeta, exist_ok=True)
    celdas = []
    ESC = 0.42
    for t in instantes:
        q = int(t * fps)
        i = max((k for k, s in enumerate(inicio) if s <= q), default=0) if q < total else len(D) - 1
        d = D[i]
        nivel = lab[q] if q < len(lab) else '0'
        cuerpo = _marco(d, nivel)
        notas = re.sub(r'<[^>]+>', '', str(d.get('notas', '')))
        celdas.append(
            f'<figure><div class="m"><div class="diap" style="background:{d.get("bg", "#fff")};'
            f'transform:scale({ESC})">{cuerpo}</div></div>'
            f'<figcaption>{t:.2f}s · fotograma {i + 1}<br><span>{notas[:120]}</span></figcaption></figure>')
    css_pagina = ''
    slide_css = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), 'slide.css')
    if os.path.exists(slide_css):
        css_pagina = open(slide_css).read()
    html_doc = (
        '<!doctype html><meta charset="utf-8">'
        '<title>Hoja de contacto · ' + os.path.basename(ruta) + '</title>'
        '<style>' + css_pagina +
        f'body{{margin:0;padding:10px;background:#efe9df;font:13px system-ui,sans-serif;'
        f'display:grid;grid-template-columns:repeat(3,{int(W * ESC)}px);gap:12px}}'
        f'figure{{margin:0}} .m{{position:relative;overflow:hidden;width:{int(W * ESC)}px;height:{int(H * ESC)}px;'
        f'background:#fff;border:1px solid #cbbfa6}} .m .diap{{position:absolute;left:0;top:0;'
        f'width:{W}px;height:{H}px;transform-origin:0 0}} figcaption{{padding:3px 2px;color:#333}} '
        f'figcaption span{{color:#888;font-size:11px}}</style>'
        '<body>' + ''.join(celdas))
    nombre = os.path.join(carpeta, 'hoja_' + os.path.splitext(os.path.basename(ruta))[0] + '.html')
    open(nombre, 'w').write(html_doc)
    print(f'{len(celdas)} fotogramas → {nombre}  (ábrelo en un navegador)')
    return nombre


def main():
    argv = sys.argv[1:]
    if argv and argv[0] == 'svg':
        ap = argparse.ArgumentParser(prog='revisar_local.py svg')
        ap.add_argument('archivo')
        ap.add_argument('--t', required=True)
        ap.add_argument('--salida', default='hojas/')
        a = ap.parse_args(argv[1:])
        exportar_svg(a.archivo, [float(x) for x in a.t.split(',')], a.salida)
        return
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('archivos', nargs='+')
    a = ap.parse_args(argv)
    rutas = [r for p in a.archivos for r in sorted(glob.glob(p))]
    if not rutas:
        raise SystemExit('No hay archivos. Uso: revisar_local.py salida/*.json | svg archivo --t ...')
    ok = True
    for r in rutas:
        ok &= revisar_archivo(r)
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
