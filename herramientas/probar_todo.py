#!/usr/bin/env python3
"""Prueba de humo de TODAS las herramientas: regenera los tres ejemplos, compara con las huellas
esperadas (deben salir idénticos byte a byte), los valida con el limpiador real e importa una parte
de cada uno en la página. Córrelo después de cambiar cualquier motor o la biblioteca común.

    python3 herramientas/probar_todo.py            # ~2 min
    python3 herramientas/probar_todo.py --rapido   # sin importar en la página

Si cambias un motor A PROPÓSITO (el resultado debe cambiar), revisa las hojas de contacto y luego
actualiza las huellas con --actualizar.
"""
import argparse
import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

H = Path(__file__).resolve().parent
PY = sys.executable
HUELLAS = H / 'ejemplos' / 'huellas.json'
EJEMPLOS = {
    'eod-unal-recortes': ([PY, str(H / 'ejemplos/eod-unal-recortes/guion.py')], 'ejemplos/eod-unal-recortes/salida/EOD_UNAL_Parte*de4.json'),
    'singapur-collage': ([PY, str(H / 'ejemplos/singapur-collage/guion.py')], 'ejemplos/singapur-collage/salida/Singapur_collage_Parte*.json'),
    'singapur-isometrico': ([PY, str(H / 'iso.py'), 'pagina', str(H / 'ejemplos/singapur-isometrico/escenas.js'),
                             '--titulo', 'Cobro por congestión en Singapur · Parte {p} de {n} (isométrico)',
                             '--salida', str(H / 'ejemplos/singapur-isometrico/salida/Singapur_isometrico')],
                            'ejemplos/singapur-isometrico/salida/Singapur_isometrico_Parte*.json'),
}


def md5(p):
    return hashlib.md5(p.read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--rapido', action='store_true')
    ap.add_argument('--actualizar', action='store_true')
    a = ap.parse_args()
    esperadas = json.loads(HUELLAS.read_text()) if HUELLAS.exists() else {}
    nuevas, ok = {}, True
    for nombre, (cmd, patron) in EJEMPLOS.items():
        t0 = time.time()
        r = subprocess.run(cmd, capture_output=True, text=True, cwd='/tmp')
        if r.returncode:
            print(f'✗ {nombre}: falló\n{r.stderr[-1500:]}')
            ok = False
            continue
        archivos = sorted(H.glob(patron))
        nuevas[nombre] = {f.name: md5(f) for f in archivos}
        iguales = nuevas[nombre] == esperadas.get(nombre)
        ok &= iguales or a.actualizar
        print(f'{"✓" if iguales else "✗"} {nombre}: {len(archivos)} partes en {time.time() - t0:.0f} s'
              + ('' if iguales else ' — DISTINTO de lo esperado (¿cambio a propósito? revisa y usa --actualizar)'))
    todos = [str(f) for n, (_, p) in EJEMPLOS.items() for f in sorted(H.glob(p))]
    r = subprocess.run([PY, str(H / 'validar.py')] + todos, capture_output=True, text=True)
    print(('✓' if r.returncode == 0 else '✗') + ' validar.py: ' + ('todo llega intacto a la página' if r.returncode == 0 else '\n' + r.stdout))
    ok &= r.returncode == 0
    if not a.rapido:
        una = [str(sorted(H.glob(p))[0]) for _, (_, p) in EJEMPLOS.items()]
        r = subprocess.run([PY, str(H / 'importar.py')] + una, capture_output=True, text=True)
        print(('✓' if r.returncode == 0 else '✗') + ' importar.py:\n   ' + r.stdout.strip().replace('\n', '\n   '))
        ok &= r.returncode == 0
    if a.actualizar:
        HUELLAS.write_text(json.dumps(nuevas, indent=1, ensure_ascii=False) + '\n')
        print('huellas actualizadas →', HUELLAS)
    print('\nTODO BIEN' if ok else '\nHAY PROBLEMAS')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
