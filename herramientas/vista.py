#!/usr/bin/env python3
"""Hoja de contacto de un archivo «presentaciones-v1»: para MIRAR los fotogramas antes de entregar.

    python3 herramientas/vista.py salida/Parte1.json --t 0,5,12.5,30 [--salida hoja.png]   # instantes (s)
    python3 herramientas/vista.py salida/Parte1.json --f 1,20,40                            # fotogramas
    python3 herramientas/vista.py salida/Parte1.json --cada 4                               # uno cada 4 s

Pinta cada fotograma con slide.css de la página (igual que el editor; sin vibración) y, si el archivo trae
pista de labios, con la boca que toca en ese cuadro. Debajo de cada miniatura: instante y número.
"""
import argparse
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun.entorno import RAIZ, lanzar  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('archivo')
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument('--t', help='instantes en segundos, separados por comas')
    g.add_argument('--f', help='números de fotograma (desde 1), separados por comas')
    g.add_argument('--cada', type=float, help='un fotograma cada N segundos')
    ap.add_argument('--salida', default='hoja.png')
    ap.add_argument('--cols', type=int, default=4)
    ap.add_argument('--ancho', type=int, default=480, help='ancho de cada miniatura')
    a = ap.parse_args()
    obj = json.load(open(a.archivo))
    anim = obj.get('anim', {})
    fps, exp_def, lab = anim.get('fps', 12), anim.get('exp', 2), anim.get('labios', '')
    D = obj['diapositivas']
    inicio, c = [], 0
    for d in D:
        inicio.append(c)
        c += d.get('exp', exp_def)
    total = c

    def en(t):
        q = int(t * fps)
        i = max(k for k, s in enumerate(inicio) if s <= q) if q < total else len(D) - 1
        return i, q

    if a.t:
        sel = [en(float(x)) for x in a.t.split(',')]
    elif a.f:
        sel = [(int(x) - 1, inicio[int(x) - 1]) for x in a.f.split(',')]
    else:
        sel = [en(k * a.cada) for k in range(int(total / fps // a.cada) + 1)]
    css = (RAIZ / 'slide.css').read_text()
    esc = a.ancho / 1280
    celdas = []
    for i, q in sel:
        d = D[i]
        els = sorted(d['el'].values() if isinstance(d['el'], dict) else d['el'], key=lambda e: e.get('z', 0))
        nivel = lab[q] if q < len(lab) else '0'
        celdas.append(f'<figure><div class="m" style="width:{a.ancho}px;height:{720 * esc:.0f}px"><div class="diap" data-nivel="{nivel}" '
                      f'style="background:{d.get("bg", "#fff")};transform:scale({esc})">{"".join(e["h"] for e in els)}</div></div>'
                      f'<figcaption>{q / fps:.2f} s · fotograma {i + 1}</figcaption></figure>')
    html = (f'<!doctype html><meta charset="utf-8"><style>{css} body{{margin:0;padding:6px;background:#fff;display:grid;'
            f'grid-template-columns:repeat({a.cols},{a.ancho}px);gap:6px;font:12px sans-serif}} figure{{margin:0}} '
            f'.m{{position:relative;overflow:hidden}} .m .diap{{position:absolute;left:0;top:0}}</style>{"".join(celdas)}')
    from playwright.sync_api import sync_playwright
    with tempfile.NamedTemporaryFile('w', suffix='.html', delete=False) as f:
        f.write(html)
    with sync_playwright() as p:
        nav = lanzar(p)
        pg = nav.new_page(viewport={'width': a.cols * (a.ancho + 6) + 12, 'height': 100})
        pg.goto('file://' + f.name)
        pg.wait_for_timeout(400)
        pg.screenshot(path=a.salida, full_page=True)
        nav.close()
    os.unlink(f.name)
    print(f'{len(sel)} fotogramas → {a.salida}')


if __name__ == '__main__':
    main()
