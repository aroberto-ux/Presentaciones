"""Formato de archivo que importa la página («presentaciones-v1») y límites que impone.

Un archivo es una presentación; en stop motion cada diapositiva es un FOTOGRAMA:

    {"formato": "presentaciones-v1", "titulo": "…", "tema": "claro",
     "anim": {"fps": 12, "exp": 2, "bucle": false, "vib": 0, "labios": "0120…"},
     "diapositivas": [{"bg": "#fff", "notas": "…", "exp": 3, "el": {"e00001": {"z": 1, "h": "<div …>"}}}]}

- `exp` = cuadros que dura el fotograma (a `fps`). 1..600.
- `el` = elementos; `z` es el orden de capas, `h` el HTML de UN elemento raíz (div con data-t).
- `vib` = vibración de recorte al reproducir (0 nada … 3 fuerte). `labios` = un dígito por cuadro (ver labios.py).
- La página corta en 300 diapositivas por archivo; dejamos margen (290) y repartimos en partes.
Los valores salen de slides.js / sanitize.js; si cambian allí, cámbialos aquí.
"""
import itertools
import json
import os

ANCHO, ALTO = 1280, 720                      # el lienzo de la página, en px
FPS_VALIDOS = (4, 6, 8, 10, 12, 15, 24, 25, 30)
EXP_MAX = 600                                # cuadros por fotograma
MAX_DIAPOSITIVAS = 300                       # por archivo importado (lo demás se descarta)
PARTE_MAX = 290                              # lo que usamos por parte, con margen
LIMITE_BYTES = 950_000                       # por diapositiva (documento de Firestore ≈ 1 MiB)
ATRIBUTO_SVG_MAX = 1999                      # el limpiador BORRA atributos SVG de 2000+ caracteres
TIPOS = ('texto', 'forma', 'img', 'html', 'formula', 'linea', 'tabla', 'codigo', 'estilo')


def n(v):
    """Número corto para CSS/SVG: 12.0 → '12', 12.34 → '12.3'."""
    s = f'{v:.1f}'
    s = s[:-2] if s.endswith('.0') else s
    return '0' if s == '-0' else s


def caja(x, y, w, h, css='', t='forma', grupo=None, extra_attr=''):
    """Un elemento posicionado (div absoluto). `grupo` = data-grupo (piezas que se mueven juntas)."""
    g = f' data-grupo="{grupo}"' if grupo else ''
    return (f'<div data-t="{t}"{g}{extra_attr} style="position:absolute;left:{n(x)}px;top:{n(y)}px;'
            f'width:{n(w)}px;height:{n(h)}px{";" + css if css else ""}"></div>')


def svg_div(x, y, w, h, contenido, css='', vb=None):
    """Un elemento forma con un <svg> dentro. Sin ids ni <defs>: ver GUIA-IA.md (fotogramas ocultos)."""
    vb = vb or f'0 0 {n(w)} {n(h)}'
    return (f'<div data-t="forma" style="position:absolute;left:{n(x)}px;top:{n(y)}px;width:{n(w)}px;height:{n(h)}px'
            f'{";" + css if css else ""}"><svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" width="{n(w)}" height="{n(h)}">'
            f'{contenido}</svg></div>')


def elementos(htmls, contador):
    """Lista de HTML → dict de elementos con ids e00001… (contador = [k] mutable, sigue entre fotogramas)."""
    el = {}
    for z, h in enumerate(htmls, 1):
        contador[0] += 1
        el['e' + format(contador[0], 'x').rjust(5, '0')] = {'z': z, 'h': h}
    return el


def diapositiva(htmls, exp, notas='', bg='#ffffff', contador=None):
    contador = contador if contador is not None else [0]
    return {'bg': bg, 'notas': notas, 'exp': int(exp), 'el': elementos(htmls, contador)}


def anim(fps=12, exp=2, bucle=False, vib=0, labios=None):
    assert fps in FPS_VALIDOS, f'fps {fps} no es válido en la página: {FPS_VALIDOS}'
    a = {'fps': fps, 'exp': exp, 'bucle': bucle, 'vib': vib}
    if labios:
        a['labios'] = labios
    return a


def presentacion(titulo, diapositivas, anim_=None, tema='claro'):
    return {'formato': 'presentaciones-v1', 'titulo': titulo, 'tema': tema, 'anim': anim_ or anim(),
            'diapositivas': diapositivas}


def guardar(obj, ruta):
    """JSON compacto (así lo espera la página y pesa menos). Devuelve el tamaño en bytes."""
    os.makedirs(os.path.dirname(os.path.abspath(ruta)), exist_ok=True)
    with open(ruta, 'w') as f:
        json.dump(obj, f, ensure_ascii=False, separators=(',', ':'))
    return os.path.getsize(ruta)


def repartir(tamanos, maximo=PARTE_MAX):
    """Cortes entre bloques (p. ej. escenas) para que ninguna parte pase de `maximo` fotogramas, con el
    menor número de partes y lo más parejas posible. tamanos = fotogramas por bloque.
    Devuelve los límites (0, c1, c2, …, len(tamanos))."""
    assert max(tamanos) <= maximo, f'un bloque tiene {max(tamanos)} fotogramas (> {maximo}): pártelo'
    for npart in range(1, len(tamanos) + 1):
        mejor = None
        for cortes in itertools.combinations(range(1, len(tamanos)), npart - 1):
            lims = (0,) + cortes + (len(tamanos),)
            ps = [sum(tamanos[a:b]) for a, b in zip(lims, lims[1:])]
            if max(ps) <= maximo and (mejor is None or max(ps) < mejor[0]):
                mejor = (max(ps), lims)
        if mejor:
            return mejor[1]


def bloques(frames, clave='esc'):
    """Agrupa fotogramas consecutivos con el mismo valor de `clave` (la escena)."""
    out = []
    for f in frames:
        if not out or out[-1][0] != f[clave]:
            out.append((f[clave], []))
        out[-1][1].append(f)
    return out


def partes_por_escena(frames, clave='esc', maximo=PARTE_MAX):
    """Divide la lista de fotogramas en partes de ≤ maximo, cortando solo entre escenas."""
    bl = bloques(frames, clave)
    lims = repartir([len(b[1]) for b in bl], maximo)
    return [[f for b in bl[a:z] for f in b[1]] for a, z in zip(lims, lims[1:])]


def duracion(diapositivas, fps):
    return sum(d['exp'] for d in diapositivas) / fps


def mmss(s):
    return f'{int(s // 60)}:{s % 60:05.2f}'
