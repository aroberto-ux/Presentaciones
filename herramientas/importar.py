#!/usr/bin/env python3
"""Prueba de verdad: importa JSON en la PÁGINA (local, con Firebase simulado) y, si se pide, exporta el
video con el exportador de la propia página (vibración de recorte y bocas incluidas).

    python3 herramientas/importar.py salida/Mi_video_Parte*de4.json              # importa, cuenta y captura
    python3 herramientas/importar.py salida/Mi_video_Parte1de4.json --mp4 parte1.mp4 [--tam 1920x1080]
    python3 herramientas/importar.py salida/Mi_video_Parte2de4.json --mp4 p2.mp4 --audio voz.mp3 --desde 89.3

- Nada se sube a Firebase: los módulos de Firebase se reemplazan por herramientas/pruebas/mock-*.js.
- --mp4 usa «MP4 cuadro a cuadro (para CapCut)» (WebCodecs; requiere Google Chrome). Con --audio se mezcla
  el tramo del audio que empieza en --desde (el segundo donde empieza esa parte).
- Las capturas quedan junto al --mp4 o en /tmp (importar_<parte>.png).
"""
import argparse
import glob
import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun.entorno import contexto_pagina, lanzar, servidor  # noqa: E402


def cerrar_modales(pg):
    for _ in range(3):
        if pg.locator('.modal-fondo').count():
            pg.keyboard.press('Escape')
            pg.wait_for_timeout(400)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('archivos', nargs='+')
    ap.add_argument('--mp4', help='exportar el video (solo con un archivo)')
    ap.add_argument('--tam', default='1920x1080', choices=['1920x1080', '1280x720', '854x480'])
    ap.add_argument('--audio')
    ap.add_argument('--desde', type=float, default=0.0)
    ap.add_argument('--capturas', default='/tmp')
    a = ap.parse_args()
    rutas = [r for p in a.archivos for r in sorted(glob.glob(p))]
    if a.mp4 and len(rutas) != 1:
        raise SystemExit('--mp4 va con un solo archivo (una parte).')
    from playwright.sync_api import sync_playwright
    ok = True
    with servidor() as base, sync_playwright() as p:
        nav = lanzar(p)
        ctx = contexto_pagina(nav, base)
        for ruta in rutas:
            pg = ctx.new_page()
            errores = []
            pg.on('pageerror', lambda e: errores.append(str(e)))
            pg.on('console', lambda m: m.type == 'error' and 'Failed to load resource' not in m.text and errores.append(m.text))
            pg.goto(base + '/index.html#presentaciones')
            pg.wait_for_timeout(1200)
            t0 = time.time()
            pg.set_input_files('#input-importar', os.path.abspath(ruta))
            pg.wait_for_function("location.hash.split('/').length > 2", timeout=180000)
            pg.wait_for_timeout(2500)
            cerrar_modales(pg)
            n = pg.locator('.sm-item').count()
            cont = pg.locator('.sm-contador').first.inner_text() if pg.locator('.sm-contador').count() else ''
            nombre = os.path.splitext(os.path.basename(ruta))[0]
            cap = os.path.join(os.path.dirname(a.mp4) if a.mp4 else a.capturas, f'importar_{nombre}.png')
            pg.screenshot(path=cap)
            print(f'{os.path.basename(ruta)}: importado en {time.time() - t0:.0f} s · {n} fotogramas en la línea de tiempo · {cont} · captura {cap}')
            if errores:
                ok = False
                print('   ✗ errores en la página:', errores[:3])
            if a.mp4:
                pg.locator('button:visible', has_text='Exportar').last.click()
                pg.wait_for_timeout(500)
                pg.get_by_text('Video MP4 (para CapCut) o WebM…').click()
                pg.wait_for_timeout(800)
                pg.locator('select[aria-label="Formato"]').select_option('mp4x')
                pg.locator('select[aria-label="Tamaño"]').select_option(a.tam)
                t1 = time.time()
                with pg.expect_download(timeout=3600_000) as dl:
                    pg.locator('.modal-acciones .btn', has_text='Exportar').click()
                mudo = a.mp4 + '.mudo.mp4' if a.audio else a.mp4
                dl.value.save_as(mudo)
                print(f'   video exportado por la página en {time.time() - t1:.0f} s')
                if a.audio:
                    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', mudo, '-ss', str(a.desde), '-i', a.audio, '-map', '0:v', '-map', '1:a',
                                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', a.mp4], check=True)
                    os.remove(mudo)
                print(f'   → {a.mp4}')
            pg.close()
        nav.close()
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
