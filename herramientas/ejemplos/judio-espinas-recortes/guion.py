# -*- coding: utf-8 -*-
# «El músico de las espinas» — adaptación en papel recortado del cuento de los hermanos Grimm
# «El judío en las espinas». Versión ÍNTEGRA (respeta todo el relato), narrada por un juglar, con
# diálogos de los personajes (bocas «auto» que mueven los labios con la voz). Estilo stop motion plano.
#
# Nota de contenido: el cuento original es antisemita; aquí el personaje del «judío» se adapta a un
# USURERO AVARO sin marca étnica ni religiosa, conservando la trama (el que robó y es castigado).
#
# Flujo B (animación primero, sin audio todavía): cada golpe lleva en las notas «— NARRACIÓN: …».
# Con herramientas/guion_voz.py se saca el guion para ElevenLabs; cuando llegue el audio, se re-ancla
# (correr este guion con --audio, o labios.py por parte) y la boca «auto» se sincroniza.
#
# Uso:
#   python3 guion.py                 → salida/El_musico_de_las_espinas_Parte{n}de{N}.json
#
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
HERR = AQUI.parent.parent
sys.path[:0] = [str(AQUI), str(HERR), str(HERR / 'motores' / 'recortes')]

import recortes as _R
from recortes import caja, texto, svg, pj, paisaje, grano, cielo_campus, kraft, tarjeta, burbuja, \
    reloj, farola, TINTA, LINEA, PAPEL, SOMBRA, SOMBRA_G, BISEL, CS, PO, PISO_CALLE, PISO_CARTELERA
from piezas import esc
import piezas_cuento as PC
from piezas_cuento import personaje, violin, arco, cerbatana, bolsa_oro, pajaro, arbol_copa, \
    chaparro, espinas, horca, letrero, monedas_mano, cielo_campo

from comun import golpes as GOLPES
from comun import pagina as PAG
from comun.golpes import I, Escena, desplazar

# ── sincronía de labios: dentro de un golpe, habla el personaje marcado en HABLA_DE ──
HABLA_DE = [None]        # 'mozo' | 'amo' | … → su boca normal se vuelve «auto»
_R.HABLANTE = lambda tipo: ('yo' if tipo == HABLA_DE[0] else 'otro') if HABLA_DE[0] else None

TITULO = 'El músico de las espinas'
FPS = 12
PISO = PISO_CALLE        # 628
GOLPES.configurar(fps=FPS, exp_mov=2, capa_final=lambda e: [grano(e.noche)])

# atajos de personaje que, además, fijan quién habla (para la boca «auto»)
def P(tipo, *a, habla=False, **k):
    if habla:
        HABLA_DE[0] = tipo
    out = personaje(tipo, *a, **k)
    return out


# ── vida ambiental: parpadeo + respiración para personajes quietos que escuchan ──
# Durante la pausa de un golpe (amb recorre k=0..K-1), el personaje respira (la cabeza
# sube y baja un pelo) y parpadea en un par de fotogramas. Da «vida» sin desplazarlo.
def vivo(tipo, cx, pie, s=1.0, mira=1, boca='sonrisa', brazo=None, k=0, K=6, resp=1.5):
    fase = [0, 1, 2, 1, 0, 0][k % 6]           # respiración suave: la cabeza sube y vuelve
    parp = (k % K) in (2, K - 1)               # parpadea a media pausa y al final
    return P(tipo, cx, pie, s, mira=mira, boca=boca, brazo=brazo,
             cabeza=-fase * resp, parpadeo=parp)

# ═════════════════════════════════════════════════════════════════════════
#   Las escenas del cuento. Cada golpe empieza en el segundo (estimado) en que
#   arranca su frase; sincronizar() reparte las pausas para que calce con la voz.
#   Los segundos son una ESTIMACIÓN (≈ 2,7 palabras/s); al llegar el audio real
#   se reemplazan por los de transcribir.py.
# ═════════════════════════════════════════════════════════════════════════

G = []   # lista de escenas, en orden

def escena(nombre, fondo, noche=False, entra='hoja'):
    """entra='hoja': la escena entra deslizándose (cambio de lugar). entra='corte': sin transición
    (misma localización que la anterior: evita un deslizamiento y un seam innecesarios)."""
    e = Escena(nombre, fondo, noche=noche, entra=entra)
    G.append(e)
    return e

def bolsillo_mozo(cx, pie, s=1.0, mira=1):
    """El violín colgado a la espalda del mozo (para cuando lo lleva pero no lo toca): a un costado,
    pequeño, sin cruzarle la cara."""
    lado = -1 if mira == 1 else 1   # al lado contrario al que mira (parece colgado a la espalda)
    return violin(cx + lado * 46 * s - 22, pie - 108 * s, 0.42, grupo='mozo', rot=lado * 18)


# ── 1 · Portada ──────────────────────────────────────────────────────────
A = escena('1 · Portada', PC.campo_decorado(
    arbustos=[(140, 616, 0.9), (1130, 618, 0.95)],
    flores_en=[(240, 654), (1020, 656)], matojos=[70, 1200]))
A.golpe(0.4, '— NARRACIÓN: El músico de las espinas. Un cuento tradicional de los hermanos Grimm.',
        titulo=I(PC.tarjeta_titulo(200, 120, 880, 230, '#fdf2d8', -1.5) + [
            texto(230, 150, 820, 'El músico<br>de las espinas', 70, '#7a3b14', 900, 'center', -1.5, CS, 1.05),
            texto(230, 300, 820, 'Cuento de los hermanos Grimm', 26, '#9e6a28', 800, 'center', -1.5, PO)], 'cae', 0, 6))
A.golpe(5.2, '', violin_p=I(violin(880, 430, 0.9, rot=-14), 'sube', 0, 5),
        pajarito=I(pajaro(300, 470, 1.1), 'izq', 2, 5),
        nube_der=I(PC.nube(520, 70, 1.0), None, amb=lambda k, K: PC.nube(520 + k * 6, 70, 1.0)))

# ── 2 · El criado fiel ───────────────────────────────────────────────────
casa_fondo = PC.campo_decorado(arbustos=[(560, 620, 0.85), (1120, 618, 0.9)],
                               flores_en=[(760, 656)], matojos=[640, 1180]) + [
    caja(40, 258, 468, 64, 'background:#8a4a1e;border-radius:10px 10px 0 0;' + SOMBRA_G),  # tejado
    caja(24, 300, 30, 36, 'background:#8a4a1e'), caja(20, 282, 38, 22, 'background:#6b3a16;border-radius:4px'),  # chimenea
    caja(60, 316, 420, 316, 'background:#c98a4a;border-radius:8px;' + PAPEL),            # casa del amo
    caja(60, 316, 420, 316, 'background:repeating-linear-gradient(0deg,rgba(0,0,0,0.05) 0 2px,transparent 2px 22px);border-radius:8px'),  # ladrillos
    caja(140, 430, 94, 202, 'background:#6b4a28;border-radius:8px 8px 0 0;' + BISEL),    # puerta
    caja(216, 520, 10, 10, 'background:#d4a017;border-radius:50%'),                      # picaporte
    caja(300, 386, 120, 96, 'background:#bfe3ff;border-radius:6px;' + BISEL),            # ventana
    caja(356, 386, 6, 96, 'background:#6b4a28'), caja(300, 430, 120, 6, 'background:#6b4a28')]  # cruz de la ventana
B = escena('2 · El criado fiel', casa_fondo)
B.golpe(9.5, '— NARRACIÓN: Un hombre rico tenía un criado que le servía con la mayor fidelidad.',
        mozo=I(lambda p: P('mozo', 760, PISO, 1.0, paso=int(p * 3) % 4, brazo='senala'), 'izq', 0, 6, amb=lambda k, K: P('mozo', 760, PISO, 1.0, paso=k % 4)))
B.golpe(14.5, '— NARRACIÓN: Era el primero que se levantaba por la mañana y el último que se acostaba por la noche.',
        sol=I([caja(1120, 60, 90, 90, 'background:#fde047;border-radius:50%;' + PAPEL)], 'cae', 0, 5))
B.golpe(20.5, '— NARRACIÓN: Lo difícil, de lo que los otros huían, lo hacía sin vacilar; nunca se quejaba y siempre estaba alegre.',
        mozo=I(lambda p: P('mozo', 760, PISO, 1.0, brazo='arriba', boca='grande'), None),
        herram=I([caja(900, PISO - 120, 16, 120, 'background:#6b4a28'), caja(876, PISO - 140, 64, 30, 'background:#9ca3af;border-radius:6px')], 'der', 2, 5))

# ── 3 · El amo no paga ───────────────────────────────────────────────────
C = escena('3 · El amo no paga', casa_fondo, entra='corte')
C.golpe(28.0, '— NARRACIÓN: Al cumplirse el plazo, el amo no le pagó. «Así ahorro mi dinero», pensaba, «y mi criado se queda».',
        amo=I(lambda p: P('amo', 420, PISO, 1.0, mira=1, boca='plana'), 'der', 0, 6),
        mozo=I(P('mozo', 780, PISO, 1.0, mira=-1), None))
C.golpe(35.0, '— NARRACIÓN: El criado no reclamó. El segundo año pasó igual: tampoco recibió su salario, pero nada dijo.',
        amo=I(lambda p: P('amo', 420, PISO, 1.0, mira=1, boca='triste', brazo='senala', habla=True), None),
        dos=I(letrero(500, 120, 'Año 2', 36, w=220, rot=-3), 'cae', 0, 5))
C.golpe(42.0, '— NARRACIÓN: Al terminar el tercer año, el amo por fin se acordó; llevó la mano al bolsillo, pero no sacó nada.',
        amo=I(lambda p: P('amo', 420, PISO, 1.0, mira=1, boca='o', brazo='senala'), None),
        tres=I(letrero(500, 120, 'Año 3', 36, w=220, rot=2), 'cae', 0, 5), quitar=('dos',))

# ── 4 · «Quiero ver el mundo» ────────────────────────────────────────────
D = escena('4 · Quiero ver el mundo', casa_fondo, entra='corte')
D.golpe(50.0, '— NARRACIÓN: Entonces el muchacho se decidió a hablar.',
        mozo=I(lambda p: P('mozo', 780, PISO, 1.0, mira=-1, boca='sonrisa'), None),
        amo=I(P('amo', 420, PISO, 1.0, mira=1), None))
D.golpe(54.0, '— NARRACIÓN: —Señor, os he servido fielmente tres años; dadme lo que en justicia me pertenece: quiero ver el mundo.',
        mozo=I(lambda p: P('mozo', 780, PISO, 1.0, mira=-1, boca='grande', brazo='arriba', habla=True), None),
        globo=I(burbuja(560, 300, 340, 'Quiero ver el mundo', 26, 'abajo-der'), 'sube', 0, 4))
D.golpe(61.5, '— NARRACIÓN: —Sí, amigo mío —respondió el avaro—, me has servido bien y se te pagará bien.',
        amo=I(lambda p: P('amo', 420, PISO, 1.0, mira=1, boca='grande', brazo='senala', habla=True), None),
        glob2=I(burbuja(360, 300, 320, 'Se te pagará bien', 26, 'abajo-izq'), 'sube', 0, 4), quitar=('globo',))
D.golpe(68.5, '— NARRACIÓN: Y le dio tres ochavos, uno a uno. «Un ochavo por cada año», dijo. «¡Buen salario!».',
        amo=I(lambda p: P('amo', 420, PISO, 1.0, mira=1, boca='o'), None),
        monedas=I(lambda p: monedas_mano(600, 420, 1 + int(p * 2)), 'crece', 0, 6), quitar=('glob2',))
D.golpe(76.0, '— NARRACIÓN: El pobre muchacho, que no entendía de monedas, tomó su capital.',
        mozo=I(lambda p: P('mozo', 780, PISO, 1.0, mira=-1, boca='grande'), None))
D.golpe(80.5, '— NARRACIÓN: «¡Qué lleno tengo el bolsillo!», pensó. «¿Qué cosa mala puede sucederme?».',
        glob3=I(burbuja(500, 280, 460, '¡Qué lleno tengo el bolsillo!', 26, 'abajo-der'), 'cae', 0, 4))

# ── 5 · El encuentro con el enano ────────────────────────────────────────
campo_chaparro = PC.campo_decorado(
    arbustos=[(140, 612, 0.9), (1050, 616, 0.8)],
    flores_en=[(380, 650), (720, 656)], piedras_en=[(480, 652)],
    matojos=[70, 250, 940, 1180]) + PC.arbol_copa(1150, 600, 240) + PC.chaparro(560, 600, 0.0)
E = escena('5 · El enano del chaparro', campo_chaparro)
E.golpe(87.0, '— NARRACIÓN: Se puso en camino por valles y montes, cantando y saltando de alegría.',
        mozo=I(lambda p: P('mozo', 200 + int(p * 180), PISO, 1.0, paso=int(p * 3) % 4, boca='grande'), 'izq', 0, 6,
               amb=lambda k, K: P('mozo', 280, PISO, 1.0, salto=[0, 14, 22, 10, 0, 0][k % 6], boca='grande')),
        notas_m=I([texto(120, 300, 80, '♪', 44, '#1d4ed8', 900, 'center'), texto(430, 250, 80, '♫', 40, '#7c3aed', 900, 'center')], 'cae', 2, 4))
E.golpe(93.0, '— NARRACIÓN: Cerca de un chaparro encontró a un hombrecillo.',
        enano=I(lambda p: P('enano', 860, PISO, 0.72, mira=-1, boca='sonrisa'), 'der', 0, 5),
        mozo=I(P('mozo', 280, PISO, 1.0, mira=1), None, amb=lambda k, K: vivo('mozo', 280, PISO, 1.0, mira=1, k=k, K=K)))
E.golpe(97.5, '— NARRACIÓN: —¿Dónde vas tan alegre? No tienes muchos cuidados, a lo que veo.',
        enano=I(lambda p: P('enano', 860, PISO, 0.72, mira=-1, boca='grande', brazo='senala', habla=True), None),
        mozo=I(P('mozo', 280, PISO, 1.0, mira=1), None, amb=lambda k, K: vivo('mozo', 280, PISO, 1.0, mira=1, k=k, K=K)),
        g1=I(burbuja(500, 300, 320, '¿Dónde vas tan alegre?', 24, 'abajo-der'), 'sube', 0, 4))
E.golpe(103.0, '— NARRACIÓN: —Soy rico —dijo el joven—, llevo en el bolsillo el salario de tres años. Tres ochavos, bien contados.',
        mozo=I(lambda p: P('mozo', 280, PISO, 1.0, mira=1, boca='grande', brazo='arriba', habla=True), None),
        enano=I(P('enano', 860, PISO, 0.72, mira=-1), None, amb=lambda k, K: vivo('enano', 860, PISO, 0.72, mira=-1, k=k, K=K)),
        g2=I(burbuja(160, 300, 320, 'Llevo tres ochavos', 24, 'abajo-izq'), 'sube', 0, 4), quitar=('g1',))
E.golpe(110.0, '— NARRACIÓN: —Escucha —dijo el enano—: soy un pobre en la última miseria. Dame tus tres ochavos; tú eres joven y ganarás el pan.',
        enano=I(lambda p: P('enano', 860, PISO, 0.72, mira=-1, boca='grande', brazo='arriba', habla=True), None),
        mozo=I(P('mozo', 280, PISO, 1.0, mira=1), None, amb=lambda k, K: vivo('mozo', 280, PISO, 1.0, mira=1, k=k, K=K)),
        g3=I(burbuja(470, 280, 360, 'Dame tus tres ochavos', 24, 'abajo-der'), 'sube', 0, 4), quitar=('g2',))

# ── 6 · El buen corazón del mozo ─────────────────────────────────────────
F = escena('6 · El buen corazón', campo_chaparro, entra='corte')
F.golpe(119.0, '— NARRACIÓN: El joven tenía buen corazón; se compadeció del hombrecillo.',
        enano=I(P('enano', 860, PISO, 0.72, mira=-1), None),
        mozo=I(lambda p: P('mozo', 280, PISO, 1.0, mira=1, boca='sonrisa', brazo='senala'), None),
        corazon=I([texto(560, 180, 160, '♥', 70, '#d1403f', 900, 'center')], 'crece', 0, 5))
F.golpe(125.0, '— NARRACIÓN: —Tómalos, por el amor de Dios —dijo—; yo bien puedo pasarme sin ellos.',
        mozo=I(lambda p: P('mozo', 280, PISO, 1.0, mira=1, boca='grande', brazo='arriba', habla=True), None),
        monedas=I(lambda p: monedas_mano(520, 360, 3), 'sube', 0, 4), quitar=('corazon',))
F.golpe(131.0, '— NARRACIÓN: —Tienes buen corazón —repuso el enano—. Pide tres cosas, y por cada ochavo tendrás una.',
        enano=I(lambda p: P('enano', 860, PISO, 0.72, mira=-1, boca='grande', brazo='arriba', habla=True), None),
        tres=I([texto(520, 170, 240, '1 · 2 · 3', 40, '#3f6b32', 900, 'center', 0, PO)], 'cae', 0, 4), quitar=('monedas',))

# ── 7 · Los tres deseos ──────────────────────────────────────────────────
Gx = escena('7 · Los tres deseos', campo_chaparro, entra='corte')
Gx.golpe(140.0, '— NARRACIÓN: —¿Entiendes de magia? Pues bien: primero, una cerbatana que no yerre nunca el blanco.',
        mozo=I(lambda p: P('mozo', 280, PISO, 1.0, mira=1, boca='grande', brazo='arriba', habla=True), None),
        enano=I(P('enano', 860, PISO, 0.72, mira=-1), None),
        d1=I(letrero(430, 140, '1 · Cerbatana infalible', 30, w=420, rot=-2), 'cae', 0, 5))
Gx.golpe(147.0, '— NARRACIÓN: —Segundo, un violín que obligue a bailar a todo el que lo oiga tocar.',
        d2=I(letrero(430, 215, '2 · Violín que hace bailar', 30, w=440, rot=1.5), 'cae', 0, 5))
Gx.golpe(153.0, '— NARRACIÓN: —Y tercero, que cuando pida algo a alguien, no pueda negármelo.',
        d3=I(letrero(430, 290, '3 · Nadie podrá negarte nada', 30, w=470, rot=-1), 'cae', 0, 5))
Gx.golpe(160.0, '— NARRACIÓN: —Todo lo tienes ya —dijo el enano, y entreabrió el chaparro.',
        enano=I(lambda p: P('enano', 860, PISO, 0.72, mira=-1, boca='grande', brazo='senala', habla=True), None),
        _chap=I(lambda p: PC.chaparro(560, 600, p), 'crece', 0, 6), quitar=('d1', 'd2', 'd3'))
Gx.golpe(167.0, '— NARRACIÓN: Allí estaban el violín y la cerbatana, como puestos a propósito, y se los dio.',
        violin_p=I(violin(560, 400, 0.85, rot=-8), 'sube', 0, 5),
        cerb=I(cerbatana(700, 470, 0.9, rot=-10), 'sube', 2, 5))
Gx.golpe(174.0, '— NARRACIÓN: —Cuando pidas algo, nadie podrá negártelo. «¿Qué más puedo desear?», se dijo el mozo, y siguió su camino.',
        mozo=I(lambda p: P('mozo', 280, PISO, 1.0, mira=1, boca='sonrisa', brazo='senala'), None),
        enano=I(P('enano', 860, PISO, 0.72, mira=-1, boca='sonrisa'), None))

# ── 8 · El pájaro en el árbol ────────────────────────────────────────────
campo_arbol = PC.campo_decorado(
    arbustos=[(120, 614, 0.85), (460, 620, 0.7)],
    flores_en=[(300, 652), (560, 656)], piedras_en=[(180, 650)],
    matojos=[60, 380, 640]) + PC.arbol_copa(980, 600, 320) + PC.espinas(820, 560, 320, 110)
H = escena('8 · El pájaro y el usurero', campo_arbol)
H.golpe(184.0, '— NARRACIÓN: Más lejos vio a un usurero avaro, inmóvil, escuchando el cántico de un pájaro en lo alto de un árbol.',
        pajaro=I(pajaro(940, 330, 1.2), 'cae', 0, 5),
        usur=I(lambda p: P('usurero', 700, PISO, 0.95, mira=1, boca='o'), 'der', 0, 6),
        mozo=I(P('mozo', 230, PISO, 1.0, mira=1) + bolsillo_mozo(230, PISO), None))
H.golpe(192.0, '— NARRACIÓN: —¡Maravilla! —exclamaba—. ¡Un animal tan pequeño con voz tan grande! Quisiera cogerlo.',
        usur=I(lambda p: P('usurero', 700, PISO, 0.95, mira=1, boca='grande', brazo='arriba', habla=True), None),
        g=I(burbuja(760, 230, 340, '¡Quisiera cogerlo!', 24, 'abajo-izq'), 'sube', 0, 4))
H.golpe(199.5, '— NARRACIÓN: —Si no quieres más que eso —dijo el mozo—, pronto estará en el suelo.',
        mozo=I(lambda p: P('mozo', 230, PISO, 1.0, mira=1, boca='grande', brazo='arriba', habla=True), None),
        cerb=I(cerbatana(250, PISO - 175, 0.9, rot=-26, grupo='mozo'), None), quitar=('g',))

# ── 9 · El disparo ───────────────────────────────────────────────────────
I9 = escena('9 · El disparo', campo_arbol, entra='corte')
I9.golpe(206.0, '— NARRACIÓN: Apuntó tan bien que el pájaro cayó entre las espinas que había al pie del árbol.',
        mozo=I(P('mozo', 230, PISO, 1.0, mira=1, boca='o', brazo='arriba') + PC.cerbatana(250, PISO - 175, 0.9, rot=-26, grupo='mozo'), None),
        usur=I(P('usurero', 700, PISO, 0.95, mira=1, boca='o'), None),
        dardo=I(lambda p: [caja(440 + int(p * 480), 410 - int(p * 80), 22, 5, 'background:#2a1708;border-radius:3px', rot=-6)], 'crece', 0, 4))
I9.golpe(211.0, '', pajaro_cae=I(lambda p: pajaro(880, 330 + int(p * 230), 1.0, canta=False), 'crece', 0, 5), quitar=('dardo',))
I9.golpe(214.5, '— NARRACIÓN: —Anda, avaro —dijo el mozo—, y coge tu pájaro.',
        mozo=I(lambda p: P('mozo', 230, PISO, 1.0, mira=1, boca='grande', brazo='senala', habla=True) + bolsillo_mozo(230, PISO), None),
        pajaro_s=I(pajaro(880, 560, 1.0, canta=False), None), quitar=('pajaro_cae',))
I9.golpe(220.0, '— NARRACIÓN: El usurero se puso a cuatro patas para meterse entre las espinas.',
        usur=I(lambda p: P('usurero', 760, PISO - 4, 0.95, mira=1, inclina=16, cabeza=20, boca='plana'), 'der', 0, 5))

# ── 10 · ¡A bailar! ──────────────────────────────────────────────────────
J = escena('10 · ¡A bailar!', campo_arbol, entra='corte')
HABLA_DE[0] = None
def usur_baila(salto, mira=1, boca='grande'):
    return P('usurero', 880, PISO, 0.95, mira=mira, brazo='arriba', boca=boca, salto=salto)
J.golpe(226.5, '— NARRACIÓN: En cuanto estuvo en medio, el mozo, por divertirse, tomó el violín y se puso a tocar.',
        usur=I(usur_baila(0), None),
        mozo=I(lambda p: P('mozo', 260, PISO, 1.0, mira=1, boca='sonrisa', brazo='senala') + violin(300, PISO - 150, 0.7, grupo='mozo', rot=-18) + arco(360, PISO - 120, 0.7, grupo='mozo'), None))
J.golpe(233.5, '— NARRACIÓN: Y el usurero empezó a mover los pies y a saltar; cuanto más tocaba, con más ardor bailaba.',
        usur=I(lambda p: usur_baila([0, 30, 50, 24][int(p * 3) % 4], mira=(1 if int(p * 4) % 2 else -1)), 'crece', 0, 8,
               amb=lambda k, K: usur_baila([0, 34, 54, 30, 10, 40][k % 6], mira=(1 if k % 2 else -1))))
J.golpe(241.0, '— NARRACIÓN: Pero las espinas le desgarraban la ropa, le arrancaban la barba y lo llenaban de arañazos.',
        rotos=I([texto(840, 300, 60, '✶', 30, '#d1403f', 900, 'center'), texto(1000, 360, 60, '✶', 26, '#d1403f', 900, 'center'),
                 texto(920, 420, 60, '✶', 24, '#a82c2b', 900, 'center')], 'crece', 0, 4))
J.golpe(248.0, '— NARRACIÓN: —¡Ah! ¿Qué música es esa? —gritó—. ¡Dejad el violín, yo no quiero bailar!',
        usur=I(lambda p: usur_baila([20, 48][int(p * 2) % 2], boca='grande'), None, amb=lambda k, K: usur_baila([18, 50, 30, 54][k % 4], boca='grande')),
        g=I(burbuja(980, 220, 290, '¡Yo no quiero bailar!', 22, 'abajo-izq'), 'sube', 0, 4))
J.golpe(255.0, '— NARRACIÓN: Pero el mozo seguía: «Has desollado a mucha gente; que te desuellen las espinas».',
        mozo=I(lambda p: P('mozo', 260, PISO, 1.0, mira=1, boca='grande', brazo='senala') + violin(300, PISO - 150, 0.7, grupo='mozo', rot=-18) + arco(360, PISO - 120, 0.7, grupo='mozo'), None),
        usur=I(usur_baila(40), None, amb=lambda k, K: usur_baila([24, 52, 34, 56][k % 4])), quitar=('g',))

# ── 11 · La bolsa de oro ─────────────────────────────────────────────────
K = escena('11 · La bolsa de oro', campo_arbol, entra='corte')
def mozo_toca(cx=260):
    return P('mozo', cx, PISO, 1.0, mira=1, boca='sonrisa', brazo='senala') + violin(cx + 40, PISO - 150, 0.7, grupo='mozo', rot=-18) + arco(cx + 100, PISO - 120, 0.7, grupo='mozo')
K.golpe(263.0, '— NARRACIÓN: —¡Desgraciado de mí! —exclamaba—. Te daré lo que quieras si dejas de tocar: una bolsa llena de oro.',
        mozo=I(mozo_toca(), None),
        usur=I(lambda p: usur_baila([20, 50][int(p * 2) % 2], boca='grande'), None, amb=lambda k, K: usur_baila([22, 52, 30, 54][k % 4], boca='grande')),
        bolsa=I(bolsa_oro(1050, 300, 0.9), 'cae', 0, 5))
K.golpe(271.0, '— NARRACIÓN: —Ya que eres tan generoso —dijo el mozo—, dejo de tocar; pero bailas con gran perfección.',
        mozo=I(lambda p: P('mozo', 260, PISO, 1.0, mira=1, boca='grande', brazo='senala') + violin(300, PISO - 150, 0.7, grupo='mozo', rot=-18), None),
        usur=I(usur_baila(0, boca='triste'), None))
K.golpe(279.0, '— NARRACIÓN: Tomó la bolsa y siguió su camino.',
        mozo=I(lambda p: P('mozo', 260 + int(p * 60), PISO, 1.0, mira=1, boca='sonrisa', paso=int(p * 3) % 4) + violin(300 + int(p * 60), PISO - 150, 0.7, grupo='mozo', rot=-10), 'crece', 0, 5),
        bolsa=I(lambda p: bolsa_oro(330, PISO - 120, 0.6, monedas=False), None), quitar=('bolsa',))

# ── 12 · La denuncia ante el juez ────────────────────────────────────────
sala_fondo = kraft('#e9d8b4') + [
    caja(0, 540, 1280, 180, 'background:#8a6a3e;border-top:4px solid #5c4323'),          # piso de madera
    caja(430, 120, 420, 150, 'background:#5c4323;border-radius:10px;' + SOMBRA_G),       # estrado
    texto(430, 165, 420, 'TRIBUNAL', 44, '#f4e4c1', 900, 'center', 0, PO)]
L = escena('12 · Ante el juez', sala_fondo)
L.golpe(285.0, '— NARRACIÓN: El usurero corrió a la ciudad, a buscar al juez.',
        usur=I(lambda p: P('usurero', 300, 540, 1.0, mira=1, paso=int(p * 3) % 4, boca='triste'), 'izq', 0, 6),
        juez=I(P('juez', 640, 540, 1.05, mira=-1), None))
L.golpe(291.0, '— NARRACIÓN: —¡Señor! Me han despojado y robado en el camino: mi ropa hecha jirones, mi cuerpo arañado, ¡mi dinero robado!',
        usur=I(lambda p: P('usurero', 300, 540, 1.0, mira=1, boca='grande', brazo='arriba', habla=True), None),
        g=I(burbuja(330, 220, 440, '¡Me han robado en el camino!', 24, 'abajo-izq'), 'sube', 0, 4))
L.golpe(299.0, '— NARRACIÓN: —¿Un soldado te puso así, a sablazos? —preguntó el juez.',
        juez=I(lambda p: P('juez', 640, 540, 1.05, mira=-1, boca='grande', habla=True), None),
        g2=I(burbuja(640, 230, 330, '¿Fue un soldado?', 24, 'abajo-der'), 'sube', 0, 4), quitar=('g',))
L.golpe(305.5, '— NARRACIÓN: —No llevaba espada —dijo—, sino una cerbatana al hombro y un violín al cuello.',
        usur=I(lambda p: P('usurero', 300, 540, 1.0, mira=1, boca='grande', brazo='senala', habla=True), None),
        g3=I(burbuja(330, 230, 380, 'Cerbatana y violín', 24, 'abajo-izq'), 'sube', 0, 4), quitar=('g2',))

# ── 13 · Prenden al mozo ─────────────────────────────────────────────────
M = escena('13 · Prenden al mozo', sala_fondo, entra='corte')
M.golpe(313.0, '— NARRACIÓN: El juez mandó a sus hombres; pronto encontraron al mozo con la bolsa de oro encima.',
        juez=I(P('juez', 640, 540, 1.05, mira=-1, brazo='senala'), None),
        mozo=I(lambda p: P('mozo', 980, 540, 1.0, mira=-1, boca='triste') + bolsillo_mozo(980, 540), 'der', 0, 6),
        guardia=I(P('amo', 1130, 540, 1.0, mira=-1, boca='plana'), 'der', 2, 5))   # reuso 'amo' como alguacil
M.golpe(321.0, '— NARRACIÓN: —Yo no lo toqué —dijo el mozo—; él me dio el oro por su voluntad, para que callara mi violín.',
        mozo=I(lambda p: P('mozo', 980, 540, 1.0, mira=-1, boca='grande', brazo='arriba', habla=True) + bolsillo_mozo(980, 540), None),
        g=I(burbuja(640, 220, 380, 'Él me lo dio por su voluntad', 22, 'abajo-der'), 'sube', 0, 4))
M.golpe(329.0, '— NARRACIÓN: —¡Toma las mentiras al vuelo, como moscas! —gritó el usurero.',
        usur=I(lambda p: P('usurero', 300, 540, 1.0, mira=1, boca='grande', brazo='arriba', habla=True), None),
        g2=I(burbuja(330, 220, 320, '¡Mentiras al vuelo!', 22, 'abajo-izq'), 'sube', 0, 4), quitar=('g',))
M.golpe(336.0, '— NARRACIÓN: El juez no le creyó: «Los avaros no regalan su dinero». Y condenó al muchacho a la horca.',
        juez=I(lambda p: P('juez', 640, 540, 1.05, mira=-1, boca='grande', brazo='arriba', habla=True), None),
        sello=I([texto(430, 300, 420, 'CULPABLE', 44, '#a82c2b', 900, 'center', -6, PO)], 'sello', 0, 3), quitar=('g2',))

# ── 14 · Camino de la horca ──────────────────────────────────────────────
plaza_fondo = PC.campo_decorado(
    arbustos=[(80, 616, 0.8)],
    piedras_en=[(520, 652), (760, 650)], matojos=[40, 300, 1180]) + PC.horca(980, PISO, 360)
N = escena('14 · Un último deseo', plaza_fondo)
# multitud de la plaza
def gente_plaza(k=0):
    cols = ['#d1403f', '#2563eb', '#f59e0b', '#15803d', '#7c3aed', '#0ea5e9', '#db2777']
    o = []
    for j in range(7):
        x = 120 + j * 150
        salto = 8 if (j + k) % 2 == 0 else 0
        o += _R.gente_mini(x, 560 - salto, cols[j % len(cols)], s=1.1)
    return o
N.golpe(345.0, '— NARRACIÓN: Cuando lo llevaban a la horca, el usurero aún le gritaba: «¡Perro músico, ya vas a pagar!».',
        mult=I(gente_plaza(0), None),
        mozo=I(lambda p: P('mozo', 720, PISO, 1.0, mira=1, boca='triste') + violin(760, PISO - 150, 0.6, grupo='mozo', rot=-10), 'izq', 0, 6),
        usur=I(P('usurero', 360, PISO, 0.95, mira=1, boca='grande', brazo='arriba'), None))
N.golpe(353.0, '— NARRACIÓN: El mozo subió tranquilo la escalera, pero en el último peldaño se volvió hacia el juez.',
        mozo=I(lambda p: P('mozo', 900, PISO - 40, 1.0, mira=-1, boca='plana') + violin(940, PISO - 190, 0.6, grupo='mozo', rot=-10), None),
        juez=I(P('juez', 180, PISO, 1.0, mira=1), None), quitar=('usur',))
N.golpe(360.0, '— NARRACIÓN: —Concededme una cosa antes de morir. —Te la concedo —dijo el juez—, mientras no pidas la vida.',
        mozo=I(lambda p: P('mozo', 900, PISO - 40, 1.0, mira=-1, boca='grande', habla=True) + violin(940, PISO - 190, 0.6, grupo='mozo', rot=-10), None),
        g=I(burbuja(520, 240, 360, 'Concededme una cosa', 24, 'abajo-izq'), 'sube', 0, 4))
N.golpe(368.0, '— NARRACIÓN: —No pido la vida: solo tocar, por última vez, el violín.',
        mozo=I(lambda p: P('mozo', 900, PISO - 40, 1.0, mira=-1, boca='grande', brazo='arriba', habla=True) + violin(940, PISO - 190, 0.6, grupo='mozo', rot=-10), None),
        g2=I(burbuja(520, 240, 360, 'Tocar el violín', 24, 'abajo-izq'), 'sube', 0, 4), quitar=('g',))
N.golpe(375.0, '— NARRACIÓN: —¡Por amor de Dios, no se lo permitáis! —gritó el usurero—. ¡Atadme, atadme bien!',
        usur=I(P('usurero', 360, PISO, 0.95, mira=1, boca='grande', brazo='arriba'), 'izq', 0, 5),
        g3=I(burbuja(360, 230, 300, '¡Atadme bien!', 24, 'abajo-izq'), 'sube', 0, 4), quitar=('g2',))

# ── 15 · El baile final ──────────────────────────────────────────────────
O = escena('15 · El baile de todos', plaza_fondo, entra='corte')
HABLA_DE[0] = None
def plaza_baila(k):
    cols = ['#d1403f', '#2563eb', '#f59e0b', '#15803d', '#7c3aed', '#0ea5e9', '#db2777']
    o = []
    for j in range(7):
        x = 120 + j * 150
        salto = [0, 26, 44, 20][(j + k) % 4]
        o += _R.gente_mini(x, 560 - salto, cols[j % len(cols)], s=1.1)
    return o
O.golpe(382.0, '— NARRACIÓN: Al primer golpe de arco, todos empezaron a moverse: el juez, el escribano, los guardias.',
        mozo=I(lambda p: P('mozo', 900, PISO - 40, 1.0, mira=-1, boca='sonrisa', brazo='senala') + violin(940, PISO - 190, 0.6, grupo='mozo', rot=-10), None),
        mult=I(lambda p: plaza_baila(int(p * 3)), 'crece', 0, 6, amb=lambda k, K: plaza_baila(k)),
        juez=I(lambda p: P('juez', 180, PISO, 1.0, mira=1, brazo='arriba', salto=[0, 30, 50][int(p * 2) % 3]), None, amb=lambda k, K: P('juez', 180, PISO, 1.0, mira=1, brazo='arriba', salto=[0, 30, 50, 24, 44, 10][k % 6])))
O.golpe(390.0, '— NARRACIÓN: Al segundo golpe, todos saltaban y bailaban; el juez y el usurero, más alto que nadie.',
        usur=I(lambda p: P('usurero', 360, PISO, 0.95, mira=1, brazo='arriba', salto=[0, 40, 60][int(p * 2) % 3], boca='grande'), 'izq', 0, 5,
               amb=lambda k, K: P('usurero', 360, PISO, 0.95, mira=1, brazo='arriba', salto=[10, 50, 70, 40, 60, 20][k % 6], boca='grande')))
O.golpe(398.0, '— NARRACIÓN: Bailaban gordos y flacos, jóvenes y viejos; hasta los perros se alzaban sobre las patas.',
        perro=I(lambda p: [caja(1100, PISO - 70, 50, 70, 'background:#8a5a2a;border-radius:20px 20px 8px 8px;' + PAPEL),
                           caja(1108, PISO - 110, 40, 44, 'background:#9e6a34;border-radius:50%;' + PAPEL),
                           caja(1116, PISO - 96, 8, 8, 'background:#1c1917;border-radius:50%')], 'sube', 0, 5))
O.golpe(406.0, '— NARRACIÓN: Las cabezas chocaban y la multitud gemía. «¡Te perdono —gritó el juez—, pero deja de tocar!».',
        juez=I(lambda p: P('juez', 180, PISO, 1.0, mira=1, brazo='arriba', boca='grande', salto=40, habla=True), None,
               amb=lambda k, K: P('juez', 180, PISO, 1.0, mira=1, brazo='arriba', boca='grande', salto=[20, 50, 70, 40][k % 4])),
        g=I(burbuja(360, 200, 340, '¡Te perdono, deja de tocar!', 22, 'abajo-izq'), 'sube', 0, 4))

# ── 16 · La confesión ────────────────────────────────────────────────────
Q = escena('16 · La confesión', plaza_fondo, entra='corte')
HABLA_DE[0] = None
Q.golpe(414.0, '— NARRACIÓN: El mozo colgó el violín del cuello y bajó. Se acercó al usurero, caído en el suelo.',
        mozo=I(lambda p: P('mozo', 700, PISO, 1.0, mira=1, boca='sonrisa') + bolsillo_mozo(700, PISO), 'der', 0, 6),
        usur=I(P('usurero', 380, PISO - 4, 0.95, mira=-1, inclina=14, cabeza=18, boca='triste'), None))
Q.golpe(421.0, '— NARRACIÓN: —Confiesa de dónde salió tu oro, o vuelvo a tocar.',
        mozo=I(lambda p: P('mozo', 700, PISO, 1.0, mira=1, boca='grande', brazo='senala', habla=True) + bolsillo_mozo(700, PISO), None),
        g=I(burbuja(520, 250, 320, '¿De dónde salió tu oro?', 24, 'abajo-der'), 'sube', 0, 4))
Q.golpe(428.0, '— NARRACIÓN: —¡Lo robé, lo robé! —exclamó el usurero—. Tú lo habías ganado bien.',
        usur=I(lambda p: P('usurero', 380, PISO, 0.95, mira=-1, boca='grande', brazo='arriba', habla=True), None),
        g2=I(burbuja(360, 240, 300, '¡Lo robé, lo robé!', 24, 'abajo-izq'), 'sube', 0, 4), quitar=('g',))
Q.golpe(435.0, '— NARRACIÓN: Entonces el juez prendió al usurero y lo hizo ahorcar, como el ladrón que era.',
        juez=I(P('juez', 1050, PISO, 1.0, mira=-1, brazo='senala'), 'der', 0, 5),
        sello=I([texto(430, 180, 420, 'JUSTICIA', 40, '#15803d', 900, 'center', -5, PO)], 'sello', 0, 3), quitar=('g2',))

# ── 17 · Cierre ──────────────────────────────────────────────────────────
R = escena('17 · Colorín colorado', PC.campo_decorado(
    arbustos=[(160, 616, 0.9), (1120, 618, 0.9)],
    flores_en=[(260, 654), (980, 656)], matojos=[80, 520, 1190]))
R.golpe(443.0, '— NARRACIÓN: Y el buen músico siguió su camino, con su violín, su oro y su buena suerte.',
        mozo=I(lambda p: P('mozo', 300 + int(p * 120), PISO, 1.0, paso=int(p * 3) % 4, boca='grande') + violin(340 + int(p * 120), PISO - 150, 0.6, grupo='mozo', rot=-10), 'izq', 0, 6,
               amb=lambda k, K: P('mozo', 420, PISO, 1.0, boca='grande', salto=[0, 16, 24, 10, 0, 0][k % 6]) + violin(460, PISO - 150, 0.6, grupo='mozo', rot=-10)),
        notas_m=I([texto(160, 300, 80, '♪', 44, '#1d4ed8', 900, 'center'), texto(620, 250, 80, '♫', 40, '#7c3aed', 900, 'center')], 'cae', 2, 4))
R.golpe(450.0, '— NARRACIÓN: Colorín colorado, este cuento se ha acabado.',
        nube_fin=I(PC.nube(480, 80, 1.0), None, amb=lambda k, K: PC.nube(480 + k * 6, 80, 1.0)),
        fin=I(PC.tarjeta_titulo(300, 150, 680, 180, '#fdf2d8', -1.5) + [
            texto(330, 185, 620, 'Colorín colorado,<br>este cuento se ha acabado', 38, '#7a3b14', 900, 'center', -1.5, CS, 1.15)], 'cae', 0, 6))

# ═════════════════════════════════════════════════════════════════════════
#  Sincronizar y guardar en partes
# ═════════════════════════════════════════════════════════════════════════
AUDIO_FIN = 456.0   # estimación de la duración de la narración (se ajusta con el audio real)

def labios_desde_notas():
    """Sin audio aún: deja las notas con la narración. La boca «auto» aletea genérica en la página."""
    return None

if __name__ == '__main__':
    problemas = GOLPES.sincronizar(AUDIO_FIN)
    for golpe, falta in problemas:
        print(f'⚠ no cabe «{golpe}»: faltan {falta:.2f} s (adelanta el golpe o acorta su entrada)')
    partes = PAG.partes_por_escena(GOLPES.FR)
    N = len(partes)
    SALIDA = AQUI / 'salida'
    t_acum = 0.0
    print(f'\n{TITULO} — {len(GOLPES.FR)} fotogramas, {N} partes:')
    for i, frs in enumerate(partes, 1):
        k = [0]
        diaps = []
        for j, f in enumerate(frs):
            notas = f'Parte {i} · fotograma {j + 1}. ' + (f['esc'] + ('. ' + f['notas'] if f['notas'] else '')).strip()
            diaps.append(PAG.diapositiva(f['els'], f['exp'], notas, '#ffffff', k))
        obj = PAG.presentacion(f'{TITULO} · Parte {i} de {N}', diaps, PAG.anim(fps=FPS, exp=2, bucle=False, vib=2))
        ruta = SALIDA / f'El_musico_de_las_espinas_Parte{i}de{N}.json'
        bytes_ = PAG.guardar(obj, ruta)
        dur = PAG.duracion(diaps, FPS)
        print(f'  {ruta.name}: {len(diaps)} fotogramas · {PAG.mmss(dur)} · empieza en {PAG.mmss(t_acum)} · '
              f'{bytes_ / 1e6:.2f} MB · {frs[0]["esc"]} → {frs[-1]["esc"]}')
        t_acum += dur
