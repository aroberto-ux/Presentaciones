#!/usr/bin/env python3
"""Pista de labios de una narración (un dígito 0/1/2 por cuadro) para `anim.labios` del JSON.

    python3 herramientas/labios.py voz.mp3 --fps 12                       # todo el audio
    python3 herramientas/labios.py voz.mp3 --fps 12 --desde 89.3 --segundos 87.3   # la parte 2
    python3 herramientas/labios.py voz.mp3 --json Parte2.json --desde 89.3        # la escribe en el JSON

Con --json se calcula para la duración de esa parte (suma de exp / fps) y se guarda en anim.labios.
Los personajes deben traer tres bocas con data-boca="0|1|2" (ver motores/recortes, boca='auto').
"""
import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun.audio import leer_mono  # noqa: E402
from comun.labios import labios  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('audio')
    ap.add_argument('--fps', type=int, default=12)
    ap.add_argument('--desde', type=float, default=0.0, help='segundo del audio donde empieza esta parte')
    ap.add_argument('--segundos', type=float, help='duración (por defecto, hasta el final o la del --json)')
    ap.add_argument('--json', help='archivo presentaciones-v1 donde guardar la pista')
    a = ap.parse_args()
    x, sr = leer_mono(a.audio)
    if a.json:
        obj = json.load(open(a.json))
        fps = obj.get('anim', {}).get('fps', a.fps)
        cuadros = sum(d.get('exp', obj['anim'].get('exp', 2)) for d in obj['diapositivas'])
    else:
        fps = a.fps
        seg = a.segundos if a.segundos else len(x) / sr - a.desde
        cuadros = int(round(seg * fps))
    pista = labios(x, sr, fps, a.desde, cuadros)
    voz = [m.group() for m in re.finditer(r'[12]+', pista)]
    print(f'{cuadros} cuadros · boca abierta {100 * sum(c != "0" for c in pista) / max(1, len(pista)):.0f} % · {len(voz)} tramos de habla',
          file=sys.stderr)
    if a.json:
        obj['anim']['labios'] = pista
        json.dump(obj, open(a.json, 'w'), ensure_ascii=False, separators=(',', ':'))
        print(f'guardada en {a.json}', file=sys.stderr)
    else:
        print(pista)


if __name__ == '__main__':
    main()
