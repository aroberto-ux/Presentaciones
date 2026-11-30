# Referencia de funciones (generada)

> Generada por `python3 herramientas/generar_referencia.py` a partir del código. No la edites a mano:
> cambia la documentación en el código y vuelve a generarla. La guía de uso está en GUIA-IA.md.

## Herramientas de línea de comandos

- `herramientas/transcribir.py` — Transcribe una narración con tiempos: el punto de partida para sincronizar una animación.
- `herramientas/labios.py` — Pista de labios de una narración (un dígito 0/1/2 por cuadro) para `anim.labios` del JSON.
- `herramientas/guion_voz.py` — Guion para generar la voz en ElevenLabs (u otra voz sintética) a partir de una animación ya hecha.
- `herramientas/musica.py` — Música de fondo ORIGINAL (sintetizada aquí mismo, sin derechos de terceros): ukelele tipo Karplus-Strong,
- `herramientas/iso.py` — Motor isométrico 3D (ciudad flotante): fotos de prueba, video MP4 y versión para la página.
- `herramientas/vista.py` — Hoja de contacto de un archivo «presentaciones-v1»: para MIRAR los fotogramas antes de entregar.
- `herramientas/velocidad.py` — Fluidez: cuánto se desplaza cada pieza entre fotogramas seguidos (px por cuadro).
- `herramientas/validar.py` — Valida archivos «presentaciones-v1» con el LIMPIADOR REAL de la página antes de entregarlos.
- `herramientas/importar.py` — Prueba de verdad: importa JSON en la PÁGINA (local, con Firebase simulado) y, si se pide, exporta el
- `herramientas/instalar_fuentes.py` — Instala en ~/.fonts las fuentes que usa la página, para que las capturas y videos hechos FUERA de la
- `herramientas/generar_referencia.py` — Regenera herramientas/REFERENCIA.md: firma y primera línea de documentación de cada función de los

Cada una acepta `--help`.

## Biblioteca común y motores en Python

### `comun/pagina.py`

Formato de archivo que importa la página («presentaciones-v1») y límites que impone.

- `FPS_VALIDOS = (4, 6, 8, 10, 12, 15, 24, 25, 30)`
- `EXP_MAX = 600`
- `MAX_DIAPOSITIVAS = 300`
- `PARTE_MAX = 290`
- `LIMITE_BYTES = 950000`
- `ATRIBUTO_SVG_MAX = 1999`
- `TIPOS = ('texto', 'forma', 'img', 'html', 'formula', 'linea', 'tabla', 'codigo', 'estilo')`
- `n(v)` — Número corto para CSS/SVG: 12.0 → '12', 12.34 → '12.3'.
- `caja(x, y, w, h, css='', t='forma', grupo=None, extra_attr='')` — Un elemento posicionado (div absoluto). `grupo` = data-grupo (piezas que se mueven juntas).
- `svg_div(x, y, w, h, contenido, css='', vb=None)` — Un elemento forma con un <svg> dentro. Sin ids ni <defs>: ver GUIA-IA.md (fotogramas ocultos).
- `elementos(htmls, contador)` — Lista de HTML → dict de elementos con ids e00001… (contador = [k] mutable, sigue entre fotogramas).
- `diapositiva(htmls, exp, notas='', bg='#ffffff', contador=None)`
- `anim(fps=12, exp=2, bucle=False, vib=0, labios=None)`
- `presentacion(titulo, diapositivas, anim_=None, tema='claro')`
- `guardar(obj, ruta)` — JSON compacto (así lo espera la página y pesa menos). Devuelve el tamaño en bytes.
- `repartir(tamanos, maximo=PARTE_MAX)` — Cortes entre bloques (p. ej. escenas) para que ninguna parte pase de `maximo` fotogramas, con el
- `bloques(frames, clave='esc')` — Agrupa fotogramas consecutivos con el mismo valor de `clave` (la escena).
- `partes_por_escena(frames, clave='esc', maximo=PARTE_MAX)` — Divide la lista de fotogramas en partes de ≤ maximo, cortando solo entre escenas.
- `duracion(diapositivas, fps)`
- `mmss(s)`

### `comun/golpes.py`

Motor de «golpes» (beats) para stop motion sincronizado con una narración.

- `FPS = 12`
- `EXP_MOV = 2`
- `FR = []`
- `ESC = ['']`
- `configurar(fps=12, exp_mov=2, capa_final=None)` — fps de la animación, cuadros por dibujo en movimiento y capa que se agrega encima de cada fotograma.
- `desplazar(els, dx, dy)` — Mueve una lista de elementos (cambia solo su primer left/top).
- `eio(t)`
- `suave(t, rebote=0.06)` — Llega con un leve rebote de papel (pasa del destino y vuelve).
- `class Item`
  - `.en(f)` — Elementos en el fotograma de movimiento f (None si aún no entra).
  - `.fin(k=None, K=None)`
- `plano(x)` — Aplana listas anidadas de elementos.
- `I(b, e='cae', d=0, nfr=5, amb=None)` — Item: b = lista de HTML (o función p -> lista); e = entrada ('cae', 'sube', 'izq', 'der', 'lejos_izq',
- `class Escena`
  - `.golpe(t, notas='', quitar=(), **nuevos)` — Fotogramas de un golpe que empieza en t (s): entran los items nuevos; luego pausa (animada si hay ambiente).
- `sincronizar(fin_audio, cola=1.0)` — Cada ancla (inicio de golpe) cae en su cuadro; las pausas absorben la diferencia. Si el movimiento de un

### `comun/labios.py`

Pista de labios por sílabas: un dígito por cuadro (0 boca cerrada, 1 entreabierta, 2 abierta).

- `PASO = 0.01`
- `envolvente(x, sr)` — dB cada 10 ms (ventana de 20 ms), suavizada con media de 3.
- `labios(x, sr, fps, desde, cuadros, t0=0)`

### `comun/audio.py`

Leer audio de cualquier formato (mp3, wav, m4a…) como muestras mono, usando ffmpeg.

- `leer_mono(ruta, sr=16000)` — Devuelve (muestras float64 en [-1, 1], sr). Convierte con ffmpeg (debe estar instalado).
- `duracion(ruta)` — Segundos del archivo (ffprobe).
- `a_wav16(ruta, destino)` — Copia mono 16 kHz en WAV (lo que pide el reconocedor de voz).
- `silencios(ruta, ruido_db=-38, minimo=0.12)` — [(inicio, fin)] de los silencios (ffmpeg silencedetect).

### `comun/entorno.py`

Rutas del repositorio, Chrome sin interfaz y un servidor estático temporal.

- `HERRAMIENTAS = Path(__file__).resolve().parent.parent`
- `RAIZ = HERRAMIENTAS.parent`
- `PRUEBAS = HERRAMIENTAS / 'pruebas'`
- `ruta_chrome()` — Chrome con códecs propietarios (H.264 en WebCodecs). Si no hay, Playwright usa su Chromium.
- `lanzar(p, **kw)` — p = sync_playwright() abierto. Devuelve el navegador.
- `servidor(raiz=RAIZ)` — Sirve `raiz` en 127.0.0.1 (puerto libre) mientras dura el bloque. Devuelve la URL base.
- `contexto_pagina(navegador, base, **kw)` — Contexto de navegador para abrir la página SIN tocar Firebase de verdad: los módulos de Firebase

### `motores/recortes/piezas.py`

Piezas de papel recortado para la animación (HTML absoluto sobre 1280×720, compatible con la página).

- `CS = "'Comic Sans MS','Comic Relief','Chalkboard SE',sans-serif"`
- `PO = "'Poppins','Comic Sans MS',sans-serif"`
- `TINTA = '#1c1917'`
- `SOMBRA = 'box-shadow:4px 6px 0 rgba(0,0,0,0.22)'`
- `SOMBRA_G = 'box-shadow:7px 10px 0 rgba(0,0,0,0.28)'`
- `n(v)`
- `caja(x, y, w, h, css, grupo=None, rot=0, origen=None, t='forma')`
- `texto(x, y, w, contenido, size=28, color=TINTA, weight=700, align='left', rot=0, font=CS, lh=1.15, grupo=None, extra='')`
- `esc(t)`
- `rot_punto(px_, py_, deg)`
- `persona(tipo, x, y, s=1.0, grupo=None, paso=None, boca='sonrisa', mira=1, brazo=None, parpadeo=False, sin_mochila=False, cabeza=0, inclina=0)` — Personaje con la cabeza en (x, y). paso: 0..3 ciclo de caminata o None (quieto).
- `gente_mini(x, y, color, piel='#fdd9b5', s=1.0, grupo=None, salto=0)` — Personita sencilla para multitudes.
- `rueda(cx, cy, r, giro, grupo)`
- `bus_articulado(x, y, giro=0, grupo='bus', color='#dc2626')` — Bus articulado rojo (troncal), ~560 px de largo.
- `bus_zonal(x, y, giro=0, grupo='sitp')`
- `carro(x, y, color='#64748b', giro=0, grupo='carro')`
- `moto(x, y, giro=0, grupo='moto')`
- `bici(x, y, giro=0, grupo='bici')`
- `cielo_campus(noche=False, edificio=True, nubes_dx=0)`
- `kraft(color='#e9d8b4')` — Fondo de cartulina con textura de líneas suaves.
- `tarjeta(x, y, w, h, color='#fffbeb', rot=0, borde=TINTA, cinta=True)`
- `titulo_escena(numero, txt, color='#7f1d1d')` — Banda de título de capítulo en la parte superior.
- `burbuja(x, y, w, contenido, size=24, cola='abajo-izq', h=None, color='#ffffff')`
- `cifra(x, y, w, numero, etiqueta, color='#15803d', rot=0, tam=64, tam_et=22, fondo='#fffbeb')`
- `reloj(cx, cy, r, horas, minutos=0)`
- `farola(x, y, encendida=True, alto=250)`
- `grano()` — Grano de cartulina encima del fondo (una sola pieza, sin clics).

### `motores/recortes/recortes.py`

Piezas en estilo de papel recortado plano (colores planos sin contorno, sombra suave de papel, cabezas

- `TINTA = '#1c1917'`
- `LINEA = '#1a1a1a'`
- `SOMBRA = 'filter:drop-shadow(-2px 3px 2px rgba(70,40,15,0.26))'`
- `SOMBRA_G = 'filter:drop-shadow(-6px 9px 7px rgba(70,40,15,0.30))'`
- `PAPEL = 'filter:drop-shadow(-1.2px 2px 1px rgba(70,40,15,0.24))'`
- `caja(x, y, w, h, css, grupo=None, rot=0, origen=None, t='forma')` — Igual que antes, pero plano: sin contornos negros y con sombra de papel en vez de sombra dura.
- `svg(contenido, x=0, y=0, w=1280, h=720, vb=None, estilo='')`
- `paisaje(noche=False, suelo='#d4ecbf', carretera=True, pinos=True, nubes_dx=0)`
- `edificio(noche=False)`
- `cielo_campus(noche=False, edificio=True, nubes_dx=0)`
- `PISO_CALLE = 628`
- `PISO_CARTELERA = 690`
- `kraft(color='#fffdf5')` — Fondo para escenas de datos: paisaje con una cartelera grande clavada en el suelo.
- `grano(noche=False)` — Luz de la escena (entra cálida por arriba a la derecha, esquinas en penumbra) y fibra de papel.
- `tarjeta(x, y, w, h, color='#fffbeb', rot=0, borde=None, cinta=True)`
- `titulo_escena(numero, txt, color='#9e2b25')`
- `burbuja(x, y, w, contenido, size=24, cola='abajo-izq', h=None, color='#ffffff')`
- `cifra(x, y, w, numero, etiqueta, color='#15803d', rot=0, tam=64, tam_et=22, fondo='#fffbeb')`
- `reloj(cx, cy, r, horas, minutos=0, piso=PISO_CALLE)`
- `farola(x, y, encendida=True, alto=None, piso=PISO_CALLE)`
- `HABLANTE = lambda tipo: None`
- `REGISTRO_AUTO = []`
- `REGISTRO_PJ = []`
- `REPOSO = ('sonrisa', 'plana', 'triste')`
- `pj(tipo, cx, pie, s=1.0, grupo=None, paso=None, boca='sonrisa', mira=1, brazo=None, parpadeo=False, sin_mochila=False, cabeza=0, inclina=0, salto=0, sombra=True)` — Personaje con los pies apoyados en y = pie, centrado en cx.
- `persona(tipo, x, y, s=1.0, **kw)` — Compatibilidad con el guion anterior: (x, y) era la esquina de la cabeza y los pies quedaban en y + 180·s.
- `gente_mini(x, y, color, piel='#ffdec2', s=1.0, grupo=None, salto=0)` — Personita para multitudes (x, y = esquina superior; pies en y + 62·s).
- `rueda(cx, cy, r, giro, grupo)`
- `bus_articulado(x, y, giro=0, grupo='bus', color='#d9383a')` — Bus articulado rojo; las ruedas tocan y + 144.
- `bus_zonal(x, y, giro=0, grupo='sitp')`
- `carro(x, y, color='#64748b', giro=0, grupo='carro')`
- `bici(x, y, giro=0, grupo='bici')`
- `moto(x, y, giro=0, grupo='moto')`

### `motores/collage/collage.py`

Estilo «collage de papel rasgado» (original, distinto del de recortes planos):

- `FPS = 12`
- `n(v)`
- `esc(t)`
- `SLAB = "'Roboto Slab', Georgia, serif"`
- `MANO = "Caveat, 'Comic Sans MS', cursive"`
- `SOMBRA = 'filter:drop-shadow(-2px 3px 2px rgba(60,35,15,0.30))'`
- `SOMBRA_ALTA = 'filter:drop-shadow(-5px 8px 6px rgba(60,35,15,0.32))'`
- `FIBRA = 'url(data:image/svg+xml;base64,' + base64.b64encode(_ruido.encode()).decode() + ')'`
- `forma_pts(forma, w, h, pts=None)`
- `recorte(x, y, w, h, color, forma='rect', seed=1, rot=0, pts=None, alma=True, sombra=SOMBRA, grupo=None, detalle='', amp=1.3, paso=10, opacidad=None, origen='50% 50%')` — Recorte de papel con borde rasgado. detalle: SVG extra en coordenadas locales (0..w, 0..h).
- `svg_libre(x, y, w, h, contenido, sombra='', grupo=None, rot=0)`
- `texto(x, y, w, t, size=28, color=None, weight=700, align='left', rot=0, font=SLAB, lh=1.12, grupo=None, extra='')`
- `mesa_kraft(color=None)` — Cartón kraft de fondo (la mesa del animador), con fibra.
- `luz(noche=False)` — Luz cálida desde arriba a la izquierda, esquinas en penumbra y fibra encima.
- `escenario(cielo=None, suelo=None, seed=1, horizonte=520, noche=False)` — Una «escena» de papel puesta sobre el kraft: cielo rasgado y franja de suelo.
- `calle(y=560, seed=5, x0=14, x1=1266)` — Franja de asfalto con líneas rasgadas.
- `tira(x, y, t, size=40, fondo=None, color=None, rot=0, seed=3, pad=(16, 8), w=None, font=SLAB, grupo=None, sombra=SOMBRA)` — Texto sobre una tira de papel rasgada (como recortada de una revista).
- `letras_recortadas(x, y, t, size=64, rot=0, seed=11, grupo=None)` — Título «nota de rescate»: cada letra en su papelito de color, ligeramente girado.
- `ancho_letras(t, size=64)`
- `sello(x, y, t, size=34, color=None, rot=-8, w=None, grupo=None)` — Sello de goma (tinta roja con marco), sin papel: se «estampa» sobre lo que haya.
- `nota(x, y, w, t, size=30, color=None, rot=0, grupo=None)` — Anotación a mano (Caveat).
- `renglones_periodico(w, h, margen=10, alto=4, sep=9, seed=2, color='#7b7b7b')`
- `rayas(w, h, color, sep=12, grosor=5)`
- `puntos(w, h, color, sep=14, r=2.2)`
- `ventanas(w, h, color, cols=3, filas=5, mx=10, my=12)`
- `figura(nombre, cx, pie, s=1.0, paso=None, mira=1, brazo=None, cabeza=0, seed=None, grupo=None, enojo=False, alegre=False)` — Figura de papel parada con los pies en y=pie. paso 0..3 = ciclo de caminar. brazo: None|'arriba'|'senala'|'cabeza'.
- `rueda(cx, cy, r, giro=0, seed=1, grupo=None)`
- `auto(x, suelo, color=None, s=1.0, mira=1, giro=0, seed=1, grupo=None, pasajeros=0, dispositivo=False, licencia=False, figuras=())` — Auto de perfil apoyado en y=suelo (x = extremo izquierdo).
- `bus(x, suelo, color=None, s=1.0, giro=0, seed=1, grupo=None)`
- `tren(x, y, s=1.0, vagones=3, seed=1, grupo=None, color=None)` — Tren elevado de perfil (vagones de papel blanco con franja de color).
- `reloj(cx, cy, r, hora=10, minuto=10, seed=4, grupo=None, color=None)`
- `velocimetro(cx, cy, r, valor, vmax=80, banda=None, unidad='', seed=6, grupo=None)` — Medidor de media luna: aguja en 'valor' (0..vmax); banda=(a,b) zona resaltada.
- `portico(x, suelo, w=560, alto=230, seed=8, grupo='portico', texto_='ERP')` — Pórtico de cobro sobre la vía (estructura genérica).
- `billetes(x, y, fajos, color=None, seed=12, grupo=None)` — Pila de fajos de billetes de papel (fajos = cantidad).
- `isla(x, y, s=1.0, color=None, seed=31, grupo='isla', detalle='')` — Isla de contorno libre (estilizada), más ancha que alta.
- `mar(seed=40)`
- `edificio(x, suelo, w, h, color, seed=1, grupo=None, ventana=None, techo=None)`
- `skyline(suelo=560, seed=50, grupo='ciudad', s=1.0, x0=40)` — Horizonte de torres de papel (genérico).
- `fabrica(x, suelo, s=1.0, seed=60, grupo=None, humo=0)`
- `grua(x, suelo, s=1.0, seed=70, grupo=None)`
- `casa(x, suelo, s=1.0, color=None, seed=80, grupo=None)`
- `tortuga(x, suelo, s=1.0, seed=90, grupo='tortuga', paso=0)`
- `satelite(cx, cy, s=1.0, seed=95, grupo='satelite', rot=0)`
- `ondas(cx, cy, r0=20, k=3, color=None, grupo=None, abre=1.0)`
- `flecha(x1, y1, x2, y2, color=None, grosor=8, grupo=None)`
- `tachon(x, y, w, h, color=None, grupo=None)` — Una X de marcador encima de algo.
- `visto(x, y, s=1.0, color=None, grupo=None)`
- `tarjeta_dato(x, y, w, numero, etiqueta, color=None, fondo=None, rot=0, seed=21, tam=72, tam_et=24, grupo=None)` — Cifra grande sobre papel, con etiqueta a mano.
- `cinta(x, y, w=110, rot=0, grupo=None)` — Cinta adhesiva semitransparente.

## Motor isométrico (JavaScript, se ejecuta en Chrome)

### `motores/isometrico/motor.js`

Motor de animación isométrica (motion graphics). Una escena se describe como primitivas 2D

- `clamp(v, a = 0, b = 1)`
- `lerp(a, b, t)`
- `seg(t, a, b)`
- `eio(t)`
- `eo(t)`
- `ei(t)`
- `eob(t, k = 1.7)`
- `elas(t)`
- `rgb(hex)`
- `hex(r, g, b)`
- `tono(c, k)`
- `mezcla(a, b, t)`
- `medir(txt, size, peso = 700, fuente = FUENTE)` — ancho real del texto con la fuente
  - `L.P(x, y, z = 0)` — proyección isométrica (x hacia abajo-derecha, y hacia abajo-izquierda, z arriba)
  - `L.poly(capa, pts, fill, o = {})`
  - `L.elipse(capa, cx, cy, rx, ry, fill, o = {})`
  - `L.linea(capa, pts, color, sw, o = {})`
  - `L.texto(capa, x, y, txt, size, color, o = {})`
  - `L.rect(capa, x, y, w, h, fill, o = {})`
  - `L.P2(x, y)` — con desplazamiento ya aplicado (para primitivas 2D de UI)
  - `L.caja(x, y, z, w, d, h, color, o = {})`
  - `L.prisma(pts, z, h, color, o = {})` — prisma vertical sobre un polígono del suelo (p. ej. la isla)
  - `L.cilindro(x, y, z, r, h, color, o = {})`
  - `L.esfera(x, y, z, r, color, o = {})`
  - `L.losa(x, y, w, d, color, o = {})` — rombo plano en el suelo (losa, calle, agua)
  - `L.sombra(x, y, w, d, o = {})`
- `dibujarCanvas(ctx, L)`
- `aSVG(L, escala = 2 / 3)`

### `motores/isometrico/piezas.js`

Piezas isométricas y de interfaz (todas originales y genéricas).

- `rnd(seed)`
- `plataforma(L, x, y, w, d, o = {})`
- `calleX(L, x, y, largo, ancho = 1.6, o = {})` — calle a lo largo del eje x
- `calleY(L, x, y, largo, ancho = 1.6, o = {})`
- `edificio(L, x, y, w, d, h, i = 0, o = {})`
- `arbol(L, x, y, s = 1, crece = 1)`
- `auto(L, x, y, color, eje = 'x', o = {})` — auto: eje 'x' (avanza hacia abajo-derecha) o 'y' (abajo-izquierda); x,y = centro
- `persona(L, x, y, color, o = {})`
- `agua(L, x, y, w, d, t, o = {})`
- `isla(L, x, y, w, d, h = 0.6, o = {})`
- `portico(L, x, y, ancho, o = {})` — pórtico que cruza una calle a lo largo de y (postes en y y y+ancho)
- `tren(L, x, y, z, vagones = 3, o = {})`
- `viaducto(L, x, y, largo, z = 2.2)`
- `satelite(L, cx, cy, s = 1, rot = 0)` — 2D en la capa de interfaz
- `ondas(L, cx, cy, t, o = {})` — anillos que se expanden (señal inalámbrica)
- `sombraTarjeta(L, x, y, w, h, op = 1)`
- `tarjeta(L, x, y, w, h, o = {})`
- `titulo(L, t, t0, txt, x, y, size, color, o = {})` — texto cinético: las palabras suben y aparecen en cascada a partir de t0
- `pildora(L, t, t0, txt, x, y, size, fondo, color, o = {})` — etiqueta que aparece con rebote
- `cifra(L, t, t0, x, y, w, valor, sufijo, etiqueta, color, o = {})` — tarjeta con número que cuenta
- `sello(L, t, t0, txt, cx, cy, size, color, o = {})` — golpe de sello: entra grande y se asienta
- `trazo(pts, f)` — polilínea parcial (para que una línea se dibuje sola)
- `tachar(L, t, t0, x, y, w, h, color = PAL.rojo)`
- `visto(L, t, t0, cx, cy, s = 1, color = PAL.verde)`
- `flecha(L, t, t0, x1, y1, x2, y2, color = PAL.tinta, o = {})`
- `reloj(L, cx, cy, r, horas, o = {})` — horas: valor continuo (las agujas giran)
- `medidor(L, cx, cy, r, valor, vmax, o = {})` — velocímetro de media luna
- `barra3D(L, x, y, alto, color, o = {})`
- `torta3D(L, cx, cy, r, frac, color, resto, o = {})` — disco inclinado con grosor; frac = porción coloreada

### `motores/isometrico/escenario.js`

Marco de escenas del motor isométrico: lista de escenas con tiempos, transiciones entre ellas,

- `AMB(t)` — todo lo que se mueve sin parar; así la versión para la página puede congelarlo y deduplicar fotogramas.
- `fondo(ctx)`
- `bordes(x, a, b, m = 0.7)` — opacidad: aparece/desaparece en los bordes de la plataforma
- `conAlfa(L, op, fn)`
- `escena(ini, fin, cam, dibujar)` — ini, fin en segundos (fin = inicio de la siguiente); cam = { x, y, s } (centro de proyección y zoom).
- `escenasEn(t)`
- `componer(t)` — Los lienzos (uno por escena visible) del instante t, listos para dibujarCanvas o aSVG.
- `pintar(ctx, t)`
