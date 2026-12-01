# Piezas propias del cuento «El músico de las espinas» (adaptación de «El judío en las espinas»,
# hermanos Grimm) en estilo de papel recortado plano. Personajes ORIGINALES y props de época
# (violín, cerbatana, chaparro, espinas, bolsa de oro, horca, pájaro).
#
# Reutiliza el motor de recortes: importa todo de `recortes` y SOLO agrega/ajusta lo que el cuento
# necesita. Los personajes nuevos se definen añadiendo entradas a recortes.TIPOS, así `pj()` los dibuja
# igual que a los demás (cabezas grandes, ojos ovalados, bocas «auto» con la voz, luz y sombra de papel).
import math
import recortes as _R
from recortes import caja, texto, svg, pj, paisaje, grano, TINTA, LINEA, PAPEL, SOMBRA, SOMBRA_G, BISEL, CS, PO
from piezas import n, esc, rot_punto

PISO = _R.PISO_CALLE  # 628: los pies se apoyan aquí en las escenas de exterior

# ─────────────────────────────────────────────────────────────────────────
#  Personajes originales del cuento (se agregan a los TIPOS del motor de recortes)
# ─────────────────────────────────────────────────────────────────────────
#  mozo   — el buen muchacho / criado fiel: pelo castaño, camisa roja de campo, alegre
#  amo    — el amo rico y avaro: calvo con canas, chaleco oscuro, barriga, gesto agrio
#  enano  — el hombrecillo del chaparro: verde musgo, capucha, barba larga (mago bondadoso)
#  usurero— el avaro que roba (antagonista, SIN marca étnica ni religiosa): abrigo pardo, gorro, barba gris
#  juez   — el juez: toga azul oscuro, gorro cuadrado, cejas severas
_R.TIPOS.update({
    'mozo':    dict(piel='#f0b98a', ropa='#d1403f', ropa2='#a82c2b', pantalon='#6b4a2a', zapato='#4a3115',
                    pelo='#5a3a1c', peinado='corto', guante='#f0b98a'),
    'amo':     dict(piel='#e6b48a', ropa='#3a3f4b', ropa2='#2a2e38', pantalon='#2a2e38', zapato='#1c1917',
                    pelo='#d8d4cc', peinado='canas', chivera='#cfcac0', chaleco='#5a4632', gafas=False,
                    guante='#e6b48a', barriga=True),
    'enano':   dict(piel='#d9a978', ropa='#3f6b32', ropa2='#2d4e24', pantalon='#4a3b22', zapato='#3a2a14',
                    pelo='#e4ded2', peinado='capucha', barba='#e4ded2', guante='#d9a978'),
    'usurero': dict(piel='#e4c29a', ropa='#7a5a32', ropa2='#5c4323', pantalon='#3a2f22', zapato='#2a2014',
                    pelo='#bdb6a8', peinado='gorro', barba='#cdc7ba', guante='#e4c29a'),
    'juez':    dict(piel='#e9bd93', ropa='#283655', ropa2='#1d2942', pantalon='#1d2942', zapato='#1c1917',
                    pelo='#9a9488', peinado='birrete', chivera='#9a9488', gafas='gruesas', guante='#e9bd93'),
})


# El motor de recortes no conoce los peinados 'capucha', 'gorro', 'birrete' ni la 'barriga'; los dibujamos
# aquí ENVOLVIENDO pj(): primero el personaje base (con un peinado parecido) y encima el tocado propio.
_PEINADO_BASE = {'capucha': 'corto', 'gorro': 'corto', 'birrete': 'calvo'}


def personaje(tipo, cx, pie, s=1.0, **kw):
    """pj() del motor de recortes + tocados propios del cuento (capucha, gorro, birrete) y barriga."""
    c = _R.TIPOS[tipo]
    base_kw = dict(kw)
    # para los tocados propios, dibujamos el personaje con un peinado neutro y tapamos con el tocado
    especial = c['peinado'] in _PEINADO_BASE
    if especial:
        guardado = c['peinado']
        c['peinado'] = _PEINADO_BASE[guardado]
    o = pj(tipo, cx, pie, s, **base_kw)
    if especial:
        c['peinado'] = guardado
    mira = kw.get('mira', 1)
    cab = kw.get('cabeza', 0)
    inc = kw.get('inclina', 0)
    salto = kw.get('salto', 0)
    k = 1.1 * s

    def H(lx, ly, w, h, css, rot=0):
        # mismas coordenadas de cabeza que pj(): centradas en cx, apoyadas en 'pie'
        dx = (lx if mira == 1 else -lx - w) * k + inc * k * mira
        o.append(caja(cx + dx, pie + ly * k - salto + cab * k, w * k, h * k, css, tipo, rot * mira))

    if c.get('barriga'):
        H(-34, -66, 68, 50, f'background:{c["ropa"]};border-radius:40px 40px 10px 10px;' + PAPEL)
    if c['peinado'] == 'capucha':
        # gorro de gnomo: punta ancha que deja ver la cara; cae un poco a un lado
        H(-42, -150, 84, 40, f'background:{c["ropa"]};border-radius:42px 42px 10px 10px;' + PAPEL)   # borde del gorro
        H(-30, -196, 60, 60, f'background:{c["ropa"]};clip-path:polygon(50% 0,100% 100%,0 100%);' + PAPEL)  # punta
        H(6, -200, 20, 20, f'background:{c["ropa2"]};border-radius:50%')                               # pompón
    elif c['peinado'] == 'gorro':
        H(-50, -182, 100, 46, f'background:{c["ropa"]};border-radius:50px 50px 8px 8px;' + PAPEL)
        H(-54, -142, 108, 14, f'background:{c["ropa2"]};border-radius:6px')
    elif c['peinado'] == 'birrete':
        H(-46, -150, 92, 18, f'background:{c["ropa"]};border-radius:6px;' + PAPEL)   # banda
        H(-64, -166, 128, 18, f'background:{c["ropa2"]};border-radius:4px')          # tabla cuadrada del birrete
        H(6, -160, 6, 44, 'background:#1c1917')                                      # borla
        H(8, -120, 12, 12, 'background:#facc15;border-radius:50%')
    return o


# ─────────────────────────────────────────────────────────────────────────
#  Props del cuento
# ─────────────────────────────────────────────────────────────────────────

def violin(x, y, s=1.0, grupo='violin', rot=0):
    """Violín de papel (cuerpo con cintura de 8), mástil y clavijero. (x, y) = esquina sup-izq del cuerpo."""
    k = s
    # cuerpo con cintura: clip-path de polígono en forma de 8 (lóbulo superior menor, inferior mayor)
    cuerpo = ('polygon(28% 0,72% 0,86% 14%,84% 30%,70% 40%,70% 52%,86% 64%,88% 82%,72% 100%,'
              '28% 100%,12% 82%,14% 64%,30% 52%,30% 40%,16% 30%,14% 14%)')
    o = [
        caja(x, y, 68 * k, 118 * k, f'background:#8a4b1e;clip-path:{cuerpo};' + PAPEL, grupo, rot, '50% 50%'),
        caja(x + 8 * k, y + 6 * k, 52 * k, 104 * k, f'background:#9e5a28;clip-path:{cuerpo}', grupo, rot, '50% 50%'),
        # mástil y clavijero
        caja(x + 27 * k, y - 66 * k, 14 * k, 74 * k, 'background:#6b3a16;border-radius:4px;' + PAPEL, grupo, rot, '50% 100%'),
        caja(x + 22 * k, y - 82 * k, 24 * k, 22 * k, 'background:#4a2910;border-radius:6px 6px 10px 10px', grupo, rot, '50% 100%'),
        # efes (líneas finas) y cuerdas
        caja(x + 20 * k, y + 40 * k, 3 * k, 34 * k, 'background:#2a1708;border-radius:2px', grupo, rot, '50% 50%'),
        caja(x + 45 * k, y + 40 * k, 3 * k, 34 * k, 'background:#2a1708;border-radius:2px', grupo, rot, '50% 50%'),
        caja(x + 33 * k, y - 56 * k, 2 * k, 150 * k, 'background:#f5e6c8;opacity:0.85', grupo, rot, '50% 30%'),
    ]
    return o


def arco(x, y, s=1.0, grupo='violin', rot=-28):
    k = s
    return [caja(x, y, 150 * k, 7 * k, 'background:#5a3a1c;border-radius:4px;' + PAPEL, grupo, rot, '0 50%'),
            caja(x, y + 2 * k, 150 * k, 2 * k, 'background:#f5e6c8;opacity:0.8', grupo, rot, '0 50%')]


def cerbatana(x, y, s=1.0, grupo='cerbatana', rot=0):
    """Cerbatana (tubo largo de madera) que no yerra el blanco."""
    k = s
    return [caja(x, y, 180 * k, 14 * k, 'background:linear-gradient(180deg,#8a5a2a 0 5px,#6b3a16 5px);border-radius:7px;' + PAPEL, grupo, rot, '50% 50%'),
            caja(x - 4 * k, y - 4 * k, 22 * k, 22 * k, 'background:#4a2910;border-radius:50%', grupo, rot, '50% 50%'),
            caja(x + 168 * k, y - 2 * k, 18 * k, 18 * k, 'background:#2a1708;border-radius:50%', grupo, rot, '50% 50%')]


def bolsa_oro(x, y, s=1.0, grupo='bolsa', monedas=True):
    """Bolsa de cuero llena de oro, con el cuello atado."""
    k = s
    o = [caja(x, y, 90 * k, 96 * k, 'background:#a86b2c;border-radius:46% 46% 50% 50% / 30% 30% 70% 70%;' + PAPEL, grupo),
         caja(x + 24 * k, y - 10 * k, 42 * k, 24 * k, 'background:#6b4420;border-radius:10px 10px 4px 4px', grupo),
         caja(x + 20 * k, y - 2 * k, 50 * k, 8 * k, 'background:#4a2d14;border-radius:4px', grupo),
         texto(x + 6 * k, y + 28 * k, 78 * k, '$', 54 * k, '#facc15', 900, 'center', 0, PO)]
    if monedas:
        for dx, dy in ((-16, 70), (70, 74), (24, 90)):
            o.append(caja(x + dx * k, y + dy * k, 24 * k, 24 * k, 'background:#facc15;border-radius:50%;border:2px solid #b8860b;' + PAPEL, grupo))
    return o


def pajaro(x, y, s=1.0, grupo='pajaro', canta=True):
    """Pajarito cantor posado (cuerpo, ala, pico, cola)."""
    k = s
    o = [
        caja(x + 6 * k, y, 34 * k, 30 * k, 'background:#e0a92b;border-radius:50%;' + PAPEL, grupo),   # cuerpo
        caja(x, y - 14 * k, 26 * k, 24 * k, 'background:#e8b84b;border-radius:50%;' + PAPEL, grupo),  # cabeza
        caja(x + 30 * k, y + 8 * k, 20 * k, 14 * k, 'background:#c48a1e;border-radius:0 60% 60% 0', grupo),  # cola
        caja(x + 14 * k, y + 4 * k, 20 * k, 16 * k, 'background:#c48a1e;border-radius:50%', grupo),   # ala
        caja(x - 6 * k, y - 10 * k, 10 * k, 7 * k, 'background:#e0862b;clip-path:polygon(0 50%,100% 0,100% 100%)', grupo),  # pico
        caja(x + 4 * k, y - 10 * k, 5 * k, 5 * k, 'background:#1c1917;border-radius:50%;filter:none;box-shadow:none', grupo),  # ojo
    ]
    if canta:
        for i, (dx, dy, r) in enumerate(((-26, -34, 11), (-40, -50, 8), (-20, -54, 7))):
            o.append(texto(x + dx * k, y + dy * k, 30 * k, '♪' if i % 2 else '♫', (18 + r) * k, '#1d4ed8', 900, 'center'))
    return o


def arbol_copa(cx, base, alto=300, verde='#2f7d3b', claro='#3fa050', tronco='#6b3e26'):
    """Árbol frondoso (chaparro grande) donde canta el pájaro: tronco + copa de bultos."""
    o = [caja(cx - 16, base - alto * 0.42, 32, alto * 0.42, f'background:{tronco};border-radius:6px;' + PAPEL)]
    w = alto * 0.62
    for dx, dy, r in ((0, -alto, w * 0.62), (-w * 0.42, -alto * 0.74, w * 0.5), (w * 0.42, -alto * 0.74, w * 0.5),
                      (-w * 0.2, -alto * 0.52, w * 0.46), (w * 0.22, -alto * 0.52, w * 0.46)):
        o.append(caja(cx + dx - r, base + dy, 2 * r, 2 * r, f'background:{verde};border-radius:50%;' + PAPEL))
    for dx, dy, r in ((-w * 0.28, -alto * 0.86, w * 0.26), (w * 0.26, -alto * 0.82, w * 0.24), (0, -alto * 0.96, w * 0.24)):
        o.append(caja(cx + dx - r, base + dy, 2 * r, 2 * r, f'background:{claro};border-radius:50%'))
    return o


def _mata(cx, base, lado, abierto):
    """Media mata de arbusto (bultos de follaje) que se corre hacia `lado` al abrirse."""
    verde, oscuro, claro = '#2f6b2f', '#245226', '#3f8a3f'
    sep = lado * abierto * 90
    o = []
    # bultos de follaje escalonados (como la copa del árbol, pero a ras de suelo)
    bultos = [(-54, -60, 54), (-10, -92, 58), (30, -56, 50), (-30, -30, 44), (14, -24, 42)]
    for dx, dy, r in bultos:
        o.append(caja(cx + sep + dx - r, base + dy - r, 2 * r, 2 * r, f'background:{verde};border-radius:50%;' + PAPEL))
    for dx, dy, r in ((-16, -104, 26), (18, -80, 22), (-40, -70, 22)):
        o.append(caja(cx + sep + dx - r, base + dy - r, 2 * r, 2 * r, f'background:{claro};border-radius:50%'))
    # ramitas espinosas asomando
    for a in (-40, -10, 25):
        dx, dy = rot_punto(0, -70, a)
        o.append(caja(cx + sep + dx - 2, base - 50 + dy, 4, 50, f'background:{oscuro};border-radius:2px', rot=a))
    return o


def chaparro(cx, base, abierto=0.0):
    """Mata/arbusto espinoso que el enano entreabre (abierto 0..1) para sacar violín y cerbatana.
    Dos matas de follaje que se separan al abrirse."""
    return _mata(cx - 36, base, -1, abierto) + _mata(cx + 36, base, 1, abierto)


def espinas(x, y, w, h=120, densidad=9, color='#3a5a24'):
    """Zarza de espinas (al pie del árbol / donde cae el pájaro y donde baila el usurero)."""
    o = [caja(x, y, w, h, f'background:linear-gradient(180deg,#4a6b2c 0 10px,{color} 10px);border-radius:14px 14px 8px 8px;' + PAPEL)]
    import random
    rnd = random.Random(7)
    paso = max(26, int(w / densidad))
    for xx in range(x + 14, x + int(w) - 10, paso):
        for base_y, alto in ((y + 6, 40), (y + h - 10, -34)):
            ang = rnd.uniform(-22, 22)
            dx, dy = rot_punto(0, -alto, ang)
            o.append(caja(xx, base_y, 4, abs(alto), '#2a4018' if alto > 0 else color, rot=ang, origen='50% 100%'))
            # pincho
            o.append(caja(xx + dx - 3, base_y - abs(alto) + 2, 6, 6, 'background:#1f3012;clip-path:polygon(50% 0,100% 100%,0 100%)'))
    return o


def horca(x, base, alto=360):
    """Patíbulo: poste, viga, soga y escalera."""
    o = [
        caja(x, base - alto, 20, alto, 'background:#6b4a28;border-radius:3px;' + PAPEL),          # poste
        caja(x, base - alto, 170, 20, 'background:#7a5630;border-radius:3px;' + PAPEL),           # viga
        caja(x + 150, base - alto + 18, 6, 70, 'background:#1c1917'),                             # soga
        caja(x + 138, base - alto + 84, 30, 30, 'background:transparent;border:5px solid #1c1917;border-radius:50%'),  # lazo
    ]
    # escalera a la izquierda
    for i in range(6):
        o.append(caja(x - 70, base - 40 - i * 48, 70, 7, 'background:#8a5a2a;border-radius:3px', rot=-32, origen='100% 50%'))
    o.append(caja(x - 96, base - alto + 30, 10, alto - 30, 'background:#6b4a28;border-radius:3px', rot=-16, origen='50% 100%'))
    return o


def tarjeta_titulo(x, y, w, h, color='#fffbeb', rot=0):
    """Tarjeta de pergamino para los títulos de capítulo del cuento."""
    return [caja(x, y, w, h, f'background:{color};border-radius:10px;{SOMBRA_G}', rot=rot),
            caja(x + 10, y + 10, w - 20, h - 20, 'background:transparent;border:3px dashed #b08a4a;border-radius:6px', rot=rot)]


def letrero(x, y, texto_, size=40, color='#5c3b14', fondo='#f4e4c1', w=None, rot=0):
    """Rótulo de pergamino (para el narrador / los títulos de las partes del cuento)."""
    w = w or (len(texto_) * size * 0.56 + 60)
    return [caja(x, y, w, size * 1.7, f'background:{fondo};border-radius:10px;{SOMBRA_G}', rot=rot),
            caja(x + 6, y + 6, w - 12, size * 1.7 - 12, 'background:transparent;border:2px solid #c49a5a;border-radius:6px', rot=rot),
            texto(x + 20, y + size * 0.4, w - 40, esc(texto_), size, color, 900, 'center', rot, CS, 1.05)]


def monedas_mano(x, y, n_mon=3, s=1.0):
    """Las monedas (ochavos) que el amo da al mozo."""
    o = []
    for i in range(n_mon):
        o.append(caja(x + i * 30 * s, y - i * 6 * s, 28 * s, 28 * s,
                      'background:#d4a017;border-radius:50%;border:2px solid #9c7314;' + PAPEL))
    return o


def cielo_campo(noche=False, nubes_dx=0):
    """Paisaje de campo (reutiliza el paisaje del motor de recortes, sin carretera: caminos de tierra)."""
    return [paisaje(noche=noche, suelo='#9fcf6f' if not noche else '#4a6b48', carretera=False, nubes_dx=nubes_dx),
            # camino de tierra que cruza
            caja(0, 648, 1280, 72, f'background:{"#5a4a38" if noche else "#c9a56a"};border-top:3px solid rgba(90,60,30,0.3)'),
            caja(0, 640, 1280, 10, f'background:{"#6b5a44" if noche else "#d8b87a"}')]


# ─── decoración de campo (estática: da riqueza al fondo sin afectar la fluidez) ─────────────────

def arbusto(cx, base, s=1.0, verde='#3f8a3f', oscuro='#2f6b2f'):
    """Arbusto redondo de follaje (más pequeño y simple que arbol_copa)."""
    o = []
    for dx, dy, r in ((-30, -24, 34), (6, -40, 38), (34, -22, 32), (0, -10, 30)):
        o.append(caja(cx + dx * s - r * s, base + dy * s - r * s, 2 * r * s, 2 * r * s,
                      f'background:{verde};border-radius:50%;' + PAPEL))
    for dx, dy, r in ((-6, -48, 16), (22, -30, 13)):
        o.append(caja(cx + dx * s - r * s, base + dy * s - r * s, 2 * r * s, 2 * r * s,
                      f'background:{oscuro};border-radius:50%;opacity:0.55'))
    return o


def flores(cx, base, n_flores=5, s=1.0, ancho=160):
    """Grupo de florecitas de papel sobre la hierba (determinista)."""
    rnd = _R.random.Random(int(cx) * 7 + 3) if hasattr(_R, 'random') else None
    import random as _rnd
    rnd = _rnd.Random(int(cx) * 7 + 3)
    cols = ['#f06292', '#ffd54f', '#ff8a65', '#ba68c8', '#fff']
    o = []
    for _ in range(n_flores):
        dx = rnd.uniform(-ancho / 2, ancho / 2)
        dy = rnd.uniform(-8, 8)
        col = cols[rnd.randrange(len(cols))]
        x, y = cx + dx, base + dy
        # tallo
        o.append(caja(x - 1.5, y - 20 * s, 3 * s, 22 * s, 'background:#3f8a3f;border-radius:2px'))
        # 4 pétalos + centro
        for a in (0, 90, 180, 270):
            ddx, ddy = rot_punto(0, -6 * s, a)
            o.append(caja(x + ddx - 4 * s, y - 20 * s + ddy - 4 * s, 8 * s, 8 * s,
                          f'background:{col};border-radius:50%'))
        o.append(caja(x - 3 * s, y - 20 * s - 3 * s, 6 * s, 6 * s, 'background:#fbc02d;border-radius:50%'))
    return o


def piedras(cx, base, n_pied=3, s=1.0, ancho=120):
    """Piedritas de papel al borde del camino (determinista)."""
    import random as _rnd
    rnd = _rnd.Random(int(cx) * 13 + 5)
    cols = ['#9e9e8c', '#8a8a78', '#b0ab98']
    o = []
    for _ in range(n_pied):
        dx = rnd.uniform(-ancho / 2, ancho / 2)
        w = rnd.uniform(22, 44) * s
        h = w * rnd.uniform(0.55, 0.75)
        col = cols[rnd.randrange(len(cols))]
        o.append(caja(cx + dx - w / 2, base - h, w, h,
                      f'background:{col};border-radius:50% 50% 45% 45%;' + PAPEL))
    return o


def matojo_hierba(cx, base, s=1.0, color='#4f9e3f'):
    """Matojo de briznas de hierba (abanico de hojitas)."""
    o = []
    for a in (-34, -16, 0, 16, 34):
        h = 34 * s * (1.0 - abs(a) / 90)
        dx, dy = rot_punto(0, -h, a)
        o.append(caja(cx - 2, base - h, 4, h, f'background:{color};border-radius:3px', rot=a, origen='50% 100%'))
    return o


def colina_lejana(cx, base, w, h, color):
    """Loma suave y baja de fondo (casquete de elipse muy achatado) para dar profundidad al horizonte."""
    return [caja(cx - w / 2, base - h, w, h * 4, f'background:{color};border-radius:50%;' + PAPEL)]


def campo_decorado(noche=False, nubes_dx=0, flores_en=(), arbustos=(), piedras_en=(), matojos=(), lomas=True):
    """cielo_campo + una capa de decoración reutilizable.
    - lomas: dos lomas bajas en el horizonte (tras los pinos) para dar profundidad.
    - arbustos: lista de (cx, base[, s]).  flores_en/piedras_en: lista de (cx, base).  matojos: lista de cx.
    El orden importa: lomas al fondo (justo tras el paisaje base), luego arbustos, piedras, flores y matojos."""
    base_p = cielo_campo(noche=noche, nubes_dx=nubes_dx)
    o = [base_p[0]]                          # paisaje (cielo + pinos + suelo: el suelo arranca en y≈540)
    if lomas and not noche:
        # ondulaciones suaves del prado, asentadas en la línea del suelo (y≈545), tono verde cercano
        o += colina_lejana(300, 548, 560, 26, '#8ec96a') + colina_lejana(980, 552, 520, 22, '#83bf60')
    o += base_p[1:]                          # el camino de tierra va por delante
    for a in arbustos:
        o += arbusto(*a)
    for cx, base in flores_en:
        o += flores(cx, base)
    for cx, base in piedras_en:
        o += piedras(cx, base)
    for cx in matojos:
        o += matojo_hierba(cx, 644)
    return o


def nube(cx, cy, s=1.0):
    """Nube de papel suelta (para animarla a la deriva con amb, por encima del paisaje)."""
    o = []
    for dx, dy, r in ((-46, 6, 30), (-12, -10, 40), (28, -4, 34), (56, 10, 26), (8, 14, 30)):
        o.append(caja(cx + dx * s - r * s, cy + dy * s - r * s, 2 * r * s, 2 * r * s,
                      'background:#fdfdfb;border-radius:50%;' + PAPEL))
    return o
