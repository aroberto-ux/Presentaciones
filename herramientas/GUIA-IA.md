# Guía para una IA: animaciones para la página de Presentaciones

Esta carpeta reúne todo lo que se construyó para hacer **videos animados sincronizados con una narración**
que se importan en el modo **stop motion** de esta página (y se exportan a MP4 para CapCut). Está escrita
para que otra IA, en otra conversación y sin contexto previo, pueda obtener resultados iguales o mejores.

Lee en este orden: **§0** (un minuto) → **§4** (el flujo) → el motor que vayas a usar (**§5**) → **§8**
(errores que ya se cometieron). Las firmas de todas las funciones están en `REFERENCIA.md` (generada del código).

---

## 0. Resumen en un minuto

- La página es estática (GitHub Pages + Firebase). En stop motion **cada diapositiva es un fotograma**; un archivo
  JSON «presentaciones-v1» se importa con **Importar** y se reproduce/exporta a MP4, GIF, PNG o HTML.
- Las animaciones se generan **fuera de la página** con estos scripts (Python + Chrome sin interfaz) y se entregan
  como **partes JSON de ≤ 290 fotogramas** (la página importa máx. 300 por archivo) y, cuando conviene, un **MP4**.
- Hay **tres estilos (motores)** probados de punta a punta, con un video completo de ejemplo cada uno:

| Motor | Aspecto | Cómo se anima | Ejemplo |
|---|---|---|---|
| `motores/recortes` | Papel recortado plano, personajes originales que **hablan** (bocas con la voz) | Fotogramas HTML; bocas `data-boca` + pista de labios | `ejemplos/eod-unal-recortes` (4:54) |
| `motores/collage` | Collage de papel **rasgado** sobre kraft, letras de rescate, sellos | Motor de golpes (`comun/golpes.py`) | `ejemplos/singapur-collage` (6:19) |
| `motores/isometrico` | Ciudad **isométrica 3D** flotante, motion graphics | Canvas en Chrome → MP4 24 fps; SVG por fotograma para la página | `ejemplos/singapur-isometrico` (6:19) |

- **Reglas de oro**
  1. **Voz primero**: transcribe el audio (`transcribir.py`) y ancla cada aparición al segundo en que se dice.
  2. **Mira antes de entregar**: hojas de contacto (`vista.py`, `iso.py fotos`) en los momentos clave y en las
     transiciones. Casi todos los errores se vieron así (textos que se salen, piezas encimadas, cosas fuera de lugar).
  3. **Valida con el limpiador real** (`validar.py`): la página borra en silencio lo que no le gusta (p. ej.
     atributos SVG de 2000+ caracteres) y **prueba la importación** (`importar.py`).
  4. **Solo personajes originales.** No imites personajes con derechos (series, películas, mascotas de marca),
     ni aunque lo pidan con insistencia: ofrece uno original con el mismo espíritu.
  5. Movimiento parejo: misma curva y velocidad tope; «en dos» (cada dibujo dura 2 cuadros a 12 fps).
  6. Lo que se lee en pantalla debe coincidir con lo que dice la voz (mismas cifras).
- Comprobar que todo funciona (≈ 2 min): `python3 herramientas/probar_todo.py` → «TODO BIEN».

## 1. Mapa de la carpeta

```
herramientas/
  GUIA-IA.md            ← esta guía          REFERENCIA.md ← funciones (generar_referencia.py)
  requisitos.txt        ← dependencias       probar_todo.py ← regenera ejemplos + huellas + validar + importar
  transcribir.py        audio → frases con segundos (Whisper/sherpa-onnx, sin GPU)
  labios.py             audio → pista de labios (0/1/2 por cuadro) o la escribe en un JSON
  guion_voz.py          animación → guion con <break> para ElevenLabs (flujo «animación primero»)
  musica.py             música de fondo original sintetizada (sin derechos de terceros)
  iso.py                motor isométrico: fotos | video (MP4) | pagina (JSON)
  vista.py              hoja de contacto de un JSON (con la boca que toca en cada cuadro)
  velocidad.py          px/cuadro entre fotogramas (detecta saltos bruscos)
  validar.py            pasa cada elemento por el limpiador de la página y revisa límites
  importar.py           importa en la página local (Firebase simulado) y exporta el MP4 de la página
  instalar_fuentes.py   fuentes de la página en ~/.fonts (para capturas fieles fuera de la página)
  comun/                pagina.py (formato y partes) · golpes.py (beats + sincronía) · labios.py · audio.py · entorno.py
  motores/              recortes/ · collage/ · isometrico/  (cada uno con LEEME.md e imagen de referencia)
  ejemplos/             los tres videos completos (+ huellas.json: salida esperada byte a byte)
  plantillas/           guion_golpes.py y escenas_iso.js: puntos de partida mínimos que ya funcionan
  pruebas/              Firebase simulado (mock-*.js) y una página vacía para cargar módulos
  referencias/          recortes.jpg · collage.jpg · isometrico.jpg (cómo se ve cada estilo)
```

## 2. Preparar el entorno

```bash
python3 -m pip install -r herramientas/requisitos.txt      # en algunos sistemas: --break-system-packages
sudo apt install ffmpeg                                     # si falta
python3 -m playwright install chromium                     # solo si no hay Google Chrome
python3 herramientas/instalar_fuentes.py                    # Poppins, Inter, Roboto Slab, Caveat… en ~/.fonts
python3 herramientas/probar_todo.py                         # todo en verde = listo
```

- **Chrome**: `comun/entorno.py` busca `CHROME`, `/usr/bin/google-chrome`… El MP4 con WebCodecs (H.264) necesita
  **Google Chrome**; el Chromium de Playwright no trae el códec (el resto sí funciona con él).
- **Modelos de voz**: `transcribir.py` descarga Whisper la primera vez desde las versiones de sherpa-onnx en
  **GitHub** (`k2-fsa/sherpa-onnx`, etiqueta `asr-models`) a `herramientas/.modelos/`. Hugging Face suele estar
  bloqueado en entornos con lista blanca de red; GitHub y npm/pip normalmente no.
- Todo corre sin GPU. Tiempos de referencia: transcribir 6 min de audio ≈ 2–4 min (small; base es ~3 veces más rápido); generar un ejemplo
  ≈ 1–5 s; MP4 isométrico de 6 min a 1080p/24 fps ≈ 90 s; validar 4 partes ≈ 5 s.
- Las salidas (`ejemplos/*/salida/`, `.modelos/`, `.tmp/`) están en `.gitignore`: se regeneran.

## 3. Cómo entiende la página una animación

### 3.1 El archivo

```json
{"formato": "presentaciones-v1", "titulo": "Mi video · Parte 1 de 4", "tema": "claro",
 "anim": {"fps": 12, "exp": 2, "bucle": false, "vib": 2, "labios": "0012021…"},
 "diapositivas": [
   {"bg": "#c9a27e", "notas": "Parte 1 · fotograma 1. Intro — Hola a todos…", "exp": 3,
    "el": {"e00001": {"z": 1, "h": "<div data-t=\"forma\" style=\"position:absolute;left:0px;top:0px;width:1280px;height:720px;background:#c9a27e\"></div>"}}}]}
```

- **Lienzo 1280 × 720 px**; cada elemento es UN nodo raíz (`div` con `data-t="forma"` o `"texto"`, o `img`) con
  `position:absolute;left:…px;top:…px;width:…px;height:…px` **al principio del style** (lo usan `desplazar`, el motor
  de vibración de la página y `velocidad.py`). `z` = orden de capas.
- `exp` = cuadros que dura el fotograma (1–600) a `anim.fps` (válidos: 4, 6, 8, 10, 12, 15, 24, 25, 30). Usamos 12.
- `vib` 0–3 = «vibración de recorte» al reproducir: las piezas tiemblan como colocadas a mano (las grandes, como
  cielo y suelo, no). Agrupa piezas de un mismo objeto con `data-grupo="nombre"` para que tiemblen juntas.
- `labios` = un dígito por cuadro (0 cerrada, 1 entreabierta, 2 abierta). Los personajes que hablan traen tres bocas
  `data-boca="0|1|2"`; la página muestra la del cuadro (`slide.css`: `.diap[data-nivel]`). Ver `comun/labios.py`.
- Notas: con `anim` en el JSON (o «fotograma» en las notas) la página abre sola la línea de tiempo al importar.
  Pon en las notas el número de fotograma y lo que dice la voz (sirve para `guion_voz.py` y para quien edite).
- Helpers: `comun/pagina.py` (`diapositiva`, `presentacion`, `anim`, `guardar`, `partes_por_escena`, `repartir`).

### 3.2 Lo que el limpiador de la página quita (sanitize.js) — y cómo evitarlo

- Fuera: `<script>`, `<foreignObject>`, `<iframe>`, eventos `on*`, `javascript:`, `url()` externas en atributos SVG.
- **Atributos SVG de 2000 caracteres o más se BORRAN** (un `d` o `points` largo → la pieza desaparece sin aviso).
  Usa coordenadas enteras y relativas, pasos adaptativos, o parte el trazo en varios elementos.
- Etiquetas SVG permitidas: `svg g path circle rect ellipse line polyline polygon text tspan defs lineargradient
  radialgradient stop clippath`. Atributos: `viewbox d fill stroke stroke-width … points transform opacity font-*
  text-anchor id clip-path…` (lista exacta en `sanitize.js`, `ATTR_SVG`).
- **No uses ids ni `url(#…)` en SVG** (degradados, clipPath): en fotogramas ocultos (`display:none`) las referencias
  se rompen y la pieza sale negra o vacía. Degradados → CSS en el `div` (`background: linear-gradient(…)`).
- CSS en línea: casi todo lo visual sirve (`filter: drop-shadow`, `box-shadow`, `clip-path`, `transform`, degradados,
  `background:url(data:image/svg+xml;base64,…)` para texturas como la fibra del papel).
- Fuentes que carga la página: Inter, Poppins (400–700), Montserrat, Playfair Display, Lora, Roboto Slab,
  Space Grotesk, Caveat. Otras caen a la del sistema (`validar.py` avisa).
- Todo esto lo comprueba `validar.py` con el limpiador **real** (carga `slides.js` y usa `limpiarHtmlElemento`).

### 3.3 Límites

- **300 diapositivas por archivo** (lo demás se descarta) → partes de ≤ 290 cortando entre escenas
  (`partes_por_escena`). Un video de 5–6 min sale en 4 partes.
- ≈ **950 KB por diapositiva** (documento de Firestore). Los fotogramas de los ejemplos pesan 15–100 KB.
- La importación escribe en tandas (`store.js`, `LOTE_BYTES`, `LOTE_DOCS`) para no pasar el límite de lote de
  Firestore («Transaction too big»): ya está resuelto en la página.

### 3.4 Exportar desde la página

Barra de stop motion → **🎬 Exportar ▾**: «MP4 cuadro a cuadro (para CapCut)» (WebCodecs, fps exactos, sin audio),
MP4/WebM en tiempo real con audio, PNG en ZIP (secuencia o únicos + `duraciones.csv`), GIF, HTML. `importar.py --mp4`
automatiza la primera. Para CapCut: exporta cada parte, ponlas en orden y agrega el audio.

## 4. Flujo de trabajo recomendado (voz primero)

1. **Audio** (mp3/wav/m4a; p. ej. de ElevenLabs): `python3 herramientas/transcribir.py voz.mp3` →
   `voz.transcripcion.txt` con una línea por frase: `  7.35-  8.98 Eliminar el caos vehicular.`
   Corrige a mano palabras mal oídas (no los tiempos).
2. **Plan de golpes**: una tabla «segundo → qué aparece/qué pasa» por cada frase (o cada 2–3 s). Agrupa en escenas
   de 5–20 s. Las cifras en pantalla = las que dice la voz. Decide qué se queda y qué sale (`quitar=`).
3. **Estilo**: elige motor (§5). Si piden «algo distinto», cambia de motor, no solo de colores.
4. **Escribe** el guion (golpes) o las escenas (isométrico) partiendo de `plantillas/` o de un ejemplo.
5. **Sincroniza**: golpes → `GOLPES.sincronizar(fin_audio)` (las pausas absorben la diferencia y te dice qué no cabe);
   isométrico → los tiempos son absolutos (cada pieza aparece en su `t0`).
6. **Revisa** con hojas de contacto en los inicios de frase, a mitad de escena y en cada cambio de escena
   (`vista.py --t …`, `iso.py fotos --t …`). Corrige y repite. Revisa la fluidez con `velocidad.py`.
7. **Partes + validación**: `validar.py salida/*.json` y `importar.py salida/*.json`.
8. **Bocas** (si hay personajes que hablan): pista de labios por parte con su segundo de inicio
   (`labios.py voz.mp3 --json Parte2.json --desde 89.3`) o dentro del guion (como el ejemplo EOD).
9. **Video**: isométrico → `iso.py video … --audio voz.mp3`; HTML → `importar.py parte.json --mp4 p.mp4 --audio voz.mp3
   --desde <inicio de la parte>`, y une las partes (CapCut o `ffmpeg -f concat`).
10. **Entrega**: las partes JSON (con el segundo en que empieza cada una), el MP4 si aplica, fps (12) y cómo
    importarlas. Un resumen corto: qué se hizo, qué revisar.

**Flujo B (animación primero)**: si aún no hay voz, cada fotograma donde empieza una frase lleva
`… — NARRACIÓN: texto` en las notas; `guion_voz.py "salida/*.json"` escribe el guion con `<break>` para ElevenLabs
(cifras en palabras: «cuarenta y cinco coma tres»). Cuando llegue el audio real, transcríbelo y re-ancla (paso 5).

## 5. Los motores

### 5.1 Motor de golpes (común a los estilos HTML) — `comun/golpes.py`

```python
from comun import golpes as GOLPES
from comun.golpes import I, Escena, desplazar
GOLPES.configurar(fps=12, exp_mov=2, capa_final=lambda escena: [luz(escena.noche)])
A = Escena('Intro', fondo=[...html...])                      # entra deslizándose sobre la anterior ('hoja')
A.golpe(0.31, 'Hola a todos…', titulo=I([...html...], 'cae', 0, 6))
A.golpe(7.35, 'El caos vehicular', autos=I(lambda p: autos(p), 'crece', 0, 8), quitar=('titulo',))
problemas = GOLPES.sincronizar(fin_audio=378.54)             # → GOLPES.FR: lista de fotogramas
```

- `I(b, entrada, retardo, nfr, amb)`: `b` lista de HTML o `p -> lista` (para lo que crece); entradas `'cae'`, `'sube'`,
  `'izq'`, `'der'`, `'lejos_izq'`, `'lejos_der'` (llegan con rebote de papel), `'crece'`, `'sello'` (de golpe con
  sacudida) o `None` (ya está); `retardo` y `nfr` en fotogramas de movimiento; `amb(k, K)` anima la pausa (6 dibujos
  en ciclo: autos que avanzan, reloj que gira).
- Cada golpe = entradas (exp 2) + **pausa estirable**. `sincronizar` hace que cada golpe empiece en su cuadro exacto:
  reparte el tiempo libre en las pausas; si el movimiento no cabe pasa de «en dos» a «en unos» y si aun así no
  cabe, lo informa (adelanta el golpe o acorta la entrada).
- Los nombres de los items (`titulo=`, `autos=`) sirven para `quitar=` después. Ojo: no llames `G`, `PAG`, etc. a una
  escena si importaste módulos con ese alias (ya pasó).

### 5.2 Recortes planos — `motores/recortes` (ver su LEEME y `referencias/recortes.jpg`)

- Personajes `pj(tipo, cx, pie, s, paso, boca, mira, brazo, parpadeo, salto…)` con `TIPOS` (5 originales).
  `boca='auto'` → tres bocas `data-boca`; `HABLANTE(tipo)` (gancho) decide en cada fotograma quién habla y pone
  `auto` solo a ese; los demás quedan con la boca de reposo.
- El ejemplo EOD es la versión más antigua: fotogramas a mano con `F(els, exp, notas, estira)`, `bloque()` (habla con
  cabeceo y parpadeo), `caminar()`, `entrada()`, velocidad tope (`n_pasos`: ≤ 150 px por caída en 6 cuadros),
  `ajustar()` (cada frase dura al menos lo que tarda en decirse) y `sincronizar()` con `frases.json`
  (`[[inicio, fin], …]` por frase, más anclas internas). Dos pasadas: `--pasada1` averigua quién habla en cada frase
  (`hablantes.json`) y la segunda arma todo con bocas. Tope de 5:00 (límite de la clase).
- Para un video nuevo con estas piezas, usa el motor de golpes (§5.1): es más corto y sincroniza solo.
- Luz de papel: cada recorte lleva sombra (`PAPEL`), canto iluminado (`BISEL`) y encima `grano()` (luz cálida y fibra);
  ojos, pupilas, gafas y bocas van sin sombra (`PLANO`), si no parecen ojeras.

### 5.3 Collage rasgado — `motores/collage` (ver su LEEME y `referencias/collage.jpg`)

- `recorte()` es la pieza básica (borde rasgado + alma blanca); textos con `tira`, `letras_recortadas`, `sello`,
  `nota`; escenario con `mesa_kraft`, `escenario`, `calle`, `skyline`, `mar`/`isla`; capa final `luz(noche)`.
- Figuras sin boca (narrador en off): la voz no necesita labios. Vibración 2, movimiento «en dos».
- Ejemplo completo con 71 golpes, 27 escenas, secciones con letras recortadas: `ejemplos/singapur-collage/guion.py`.

### 5.4 Isométrico 3D — `motores/isometrico` (ver su LEEME y `referencias/isometrico.jpg`)

```js
DUR = 378.54;                                          // = duración del audio
escena(30.99, 44.08, { x: 960, y: 560, s: 1.25 }, (L, t) => {
  agua(L, -10, -8, 20, 16, AMB(t));                    // AMB(t): ambiente (se congela en la versión para la página)
  isla(L, -6, -4, 12, 8, 0.7, { crece: seg(t, 31.2, 32.0) });
  titulo(L, t, 36.6, 'Una solución de hace décadas', 120, 160, 50, PAL.tinta, { fin: 40.3 });   // aparece en 36,6 s
  sello(L, t, 41.8, 'POLÍTICA SUPERAUDAZ', 600, 200, 52, PAL.rojo);
});
```

- Coordenadas del mundo: x hacia abajo-derecha, y hacia abajo-izquierda, z arriba; 1 unidad = 44 px × `cam.s`.
  `cam = {x, y, s}` es dónde cae el origen en la pantalla de 1920×1080 y el zoom. Capas: `suelo` (losas), `obj`
  (volúmenes, ordenados por `prof` ≈ x + y), `ui` (2D en px de pantalla, encima de todo).
- Piezas de interfaz con firma `(L, t, t0, …)`: no dibujan nada antes de `t0`, entran con su curva y salen con
  `{ fin: segundo }`. Por eso basta con escribir el segundo de la frase.
- Transiciones automáticas: la escena nueva sube con rebote (0,75 s) mientras la anterior sale hacia arriba (0,35 s);
  la cámara se acerca 3 % durante la escena (solo en el MP4).
- Tráfico y objetos que entran por los lados: `op: bordes(x, inicio, fin)` para que aparezcan/desaparezcan en el
  borde de la plataforma (sin esto se ven autos flotando fuera de la isla al empezar la escena).
- Salidas: `iso.py video` (canvas → WebCodecs H.264 → mp4-muxer de `vendor/`, + audio con ffmpeg) y `iso.py pagina`
  (cada fotograma = un `div` con el fondo en CSS + un SVG sin ids; ambiente quieto, movimiento a 6 dibujos/s,
  fotogramas iguales seguidos se unen). La versión para la página es más simple a propósito; la fluida es el MP4.

## 6. Sincronía, partes y bocas

- Cada parte empieza en un segundo del audio (`validar.py`/los generadores lo imprimen): anótalo en la entrega; es el
  `--desde` del audio para el MP4 de esa parte y para su pista de labios.
- Un golpe no puede empezar antes de que termine el movimiento del anterior más 2 cuadros de pausa por fotograma
  estirable; si los golpes están muy juntos, `sincronizar` avisa.
- La pista de labios sigue **sílabas** (picos de la envolvente), no el volumen: con volumen la boca quedaba abierta
  todo el tiempo. Nunca más de 2 cuadros abierta seguidos ni la misma forma abierta dos veces.
- 12 fps en la página; 24 fps en el MP4 isométrico. El video de la clase tenía un tope de 5:00.

## 7. Lista de revisión antes de entregar

- [ ] Hojas de contacto en: inicio de cada frase, mitad de cada escena, ±0,2 s de cada cambio de escena.
- [ ] Ningún texto se sale de su tarjeta ni se encima con otro; nada importante tapado por personajes.
- [ ] Nada aparece fuera de su plataforma/escenario ni «salta» al aparecer (`velocidad.py` sin picos raros).
- [ ] Cifras y palabras clave en pantalla = narración.
- [ ] `validar.py` en verde; `importar.py` importa todas las partes con el número de fotogramas esperado.
- [ ] Si hay MP4: extrae cuadros en los inicios de frase y comprueba que lo que se ve corresponde a lo que se oye.
- [ ] Personajes originales; música original (`musica.py`) o con licencia.

## 8. Lecciones aprendidas (errores que ya pasaron)

| Síntoma | Causa | Arreglo |
|---|---|---|
| «Transaction too big» al importar y la presentación se cierra | lote de Firestore > 10 MiB | importación en tandas en `store.js` (hecho) |
| Piezas grandes invisibles en la página | atributo SVG ≥ 2000 caracteres borrado por el limpiador | trazos relativos enteros y paso adaptativo (`recorte`); `validar.py` |
| Degradados/recortes negros o vacíos en algunos fotogramas | ids de SVG en fotogramas ocultos | sin `<defs>`/ids; degradados en CSS |
| Bocas que «saltan» respecto a la cara | el motor medía piezas ocultas con `offsetLeft` (= 0) | medir por el `style` en línea (hecho en `stopmotion-nucleo.js`) |
| Bocas abiertas todo el rato | umbral de volumen | pista por sílabas (`comun/labios.py` = `labiosDesdeAudio`) |
| Ojos con «ojeras» | sombra de papel también en ojos | `filter:none;box-shadow:none` en ojos y bocas |
| Textura de papel parecía arena | ruido muy fuerte | grano sutil (opacidad y frecuencia bajas) |
| Narración más larga que el tope | demasiado texto hablado | acortar lo que se dice; cifras secundarias solo en pantalla |
| Textos que se salen o se enciman | anchos estimados por número de letras | medir el texto real (`medir()` en el isométrico); hojas de contacto |
| Forma que parecía una cara (la isla del 15 %) | composición desafortunada | mirar las hojas con ojo crítico |
| Autos flotando fuera de la plataforma al iniciar escena | posiciones iniciales fuera del borde | `bordes()` / entrar desde el borde |
| Cada fotograma distinto en la versión para la página | acercamiento continuo de cámara y ambiente | congelarlos (`AMB_CONGELADO`) |
| Salidas distintas en cada ejecución | empates resueltos por el orden de un `set` (azar de Python) | `sorted(set(…))`; `probar_todo.py` compara huellas |
| Transcripción cortada a la mitad | sherpa-onnx corta a 6 tokens/s por defecto; Whisper ve ≤ 30 s | `set_option('max_tokens_per_second', '30')`; tramos ≤ 25 s |
| No se pudo descargar el modelo | Hugging Face bloqueado | versiones de sherpa-onnx en GitHub |
| MP4 no se genera | Chromium sin H.264 | Google Chrome |
| Títulos un poco más delgados en la página | la página carga Poppins hasta 700 | usar peso ≤ 700 si importa |

## 9. Preferencias de quien usa la página

- Respuestas **en español**, organizadas (títulos cortos, listas, tablas); entregar archivos listos, no instrucciones.
- Suele editar en **CapCut**: quiere las partes JSON para la página y/o MP4 por parte, con el audio.
- Pide movimiento **fluido y sin cambios bruscos de velocidad**, sincronía exacta con la voz, bocas que se abren y
  cierran al hablar, aspecto de papel con luz y sombra (sin exagerar).
- Cuando pide «muéstrame de qué eres capaz» o «cambia completamente el estilo», espera un salto visual real.
- **Personajes siempre originales**: si pide que se parezcan a un personaje conocido, se ofrece uno original.

## 10. Cómo mejorar (ideas con buen retorno)

- Pasar el ejemplo EOD al motor de golpes (menos código, misma sincronía) y unificar piezas entre estilos.
- Marcas de tiempo por **palabra** (modelo Whisper exportado con atención o alineación forzada CTC) para anclar
  dentro de una frase sin estimar.
- Movimientos de cámara en los estilos HTML (paneo/zoom aplicando `desplazar` + escala a todo el fotograma).
- Más piezas isométricas (personas caminando con ciclo, bicicletas, estaciones) y personajes isométricos que hablan.
- Un planificador de golpes a partir de la transcripción (propone qué mostrar en cada frase).
- En la página: importar un MP4/PNG como fondo animado, o un tipo de elemento que reproduzca escenas isométricas
  (hoy no se puede: el limpiador no permite scripts por seguridad).

## 11. Mantener esto vivo

- Después de tocar un motor: `python3 herramientas/probar_todo.py` (si el cambio es a propósito, revisa hojas y
  `--actualizar`), y `python3 herramientas/generar_referencia.py`.
- Si cambias el limpiador o los límites de la página, actualiza `comun/pagina.py` y §3 de esta guía.
- Agrega aquí cada error nuevo y su arreglo (§8): es lo que más tiempo le ahorra a la próxima IA.
- Si modificas archivos de la página (no de `herramientas/`), sube la versión: ver `CLAUDE.md` en la raíz.
