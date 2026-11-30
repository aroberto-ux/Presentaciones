#!/usr/bin/env python3
"""Motor isométrico 3D (ciudad flotante): fotos de prueba, video MP4 y versión para la página.

    python3 herramientas/iso.py fotos  ESCENAS.js --t 5,70,120,190 [--salida hoja.png] [--cols 4]
    python3 herramientas/iso.py video  ESCENAS.js --audio voz.mp3 --salida video.mp4 [--fps 24] [--desde 60 --hasta 75]
    python3 herramientas/iso.py pagina ESCENAS.js --titulo "Mi video · Parte {p} de {n}" --salida salida/Mi_video

- fotos: hoja de contacto con el instante de cada foto: revisa SIEMPRE así antes de renderizar todo.
- video: 1920×1080, cuadro a cuadro con WebCodecs (H.264) en Chrome sin interfaz; con --audio lo mezcla
  con ffmpeg. ~100 s de cómputo por 6 min de video.
- pagina: JSON «presentaciones-v1» en partes de ≤ 290 fotogramas. Cada fotograma es un SVG (sin ids) sobre
  un div con el fondo en CSS; el ambiente queda quieto, el movimiento va «en dos» (--muestras 6 a 12 fps)
  y los fotogramas idénticos seguidos se unen (exp más largo).
ESCENAS.js: ver motores/isometrico/escenario.js y el ejemplo ejemplos/singapur-isometrico/escenas.js.
"""
import argparse
import base64
import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import pagina as PAG  # noqa: E402
from comun.entorno import HERRAMIENTAS, RAIZ, lanzar, servidor  # noqa: E402

LIENZO = '/herramientas/motores/isometrico/lienzo.html'


def url_escenas(ruta):
    """Ruta servible (desde la raíz del repo) del archivo de escenas; si está fuera del repo se copia a .tmp/."""
    p = Path(ruta).resolve()
    try:
        return '/' + p.relative_to(RAIZ).as_posix()
    except ValueError:
        tmp = HERRAMIENTAS / '.tmp'
        tmp.mkdir(exist_ok=True)
        dest = tmp / f'escenas-{hashlib.md5(str(p).encode()).hexdigest()[:8]}.js'
        shutil.copy(p, dest)
        return '/' + dest.relative_to(RAIZ).as_posix()


def abrir(p, base, escenas, errores):
    nav = lanzar(p)
    pg = nav.new_page(viewport={'width': 1920, 'height': 1080})
    pg.on('pageerror', lambda e: errores.append(str(e)))
    pg.on('console', lambda m: m.type == 'error' and 'Failed to load resource' not in m.text and errores.append(m.text))
    pg.goto(f'{base}{LIENZO}?escenas={url_escenas(escenas)}')
    pg.evaluate('window.listo')
    if errores:
        raise SystemExit('Error en las escenas: ' + ' | '.join(errores[:3]))
    return nav, pg


def fotos(a):
    from PIL import Image, ImageDraw
    from playwright.sync_api import sync_playwright
    ts = [float(x) for x in a.t.split(',')]
    errores = []
    with tempfile.TemporaryDirectory() as tmp, servidor() as base, sync_playwright() as p:
        nav, pg = abrir(p, base, a.escenas, errores)
        rutas = []
        for i, t in enumerate(ts):
            pg.evaluate(f'pintarEn({t})')
            rutas.append(f'{tmp}/{i:03d}.png')
            pg.locator('#c').screenshot(path=rutas[-1])
        nav.close()
        w, h = 480, 270
        cols = min(a.cols, len(ts))
        hoja = Image.new('RGB', (w * cols, (h + 16) * ((len(ts) + cols - 1) // cols)), 'white')
        d = ImageDraw.Draw(hoja)
        for i, r in enumerate(rutas):
            x, y = (i % cols) * w, (i // cols) * (h + 16)
            hoja.paste(Image.open(r).resize((w, h)), (x, y + 16))
            d.text((x + 4, y + 2), f'{ts[i]} s', fill='black')
        hoja.save(a.salida)
    print(f'{len(ts)} fotos → {a.salida}' + (f' · errores: {errores[:3]}' if errores else ''))


def video(a):
    from playwright.sync_api import sync_playwright
    errores = []
    with servidor() as base, sync_playwright() as p:
        nav, pg = abrir(p, base, a.escenas, errores)
        pg.wait_for_function('window.codificadorListo === true')
        r = pg.evaluate(f'iniciar({a.fps}, {int(a.bitrate)})')
        if r != 'ok':
            raise SystemExit(r)
        dur = pg.evaluate('DUR')
        desde = a.desde or 0.0
        hasta = a.hasta if a.hasta is not None else dur
        N = int(round((hasta - desde) * a.fps))
        t0 = time.time()
        for i in range(0, N, 480):
            r = pg.evaluate(f'tanda({i}, {min(N, i + 480)}, {desde})')
            print(f'\r{min(N, i + 480)}/{N} cuadros · {time.time() - t0:.0f} s {r if r != "ok" else ""}', end='', flush=True)
        total = pg.evaluate('terminar()')
        mudo = a.salida if not a.audio else a.salida + '.mudo.mp4'
        with open(mudo, 'wb') as f:
            for i in range(0, total, 8 << 20):
                f.write(base64.b64decode(pg.evaluate(f'trozo({i}, {min(total, i + (8 << 20))})')))
        nav.close()
    print()
    if a.audio:
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', mudo, '-ss', str(desde), '-i', a.audio, '-map', '0:v', '-map', '1:a',
                        '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', a.salida], check=True)
        os.remove(mudo)
    print(f'{N} cuadros a {a.fps} fps ({N / a.fps:.1f} s) → {a.salida}')


def pagina(a):
    from playwright.sync_api import sync_playwright
    errores = []
    with servidor() as base, sync_playwright() as p:
        nav, pg = abrir(p, base, a.escenas, errores)
        dur = a.duracion or pg.evaluate('DUR')
        r = pg.evaluate('([m, d]) => simple(m, d)', [a.muestras, dur])
        nav.close()
    paso = a.fps // a.muestras
    assert paso * a.muestras == a.fps, '--fps debe ser múltiplo de --muestras'
    FR = r['fotos']
    for f in FR:
        f['exp'] = f['n'] * paso
    largo = max((len(m) for f in FR for m in re.findall(r'="([^"]*)"', f['svg'])), default=0)
    if largo > PAG.ATRIBUTO_SVG_MAX:
        raise SystemExit(f'Un atributo SVG mide {largo} caracteres: la página lo borraría (máx. {PAG.ATRIBUTO_SVG_MAX}).')
    FR2 = []
    for f in FR:                       # una pausa más larga que EXP_MAX se parte en fotogramas iguales
        e = f['exp']
        while e > PAG.EXP_MAX:
            FR2.append(dict(f, exp=PAG.EXP_MAX))
            e -= PAG.EXP_MAX
        FR2.append(dict(f, exp=e))
    FR = FR2
    partes = PAG.partes_por_escena(FR, clave='esc')
    fondo = f'<div data-t="forma" style="position:absolute;left:0px;top:0px;width:1280px;height:720px;{r["fondoCss"]}"></div>'
    titulo = a.titulo if '{p}' in a.titulo else a.titulo + ' · Parte {p} de {n}'
    k, t0 = [0], 0.0
    for i, frs in enumerate(partes, 1):
        diaps = []
        for j, f in enumerate(frs):
            svg = ('<div data-t="forma" style="position:absolute;left:0px;top:0px;width:1280px;height:720px">'
                   '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 720" width="1280" height="720">' + f['svg'] + '</svg></div>')
            diaps.append(PAG.diapositiva([fondo, svg], f['exp'], f'Parte {i} · fotograma {j + 1} · {PAG.mmss(f["t"])}', r['fondoBg'], k))
        obj = PAG.presentacion(titulo.format(p=i, n=len(partes)), diaps, PAG.anim(fps=a.fps, exp=paso, bucle=False, vib=0))
        ruta = f'{a.salida}_Parte{i}de{len(partes)}.json'
        tam = PAG.guardar(obj, ruta)
        d = PAG.duracion(diaps, a.fps)
        print(f'Parte {i}: {len(frs)} fotogramas · empieza {t0:6.1f} s · dura {d:5.1f} s · {tam / 1e6:.2f} MB → {ruta}')
        t0 += d
    print(f'total {t0:.2f} s · {len(FR)} fotogramas únicos')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    f = sub.add_parser('fotos')
    f.add_argument('escenas')
    f.add_argument('--t', required=True, help='instantes en segundos, separados por comas')
    f.add_argument('--salida', default='hoja_iso.png')
    f.add_argument('--cols', type=int, default=4)
    v = sub.add_parser('video')
    v.add_argument('escenas')
    v.add_argument('--salida', default='video_iso.mp4')
    v.add_argument('--audio')
    v.add_argument('--fps', type=int, default=24)
    v.add_argument('--bitrate', type=float, default=9e6)
    v.add_argument('--desde', type=float)
    v.add_argument('--hasta', type=float)
    g = sub.add_parser('pagina')
    g.add_argument('escenas')
    g.add_argument('--titulo', required=True)
    g.add_argument('--salida', required=True, help='prefijo: se agrega _Parte{p}de{n}.json')
    g.add_argument('--fps', type=int, default=12)
    g.add_argument('--muestras', type=int, default=6, help='dibujos por segundo (6 = «en dos» a 12 fps)')
    g.add_argument('--duracion', type=float, help='por defecto, DUR del archivo de escenas')
    a = ap.parse_args()
    {'fotos': fotos, 'video': video, 'pagina': pagina}[a.cmd](a)


if __name__ == '__main__':
    main()
