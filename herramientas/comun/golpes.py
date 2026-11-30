"""Motor de «golpes» (beats) para stop motion sincronizado con una narración.

Idea: el video se escribe como una lista de GOLPES. Cada golpe empieza en el segundo exacto en que
arranca su frase en el audio (sale de la transcripción). En un golpe entran piezas nuevas con una
animación corta de entrada («cae», «sube», «izq», «crece», «sello»…) y luego queda una PAUSA que se
estira o encoge para que el siguiente golpe caiga justo en su segundo. Así el movimiento conserva su
velocidad y la sincronía sale sola.

Uso mínimo (ver ejemplos/singapur-collage/guion.py para un video completo):

    from comun import golpes as G
    G.configurar(fps=12, exp_mov=2, capa_final=lambda escena: [luz(escena.noche)])
    e = G.Escena('Intro', fondo=[...html...])
    e.golpe(0.31, 'Hola a todos…', titulo=G.I([...html...], 'cae', 0, 5))
    e.golpe(7.35, 'Eliminar el caos', autos=G.I(lambda p: autos(p), 'crece', 0, 8), quitar=('titulo',))
    problemas = G.sincronizar(fin_audio=378.54)
    # G.FR es la lista de fotogramas {'els', 'exp', 'estira', 'ancla', 'notas', 'esc'}

Las piezas son listas de HTML (strings) de elementos de la página, en px sobre 1280×720, todas con
`left:…px;top:…px` al principio del style (así `desplazar` las puede mover).
"""
import math
import re

from .pagina import n

FPS = 12
EXP_MOV = 2            # movimiento «en dos» (6 dibujos por segundo): ritmo clásico de stop motion
FR = []                # fotogramas: {'els', 'exp', 'estira', 'ancla', 'notas', 'esc'}
ESC = ['']
_CAPA_FINAL = [lambda escena: []]   # elementos que van encima de todo en cada fotograma (luz, grano…)


def configurar(fps=12, exp_mov=2, capa_final=None):
    """fps de la animación, cuadros por dibujo en movimiento y capa que se agrega encima de cada fotograma."""
    global FPS, EXP_MOV
    FPS, EXP_MOV = fps, exp_mov
    if capa_final:
        _CAPA_FINAL[0] = capa_final
    FR.clear()
    ESC[0] = ''


_pos = re.compile(r'left:(-?[\d.]+)px;top:(-?[\d.]+)px')


def desplazar(els, dx, dy):
    """Mueve una lista de elementos (cambia solo su primer left/top)."""
    if not dx and not dy:
        return els
    out = []
    for e in els:
        out.append(_pos.sub(lambda m: f'left:{n(float(m.group(1)) + dx)}px;top:{n(float(m.group(2)) + dy)}px', e, count=1))
    return out


def eio(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def suave(t, rebote=0.06):
    """Llega con un leve rebote de papel (pasa del destino y vuelve)."""
    t = max(0.0, min(1.0, t))
    if t < 0.78:
        return eio(t / 0.78)
    return 1 + rebote * math.sin(math.pi * (t - 0.78) / 0.22)


ENTRADAS = {   # dirección (dx, dy) desde donde llega cada tipo de entrada
    'cae': (0, -140), 'sube': (0, 160), 'izq': (-240, 0), 'der': (240, 0), 'lejos_izq': (-900, 0), 'lejos_der': (900, 0),
}


class Item:
    def __init__(self, b, e='cae', d=0, nfr=5, amb=None):
        """b(p) -> elementos (p = progreso 0..1 para cosas que crecen); e: entrada; d: retardo en fotogramas;
        nfr: fotogramas de la entrada; amb(k, K) -> elementos para la pausa animada (opcional)."""
        self.b, self.e, self.d, self.n, self.amb = b, e, d, nfr, amb

    def en(self, f):
        """Elementos en el fotograma de movimiento f (None si aún no entra)."""
        if self.e is None:
            return self.b(1.0)
        if f < self.d:
            return None
        u = (f - self.d + 1) / self.n
        if self.e == 'crece':
            return self.b(min(1.0, eio(u)))
        if self.e == 'sello':      # aparece de golpe, se asienta con una sacudida
            k = f - self.d
            return desplazar(self.b(1.0), [6, -3, 0][min(k, 2)], [-8, 3, 0][min(k, 2)])
        dx, dy = ENTRADAS[self.e]
        q = 1 - suave(u)
        return desplazar(self.b(1.0), dx * q, dy * q)

    def fin(self, k=None, K=None):
        if self.amb and k is not None:
            return self.amb(k, K)
        return self.b(1.0)


def plano(x):
    """Aplana listas anidadas de elementos."""
    if isinstance(x, str):
        return [x]
    out = []
    for y in x:
        out += plano(y)
    return out


def I(b, e='cae', d=0, nfr=5, amb=None):
    """Item: b = lista de HTML (o función p -> lista); e = entrada ('cae', 'sube', 'izq', 'der', 'lejos_izq',
    'lejos_der', 'crece', 'sello' o None = ya está); d = retardo (fotogramas); nfr = fotogramas de la entrada;
    amb(k, K) = versión k de K para animar la pausa (autos que avanzan, reloj que gira…)."""
    fb = (lambda p, _b=b: plano(_b(p))) if callable(b) else (lambda p, _b=plano(b): _b)
    fa = (lambda k, K, _a=amb: plano(_a(k, K))) if amb else None
    return Item(fb, e, d, nfr, fa)


class Escena:
    def __init__(self, nombre, fondo, noche=False, entra='hoja'):
        """fondo = lista de HTML; entra='hoja': la escena llega deslizándose sobre la anterior."""
        self.nombre, self.fondo, self.noche, self.entra = nombre, fondo, noche, entra
        self.items = {}      # clave -> Item (los que ya están)
        self.primero = True

    def golpe(self, t, notas='', quitar=(), **nuevos):
        """Fotogramas de un golpe que empieza en t (s): entran los items nuevos; luego pausa (animada si hay ambiente)."""
        ESC[0] = self.nombre
        final = _CAPA_FINAL[0](self)
        for k in quitar:
            self.items.pop(k, None)
        viejos = dict(self.items)
        frames = []
        # transición: la hoja de la nueva escena se desliza sobre la anterior
        if self.primero and self.entra == 'hoja' and FR:
            previo = FR[-1]['els'][:len(FR[-1]['els']) - FR[-1].get('nfinal', 0)]
            hoja = self.fondo + [x for it in viejos.values() for x in it.fin()]
            for j in range(1, 7):
                q = 1 - eio(j / 6)
                frames.append((previo + desplazar(hoja, 1300 * q, 0), 1))
        self.primero = False
        M = max([it.d + (it.n if it.e not in (None, 'sello') else 3) for it in nuevos.values()] + [0])
        for f in range(M):
            els = list(self.fondo)
            for it in viejos.values():
                els += it.fin()
            for it in nuevos.values():
                e = it.en(f)
                if e:
                    els += e
            frames.append((els, EXP_MOV))
        self.items.update(nuevos)
        # pausa: un fotograma que se estira, o varios si algún item tiene ambiente
        amb = [it for it in self.items.values() if it.amb]
        K = 6 if amb else 1
        pausa = []
        for k in range(K):
            els = list(self.fondo)
            for it in self.items.values():
                els += it.fin(k, K) if it.amb else it.fin()
            pausa.append(els)
        for i, (els, ex) in enumerate(frames):
            FR.append({'els': els + final, 'nfinal': len(final), 'exp': ex, 'estira': False, 'notas': notas if i == 0 else '',
                       'ancla': t if i == 0 else None, 'esc': ESC[0]})
        for k, els in enumerate(pausa):
            FR.append({'els': els + final, 'nfinal': len(final), 'exp': 6, 'estira': True,
                       'notas': notas if not frames and k == 0 else '',
                       'ancla': t if not frames and k == 0 else None, 'esc': ESC[0], 'amb': bool(amb)})


def sincronizar(fin_audio, cola=1.0):
    """Cada ancla (inicio de golpe) cae en su cuadro; las pausas absorben la diferencia. Si el movimiento de un
    tramo no cabe, se pasa de «en dos» a «en unos». Devuelve [(golpe, segundos que faltan)] si algo no cupo."""
    anclas = [i for i, f in enumerate(FR) if f['ancla'] is not None]
    objetivo = [round(FR[i]['ancla'] * FPS) for i in anclas]
    fin = round((fin_audio + cola) * FPS)
    tramos = list(zip(anclas, anclas[1:] + [len(FR)]))
    obj = objetivo + [fin]
    problemas = []
    if anclas[0] > 0 or objetivo[0] > 0:
        FR.insert(0, dict(FR[0], exp=max(1, objetivo[0]), estira=False, ancla=None, notas=''))
        tramos = [(a + 1, b + 1) for a, b in tramos]
    for j, (a, b) in enumerate(tramos):
        disp = obj[j + 1] - obj[j]
        fijo = sum(f['exp'] for f in FR[a:b] if not f['estira'])
        est = [f for f in FR[a:b] if f['estira']]
        libre = disp - fijo
        if libre < 2 * len(est):
            # no cabe el movimiento: se pasa a «en unos» (1 cuadro por dibujo)
            for f in FR[a:b]:
                if not f['estira'] and f['exp'] == 2:
                    f['exp'] = 1
                    fijo -= 1
                    if disp - fijo >= 2 * len(est):
                        break
            libre = disp - fijo
            if libre < 2 * len(est):
                problemas.append((FR[a]['notas'][:50], (2 * len(est) - libre) / FPS))
                libre = 2 * len(est)
        base = libre // len(est)
        resto = libre - base * len(est)
        for i, f in enumerate(est):
            f['exp'] = base + (1 if i < resto else 0)
    return problemas
