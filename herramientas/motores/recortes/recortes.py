# Piezas en estilo de papel recortado plano (colores planos sin contorno, sombra suave de papel, cabezas
# grandes, ojos ovalados inclinados). Personajes originales. Mismas funciones que piezas.py, para reutilizar
# el guion, pero los personajes se apoyan por los pies (no flotan).
import math, re
import piezas as _p
from piezas import n, texto, esc, CS, PO, rot_punto

TINTA = '#1c1917'        # (en piezas antiguas: se quita como contorno)
LINEA = '#1a1a1a'        # detalles finos que sí se dibujan (bocas, cremalleras)
SOMBRA = 'filter:drop-shadow(-2px 3px 2px rgba(70,40,15,0.26))'
SOMBRA_G = 'filter:drop-shadow(-6px 9px 7px rgba(70,40,15,0.30))'   # cartulinas levantadas (tarjetas, cartelera)
PAPEL = 'filter:drop-shadow(-1.2px 2px 1px rgba(70,40,15,0.24))'   # cada recorte sobre el de abajo
# grosor del papel: canto iluminado arriba-derecha y canto en sombra abajo-izquierda
BISEL = 'box-shadow:inset -1.2px 1.4px 0 rgba(255,255,255,0.30),inset 1.2px -1.8px 0 rgba(60,30,10,0.14)'

_borde = re.compile(r'border(?:-top|-bottom|-left|-right)?:\s*[\d.]+px\s+(?:solid|dashed)\s+#(?:1c1917|000|000000|111)\s*;?')
_sombra = re.compile(r'box-shadow:\s*[\d.]+px\s+[\d.]+px\s+0(?:px)?\s+rgba\(0,\s*0,\s*0,\s*0\.2[28]\)\s*;?')


def caja(x, y, w, h, css, grupo=None, rot=0, origen=None, t='forma'):
    """Igual que antes, pero plano: sin contornos negros y con sombra de papel en vez de sombra dura."""
    css = _borde.sub('', css)
    css = _sombra.sub(SOMBRA + ';', css).strip(';')
    css = _luz_papel(css, w, h)
    return _p.caja(x, y, w, h, css, grupo, rot, origen, t)


_HEX = re.compile(r'background(?:-color)?:\s*#[0-9a-fA-F]{3,6}')


def _luz_papel(css, w, h):
    """Recortes de papel opacos: sombra sobre el recorte de abajo y canto (grosor) iluminado."""
    if not _HEX.search(css) or 'opacity' in css or 'pointer-events' in css or w >= 1270:
        return css
    if 'filter:' not in css and min(w, h) >= 4:
        css += ';' + PAPEL
    if 'clip-path' not in css and 'box-shadow' not in css and min(w, h) >= 8:
        css += ';' + BISEL
    return css.strip(';')


def svg(contenido, x=0, y=0, w=1280, h=720, vb=None, estilo=''):
    vb = vb or f'0 0 {w} {h}'
    return (f'<div data-t="forma" style="position:absolute;left:{n(x)}px;top:{n(y)}px;width:{n(w)}px;height:{n(h)}px{";" + estilo if estilo else ""}">'
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" width="{n(w)}" height="{n(h)}" preserveAspectRatio="none">{contenido}</svg></div>')


# ─────────────────────────────────────────────────────────────────────────
#  Paisaje (cielo, cerros con neblina, pinos escalonados, suelo)
# ─────────────────────────────────────────────────────────────────────────

def _pino(cx, base, alto, verde, claro):
    w = alto * 0.46
    partes = []
    capas = 3
    for i in range(capas):
        t0 = i / capas
        y_top = base - alto + alto * t0 * 0.78
        y_bot = base - alto * (1 - (i + 1) / capas) * 0.92
        hw = w * (0.32 + 0.68 * (i + 1) / capas)
        partes.append(f'<path d="M {n(cx)} {n(y_top)} L {n(cx + hw)} {n(y_bot)} Q {n(cx)} {n(y_bot - 8)} {n(cx - hw)} {n(y_bot)} Z" fill="{verde}"/>')
        partes.append(f'<path d="M {n(cx - hw)} {n(y_bot)} Q {n(cx - hw * 0.5)} {n(y_bot - 10)} {n(cx)} {n(y_bot - 6)} Q {n(cx + hw * 0.5)} {n(y_bot - 10)} {n(cx + hw)} {n(y_bot)} Q {n(cx)} {n(y_bot - 4)} {n(cx - hw)} {n(y_bot)} Z" fill="{claro}"/>')
    partes.append(f'<rect x="{n(cx - 6)}" y="{n(base - 6)}" width="12" height="16" fill="#6b3e26"/>')
    return ''.join(partes)


def paisaje(noche=False, suelo='#d4ecbf', carretera=True, pinos=True, nubes_dx=0):
    cielo, monte, monte2, neblina, verde, claro = (
        ('#1e2a4a', '#0a3d22', '#0d4a2a', '#c7d2fe', '#0f5132', '#166b40') if noche else
        ('#8ed8f8', '#0b7a3e', '#0e8a47', '#f7f9fa', '#1a8b4b', '#2fa35f'))
    if noche:
        suelo = '#4a6b48'
    capas = []
    p = [f'<rect width="1280" height="720" fill="{cielo}"/>']
    if noche:
        p.append('<circle cx="1140" cy="90" r="42" fill="#fef9c3"/>')
        for sx, sy in ((120, 60), (300, 120), (520, 50), (760, 140), (930, 70), (640, 200), (420, 210)):
            p.append(f'<circle cx="{sx}" cy="{sy}" r="3" fill="#fef08a"/>')
    else:
        p.append('<circle cx="1150" cy="80" r="40" fill="#fde047"/>')
        for cx, cy, s in ((240 + nubes_dx, 90, 1), (820 + nubes_dx * 0.6, 60, 0.8)):
            p.append(f'<g transform="translate({n(cx)} {cy}) scale({s})" fill="#ffffff"><ellipse cx="0" cy="0" rx="70" ry="22"/><ellipse cx="-30" cy="-12" rx="34" ry="22"/><ellipse cx="22" cy="-16" rx="38" ry="26"/></g>')
    capas.append((p, ''))
    p = []
    # cerros orientales (montaña derecha detrás de la izquierda, como en un cruce)
    p.append(f'<path d="M 560 330 L 1040 140 C 1120 108 1210 82 1280 74 L 1280 560 L 540 560 Z" fill="{monte2}"/>')
    p.append(f'<path d="M 1020 150 C 1080 122 1180 90 1280 72 L 1280 160 C 1220 168 1140 170 1080 164 C 1050 160 1030 158 1020 150 Z" fill="{neblina}"/>')
    capas.append((p, 'filter:drop-shadow(-4px 5px 5px rgba(20,40,20,0.28))'))
    p = []
    p.append(f'<path d="M 0 40 C 110 46 270 120 370 196 L 800 470 L 1280 540 L 1280 580 L 0 580 Z" fill="{monte}"/>')
    p.append(f'<path d="M 0 39 C 100 42 250 108 356 186 C 372 198 370 204 350 204 C 290 204 220 192 150 190 C 80 189 30 196 0 200 Z" fill="{neblina}"/>')
    p.append(f'<path d="M 560 320 C 600 300 650 276 690 262 C 712 254 724 252 722 260 C 718 270 690 284 650 302 C 620 316 590 326 562 330 Z" fill="{neblina}"/>')
    capas.append((p, 'filter:drop-shadow(-5px 6px 5px rgba(20,40,20,0.30))'))
    p = []
    if pinos:
        for cx, base, alto in ((70, 560, 330), (230, 560, 250), (350, 565, 230), (900, 560, 260), (1040, 555, 300), (1210, 560, 360)):
            p.append(_pino(cx, base, alto, verde, claro))
    if p:
        capas.append((p, 'filter:drop-shadow(-4px 5px 3px rgba(20,40,20,0.32))'))
    p = []
    # suelo
    p.append(f'<path d="M 0 540 C 160 536 330 560 480 560 C 680 560 880 532 1080 528 C 1160 527 1230 530 1280 534 L 1280 720 L 0 720 Z" fill="{suelo}"/>')
    if carretera:
        p.append(f'<rect x="0" y="650" width="1280" height="70" fill="{"#3f4b5b" if noche else "#7b8794"}"/>')
        p.append(f'<rect x="0" y="644" width="1280" height="8" fill="{"#64748b" if noche else "#cbd5e1"}"/>')
        for xx in range(40, 1280, 220):
            p.append(f'<rect x="{xx}" y="682" width="110" height="7" rx="3" fill="#f7df1e"/>')
    capas.append((p, 'filter:drop-shadow(-2px -3px 4px rgba(20,40,20,0.22))'))
    # un solo elemento con una capa por plano: cada plano proyecta su sombra sobre el de atrás
    hijos = ''.join(
        f'<div style="position:absolute;left:0px;top:0px;width:1280px;height:720px{";" + est if est else ""}">'
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 720" width="1280" height="720" preserveAspectRatio="none">{"".join(c)}</svg></div>'
        for c, est in capas)
    return f'<div data-t="forma" style="position:absolute;left:0px;top:0px;width:1280px;height:720px">{hijos}</div>'


def edificio(noche=False):
    pared, ventana = ('#334155', '#fde68a') if noche else ('#f8fafc', '#bae6fd')
    o = [caja(960, 362, 250, 196, f'background:{pared};{SOMBRA_G}'),
         caja(944, 344, 282, 26, 'background:#9e2b25;border-radius:4px;' + PAPEL),
         texto(960, 380, 250, 'CIUDAD<br>UNIVERSITARIA', 22, '#fde68a' if noche else '#9e2b25', 900, 'center', font=CS)]
    for k in range(3):
        o.append(caja(985 + k * 75, 450, 50, 44, f'background:{ventana};border-radius:3px'))
    o.append(caja(1055, 502, 60, 56, 'background:#7a4424;border-radius:30px 30px 0 0'))
    return o


def cielo_campus(noche=False, edificio=True, nubes_dx=0):
    o = [paisaje(noche, nubes_dx=nubes_dx)]
    if edificio:
        o += globals()['edificio'](noche)
    return o


# suelo (donde se apoyan los pies) en cada tipo de fondo
PISO_CALLE = 628
PISO_CARTELERA = 690


def kraft(color='#fffdf5'):
    """Fondo para escenas de datos: paisaje con una cartelera grande clavada en el suelo."""
    claros = {'#e9d8b4': '#fff8e7', '#dcfce7': '#f0fdf4', '#fef3c7': '#fffbeb', '#dbeafe': '#eff6ff', '#fce7f3': '#fdf2f8',
              '#fef9c3': '#fefce8', '#ccfbf1': '#f0fdfa', '#e0f2fe': '#f0f9ff', '#102a1d': '#1f3d2b', '#7f1d1d': '#7f1d1d'}
    tablero = claros.get(color, color)
    return [paisaje(carretera=False),
            caja(150, 520, 22, 150, 'background:#6b3e26;border-radius:3px'),
            caja(1108, 520, 22, 150, 'background:#6b3e26;border-radius:3px'),
            caja(28, 104, 1224, 470, f'background:{tablero};border-radius:14px;{SOMBRA_G}'),
            caja(28, 104, 1224, 470, 'background:repeating-linear-gradient(0deg,rgba(0,0,0,0.025) 0 2px,transparent 2px 10px);border-radius:14px')]


FIBRA = 'url(data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIzMDAiIGhlaWdodD0iMzAwIj48ZmlsdGVyIGlkPSJmIj48ZmVUdXJidWxlbmNlIHR5cGU9ImZyYWN0YWxOb2lzZSIgYmFzZUZyZXF1ZW5jeT0iMC41NSAwLjkiIG51bU9jdGF2ZXM9IjIiIHNlZWQ9IjciLz48ZmVDb2xvck1hdHJpeCB2YWx1ZXM9IjAgMCAwIDAgMC4zNSAwIDAgMCAwIDAuMjUgMCAwIDAgMCAwLjEyIDAgMCAwIDAuNTUgLTAuMjQiLz48L2ZpbHRlcj48cmVjdCB3aWR0aD0iMzAwIiBoZWlnaHQ9IjMwMCIgZmlsdGVyPSJ1cmwoI2YpIi8+PC9zdmc+)'


def grano(noche=False):
    """Luz de la escena (entra cálida por arriba a la derecha, esquinas en penumbra) y fibra de papel."""
    luz = ('radial-gradient(ellipse 75% 70% at 88% 8%,rgba(255,236,190,0.20),rgba(255,236,190,0) 70%)' if not noche else
           'radial-gradient(ellipse 60% 55% at 88% 12%,rgba(200,215,255,0.14),rgba(200,215,255,0) 70%)')
    sombra = f'radial-gradient(ellipse 85% 85% at 55% 45%,rgba(40,20,5,0) 58%,rgba(40,20,5,{0.30 if noche else 0.20}) 100%)'
    return caja(0, 0, 1280, 720, f'background:{FIBRA},{luz},{sombra};background-size:300px 300px,100% 100%,100% 100%;pointer-events:none')


def tarjeta(x, y, w, h, color='#fffbeb', rot=0, borde=None, cinta=True):
    o = [caja(x, y, w, h, f'background:{color};border-radius:12px;{SOMBRA_G}', rot=rot)]
    if cinta:
        o.append(caja(x + w / 2 - 55, y - 12, 110, 24, 'background:#fde68a;opacity:0.85', rot=rot + 2))
    return o


def titulo_escena(numero, txt, color='#9e2b25'):
    return [
        caja(40, 22, 1200, 74, f'background:{color};border-radius:12px;{SOMBRA_G}', rot=-0.6),
        caja(56, 30, 58, 58, f'background:#f7df1e;border-radius:50%;{PAPEL}', rot=-0.6),
        texto(56, 40, 58, numero, 27, LINEA, 900, 'center', -0.6, PO),
        texto(132, 36, 1080, esc(txt), 34, '#ffffff', 900, 'left', -0.6, CS),
    ]


def burbuja(x, y, w, contenido, size=24, cola='abajo-izq', h=None, color='#ffffff'):
    lineas = max(1, math.ceil(len(contenido) * size * 0.62 / (w - 30)))
    h = h or int(lineas * size * 1.25 + 30)
    o = [caja(x, y, w, h, f'background:{color};border-radius:22px;{SOMBRA_G}')]
    cx = x + 34 if cola == 'abajo-izq' else x + w - 60
    o.append(caja(cx, y + h - 14, 26, 26, f'background:{color}', rot=45))
    o.append(texto(x + 15, y + 14, w - 30, esc(contenido), size, LINEA, 700, 'center'))
    return o


def cifra(x, y, w, numero, etiqueta, color='#15803d', rot=0, tam=64, tam_et=22, fondo='#fffbeb'):
    lineas = max(1, math.ceil(len(etiqueta) * tam_et * 0.56 / (w - 36)))
    hh = tam * 1.15 + lineas * tam_et * 1.22 + 40
    return tarjeta(x, y, w, hh, fondo, rot) + [
        texto(x + 14, y + 16, w - 28, esc(numero), tam, color, 900, 'center', rot, PO, 1.05),
        texto(x + 18, y + 22 + tam * 1.12, w - 36, esc(etiqueta), tam_et, '#1f2933', 700, 'center', rot, CS, 1.2)]


def reloj(cx, cy, r, horas, minutos=0, piso=PISO_CALLE):
    a_h = (horas % 12 + minutos / 60) * 30
    a_m = minutos * 6
    o = [caja(cx - 7, cy, 14, piso - cy, 'background:#475569;border-radius:3px'),
         caja(cx - r - 8, cy - r - 8, 2 * r + 16, 2 * r + 16, f'background:#334155;border-radius:50%;{SOMBRA_G}'),
         caja(cx - r, cy - r, 2 * r, 2 * r, 'background:#ffffff;border-radius:50%')]
    for k in range(12):
        dx, dy = rot_punto(0, -(r - 16), k * 30)
        o.append(caja(cx + dx - 4, cy + dy - 4, 8, 8, f'background:{LINEA};border-radius:50%'))
    o.append(caja(cx - 5, cy - r * 0.5, 10, r * 0.5, f'background:{LINEA};border-radius:5px', rot=a_h, origen='50% 100%'))
    o.append(caja(cx - 3, cy - r * 0.78, 6, r * 0.78, 'background:#d9383a;border-radius:3px', rot=a_m, origen='50% 100%'))
    o.append(caja(cx - 9, cy - 9, 18, 18, 'background:#f7df1e;border-radius:50%'))
    return o


def farola(x, y, encendida=True, alto=None, piso=PISO_CALLE):
    alto = piso - y
    o = [caja(x, y, 12, alto, 'background:#94a3b8;border-radius:2px'),
         caja(x - 18, y - 16, 48, 22, f'background:#475569;border-radius:10px 10px 2px 2px;{PAPEL}')]
    if encendida:
        o.insert(0, caja(x - 150, y - 20, 312, alto + 40, 'background:radial-gradient(ellipse 50% 60% at 50% 8%,rgba(254,240,138,0.45),rgba(254,240,138,0.12) 55%,rgba(254,240,138,0) 80%);pointer-events:none'))
        o.insert(0, caja(x - 130, piso - 26, 272, 52, 'background:radial-gradient(ellipse at 50% 50%,rgba(254,240,138,0.50),rgba(254,240,138,0) 70%);pointer-events:none'))
        o.append(caja(x - 10, y + 4, 32, 8, 'background:#fef9c3;border-radius:4px;box-shadow:0 0 14px 6px rgba(254,240,138,0.75)'))
    return o


# ─────────────────────────────────────────────────────────────────────────
#  Personajes originales (anclados por los pies)
# ─────────────────────────────────────────────────────────────────────────

TIPOS = {
    'valen': dict(piel='#c68a5e', ropa='#f7c51e', ropa2='#e0a800', pantalon='#2c4a8a', zapato='#9e2424', pelo='#2b1a12', peinado='crespo', gafas=True, guante='#9e2424'),
    'santi': dict(piel='#ffdec2', ropa='#1f8a4c', ropa2='#16683a', pantalon='#3b4252', zapato='#1a1a1a', pelo='#6b3e1e', peinado='corto', franja='#f7c51e', guante='#f7c51e'),
    'profe': dict(piel='#f1c39b', ropa='#3d6fb0', ropa2='#2f5a94', pantalon='#6b4f3a', zapato='#3b2314', pelo='#ecebe8', peinado='canas', gafas='gruesas', chivera='#d6d3d1', chaleco='#7a8b3c', guante='#f1c39b', termo=True, portaplanos=True,
                  tela=';background-image:repeating-linear-gradient(0deg,rgba(255,255,255,.24) 0 3px,transparent 3px 11px),repeating-linear-gradient(90deg,rgba(255,255,255,.24) 0 3px,transparent 3px 11px)'),
    'luz': dict(piel='#8d5a3b', ropa='#7c3aed', ropa2='#5b21b6', pantalon='#1f2937', zapato='#7f1d1d', pelo='#111827', peinado='mono', carne=True, guante='#8d5a3b'),
    'andres': dict(piel='#ffdec2', ropa='#f26a1b', ropa2='#c9520f', pantalon='#111827', zapato='#0ea5e9', pelo='#3b2314', peinado='casco', casco='#14b8a6', guante='#1a1a1a'),
}


# Sincronía de labios: HABLANTE(tipo) dice si ese personaje es quien habla en el fotograma que se está armando
# (entonces su boca normal se vuelve «auto»: tres bocas que la página muestra según la pista de labios).
HABLANTE = lambda tipo: None      # 'yo' si este personaje habla en el fotograma actual, 'otro' si habla otro, None si no aplica
REGISTRO_AUTO = []   # personaje cada vez que se dibuja una boca «auto» (lo usa el guion para saber quién habla)
REGISTRO_PJ = []     # personaje cada vez que se dibuja (para saber quién está en pantalla)
REPOSO = ('sonrisa', 'plana', 'triste')


def pj(tipo, cx, pie, s=1.0, grupo=None, paso=None, boca='sonrisa', mira=1, brazo=None, parpadeo=False,
       sin_mochila=False, cabeza=0, inclina=0, salto=0, sombra=True):
    """Personaje con los pies apoyados en y = pie, centrado en cx."""
    c = TIPOS[tipo]
    REGISTRO_PJ.append(tipo)
    reposo = 'sonrisa'
    modo = HABLANTE(tipo)
    if modo == 'yo' and boca in REPOSO + ('o', 'grande'):
        reposo = boca if boca in REPOSO else 'sonrisa'
        boca = 'auto'
    elif modo == 'otro' and boca in ('o', 'grande'):
        boca = 'sonrisa'          # mientras habla otro, esta boca queda cerrada
    if boca == 'auto':
        REGISTRO_AUTO.append(tipo)
    grupo = grupo or tipo
    k = 1.1 * s
    o = []
    rebote = {None: 0, 0: 0, 1: -3, 2: 0, 3: -3}[paso]
    pierna = {None: (0, 0), 0: (-10, 10), 1: (0, 0), 2: (10, -10), 3: (0, 0)}[paso]
    pies_dx = {None: (0, 0), 0: (-6, 6), 1: (0, 0), 2: (6, -6), 3: (0, 0)}[paso]
    brazo_sw = {None: (0, 0), 0: (14, 14), 1: (0, 0), 2: (-14, -14), 3: (0, 0)}[paso]
    sy = -salto  # salto: todo sube menos la sombra

    def X(lx, w):
        return cx + (lx if mira == 1 else -lx - w) * k

    def P(lx, ly, w, h, css, rot=0, origen=None, dy=0.0, dx=0.0):
        o.append(caja(X(lx, w) + dx, pie + ly * k + sy + dy, w * k, h * k, css, grupo, rot * mira, origen))

    if sombra:
        f = max(0.45, 1 - salto / 160)
        o.append(caja(cx - 66 * k * f, pie - 6 * k, 120 * k * f, 13 * k, 'background:radial-gradient(ellipse at 55% 50%,rgba(60,35,15,0.30),rgba(60,35,15,0.10) 60%,rgba(60,35,15,0) 72%);border-radius:50%', grupo))
    # zapatos (siempre en el suelo, salvo que salte)
    for i, lx in enumerate((-40, 2)):
        P(lx + pies_dx[i], -10, 38, 10, f'background:{c["zapato"]};border-radius:50% 50% 0 0 / 100% 100% 0 0')
    # piernas (franja de pantalón partida en dos, giran desde la cadera)
    for i, lx in enumerate((-34, 0)):
        P(lx, -26, 34, 18, f'background:{c["pantalon"]};border-radius:2px', pierna[i], '50% 0')
    cuerpo_dy = rebote * k
    cab_dx, cab_dy = inclina * k * mira, (cabeza + rebote) * k
    # mochila / casco / cosas detrás
    if tipo == 'valen' and not sin_mochila:
        P(-50, -78, 24, 44, 'background:#0f766e;border-radius:8px;' + PAPEL, dy=cuerpo_dy)
    if tipo == 'santi' and not sin_mochila:
        P(-50, -78, 24, 44, 'background:#e8590c;border-radius:8px;' + PAPEL, dy=cuerpo_dy)
    if c.get('portaplanos'):
        P(-44, -170, 15, 128, 'background:linear-gradient(180deg,#1f2937 0 11px,#d9bf8f 11px calc(100% - 11px),#1f2937 calc(100% - 11px));border-radius:7px;' + PAPEL, -38, '50% 50%', dy=cuerpo_dy)
    # brazos (mangas) con manoplas
    brazos = [(-42, 22 + brazo_sw[0]), (24, -22 + brazo_sw[1])]
    if brazo == 'saluda':
        brazos[1] = (24, -150)
    elif brazo == 'senala':
        brazos[1] = (24, -100)
    elif brazo == 'arriba':
        brazos[1] = (24, -168)
    manos = []
    for lx, ang in brazos:
        P(lx, -70, 18, 44, f'background:{c["ropa"]}{c.get("tela", "")};border-radius:6px 6px 4px 4px', ang, '50% 0', dy=cuerpo_dy)
        dx, dy = rot_punto(0, 42, ang * mira)
        manos.append((X(lx, 18) + 9 * k + dx * k, pie - 70 * k + dy * k + sy + cuerpo_dy))
    # abrigo (trapecio)
    P(-38, -72, 76, 52, f'background:{c["ropa"]}{c.get("tela", "")};clip-path:polygon(9% 0,91% 0,100% 100%,0 100%);border-radius:0 0 6px 6px;' + PAPEL, dy=cuerpo_dy)
    if c.get('chaleco'):
        # chaleco de lana con escote en V y botones
        P(-37, -70, 74, 52, f'background:{c["chaleco"]};clip-path:polygon(10% 0,36% 0,50% 46%,64% 0,90% 0,100% 100%,0 100%);border-radius:0 0 6px 6px', dy=cuerpo_dy)
        for by in (-44, -34, -24):
            P(-2.5, by, 5, 5, 'background:#3f4a1d;border-radius:50%', dy=cuerpo_dy)
    else:
        P(-1, -64, 2, 42, f'background:{LINEA};opacity:0.75', dy=cuerpo_dy)  # cierre central
    if c.get('franja'):
        P(-37, -48, 74, 8, f'background:{c["franja"]}', dy=cuerpo_dy)
    if c.get('corbata'):
        P(-14, -72, 28, 14, 'background:#f5f5f4;clip-path:polygon(0 0,100% 0,50% 100%)', dy=cuerpo_dy)
        P(-5, -64, 10, 30, f'background:{c["corbata"]};clip-path:polygon(20% 0,80% 0,100% 80%,50% 100%,0 80%)', dy=cuerpo_dy)
    if c.get('carne'):
        P(-12, -72, 3, 26, 'background:#0ea5e9', 18, dy=cuerpo_dy)
        P(-20, -48, 18, 22, 'background:#ffffff;border-radius:3px;' + PAPEL, dy=cuerpo_dy)
    if tipo == 'valen':
        P(-22, -40, 44, 14, f'background:{c["ropa2"]};border-radius:4px', dy=cuerpo_dy)  # bolsillo canguro
    if c.get('termo'):
        # termo de tinto en la mano que no está levantada
        mx, my = manos[0] if brazo in ('saluda', 'senala', 'arriba') else manos[1]
        o.append(caja(mx - 7 * k, my - 24 * k, 14 * k, 36 * k, 'background:linear-gradient(180deg,#57534e 0 8px,#b91c1c 8px);border-radius:4px 4px 5px 5px;' + PAPEL, grupo))
    for mx, my in manos:
        o.append(caja(mx - 9 * k, my - 8 * k, 18 * k, 18 * k, f'background:{c["guante"]};border-radius:50%;' + PAPEL, grupo))
        o.append(caja(mx + (4 if mira == 1 else -9) * k, my - 9 * k, 7 * k, 7 * k, f'background:{c["guante"]};border-radius:50%', grupo))
    # cuello
    P(-30, -76, 60, 10, f'background:{c["ropa2"]};border-radius:0 0 30px 30px', dy=cuerpo_dy)

    # cabeza
    def H(lx, ly, w, h, css, rot=0):
        P(lx, ly, w, h, css, rot, dy=cab_dy, dx=cab_dx)

    pz = c['peinado']
    if pz == 'crespo':
        for lx, ly, d in ((-60, -150, 38), (-40, -176, 42), (-8, -184, 42), (24, -176, 40), (40, -150, 36)):
            H(lx, ly, d, d, f'background:{c["pelo"]};border-radius:50%')
    if pz == 'mono':
        H(-18, -192, 36, 34, f'background:{c["pelo"]};border-radius:50%')
    H(-52, -170, 104, 104, f'background:{c["piel"]};border-radius:50%;' + PAPEL)
    if pz == 'corto':
        H(-52, -172, 104, 44, f'background:{c["pelo"]};border-radius:52px 52px 18px 34px')
        H(4, -140, 40, 16, f'background:{c["pelo"]};border-radius:0 0 18px 18px', -12)
    elif pz == 'crespo':
        H(-46, -172, 92, 34, f'background:{c["pelo"]};border-radius:46px 46px 12px 12px')
    elif pz == 'mono':
        H(-50, -172, 100, 38, f'background:{c["pelo"]};border-radius:50px 50px 14px 14px')
    elif pz == 'canas':
        # calvo con dos matas de canas esponjadas a los lados
        for lx, ly, d in ((-64, -134, 24), (-60, -116, 22), (40, -134, 24), (38, -116, 22)):
            H(lx, ly, d, d, f'background:{c["pelo"]};border-radius:50%')
        H(-10, -170, 20, 8, f'background:{c["pelo"]};border-radius:50%', -10)  # pelito suelto
    elif pz == 'calvo':
        H(-58, -128, 16, 34, f'background:{c["pelo"]};border-radius:10px 0 0 12px')
        H(42, -128, 16, 34, f'background:{c["pelo"]};border-radius:0 10px 12px 0')
    elif pz == 'casco':
        H(-58, -182, 116, 56, f'background:{c["casco"]};border-radius:58px 58px 8px 8px;' + PAPEL)
        for lx in (-30, -6, 18):
            H(lx, -176, 12, 30, 'background:#0d9488;border-radius:6px')
        H(-58, -132, 116, 8, 'background:#0f766e;border-radius:4px')
    if c.get('chivera'):
        H(-13, -80, 26, 17, f'background:{c["chivera"]};border-radius:5px 5px 13px 13px')
    if c.get('barba'):
        H(-40, -104, 80, 40, f'background:{c["barba"]};border-radius:0 0 40px 40px')
    # ojos ovalados inclinados que se tocan
    if parpadeo:
        for lx, r in ((-26, 24), (2, -24)):
            H(lx, -118, 24, 4, f'background:{LINEA};border-radius:2px;filter:none;box-shadow:none', r * 0.3)
    else:
        for lx, r in ((-26, 24), (2, -24)):
            H(lx, -134, 24, 32, 'background:#ffffff;border-radius:50%;filter:none;box-shadow:none', r)   # ojos sin sombra (si no, parecen ojeras)
        mirar = 3 if mira == 1 else -3
        for lx in (-9, 5):
            o.append(caja(X(lx, 4) + cab_dx + mirar * k, pie - 120 * k + sy + cab_dy, 4 * k, 4 * k, f'background:{LINEA};border-radius:50%;filter:none;box-shadow:none', grupo))
    if c.get('gafas') == 'gruesas':
        for lx in (-34, 2):
            H(lx, -138, 32, 27, 'background:rgba(255,255,255,0.12);border:4px solid #4a2c17;border-radius:9px;filter:none;box-shadow:none')
        H(-3, -128, 6, 4, 'background:#4a2c17;filter:none;box-shadow:none')
        for lx, r in ((-32, -8), (6, 8)):  # cejas canosas pobladas
            H(lx, -150, 26, 8, f'background:{c["pelo"]};border-radius:5px', r)
    elif c.get('gafas'):
        for lx in (-31, 1):
            H(lx, -136, 30, 30, 'background:transparent;border:2.5px solid #1a1a1a;border-radius:50%')
    # boca (línea fina)
    if boca == 'auto':   # tres bocas; la página muestra una según el audio (data-boca 0 / 1 / 2)
        for nivel, forma in ((0, reposo), (1, 'o'), (2, 'grande')):
            antes = len(o)
            if forma == 'o':
                H(-5.5, -92.5, 11, 11, 'background:#3b0a0a;border-radius:50%;filter:none;box-shadow:none')
            elif forma == 'grande':
                H(-10, -92, 20, 10, 'background:#3b0a0a;border-radius:0 0 50% 50% / 0 0 100% 100%;filter:none;box-shadow:none')
            elif forma == 'plana':
                H(-8, -88, 16, 2, f'background:{LINEA};border-radius:1px;filter:none;box-shadow:none')
            elif forma == 'triste':
                H(-9, -90, 18, 7, 'background:transparent;border-top:2px solid #1a1a1a;border-radius:50% 50% 0 0')
            else:
                H(-9, -90.5, 18, 6, 'background:transparent;border-bottom:2px solid #1a1a1a;border-radius:0 0 50% 50%')
            o[antes] = o[antes].replace('<div ', f'<div data-boca="{nivel}" ', 1)
    elif boca == 'o':
        H(-5.5, -92.5, 11, 11, 'background:#3b0a0a;border-radius:50%;filter:none;box-shadow:none')
    elif boca == 'grande':
        H(-10, -92, 20, 10, 'background:#3b0a0a;border-radius:0 0 50% 50% / 0 0 100% 100%;filter:none;box-shadow:none')
    elif boca == 'plana':
        H(-8, -88, 16, 2, f'background:{LINEA};border-radius:1px;filter:none;box-shadow:none')
    elif boca == 'triste':
        H(-9, -90, 18, 7, 'background:transparent;border-top:2px solid #1a1a1a;border-radius:50% 50% 0 0')
    else:
        H(-9, -90.5, 18, 6, 'background:transparent;border-bottom:2px solid #1a1a1a;border-radius:0 0 50% 50%')
    return o


def persona(tipo, x, y, s=1.0, **kw):
    """Compatibilidad con el guion anterior: (x, y) era la esquina de la cabeza y los pies quedaban en y + 180·s."""
    return pj(tipo, x + 40 * s, y + 180 * s, s, **kw)


def gente_mini(x, y, color, piel='#ffdec2', s=1.0, grupo=None, salto=0):
    """Personita para multitudes (x, y = esquina superior; pies en y + 62·s)."""
    y = y - salto
    return [
        caja(x + 2 * s, y + 28 * s, 30 * s, 34 * s, f'background:{color};clip-path:polygon(10% 0,90% 0,100% 100%,0 100%)', grupo),
        caja(x, y, 34 * s, 34 * s, f'background:{piel};border-radius:50%;' + PAPEL, grupo),
        caja(x + 8 * s, y + 10 * s, 8 * s, 11 * s, 'background:#fff;border-radius:50%', grupo, 20),
        caja(x + 17 * s, y + 10 * s, 8 * s, 11 * s, 'background:#fff;border-radius:50%', grupo, -20),
        caja(x + 13 * s, y + 15 * s, 2.5 * s, 2.5 * s, f'background:{LINEA};border-radius:50%', grupo),
        caja(x + 18 * s, y + 15 * s, 2.5 * s, 2.5 * s, f'background:{LINEA};border-radius:50%', grupo),
    ]


# ─────────────────────────────────────────────────────────────────────────
#  Vehículos planos (las ruedas tocan el piso en y + alto)
# ─────────────────────────────────────────────────────────────────────────

def rueda(cx, cy, r, giro, grupo):
    return [caja(cx - r, cy - r, 2 * r, 2 * r, 'background:#1f2937;border-radius:50%', grupo),
            caja(cx - r * 0.5, cy - r * 0.5, r, r, 'background:#9ca3af;border-radius:50%', grupo),
            caja(cx - r * 0.75, cy - 2, r * 1.5, 4, 'background:#e5e7eb', grupo, giro)]


def bus_articulado(x, y, giro=0, grupo='bus', color='#d9383a'):
    """Bus articulado rojo; las ruedas tocan y + 144."""
    o = []
    for sx, w in ((0, 290), (300, 260)):
        o.append(caja(x + sx, y, w, 120, f'background:{color};border-radius:14px;{PAPEL}', grupo))
        for k in range(int((w - 30) // 58)):
            o.append(caja(x + sx + 18 + k * 58, y + 18, 46, 40, 'background:#bae6fd;border-radius:6px', grupo))
        o.append(caja(x + sx, y + 72, w, 10, 'background:#fef2f2;opacity:0.9', grupo))
    o.append(caja(x + 288, y + 10, 14, 104, 'background:#111827;border-radius:3px', grupo))
    o.append(caja(x + 548, y + 22, 12, 26, 'background:#fde68a;border-radius:4px', grupo))
    for cx in (60, 230, 360, 500):
        o += rueda(x + cx, y + 122, 22, giro, grupo)
    return o


def bus_zonal(x, y, giro=0, grupo='sitp'):
    o = [caja(x, y, 260, 110, f'background:#2563eb;border-radius:16px;{PAPEL}', grupo)]
    for k in range(4):
        o.append(caja(x + 16 + k * 58, y + 16, 46, 38, 'background:#bae6fd;border-radius:6px', grupo))
    o.append(caja(x, y + 66, 260, 8, 'background:#ffffff', grupo))
    for cx in (52, 206):
        o += rueda(x + cx, y + 112, 20, giro, grupo)
    return o


def carro(x, y, color='#64748b', giro=0, grupo='carro'):
    o = [caja(x + 30, y, 110, 50, f'background:{color};border-radius:24px 30px 4px 4px', grupo),
         caja(x + 44, y + 10, 38, 30, 'background:#bae6fd;border-radius:10px 4px 2px 2px', grupo),
         caja(x + 88, y + 10, 38, 30, 'background:#bae6fd;border-radius:4px 12px 2px 2px', grupo),
         caja(x, y + 40, 180, 46, f'background:{color};border-radius:16px;{PAPEL}', grupo),
         caja(x + 166, y + 52, 12, 12, 'background:#fde68a;border-radius:4px', grupo)]
    for cx in (40, 140):
        o += rueda(x + cx, y + 88, 18, giro, grupo)
    return o


def bici(x, y, giro=0, grupo='bici'):
    o = rueda(x + 24, y + 56, 26, giro, grupo) + rueda(x + 136, y + 56, 26, giro, grupo)
    col = 'background:#0d9488;border-radius:4px'
    o += [caja(x + 24, y + 30, 112, 7, col, grupo), caja(x + 36, y + 36, 70, 7, col, grupo, 35),
          caja(x + 52, y + 14, 7, 46, col, grupo, -15), caja(x + 40, y + 8, 34, 9, f'background:{LINEA};border-radius:5px', grupo),
          caja(x + 124, y + 2, 7, 52, col, grupo, 15), caja(x + 116, y - 2, 30, 7, f'background:{LINEA};border-radius:4px', grupo)]
    return o


def moto(x, y, giro=0, grupo='moto'):
    o = rueda(x + 20, y + 60, 20, giro, grupo) + rueda(x + 120, y + 60, 20, giro, grupo)
    o += [caja(x + 20, y + 30, 100, 26, 'background:#0f172a;border-radius:16px 30px 8px 8px', grupo),
          caja(x + 40, y + 20, 50, 16, 'background:#f97316;border-radius:8px', grupo)]
    return o
