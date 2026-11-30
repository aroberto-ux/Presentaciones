# Video EOD UNAL 2026-II · Grupo 2 — versión 5: movimiento parejo (misma curva y velocidad tope en todo), 12 fps,
# cuatro partes de ≤ 300 fotogramas y duración total ≤ 5:00.
# Estilo stop motion de papel recortado: personajes que hablan moviendo la boca y cabeceando, caminatas con
# rebote, tarjetas que caen y rebotan, barras que crecen, parpadeos y transiciones de cartulina.
# Todas las cifras salen de la Cartilla de Movilidad UNAL Sede Bogotá (Grupo 2). Sin música.
#
# Uso (desde cualquier carpeta):
#   python3 herramientas/ejemplos/eod-unal-recortes/guion.py --pasada1      # quién habla en cada frase → hablantes.json
#   python3 herramientas/ejemplos/eod-unal-recortes/guion.py --audio voz.mp3  # partes en salida/ (con pista de labios)
# Sin --audio se generan igual, pero sin anim.labios (las bocas aletean de forma genérica en la página).
import json, math, sys, os
from pathlib import Path
AQUI = Path(__file__).resolve().parent
HERR = AQUI.parent.parent
sys.path[:0] = [str(AQUI), str(HERR), str(HERR / 'motores' / 'recortes')]
from recortes import *
import recortes as _S
import bisect
C, K = PISO_CALLE, PISO_CARTELERA

FPS = 12
FR = []
ESC = ['']
# ── Sincronía de labios ──
# Dentro de un bloque habla el personaje que recibe la boca del bloque. Fuera de los bloques habla el personaje
# que conversa en esa frase (se averigua en una primera pasada y se lee en la segunda).
EN_BLOQUE = [False]
PASADA1 = '--pasada1' in sys.argv
HABLANTES = {} if PASADA1 else json.load(open(AQUI / 'hablantes.json'))
AUDIO = sys.argv[sys.argv.index('--audio') + 1] if '--audio' in sys.argv else None
SALIDA = AQUI / 'salida'
_NARR = HABLANTES.get('narr', [])
_QUIEN = HABLANTES.get('quien', [])


def _hablante(tipo):
    if EN_BLOQUE[0] or not _NARR:
        return None
    j = bisect.bisect_right(_NARR, len(FR)) - 1
    if not (0 <= j < len(_QUIEN)) or not _QUIEN[j]:
        return None
    return 'yo' if _QUIEN[j] == tipo else 'otro'


class _Registro(list):
    def append(self, tipo):
        super().append((len(FR), tipo))


_S.HABLANTE = _hablante
_S.REGISTRO_AUTO = _Registro()
_S.REGISTRO_PJ = _Registro()
FLUIDEZ = 2          # cuántas veces más cuadros de movimiento que la versión anterior


def F(els, exp, notas='', estira=False):
    FR.append({'els': els, 'exp': max(1, int(round(exp))), 'notas': notas, 'estira': estira, 'esc': ESC[0]})


def nar(t):
    return f'{ESC[0]} — NARRACIÓN: {t}'


def mil(v):
    return f'{v:,}'.replace(',', '.')


def lerp(a, b, t):
    return a + (b - a) * t


def eo(t):          # sale rápido y frena
    return 1 - (1 - t) ** 3


def eio(t):
    return t * t * (3 - 2 * t)


def eob(t, k=1.9):  # se pasa un poco y vuelve (rebote de papel)
    t -= 1
    return t * t * ((k + 1) * t + k) + 1


def suave(t, rebote=0.05):
    """0 → 1 acelerando y frenando sin saltos (80 % del tiempo) y un rebotito de papel al final."""
    t = max(0.0, min(1.0, t))
    if t < 0.8:
        return eio(t / 0.8)
    return 1 + rebote * math.sin(math.pi * (t - 0.8) / 0.2)


N_CAIDA = 6        # cuadros que dura cualquier caída / entrada (0,5 s a 12 fps)
DIST_MAX = 150     # px máximos de recorrido de una caída → velocidad tope ≈ 47 px por cuadro


# Ciclo de habla: boca y cabeceo (papel recortado: la cabeza sube y baja un poco con cada sílaba)
HABLA = [('grande', -3, 0), ('sonrisa', 0, 1), ('o', -2, 0), ('grande', -3, -1), ('plana', 0, 0), ('o', -1, 1)]


def bloque(build, narr, n_habla=4, quietos=2, exp_habla=2, parpadeo=True):
    """Momento de narración: el personaje habla n_habla fotogramas y luego queda en pausa de lectura
    (que se alarga según la narración), con un parpadeo en medio.
    build(boca, cabeza, inclina, parpadeo, k) -> elementos"""
    n = n_habla * FLUIDEZ
    EN_BLOQUE[0] = True   # la boca la mueve el audio (boca «auto»); cabeza e inclinación siguen el ciclo de habla
    for k in range(n):
        b, c, i = HABLA[k % len(HABLA)]
        F(build('auto', c, i, False, k), exp_habla, nar(narr) if k == 0 and narr else '')
    if quietos >= 1:
        # pausa de lectura con respiración: la cabeza sube un pelo y vuelve
        F(build('auto', 0, 0, False, n), 8, '', True)
        F(build('auto', -1, 0, False, n), 2)
        F(build('auto', -2, 0, False, n), 2)
        F(build('auto', -1, 0, False, n), 2)
        F(build('auto', 0, 0, False, n), 8, '', True)
    if parpadeo and quietos >= 2:
        F(build('auto', 0, 0, True, n + 1), 2)
        F(build('auto', 0, 0, False, n + 2), 10, '', True)
    EN_BLOQUE[0] = False


def entrada(n=3, dist=320):
    """Desplazamientos (dy, giro extra) para que una tarjeta caiga y se asiente: siempre N_CAIDA cuadros,
    recorrido máximo DIST_MAX y la misma curva suave, así todas las caídas van a la misma velocidad."""
    d = min(dist, DIST_MAX)
    out = []
    for k in range(1, N_CAIDA + 1):
        t = k / N_CAIDA
        out.append((d * (1 - suave(t)), 4 * (1 - eio(min(1, t / 0.8)))))
    return out


def transicion(numero, titulo, color, fondo_previo):
    """Cartulina que entra de lado con el número de capítulo (2 fotogramas + pausa)."""
    hoja = lambda y: [caja(0, y, 1280, 720 + 40, f'background:{color};{SOMBRA_G}'), grano(),
                      texto(140, 250 + y, 1000, numero, 150, '#facc15', 900, 'left', -3, PO, 1),
                      texto(140, 430 + y, 1000, esc(titulo), 52, '#ffffff', 900, 'left', -2, CS, 1.1)]
    if fondo_previo is not None:   # la cartulina cae desde arriba sobre la escena anterior, con la misma curva que las tarjetas
        for dy, _ in entrada(3, DIST_MAX):
            F(fondo_previo + hoja(-40 - dy), 1)
    F(hoja(-40), 16, '', True)
    FR[-1]['min'] = 8          # la cartulina del capítulo se ve al menos 0,7 s


# ── barras ──────────────────────────────────────────────────────────────

def barra_h(x, y, wmax, valor, vmax, color, etiqueta, prog=1.0, w_et=220, alto=34, txt=None, size=22, mostrar_valor=None):
    w = max(6, wmax * valor / vmax * prog)
    o = [texto(x - w_et - 12, y + alto / 2 - size * 0.62, w_et, esc(etiqueta), size, TINTA, 800, 'right'),
         caja(x, y, w, alto, f'background:{color};border:3px solid {TINTA};border-radius:8px;{SOMBRA}')]
    if mostrar_valor or (mostrar_valor is None and prog >= 1):
        o.append(texto(x + w + 10, y + alto / 2 - size * 0.62, 150, esc(txt or f'{valor:.1f}%'.replace('.', ',')), size, color, 900, 'left', font=PO))
    return o


def barra_v(x, base, w, hmax, valor, vmax, color, etiqueta, prog=1.0, txt=None, size=22):
    hh = max(6, hmax * valor / vmax * prog)
    o = [caja(x, base - hh, w, hh, f'background:{color};border:3px solid {TINTA};border-radius:10px 10px 0 0;{SOMBRA}'),
         texto(x - 30, base + 10, w + 60, esc(etiqueta), size - 2, TINTA, 800, 'center')]
    if prog >= 1:
        o.append(texto(x - 30, base - hh - size * 1.6, w + 60, esc(txt or f'{valor:.1f}%'.replace('.', ',')), size + 6, color, 900, 'center', font=PO))
    return o


CRECE = [0.06, 0.16, 0.29, 0.43, 0.57, 0.70, 0.81, 0.90, 0.96, 1.02, 1.0]   # crecimiento de barras con un leve rebote


V_PJ, V_VEH = 45, 60   # velocidad tope (px por cuadro) de personajes y vehículos


def n_pasos(dist, vmax=V_PJ):
    """Cuadros para recorrer dist con curva suave (eio) sin pasar de vmax en el punto más rápido."""
    return math.ceil(1.5 * abs(dist) / vmax) + 1


def caminar(build, n, exp=1):
    for k in range(n):
        F(build(k, k / max(1, n - 1)), exp)


# ═════════════════════════════════════════════════════════════════════════
#                                   PARTE 1
# ═════════════════════════════════════════════════════════════════════════

# ── Escena 1 · Presentación ───────────────────────────────────────────────
ESC[0] = 'Escena 1 · Presentación'
fondo1 = cielo_campus() + [grano()]


def cartel(y, rot=-1.5, cinta=True):
    return tarjeta(250, y, 780, 200, '#fffbeb', rot, cinta=cinta) + [
        texto(280, y + 28, 720, '¿Cómo se mueve la<br>Ciudad Universitaria?', 52, '#102a1d', 900, 'center', rot, CS, 1.08),
        texto(280, y + 150, 720, 'Encuesta Origen–Destino UNAL 2026-II · Grupo 2', 24, '#15803d', 800, 'center', rot, PO)]


# nubes que se deslizan mientras cae el cartel
_e = entrada(5, 420)
for k, (dy, dr) in enumerate(_e):
    F(cielo_campus(nubes_dx=k * 2) + [grano()] + cartel(96 + dy, -1.5 + dr, cinta=k == len(_e) - 1), 1 if k < len(_e) - 1 else 8,
      nar('¿Alguna vez te has preguntado cómo llega toda la comunidad UNAL al campus cada mañana?') if k == 0 else '', k == len(_e) - 1)
F(fondo1 + cartel(96), 10, '', True)
# caminata de entrada (rebote y piernas alternadas)
N_ENTRA = n_pasos(590)
caminar(lambda k, t: fondo1 + cartel(96) + pj('santi', lerp(-220, 340, eio(t)), C, paso=k % 4) +
        pj('valen', lerp(-80, 510, eio(t)), C, paso=(k + 2) % 4), N_ENTRA, 1)
# los dos llegan mientras suena el título; «Somos el Grupo dos» lo dice Santi ya parado en cuadro
# frenan, se miran
F(fondo1 + cartel(96) + pj('santi', 340, C, cabeza=3) + pj('valen', 510, C, mira=-1, cabeza=3), 2,
  nar('Somos el Grupo 2 de Ingeniería de Transporte y salimos a preguntarlo.'))
F(fondo1 + cartel(96) + pj('santi', 340, C) + pj('valen', 510, C, mira=-1), 4)
b1 = burbuja(600, 340, 320, '¿Cómo llegas tú a la U?', 26, 'abajo-izq')
_a = len(FR)
bloque(lambda b, c, i, p, k: fondo1 + cartel(96) + pj('santi', 340, C, parpadeo=p) +
       pj('valen', 510, C, mira=-1, boca=b, cabeza=c, inclina=i, brazo='senala' if k < 3 else None) + b1, None, 4, 0)
FR[_a]['ancla'] = 6.11     # la burbuja aparece cuando la voz dice «¿Cómo llegas tú a la U?»
b2 = burbuja(20, 340, 260, '¡Hicimos una encuesta para saberlo!', 24, 'abajo-der')
_a = len(FR)
bloque(lambda b, c, i, p, k: fondo1 + cartel(96) + pj('santi', 340, C, boca=b, cabeza=c, inclina=i, brazo='arriba' if 1 <= k < 5 else None, parpadeo=p) +
       pj('valen', 510, C, mira=-1) + b2, None, 5, 0)
FR[_a]['ancla'] = 7.69     # «¡Hicimos una encuesta para saberlo!»

# ── Escena 2 · Así se hizo la encuesta ────────────────────────────────────
ESC[0] = 'Escena 2 · Así se hizo la encuesta'
transicion('01', 'Así se hizo la encuesta', '#7f1d1d', fondo1 + cartel(96) + pj('santi', 340, C) + pj('valen', 510, C, mira=-1))
base2 = kraft() + [grano()] + titulo_escena('01', 'Así se hizo la encuesta')
fases = [
    ('FASE 1', 'Cuotas', '50 encuestas por estudiante, por facultad y vinculación', '#dbeafe'),
    ('FASE 2', 'Campo presencial', 'Del 6 al 16 de octubre, de martes a viernes, hasta las 8 p. m.', '#dcfce7'),
    ('FASE 3', 'Georreferenciación', 'Latitud y longitud de cada origen y destino', '#fef9c3'),
    ('FASE 4', 'Expansión en R', 'Factores oficiales DNPE/OPE 2026-1', '#fee2e2'),
]
narr_fases = [
    'Cada integrante del curso hizo 50 encuestas presenciales, con cuotas por facultad y por tipo de vinculación.',
    'El trabajo de campo fue del 6 al 16 de octubre, solo de martes a viernes y antes de las 8 de la noche, preguntando por los viajes del día hábil anterior.',
    'Después ubicamos en el mapa cada origen y cada destino.',
    'Y con los factores de expansión oficiales de la universidad llevamos la muestra a toda la sede.']


def tarjeta_fase(i, dy=0, dr=0):
    f = fases[i]
    x = 50 + i * 300
    rot = [-2, 1.5, -1, 2][i] + dr
    return tarjeta(x, 150 + dy, 270, 210, f[3], rot) + [
        texto(x + 10, 172 + dy, 250, f[0], 20, '#7f1d1d', 900, 'center', rot, PO),
        texto(x + 10, 204 + dy, 250, esc(f[1]), 25, TINTA, 900, 'center', rot),
        texto(x + 18, 250 + dy, 234, esc(f[2]), 20, '#1f2933', 700, 'center', rot, CS, 1.25)]


def encuestador(x=760, boca='sonrisa', c=0, i=0, p=False, paso=None, brazo='senala', y=None):
    cx = x + 38
    o = pj('santi', cx, K, 0.95, boca=boca, cabeza=c, inclina=i, parpadeo=p, paso=paso, brazo=brazo)
    # tabla de encuesta (en la otra mano, frente al pecho)
    o.append(caja(cx - 78, K - 96, 46, 58, f'background:#fffbeb;border-radius:4px;{SOMBRA}', 'santi', -8))
    o.append(caja(cx - 70, K - 84, 28, 3, 'background:#1a1a1a', 'santi', -8))
    o.append(caja(cx - 70, K - 74, 24, 3, 'background:#1a1a1a', 'santi', -8))
    return o


def entrevistados(boca='sonrisa', p=False, asiente=0):
    return pj('profe', 1000, K, 0.95, mira=-1, boca=boca, parpadeo=p, cabeza=asiente) + pj('luz', 1150, K, 0.95, mira=-1, cabeza=-asiente)


# el encuestador ya está en su puesto cuando cae la cartulina
F(base2 + entrevistados() + encuestador(), 2)
for i in range(4):
    for k, (dy, dr) in enumerate(entrada(3, 300)):
        F(base2 + [x for j in range(i) for x in tarjeta_fase(j)] + tarjeta_fase(i, dy, dr) + encuestador() + entrevistados(), 1)
    bloque(lambda b, c, ii, p, k, i=i: base2 + [x for j in range(i + 1) for x in tarjeta_fase(j)] +
           encuestador(boca=b, c=c, i=ii, p=p) + entrevistados(asiente=(k % 2) * 3 if k < 6 else 0), narr_fases[i], 4, 1)

# contador de encuestas
base2b = kraft() + [grano()] + titulo_escena('01', 'Así se hizo la encuesta')
valores = [0, 380, 900, 1500, 2100, 2650, 3000, 3221]
for k, v in enumerate(valores):
    F(base2b + tarjeta(70, 160, 560, 230, '#fffbeb', -2) + [
        texto(90, 180, 520, 'Personas encuestadas', 30, TINTA, 900, 'center', -2),
        texto(90, 228, 520, mil(v), 104, '#7f1d1d', 900, 'center', -2, PO, 1.05)] +
      encuestador(300, 'grande' if k % 2 else 'sonrisa', -2 if k % 2 else 0) + entrevistados(), 1,
      nar('En total, 3.221 personas respondieron y registramos 5.656 viajes: 2.828 de ida y 2.828 de regreso.') if k == 0 else '')
contador = base2b + tarjeta(70, 160, 560, 230, '#fffbeb', -2) + [texto(90, 180, 520, 'Personas encuestadas', 30, TINTA, 900, 'center', -2),
                                                                texto(90, 228, 520, '3.221', 104, '#7f1d1d', 900, 'center', -2, PO, 1.05)]
for k, (dy, dr) in enumerate(entrada(3, 300)):
    F(contador + cifra(720, 170 + dy, 470, '5.656 viajes', '2.828 de ida y 2.828 de regreso', '#1d4ed8', 2 + dr, 54, 22) + encuestador(300) + entrevistados('o'), 1)
bloque(lambda b, c, i, p, k: contador + cifra(720, 170, 470, '5.656 viajes', '2.828 de ida y 2.828 de regreso', '#1d4ed8', 2, 54, 22) +
       encuestador(300, b, c, i, p) + entrevistados('grande' if k in (2, 3) else 'sonrisa'), None, 4, 2)

# expansión: los números se inflan como sellos
for k, esc_ in enumerate([1.6, 0.9, 1.08, 1.0]):
    tam = 82 * esc_
    F(kraft() + [grano()] + titulo_escena('01', 'Así se hizo la encuesta') +
      cifra(70, 170, 520, '35.748', 'personas en la sede (universo DNPE/OPE 2026-1)', '#15803d', -2, tam, 22) +
      cifra(680, 170, 540, '61.732', 'viajes diarios de ida y regreso', '#1d4ed8', 2, tam, 22) +
      pj('valen', 600, K, 0.85, brazo='arriba', boca='grande', salto=[34, 12, 0, 0][k]), 1,
      nar('Así, la encuesta representa a 35.748 personas, que hacen 61.732 viajes de ida y regreso en un día hábil.') if k == 0 else '')
bloque(lambda b, c, i, p, k: kraft() + [grano()] + titulo_escena('01', 'Así se hizo la encuesta') +
       cifra(70, 170, 520, '35.748', 'personas en la sede (universo DNPE/OPE 2026-1)', '#15803d', -2, 82, 22) +
       cifra(680, 170, 540, '61.732', 'viajes diarios de ida y regreso', '#1d4ed8', 2, 82, 22) +
       [texto(160, 410, 960, 'Factor de expansión = población oficial ÷ personas encuestadas', 26, '#7f1d1d', 800, 'center', 0, CS)] +
       pj('valen', 600, K, 0.85, brazo='arriba' if k < 2 else None, boca=b, cabeza=c, inclina=i, parpadeo=p), None, 4, 2)

# ── Escena 3 · ¿Quiénes respondieron? ────────────────────────────────────
ESC[0] = 'Escena 3 · ¿Quiénes respondieron?'
transicion('02', '¿Quiénes respondieron?', '#15803d', kraft() + titulo_escena('01', 'Así se hizo la encuesta'))
base3 = kraft('#dcfce7') + [grano()] + titulo_escena('02', '¿Quiénes respondieron?', '#15803d')


def gente_fila(k, aparecen=10, saltan=True):
    g = []
    for j in range(aparecen):
        pre = j < 8
        g += gente_mini(110 + j * 58, 300, '#15803d' if pre else '#9ca3af', s=1.25, salto=8 if (saltan and pre and (j + k) % 2 == 0) else 0)
    return g


for k in range(5):   # aparecen de a dos
    F(base3 + gente_fila(k, 2 * k + 2, False) + pj('valen', 332, K, 0.8), 1,
      nar('Ocho de cada diez personas encuestadas estudian pregrado.') if k == 0 else '')
for k, (dy, dr) in enumerate(entrada(3, 300)):
    F(base3 + gente_fila(0, 10, False) + cifra(760, 160 + dy, 440, '80,7%', 'de la muestra son estudiantes de pregrado (2.598 encuestas)', '#15803d', 2 + dr, 70, 22) +
      pj('valen', 332, K, 0.8, boca='o'), 1)
bloque(lambda b, c, i, p, k: base3 + gente_fila(k) + cifra(760, 160, 440, '80,7%', 'de la muestra son estudiantes de pregrado (2.598 encuestas)', '#15803d', 2, 70, 22) +
       [texto(110, 395, 580, '8 de cada 10 encuestados', 34, '#15803d', 900, 'center')] +
       pj('valen', 332, K, 0.8, boca=b, cabeza=c, inclina=i, parpadeo=p, brazo='saluda' if 1 <= k < 5 else None), None, 4, 2)

gen = [(60.6, '#2563eb', 'Hombres'), (37.2, '#db2777', 'Mujeres'), (1.5, '#7c3aed', 'No binarias / diversas')]


def genero(pr, extra=None):
    els = base3 + [texto(80, 140, 1120, 'Género en la comunidad expandida', 34, TINTA, 900, 'center')]
    for i, (v, c, et) in enumerate(gen):
        els += barra_h(380, 230 + i * 80, 640, v, 60.6, c, et, pr, 300, 48, size=26)
    return els + (extra or [])


for k, pr in enumerate(CRECE):
    F(genero(pr, pj('luz', 1114, K, 0.85, mira=-1, boca='o')), 1,
      nar('En la población expandida, el 60,6 % son hombres, el 37,2 % mujeres y el 1,5 % personas no binarias o de género diverso.') if k == 0 else '')
bloque(lambda b, c, i, p, k: genero(1, pj('luz', 1114, K, 0.85, mira=-1, boca=b, cabeza=c, inclina=i, parpadeo=p, brazo='senala' if k < 3 else None)), None, 4, 2)


def estratos(pr, mostrar, extra):
    w13 = 1000 * 0.765 * pr
    els = base3 + [texto(80, 140, 1120, 'Estrato socioeconómico de la vivienda', 34, TINTA, 900, 'center'),
                   caja(140, 230, w13, 90, f'background:#15803d;border:3px solid {TINTA};border-radius:12px 0 0 12px;{SOMBRA}')]
    if pr >= 1:
        els += [caja(140 + w13, 230, 1000 * 0.235, 90, f'background:#f59e0b;border:3px solid {TINTA};border-radius:0 12px 12px 0;{SOMBRA}'),
                texto(140, 250, w13, 'Estratos 1, 2 y 3 · 76,5%', 34, '#ffffff', 900, 'center', font=PO),
                texto(140 + w13, 254, 235, '4, 5 y 6 · 23,5%', 22, TINTA, 900, 'center', font=PO)]
    for j, (dy, dr) in enumerate(mostrar):
        if j == 0:
            els += cifra(150, 380 + dy, 430, '46,0%', 'vive en estrato 3, el grupo más grande', '#15803d', -2 + dr, 56, 22)
        else:
            els += cifra(640, 380 + dy, 440, '3 de cada 4', 'son de estratos 1 a 3: el costo del pasaje pesa', '#7f1d1d', 2 + dr, 50, 22)
    return els + extra


for k, pr in enumerate(CRECE):
    F(estratos(pr, [], pj('santi', 1150, K, 0.75, mira=-1)), 1,
      nar('El 76,5 % pertenece a los estratos 1, 2 y 3, y casi la mitad vive en estrato 3. Para la mayoría, el costo del transporte diario importa mucho.') if k == 0 else '')
for k, (dy, dr) in enumerate(entrada(3, 260)):
    F(estratos(1, [(dy, dr)], pj('santi', 1150, K, 0.75, mira=-1, boca='o')), 1)
for k, (dy, dr) in enumerate(entrada(3, 260)):
    F(estratos(1, [(0, 0), (dy, dr)], pj('santi', 1150, K, 0.75, mira=-1, boca='o')), 1)
bloque(lambda b, c, i, p, k: estratos(1, [(0, 0), (0, 0)], pj('santi', 1150, K, 0.75, mira=-1, boca=b, cabeza=c, inclina=i, parpadeo=p)), None, 4, 2)

edades = [('valen', '21,4 años', 'Pregrado'), ('luz', '39,5 años', 'Administrativos'), ('profe', '42,7 años', 'Docentes')]


def escena_edades(n, salta=-1, hablan=None):
    els = base3 + [texto(80, 140, 1120, 'Una comunidad joven: edad promedio de 24,3 años', 34, TINTA, 900, 'center')]
    for i, (pn, ed, et) in enumerate(edades[:n]):
        x = 140 + i * 380
        b, c, ii = hablan if (hablan and i == n - 1) else ('sonrisa', 0, 0)
        els += pj(pn, x + 150, K, 1.0, boca=b, cabeza=c, inclina=ii, brazo='saluda' if i == salta else None, salto=26 if i == salta else 0)
        r = [-2, 1.5, -1][i]
        els += tarjeta(x, 300, 300, 120, '#fffbeb', r, cinta=False) + [texto(x + 10, 312, 280, ed, 40, '#15803d', 900, 'center', r, PO),
                                                                       texto(x + 10, 366, 280, et, 24, TINTA, 800, 'center', r)]
    return els


for n_ in range(1, 4):
    F(escena_edades(n_, n_ - 1), 2, nar('La edad promedio es de 24,3 años: 21,4 en pregrado, 39,5 en administrativos y 42,7 en docentes.') if n_ == 1 else '')
    F(escena_edades(n_, -1), 2)
    for k in range(4):
        F(escena_edades(n_, -1, HABLA[k]), 2)
    F(escena_edades(n_), 8, '', True)

# ── Escena 4 · Motorización ───────────────────────────────────────────────
ESC[0] = 'Escena 4 · Motorización y tenencia vehicular'
transicion('03', '¿Qué vehículos hay en casa?', '#b45309', escena_edades(3))
base4 = kraft('#fef3c7') + [grano()] + titulo_escena('03', '¿Qué vehículos hay en casa?', '#b45309')
items = [('32,2%', 'tiene bicicleta en casa', '#0f766e'), ('44,2%', 'tiene carro o moto en el hogar', '#b45309'), ('37,1%', 'no tiene ningún vehículo', '#7f1d1d')]


def vehiculos(n, giro, dy_ult=0, dr_ult=0, valen_boca='o', x_bici=160, x_carro=520):
    els = list(base4)
    for i in range(n):
        x = [120, 480, 880][i]
        dy, dr = (dy_ult, dr_ult) if i == n - 1 else (0, 0)
        if i == 0:
            els += bici(x_bici, K - 82, giro)
        elif i == 1:
            els += carro(x_carro, K - 106, '#64748b', giro)
        else:
            els += pj('valen', x + 165, K, 0.8, boca=valen_boca, brazo='saluda')
        els += cifra(x, 170 + dy, 330, items[i][0], items[i][1], items[i][2], [-2, 1.5, -1][i] + dr, 56, 22)
    return els


# la bici y el carro entran rodando (ruedas girando)
N_BICI = n_pasos(420, V_VEH)
for k in range(N_BICI):
    t = eio(k / (N_BICI - 1))
    els = list(base4) + bici(lerp(-260, 160, t), K - 82, k * 45)
    F(els, 1, nar('El 32,2 % tiene bicicleta en casa, el 44,2 % tiene carro o moto, y el 37,1 % vive en un hogar sin ningún vehículo.') if k == 0 else '')
for dy, dr in entrada(3, 260):
    F(vehiculos(1, 0, dy, dr), 1)
F(vehiculos(1, 0), 8, '', True)
N_CARRO = n_pasos(780, V_VEH)
for k in range(N_CARRO):
    t = eio(k / (N_CARRO - 1))
    F(vehiculos(1, 0) + carro(lerp(1300, 520, t), K - 106, '#64748b', k * 45), 1)
for dy, dr in entrada(3, 260):
    F(vehiculos(2, 0, dy, dr), 1)
F(vehiculos(2, 0), 8, '', True)
for dy, dr in entrada(3, 260):
    F(vehiculos(3, 0, dy, dr), 1)
bloque(lambda b, c, i, p, k: vehiculos(3, 0, valen_boca=b), None, 4, 2)


def autos(pr, b='sonrisa', c=0, i=0, p=False, brazo='senala', dy_c=None):
    els = base4 + [texto(60, 116, 700, 'Tienen carro en el hogar', 30, TINTA, 900, 'center')]
    els += barra_v(170, 520, 150, 300, 71.7, 71.7, '#b45309', 'Docentes', pr, size=26)
    els += barra_v(440, 520, 150, 300, 25.6, 71.7, '#15803d', 'Pregrado', pr, size=26)
    if dy_c is not None:
        els += cifra(800, 150 + dy_c[0], 420, '13,3% → 69,1%', 'carro en el hogar: de estratos 1–2 a estratos 5–6', '#7f1d1d', 2 + dy_c[1], 44, 22)
    els += pj('profe', 930, K, 0.95, brazo=brazo, boca=b, cabeza=c, inclina=i, parpadeo=p, mira=-1)
    els += carro(1050, K - 106, '#475569', 0)
    return els


for k, pr in enumerate(CRECE):
    F(autos(pr), 1, nar('Las diferencias son grandes: el 71,7 % de los docentes tiene carro en casa, frente al 25,6 % de los estudiantes de pregrado. Y el carro pasa del 13,3 % en estratos 1 y 2 al 69,1 % en estratos 5 y 6.') if k == 0 else '')
bloque(lambda b, c, i, p, k: autos(1, b, c, i, p, 'senala' if k < 5 else None), None, 4, 1)
for dy, dr in entrada(3, 260):
    F(autos(1, 'o', dy_c=(dy, dr)), 1)
bloque(lambda b, c, i, p, k: autos(1, b, c, i, p, None, (0, 0)), None, 4, 2)

# ── Escena 5 · ¿A qué horas nos movemos? ─────────────────────────────────
ESC[0] = 'Escena 5 · ¿A qué horas nos movemos?'
transicion('04', '¿A qué horas nos movemos?', '#1d4ed8', autos(1, dy_c=(0, 0)))


def porteria(n_gente, k):
    o = [caja(40, 300, 30, C - 300, 'background:#9e2b25'), caja(470, 300, 30, C - 300, 'background:#9e2b25'),
         caja(30, 270, 480, 46, f'background:#7f1d1d;border:3px solid {TINTA};border-radius:6px;{SOMBRA}'),
         texto(40, 278, 460, 'PORTERÍA', 26, '#fde68a', 900, 'center', font=PO)]
    for j in range(n_gente):
        fila, col = divmod(j, 7)
        x = 80 + col * 55 + (fila % 2) * 24
        y = 528 + fila * 24 - (6 if (j + fila + k) % 2 == 0 else 0)
        o += gente_mini(x, y, ['#ef4444', '#3b82f6', '#f59e0b', '#a855f7', '#14b8a6', '#ec4899', '#22c55e', '#f97316', '#64748b', '#0ea5e9'][j % 10],
                        ['#fdd9b5', '#c68a5e', '#8d5a3b', '#e8b48a'][j % 4], 1.0)
    return o


# reloj de 6:00 a 8:00 en pasos de 10 minutos, la portería se llena
for k in range(9):
    minutos = 360 + k * 15
    gente = min(21, 2 + int(k * 2.5))
    els = cielo_campus(edificio=False) + [grano()] + titulo_escena('04', '¿A qué horas nos movemos?', '#1d4ed8') + porteria(gente, k) + reloj(760, 300, 110, minutos // 60, minutos % 60)
    F(els, 1, nar('La mañana es el momento crítico: entre las 7 y las 8 llegan 9.584 personas, el 31,1 % de todos los ingresos del día.') if k == 0 else '')
manana = cielo_campus(edificio=False) + [grano()] + titulo_escena('04', '¿A qué horas nos movemos?', '#1d4ed8') + reloj(760, 300, 110, 8, 0)
for k, (dy, dr) in enumerate(entrada(3, 300)):
    F(manana + porteria(21, k) + cifra(900, 150 + dy, 340, '07:00–08:00', 'pico de llegada: 9.584 personas (31,1% de los ingresos)', '#1d4ed8', 2 + dr, 40, 22), 1)
for k in range(4):
    F(manana + porteria(21, k) + cifra(900, 150, 340, '07:00–08:00', 'pico de llegada: 9.584 personas (31,1% de los ingresos)', '#1d4ed8', 2, 40, 22), 3, '', k == 3)

for k in range(9):
    minutos = 17 * 60 + k * 15
    gente = max(3, 18 - int(k * 1.8))
    els = cielo_campus(noche=k >= 5, edificio=False) + [grano()] + titulo_escena('04', '¿A qué horas nos movemos?', '#1d4ed8') + porteria(gente, k) + reloj(760, 300, 110, minutos // 60, minutos % 60)
    F(els, 1, nar('Por la tarde las salidas se reparten más, con el pico entre las 6 y las 7 de la noche: 5.562 personas.') if k == 0 else '')
tarde = cielo_campus(noche=True, edificio=False) + [grano(True)] + titulo_escena('04', '¿A qué horas nos movemos?', '#1d4ed8') + reloj(760, 300, 110, 19, 0)
for k, (dy, dr) in enumerate(entrada(3, 300)):
    F(tarde + porteria(4, k) + cifra(900, 150 + dy, 340, '18:00–19:00', 'pico de salida: 5.562 personas (18,0% de las salidas)', '#7c3aed', 2 + dr, 40, 22), 1)
for k in range(3):
    F(tarde + porteria(4, k) + cifra(900, 150, 340, '18:00–19:00', 'pico de salida: 5.562 personas (18,0% de las salidas)', '#7c3aed', 2, 40, 22), 3, '', k == 2)

base5 = kraft('#dbeafe') + [grano()] + titulo_escena('04', '¿Cuántos viajes genera la UNAL?', '#1d4ed8')


def viajes(pr, n_cif, ult=(0, 0), extra=None):
    els = list(base5)
    if n_cif >= 1:
        d = ult if n_cif == 1 else (0, 0)
        els += cifra(60, 150 + d[0], 520, '61.732', 'viajes en un día hábil · 1,72 viajes por persona', '#1d4ed8', -2 + d[1], 76, 24)
    if n_cif >= 2:
        els += cifra(60, 400 + ult[0], 520, '4,5 días', 'a la semana va en promedio cada persona al campus', '#15803d', 1.5 + ult[1], 56, 22)
    els += [texto(660, 122, 560, 'Asistencia presencial', 28, TINTA, 900, 'center')]
    for i, (d_, v) in enumerate([('Martes', 90.1), ('Viernes', 84.2), ('Sábado', 15.6)]):
        els += barra_v(720 + i * 170, 530, 110, 290, v, 90.1, ['#1d4ed8', '#0ea5e9', '#94a3b8'][i], d_, pr, size=24)
    return els + (extra or [])


for k, (dy, dr) in enumerate(entrada(3, 300)):
    F(viajes(0, 1, (dy, dr)), 1, nar('En total, la ciudad universitaria mueve 61.732 viajes en un día hábil. El martes es el día pico: asiste el 90,1 % de la comunidad.') if k == 0 else '')
for pr in CRECE:
    F(viajes(pr, 1), 1)
F(viajes(1, 1), 12, '', True)
for dy, dr in entrada(3, 260):
    F(viajes(1, 2, (dy, dr)), 1)
F(viajes(1, 2), 30, '', True)

# ═════════════════════════════════════════════════════════════════════════
#                                   PARTE 2
# ═════════════════════════════════════════════════════════════════════════

# ── Escena 6 · ¿Cómo llegamos? ────────────────────────────────────────────
ESC[0] = 'Escena 6 · ¿Cómo llegamos y salimos de la UNAL?'
transicion('05', '¿Cómo llegamos y salimos de la UNAL?', '#7f1d1d', FR[-1]['els'])
for k in range(16):   # el bus cruza, Andrés pedalea, Valen camina
    t = k / 15
    els = cielo_campus(nubes_dx=k * 3) + [grano()] + titulo_escena('05', '¿Cómo llegamos y salimos de la UNAL?', '#7f1d1d')
    els += pj('valen', lerp(1156, 876, t), C - 20, 0.9, paso=k % 4, mira=-1)
    els += bus_articulado(lerp(-620, 900, t), 556 - (2 if k % 2 else 0), k * 40)
    bx = lerp(-320, 420, t)
    els += bici(bx, 623, k * 55) + pj('andres', bx + 80, 637 - (k % 2) * 2, 0.85, sin_mochila=True, sombra=False)
    F(els, 1, nar('¿Y cómo llegamos? La gran mayoría lo hace en transporte público, a pie o en bicicleta.') if k == 0 else '')
F(els, 14, '', True)

modos = [(45.3, 'TransMilenio', '#dc2626'), (15.5, 'Caminata', '#15803d'), (12.4, 'Motocicleta', '#f97316'), (8.1, 'Bicicleta', '#0f766e'),
         (6.7, 'SITP', '#2563eb'), (5.3, 'Auto conductor', '#64748b'), (2.0, 'Scooter / patineta', '#0ea5e9'), (1.9, 'Bus / Flota', '#7c3aed'),
         (1.7, 'Apps (Uber, Didi…)', '#a16207'), (1.2, 'Auto acompañante', '#94a3b8'), (0.1, 'Taxi', '#eab308')]
base6 = kraft() + [grano()] + titulo_escena('05', 'Partición modal: los 11 modos', '#7f1d1d')


def particion(n_lleno, pr, extra):
    els = list(base6)
    for i, (v, et, c) in enumerate(modos):
        p = 1 if i < n_lleno else (pr if i == n_lleno else 0.0001)
        els += barra_h(330, 122 + i * 40, 560, v, 45.3, c, et, p, 280, 30, size=20, mostrar_valor=i < n_lleno or (i == n_lleno and pr >= 1))
    return els + extra


# las barras crecen una tras otra (las primeras con más pasos)
primero = True
for i in range(len(modos)):
    pasos = [0.5, 1.0] if i < 5 else [1.0]
    for pr in pasos:
        F(particion(i, pr, pj('santi', 1135, K, 0.9, mira=-1, brazo='senala', boca='o' if pr < 1 else 'sonrisa')), 1,
          nar('TransMilenio lidera con el 45,3 % de los viajes. Le siguen la caminata con 15,5 %, la moto con 12,4 %, la bicicleta con 8,1 % y el SITP con 6,7 %. El carro como conductor apenas llega al 5,3 %.') if primero else '')
        primero = False
bloque(lambda b, c, i, p, k: particion(11, 1, pj('santi', 1135, K, 0.9, mira=-1, brazo='senala' if k < 4 else None, boca=b, cabeza=c, inclina=i, parpadeo=p)), None, 4, 2)

base6b = kraft('#fef9c3') + [grano()] + titulo_escena('05', 'Más sostenibles que el promedio de la ciudad', '#7f1d1d')


def sostenible(pr, card=None, extra=None):
    els = list(base6b)
    els += barra_v(170, 520, 180, 310, 79.4, 79.4, '#15803d', 'UNAL 2026-II', pr, size=26)
    els += barra_v(450, 520, 180, 310, 69.7, 79.4, '#94a3b8', 'Bogotá–Región 2023', pr, size=26)
    if card:
        els += cifra(760, 160 + card[0], 460, '79,4%', 'de los viajes en modos sostenibles: transporte público, a pie y en bici o micromovilidad', '#15803d', 2 + card[1], 64, 20)
    return els + (extra or [])


for k, pr in enumerate(CRECE):
    F(sostenible(pr), 1, nar('Sumando transporte público, caminata, bicicleta y micromovilidad, el 79,4 % de los viajes son sostenibles: más que el 69,7 % de Bogotá–Región en 2023.') if k == 0 else '')
for dy, dr in entrada(3, 300):
    F(sostenible(1, (dy, dr)), 1)
for k in range(5):   # Valen salta de alegría
    F(sostenible(1, (0, 0), pj('valen', 990, K, 0.85, brazo='arriba', boca='grande', salto=[0, 28, 38, 18, 0][k])), 1)
bloque(lambda b, c, i, p, k: sostenible(1, (0, 0), pj('valen', 990, K, 0.85, brazo='arriba' if k < 2 else None, boca=b, cabeza=c, inclina=i, parpadeo=p)), None, 4, 2)

base6c = kraft('#fce7f3') + [grano()] + titulo_escena('05', '¿Quién se mueve de forma sostenible?', '#7f1d1d')
tarjs = [(60, 150, '82,9%', 'de los viajes de las mujeres son sostenibles', '#db2777', -2),
         (60, 400, '76,9%', 'de los viajes de los hombres son sostenibles', '#2563eb', 1.5),
         (470, 150, '83,9%', 'de los viajes de pregrado son sostenibles', '#15803d', 1.5),
         (470, 400, '44,8%', 'de los docentes viaja al campus en carro', '#b45309', -1.5)]


def quienes(n, ult=(0, 0), vb='sonrisa', pb='sonrisa', vc=0, pc=0, p=False):
    els = list(base6c)
    for j in range(n):
        x, y, v, et, c, r = tarjs[j]
        d = ult if j == n - 1 else (0, 0)
        els += cifra(x, y + d[0], 360, v, et, c, r + d[1], 60, 22)
    return els + pj('valen', 990, K, 1.0, boca=vb, cabeza=vc, parpadeo=p) + pj('profe', 1160, K, 1.0, mira=-1, boca=pb, cabeza=pc)


for j in range(4):
    for k, (dy, dr) in enumerate(entrada(3, 280)):
        F(quienes(j + 1, (dy, dr), 'o' if j < 3 else 'sonrisa', 'o' if j == 3 else 'sonrisa'), 1,
          nar('Las mujeres viajan más en modos sostenibles: 82,9 % frente a 76,9 % de los hombres. En pregrado la cifra llega al 83,9 %, mientras que el 44,8 % de los docentes llega en carro.') if j == 0 and k == 0 else '')
    F(quienes(j + 1), 8, '', True)
for k in range(4):   # se responden el uno al otro
    b, c, _ = HABLA[k]
    F(quienes(4, vb=b if k < 2 else 'sonrisa', vc=c if k < 2 else 0, pb=b if k >= 2 else 'sonrisa', pc=c if k >= 2 else 0), 2)
F(quienes(4), 10, '', True)

# ── Escena 7 · ¿Cuánto duran nuestros viajes? ────────────────────────────
ESC[0] = 'Escena 7 · ¿Cuánto duran nuestros viajes?'
transicion('06', '¿Cuánto duran nuestros viajes?', '#0f766e', quienes(4))


def paradero(k, minutos, boca='plana', p=False, cartas=()):
    els = cielo_campus(edificio=False) + [grano()] + titulo_escena('06', '¿Cuánto duran nuestros viajes?', '#0f766e')
    els += [caja(120, 300, 14, C - 300, 'background:#475569'), caja(70, 270, 120, 70, f'background:#2563eb;border:3px solid {TINTA};border-radius:10px'),
            texto(70, 288, 120, 'PARADERO', 18, '#ffffff', 900, 'center', font=PO)]
    # Santi zapatea de impaciencia
    els += pj('santi', 250, C, 1.0, boca=boca, parpadeo=p, paso=(0 if k % 2 else 2) if k >= 0 else None, mira=1)
    els += reloj(620, 300, 105, 6 + minutos // 60, minutos % 60)
    for j, d in enumerate(cartas):
        if j == 0:
            els += cifra(820, 140 + d[0], 400, '55,3 min', 'dura en promedio cada trayecto', '#0f766e', 2 + d[1], 60, 22)
        else:
            els += cifra(820, 380 + d[0], 400, '33,1%', 'de los trayectos supera la hora', '#7f1d1d', -1.5 + d[1], 60, 22)
    return els


for k in range(14):
    F(paradero(k, k * 5, 'plana' if k < 7 else 'triste', k == 9), 1,
      nar('El viaje promedio dura 55,3 minutos, y uno de cada tres trayectos supera la hora: más de dos horas al día solo en desplazarse.') if k == 0 else '')
for dy, dr in entrada(3, 280):
    F(paradero(-1, 70, 'triste', cartas=[(dy, dr)]), 1)
for dy, dr in entrada(3, 280):
    F(paradero(-1, 70, 'o', cartas=[(0, 0), (dy, dr)]), 1)
for k in range(3):
    F(paradero(-1, 70 + k * 5, 'triste', k == 1, cartas=[(0, 0), (0, 0)]), 6, '', k != 1)

dur = [(120.2, 'Bus / Flota', '#7c3aed'), (70.3, 'TransMilenio', '#dc2626'), (62.5, 'SITP', '#2563eb'), (50.2, 'Motocicleta', '#f97316'),
       (35.3, 'Bicicleta', '#0f766e'), (22.6, 'Caminata', '#15803d')]
base7 = kraft('#ccfbf1') + [grano()] + titulo_escena('06', 'Minutos promedio por modo', '#0f766e')


def duraciones(pr, extra):
    els = list(base7)
    for i, (v, et, c) in enumerate(dur):
        els += barra_h(330, 140 + i * 68, 600, v, 120.2, c, et, pr, 260, 42, txt=f'{v:.1f} min'.replace('.', ','), size=24)
    return els + extra


for k, pr in enumerate(CRECE):
    F(duraciones(pr, pj('andres', 1150, K, 0.75, mira=-1, boca='o')), 1,
      nar('Los tiempos cambian mucho según el modo: en bus intermunicipal el promedio es de 120,2 minutos, mientras que caminando son 22,6.') if k == 0 else '')
bloque(lambda b, c, i, p, k: duraciones(1, pj('andres', 1150, K, 0.75, mira=-1, boca=b, cabeza=c, inclina=i, parpadeo=p, brazo='senala' if k < 3 else None)), None, 4, 2)

base7b = kraft('#ccfbf1') + [grano()] + titulo_escena('06', 'La distancia también es desigual', '#0f766e')


def desigual(cards, k, lb='triste', sb='plana', lc=0, sc=0, p=False):
    els = list(base7b)
    if len(cards) >= 1:
        els += cifra(60, 150 + cards[0][0], 560, '104,2 vs. 51,8 min', 'desde los municipios de la Sabana frente a Bogotá: +52,4 minutos por trayecto', '#7f1d1d', -2 + cards[0][1], 52, 22)
    if len(cards) >= 2:
        els += cifra(660, 150 + cards[1][0], 560, '68,6 vs. 55,7 min', 'estratos 1–2 frente a estratos 5–6', '#0f766e', 2 + cards[1][1], 52, 22)
    return els + pj('luz', 338, K, 0.95, boca=lb, cabeza=lc, parpadeo=p) + bus_zonal(520 + (k % 2) * 2, K - 132, k * 40) + pj('santi', 938, K, 0.95, mira=-1, boca=sb, cabeza=sc)


for k, (dy, dr) in enumerate(entrada(3, 300)):
    F(desigual([(dy, dr)], k), 1, nar('Quien viene de la Sabana tarda 104,2 minutos en promedio, 52,4 más que quien viene desde Bogotá. Y los estratos 1 y 2 tardan 68,6 minutos, frente a 55,7 en los estratos 5 y 6.') if k == 0 else '')
for k in range(4):
    b, c, _ = HABLA[k]
    F(desigual([(0, 0)], k, b, lc=c), 2)
F(desigual([(0, 0)], 0), 12, '', True)
for k, (dy, dr) in enumerate(entrada(3, 300)):
    F(desigual([(0, 0), (dy, dr)], k), 1)
for k in range(4):
    b, c, _ = HABLA[k]
    F(desigual([(0, 0), (0, 0)], k, sb=b, sc=c), 2)
F(desigual([(0, 0), (0, 0)], 0), 12, '', True)

# ── Escena 8 · ¿Desde dónde venimos? ─────────────────────────────────────
ESC[0] = 'Escena 8 · ¿Desde dónde viene la comunidad UNAL?'
transicion('07', '¿Desde dónde viene la comunidad UNAL?', '#0369a1', desigual([(0, 0), (0, 0)], 0))
import mapa_bogota as MB
PZ, _ = MB.piezas()
MS, MX, MY = 13.4, 66, 120            # px por km y origen del mapa (recorte grande parado frente a la cartelera)
ETQ = {'Teusaquillo': (-1.2, 1.9), 'Engativá': (0.2, -0.6), 'Suba': (0, 0), 'Kennedy': (0.3, 0), 'Fontibón': (0.3, 0.6), 'Bosa': (0, 0)}
ORDEN = sorted(PZ, key=lambda n: (PZ[n]['c'][1], PZ[n]['c'][0]))   # caen de norte a sur
TOP6 = [('Teusaquillo', 20.5), ('Engativá', 11.0), ('Suba', 10.5), ('Kennedy', 9.6), ('Fontibón', 6.2), ('Bosa', 5.0)]
COL6 = ['#9a3412', '#c2410c', '#ea580c', '#f97316', '#fb923c', '#fdba74']
TXT6 = ['#ffffff', '#ffffff', '#ffffff', '#1c1917', '#1c1917', '#1c1917']
NEUTRO = ['#efe8d2', '#e3dcc2']
UX, UY = MX + MB.UNAL[0] * MS, MY + MB.UNAL[1] * MS
RADIOS = [(2, '2 km'), (5, '5 km'), (10, '10 km')]
TODAS = {n: 0 for n in ORDEN}


def mapa(vis=TODAS, pintadas=0, alza=None, anillos=(1, 1, 1), pin=0, barras=None, cards=()):
    """vis: {localidad: dy de caída}; pintadas: cuántas del top 6 llevan color; alza: (i, dy) la que se levanta;
    anillos: escala 0..1 de cada anillo (None = sin pin aún); barras: (n, prog de la última)."""
    o = kraft('#fff7ed') + [grano()] + titulo_escena('07', '¿Desde dónde viene la comunidad UNAL?', '#0369a1')
    top = {n: j for j, (n, _) in enumerate(TOP6)}
    g = ''
    for idx, nom in enumerate(ORDEN):
        if nom not in vis:
            continue
        dy = vis[nom]
        j = top.get(nom)
        fill = COL6[j] if j is not None and j < pintadas else NEUTRO[idx % 2]
        if alza and j == alza[0]:
            dy += alza[1]
        pts = ' '.join(f'{MX + x * MS:.1f},{MY + y * MS + dy:.1f}' for x, y in PZ[nom]['pts'])
        g += f'<polygon points="{pts}" fill="{fill}" stroke="#fffdf5" stroke-width="1.6" stroke-linejoin="round"/>'
    etq = ''
    for idx, nom in enumerate(ORDEN):   # nombres encima de todo, con halo blanco
        j = top.get(nom)
        if nom in vis and j is not None and j < pintadas:
            cx, cy = PZ[nom]['c']
            ex, ey = ETQ.get(nom, (0, 0))
            cx, cy = cx + ex, cy + ey
            dy = vis[nom] + (alza[1] if alza and j == alza[0] else 0)
            for capa in ('fill="#fffdf5" stroke="#fffdf5" stroke-width="4" stroke-linejoin="round"', 'fill="#1c1917"'):
                etq += (f'<text x="{MX + cx * MS:.1f}" y="{MY + cy * MS + dy + 5:.1f}" font-size="14" font-weight="900" '
                        f'font-family="Poppins, sans-serif" text-anchor="middle" {capa}>{PZ[nom]["corto"]}</text>')
    pie_x = MX + min(PZ['Usme']['pts'], key=lambda p: -p[1])[0] * MS
    o.append(caja(pie_x - 70, 664, 140, 14, 'background:rgba(0,0,0,0.16);border-radius:50%'))
    o.append(svg(g, estilo='filter:drop-shadow(1px 3px 2px rgba(0,0,0,0.22))'))
    # anillos de distancia (a escala) alrededor del campus
    if anillos is not None:
        a = ''
        for (r_km, et), e in zip(RADIOS, anillos):
            if e <= 0:
                continue
            r = r_km * MS * e
            a += f'<circle cx="{UX:.1f}" cy="{UY:.1f}" r="{r:.1f}" fill="rgba(3,105,161,0.05)" stroke="#0369a1" stroke-width="2.4" stroke-dasharray="8 6"/>'
            if e >= 1:
                a += (f'<text x="{UX + r * 0.7 + 4:.1f}" y="{UY - r * 0.7 - 4:.1f}" font-size="14" font-weight="900" '
                      f'font-family="Poppins, sans-serif" fill="#0369a1">{et}</text>')
        o.append(svg(a))
        o += [caja(UX - 11, UY - 11 - pin, 22, 22, f'background:#7f1d1d;border:3px solid #fffdf5;border-radius:50%;{SOMBRA}'),
              texto(UX + 14, UY - 30 - pin, 80, 'UNAL', 17, '#7f1d1d', 900, 'left', font=PO,
                    extra='background:rgba(255,255,255,0.92);border-radius:8px;padding:0 6px')]
    if etq:
        o.append(svg(etq))
    o.append(texto(400, 540, 400, 'Mapa esquemático de las localidades · anillos a escala', 15, '#78716c', 700, 'left'))
    # ranking de localidades
    if barras:
        n, pr = barras
        o.append(texto(400, 128, 420, 'Viajes según localidad de origen', 22, '#0369a1', 900, 'left', font=PO))
        for j in range(n):
            nom, v = TOP6[j]
            o += barra_h(560, 178 + j * 58, 190, v, 20.5, COL6[j], nom, pr if j == n - 1 else 1, w_et=150, alto=34, size=21)
    for j, d in enumerate(cards):
        if j == 0:
            o += cifra(860, 140 + d[0], 370, '7,7 km', 'distancia promedio en línea recta hasta el campus', '#0369a1', 2 + d[1], 60, 22)
        else:
            o += cifra(860, 380 + d[0], 370, '34,8% · 29,6%', 'a 5 km o menos · a más de 10 km', '#7f1d1d', -1.5 + d[1], 44, 22)
    return o


# 1) las 19 localidades caen como recortes, de dos en dos, de norte a sur
T_CAE = N_CAIDA
for f in range((len(ORDEN) + 1) // 2 + T_CAE):
    vis = {}
    for j, nom in enumerate(ORDEN):
        t0 = j // 2
        if f >= t0:
            vis[nom] = -110 * (1 - suave((f - t0 + 1) / T_CAE))
    F(mapa(vis, anillos=None), 1, nar('Teusaquillo, la localidad del campus, genera el 20,5 % de los viajes; le siguen Engativá, Suba, Kennedy, Fontibón y Bosa. La distancia promedio es de 7,7 kilómetros: el 34,8 % vive a 5 kilómetros o menos, y el 29,6 % a más de 10.') if f == 0 else '')
F(mapa(anillos=None), 3)
# 2) cae el pin del campus y crecen los anillos de 2, 5 y 10 km
for f in range(1, N_CAIDA + 1):
    F(mapa(anillos=(0, 0, 0), pin=110 * (1 - suave(f / N_CAIDA))), 1)
for f in range(12):
    esc_ = tuple(suave((f + 1 - 2 * r) / 6) for r in range(3))
    F(mapa(anillos=esc_), 1)
F(mapa(), 4)
# 3) cada localidad del top 6 se levanta, se pinta y su barra crece al lado
for j in range(6):
    for f, (lev, pr) in enumerate(((-6, 0.15), (-12, 0.4), (-14, 0.65), (-8, 0.88), (-2, 1.03), (0, 1.0))):
        F(mapa(pintadas=j + (1 if f >= 1 else 0), alza=(j, lev), barras=(j + 1, pr)), 1)
    F(mapa(pintadas=j + 1, barras=(j + 1, 1)), 3 if j < 5 else 6)
FIN_MAPA = dict(pintadas=6, barras=(6, 1))
for dy, dr in entrada(3, 280):
    F(mapa(**FIN_MAPA, cards=[(dy, dr)]), 1)
F(mapa(**FIN_MAPA, cards=[(0, 0)]), 10, '', True)
for dy, dr in entrada(3, 280):
    F(mapa(**FIN_MAPA, cards=[(0, 0), (dy, dr)]), 1)
F(mapa(**FIN_MAPA, cards=[(0, 0), (0, 0)]), 20, '', True)

base8b = kraft('#e0f2fe') + [grano()] + titulo_escena('07', 'La distancia decide el modo', '#0369a1')


def decide(k, cards, vb='sonrisa', vc=0):
    els = list(base8b)
    if len(cards) >= 1:
        els += cifra(60, 160 + cards[0][0], 520, '71,7%', 'camina cuando vive a menos de 2 km', '#15803d', -2 + cards[0][1], 64, 24)
    if len(cards) >= 2:
        els += cifra(660, 160 + cards[1][0], 540, '74,7%', 'usa transporte público cuando vive a más de 10 km', '#dc2626', 2 + cards[1][1], 64, 24)
    t = min(1, k / (N_BUS - 1))
    return els + pj('valen', lerp(158, 338, eio(t)), K, 0.95, paso=k % 4 if t < 1 else None, boca=vb, cabeza=vc) + bus_articulado(lerp(1300, 560, eio(t)), K - 144, k * 40 if t < 1 else 0)


N_BUS = n_pasos(740, V_VEH)


for k in range(N_BUS):
    F(decide(k, []), 1, nar('Por debajo de 2 kilómetros domina la caminata, con 71,7 %; a más de 10 kilómetros, el transporte público llega al 74,7 %.') if k == 0 else '')
for dy, dr in entrada(3, 280):
    F(decide(999, [(dy, dr)], 'o'), 1)
for dy, dr in entrada(3, 280):
    F(decide(999, [(0, 0), (dy, dr)], 'o'), 1)
for k in range(4):
    b, c, _ = HABLA[k]
    F(decide(999, [(0, 0), (0, 0)], b, c), 2)
F(decide(999, [(0, 0), (0, 0)]), 14, '', True)

# ── Escena 9 · Seguridad e iluminación ───────────────────────────────────
ESC[0] = 'Escena 9 · Percepción, seguridad y movilidad interna'
transicion('08', 'Seguridad e iluminación', '#431407', decide(999, [(0, 0), (0, 0)]))
noche = cielo_campus(noche=True) + [grano(True)]


def calle(xl, k, boca, cards=(), mira=1, paso=None, parp=False, farola_on=True):
    els = noche + farola(240, 270, True) + farola(860, 270, False) + [texto(780, 230, 260, 'PUNTO OSCURO', 26, '#fb923c', 900, 'center', font=PO)]
    els += pj('luz', xl + 40, C, 1.0, paso=paso, boca=boca, mira=mira, parpadeo=parp)
    for j, d in enumerate(cards):
        if j == 0:
            els += cifra(40, 40 + d[0], 380, '86,9%', 'se mueve a pie dentro del campus', '#15803d', -1.5 + d[1], 50, 20, '#ecfdf5')
        elif j == 1:
            els += cifra(460, 40 + d[0], 420, '38,3%', 'desaprueba la iluminación (42,9% de las mujeres y 35,8% de los hombres)', '#c2410c', 1.5 + d[1], 50, 20)
    return els


N_LUZ = n_pasos(600)
for k in range(N_LUZ):   # Luz camina de la zona iluminada al punto oscuro; al final duda y mira atrás
    t = k / (N_LUZ - 1)
    F(calle(lerp(100, 700, eio(t)), k, 'sonrisa' if t < 0.6 else 'triste', paso=k % 4), 1,
      nar('Dentro del campus, el 86,9 % se mueve a pie. Pero de noche aparecen los puntos oscuros: el 38,3 % desaprueba la iluminación, y entre las mujeres la cifra sube a 42,9 %. Además, el 26,9 % desaprueba la seguridad en accesos y porterías.') if k == 0 else '')
F(calle(700, 0, 'o', mira=-1), 4)
F(calle(700, 0, 'triste', mira=1), 4)
F(calle(700, 0, 'o', mira=-1), 3)
for dy, dr in entrada(3, 260):
    F(calle(700, 0, 'triste', [(dy, dr)], mira=-1), 1)
F(calle(700, 0, 'triste', [(0, 0)], mira=-1), 10, '', True)
for dy, dr in entrada(3, 260):
    F(calle(700, 0, 'triste', [(0, 0), (dy, dr)], mira=-1), 1)
F(calle(700, 0, 'triste', [(0, 0), (0, 0)], mira=-1), 20, '', True)
F(calle(700, 0, 'triste', [(0, 0), (0, 0)], mira=-1, parp=True), 2)
porterias = lambda d, b='triste': noche + farola(240, 270, True) + farola(860, 270, False) + pj('luz', 740, C, 1.0, boca=b, mira=-1) + cifra(380, 120 + d[0], 520, '26,9%', 'desaprueba la seguridad en accesos y porterías', '#c2410c', -1 + d[1], 60, 22)
for dy, dr in entrada(3, 280):
    F(porterias((dy, dr)), 1)
F(porterias((0, 0)), 24, '', True)

# ── Escena 10 · Propuestas ───────────────────────────────────────────────
ESC[0] = 'Escena 10 · Hoja de ruta: 4 ejes de ingeniería'
transicion('09', 'Hoja de ruta: 4 ejes', '#102a1d', porterias((0, 0)))
base10 = kraft('#102a1d') + [grano()] + titulo_escena('09', '4 ejes para transformar la movilidad en la UNAL', '#102a1d')


def prioridad(d=(0, 0), vb='sonrisa', vc=0, lb='sonrisa', salto=0, p=False):
    return base10 + cifra(290, 200 + d[0], 700, 'Prioridad #1', 'Senderos peatonales e iluminación: el 46% la eligió en primer lugar', '#102a1d', -1.5 + d[1], 64, 26, '#fef08a') + \
        pj('valen', 180, K, 1.0, brazo='arriba', boca=vb, cabeza=vc, parpadeo=p, salto=salto) + pj('luz', 1100, K, 1.0, mira=-1, brazo='saluda', boca=lb, salto=salto)


for k, (dy, dr) in enumerate(entrada(5, 360)):
    F(prioridad((dy, dr), 'o', lb='o'), 1, nar('Cuando preguntamos qué hacer primero, la comunidad fue clara: senderos peatonales e iluminación, elegida como primera prioridad por el 46 %. Con los datos proponemos cuatro ejes.') if k == 0 else '')
for s_ in (16, 26, 12, 0):
    F(prioridad(vb='grande', lb='grande', salto=s_), 1)
bloque(lambda b, c, i, p, k: prioridad(vb=b, vc=c, p=p), None, 4, 2)

ejes = [
    ('1. Iluminación y género', 'Senderos iluminados y pasos seguros en las calles 26, 45 y 53', '#fef08a', '#102a1d'),
    ('2. Bici y BiciRun', '32,2% tiene bici en casa, pero solo el 10,1% de los viajes se hace en bici o micromovilidad: ciclorrutas y biciparqueaderos', '#d8f3dc', '#15803d'),
    ('3. Carpooling y horarios', 'App de carro compartido y horarios escalonados para el pico de las 07:00', '#ffedd5', '#c2410c'),
    ('4. Integración regional', 'Tarifa e integración con TransMilenio para quienes tardan 104,2 min desde la Sabana', '#e0f2fe', '#0369a1'),
]
narr_ejes = ['Uno: iluminación LED y seguridad con enfoque de género en los accesos.',
             'Dos: infraestructura para la bicicleta y un BiciRun renovado, porque muchos tienen bici pero pocos la usan para venir.',
             'Tres: carro compartido y horarios escalonados para aliviar el pico de la mañana.',
             'Cuatro: integración regional y tarifaria para quienes vienen de lejos.']


def tablero(n, d=(0, 0)):
    els = list(base10)
    for j in range(n):
        x = 80 + (j % 2) * 585
        y = 124 + (j // 2) * 230 + (d[0] if j == n - 1 else 0)
        nom, desc, fondo, col = ejes[j]
        rot = [-1.2, 1.2, 1, -1][j] + (d[1] if j == n - 1 else 0)
        els += tarjeta(x, y, 535, 200, fondo, rot) + [texto(x + 26, y + 20, 485, esc(nom), 28, col, 900, 'left', rot),
                                                      texto(x + 26, y + 68, 485, esc(desc), 21, '#1f2933', 700, 'left', rot, CS, 1.3)]
    return els


for i in range(4):
    for k, (dy, dr) in enumerate(entrada(3, 320)):
        F(tablero(i + 1, (dy, dr)), 1, nar(narr_ejes[i]) if k == 0 else '')
    F(tablero(i + 1), 24, '', True)

# ── Escena 11 · Cierre ───────────────────────────────────────────────────
ESC[0] = 'Escena 11 · Cierre y créditos'
fondo11 = cielo_campus(edificio=False) + [grano()]
grupo5 = ['santi', 'valen', 'profe', 'luz', 'andres']


def cierre(dy_cartel, k, entrando=None):
    els = list(fondo11) + tarjeta(240, 70 + dy_cartel, 800, 150, '#fffbeb', -1.5) + \
        [texto(260, 100 + dy_cartel, 760, '¡Muévete seguro,<br>muévete sostenible!', 44, '#102a1d', 900, 'center', -1.5, CS, 1.1)]
    for i, p in enumerate(grupo5):
        x = 120 + i * 210
        if entrando is not None:
            x = lerp(x - 700 + i * 60, x, eio(min(1, entrando)))
        salta = 22 if (entrando is None and (i + k) % 2 == 0) else 0
        quieto = entrando is None
        els += pj(p, x + 38, C, 0.95, salto=salta, brazo='saluda' if quieto and (i + k) % 2 == 0 else None,
                       boca='grande' if quieto and (i + k) % 2 == 0 else 'sonrisa', paso=(k + i) % 4 if entrando is not None and entrando < 1 else None)
    return els


N_CIERRE = n_pasos(700)
for k in range(N_CIERRE):
    F(cierre(-420, k, k / (N_CIERRE - 1)), 1, nar('Una ciudad universitaria más segura y sostenible se construye con datos. ¡Gracias!') if k == 0 else '')
for k, (dy, dr) in enumerate(entrada(3, 300)):
    F(cierre(dy, 0), 1)
for k in range(8):
    F(cierre(0, k), 3)
F(cierre(0, 0), 10, '', True)
F(kraft('#102a1d') + [grano(),   # créditos: todo dentro de la cartelera (x 28–1252, y 104–574)
    texto(70, 124, 1140, 'Video de divulgación · Encuesta Origen–Destino UNAL 2026-II', 30, '#facc15', 900, 'center'),
    texto(70, 176, 1140, 'Grupo 2 · Ingeniería de Transporte · Universidad Nacional de Colombia, Sede Bogotá', 21, '#ffffff', 700, 'center'),
    texto(160, 222, 960, 'Juan Pablo Pinilla Espitia<br>Camilo Andrés Taimal Galindres<br>Johan Stiven Montoya Carrillo<br>Jael Santiago Salamanca Gomez<br>Arley Antonio Roberto Triana', 28, '#ffffff', 800, 'center'),
    texto(70, 420, 1140, 'Docente: PhD. Iván Serrano', 24, '#d8f3dc', 800, 'center'),
    texto(110, 466, 1060, 'Fuente: EOD UNAL 2026-II expandida con DNPE/OPE 2026-1 · Cartilla de Movilidad UNAL Sede Bogotá (Grupo 2)', 17, '#d8f3dc', 700, 'center'),
    texto(70, 530, 1140, 'Animación stop motion de papel recortado · personajes originales', 15, '#9ca3af', 700, 'center')], 84, nar('(Créditos en pantalla.)'))

# ═════════════════════════════════════════════════════════════════════════
#  Ajuste de tiempos y salida
# ═════════════════════════════════════════════════════════════════════════
PALABRAS_SEG = 2.8


def ajustar(FR):
    """Cada tramo con narración dura al menos lo que toma leerla; lo que falte se reparte en sus pausas."""
    import narracion_tts as N
    inicios = [i for i, f in enumerate(FR) if 'NARRACIÓN:' in f['notas']] + [len(FR)]
    assert len(inicios) - 1 == len(N.HABLADO), (len(inicios) - 1, len(N.HABLADO))
    for j, (a, b) in enumerate(zip(inicios, inicios[1:])):
        txt = FR[a]['notas'].split('NARRACIÓN:')[1]
        hab = N.HABLADO[j]
        FR[a]['hablado'] = hab
        if hab:
            FR[a]['notas'] = FR[a]['notas'].split('NARRACIÓN:')[0] + 'NARRACIÓN: ' + hab
        seg = N.segundos(hab) + N.MARGEN if hab else len(txt.split()) / PALABRAS_SEG + 0.8
        necesario = math.ceil(seg * FPS)
        actual = sum(f['exp'] for f in FR[a:b])
        falta = necesario - actual
        if falta <= 0:
            continue
        pausas = [f for f in FR[a:b] if f['estira']] or [FR[b - 1]]
        for j, f in enumerate(pausas):
            f['exp'] += falta // len(pausas) + (1 if j < falta % len(pausas) else 0)


def _labios_audio():
    from comun.audio import leer_mono
    return leer_mono(AUDIO) if AUDIO else (None, None)


_VOZ, _SR = (None, None) if PASADA1 else _labios_audio()


def labios_desde_audio(t0, cuadros, desde=0.0):
    """Igual que labiosDesdeAudio de la página: sigue las sílabas (0 cerrada, 1 entreabierta, 2 abierta)."""
    from comun import labios
    return labios.labios(_VOZ, _SR, FPS, desde, cuadros, t0) if _VOZ is not None else None


def salida(FRP, parte, titulo, t0=0):
    k = 0
    diaps = []
    for i, f in enumerate(FRP):
        el = {}
        for z, h_ in enumerate(f['els'], 1):
            k += 1
            el['e' + format(k, 'x').rjust(5, '0')] = {'z': z, 'h': h_}
        diaps.append({'bg': '#ffffff', 'notas': (f'Parte {parte} · fotograma {i + 1}. ' + f['notas']).strip(), 'exp': f['exp'], 'el': el})
    tot_p = sum(f['exp'] for f in FRP)
    lab = labios_desde_audio(t0, tot_p)
    obj = {'formato': 'presentaciones-v1', 'titulo': titulo, 'tema': 'claro',
           'anim': {'fps': FPS, 'exp': 2, 'bucle': False, 'vib': 2, **({'labios': lab} if lab else {})}, 'diapositivas': diaps}
    SALIDA.mkdir(exist_ok=True)
    ruta = SALIDA / f'EOD_UNAL_Parte{parte}de4.json'
    json.dump(obj, open(ruta, 'w'), ensure_ascii=False, separators=(',', ':'))
    tot = sum(f['exp'] for f in FRP)
    mov = sum(1 for f in FRP if f['exp'] <= 3)
    print(f'Parte {parte}: {len(FRP)} fotogramas ({mov} de movimiento) · {tot / FPS:.1f} s · {os.path.getsize(ruta) / 1e6:.2f} MB · {FRP[0]["esc"]} → {FRP[-1]["esc"]}')
    return tot


ajustar(FR)
# Tope de 5:00: si sobra tiempo, se recortan primero las pausas que exceden lo que pide la voz
TOPE = 5 * 60 * FPS - 6


def recortar(FR):
    import narracion_tts as N
    inicios = [i for i, f in enumerate(FR) if 'NARRACIÓN:' in f['notas']] + [len(FR)]
    total = sum(f['exp'] for f in FR)
    for _ in range(60):
        if total <= TOPE:
            break
        for j, (a, b) in enumerate(zip(inicios, inicios[1:])):
            hab = N.HABLADO[j]
            nec = math.ceil(((N.segundos(hab) + N.MARGEN) if hab else 3.0) * FPS)
            act = sum(f['exp'] for f in FR[a:b])
            for f in FR[a:b]:
                if total <= TOPE or act <= nec:
                    break
                if f['estira'] and f['exp'] > 6:
                    f['exp'] -= 1; act -= 1; total -= 1
        else:
            continue
    return total


# ── Sincronización con el audio real: cada frase del guion empieza en el cuadro en que suena ──
FRASES = json.load(open(AQUI / 'frases.json'))      # [(inicio, fin) s] de las 33 frases
AUDIO_FIN = 285.912
EST_MIN = 2                                                   # ninguna pausa queda por debajo de 2 cuadros


def sincronizar(FR):
    t0 = round(FRASES[0][0] * FPS)
    if t0 > 0 and 'NARRACIÓN:' in FR[0]['notas']:   # la voz arranca un poco después: cuadro previo quieto
        FR.insert(0, dict(FR[0], notas='', exp=t0, estira=False))
    narr = [i for i, f in enumerate(FR) if 'NARRACIÓN:' in f['notas']]
    assert len(narr) == len(FRASES) + 1, (len(narr), len(FRASES))
    pre = sum(f['exp'] for f in FR[:narr[0]])
    # anclas: comienzo de cada frase + anclas internas (p. ej. una burbuja que debe salir con su línea)
    anclas = {i: round(a * FPS) for i, (a, _) in zip(narr, FRASES)}
    anclas.update({i: round(f['ancla'] * FPS) for i, f in enumerate(FR) if 'ancla' in f})
    inicios = sorted(anclas) + [narr[-1]]
    objetivo = [anclas[i] for i in sorted(anclas)]

    def minimo(a, b):
        return sum(f['exp'] for f in FR[a:b] if not f['estira']) + max(EST_MIN, sum(f.get('min', EST_MIN) for f in FR[a:b] if f['estira']))
    # créditos: medio segundo después de que termina la voz, o cuando acabe la animación del cierre
    objetivo.append(max(round((AUDIO_FIN + 0.5) * FPS), objetivo[-1] + minimo(inicios[-2], narr[-1])))
    cred = sum(f['exp'] for f in FR[narr[-1]:])
    total = min(objetivo[-1] + cred, 5 * 60 * FPS)
    objetivo.append(total)
    tramos = list(zip(inicios, inicios[1:] + [len(FR)]))
    informe = []
    corr = 0   # cuadros que un tramo se pasó y que el siguiente debe absorber (no debería pasar)
    for j, (a, b) in enumerate(tramos):
        necesita = objetivo[j + 1] - objetivo[j] - corr
        fijo = sum(f['exp'] for f in FR[a:b] if not f['estira'])
        est = [f for f in FR[a:b] if f['estira']]
        if not est:
            FR[b - 1]['estira'] = True; est = [FR[b - 1]]; fijo -= FR[b - 1]['exp']
        libre = necesita - fijo
        mins = [f.get('min', EST_MIN) for f in est]
        if libre < sum(mins):
            informe.append((j, (sum(mins) - libre) / FPS))
            libre = sum(mins)
        # repartir lo libre entre las pausas, en proporción a lo que ya duraban
        pesos = [f['exp'] for f in est]; tp = sum(pesos)
        asign = [max(m, int(libre * p / tp)) for m, p in zip(mins, pesos)]
        resto = libre - sum(asign)
        k = 0
        while resto != 0 and k < 100000:
            i = k % len(asign)
            if resto > 0: asign[i] += 1; resto -= 1
            elif asign[i] > mins[i]: asign[i] -= 1; resto += 1
            k += 1
        for f, v in zip(est, asign):
            f['exp'] = v
        real = sum(f['exp'] for f in FR[a:b])
        corr = real - (objetivo[j + 1] - objetivo[j] - corr)
    return pre, informe, sum(f['exp'] for f in FR)


if PASADA1:
    from collections import Counter
    narr = [i for i, f in enumerate(FR) if 'NARRACIÓN:' in f['notas']]
    quien = []
    for j, a in enumerate(narr):
        b = narr[j + 1] if j + 1 < len(narr) else len(FR)
        c = Counter(t for (i, t) in _S.REGISTRO_AUTO if a <= i < b)
        if c:
            quien.append(c.most_common(1)[0][0]); continue
        # sin diálogo en la frase: sigue hablando el anterior si está en pantalla; si no, el que más aparece
        vistos = Counter()
        for (i, t) in sorted(set(_S.REGISTRO_PJ)):   # ordenado: los empates no dependen del azar de Python
            if a <= i < b:
                vistos[t] += 1
        previo = quien[-1] if quien else None
        if previo and vistos[previo] >= 0.4 * (b - a):
            quien.append(previo)
        elif vistos and vistos.most_common(1)[0][1] >= 0.4 * (b - a):
            quien.append(vistos.most_common(1)[0][0])
        else:
            quien.append(None)
    quien[0] = None      # el título lo dice la voz en off mientras ellos llegan
    quien[1] = 'santi'   # «Somos el Grupo dos» lo dice Santi, ya parado en cuadro
    quien[32] = None     # «¡Muévete seguro, muévete sostenible!» lo gritan todos saltando (bocas propias)
    quien[33] = None     # créditos
    json.dump({'narr': narr, 'quien': quien}, open(AQUI / 'hablantes.json', 'w'))
    print('hablantes por frase:', quien)
    sys.exit(0)

pre_, informe_, tot_ = sincronizar(FR)
print('cuadros antes de la primera frase:', pre_)
for j, falta in informe_:
    print(f'  ⚠ tramo {j}: el movimiento no cabe, se pasa {falta:.2f} s')
print('total sincronizado', tot_ / FPS, 's')
assert tot_ <= 5 * 60 * FPS, f'el video dura {tot_ / FPS:.1f} s, más de 5 minutos'
# Repartir escenas completas en 4 partes (≤ 300 fotogramas c/u), lo más parejas posible en fotogramas
escenas = []
for f in FR:
    if not escenas or escenas[-1][0] != f['esc']:
        escenas.append((f['esc'], []))
    escenas[-1][1].append(f)
tam = [len(e[1]) for e in escenas]
print('fotogramas por escena:', tam, 'total', sum(tam))
import itertools
mejor = None
for cortes in itertools.combinations(range(1, len(escenas)), 3):
    lims = (0,) + cortes + (len(escenas),)
    partes_ = [sum(tam[a:b]) for a, b in zip(lims, lims[1:])]
    if max(partes_) <= 300 and (mejor is None or max(partes_) < mejor[0]):
        mejor = (max(partes_), lims)
assert mejor, 'no caben las escenas en 4 partes de 300'
lims = mejor[1]
total = 0
for p_ in range(4):
    frs = [f for e in escenas[lims[p_]:lims[p_ + 1]] for f in e[1]]
    total += salida(frs, p_ + 1, f'Video EOD UNAL 2026-II · Grupo 2 · Parte {p_ + 1} de 4 (stop motion)', total)
print(f'Total: {total // FPS // 60:.0f}:{total / FPS % 60:04.1f}')
