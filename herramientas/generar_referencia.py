#!/usr/bin/env python3
"""Regenera herramientas/REFERENCIA.md: firma y primera línea de documentación de cada función de los
motores y de la biblioteca común, sacadas del código (así nunca queda desactualizada).

    python3 herramientas/generar_referencia.py
"""
import ast
import re
from pathlib import Path

H = Path(__file__).resolve().parent
PY = ['comun/pagina.py', 'comun/golpes.py', 'comun/labios.py', 'comun/audio.py', 'comun/entorno.py',
      'motores/recortes/piezas.py', 'motores/recortes/recortes.py', 'motores/collage/collage.py']
JS = ['motores/isometrico/motor.js', 'motores/isometrico/piezas.js', 'motores/isometrico/escenario.js']
CLI = ['transcribir.py', 'labios.py', 'guion_voz.py', 'musica.py', 'iso.py', 'vista.py', 'velocidad.py', 'validar.py',
       'importar.py', 'instalar_fuentes.py', 'generar_referencia.py']


def doc_py(ruta):
    src = (H / ruta).read_text()
    lineas = src.split('\n')
    arbol = ast.parse(src)
    out = []
    cab = ast.get_docstring(arbol) or next((l.lstrip('# ').strip() for l in lineas[:4] if l.startswith('#')), '')
    out.append(f'### `{ruta}`\n\n{cab.splitlines()[0] if cab else ""}\n')
    for n in arbol.body:
        if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and not n.name.startswith('_'):
            if isinstance(n, ast.FunctionDef):
                firma = f'{n.name}({ast.unparse(n.args)})'
            else:
                firma = f'class {n.name}'
            d = ast.get_docstring(n) or ''
            if not d:   # comentario en la línea anterior o al final de la línea de la firma
                prev = lineas[n.lineno - 2].strip() if n.lineno > 1 else ''
                m_fin = re.search(r'\)\s*(?:->[^:]+)?:\s*#\s*(.*)$', lineas[n.lineno - 1])
                fin = m_fin.group(1).strip() if m_fin else ''
                d = fin or (prev.lstrip('# ') if prev.startswith('#') and not prev.startswith('# ─') and not prev.startswith('# ═') else '')
            out.append(f'- `{firma}`' + (f' — {d.splitlines()[0]}' if d else ''))
            if isinstance(n, ast.ClassDef):
                for m in n.body:
                    if isinstance(m, ast.FunctionDef) and not m.name.startswith('_'):
                        md = ast.get_docstring(m) or ''
                        out.append(f'  - `.{m.name}({ast.unparse(m.args).replace("self, ", "").replace("self", "")})`'
                                   + (f' — {md.splitlines()[0]}' if md else ''))
        elif isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name) and n.targets[0].id.isupper() \
                and not n.targets[0].id.startswith('_'):
            v = ast.unparse(n.value)
            if len(v) <= 90:
                out.append(f'- `{n.targets[0].id} = {v}`')
    return '\n'.join(out) + '\n'


FIRMA_JS = re.compile(r'^(?:function\s+(\w+)\s*\(([^)]*)\)|  (\w+)\(([^)]*)\)\s*\{|(?:const|var)\s+(\w+)\s*=\s*\(([^)]*)\)\s*=>|var\s+(\w+)\s*=\s*function\s*\(([^)]*)\))')


def doc_js(ruta):
    lineas = (H / ruta).read_text().split('\n')
    cab = next((l.lstrip('/ ').strip() for l in lineas[:3] if l.startswith('//')), '')
    out = [f'### `{ruta}`\n\n{cab}\n']
    for i, l in enumerate(lineas):
        m = FIRMA_JS.match(l)
        if not m:
            continue
        g = m.groups()
        nombre, args = next((g[k], g[k + 1]) for k in range(0, 8, 2) if g[k])
        if nombre.startswith('_') or nombre in ('constructor', 'if', 'for', 'while', 'switch'):
            continue
        metodo = l.startswith('  ')
        com = l.split('//', 1)[1].strip() if '//' in l else ''
        if not com and i and lineas[i - 1].strip().startswith(('//', '/**')):
            com = lineas[i - 1].strip().lstrip('/* ').rstrip('*/ ').strip()
        if '──' in com:
            com = ''
        out.append(f'{"  " if metodo else ""}- `{"L." if metodo else ""}{nombre}({args})`' + (f' — {com}' if com else ''))
    return '\n'.join(out) + '\n'


def doc_cli(ruta):
    src = (H / ruta).read_text()
    d = ast.get_docstring(ast.parse(src)) or next((l.lstrip('# ').strip() for l in src.split('\n')[1:4] if l.startswith('# ')), '')
    return f'- `herramientas/{ruta}` — {d.splitlines()[0] if d else ""}'


def main():
    partes = ['# Referencia de funciones (generada)\n',
              '> Generada por `python3 herramientas/generar_referencia.py` a partir del código. No la edites a mano:',
              '> cambia la documentación en el código y vuelve a generarla. La guía de uso está en GUIA-IA.md.\n',
              '## Herramientas de línea de comandos\n', '\n'.join(doc_cli(c) for c in CLI), '\nCada una acepta `--help`.\n',
              '## Biblioteca común y motores en Python\n'] + [doc_py(p) for p in PY] + \
             ['## Motor isométrico (JavaScript, se ejecuta en Chrome)\n'] + [doc_js(j) for j in JS]
    (H / 'REFERENCIA.md').write_text('\n'.join(partes))
    print('REFERENCIA.md:', sum(len(p.splitlines()) for p in partes), 'líneas')


if __name__ == '__main__':
    main()
