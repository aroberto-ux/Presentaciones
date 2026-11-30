#!/usr/bin/env python3
"""Instala en ~/.fonts las fuentes que usa la página, para que las capturas y videos hechos FUERA de la
página (Chrome sin interfaz) se vean igual que dentro (la página las carga de Google Fonts).

    python3 herramientas/instalar_fuentes.py            # las que falten
Descarga los paquetes @fontsource desde npm (npm pack) y convierte woff2 → ttf (pip install fonttools brotli).
"""
import glob
import os
import subprocess
import tarfile
import tempfile

FAMILIAS = {'Inter': 'inter', 'Poppins': 'poppins', 'Montserrat': 'montserrat', 'Playfair Display': 'playfair-display',
            'Lora': 'lora', 'Roboto Slab': 'roboto-slab', 'Space Grotesk': 'space-grotesk', 'Caveat': 'caveat'}
PESOS = ('400', '500', '600', '700', '800', '900')


def instaladas():
    return subprocess.run(['fc-list', ':', 'family'], capture_output=True, text=True).stdout.lower()


def main():
    import argparse
    argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter).parse_args()
    from fontTools.ttLib import TTFont
    destino = os.path.expanduser('~/.fonts')
    os.makedirs(destino, exist_ok=True)
    hay = instaladas()
    for fam, pkg in FAMILIAS.items():
        if fam.lower() in hay:
            print(f'✓ {fam}')
            continue
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(['npm', 'pack', f'@fontsource/{pkg}', '--silent'], cwd=tmp, check=True, capture_output=True)
            with tarfile.open(glob.glob(f'{tmp}/*.tgz')[0]) as t:
                try:
                    t.extractall(tmp, filter='data')
                except TypeError:   # Python < 3.11.4
                    t.extractall(tmp)
            n = 0
            for w in sorted(glob.glob(f'{tmp}/package/files/{pkg}-latin-*-normal.woff2')):
                if w.rsplit('-', 2)[-2] not in PESOS:
                    continue
                f = TTFont(w)
                f.flavor = None
                f.save(os.path.join(destino, os.path.basename(w)[:-6] + '.ttf'))
                n += 1
            print(f'+ {fam}: {n} archivos')
    subprocess.run(['fc-cache', '-f'], check=False)


if __name__ == '__main__':
    main()
