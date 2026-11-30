#!/usr/bin/env python3
"""Fluidez: cuánto se desplaza cada pieza entre fotogramas seguidos (px por cuadro).

    python3 herramientas/velocidad.py "salida/Mi_video_Parte*de4.json" [--top 25]

Empareja las piezas iguales (mismo HTML salvo posición/giro) de un fotograma al siguiente y divide el
salto por la exposición del primero. Con stop motion a 12 fps, por encima de ~45 px por cuadro el ojo
ve un salto: baja la velocidad tope o agrega fotogramas intermedios en esos puntos (lista al final).
Útil para piezas HTML (recortes, collage); en el motor isométrico el movimiento ya es continuo.
"""
import argparse
import glob
import json
import re
import statistics
from collections import defaultdict

POS = re.compile(r'left:([-\d.]+)px;top:([-\d.]+)px;width:([-\d.]+)px;height:([-\d.]+)px')


def piezas(diap):
    out = defaultdict(list)
    for v in (diap['el'].values() if isinstance(diap['el'], dict) else diap['el']):
        h = v['h']
        m = POS.search(h)
        if not m:
            continue
        x, y, w, hh = map(float, m.groups())
        clave = re.sub(r'rotate\([-\d.]+deg\)|transform:[^;"]*', '', POS.sub('', h))
        out[(clave, round(w), round(hh))].append((x, y))
    return out


def salto(a, b):
    m = 0
    for k, pa in a.items():
        pb = b.get(k)
        if not pb or len(pa) != len(pb):
            continue
        for (x1, y1) in pa:
            m = max(m, min(((x1 - x2) ** 2 + (y1 - y2) ** 2) ** 0.5 for x2, y2 in pb))
    return m


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('partes')
    ap.add_argument('--top', type=int, default=25)
    a = ap.parse_args()
    res = []
    for p, ruta in enumerate(sorted(glob.glob(a.partes)), 1):
        obj = json.load(open(ruta))
        d = obj['diapositivas']
        exp_def = obj.get('anim', {}).get('exp', 2)
        P = [piezas(x) for x in d]
        for i in range(1, len(d)):
            v = salto(P[i - 1], P[i]) / d[i - 1].get('exp', exp_def)
            res.append((v, p, i + 1, d[i - 1].get('exp', exp_def), d[i]['notas'][:60]))
    res.sort(reverse=True)
    vs = [r[0] for r in res if r[0] > 1]
    if not vs:
        print('sin movimiento medible')
        return
    print(f'fotogramas con movimiento: {len(vs)} · mediana {statistics.median(vs):.0f} px/cuadro · p90 {sorted(vs)[int(len(vs) * .9)]:.0f}')
    for r in res[:a.top]:
        print(f'{r[0]:6.0f} px/cuadro  parte {r[1]} fotograma {r[2]} (exp previo {r[3]})  {r[4]}')


if __name__ == '__main__':
    main()
