# Piezas de papel recortado para la animación (HTML absoluto sobre 1280×720, compatible con la página).
import math, html

CS = "'Comic Sans MS','Comic Relief','Chalkboard SE',sans-serif"
PO = "'Poppins','Comic Sans MS',sans-serif"
TINTA = '#1c1917'
SOMBRA = 'box-shadow:4px 6px 0 rgba(0,0,0,0.22)'
SOMBRA_G = 'box-shadow:7px 10px 0 rgba(0,0,0,0.28)'


def n(v):
    s = f'{v:.1f}'
    return s[:-2] if s.endswith('.0') else s


def caja(x, y, w, h, css, grupo=None, rot=0, origen=None, t='forma'):
    g = f' data-grupo="{grupo}"' if grupo else ''
    tr = f';transform:rotate({n(rot)}deg)' if abs(rot) > 0.05 else ''
    org = f';transform-origin:{origen}' if origen and abs(rot) > 0.05 else ''
    return f'<div data-t="{t}"{g} style="position:absolute;left:{n(x)}px;top:{n(y)}px;width:{n(w)}px;height:{n(h)}px;{css}{tr}{org}"></div>'


def texto(x, y, w, contenido, size=28, color=TINTA, weight=700, align='left', rot=0, font=CS, lh=1.15, grupo=None, extra=''):
    g = f' data-grupo="{grupo}"' if grupo else ''
    tr = f';transform:rotate({n(rot)}deg)' if abs(rot) > 0.05 else ''
    return (f'<div data-t="texto"{g} style="position:absolute;left:{n(x)}px;top:{n(y)}px;width:{n(w)}px;font-size:{n(size)}px;'
            f'font-weight:{weight};color:{color};text-align:{align};line-height:{lh};font-family:{font}{tr}{extra and ";" + extra}">{contenido}</div>')


def esc(t):
    return html.escape(t, quote=False)


# ─────────────────────────────────────────────────────────────────────────
#  Personajes originales de papel recortado
# ─────────────────────────────────────────────────────────────────────────

TIPOS = {
    # Valentina: estudiante de pregrado, pelo crespo, gafas, buzo amarillo
    'valen': dict(piel='#c68a5e', ropa='#facc15', pantalon='#1e3a8a', zapato='#b91c1c', pelo='#2b1a12', peinado='crespo', gafas=True, mochila='#0f766e'),
    # Santiago: estudiante, chaqueta verde con franja, pelo castaño
    'santi': dict(piel='#fdd9b5', ropa='#15803d', pantalon='#374151', zapato='#111827', pelo='#6b3e1e', peinado='corto', gafas=False, mochila='#ea580c', franja='#facc15'),
    # Profe Ramírez: docente, canoso, barba, saco café y corbata
    'profe': dict(piel='#e8b48a', ropa='#8d6e63', pantalon='#3f3f46', zapato='#1c1917', pelo='#d4d4d8', peinado='calvo', gafas=True, barba='#9ca3af', corbata='#b91c1c'),
    # Luz: administrativa, moño, cárdigan morado y carné
    'luz': dict(piel='#8d5a3b', ropa='#7c3aed', pantalon='#1f2937', zapato='#7f1d1d', pelo='#111827', peinado='mono', gafas=False, carne=True),
    # Andrés: ciclista con casco
    'andres': dict(piel='#fdd9b5', ropa='#f97316', pantalon='#111827', zapato='#0ea5e9', pelo='#3b2314', peinado='casco', gafas=False, casco='#14b8a6'),
}


def rot_punto(px_, py_, deg):
    a = math.radians(deg)
    return px_ * math.cos(a) - py_ * math.sin(a), px_ * math.sin(a) + py_ * math.cos(a)


def persona(tipo, x, y, s=1.0, grupo=None, paso=None, boca='sonrisa', mira=1, brazo=None, parpadeo=False, sin_mochila=False, cabeza=0, inclina=0):
    """Personaje con la cabeza en (x, y). paso: 0..3 ciclo de caminata o None (quieto).
    brazo: None | 'saluda' | 'senala' | 'arriba' (brazo derecho). mira: 1 derecha, -1 izquierda."""
    c = TIPOS[tipo]
    grupo = grupo or tipo
    out = []
    B = f'border:{n(max(2, 3 * s))}px solid {TINTA}'
    pierna = {None: (0, 0), 0: (-16, 16), 1: (0, 0), 2: (16, -16), 3: (0, 0)}[paso]
    bob = {None: 0, 0: 0, 1: -7, 2: 0, 3: -7}[paso]
    brazo_sw = {None: (0, 0), 0: (12, 12), 1: (0, 0), 2: (-12, -12), 3: (0, 0)}[paso]
    y = y + bob * s

    def X(l, w):  # espejo horizontal alrededor del centro de la cabeza (40)
        return x + (l if mira == 1 else 80 - l - w) * s

    oy = [0.0, 0.0]  # desplazamiento de la cabeza (dx, dy) para cabecear al hablar

    def P(l, t, w, h, css, rot=0, origen=None):
        out.append(caja(X(l, w) + oy[0], y + t * s + oy[1], w * s, h * s, css, grupo, rot * mira, origen))

    # mochila (detrás)
    if c.get('mochila') and not sin_mochila:
        P(-16, 76, 34, 54, f'background:{c["mochila"]};{B};border-radius:10px;{SOMBRA}')
    # piernas (giran desde la cadera) y zapatos
    for i, (l0, ang) in enumerate(((20, pierna[0]), (40, pierna[1]))):
        P(l0, 134, 22, 36, f'background:{c["pantalon"]};{B};border-radius:4px', ang, '50% 0')
        dx, dy = rot_punto(0, 34, ang * mira)
        cx = (X(l0, 22) + 11 * s) + dx * s
        cy = y + 134 * s + dy * s
        zx = cx - (8 if mira == 1 else 24) * s
        out.append(caja(zx, cy - 4 * s, 32 * s, 14 * s, f'background:{c["zapato"]};border:2px solid {TINTA};border-radius:{n(9*s)}px {n(9*s)}px 3px 3px', grupo))
    # brazos (giran desde el hombro) y manos
    brazos = [(-9, 14 + brazo_sw[0]), (67, -14 + brazo_sw[1])]
    if brazo == 'saluda':
        brazos[1] = (67, -150)
    elif brazo == 'senala':
        brazos[1] = (67, -100)
    elif brazo == 'arriba':
        brazos[1] = (67, -170)
    manos = []
    for l0, ang in brazos:
        P(l0, 80, 22, 46, f'background:{c["ropa"]};{B};border-radius:12px', ang, '50% 0')
        dx, dy = rot_punto(0, 44, ang * mira)
        manos.append((X(l0, 22) + 11 * s + dx * s, y + 80 * s + dy * s))
    # cuerpo
    P(3, 72, 74, 72, f'background:{c["ropa"]};{B};border-radius:18px 18px 8px 8px;{SOMBRA}')
    if c.get('franja'):
        P(3, 100, 74, 10, f'background:{c["franja"]};border-left:3px solid {TINTA};border-right:3px solid {TINTA}')
    if c.get('corbata'):
        P(35, 76, 10, 40, f'background:{c["corbata"]};border:2px solid {TINTA};border-radius:2px 2px 6px 6px')
        P(26, 72, 28, 12, f'background:#f5f5f4;border:2px solid {TINTA};border-radius:0 0 10px 10px')
    if c.get('carne'):
        P(30, 74, 4, 30, 'background:#0ea5e9', 18)
        P(30, 100, 20, 24, f'background:#ffffff;border:2px solid {TINTA};border-radius:3px')
    for mx, my in manos:
        out.append(caja(mx - 10 * s, my - 10 * s, 20 * s, 20 * s, f'background:{c["piel"]};border:2px solid {TINTA};border-radius:50%', grupo))
    # cabeza (puede cabecear: se desplaza un poco respecto al cuerpo)
    oy[0] = inclina * s * mira
    oy[1] = cabeza * s
    pz = c['peinado']
    if pz == 'crespo':
        for l, t, d in ((-8, 0, 34), (16, -10, 36), (44, -6, 34), (60, 10, 30), (-12, 22, 30)):
            P(l, t, d, d, f'background:{c["pelo"]};{B};border-radius:50%')
    if pz == 'mono':
        P(24, -18, 32, 30, f'background:{c["pelo"]};{B};border-radius:50%')
    P(0, 4, 80, 78, f'background:{c["piel"]};{B};border-radius:50%;{SOMBRA}')
    if pz == 'corto':
        P(2, 0, 78, 30, f'background:{c["pelo"]};{B};border-radius:40px 40px 8px 30px')
        P(44, 16, 30, 14, f'background:{c["pelo"]};border-radius:0 0 14px 14px', -12)
    elif pz == 'crespo':
        P(6, 2, 68, 24, f'background:{c["pelo"]};border-radius:34px 34px 10px 10px')
    elif pz == 'mono':
        P(4, 2, 72, 26, f'background:{c["pelo"]};{B};border-radius:40px 40px 10px 10px')
    elif pz == 'calvo':
        P(-4, 28, 18, 30, f'background:{c["pelo"]};{B};border-radius:10px 0 0 12px')
        P(66, 28, 18, 30, f'background:{c["pelo"]};{B};border-radius:0 10px 12px 0')
    elif pz == 'casco':
        P(-4, -6, 88, 40, f'background:{c["casco"]};{B};border-radius:44px 44px 6px 6px')
        P(30, -6, 20, 40, 'background:rgba(255,255,255,0.55);border-radius:6px')
        P(60, 28, 30, 8, f'background:{c["casco"]};border:2px solid {TINTA};border-radius:4px')
    # barba
    if c.get('barba'):
        P(8, 50, 64, 34, f'background:{c["barba"]};{B};border-radius:0 0 34px 34px')
    # ojos
    dxp = 3 * (1 if mira == 1 else -1)
    for l in (19, 41):
        if parpadeo:
            P(l, 44, 20, 4, f'background:{TINTA};border-radius:2px')
        else:
            P(l, 32, 20, 24, f'background:#ffffff;border:2px solid {TINTA};border-radius:50%')
    if not parpadeo:
        for l in (26, 48):
            out.append(caja(X(l, 6) + dxp * s + oy[0], y + 41 * s + oy[1], 6 * s, 6 * s, 'background:#000000;border-radius:50%', grupo))
    if c.get('gafas'):
        for l in (16, 39):
            P(l, 30, 26, 28, f'background:transparent;border:3px solid {TINTA};border-radius:50%')
    # boca
    if boca == 'o':
        P(33, 62, 14, 14, f'background:#7f1d1d;border:2px solid {TINTA};border-radius:50%')
    elif boca == 'grande':
        P(28, 60, 24, 16, f'background:#7f1d1d;border:2px solid {TINTA};border-radius:3px 3px 14px 14px')
    elif boca == 'plana':
        P(32, 66, 16, 4, f'background:{TINTA};border-radius:2px')
    elif boca == 'triste':
        P(31, 64, 18, 9, f'background:transparent;border-top:3px solid {TINTA};border-radius:12px 12px 0 0')
    else:
        P(31, 62, 18, 9, f'background:#ffffff;border:2px solid {TINTA};border-radius:0 0 12px 12px')
    return out


def gente_mini(x, y, color, piel='#fdd9b5', s=1.0, grupo=None, salto=0):
    """Personita sencilla para multitudes."""
    y = y - salto
    return [
        caja(x, y + 26 * s, 34 * s, 36 * s, f'background:{color};border:2px solid {TINTA};border-radius:12px 12px 4px 4px', grupo),
        caja(x + 2 * s, y, 30 * s, 30 * s, f'background:{piel};border:2px solid {TINTA};border-radius:50%', grupo),
        caja(x + 10 * s, y + 10 * s, 4 * s, 4 * s, 'background:#000;border-radius:50%', grupo),
        caja(x + 20 * s, y + 10 * s, 4 * s, 4 * s, 'background:#000;border-radius:50%', grupo),
    ]


# ─────────────────────────────────────────────────────────────────────────
#  Vehículos
# ─────────────────────────────────────────────────────────────────────────

def rueda(cx, cy, r, giro, grupo):
    return [
        caja(cx - r, cy - r, 2 * r, 2 * r, f'background:#1f2937;border:3px solid {TINTA};border-radius:50%', grupo),
        caja(cx - r * 0.45, cy - r * 0.45, r * 0.9, r * 0.9, 'background:#9ca3af;border:2px solid #111;border-radius:50%', grupo),
        caja(cx - r * 0.8, cy - 2, r * 1.6, 4, 'background:#e5e7eb', grupo, giro),
    ]


def bus_articulado(x, y, giro=0, grupo='bus', color='#dc2626'):
    """Bus articulado rojo (troncal), ~560 px de largo."""
    o = []
    for sx, w in ((0, 290), (300, 260)):
        o.append(caja(x + sx, y, w, 120, f'background:{color};border:3px solid {TINTA};border-radius:14px;{SOMBRA}', grupo))
        for k in range(int((w - 30) // 58)):
            o.append(caja(x + sx + 18 + k * 58, y + 18, 46, 40, f'background:#bae6fd;border:2px solid {TINTA};border-radius:6px', grupo))
        o.append(caja(x + sx, y + 72, w, 12, 'background:#fef2f2;opacity:0.9', grupo))
    o.append(caja(x + 288, y + 10, 14, 104, 'background:#111827;border-radius:3px', grupo))
    o.append(caja(x + 548, y + 20, 14, 30, f'background:#fde68a;border:2px solid {TINTA};border-radius:4px', grupo))
    for cx in (60, 230, 360, 500):
        o += rueda(x + cx, y + 122, 22, giro, grupo)
    return o


def bus_zonal(x, y, giro=0, grupo='sitp'):
    o = [caja(x, y, 260, 110, f'background:#2563eb;border:3px solid {TINTA};border-radius:16px;{SOMBRA}', grupo)]
    for k in range(4):
        o.append(caja(x + 16 + k * 58, y + 16, 46, 38, f'background:#bae6fd;border:2px solid {TINTA};border-radius:6px', grupo))
    o.append(caja(x, y + 66, 260, 10, 'background:#ffffff', grupo))
    for cx in (52, 206):
        o += rueda(x + cx, y + 112, 20, giro, grupo)
    return o


def carro(x, y, color='#64748b', giro=0, grupo='carro'):
    o = [
        caja(x + 30, y, 110, 50, f'background:{color};border:3px solid {TINTA};border-radius:24px 30px 4px 4px', grupo),
        caja(x + 44, y + 10, 38, 30, f'background:#bae6fd;border:2px solid {TINTA};border-radius:10px 4px 2px 2px', grupo),
        caja(x + 88, y + 10, 38, 30, f'background:#bae6fd;border:2px solid {TINTA};border-radius:4px 12px 2px 2px', grupo),
        caja(x, y + 40, 180, 46, f'background:{color};border:3px solid {TINTA};border-radius:16px;{SOMBRA}', grupo),
        caja(x + 166, y + 50, 14, 14, f'background:#fde68a;border:2px solid {TINTA};border-radius:4px', grupo),
    ]
    for cx in (40, 140):
        o += rueda(x + cx, y + 88, 18, giro, grupo)
    return o


def moto(x, y, giro=0, grupo='moto'):
    o = rueda(x + 20, y + 60, 20, giro, grupo) + rueda(x + 120, y + 60, 20, giro, grupo)
    o += [
        caja(x + 20, y + 30, 100, 26, f'background:#0f172a;border:3px solid {TINTA};border-radius:16px 30px 8px 8px', grupo),
        caja(x + 40, y + 20, 50, 16, f'background:#f97316;border:2px solid {TINTA};border-radius:8px', grupo),
        caja(x + 104, y + 6, 8, 40, f'background:#334155;border:2px solid {TINTA}', grupo, -20),
    ]
    return o


def bici(x, y, giro=0, grupo='bici'):
    o = rueda(x + 24, y + 56, 26, giro, grupo) + rueda(x + 136, y + 56, 26, giro, grupo)
    o += [
        caja(x + 24, y + 30, 112, 7, f'background:#14b8a6;border:2px solid {TINTA};border-radius:4px', grupo),
        caja(x + 36, y + 36, 70, 7, f'background:#14b8a6;border:2px solid {TINTA};border-radius:4px', grupo, 35),
        caja(x + 52, y + 14, 7, 46, f'background:#14b8a6;border:2px solid {TINTA};border-radius:4px', grupo, -15),
        caja(x + 40, y + 8, 34, 9, f'background:{TINTA};border-radius:5px', grupo),
        caja(x + 124, y + 2, 7, 52, f'background:#14b8a6;border:2px solid {TINTA};border-radius:4px', grupo, 15),
        caja(x + 116, y - 2, 30, 7, f'background:{TINTA};border-radius:4px', grupo),
    ]
    return o


# ─────────────────────────────────────────────────────────────────────────
#  Escenarios y tarjetas
# ─────────────────────────────────────────────────────────────────────────

def cielo_campus(noche=False, edificio=True, nubes_dx=0):
    B = f'border:3px solid {TINTA}'
    cielo = '#0f2419' if noche else '#cdeefd'
    o = [caja(0, 0, 1280, 720, f'background:{cielo}')]
    if noche:
        o.append(caja(1090, 50, 80, 80, f'background:#fef9c3;{B};border-radius:50%;{SOMBRA}'))
        for sx, sy in ((120, 60), (300, 120), (520, 50), (760, 140), (930, 70), (640, 200)):
            o.append(caja(sx, sy, 8, 8, 'background:#fef08a;border-radius:50%'))
    else:
        o.append(caja(1100, 40, 90, 90, f'background:#fde047;{B};border-radius:50%;{SOMBRA}'))
        o.append(caja(140 + nubes_dx, 70, 180, 54, f'background:#ffffff;border:2px solid {TINTA};border-radius:30px;{SOMBRA}'))
        o.append(caja(760 + nubes_dx * 0.6, 120, 200, 58, f'background:#ffffff;border:2px solid {TINTA};border-radius:30px;{SOMBRA}'))
    # cerros orientales
    c1, c2, c3 = ('#1b4332', '#163a2b', '#122f23') if noche else ('#52b788', '#40916c', '#2d6a4f')
    o.append(caja(-80, 300, 620, 300, f'background:{c1};{B};border-radius:300px 300px 0 0;{SOMBRA}'))
    o.append(caja(420, 260, 560, 340, f'background:{c2};{B};border-radius:280px 280px 0 0;{SOMBRA}'))
    o.append(caja(860, 320, 520, 280, f'background:{c3};{B};border-radius:260px 260px 0 0;{SOMBRA}'))
    if edificio:
        pared = '#334155' if noche else '#f8fafc'
        o.append(caja(930, 330, 250, 200, f'background:{pared};{B};{SOMBRA_G}'))
        o.append(caja(910, 312, 290, 26, f'background:#7f1d1d;{B};border-radius:4px'))
        o.append(texto(930, 350, 250, 'CIUDAD<br>UNIVERSITARIA', 22, '#fde68a' if noche else '#7f1d1d', 900, 'center', font=CS))
        for k in range(3):
            o.append(caja(955 + k * 75, 420, 50, 44, f'background:{"#fde68a" if noche else "#bae6fd"};border:2px solid {TINTA};border-radius:4px'))
        o.append(caja(1025, 474, 60, 56, f'background:#78350f;{B};border-radius:28px 28px 0 0'))
    suelo = '#1e293b' if noche else '#74c69d'
    o.append(caja(0, 520, 1280, 200, f'background:{suelo};border-top:3px solid {TINTA}'))
    o.append(caja(0, 560, 1280, 90, f'background:#475569;border-top:3px solid {TINTA};border-bottom:3px solid {TINTA}'))
    for xx in (60, 330, 600, 870, 1140):
        o.append(caja(xx, 600, 120, 10, 'background:#facc15;border-radius:4px'))
    return o


def kraft(color='#e9d8b4'):
    """Fondo de cartulina con textura de líneas suaves."""
    return [caja(0, 0, 1280, 720, f'background:{color}'),
            caja(0, 0, 1280, 720, 'background:repeating-linear-gradient(0deg,rgba(0,0,0,0.035) 0 2px,transparent 2px 9px)')]


def tarjeta(x, y, w, h, color='#fffbeb', rot=0, borde=TINTA, cinta=True):
    o = [caja(x, y, w, h, f'background:{color};border:3px solid {borde};border-radius:16px;{SOMBRA_G}', rot=rot)]
    if cinta:
        o.append(caja(x + w / 2 - 60, y - 14, 120, 28, 'background:#fde68a;border:2px solid #b45309;opacity:0.88', rot=rot + 2))
    return o


def titulo_escena(numero, txt, color='#7f1d1d'):
    """Banda de título de capítulo en la parte superior."""
    return [
        caja(40, 26, 1200, 84, f'background:{color};border:3px solid {TINTA};border-radius:14px;{SOMBRA}', rot=-0.8),
        caja(56, 36, 66, 64, f'background:#facc15;border:3px solid {TINTA};border-radius:50%', rot=-0.8),
        texto(56, 47, 66, numero, 30, TINTA, 900, 'center', -0.8, PO),
        texto(140, 44, 1080, esc(txt), 38, '#ffffff', 900, 'left', -0.8, CS),
    ]


def burbuja(x, y, w, contenido, size=24, cola='abajo-izq', h=None, color='#ffffff'):
    lineas = max(1, math.ceil(len(contenido) * size * 0.62 / (w - 30)))
    h = h or int(lineas * size * 1.25 + 30)
    o = [caja(x, y, w, h, f'background:{color};border:3px solid {TINTA};border-radius:22px;{SOMBRA}')]
    if cola == 'abajo-izq':
        o.append(caja(x + 30, y + h - 12, 26, 26, f'background:{color};border-right:3px solid {TINTA};border-bottom:3px solid {TINTA}', rot=45))
    elif cola == 'abajo-der':
        o.append(caja(x + w - 56, y + h - 12, 26, 26, f'background:{color};border-right:3px solid {TINTA};border-bottom:3px solid {TINTA}', rot=45))
    o.append(texto(x + 15, y + 14, w - 30, esc(contenido), size, TINTA, 700, 'center'))
    return o


def cifra(x, y, w, numero, etiqueta, color='#15803d', rot=0, tam=64, tam_et=22, fondo='#fffbeb'):
    lineas = max(1, math.ceil(len(etiqueta) * tam_et * 0.56 / (w - 36)))
    hh = tam * 1.15 + lineas * tam_et * 1.22 + 40
    return tarjeta(x, y, w, hh, fondo, rot) + [
        texto(x + 14, y + 16, w - 28, esc(numero), tam, color, 900, 'center', rot, PO, 1.05),
        texto(x + 18, y + 22 + tam * 1.12, w - 36, esc(etiqueta), tam_et, '#1f2933', 700, 'center', rot, CS, 1.2),
    ]


def reloj(cx, cy, r, horas, minutos=0):
    a_h = (horas % 12 + minutos / 60) * 30
    a_m = minutos * 6
    o = [caja(cx - r, cy - r, 2 * r, 2 * r, f'background:#ffffff;border:6px solid {TINTA};border-radius:50%;{SOMBRA_G}')]
    for k in range(12):
        dx, dy = rot_punto(0, -(r - 18), k * 30)
        o.append(caja(cx + dx - 4, cy + dy - 4, 8, 8, f'background:{TINTA};border-radius:50%'))
    o.append(caja(cx - 5, cy - r * 0.5, 10, r * 0.5, f'background:{TINTA};border-radius:5px', rot=a_h, origen='50% 100%'))
    o.append(caja(cx - 3, cy - r * 0.78, 6, r * 0.78, 'background:#dc2626;border-radius:3px', rot=a_m, origen='50% 100%'))
    o.append(caja(cx - 10, cy - 10, 20, 20, f'background:#facc15;border:3px solid {TINTA};border-radius:50%'))
    return o


def farola(x, y, encendida=True, alto=250):
    o = [caja(x, y, 12, alto, f'background:#94a3b8;border:2px solid #000')]
    o.append(caja(x - 18, y - 16, 48, 22, f'background:#475569;border:2px solid #000;border-radius:10px 10px 2px 2px'))
    if encendida:
        o.insert(0, caja(x - 104, y, 220, alto, 'background:#fef08a;border-radius:110px 110px 0 0;opacity:0.25'))
    return o


def grano():
    """Grano de cartulina encima del fondo (una sola pieza, sin clics)."""
    return caja(0, 0, 1280, 720, 'background:repeating-radial-gradient(circle at 30% 40%,rgba(0,0,0,0.025) 0 1px,transparent 1px 4px),repeating-linear-gradient(115deg,rgba(255,255,255,0.05) 0 3px,transparent 3px 11px);pointer-events:none')
