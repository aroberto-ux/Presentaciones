#!/usr/bin/env python3
"""Valida archivos «presentaciones-v1» con el LIMPIADOR REAL de la página antes de entregarlos.

    python3 herramientas/validar.py salida/*.json

Carga slides.js en Chrome sin interfaz y pasa cada elemento por `limpiarHtmlElemento` (lo mismo que hace
«Importar»). Compara el antes y el después y avisa de todo lo que la página borraría en silencio:
etiquetas, atributos (p. ej. un `d`/`points` de 2000+ caracteres), declaraciones CSS. Además revisa los
límites (300 diapositivas por archivo, ~950 KB por diapositiva, exp 1–600, fps válidos), que la pista de
labios cubra todos los cuadros y los ids de SVG (se rompen en fotogramas ocultos).
Sale con código 1 si hay errores.
"""
import argparse
import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import pagina as PAG  # noqa: E402
from comun.entorno import lanzar, servidor  # noqa: E402

FUENTES_PAGINA = {'inter', 'poppins', 'montserrat', 'playfair display', 'lora', 'roboto slab', 'space grotesk', 'caveat',
                  'sans-serif', 'serif', 'monospace', 'system-ui', 'cursive', 'comic sans ms', 'arial', 'georgia',
                  'helvetica', 'courier new', 'times new roman', 'verdana', 'trebuchet ms', 'comic relief', 'chalkboard se'}

COMPARAR = r"""
async ([diapos]) => {
  const S = await import('/slides.js');
  const firma = (html) => {
    const t = document.createElement('template'); t.innerHTML = html;
    const cuenta = new Map(); const sumar = (k) => cuenta.set(k, (cuenta.get(k) || 0) + 1);
    const ver = (n) => {
      if (n.nodeType !== 1) return;
      const tag = n.localName; sumar('<' + tag + '>');
      for (const a of n.attributes) {
        if (a.name === 'style') a.value.split(';').map((d) => d.trim()).filter(Boolean).forEach((d) => sumar(tag + ' style ' + d.split(':')[0].trim()));
        else sumar(tag + ' @' + a.name);
      }
      for (const h of n.childNodes) ver(h);
    };
    for (const h of t.content.childNodes) ver(h);
    return cuenta;
  };
  const perdidas = new Map(); const ejemplos = {}; let nulos = 0;
  diapos.forEach((els, i) => els.forEach((h) => {
    const limpio = S.limpiarHtmlElemento(h);
    if (!limpio) { nulos++; return; }
    const a = firma(h), b = firma(limpio);
    for (const [k, v] of a) {
      const falta = v - (b.get(k) || 0);
      if (falta > 0) { perdidas.set(k, (perdidas.get(k) || 0) + falta); ejemplos[k] = ejemplos[k] || 'diapositiva ' + (i + 1); }
    }
  }));
  return { perdidas: [...perdidas], ejemplos, nulos };
}
"""


def revisar(ruta, pg, salida):
    err, aviso = [], []
    obj = json.load(open(ruta))
    if obj.get('formato') != 'presentaciones-v1':
        aviso.append('falta "formato": "presentaciones-v1"')
    diap = obj.get('diapositivas') or []
    anim = obj.get('anim') or {}
    fps = anim.get('fps', 12)
    if anim and fps not in PAG.FPS_VALIDOS:
        err.append(f'fps {fps} no es válido (la página usa {PAG.FPS_VALIDOS}); lo cambiaría a 12')
    if len(diap) > PAG.MAX_DIAPOSITIVAS:
        err.append(f'{len(diap)} diapositivas: la página solo importa las primeras {PAG.MAX_DIAPOSITIVAS} (parte el archivo)')
    exp_def = anim.get('exp', 2)
    malos = [i + 1 for i, d in enumerate(diap) if 'exp' in d and not (isinstance(d['exp'], int) and 1 <= d['exp'] <= PAG.EXP_MAX)]
    if malos:
        err.append(f'exp fuera de 1..{PAG.EXP_MAX} en diapositivas {malos[:8]}')
    pesos = [len(json.dumps(d, ensure_ascii=False).encode()) for d in diap]
    grandes = [(i + 1, p) for i, p in enumerate(pesos) if p > PAG.LIMITE_BYTES]
    if grandes:
        err.append(f'diapositivas de más de {PAG.LIMITE_BYTES // 1000} KB (Firestore no las guarda): {grandes[:5]}')
    cuadros = sum(d.get('exp', exp_def) for d in diap)
    lab = anim.get('labios')
    htmls = [[e['h'] for e in (d['el'] if isinstance(d['el'], list) else d['el'].values())] for d in diap]
    todo = ''.join(h for hs in htmls for h in hs)
    if lab:
        if not re.fullmatch(r'[012]{1,40000}', lab):
            err.append('anim.labios debe ser solo 0/1/2 (máx. 40 000)')
        elif len(lab) < cuadros:
            aviso.append(f'la pista de labios cubre {len(lab)} de {cuadros} cuadros')
        if 'data-boca=' not in todo:
            aviso.append('hay pista de labios pero ningún elemento con data-boca')
    if re.search(r'<(?:svg|g|path|rect|circle|ellipse|line|polyline|polygon|text|lineargradient|radialgradient|clippath)\b[^>]*\sid="',
                 todo, re.I) or 'url(#' in todo:
        aviso.append('hay ids o url(#…) en SVG: en fotogramas ocultos las referencias se rompen; usa colores planos o CSS')
    fuentes = {f.strip().strip('\'"').lower() for m in re.findall(r'font-family:([^;"]+)', todo) for f in m.split(',')}
    raras = sorted(f for f in fuentes - FUENTES_PAGINA if f)
    if raras:
        aviso.append(f'fuentes que la página no carga (se verán con otra): {raras[:6]}')
    r = pg.evaluate(COMPARAR, [htmls])
    if r['nulos']:
        err.append(f'{r["nulos"]} elementos quedarían vacíos tras limpiar (no son HTML permitido)')
    for k, v in sorted(r['perdidas'], key=lambda x: -x[1]):
        err.append(f'la página borraría {k} ×{v} (p. ej. {r["ejemplos"][k]})')
    dur = cuadros / fps
    salida.append(f'{os.path.basename(ruta)}: {len(diap)} fotogramas · {cuadros} cuadros a {fps} fps = {PAG.mmss(dur)} · '
                  f'mayor diapositiva {max(pesos, default=0) / 1000:.0f} KB · {os.path.getsize(ruta) / 1e6:.2f} MB')
    salida += [f'   ✗ {e}' for e in err] + [f'   ⚠ {a}' for a in aviso]
    if not err and not aviso:
        salida.append('   ✓ todo lo que contiene llega intacto a la página')
    return not err


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('archivos', nargs='+')
    a = ap.parse_args()
    rutas = [r for p in a.archivos for r in sorted(glob.glob(p))]
    if not rutas:
        raise SystemExit('No hay archivos.')
    from playwright.sync_api import sync_playwright
    ok = True
    with servidor() as base, sync_playwright() as p:
        nav = lanzar(p)
        pg = nav.new_page()
        pg.goto(base + '/herramientas/pruebas/vacia.html')
        for ruta in rutas:
            salida = []
            ok &= revisar(ruta, pg, salida)
            print('\n'.join(salida))
        nav.close()
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
