# Animación «Cobro por congestión en Singapur» — collage de papel rasgado, sincronizada con el audio.
# Cada «golpe» (beat) empieza en el segundo exacto en que arranca su frase en el audio (ver transcripcion.txt).
#
#   python3 herramientas/ejemplos/singapur-collage/guion.py        → salida/Singapur_collage_Parte{n}deN.json
#
# Motor de golpes: herramientas/comun/golpes.py · piezas: herramientas/motores/collage/collage.py
import re, json, math, os, sys, itertools
from pathlib import Path
AQUI = Path(__file__).resolve().parent
HERR = AQUI.parent.parent
sys.path[:0] = [str(HERR), str(HERR / 'motores' / 'collage')]
from collage import *
from comun import golpes as GOLPES
from comun import pagina as PAG
from comun.golpes import desplazar, eio, suave, I, Escena, plano

AUDIO_FIN = 378.54     # duración del audio (s): el último golpe dura hasta aquí + 1 s
FPS = 12
GOLPES.configurar(fps=FPS, exp_mov=2, capa_final=lambda escena: [luz(escena.noche)])
FR = GOLPES.FR


def seccion(t, num, titulo, color):
    """Tarjeta de sección: «SECCIÓN n» en letras recortadas y el título en una tira."""
    e = Escena(f'Sección {num}', mesa_kraft(color))
    w = ancho_letras(f'SECCIÓN {num}', 76)
    e.golpe(t, f'SECCIÓN {num} · {titulo}',
            letras=I(letras_recortadas((1280 - w) / 2, 220, f'SECCIÓN {num}', 76, seed=num * 13), 'cae', 0, 5),
            tit=I(tira(640 - (len(titulo) * 40 * 0.56 + 32) / 2, 380, titulo, 40, P['papel'], rot=-1.5, seed=num), 'sube', 3, 5))
    return e


# ─────────────────────────────────────────────────────────────────────────
#  Fondos frecuentes
# ─────────────────────────────────────────────────────────────────────────

def f_ciudad(seed=3, noche=False):
    return mesa_kraft() + escenario(seed=seed, noche=noche) + skyline(500, seed=seed * 10, s=0.9) + calle(560, seed=seed + 2)


def f_calle(seed=4):
    return mesa_kraft() + escenario(seed=seed) + calle(560, seed=seed + 2)


def f_mesa(color=None):
    return mesa_kraft(color)


def f_mar(seed=40):
    return mesa_kraft() + mar(seed)


SUELO = 664     # ruedas sobre la calle (calle en y 560..672)
PISO = 560      # pies de las figuras sobre el pasto


def fila_autos(x0, colores, sep=12, seed=10, giro=0, s=1.0, **kw):
    o, x = [], x0
    for i, c in enumerate(colores):
        o += auto(x, SUELO, c, s=s, seed=seed + i * 3, giro=giro, **kw)
        x += 170 * s + sep
    return o


# ═════════════════════════════════════════════════════════════════════════
#  INTRO
# ═════════════════════════════════════════════════════════════════════════
A = Escena('Intro · título', f_calle(3), entra=None)
A.golpe(0.31, 'Hola a todos y bienvenidos…',
        ciudad=I(skyline(500, seed=30, s=0.9), 'sube', 0, 6),
        tit1=I(tira(300, 70, 'Cobro por congestión', 46, P['papel'], rot=-2, seed=4), 'cae', 4, 5),
        tit2=I(letras_recortadas(640 - ancho_letras('SINGAPUR', 84) / 2, 150, 'SINGAPUR', 84, seed=21), 'cae', 8, 5))
JAM = [P['rojo'], P['amarillo'], P['celeste'], P['verde'], P['naranja'], P['gris'], P['rosa']]
A.golpe(7.35, 'Eliminar el caos vehicular.',
        atasco=I(fila_autos(10, JAM, sep=6, seed=11), 'lejos_izq', 0, 6),
        biip=I([nota(520, 470, 160, '¡BIIIP!', 40, P['rojo'], rot=-8), nota(900, 455, 160, '¡PIIII!', 38, P['rojo'], rot=6)], 'sello', 5))


def flujo(k, K):   # autos espaciados que avanzan (pausa animada)
    o = []
    for i, c in enumerate((P['rojo'], P['celeste'], P['amarillo'], P['verde'])):
        o += auto((i * 330 + k * 22) % 1400 - 160, SUELO, c, seed=40 + i * 3, giro=k * 50)
    return o


A.golpe(9.27, 'De calles saturadas a un modelo de eficiencia.', quitar=('atasco', 'biip'),
        fluye=I(flujo(0, 6), 'lejos_der', 0, 6, amb=flujo),
        frase=I(tira(330, 400, 'de calles saturadas → a un modelo de eficiencia', 30, P['amarillo'], rot=1.5, seed=9), 'sube', 4, 5))

B = Escena('Intro · evolución tecnológica', f_mesa())
B.golpe(16.99, 'Todo impulsado por una evolución tecnológica.',
        tit=I(tira(380, 70, 'Una evolución tecnológica', 40, P['papel'], rot=-1, seed=5), 'cae', 0, 5),
        e1=I([recorte(110, 250, 280, 220, P['crema'], seed=61, rot=-3),
              recorte(170, 300, 160, 100, P['amarillo'], seed=62, rot=-6, detalle=f'<text x="80" y="62" font-size="34" font-weight="900" text-anchor="middle" font-family="Roboto Slab" fill="{P["tinta"]}">S$3</text>'),
              nota(150, 420, 220, 'licencia de papel', 32)], 'cae', 3, 5),
        f1=I([flecha(400, 360, 480, 360)], 'sello', 7),
        e2=I([recorte(500, 250, 280, 220, P['crema'], seed=63, rot=2)] + desplazar(portico(0, 0, 200, 110, seed=64, texto_='ERP'), 540, 440) +
             [nota(540, 420, 220, 'pórticos ERP', 32)], 'cae', 8, 5),
        f2=I([flecha(790, 360, 870, 360)], 'sello', 12),
        e3=I([recorte(890, 250, 280, 220, P['crema'], seed=65, rot=-2)] + satelite(1030, 330, 0.62) + [nota(930, 420, 220, 'satélite', 32)], 'cae', 13, 5))

C = Escena('Intro · el tráfico duele', f_ciudad(6))


def reloj_gira(k, K):
    return reloj(1110, 150, 82, 8 + k // 2, (k * 25) % 60, seed=71)


C.golpe(21.54, '¿Quién no ha sentido esa frustración…?',
        atasco=I(fila_autos(-40, [P['gris'], P['rojo'], P['amarillo'], P['celeste'], P['verde'], P['naranja'], P['gris']], sep=4, seed=50,
                            figuras=()), None),
        conductora=I(auto(380, SUELO, P['rojo'], s=1.25, seed=55, figuras=('ana',)), 'sube', 0, 5),
        pens=I([recorte(470, 330, 250, 90, P['papel'], seed=56, rot=-2), nota(490, 342, 230, '…otra hora aquí', 38, rot=-2)], 'cae', 4, 5),
        reloj=I(reloj_gira(0, 6), 'cae', 6, 5, amb=reloj_gira))
C.golpe(28.63, 'Es un dolor de cabeza a nivel mundial.',
        mundo=I([recorte(460, 70, 360, 360, P['mar'], forma='circulo', seed=58,
                         detalle='<path d="M 70 120 q 40 -40 90 -10 q 30 30 -10 60 q -50 20 -80 -50 Z" fill="#7cbf6b"/><path d="M 200 200 q 60 -20 90 30 q -10 60 -70 50 q -40 -30 -20 -80 Z" fill="#7cbf6b"/><path d="M 150 40 q 50 -10 70 20 q -30 20 -70 -20 Z" fill="#7cbf6b"/>'),
                 ] + tira(470, 440, 'un problema mundial', 34, P['amarillo'], rot=-2, seed=59), 'cae', 0, 6))

D = Escena('Intro · la isla', f_mar())
D.golpe(30.99, '¿Cómo una pequeña isla erradicó el embotellamiento eterno?',
        isla=I(isla(380, 210, 1.0, seed=31), 'sube', 0, 6),
        preg=I(letras_recortadas(960, 120, '?', 150, seed=33), 'cae', 5, 5),
        nombre=I(tira(470, 540, 'Singapur', 40, P['papel'], rot=2, seed=34), 'sube', 7, 5))
D.golpe(36.50, 'Implementó una solución hace décadas.',
        tiempo=I(tira(80, 80, 'una solución de hace décadas', 32, P['amarillo'], rot=-3, seed=35), 'cae', 0, 5))
CURITA = [recorte(200, 300, 260, 80, '#e8b99a', seed=36, rot=-20, detalle=puntos(260, 80, '#c9906f', 16, 2.2) + '<rect x="95" y="12" width="70" height="56" rx="8" fill="#f3d9c4"/>')]
D.golpe(40.45, 'No fue un curita temporal…', quitar=('preg',),
        curita=I(CURITA + [nota(190, 410, 300, 'una curita temporal', 34, rot=-4)], 'cae', 0, 5),
        tacha=I([tachon(180, 270, 300, 150)], 'sello', 4))
D.golpe(41.70, '…fue una política superaudaz.',
        audaz=I([sello(800, 120, 'POLÍTICA SUPERAUDAZ', 34, rot=-7)], 'sello', 0))

# ═════════════════════════════════════════════════════════════════════════
#  SECCIÓN 1 · El problema del tráfico
# ═════════════════════════════════════════════════════════════════════════
seccion(44.08, 1, 'El problema del tráfico', P['kraft'])

E = Escena('S1 · años 70', f_mesa('#b9926a'))
PERIODICO = [recorte(160, 60, 960, 580, '#e7e1d2', seed=70, rot=-1.5, sombra=SOMBRA_ALTA,
                     detalle=renglones_periodico(960, 580, 30, 6, 14, seed=71)),
             recorte(210, 170, 520, 300, '#cdbf9f', seed=72, rot=-1.5)]
E.golpe(46.89, 'Viajemos a los años 70.',
        diario=I(PERIODICO, 'sube', 0, 6),
        titular=I(tira(230, 90, 'AÑOS 70', 56, '#e7e1d2', P['tinta'], rot=-1.5, seed=73), 'cae', 4, 5),
        foto=I(desplazar(fila_autos(0, ['#8a6f4e', '#a08463', '#6f5a40'], sep=4, seed=74, s=0.95), 220, -230) +
               desplazar(figura('teo', 0, 0, 0.9, enojo=True), 660, 360), 'cae', 7, 5))
E.golpe(50.72, '…insostenible.', sello=I([sello(760, 360, 'INSOSTENIBLE', 44, rot=-10)], 'sello', 0))

F = Escena('S1 · la isla y el boom', f_mar(41))
F.golpe(51.91, 'Singapur: una isla con escasez de tierra.',
        isla=I(isla(380, 200, 1.0, seed=31), 'sube', 0, 6),
        tierra=I(tira(70, 70, 'poca tierra', 36, P['papel'], rot=-3, seed=42), 'cae', 4, 5),
        flechas=I([flecha(360, 360, 300, 360, P['papel'], 6), flecha(920, 360, 980, 360, P['papel'], 6)], 'sello', 6))
F.golpe(54.95, 'Un boom industrial gigante.', quitar=('flechas',),
        fab=I(fabrica(470, 360, 0.8, seed=60, humo=3) + grua(720, 380, 0.7, seed=65) + fabrica(560, 440, 0.6, seed=68, humo=2), 'sube', 0, 6),
        boom=I(tira(900, 80, '¡boom industrial!', 34, P['amarillo'], rot=4, seed=43), 'cae', 4, 5))


def autitos(cant, seed=0):
    o = []
    for i in range(cant):
        x = 420 + (i * 97) % 430
        y = 300 + (i * 53) % 150
        c = JAM[i % len(JAM)]
        o += desplazar(auto(0, 0, c, s=0.32, seed=200 + i), x, y)
    return o


F.golpe(58.24, 'Si la gente seguía comprando autos sin control…',
        autos=I(lambda p: autitos(int(3 + 21 * p)), 'crece', 0, 8),
        asfixia=I([nota(860, 520, 380, '…la economía se asfixia', 36, P['papel'], rot=-3)], 'sube', 6, 5))
F.golpe(64.11, 'Negocios estancados y combustible desperdiciado.', quitar=('tierra', 'boom'),
        tienda=I([recorte(70, 90, 260, 200, P['crema'], seed=44, rot=-3)] + desplazar(casa(0, 0, 0.9, P['rosa'], seed=45), 120, 260) +
                 [sello(110, 200, 'CERRADO', 26, rot=-12)], 'cae', 0, 5),
        gota=I([recorte(990, 120, 120, 160, P['tinta'], forma='poli', seed=46, pts=[(60, 0), (120, 105), (100, 145), (60, 160), (20, 145), (0, 105)]),
                nota(950, 300, 240, 'combustible perdido', 30, P['papel'], rot=3)], 'cae', 4, 5))

G = Escena('S1 · pura matemática', f_mesa())
G.golpe(68.12, 'El problema era pura matemática.',
        tit=I(tira(70, 60, 'pura matemática', 40, P['papel'], rot=-2, seed=81), 'cae', 0, 5))
ASFALTO = (f'<path d="M 40 150 C 140 120 260 170 470 130" stroke="{P["asfalto"]}" stroke-width="13" fill="none" stroke-linecap="round"/>'
           f'<path d="M 150 40 C 170 110 160 190 200 260" stroke="{P["asfalto"]}" stroke-width="11" fill="none" stroke-linecap="round"/>'
           f'<path d="M 330 50 C 320 120 360 200 330 270" stroke="{P["asfalto"]}" stroke-width="11" fill="none" stroke-linecap="round"/>'
           f'<path d="M 90 230 C 200 210 300 240 420 210" stroke="{P["asfalto"]}" stroke-width="9" fill="none" stroke-linecap="round"/>')
G.golpe(70.23, 'Ya el 15 % de la superficie era asfalto.',
        isla=I(isla(560, 180, 0.95, seed=31, detalle=ASFALTO), 'sube', 0, 6),
        dato=I(tarjeta_dato(80, 200, 380, '15 %', 'de toda la superficie del país ya era asfalto', P['rojo'], rot=-3, seed=82), 'cae', 4, 5))
G.golpe(74.58, 'Expandir carreteras infinitamente era imposible.', quitar=('dato',),
        via=I([recorte(560, 470, 600, 40, P['asfalto'], seed=83, rot=-4)], 'izq', 0, 6),
        tacha=I([tachon(1020, 410, 160, 150)], 'sello', 5),
        nota=I([nota(90, 260, 400, '¿más carreteras? ¡no hay dónde!', 38, rot=-3)], 'cae', 3, 5))
GOB = ([recorte(180, 250, 340, 220, P['crema'], seed=84,
                detalle=''.join(f'<rect x="{30 + i * 58}" y="30" width="26" height="170" fill="{P["kraft"]}"/>' for i in range(5)))] +
       [recorte(160, 170, 380, 90, P['rojo2'], forma='tri', seed=85)])
G.golpe(78.45, 'No podían construir más calles para salir del problema.', quitar=('nota',),
        gob=I(GOB + [nota(200, 480, 320, 'el gobierno', 34)], 'cae', 0, 5))
VALVULA = ([recorte(200, 300, 900, 110, P['asfalto'], seed=86)] + [recorte(640, 230, 26, 180, P['gris2'], seed=87),
           recorte(560, 236, 220, 22, P['rojo'], seed=88, detalle=rayas(220, 22, P['papel'], 40, 18))])
G.golpe(83.46, 'Gestionar la demanda: controlar cuántos vehículos usan las vías.', quitar=('isla', 'via', 'tacha', 'gob'),
        demanda=I(VALVULA + desplazar(auto(0, 0, P['amarillo'], s=0.8, seed=89), 280, 400) + desplazar(auto(0, 0, P['celeste'], s=0.8, seed=90), 440, 400) +
                  desplazar(auto(0, 0, P['verde'], s=0.8, seed=91), 860, 400), 'sube', 0, 6),
        lema=I(tira(380, 500, 'gestionar la demanda', 38, P['amarillo'], rot=-1.5, seed=92), 'sube', 5, 5))

# ═════════════════════════════════════════════════════════════════════════
#  SECCIÓN 2 · La primera solución: ALS
# ═════════════════════════════════════════════════════════════════════════
seccion(89.21, 2, 'La primera solución', P['kraft2'])

Hs = Escena('S2 · comité 1974', f_mesa())
MESA = [recorte(260, 440, 760, 50, P['kraft2'], seed=101), recorte(300, 486, 30, 130, P['kraft2'], seed=102), recorte(950, 486, 30, 130, P['kraft2'], seed=103)]
Hs.golpe(93.03, 'Actuaron rapidísimo.',
        gente=I(figura('raj', 420, 450, 1.25) + figura('mei', 640, 450, 1.25, brazo='senala') + figura('teo', 860, 450, 1.25, mira=-1), 'sube', 0, 6),
        mesa=I(MESA + [recorte(560, 410, 170, 40, P['papel'], seed=104, rot=-3, detalle=renglones_periodico(170, 40, 6, 3, 7, 105))], 'sube', 2, 5))
Hs.golpe(94.76, 'En 1974, un comité armó la política.',
        fecha=I(tira(80, 80, '1974', 64, P['amarillo'], rot=-4, seed=106), 'cae', 0, 5),
        comite=I([nota(900, 110, 320, 'un comité', 44, rot=3)], 'cae', 3, 5))
Hs.golpe(98.59, 'Un año después: el primer esquema de licencias de área del mundo.', quitar=('comite',),
        fecha2=I(tira(300, 80, '1975', 64, P['papel'], rot=3, seed=107), 'cae', 0, 5),
        primero=I([sello(700, 90, '¡PRIMERO DEL MUNDO!', 32, rot=-6)], 'sello', 6))
Hs.golpe(104.14, 'Tan adaptable que en 1989 cubrió también las tardes.', quitar=('gente', 'mesa', 'fecha', 'fecha2', 'primero'),
        f89=I(tira(80, 80, '1989', 64, P['amarillo'], rot=-3, seed=108), 'cae', 0, 5),
        maniana=I(reloj(420, 380, 120, 8, 0, seed=109) + [nota(330, 520, 200, 'mañana', 40)], 'cae', 2, 5),
        tarde=I(reloj(860, 380, 120, 6, 0, seed=110, color='#f7dcc0') + [nota(780, 520, 200, '+ tarde', 40, P['rojo'])], 'cae', 6, 5))

Is = Escena('S2 · ALS manual', f_mesa('#bf9a70'))
Is.golpe(111.66, '¿Cómo funcionaba sin computadoras?',
        compu=I([recorte(470, 200, 340, 230, P['gris'], seed=111, detalle=f'<rect x="22" y="20" width="296" height="170" fill="{P["azul2"]}"/>'),
                 recorte(600, 430, 80, 40, P['gris2'], seed=112)], 'cae', 0, 5),
        tacha=I([tachon(440, 170, 400, 320)], 'sello', 5))
Is.golpe(114.67, 'El Area Licensing Scheme (ALS) era totalmente manual.',
        als=I(tira(250, 540, 'Area Licensing Scheme · ALS', 40, P['amarillo'], rot=-1.5, seed=113), 'sube', 0, 5),
        manual=I([sello(880, 120, 'MANUAL', 40, rot=8)], 'sello', 4))

Js = Escena('S2 · la licencia de papel', f_calle(9))
LICENCIA = [recorte(760, 90, 420, 250, P['amarillo'], seed=121, rot=4, sombra=SOMBRA_ALTA, detalle=puntos(420, 250, P['mostaza'], 18, 2)),
            texto(760, 110, 420, 'LICENCIA DE ÁREA', 30, P['tinta'], 900, 'center', 4, SLAB),
            texto(760, 160, 420, 'S$3', 96, P['rojo2'], 900, 'center', 4, SLAB),
            texto(760, 282, 420, 'por día · hora pico', 28, P['tinta'], 700, 'center', 4, MANO)]
Js.golpe(119.18, 'Compraban y mostraban una licencia de papel: 3 dólares diarios.',
        zona=I([recorte(40, 300, 26, 270, P['rojo'], seed=122, detalle=rayas(26, 270, P['papel'], 50, 26)),
                tira(70, 240, 'zona central · hora pico', 26, P['papel'], rot=-2, seed=123)], 'cae', 0, 5),
        auto=I(auto(120, SUELO, P['celeste'], s=1.3, seed=124, licencia=True, figuras=('teo',)), 'lejos_izq', 2, 6),
        lic=I(LICENCIA, 'cae', 6, 5))
Js.golpe(126.26, 'Si iban cuatro o más personas, no pagaban.', quitar=('auto', 'lic'),
        cuatro=I(auto(340, SUELO, P['naranja'], s=1.6, seed=125, figuras=('ana', 'raj', 'mei', 'lin')), 'lejos_izq', 0, 6),
        gratis=I([sello(700, 150, '4+ PERSONAS = GRATIS', 32, P['verde2'], rot=-6)], 'sello', 6),
        comp=I([nota(760, 270, 420, '¡viajes compartidos!', 42, P['verde2'], rot=-3)], 'cae', 9, 5))

Ks = Escena('S2 · el resultado', f_mesa())


def barras_trafico(p):
    alto_antes, alto_despues = 330, 330 * (1 - 0.45 * p)
    return [recorte(260, 560 - alto_antes, 160, alto_antes, P['gris2'], seed=131), recorte(500, 560 - alto_despues, 160, alto_despues, P['verde'], seed=132),
            nota(250, 570, 200, 'antes', 38), nota(500, 570, 220, 'después', 38),
            recorte(200, 556, 520, 10, P['tinta'], seed=133, alma=False)]


Ks.golpe(134.30, 'El resultado fue instantáneo.',
        tit=I(tira(80, 60, 'resultado instantáneo', 40, P['papel'], rot=-2, seed=134), 'cae', 0, 5))
Ks.golpe(136.64, 'Un asombroso 45 %.',
        dato=I(tarjeta_dato(780, 150, 400, '−45 %', 'tráfico que entraba a la zona restringida', P['rojo'], rot=3, seed=135, tam=96), 'cae', 0, 5))
Ks.golpe(139.64, 'La caída del volumen de tráfico, casi al día siguiente.',
        barras=I(barras_trafico, 'crece', 0, 10))
Ks.golpe(144.98, 'Superó las expectativas: menos accidentes y menos contaminación.', quitar=('barras',),
        acc=I([recorte(200, 220, 200, 200, P['amarillo'], forma='poli', pts=[(100, 0), (200, 100), (100, 200), (0, 100)], seed=136,
                       detalle=f'<text x="100" y="128" font-size="80" font-weight="900" text-anchor="middle" font-family="Roboto Slab" fill="{P["tinta"]}">!</text>'),
               nota(190, 430, 240, 'menos accidentes', 34)], 'cae', 0, 5),
        humo=I([recorte(470, 250, 170, 120, '#bdb6ab', forma='circulo', seed=137), recorte(540, 210, 130, 110, '#cfc9bf', forma='circulo', seed=138),
                nota(450, 430, 280, 'menos contaminación', 34)], 'cae', 3, 5))
Ks.golpe(150.47, 'Un éxito total.', exito=I([sello(240, 520, 'ÉXITO TOTAL', 46, P['verde2'], rot=-5)], 'sello', 0))

# ═════════════════════════════════════════════════════════════════════════
#  SECCIÓN 3 · El salto tecnológico: ERP
# ═════════════════════════════════════════════════════════════════════════
seccion(152.34, 3, 'El salto tecnológico', P['kraft'])

Ls = Escena('S3 · ERP 1998', f_mesa('#c4a07a'))
ROTA = [recorte(330, 220, 210, 260, P['amarillo'], seed=141, rot=-14, detalle=puntos(210, 260, P['mostaza'], 18, 2)),
        recorte(560, 260, 200, 250, P['amarillo'], seed=142, rot=18, detalle=puntos(200, 250, P['mostaza'], 18, 2))]
Ls.golpe(155.94, 'Con el tiempo, el papelito quedó obsoleto.',
        papel=I(ROTA + [nota(400, 540, 380, 'el papelito, obsoleto', 40, rot=-2)], 'cae', 0, 6))
Ls.golpe(158.45, 'En 1998 nació el Electronic Road Pricing, o ERP.', quitar=('papel',),
        f98=I(tira(80, 80, '1998', 64, P['amarillo'], rot=-3, seed=143), 'cae', 0, 5),
        erp=I(letras_recortadas(640 - ancho_letras('ERP', 130) / 2, 220, 'ERP', 130, seed=144), 'cae', 3, 5),
        nombre=I(tira(330, 460, 'Electronic Road Pricing', 40, P['papel'], rot=1.5, seed=145), 'sube', 6, 5))

Ms = Escena('S3 · pórticos y dispositivos', f_calle(12))
Ms.golpe(162.42, 'Enormes pórticos sobre las avenidas…',
        portico=I(portico(360, 600, 560, 260, seed=150), 'cae', 0, 6))
DISP = [recorte(830, 70, 380, 230, P['papel'], seed=151, rot=3, sombra=SOMBRA_ALTA),
        recorte(870, 110, 170, 110, P['tinta'], seed=152, rot=3, detalle=f'<rect x="14" y="14" width="100" height="40" fill="{P["hoja"]}"/>'),
        recorte(1060, 120, 110, 70, P['celeste'], seed=153, rot=-6, detalle=f'<rect x="10" y="12" width="26" height="20" rx="3" fill="{P["amarillo"]}"/>'),
        nota(860, 240, 320, 'dispositivo + tarjeta', 32, rot=3)]
Ms.golpe(165.0, '…y dispositivos dentro de cada auto que leen tarjetas inteligentes.',
        auto=I(auto(140, SUELO, P['rojo'], s=1.2, seed=154, dispositivo=True, figuras=('mei',)), 'lejos_izq', 0, 6),
        disp=I(DISP, 'cae', 5, 5))


def pasa(k, K):   # el auto cruza bajo el pórtico sin frenar
    x = 140 + (k + 1) * 170
    return auto(x, SUELO, P['rojo'], s=1.2, seed=154, dispositivo=True, figuras=('mei',), giro=k * 60) + [ondas(640, 410, abre=1)]


Ms.golpe(169.71, 'Todo inalámbrico: cobra el peaje sin frenar.', quitar=('disp', 'auto'),
        auto=I(pasa(0, 6), None, amb=pasa),
        sinfrenar=I(tira(80, 120, 'cobro inalámbrico · cero frenadas', 32, P['amarillo'], rot=-2, seed=155), 'cae', 0, 5))

Ns = Escena('S3 · precio dinámico', f_mesa())


def tablero(k, K=6):
    precios = ['$', '$$', '$$$', '$$', '$', '$$$']
    return [recorte(430, 150, 420, 250, P['tinta'], seed=161, sombra=SOMBRA_ALTA),
            texto(430, 175, 420, 'TARIFA AHORA', 30, P['amarillo'], 900, 'center', 0, SLAB),
            texto(430, 225, 420, precios[k % 6], 120, P['hoja'], 900, 'center', 0, SLAB)]


Ns.golpe(176.64, 'La verdadera magia: su lógica dinámica. El precio no es fijo.',
        tablero=I(tablero(0), 'cae', 0, 6, amb=tablero),
        din=I(tira(330, 470, 'precio dinámico: no es fijo', 38, P['amarillo'], rot=-1.5, seed=162), 'sube', 5, 5))
CAMION = [recorte(80, 300, 300, 140, P['azul'], seed=163), recorte(380, 340, 120, 100, P['azul2'], seed=164, detalle=f'<rect x="20" y="16" width="70" height="40" fill="{P["celeste"]}"/>'),
          rueda(150, 452, 24, 0, 165), rueda(430, 452, 24, 0, 166)]
Ns.golpe(181.48, 'Los vehículos más grandes pagan más; sube con más tráfico.', quitar=('tablero', 'din'),
        camion=I(CAMION + [tira(140, 230, '$$$', 48, P['rojo'], P['papel'], rot=-4, seed=167)], 'lejos_izq', 0, 6),
        carro=I(desplazar(auto(0, 0, P['amarillo'], s=1.0, seed=168), 720, 466) + tira(760, 290, '$', 48, P['verde'], P['papel'], rot=3, seed=169), 'lejos_der', 3, 6))
CAL = [recorte(430, 150, 420, 360, P['papel'], seed=171, sombra=SOMBRA_ALTA,
               detalle=f'<rect x="0" y="0" width="420" height="60" fill="{P["rojo"]}"/>' + ''.join(
                   f'<rect x="{30 + (i % 4) * 92}" y="{90 + (i // 4) * 84}" width="72" height="62" fill="{P["crema"]}"/>' for i in range(12)))]
Ns.golpe(184.85, 'Las revisan cada 3 meses.', quitar=('camion', 'carro'),
        cal=I(CAL + [texto(430, 160, 420, 'AÑO', 32, P['papel'], 900, 'center', 0, SLAB)] +
              [svg_libre(455 + (i * 3 % 4) * 92, 230 + (i * 3 // 4) * 84, 90, 80, f'<ellipse cx="45" cy="40" rx="40" ry="34" stroke="{P["rojo"]}" stroke-width="5" fill="none"/>') for i in range(4)], 'cae', 0, 5),
        cada=I([nota(880, 300, 340, 'cada 3 meses', 48, P['rojo'], rot=-4)], 'cae', 4, 5))
Ns.golpe(187.99, 'Para que quien paga vaya fluido: entre 45 y 65 km/h.', quitar=('cal', 'cada'),
        vel=I(velocimetro(640, 400, 230, 55, 100, banda=(45, 65), seed=172), 'sube', 0, 6),
        rango=I(tarjeta_dato(70, 90, 360, '45–65 km/h', 'velocidad fluida garantizada', P['verde2'], rot=-3, seed=173, tam=56), 'cae', 4, 5))
BALANZA = [recorte(620, 300, 40, 260, P['kraft2'], seed=174), recorte(420, 290, 440, 26, P['kraft2'], seed=175),
           recorte(460, 560, 360, 26, P['kraft2'], seed=176)]
Ns.golpe(194.32, 'Sí pagas, pero el beneficio es real.', quitar=('vel', 'rango'),
        balanza=I(BALANZA + [recorte(390, 220, 120, 120, P['amarillo'], forma='circulo', seed=177, detalle=f'<text x="60" y="78" font-size="52" font-weight="900" text-anchor="middle" font-family="Roboto Slab" fill="{P["tinta"]}">$</text>')] +
                  reloj(830, 280, 62, 10, 0, seed=178) + [nota(320, 360, 240, 'pagas', 40), nota(760, 360, 260, 'ganas tiempo', 40, P['verde2'])], 'sube', 0, 6))

Os = Escena('S3 · ERP 2.0', f_calle(14))
Os.golpe(198.13, 'La innovación no para: ERP 2.0.',
        erp2=I(letras_recortadas(640 - ancho_letras('ERP 2.0', 96) / 2, 80, 'ERP 2.0', 96, seed=181), 'cae', 0, 5),
        portico=I(portico(360, 600, 560, 240, seed=182), None))
Os.golpe(203.38, 'Un sistema satelital que va eliminando los pórticos.', quitar=('erp2',),
        sat=I(satelite(1000, 130, 0.9, seed=183), 'der', 0, 6),
        ondas=I([ondas(1000, 230, abre=1), ondas(1000, 290, r0=40, abre=1)], 'sello', 5))
Os.golpe(205.88, '…eliminando poco a poco los grandes pórticos físicos.', quitar=('portico',),
        cae_portico=I(desplazar(portico(360, 600, 560, 240, seed=182), 0, 0), None),
        tacha=I([tachon(330, 300, 620, 320)], 'sello', 0))
PANTALLA = [recorte(300, 150, 680, 360, P['tinta'], seed=184, sombra=SOMBRA_ALTA,
                    detalle=f'<rect x="24" y="24" width="632" height="312" fill="{P["noche"]}"/><path d="M 60 280 C 200 200 260 300 400 180 S 560 120 620 80" stroke="{P["hoja"]}" stroke-width="12" fill="none"/>'),
            texto(330, 190, 400, 'tarifa en vivo · S$', 30, P['amarillo'], 800, 'left', 0, SLAB)]
Os.golpe(208.86, 'Información en tiempo real al conductor.', quitar=('cae_portico', 'tacha', 'ondas'),
        pantalla=I(PANTALLA, 'cae', 0, 6),
        vivo=I(tira(400, 540, 'información en tiempo real', 34, P['amarillo'], rot=-1, seed=185), 'sube', 4, 5))
Os.golpe(211.35, 'Peajes y estacionamiento en un solo ecosistema.', quitar=('pantalla', 'vivo'),
        peaje=I([recorte(240, 200, 220, 220, P['azul'], seed=186), texto(240, 250, 220, 'peaje', 44, P['papel'], 900, 'center', 0, SLAB)], 'izq', 0, 5),
        park=I([recorte(820, 200, 220, 220, P['celeste'], seed=187), texto(820, 230, 220, 'P', 120, P['papel'], 900, 'center', 0, SLAB)], 'der', 0, 5),
        mas=I([texto(540, 230, 200, '+', 130, P['tinta'], 900, 'center', 0, SLAB)], 'sello', 5),
        uno=I(tira(390, 470, 'un solo ecosistema', 42, P['amarillo'], rot=-2, seed=188), 'sube', 7, 5))

# ═════════════════════════════════════════════════════════════════════════
#  SECCIÓN 4 · El impacto en números
# ═════════════════════════════════════════════════════════════════════════
seccion(216.53, 4, 'El impacto en números', P['kraft2'])

Ps = Escena('S4 · velocidades', f_calle(16))
Ps.golpe(219.86, 'El contraste es simplemente abismal.',
        tit=I(tira(70, 60, 'un contraste abismal', 40, P['papel'], rot=-2, seed=191), 'cae', 0, 5))


def tortuga_camina(k, K):
    return tortuga(80 + k * 12, SUELO - 6, 1.1, paso=k)


Ps.golpe(223.06, 'Antes de cobrar: apenas 11 millas por hora.',
        vel1=I(velocimetro(330, 340, 170, 11, 80, seed=192), 'cae', 0, 6),
        d1=I([tira(210, 380, '11 mph · antes', 36, P['rojo'], P['papel'], rot=-2, seed=193)[0], tira(210, 380, '11 mph · antes', 36, P['rojo'], P['papel'], rot=-2, seed=193)[1]], 'sube', 3, 5))
Ps.golpe(229.55, 'Prácticamente a paso de tortuga.',
        tortuga=I(tortuga_camina(0, 6), 'lejos_izq', 0, 6, amb=tortuga_camina))
Ps.golpe(231.35, 'Hoy, con el ERP: entre 30 y 40 millas por hora.',
        vel2=I(velocimetro(930, 340, 170, 35, 80, banda=(30, 40), seed=194), 'cae', 0, 6),
        d2=I(tira(790, 380, '30–40 mph · hoy', 36, P['verde'], P['papel'], rot=2, seed=195), 'sube', 3, 5),
        rapido=I(auto(760, SUELO, P['celeste'], s=1.0, seed=196, dispositivo=True), 'lejos_der', 5, 6))

Qs = Escena('S4 · transporte público', f_mesa())


def torta(p):
    ang = 360 * 0.65 * p
    a = math.radians(ang - 90)
    large = 1 if ang > 180 else 0
    x, y = 170 + 170 * math.cos(a), 170 + 170 * math.sin(a)
    cuña = f'<path d="M 170 170 L 170 0 A 170 170 0 {large} 1 {n(x)} {n(y)} Z" fill="{P["verde"]}"/>' if p > 0.01 else ''
    return [recorte(150, 150, 340, 340, P['crema'], forma='circulo', seed=201, detalle=cuña, sombra=SOMBRA_ALTA)]


Qs.golpe(239.28, 'Y aquí va un dato contundente.',
        tit=I(tira(70, 60, 'un dato contundente', 40, P['papel'], rot=-2, seed=202), 'cae', 0, 5))
Qs.golpe(241.50, 'El 65 % de los viajeros al centro usan transporte público.',
        torta=I(torta, 'crece', 0, 10),
        dato=I(tarjeta_dato(620, 180, 520, '65 %', 'de quienes van al centro usan transporte público', P['verde2'], rot=2, seed=203, tam=110), 'cae', 6, 5))
Rs = Escena('S4 · trenes y buses', f_ciudad(18))
VIADUCTO = [recorte(0, 330, 1280, 26, P['gris'], seed=211)] + [recorte(x, 356, 26, 200, P['gris'], seed=212 + x) for x in (160, 520, 880, 1180)]
Rs.golpe(246.51, 'Esto es fundamental…',
        viaducto=I(VIADUCTO, 'sube', 0, 5))


def tren_pasa(k, K):
    return tren(-260 + k * 160, 250, 0.95, 3, seed=215)


Rs.golpe(247.77, '…se invirtió en una red de trenes y autobuses de primer nivel.',
        tren=I(tren_pasa(0, 6), 'lejos_izq', 0, 6, amb=tren_pasa),
        bus=I(bus(700, SUELO, P['verde'], s=1.0, seed=216), 'lejos_der', 3, 6),
        lema=I(tira(70, 60, 'trenes y buses de primer nivel', 36, P['amarillo'], rot=-2, seed=217), 'cae', 6, 5))
Ss = Escena('S4 · dejar el auto en casa', f_calle(20))


def camina_estacion(k, K):
    return figura('lin', 560 + k * 40, PISO, 1.3, paso=k % 4)


Ss.golpe(255.09, 'Dejar el auto en casa se volvió la opción más atractiva.',
        casa=I(casa(90, PISO, 1.6, seed=221) + auto(110, SUELO, P['rosa'], s=1.1, seed=222), 'sube', 0, 6),
        est=I([recorte(1000, 300, 220, 260, P['rojo'], seed=223, detalle=ventanas(220, 260, P['papel'], 3, 3)),
               texto(1000, 250, 220, 'MRT', 40, P['tinta'], 900, 'center', 0, SLAB)], 'der', 2, 6),
        gente=I(camina_estacion(0, 6), 'izq', 4, 5, amb=camina_estacion))

# ═════════════════════════════════════════════════════════════════════════
#  SECCIÓN 5 · Dinero, política y aceptación
# ═════════════════════════════════════════════════════════════════════════
seccion(259.26, 5, 'Dinero, política y aceptación', P['kraft'])

Ts = Escena('S5 · las cuentas', f_mesa('#c9a986'))
Ts.golpe(263.21, 'Hablemos de números: sumamente rentable.',
        tit=I(tira(70, 60, 'sumamente rentable', 40, P['papel'], rot=-2, seed=231), 'cae', 0, 5))


def pila(fajos):
    return lambda p: billetes(0, 0, max(1, int(round(fajos * p))), seed=232 + fajos)


Ts.golpe(267.24, '125 millones de dólares al año en ingresos brutos.',
        p125=I(lambda p: desplazar(pila(15)(p), 170, 560), 'crece', 0, 10),
        t125=I(tarjeta_dato(80, 175, 330, 'US$125 M', 'ingresos brutos al año', P['verde2'], rot=-2, seed=233, tam=52), 'cae', 6, 5))
Ts.golpe(270.94, 'Mantenerlo cuesta apenas 25 millones.',
        p25=I(lambda p: desplazar(pila(3)(p), 590, 560), 'crece', 0, 6),
        t25=I(tarjeta_dato(470, 300, 330, 'US$25 M', 'cuesta operarlo', P['rojo'], rot=2, seed=234, tam=52), 'cae', 3, 5))
Ts.golpe(273.89, 'Un superávit de unos 100 millones de dólares.',
        t100=I(tarjeta_dato(870, 160, 360, 'US$100 M', 'de superávit', P['azul'], rot=-3, seed=235, tam=60), 'cae', 0, 5))
Ts.golpe(277.32, 'El gobierno insiste: es para gestionar el tráfico, no para recaudar.', quitar=('p125', 't125', 'p25', 't25', 't100', 'tit'),
        cono=I([recorte(260, 250, 160, 260, P['naranja'], forma='tri', seed=236, detalle=f'<rect x="40" y="120" width="80" height="26" fill="{P["papel"]}"/>'),
                recorte(230, 500, 220, 30, P['naranja'], seed=237), nota(200, 550, 320, 'gestionar el tráfico', 38, P['verde2'])], 'cae', 0, 5),
        alcancia=I([recorte(760, 280, 260, 200, P['rosa'], forma='ovalo', seed=238, detalle=f'<rect x="110" y="16" width="44" height="10" fill="{P["tinta"]}"/>'),
                    nota(760, 500, 300, 'recaudar', 38, P['rojo'])], 'cae', 3, 5),
        tacha=I([tachon(740, 250, 300, 300)], 'sello', 7))
Ts.golpe(282.73, 'Las finanzas son bastante sólidas.', solidas=I([sello(440, 90, 'FINANZAS SÓLIDAS', 38, P['azul'], rot=-4)], 'sello', 0))

Us = Escena('S5 · el acuerdo ciudadano', f_mesa())
MANOS = [recorte(120, 330, 480, 90, P['azul'], seed=241, rot=-6), recorte(680, 330, 480, 90, P['rojo'], seed=242, rot=6),
         recorte(520, 310, 140, 120, P['piel1'], forma='ovalo', seed=243, rot=-10), recorte(600, 300, 140, 120, P['piel2'], forma='ovalo', seed=244, rot=12)]
Us.golpe(286.21, '¿Cómo lograron que la gente lo aceptara?',
        tit=I(tira(70, 60, '¿cómo lo aceptó la gente?', 40, P['papel'], rot=-2, seed=245), 'cae', 0, 5))
Us.golpe(288.96, 'Un gran acuerdo ciudadano.',
        manos=I(MANOS, 'sube', 0, 6),
        acuerdo=I(tira(380, 520, 'un gran acuerdo ciudadano', 40, P['amarillo'], rot=-1.5, seed=246), 'sube', 5, 5))
BAL2 = [recorte(620, 260, 40, 300, P['kraft2'], seed=247), recorte(360, 250, 560, 24, P['kraft2'], seed=248), recorte(480, 560, 320, 26, P['kraft2'], seed=249),
        recorte(330, 280, 200, 70, P['verde'], seed=250), texto(330, 290, 200, 'ingresos', 28, P['papel'], 800, 'center', 0, SLAB),
        recorte(750, 280, 200, 70, P['azul'], seed=251), texto(750, 290, 200, 'devueltos', 28, P['papel'], 800, 'center', 0, SLAB)]
Us.golpe(291.70, 'Sería financieramente neutral.', quitar=('manos', 'acuerdo', 'tit'),
        balanza=I(BAL2, 'sube', 0, 6),
        neutral=I(tira(380, 90, 'financieramente neutral', 40, P['papel'], rot=-1.5, seed=252), 'cae', 4, 5))
FORM = [recorte(380, 110, 520, 470, P['papel'], seed=253, sombra=SOMBRA_ALTA, detalle=renglones_periodico(520, 470, 40, 7, 26, 254, '#9b9b9b')),
        texto(380, 130, 520, 'IMPUESTO DE REGISTRO', 30, P['tinta'], 900, 'center', 0, SLAB)]
Us.golpe(297.48, 'A cambio, grandes descuentos en el impuesto de registro.', quitar=('balanza', 'neutral'),
        form=I(FORM, 'cae', 0, 5),
        desc=I([sello(720, 380, '− DESCUENTO', 40, P['verde2'], rot=-12)], 'sello', 5))
TENER = [recorte(100, 160, 470, 360, P['crema'], seed=255, rot=-2), texto(100, 180, 470, 'ANTES', 40, P['tinta'], 900, 'center', -2, SLAB),
         nota(130, 440, 420, 'pagar caro por TENER un auto', 36, rot=-2)]
USAR = [recorte(710, 160, 470, 360, P['crema'], seed=256, rot=2), texto(710, 180, 470, 'AHORA', 40, P['tinta'], 900, 'center', 2, SLAB),
        nota(740, 440, 420, 'pagar por USARLO donde hay congestión', 34, rot=2)]
Us.golpe(301.87, 'De cobrar por tener un auto a cobrar por usarlo.', quitar=('form', 'desc'),
        tener=I(TENER + desplazar(auto(0, 0, P['rojo'], s=0.9, seed=257), 190, 400) + tira(400, 250, '$$$', 40, P['rojo'], P['papel'], seed=258), 'izq', 0, 5),
        flecha=I([flecha(590, 340, 690, 340, P['tinta'])], 'sello', 4),
        usar=I(USAR + desplazar(auto(0, 0, P['celeste'], s=0.9, seed=259, dispositivo=True), 800, 400) + tira(1020, 250, '$', 40, P['verde'], P['papel'], seed=260), 'der', 5, 5))

Vs = Escena('S5 · la gente cambia de opinión', f_mesa('#c4a07a'))
LINEA = [recorte(80, 380, 1120, 16, P['tinta'], seed=261, alma=False)]
Vs.golpe(308.18, 'El sentimiento de la gente ha ido evolucionando.',
        linea=I(LINEA + [tira(70, 60, 'la opinión pública cambia', 38, P['papel'], rot=-2, seed=262)[0], tira(70, 60, 'la opinión pública cambia', 38, P['papel'], rot=-2, seed=262)[1]], 'izq', 0, 6))
Vs.golpe(311.00, 'En 1974 el rechazo era total.',
        a74=I(tira(140, 400, '1974', 48, P['amarillo'], rot=-3, seed=263) + figura('raj', 180, 340, 1.1, enojo=True) + figura('ana', 290, 340, 1.1, enojo=True, brazo='arriba'), 'cae', 0, 5),
        rech=I([sello(110, 470, 'RECHAZO', 30, rot=-8)], 'sello', 4))
Vs.golpe(314.65, 'Mucho miedo de arruinar el comercio local.',
        miedo=I([nota(90, 560, 360, 'miedo por el comercio', 34, P['rojo2'], rot=-2)], 'sube', 0, 5))
Vs.golpe(317.08, 'Para 1998 la gente lo aceptó de forma pragmática.',
        a98=I(tira(560, 400, '1998', 48, P['papel'], rot=2, seed=264) + figura('mei', 600, 340, 1.1) + figura('teo', 710, 340, 1.1, alegre=True), 'cae', 0, 5),
        prag=I([nota(520, 470, 360, 'aceptación pragmática', 34, P['verde2'], rot=2)], 'sube', 4, 5))
VOLUM = desplazar(auto(0, 0, P['gris'], s=0.95, seed=265, figuras=('lin',)), 930, 330) + [
    recorte(1010, 160, 120, 90, P['tinta'], seed=266, rot=-4, detalle=f'<rect x="14" y="14" width="60" height="26" fill="{P["hoja"]}"/>')]
Vs.golpe(324.30, 'Con ERP 2.0 hubo fricción: aparatos demasiado voluminosos.',
        a20=I(tira(960, 400, 'ERP 2.0', 44, P['amarillo'], rot=-2, seed=267) + VOLUM, 'cae', 0, 5),
        queja=I([nota(900, 80, 360, '¡qué aparato tan grande!', 34, P['rojo2'], rot=-3), nota(960, 470, 300, 'tocó ajustar', 32, rot=2)], 'cae', 5, 5))

# ═════════════════════════════════════════════════════════════════════════
#  CIERRE · ¿es el precio el único camino?
# ═════════════════════════════════════════════════════════════════════════
Ws = Escena('Cierre · funciona', f_ciudad(22))
Ws.golpe(336.93, 'Cobrar por el espacio urbano funciona…',
        lema=I(tira(170, 60, 'cobrar por el espacio urbano', 40, P['papel'], rot=-2, seed=271), 'cae', 0, 5))
Ws.golpe(340.22, '…con tecnología dinámica y reinversión.',
        claves=I(tira(150, 590, 'tecnología dinámica', 32, P['amarillo'], rot=-3, seed=272) + tira(800, 596, 'reinversión', 32, P['amarillo'], rot=3, seed=273), 'sube', 0, 5),
        ok=I([visto(560, 572, 1.3)], 'sello', 4))
Xs = Escena('Cierre · la gran pregunta', f_mesa())
Xs.golpe(345.27, 'La gran pregunta: ¿es el precio el único camino?',
        preg=I(letras_recortadas(640 - ancho_letras('¿EL PRECIO?', 84) / 2, 230, '¿EL PRECIO?', 84, seed=281), 'cae', 0, 6),
        unico=I(tira(430, 400, '¿el único camino?', 40, P['papel'], rot=-1.5, seed=282), 'sube', 4, 5))
Ys = Escena('Cierre · Bogotá y Singapur', f_mesa('#c4a07a'))
BOG = [recorte(80, 70, 540, 560, P['crema'], seed=291, rot=-1.5, sombra=SOMBRA_ALTA), texto(80, 90, 540, 'BOGOTÁ', 44, P['tinta'], 900, 'center', -1.5, SLAB),
       nota(110, 150, 480, 'pico y placa solidario', 38, P['rojo2'], rot=-1.5),
       recorte(200, 220, 300, 120, P['amarillo'], seed=292, rot=-1.5), texto(200, 240, 300, 'ABC·123', 54, P['tinta'], 900, 'center', -1.5, SLAB)]
SGP = [recorte(660, 70, 540, 560, P['crema'], seed=293, rot=1.5, sombra=SOMBRA_ALTA), texto(660, 90, 540, 'SINGAPUR', 44, P['tinta'], 900, 'center', 1.5, SLAB),
       nota(690, 150, 480, 'cobro electrónico (ERP)', 38, P['azul'], rot=1.5)] + desplazar(portico(0, 0, 300, 120, seed=294, texto_='ERP'), 780, 350)
Ys.golpe(349.48, 'Comparado con el pico y placa solidario en Bogotá…',
        bog=I(BOG, 'izq', 0, 6),
        sgp=I(SGP, 'der', 3, 6))
Ys.golpe(354.48, 'Allá se paga para saltarse la restricción por placa; objetivo: recaudo.',
        bog2=I([nota(110, 370, 480, 'pagas para saltarte la restricción', 30, rot=-1.5),
                recorte(150, 470, 380, 70, P['rojo'], seed=295, rot=-1.5), texto(150, 482, 380, 'objetivo: recaudo', 32, P['papel'], 900, 'center', -1.5, SLAB)], 'sube', 0, 5))
Ys.golpe(360.68, 'Singapur ajusta precios minuto a minuto para mantener la vía despejada.',
        sgp2=I([nota(690, 380, 480, 'precio que cambia minuto a minuto', 30, rot=1.5),
                recorte(730, 470, 400, 70, P['verde'], seed=296, rot=1.5), texto(730, 482, 400, 'objetivo: vía despejada', 30, P['papel'], 900, 'center', 1.5, SLAB)], 'sube', 0, 5))
Ys.golpe(366.04, 'Contextos distintos, filosofías distintas.',
        dist=I([recorte(560, 270, 160, 160, P['papel'], forma='circulo', seed=297, sombra=SOMBRA_ALTA), texto(560, 270, 160, '≠', 120, P['rojo'], 900, 'center', 0, SLAB)], 'sello', 0))
Zs = Escena('Cierre · el futuro', mesa_kraft() + escenario(seed=30, horizonte=430) + calle(560, seed=31))
Zs.golpe(368.69, 'Todo un tema para reflexionar.',
        gente=I(figura('ana', 420, PISO, 1.4, mira=1) + figura('raj', 560, PISO, 1.4) + figura('mei', 700, PISO, 1.4, brazo='senala') + figura('teo', 840, PISO, 1.4, mira=-1), 'sube', 0, 6))
Zs.golpe(370.45, '¿Hacia dónde va el futuro de nuestras ciudades?',
        futuro=I(tira(250, 90, '¿hacia dónde van nuestras ciudades?', 40, P['papel'], rot=-2, seed=301), 'cae', 0, 5),
        preg=I(letras_recortadas(1080, 200, '?', 120, seed=302), 'cae', 4, 5))
Zs.golpe(372.90, 'Muchísimas gracias por acompañarnos.', quitar=('futuro', 'preg'),
        gracias=I(letras_recortadas(640 - ancho_letras('GRACIAS', 90) / 2, 150, 'GRACIAS', 90, seed=303), 'cae', 0, 6))


# ═════════════════════════════════════════════════════════════════════════
#  Salida: partes de ≤ 290 fotogramas cortando entre escenas
# ═════════════════════════════════════════════════════════════════════════

def salida(frames, parte, total_partes, t0):
    k = [0]
    diaps = []
    for i, f in enumerate(frames):
        notas = f'Parte {parte} · fotograma {i + 1}. ' + (f['esc'] + ' — ' + f['notas'] if f['notas'] else '')
        diaps.append(PAG.diapositiva(f['els'], f['exp'], notas.strip(), P['kraft'], k))
    obj = PAG.presentacion(f'Cobro por congestión en Singapur · Parte {parte} de {total_partes} (collage)', diaps,
                          PAG.anim(fps=FPS, exp=2, bucle=False, vib=2))
    ruta = AQUI / 'salida' / f'Singapur_collage_Parte{parte}de{total_partes}.json'
    tam = PAG.guardar(obj, ruta)
    tot = sum(f['exp'] for f in frames)
    print(f'Parte {parte}: {len(frames)} fotogramas · empieza {t0 / FPS:6.1f} s · dura {tot / FPS:5.1f} s · {tam / 1e6:.2f} MB · {frames[0]["esc"]} → {frames[-1]["esc"]}')
    return tot


if __name__ == '__main__':
    prob = GOLPES.sincronizar(AUDIO_FIN)
    for t, falta in prob:
        print(f'  ⚠ no cabe «{t}»: faltan {falta:.2f} s')
    total = sum(f['exp'] for f in FR)
    print(f'{len(FR)} fotogramas · {total / FPS:.1f} s (audio {AUDIO_FIN:.1f} s)')
    partes = PAG.partes_por_escena(FR)
    t0 = 0
    for p_, frs in enumerate(partes, 1):
        t0 += salida(frs, p_, len(partes), t0)
