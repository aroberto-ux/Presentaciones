# Estilo «collage de papel rasgado» (original, distinto del de recortes planos):
# piezas con borde rasgado que deja ver el alma blanca del papel, cartón kraft de fondo, papel periódico,
# papeles con trama, letras en tiras recortadas y figuras esbeltas de papel (sin boca: la voz es narradora).
import math, random, html, base64

FPS = 12
W, H = 1280, 720


def n(v):
    v = round(float(v), 1)
    return str(int(v)) if v == int(v) else str(v)


def esc(t):
    return html.escape(t, quote=False)


P = dict(kraft='#c9a27e', kraft2='#b48a60', crema='#f3ead6', papel='#fbf7ee', alma='#fdfaf2',
         rojo='#cf3a3f', rojo2='#9e2a2f', azul='#1f4e79', azul2='#173a5c', celeste='#79b8dc', mar='#3a86b9',
         verde='#3d9461', verde2='#22603f', hoja='#7cbf6b', amarillo='#f2b134', mostaza='#d99a23', naranja='#e2703a',
         rosa='#e79aa0', gris='#9aa3ad', gris2='#6c757f', tinta='#2a2420', asfalto='#4a4e57', cielo='#bfe0ee',
         piel1='#e9b993', piel2='#b9805a', piel3='#7c4f35', noche='#22324f')
SLAB = "'Roboto Slab', Georgia, serif"
MANO = "Caveat, 'Comic Sans MS', cursive"

SOMBRA = 'filter:drop-shadow(-2px 3px 2px rgba(60,35,15,0.30))'
SOMBRA_ALTA = 'filter:drop-shadow(-5px 8px 6px rgba(60,35,15,0.32))'

_ruido = ('<svg xmlns="http://www.w3.org/2000/svg" width="260" height="260"><filter id="f"><feTurbulence type="fractalNoise" '
          'baseFrequency="0.6 0.95" numOctaves="2" seed="3"/><feColorMatrix values="0 0 0 0 0.32 0 0 0 0 0.22 0 0 0 0 0.10 0 0 0 0.6 -0.25"/>'
          '</filter><rect width="260" height="260" filter="url(#f)"/></svg>')
FIBRA = 'url(data:image/svg+xml;base64,' + base64.b64encode(_ruido.encode()).decode() + ')'


# ─────────────────────────────────────────────────────────────────────────
#  Geometría del borde rasgado
# ─────────────────────────────────────────────────────────────────────────

def _rasgar(pts, amp, paso, rnd):
    """Subdivide cada lado y desplaza los puntos perpendicularmente: borde de papel rasgado.
    En piezas grandes el paso crece para no pasar de ~190 puntos por contorno."""
    m = len(pts)
    perimetro = sum(math.hypot(pts[(i + 1) % m][0] - pts[i][0], pts[(i + 1) % m][1] - pts[i][1]) for i in range(m))
    paso = max(paso, perimetro / 190)
    out = []
    for i in range(m):
        (x1, y1), (x2, y2) = pts[i], pts[(i + 1) % m]
        L = math.hypot(x2 - x1, y2 - y1) or 1
        k = max(1, int(L / paso))
        nx, ny = -(y2 - y1) / L, (x2 - x1) / L
        for j in range(k):
            t = j / k
            d = rnd.uniform(-amp, amp) if j else rnd.uniform(-amp * 0.4, amp * 0.4)
            out.append((x1 + (x2 - x1) * t + nx * d, y1 + (y2 - y1) * t + ny * d))
    return out


def _d(pts):
    """Trazo compacto (coordenadas relativas enteras): la página descarta atributos SVG de 2000 caracteres o más."""
    x0, y0 = round(pts[0][0]), round(pts[0][1])
    out = [f'M{x0} {y0}l']
    px, py = x0, y0
    for x, y in pts[1:]:
        xi, yi = round(x), round(y)
        out.append(f'{xi - px} {yi - py}')
        px, py = xi, yi
    d = out[0] + ' '.join(out[1:]) + 'z'
    assert len(d) < 1900, f'trazo demasiado largo ({len(d)})'
    return d


def _expandir(pts, e):
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    out = []
    for x, y in pts:
        dx, dy = x - cx, y - cy
        L = math.hypot(dx, dy) or 1
        out.append((x + dx / L * e, y + dy / L * e))
    return out


def forma_pts(forma, w, h, pts=None):
    if forma == 'rect':
        return [(0, 0), (w, 0), (w, h), (0, h)]
    if forma in ('circulo', 'ovalo'):
        k = max(14, int((w + h) / 9))
        return [(w / 2 + w / 2 * math.cos(2 * math.pi * i / k), h / 2 + h / 2 * math.sin(2 * math.pi * i / k)) for i in range(k)]
    if forma == 'trap':          # trapecio (cuerpo)
        return [(w * 0.22, 0), (w * 0.78, 0), (w, h), (0, h)]
    if forma == 'tri':
        return [(w / 2, 0), (w, h), (0, h)]
    if forma == 'cupula':        # medio círculo arriba
        k = 16
        return [(w / 2 + w / 2 * math.cos(math.pi + math.pi * i / k), h - h * math.sin(math.pi * i / k)) for i in range(k + 1)]
    if forma == 'poli':
        return list(pts)
    raise ValueError(forma)


# ─────────────────────────────────────────────────────────────────────────
#  Pieza básica: recorte de papel rasgado (alma blanca + color + detalle)
# ─────────────────────────────────────────────────────────────────────────

def recorte(x, y, w, h, color, forma='rect', seed=1, rot=0, pts=None, alma=True, sombra=SOMBRA, grupo=None,
            detalle='', amp=1.3, paso=10, opacidad=None, origen='50% 50%'):
    """Recorte de papel con borde rasgado. detalle: SVG extra en coordenadas locales (0..w, 0..h)."""
    rnd = random.Random(seed * 7919 + int(w) * 31 + int(h))
    base = forma_pts(forma, w, h, pts)
    pad = 6
    capas = ''
    if alma:
        capas += f'<path d="{_d(_rasgar(_expandir(base, 2.6), amp * 1.5, paso, rnd))}" fill="{P["alma"]}"/>'
    capas += f'<path d="{_d(_rasgar(base, amp, paso, rnd))}" fill="{color}"/>'
    capas += detalle
    g = f' data-grupo="{grupo}"' if grupo else ''
    tr = f';transform:rotate({n(rot)}deg);transform-origin:{origen}' if abs(rot) > 0.05 else ''
    op = f';opacity:{opacidad}' if opacidad is not None else ''
    return (f'<div data-t="forma"{g} style="position:absolute;left:{n(x - pad)}px;top:{n(y - pad)}px;width:{n(w + 2 * pad)}px;'
            f'height:{n(h + 2 * pad)}px;{sombra}{tr}{op}">'
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{n(-pad)} {n(-pad)} {n(w + 2 * pad)} {n(h + 2 * pad)}" '
            f'width="{n(w + 2 * pad)}" height="{n(h + 2 * pad)}">{capas}</svg></div>')


def svg_libre(x, y, w, h, contenido, sombra='', grupo=None, rot=0):
    g = f' data-grupo="{grupo}"' if grupo else ''
    tr = f';transform:rotate({n(rot)}deg)' if abs(rot) > 0.05 else ''
    return (f'<div data-t="forma"{g} style="position:absolute;left:{n(x)}px;top:{n(y)}px;width:{n(w)}px;height:{n(h)}px;{sombra}{tr}">'
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {n(w)} {n(h)}" width="{n(w)}" height="{n(h)}">{contenido}</svg></div>')


def texto(x, y, w, t, size=28, color=None, weight=700, align='left', rot=0, font=SLAB, lh=1.12, grupo=None, extra=''):
    color = color or P['tinta']
    g = f' data-grupo="{grupo}"' if grupo else ''
    tr = f';transform:rotate({n(rot)}deg)' if abs(rot) > 0.05 else ''
    return (f'<div data-t="texto"{g} style="position:absolute;left:{n(x)}px;top:{n(y)}px;width:{n(w)}px;font-size:{n(size)}px;'
            f'font-weight:{weight};color:{color};text-align:{align};line-height:{lh};font-family:{font}{tr}{";" + extra if extra else ""}">{t}</div>')


# ─────────────────────────────────────────────────────────────────────────
#  Fondos
# ─────────────────────────────────────────────────────────────────────────

def mesa_kraft(color=None):
    """Cartón kraft de fondo (la mesa del animador), con fibra."""
    c = color or P['kraft']
    return [f'<div data-t="forma" style="position:absolute;left:0px;top:0px;width:1280px;height:720px;background:{FIBRA},{c};background-size:260px 260px,auto"></div>']


def luz(noche=False):
    """Luz cálida desde arriba a la izquierda, esquinas en penumbra y fibra encima."""
    luz_ = ('radial-gradient(ellipse 70% 65% at 15% 5%,rgba(255,238,200,0.22),rgba(255,238,200,0) 70%)' if not noche else
            'radial-gradient(ellipse 60% 55% at 20% 10%,rgba(190,210,255,0.16),rgba(190,210,255,0) 70%)')
    vig = f'radial-gradient(ellipse 88% 88% at 50% 45%,rgba(40,20,5,0) 60%,rgba(40,20,5,{0.34 if noche else 0.24}) 100%)'
    return f'<div data-t="forma" style="position:absolute;left:0px;top:0px;width:1280px;height:720px;background:{FIBRA},{luz_},{vig};background-size:260px 260px,100% 100%,100% 100%;pointer-events:none"></div>'


def escenario(cielo=None, suelo=None, seed=1, horizonte=520, noche=False):
    """Una «escena» de papel puesta sobre el kraft: cielo rasgado y franja de suelo."""
    c = cielo or (P['noche'] if noche else P['cielo'])
    s = suelo or P['hoja']
    return [recorte(26, 24, 1228, horizonte - 10, c, seed=seed, sombra=SOMBRA),
            recorte(14, horizonte - 24, 1252, 720 - horizonte + 10, s, seed=seed + 1, sombra=SOMBRA_ALTA)]


def calle(y=560, seed=5, x0=14, x1=1266):
    """Franja de asfalto con líneas rasgadas."""
    lineas = ''.join(f'<rect x="{xx}" y="52" width="70" height="7" rx="2" fill="{P["papel"]}"/>' for xx in range(30, int(x1 - x0) - 60, 140))
    return [recorte(x0, y, x1 - x0, 112, P['asfalto'], seed=seed, detalle=lineas, sombra=SOMBRA)]


# ─────────────────────────────────────────────────────────────────────────
#  Letras: tiras de papel recortado
# ─────────────────────────────────────────────────────────────────────────

def tira(x, y, t, size=40, fondo=None, color=None, rot=0, seed=3, pad=(16, 8), w=None, font=SLAB, grupo=None, sombra=SOMBRA):
    """Texto sobre una tira de papel rasgada (como recortada de una revista)."""
    fondo = fondo or P['papel']
    color = color or P['tinta']
    ancho = w or (len(t) * size * 0.56 + 2 * pad[0])
    alto = size * 1.18 + 2 * pad[1]
    return [recorte(x, y, ancho, alto, fondo, seed=seed, rot=rot, grupo=grupo, sombra=sombra),
            texto(x, y + pad[1] + size * 0.02, ancho, esc(t), size, color, 800, 'center', rot, font, 1.12, grupo)]


def letras_recortadas(x, y, t, size=64, rot=0, seed=11, grupo=None):
    """Título «nota de rescate»: cada letra en su papelito de color, ligeramente girado."""
    rnd = random.Random(seed)
    fondos = [P['papel'], P['amarillo'], P['rojo'], P['celeste'], P['crema'], P['verde']]
    o, cx = [], x
    for i, ch in enumerate(t):
        if ch == ' ':
            cx += size * 0.42
            continue
        f = fondos[rnd.randrange(len(fondos))]
        col = P['papel'] if f in (P['rojo'], P['verde']) else P['tinta']
        w = size * (0.74 if ch not in 'MW' else 0.95)
        r = rnd.uniform(-7, 7) + rot
        dy = rnd.uniform(-5, 5)
        o.append(recorte(cx, y + dy, w, size * 1.12, f, seed=seed + i, rot=r, grupo=grupo))
        o.append(texto(cx, y + dy + size * 0.06, w, esc(ch), size * 0.86, col, 900, 'center', r, SLAB, 1.1, grupo))
        cx += w + size * 0.06
    return o


def ancho_letras(t, size=64):
    return sum((size * 0.42) if c == ' ' else size * ((0.74 if c not in 'MW' else 0.95) + 0.06) for c in t)


def sello(x, y, t, size=34, color=None, rot=-8, w=None, grupo=None):
    """Sello de goma (tinta roja con marco), sin papel: se «estampa» sobre lo que haya."""
    color = color or P['rojo']
    w = w or len(t) * size * 0.72 + 48
    h = size * 1.5
    return (f'<div data-t="forma"{" data-grupo=" + chr(34) + grupo + chr(34) if grupo else ""} style="position:absolute;left:{n(x)}px;top:{n(y)}px;width:{n(w)}px;height:{n(h)}px;'
            f'border:5px solid {color};border-radius:10px;opacity:0.88;transform:rotate({n(rot)}deg);box-sizing:border-box;'
            f'display:flex;align-items:center;justify-content:center;white-space:nowrap;color:{color};font-family:{SLAB};font-weight:900;font-size:{n(size)}px;letter-spacing:2px">{esc(t)}</div>')


def nota(x, y, w, t, size=30, color=None, rot=0, grupo=None):
    """Anotación a mano (Caveat)."""
    return texto(x, y, w, t, size, color or P['tinta'], 700, 'left', rot, MANO, 1.05, grupo)


# ─────────────────────────────────────────────────────────────────────────
#  Papeles con trama (detalles SVG dentro del recorte)
# ─────────────────────────────────────────────────────────────────────────

def renglones_periodico(w, h, margen=10, alto=4, sep=9, seed=2, color='#7b7b7b'):
    rnd = random.Random(seed)
    s = ''
    y = margen + 18
    s += f'<rect x="{margen}" y="{margen}" width="{n(w - 2 * margen)}" height="12" fill="#4a4a4a"/>'
    while y < h - margen:
        ancho = (w - 2 * margen) * rnd.uniform(0.7, 1.0)
        s += f'<rect x="{margen}" y="{n(y)}" width="{n(ancho)}" height="{alto}" fill="{color}"/>'
        y += sep
    return s


def rayas(w, h, color, sep=12, grosor=5):
    return ''.join(f'<rect x="{n(x)}" y="2" width="{grosor}" height="{n(h - 4)}" fill="{color}"/>' for x in range(4, int(w) - 4, sep))


def puntos(w, h, color, sep=14, r=2.2):
    return ''.join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}"/>' for x in range(8, int(w) - 4, sep) for y in range(8, int(h) - 4, sep))


def ventanas(w, h, color, cols=3, filas=5, mx=10, my=12):
    s = ''
    cw = (w - 2 * mx) / cols
    fh = (h - 2 * my) / filas
    for i in range(cols):
        for j in range(filas):
            s += f'<rect x="{n(mx + i * cw + cw * 0.18)}" y="{n(my + j * fh + fh * 0.2)}" width="{n(cw * 0.64)}" height="{n(fh * 0.55)}" fill="{color}"/>'
    return s


# ─────────────────────────────────────────────────────────────────────────
#  Figuras de papel (originales): esbeltas, cabeza redonda, ojos de punto, sin boca
# ─────────────────────────────────────────────────────────────────────────

FIGURAS = {
    'ana': dict(piel=P['piel1'], ropa=P['rojo'], pelo='#3a2418', pant=P['azul2'], peinado='largo'),
    'teo': dict(piel=P['piel2'], ropa=P['verde'], pelo='#1d1410', pant='#3b3b3b', peinado='corto'),
    'mei': dict(piel=P['piel1'], ropa=P['amarillo'], pelo='#151515', pant=P['gris2'], peinado='moño'),
    'raj': dict(piel=P['piel3'], ropa=P['celeste'], pelo='#141010', pant=P['tinta'], peinado='corto'),
    'lin': dict(piel=P['piel2'], ropa=P['naranja'], pelo='#5a3420', pant=P['azul'], peinado='largo'),
}


def figura(nombre, cx, pie, s=1.0, paso=None, mira=1, brazo=None, cabeza=0, seed=None, grupo=None, enojo=False, alegre=False):
    """Figura de papel parada con los pies en y=pie. paso 0..3 = ciclo de caminar. brazo: None|'arriba'|'senala'|'cabeza'."""
    f = FIGURAS[nombre]
    g = grupo or nombre
    sd = seed if seed is not None else sum(map(ord, nombre))
    k = s
    o = []
    alto_p, alto_c, r_cab = 58 * k, 64 * k, 21 * k
    pierna = {None: (0, 0), 0: (-12, 12), 1: (-4, 4), 2: (12, -12), 3: (4, -4)}[paso]
    bob = {None: 0, 0: 0, 1: -2, 2: 0, 3: -2}[paso] * k
    # sombra de contacto
    o.append(f'<div data-t="forma" data-grupo="{g}" style="position:absolute;left:{n(cx - 34 * k)}px;top:{n(pie - 6 * k)}px;width:{n(68 * k)}px;height:{n(12 * k)}px;'
             f'background:radial-gradient(ellipse,rgba(50,30,10,0.35),rgba(50,30,10,0) 70%)"></div>')
    # piernas (tiras finas que giran desde la cadera)
    for lado, ang in ((-1, pierna[0]), (1, pierna[1])):
        o.append(recorte(cx + lado * 7 * k - 6 * k, pie - alto_p + bob, 12 * k, alto_p, f['pant'], seed=sd + lado + 3, rot=ang * mira,
                         origen='50% 0%', grupo=g, amp=0.8, paso=8))
    # cuerpo (trapecio)
    cy = pie - alto_p - alto_c + 6 * k + bob
    o.append(recorte(cx - 26 * k, cy, 52 * k, alto_c, f['ropa'], forma='trap', seed=sd + 7, grupo=g))
    # brazos: giran desde el hombro; positivo = la mano va hacia la izquierda de la pantalla
    pose = {None: 0, 'arriba': 165, 'senala': 90, 'cabeza': 150, 'saluda': 140}[brazo]
    for lado in (-1, 1):
        frente = (lado == 1) == (mira == 1)
        ang = (8 if lado == -1 else -8)
        if frente and pose:
            ang = -pose if lado == 1 else pose
        bx = cx + lado * 21 * k - 5 * k
        o.append(recorte(bx, cy + 6 * k, 10 * k, 46 * k, f['ropa'], seed=sd + 11 + lado, rot=ang, origen='50% 6%', grupo=g, amp=0.8, paso=8))
    # cabeza
    hy = cy - 2 * r_cab + 4 * k + cabeza * k
    o.append(recorte(cx - r_cab, hy, 2 * r_cab, 2 * r_cab, f['piel'], forma='circulo', seed=sd + 21, grupo=g))
    # pelo
    pz = f['peinado']
    if pz == 'largo':
        o.append(recorte(cx - r_cab * 1.12, hy - r_cab * 0.18, r_cab * 2.24, r_cab * 1.7, f['pelo'], forma='cupula', seed=sd + 23, grupo=g))
        o.append(recorte(cx - r_cab * 1.12, hy + r_cab * 0.6, r_cab * 0.5, r_cab * 1.7, f['pelo'], seed=sd + 24, grupo=g))
        o.append(recorte(cx + r_cab * 0.62, hy + r_cab * 0.6, r_cab * 0.5, r_cab * 1.7, f['pelo'], seed=sd + 25, grupo=g))
    elif pz == 'moño':
        o.append(recorte(cx - r_cab * 1.06, hy - r_cab * 0.12, r_cab * 2.12, r_cab * 1.2, f['pelo'], forma='cupula', seed=sd + 23, grupo=g))
        o.append(recorte(cx - r_cab * 0.45, hy - r_cab * 0.75, r_cab * 0.9, r_cab * 0.9, f['pelo'], forma='circulo', seed=sd + 26, grupo=g))
    else:
        o.append(recorte(cx - r_cab * 1.06, hy - r_cab * 0.12, r_cab * 2.12, r_cab * 1.05, f['pelo'], forma='cupula', seed=sd + 23, grupo=g))
    # ojos de punto (y cejas si está enojado)
    ox = 7 * k * mira
    ojos = ''
    for dx in (-7, 7):
        ojos += f'<circle cx="{n(r_cab + dx * k + ox * 0.4)}" cy="{n(r_cab * 1.05)}" r="{n(2.6 * k)}" fill="{P["tinta"]}"/>'
    if enojo:
        ojos += (f'<path d="M {n(r_cab - 12 * k)} {n(r_cab * 0.72)} L {n(r_cab - 3 * k)} {n(r_cab * 0.86)}" stroke="{P["tinta"]}" stroke-width="{n(2.4 * k)}" stroke-linecap="round"/>'
                 f'<path d="M {n(r_cab + 12 * k)} {n(r_cab * 0.72)} L {n(r_cab + 3 * k)} {n(r_cab * 0.86)}" stroke="{P["tinta"]}" stroke-width="{n(2.4 * k)}" stroke-linecap="round"/>')
    if alegre:
        ojos += f'<circle cx="{n(r_cab - 11 * k)}" cy="{n(r_cab * 1.35)}" r="{n(3.5 * k)}" fill="{P["rosa"]}" opacity="0.8"/><circle cx="{n(r_cab + 11 * k)}" cy="{n(r_cab * 1.35)}" r="{n(3.5 * k)}" fill="{P["rosa"]}" opacity="0.8"/>'
    o.append(svg_libre(cx - r_cab, hy, 2 * r_cab, 2 * r_cab, ojos, grupo=g))
    return o


# ─────────────────────────────────────────────────────────────────────────
#  Vehículos de papel
# ─────────────────────────────────────────────────────────────────────────

def rueda(cx, cy, r, giro=0, seed=1, grupo=None):
    rayos = ''.join(f'<path d="M {n(r)} {n(r)} L {n(r + r * 0.7 * math.cos(math.radians(giro + a)))} {n(r + r * 0.7 * math.sin(math.radians(giro + a)))}" stroke="{P["gris"]}" stroke-width="2"/>' for a in (0, 120, 240))
    return recorte(cx - r, cy - r, 2 * r, 2 * r, '#2b2b2b', forma='circulo', seed=seed, grupo=grupo,
                   detalle=f'<circle cx="{n(r)}" cy="{n(r)}" r="{n(r * 0.42)}" fill="{P["gris"]}"/>' + rayos, amp=0.7)


def auto(x, suelo, color=None, s=1.0, mira=1, giro=0, seed=1, grupo=None, pasajeros=0, dispositivo=False, licencia=False, figuras=()):
    """Auto de perfil apoyado en y=suelo (x = extremo izquierdo)."""
    color = color or P['rojo']
    g = grupo or f'auto{seed}'
    k = s
    o = []
    w, h = 170 * k, 46 * k
    y = suelo - 18 * k - h
    o.append(f'<div data-t="forma" data-grupo="{g}" style="position:absolute;left:{n(x)}px;top:{n(suelo - 5 * k)}px;width:{n(w)}px;height:{n(10 * k)}px;'
             f'background:radial-gradient(ellipse,rgba(40,25,10,0.35),rgba(40,25,10,0) 70%)"></div>')
    # cabina
    cab = [(w * 0.22, h * 0.95), (w * 0.33, 0), (w * 0.72, 0), (w * 0.86, h * 0.95)]
    if mira == -1:
        cab = [(w - px, py) for px, py in cab]
    vid = ''
    for a, b in ((0.36, 0.52), (0.55, 0.70)):
        xa, xb = (a, b) if mira == 1 else (1 - b, 1 - a)
        vid += f'<rect x="{n(w * xa)}" y="{n(h * 0.18)}" width="{n(w * (xb - xa))}" height="{n(h * 0.62)}" rx="4" fill="{P["celeste"]}"/>'
    o.append(recorte(x, y - h * 0.82, w, h, color, forma='poli', pts=cab, seed=seed + 1, grupo=g, detalle=vid))
    # figuras en las ventanas (cabezas)
    for i, nom in enumerate(figuras[:4]):
        fx = x + w * (0.40 + 0.085 * i) if mira == 1 else x + w * (0.60 - 0.085 * i)
        f = FIGURAS[nom]
        o.append(recorte(fx - 9 * k, y - h * 0.62, 18 * k, 18 * k, f['piel'], forma='circulo', seed=seed + 30 + i, grupo=g, alma=False, sombra=''))
        o.append(recorte(fx - 10 * k, y - h * 0.68, 20 * k, 9 * k, f['pelo'], forma='cupula', seed=seed + 40 + i, grupo=g, alma=False, sombra=''))
    # carrocería
    luces = (f'<rect x="{n(w - 12 if mira == 1 else 4)}" y="{n(h * 0.25)}" width="8" height="9" rx="2" fill="{P["amarillo"]}"/>'
             f'<rect x="{n(4 if mira == 1 else w - 12)}" y="{n(h * 0.25)}" width="7" height="9" rx="2" fill="{P["rojo2"]}"/>')
    o.append(recorte(x, y, w, h, color, seed=seed + 2, grupo=g, detalle=luces))
    if dispositivo:
        o.append(recorte(x + w * (0.48 if mira == 1 else 0.40), y - h * 0.46, 22 * k, 13 * k, P['tinta'], seed=seed + 5, grupo=g,
                         detalle=f'<rect x="3" y="3" width="{n(10 * k)}" height="{n(5 * k)}" fill="{P["hoja"]}"/>'))
    if licencia:
        o.append(recorte(x + w * (0.62 if mira == 1 else 0.24), y - h * 0.58, 26 * k, 20 * k, P['amarillo'], seed=seed + 6, grupo=g, rot=-6,
                         detalle=f'<text x="{n(13 * k)}" y="{n(14 * k)}" font-size="{n(10 * k)}" font-weight="900" text-anchor="middle" font-family="Roboto Slab" fill="{P["tinta"]}">S$3</text>'))
    for fx in (0.22, 0.78):
        o.append(rueda(x + w * fx, suelo - 17 * k, 17 * k, giro, seed=seed + 9, grupo=g))
    return o


def bus(x, suelo, color=None, s=1.0, giro=0, seed=1, grupo=None):
    color = color or P['verde']
    g = grupo or f'bus{seed}'
    k = s
    w, h = 300 * k, 104 * k
    y = suelo - 18 * k - h
    o = [f'<div data-t="forma" data-grupo="{g}" style="position:absolute;left:{n(x)}px;top:{n(suelo - 5 * k)}px;width:{n(w)}px;height:{n(10 * k)}px;background:radial-gradient(ellipse,rgba(40,25,10,0.35),rgba(40,25,10,0) 70%)"></div>']
    vent = ''.join(f'<rect x="{n(w * (0.06 + 0.15 * i))}" y="{n(h * 0.14)}" width="{n(w * 0.11)}" height="{n(h * 0.34)}" rx="4" fill="{P["celeste"]}"/>' for i in range(6))
    vent += f'<rect x="0" y="{n(h * 0.62)}" width="{n(w)}" height="{n(h * 0.1)}" fill="{P["papel"]}"/>'
    o.append(recorte(x, y, w, h, color, seed=seed, grupo=g, detalle=vent))
    for fx in (0.18, 0.82):
        o.append(rueda(x + w * fx, suelo - 17 * k, 18 * k, giro, seed=seed + 3, grupo=g))
    return o


def tren(x, y, s=1.0, vagones=3, seed=1, grupo=None, color=None):
    """Tren elevado de perfil (vagones de papel blanco con franja de color)."""
    color = color or P['rojo']
    g = grupo or f'tren{seed}'
    k = s
    o = []
    for i in range(vagones):
        w, h = 230 * k, 84 * k
        vx = x + i * (w + 6 * k)
        det = f'<rect x="0" y="{n(h * 0.62)}" width="{n(w)}" height="{n(h * 0.14)}" fill="{color}"/>'
        det += ''.join(f'<rect x="{n(w * (0.07 + 0.22 * j))}" y="{n(h * 0.16)}" width="{n(w * 0.16)}" height="{n(h * 0.34)}" rx="5" fill="{P["azul2"]}"/>' for j in range(4))
        pts = [(0, 0), (w, 0), (w, h), (0, h)]
        if i == 0:
            pts = [(w * 0.1, 0), (w, 0), (w, h), (0, h), (0, h * 0.35)]
        o.append(recorte(vx, y, w, h, P['papel'], forma='poli', pts=pts, seed=seed + i, grupo=g, detalle=det))
    return o


# ─────────────────────────────────────────────────────────────────────────
#  Objetos e íconos de papel
# ─────────────────────────────────────────────────────────────────────────

def reloj(cx, cy, r, hora=10, minuto=10, seed=4, grupo=None, color=None):
    color = color or P['papel']
    ah = math.radians(hora % 12 * 30 + minuto * 0.5 - 90)
    am = math.radians(minuto * 6 - 90)
    marcas = ''.join(f'<rect x="{n(r - 2)}" y="{n(r * 0.14)}" width="4" height="{n(r * 0.14)}" fill="{P["tinta"]}" transform="rotate({i * 30} {n(r)} {n(r)})"/>' for i in range(12))
    agujas = (f'<path d="M {n(r)} {n(r)} L {n(r + r * 0.48 * math.cos(ah))} {n(r + r * 0.48 * math.sin(ah))}" stroke="{P["tinta"]}" stroke-width="{n(r * 0.08)}" stroke-linecap="round"/>'
              f'<path d="M {n(r)} {n(r)} L {n(r + r * 0.72 * math.cos(am))} {n(r + r * 0.72 * math.sin(am))}" stroke="{P["rojo"]}" stroke-width="{n(r * 0.05)}" stroke-linecap="round"/>'
              f'<circle cx="{n(r)}" cy="{n(r)}" r="{n(r * 0.07)}" fill="{P["tinta"]}"/>')
    return [recorte(cx - r, cy - r, 2 * r, 2 * r, color, forma='circulo', seed=seed, grupo=grupo, detalle=marcas + agujas)]


def velocimetro(cx, cy, r, valor, vmax=80, banda=None, unidad='', seed=6, grupo=None):
    """Medidor de media luna: aguja en 'valor' (0..vmax); banda=(a,b) zona resaltada."""
    w, h = 2 * r, r * 1.12
    def p(v, rr):
        a = math.radians(180 + 180 * v / vmax)
        return (r + rr * math.cos(a), r + rr * math.sin(a))
    det = ''
    if banda:
        a, b = banda
        pts = [p(a + (b - a) * i / 12, r * 0.86) for i in range(13)] + [p(b - (b - a) * i / 12, r * 0.62) for i in range(13)]
        det += f'<path d="{_d(pts)}" fill="{P["verde"]}"/>'
    for v in range(0, vmax + 1, max(5, vmax // 8)):
        (x1, y1), (x2, y2) = p(v, r * 0.88), p(v, r * 0.74)
        det += f'<path d="M {n(x1)} {n(y1)} L {n(x2)} {n(y2)}" stroke="{P["tinta"]}" stroke-width="3"/>'
    xa, ya = p(valor, r * 0.78)
    det += f'<path d="M {n(r)} {n(r)} L {n(xa)} {n(ya)}" stroke="{P["rojo"]}" stroke-width="{n(r * 0.06)}" stroke-linecap="round"/><circle cx="{n(r)}" cy="{n(r)}" r="{n(r * 0.08)}" fill="{P["tinta"]}"/>'
    return [recorte(cx - r, cy - r, w, h, P['papel'], forma='cupula', seed=seed, grupo=grupo, detalle=det, pts=None)]


def portico(x, suelo, w=560, alto=230, seed=8, grupo='portico', texto_='ERP'):
    """Pórtico de cobro sobre la vía (estructura genérica)."""
    g = grupo
    o = [recorte(x, suelo - alto, 22, alto, P['gris2'], seed=seed, grupo=g),
         recorte(x + w - 22, suelo - alto, 22, alto, P['gris2'], seed=seed + 1, grupo=g),
         recorte(x - 6, suelo - alto - 34, w + 12, 44, P['gris'], seed=seed + 2, grupo=g,
                 detalle=''.join(f'<circle cx="{n(40 + i * (w - 60) / 5)}" cy="22" r="7" fill="{P["amarillo"]}"/>' for i in range(6))),
         recorte(x + w / 2 - 70, suelo - alto + 14, 140, 52, P['azul'], seed=seed + 3, grupo=g)]
    o.append(texto(x + w / 2 - 70, suelo - alto + 22, 140, texto_, 30, P['papel'], 900, 'center', 0, SLAB, 1.1, g))
    return o


def billetes(x, y, fajos, color=None, seed=12, grupo=None):
    """Pila de fajos de billetes de papel (fajos = cantidad)."""
    color = color or P['verde']
    o = []
    for i in range(fajos):
        det = f'<rect x="38" y="4" width="16" height="{n(24)}" fill="{P["papel"]}"/><circle cx="18" cy="16" r="7" fill="{P["verde2"]}"/>'
        o.append(recorte(x + (i % 2) * 6, y - i * 16, 92, 32, color, seed=seed + i, grupo=grupo, detalle=det, amp=0.8))
    return o


def isla(x, y, s=1.0, color=None, seed=31, grupo='isla', detalle=''):
    """Isla de contorno libre (estilizada), más ancha que alta."""
    color = color or P['hoja']
    base = [(0.00, 0.52), (0.08, 0.30), (0.22, 0.20), (0.36, 0.10), (0.52, 0.08), (0.66, 0.16), (0.80, 0.14), (0.93, 0.28),
            (1.00, 0.46), (0.95, 0.64), (0.84, 0.78), (0.70, 0.86), (0.55, 0.92), (0.40, 0.88), (0.26, 0.82), (0.12, 0.72)]
    w, h = 520 * s, 300 * s
    pts = [(px * w, py * h) for px, py in base]
    return [recorte(x, y, w, h, color, forma='poli', pts=pts, seed=seed, grupo=grupo, amp=2.2, paso=12, detalle=detalle, sombra=SOMBRA_ALTA)]


def mar(seed=40):
    olas = ''.join(f'<path d="M {x} {y} q 14 -10 28 0 q 14 10 28 0" stroke="{P["celeste"]}" stroke-width="3" fill="none"/>'
                   for x in range(30, 1180, 170) for y in (80, 260, 470) if (x // 170 + y) % 2 == 0)
    return [recorte(20, 20, 1240, 680, P['mar'], seed=seed, detalle=olas)]


def edificio(x, suelo, w, h, color, seed=1, grupo=None, ventana=None, techo=None):
    det = ventanas(w, h, ventana or P['amarillo'], cols=max(2, int(w // 34)), filas=max(3, int(h // 40)))
    o = [recorte(x, suelo - h, w, h, color, seed=seed, grupo=grupo, detalle=det)]
    if techo:
        o.append(recorte(x + w * 0.1, suelo - h - techo, w * 0.8, techo, color, forma='tri', seed=seed + 1, grupo=grupo))
    return o


def skyline(suelo=560, seed=50, grupo='ciudad', s=1.0, x0=40):
    """Horizonte de torres de papel (genérico)."""
    torres = [(0, 90, 260, P['azul']), (100, 70, 330, P['gris2']), (180, 110, 220, P['celeste']), (300, 80, 380, P['azul2']),
              (390, 60, 290, P['rojo2']), (460, 120, 250, P['gris']), (590, 90, 420, P['azul']), (690, 70, 300, P['verde2']),
              (770, 110, 360, P['gris2']), (890, 80, 270, P['celeste']), (980, 100, 340, P['azul2']), (1090, 90, 240, P['gris'])]
    o = []
    for i, (x, w, h, c) in enumerate(torres):
        o += edificio(x0 + x * s, suelo, w * s, h * s, c, seed=seed + i, grupo=grupo, ventana=P['crema'] if i % 2 else P['amarillo'])
    return o


def fabrica(x, suelo, s=1.0, seed=60, grupo=None, humo=0):
    g = grupo or f'fab{seed}'
    o = [recorte(x + 110 * s, suelo - 170 * s, 26 * s, 120 * s, P['rojo2'], seed=seed, grupo=g),
         recorte(x, suelo - 90 * s, 170 * s, 90 * s, P['gris2'], seed=seed + 1, grupo=g,
                 detalle=ventanas(170 * s, 90 * s, P['amarillo'], 4, 2)),
         recorte(x, suelo - 120 * s, 170 * s, 34 * s, P['gris'], forma='poli', seed=seed + 2, grupo=g,
                 pts=[(0, 34 * s), (42 * s, 0), (42 * s, 34 * s), (85 * s, 0), (85 * s, 34 * s), (128 * s, 0), (128 * s, 34 * s), (170 * s, 0), (170 * s, 34 * s)])]
    for i in range(humo):
        o.append(recorte(x + (104 + i * 18) * s, suelo - (206 + i * 34) * s, (36 + i * 10) * s, (30 + i * 8) * s, '#d9d4cc', forma='circulo', seed=seed + 5 + i, grupo=g, opacidad=0.9))
    return o


def grua(x, suelo, s=1.0, seed=70, grupo=None):
    g = grupo or f'grua{seed}'
    return [recorte(x, suelo - 260 * s, 18 * s, 260 * s, P['amarillo'], seed=seed, grupo=g, detalle=''.join(f'<path d="M 0 {y} L {n(18 * s)} {y + 18}" stroke="{P["mostaza"]}" stroke-width="3"/>' for y in range(0, int(260 * s), 26))),
            recorte(x - 60 * s, suelo - 262 * s, 230 * s, 14 * s, P['amarillo'], seed=seed + 1, grupo=g),
            recorte(x + 150 * s, suelo - 250 * s, 4 * s, 70 * s, P['tinta'], seed=seed + 2, grupo=g, alma=False),
            recorte(x + 140 * s, suelo - 182 * s, 24 * s, 18 * s, P['rojo'], seed=seed + 3, grupo=g)]


def casa(x, suelo, s=1.0, color=None, seed=80, grupo=None):
    color = color or P['crema']
    g = grupo or f'casa{seed}'
    return [recorte(x, suelo - 110 * s, 150 * s, 110 * s, color, seed=seed, grupo=g,
                    detalle=f'<rect x="{n(20 * s)}" y="{n(30 * s)}" width="{n(36 * s)}" height="{n(30 * s)}" fill="{P["celeste"]}"/><rect x="{n(90 * s)}" y="{n(44 * s)}" width="{n(36 * s)}" height="{n(66 * s)}" fill="{P["kraft2"]}"/>'),
            recorte(x - 14 * s, suelo - 176 * s, 178 * s, 70 * s, P['rojo2'], forma='tri', seed=seed + 1, grupo=g)]


def tortuga(x, suelo, s=1.0, seed=90, grupo='tortuga', paso=0):
    g = grupo
    o = []
    for i, fx in enumerate((0.18, 0.72)):
        dx = (6 if (paso + i) % 2 else -6) * s
        o.append(recorte(x + fx * 140 * s + dx, suelo - 26 * s, 22 * s, 26 * s, P['hoja'], seed=seed + i, grupo=g))
    o.append(recorte(x + 120 * s, suelo - 70 * s, 48 * s, 40 * s, P['hoja'], forma='ovalo', seed=seed + 3, grupo=g,
                     detalle=f'<circle cx="{n(34 * s)}" cy="{n(15 * s)}" r="{n(3.2 * s)}" fill="{P["tinta"]}"/>'))
    casco = ''.join(f'<path d="M {n(30 * s + i * 30 * s)} {n(14 * s)} l {n(14 * s)} {n(22 * s)} l {n(-14 * s)} {n(22 * s)} l {n(-14 * s)} {n(-22 * s)} Z" fill="{P["verde2"]}"/>' for i in range(3))
    o.append(recorte(x, suelo - 96 * s, 150 * s, 80 * s, P['verde'], forma='cupula', seed=seed + 4, grupo=g, detalle=casco))
    return o


def satelite(cx, cy, s=1.0, seed=95, grupo='satelite', rot=0):
    g = grupo
    panel = ''.join(f'<path d="M {x} 2 L {x} 46" stroke="{P["celeste"]}" stroke-width="2"/>' for x in range(12, 110, 16))
    return [recorte(cx - 160 * s, cy - 24 * s, 110 * s, 48 * s, P['azul'], seed=seed, grupo=g, rot=rot, detalle=panel),
            recorte(cx + 50 * s, cy - 24 * s, 110 * s, 48 * s, P['azul'], seed=seed + 1, grupo=g, rot=rot, detalle=panel),
            recorte(cx - 50 * s, cy - 40 * s, 100 * s, 80 * s, P['gris'], seed=seed + 2, grupo=g, rot=rot,
                    detalle=f'<circle cx="{n(50 * s)}" cy="{n(40 * s)}" r="{n(16 * s)}" fill="{P["amarillo"]}"/>')]


def ondas(cx, cy, r0=20, k=3, color=None, grupo=None, abre=1.0):
    color = color or P['amarillo']
    s = ''
    for i in range(k):
        r = r0 + i * 18
        s += f'<path d="M {n(60 - r * 0.7)} {n(60 - r * 0.7)} A {r} {r} 0 0 1 {n(60 + r * 0.7)} {n(60 - r * 0.7)}" stroke="{color}" stroke-width="5" fill="none" stroke-linecap="round" opacity="{n(min(1, abre * k - i))}"/>'
    return svg_libre(cx - 60, cy - 60, 120, 120, s, grupo=grupo)


def flecha(x1, y1, x2, y2, color=None, grosor=8, grupo=None):
    color = color or P['rojo']
    xa, ya, xb, yb = min(x1, x2) - 20, min(y1, y2) - 20, max(x1, x2) + 20, max(y1, y2) + 20
    a = math.atan2(y2 - y1, x2 - x1)
    pa = (x2 - xa - 18 * math.cos(a - 0.5), y2 - ya - 18 * math.sin(a - 0.5))
    pb = (x2 - xa - 18 * math.cos(a + 0.5), y2 - ya - 18 * math.sin(a + 0.5))
    s = (f'<path d="M {n(x1 - xa)} {n(y1 - ya)} Q {n((x1 + x2) / 2 - xa)} {n(min(y1, y2) - ya - 10)} {n(x2 - xa)} {n(y2 - ya)}" stroke="{color}" stroke-width="{grosor}" fill="none" stroke-linecap="round"/>'
         f'<path d="M {n(pa[0])} {n(pa[1])} L {n(x2 - xa)} {n(y2 - ya)} L {n(pb[0])} {n(pb[1])}" stroke="{color}" stroke-width="{grosor}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
    return svg_libre(xa, ya, xb - xa, yb - ya, s, grupo=grupo)


def tachon(x, y, w, h, color=None, grupo=None):
    """Una X de marcador encima de algo."""
    color = color or P['rojo']
    s = (f'<path d="M 8 8 L {n(w - 8)} {n(h - 8)}" stroke="{color}" stroke-width="12" stroke-linecap="round" opacity="0.92"/>'
         f'<path d="M {n(w - 8)} 8 L 8 {n(h - 8)}" stroke="{color}" stroke-width="12" stroke-linecap="round" opacity="0.92"/>')
    return svg_libre(x, y, w, h, s, grupo=grupo)


def visto(x, y, s=1.0, color=None, grupo=None):
    color = color or P['verde']
    return svg_libre(x, y, 90 * s, 80 * s, f'<path d="M {n(10 * s)} {n(42 * s)} L {n(34 * s)} {n(66 * s)} L {n(80 * s)} {n(12 * s)}" stroke="{color}" stroke-width="{n(13 * s)}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>', grupo=grupo)


def tarjeta_dato(x, y, w, numero, etiqueta, color=None, fondo=None, rot=0, seed=21, tam=72, tam_et=24, grupo=None):
    """Cifra grande sobre papel, con etiqueta a mano."""
    color = color or P['rojo']
    fondo = fondo or P['papel']
    h = tam * 1.2 + tam_et * 2.6 + 30
    return [recorte(x, y, w, h, fondo, seed=seed, rot=rot, grupo=grupo, sombra=SOMBRA_ALTA),
            texto(x, y + 14, w, esc(numero), tam, color, 900, 'center', rot, SLAB, 1.05, grupo),
            texto(x + 18, y + 22 + tam * 1.12, w - 36, esc(etiqueta), tam_et, P['tinta'], 700, 'center', rot, MANO, 1.0, grupo)]


def cinta(x, y, w=110, rot=0, grupo=None):
    """Cinta adhesiva semitransparente."""
    return (f'<div data-t="forma"{" data-grupo=" + chr(34) + grupo + chr(34) if grupo else ""} style="position:absolute;left:{n(x)}px;top:{n(y)}px;width:{n(w)}px;height:26px;'
            f'background:rgba(246,236,200,0.72);transform:rotate({n(rot)}deg);filter:drop-shadow(0 1px 1px rgba(60,35,15,0.18))"></div>')
