# Presentaciones

Página web (sin servidor propio) para crear y presentar diapositivas entre varias personas.
Se publica como archivos estáticos (GitHub Pages) y guarda los datos en Firebase.

- **Editor visual** tipo Canva: mover, redimensionar, girar, imán de alineación, texto en el lienzo, formas, imágenes, capas.
- **Para quien no usa HTML**: barra de formato al escribir (negrita, color, tamaño, listas…), **fórmulas LaTeX**, **tablas**, **líneas y flechas**.
- **Editor de código**: el HTML de cada diapositiva (o de un solo elemento) se edita y se aplica con `Ctrl+Enter`.
- **Colaboración en tiempo real**: los cambios de otras personas aparecen al instante; se ve quién está conectado, en qué diapositiva y qué elemento selecciona.
- **Modo presentar** (`F` = pantalla completa, `N` = notas) y enlaces directos: `#presentar/<id>/4`.
- **Stop motion**: cada diapositiva es un fotograma; línea de tiempo, papel cebolla, personajes de papel recortado, intermedios y exportación a video MP4/WebM, GIF, PNG o HTML animado.
- **Exportar**: HTML autónomo (funciona sin conexión), copia `.json`, PDF (imprimir).

## Probarla ya, sin configurar nada

```bash
cd presentaciones
python3 -m http.server 8000
```

Abre <http://localhost:8000>. Mientras `firebase-config.js` tenga `firebaseConfig = null`, todo se guarda en tu navegador (modo local).
No abras `index.html` con doble clic: los módulos de JavaScript necesitan un servidor.

## Activar la edición entre varias personas (Firebase, gratis)

1. Entra a <https://console.firebase.google.com> → **Agregar proyecto**.
2. En el proyecto: **Compilación → Authentication → Comenzar → Método de acceso → Anónimo → Habilitar**.
   (Si quieres limitar quién edita, habilita **Google** y usa la variante B de las reglas; ver abajo.)
3. **Compilación → Firestore Database → Crear base de datos** (modo producción, la región más cercana).
4. En Firestore, pestaña **Reglas**: pega el contenido de `firestore.rules` y **Publicar**.
5. **Configuración del proyecto (⚙) → Tus apps → `</>` Web** → registra la app y copia el objeto `firebaseConfig`.
6. Pégalo en `firebase-config.js` en lugar de `null`.
7. **Authentication → Configuración → Dominios autorizados**: agrega tu dominio de GitHub Pages
   (por ejemplo `tu-usuario.github.io`). Sin esto el inicio de sesión falla en la web publicada.

## Publicar en GitHub Pages

1. Crea un repositorio y sube **el contenido de esta carpeta** (el `index.html` debe quedar en la raíz del repositorio o de la carpeta publicada).
2. **Settings → Pages → Deploy from a branch →** `main` / `(root)`.
3. Tu página queda en `https://tu-usuario.github.io/tu-repo/`.

Para añadirla a tu sitio de horarios, puedes subirla como subcarpeta (`horarios_unal/presentaciones/`) y enlazarla.

## Quién puede editar

| Variante | Quién edita | Cuándo usarla |
|---|---|---|
| **A · abierta con enlace** (por defecto) | Cualquiera que abra la página | Un grupo de clase o equipo de confianza |
| **B · lista de correos** | Solo los correos que pongas en las reglas | Cuando el contenido deba estar protegido |

La clave de `firebaseConfig` **no es secreta**: lo que protege tus datos son las reglas de Firestore.
Con la variante A, quien conozca la dirección de la página puede editar; no publiques el enlace en abierto.

## Cómo se guarda

```
presentaciones/{id}                     título, tema, fechas
presentaciones/{id}/diapositivas/{sid}  orden, fondo, notas, elementos
presentaciones/{id}/presencia/{uid}     nombre, color, diapositiva y elemento seleccionado
```

Cada elemento de una diapositiva se guarda por separado (`el.<id>`), así que dos personas que editen
elementos distintos de la misma diapositiva **no se pisan**. Si dos personas editan el *mismo* elemento a la vez, gana el último cambio.

Límite de Firestore: ≈ 1 MB por diapositiva. Las imágenes subidas se reducen y se incrustan; si una diapositiva se llena,
usa imágenes por dirección web (`https://…`).

## Editor de código (al estilo Overleaf)

En la pestaña **Código** del panel derecho:

- **Ensanchar**: arrastra el divisor entre la diapositiva y el panel (doble clic = restablecer; con el teclado, enfócalo y usa ← →). La pestaña Código recuerda su propio ancho.
- **Modo dividido** (botón ⤢): el código ocupa la izquierda y la diapositiva se ve en vivo a la derecha. Vuelve con ⤡.
- **Plegar** la lista de diapositivas o el panel con la flecha que aparece sobre cada divisor.
- **Editor real**: números de línea (también con líneas ajustadas), colores de HTML y de los estilos CSS, buscar y reemplazar (Ctrl+F / Ctrl+H), autocompletado de etiquetas, propiedades CSS y valores (Ctrl+Espacio), sangría automática, cierre de etiquetas y comillas, tamaño de letra (A− A+) y ajuste de líneas largas.
- **Código ordenado**: cada propiedad CSS va en su propia línea para que sea legible. Al aplicar, se vuelve a normalizar.
- **Sincronía con el lienzo**: al poner el cursor dentro de un elemento, se selecciona en el lienzo; al seleccionar un elemento en el lienzo, su código se resalta y el cursor salta a él.
- **Aplicar al escribir**: la diapositiva se actualiza sola poco después de dejar de teclear. Todo lo aplicado así cuenta como **un solo paso** de deshacer. También puedes aplicar a mano con Ctrl+Enter.

## Herramientas visuales

- **Fórmulas (∑ Fórmula)**: escribe código LaTeX (`\frac{a}{b}`, `\int_0^1 x^2\,dx`, `\ce{H2O}` para química) y se dibuja al instante.
  El panel trae una paleta de símbolos, letras griegas, matrices y ejemplos. Doble clic en la fórmula para editarla; se escala con las esquinas.
  KaTeX viene incluido en `vendor/katex`, así que funciona sin internet y también en el HTML exportado. Por seguridad no se permiten `\href`, `\url` ni imágenes.
- **Formato de texto**: al hacer doble clic en un texto aparece una barra sobre él con negrita, cursiva, subrayado, tachado, tamaño (de la selección),
  color, alineación y listas.
- **Tablas (Tabla ▾)**: elige el tamaño y escribe en las celdas. `Tab` pasa a la siguiente celda (en la última crea una fila).
  En el panel: añadir o quitar filas y columnas junto a la celda activa, encabezado, filas alternas y colores.
- **Líneas y flechas (Formas ▾)**: línea, flecha, flecha de doble punta y línea punteada. Se alargan con los puntos laterales, se giran con el de arriba,
  y en el panel se cambia grosor, color, puntas y estilo. También hay rombo y hexágono.
- **Bloques de código (‹/› Código ▾ → Bloque de código)**: ventana de código con colores para Python, JavaScript, Java, C, C++, MATLAB/Octave, R, SQL, Bash, HTML, CSS y JSON.
  En el panel: lenguaje, tema (oscuro, claro, terminal), números de línea, barra con título, líneas resaltadas (`2, 4-6`) y «mostrar línea por línea al presentar».
  Solo se guarda el texto; los colores se calculan al mostrarlo. Doble clic para editar; las esquinas cambian el tamaño de la letra.
- **Animaciones (panel Diseño → Animación)**: cualquier elemento puede tener un *efecto de entrada* (aparecer, subir, bajar, entrar de un lado, zoom, rebote, desenfoque, barrido),
  un *movimiento continuo* (pulso, flotar, girar, saltar, parpadeo, latido), duración, retraso y empezar *con un clic*: esos elementos aparecen uno a uno con espacio, → o un toque,
  y ← los vuelve a ocultar. «▶ Probar animaciones» las reproduce en el editor. Respetan «reducir movimiento» del sistema.

## Stop motion (animación de papel recortado)

Cada diapositiva es un **fotograma**. El botón **🎞 Stop motion** (arriba) abre bajo el lienzo una línea de tiempo con todos los fotogramas.
También puedes empezar con **🎞 Nueva animación** en la lista (trae una escena con cielo, colinas, calle, un cartel y un personaje).
Si importas un JSON cuyas notas dicen «Fotograma…», el apartado se abre solo.

- **＋ Fotograma** (tecla `+`): copia el fotograma actual como el siguiente para mover un poco las piezas. Es el gesto básico del stop motion.
- **Papel cebolla** (tecla `O`): el fotograma anterior se ve encima, transparente y teñido de rojo (el siguiente, de verde). Por defecto muestra **solo lo que cambió**, así el fondo no se repite. En ⚙ eliges cuántos anteriores/siguientes y la opacidad.
- **Personajes que se mueven enteros**: al arrastrar una pieza se mueve todo el personaje: su **grupo** (`data-grupo`) o, si no tiene, las piezas pequeñas que se tocan entre sí. La primera vez que lo mueves queda guardado como grupo, para que no se mezcle con otro personaje al acercarse. Con **Ctrl/⌘** se mueve solo la pieza (para doblar un brazo o una pierna con las asas). Las flechas del teclado mueven igual.
- **Panel «Stop motion · personaje»**: mover por pasos, girar ±5° y agrandar/achicar alrededor del centro del grupo, **voltear** (mirar al otro lado), agrupar o separar piezas.
- **🧍 Personaje ▾**: inserta un personaje de papel recortado (cabeza, gorro, ojos, chaqueta, brazos, piernas…) en cinco combinaciones de color, ya agrupado.
- **Duración de cada fotograma** («Dura − 2 +»): cuántos cuadros se mantiene (exposición). A 12 fps, 2 cuadros = 0,17 s. Para un cartel que se debe leer, súbelo (24 cuadros = 2 s). En ⚙ hay una duración por defecto y «Aplicar a todos».
- **Intermedios…**: crea fotogramas entre el actual y el siguiente; cada pieza va de su posición, tamaño, giro y opacidad a la del otro (con suavizado opcional). Las piezas se emparejan por id o por su forma y color.
- **fps**, **🔁 bucle** y **vibración de recorte** (suave, media o fuerte): los personajes tiemblan un poco en cada cuadro, como si se hubieran colocado a mano. Las piezas grandes (cielo, suelo, colinas) no vibran.
- **Reproducir** (`Espacio`) dentro del lienzo; al pausar quedas en ese fotograma para corregirlo. `,` y `.` cambian de fotograma; `Inicio`/`Fin` van al primero o al último. **⛶ Ver** la abre a pantalla completa.
- **♪ Audio**: elige un archivo de música o narración para ensayar la sincronía y para meterlo en el video. No se sube a la base (solo vale en esa pestaña).
- **🎬 Exportar ▾**:
  - **MP4 cuadro a cuadro (para CapCut)**: se codifica fotograma por fotograma con WebCodecs a los fps exactos de la animación, sin grabar en tiempo real ni saltarse cuadros. Sin audio (se agrega en el editor). Chrome o Edge.
  - **MP4 / WebM en tiempo real**: graba con el audio elegido (opción «repetir la animación hasta que termine el audio»).
  - **Fotogramas PNG en ZIP**: *secuencia* (un PNG por cuadro, para importar como secuencia en DaVinci, Premiere o After Effects) o *uno por fotograma + `duraciones.csv`*.
  - **GIF animado** (640×360 recomendado), **página HTML animada** sin conexión y **PNG** del fotograma actual (1920×1080).
  - En 1080p, 720p o 480p.

### Bocas sincronizadas con el audio (👄)

Los personajes que hablan pueden traer tres bocas (`data-boca="0"` cerrada, `"1"` entreabierta, `"2"` abierta).
El botón **👄** de la barra de stop motion lee el audio de la voz y guarda en la animación una pista de labios
(`anim.labios`: un dígito 0/1/2 por cuadro, que sigue las sílabas: la boca se abre en cada pico de la voz y se cierra entre sílabas). Al reproducir y al exportar (video, GIF, PNG, HTML) se muestra en cada
cuadro la boca que pide la pista. Si el video va en varias partes, indica en qué segundo del audio empieza cada parte.
Sin pista, esas bocas aletean de forma genérica.

### Llevar la animación a CapCut

CapCut no importa secuencias de imágenes como un solo clip, así que usa **Exportar ▾ → Video MP4 → MP4 cuadro a cuadro**.
Si la animación está en varias partes, exporta cada una, ponlas en orden en la línea de tiempo y luego agrega el audio.
  El video se graba en tiempo real: tarda lo mismo que la animación y la pestaña debe quedar visible. Las imágenes por dirección web solo se incluyen si su sitio lo permite.
- **Enlace de solo lectura**: `#animacion/<id>` reproduce la animación a pantalla completa y se actualiza en vivo (está en «Compartir»).

En el JSON, la presentación guarda `"anim": { "fps": 12, "exp": 2, "bucle": true, "vib": 0 }` y cada diapositiva puede llevar `"exp"` (cuadros que dura).

## Herramientas para crear animaciones con IA

La carpeta [`herramientas/`](herramientas/LEEME.md) tiene los motores y scripts con los que se hacen videos animados
sincronizados con una narración (transcripción de la voz, golpes anclados al audio, bocas sincronizadas, partes JSON
listas para importar, validación con el limpiador real, MP4 para CapCut) en tres estilos: recortes planos con
personajes que hablan, collage de papel rasgado y ciudad isométrica 3D. La guía para que una IA los use está en
[`herramientas/GUIA-IA.md`](herramientas/GUIA-IA.md); `CLAUDE.md` y `AGENTS.md` en la raíz apuntan a ella.

## Temas, guiones e IA

- **Temas (panel Diseño, sin elementos seleccionados)**: diez temas listos (Claro, Oscuro, Verde institucional, Cálido, Azul corporativo, Pizarra, Académico, Violeta, Minimalista, Alto contraste)
  y «Personalizar colores y fuentes». Al elegir uno se recolorean y cambian de fuente todas las diapositivas a la vez (un solo Ctrl+Z lo deshace);
  los elementos con colores propios no se tocan. Las diapositivas y elementos nuevos usan el tema elegido. También hay **A− / A+** para cambiar el tamaño de todo el texto.
- **Diseños nuevos (＋)**: Comparación A/B, Pasos 1·2·3, Tres tarjetas, Código y explicación y Fórmula destacada.
- **Importar guion (＋ → Importar guion o HTML…)**: pega o abre un `.md`/`.txt` y cada título se vuelve una diapositiva con el tema de la presentación.
  `# Título` = portada/sección, `## Título` = diapositiva, `---` = diapositiva nueva, `- punto` listas (dos niveles), `**negrita**`, `*cursiva*`, `` `código` ``,
  bloques ```` ```python ```` con colores, `$$ fórmula $$`, `![](https://…)` imágenes, tablas con `|`, `> cita` y `Notas: …` (notas del orador).
  Lo que no cabe continúa en otra diapositiva «(cont.)». También acepta HTML: cada `<section>` pegada se convierte en una diapositiva.
- **Crear con una IA (＋ → Crear con una IA…)**: describes lo que quieres y copias un prompt con las reglas de esta página y el tema de tu presentación.
  Pégalo en tu asistente de IA y luego importa su respuesta con «Importar guion o HTML…».

## Editor del JSON de la presentación

El botón **{ } JSON** (arriba, o **Exportar → Editar el JSON de la presentación…**) abre toda la presentación como texto: título, tema, y para cada diapositiva su `id`, `bg` (fondo),
`notas` y `el` (los elementos, cada uno con `z` —orden de capas— y `h` —su HTML—).

- Edítalo con libertad: **Formatear**, tamaño de letra, ajuste de líneas, números de línea y un aviso en vivo con la línea y columna de cualquier error de sintaxis («Ir al error»).
- Al **Aplicar** (Ctrl+Enter) se compara con lo que hay y solo se envía lo que cambió. Si conservas el `id` de una diapositiva o de un elemento se actualiza; si lo quitas se crea uno nuevo;
  lo que borres del texto se elimina. El orden de la lista es el orden de las diapositivas.
- Antes de aplicar se muestra un resumen (cuántas se modifican, crean o eliminan). Todo el HTML y los fondos pasan por el mismo limpiador de seguridad que el resto de la página.
- No se puede deshacer con Ctrl+Z, pero al volver a abrir el editor aparece **Cargar versión anterior** con el JSON previo a tu última aplicación.
- **Descargar .json** guarda el texto actual; **Recargar** lo vuelve a leer de la presentación.

## El código HTML de una diapositiva

```html
<section style="background:#ffffff">
  <div data-eid="eab12cd" data-t="texto"
       style="position:absolute;left:96px;top:120px;width:900px;font-size:64px;font-weight:700">
    Mi título
  </div>
  <img data-eid="exy98zq" data-t="img" src="https://…"
       style="position:absolute;left:700px;top:300px;width:400px;height:260px;object-fit:cover">
</section>
```

- El lienzo mide **1280 × 720 px**; todo es `position:absolute`.
- El orden en el código es el orden de capas (lo último queda encima).
- `data-eid` identifica el elemento: si lo conservas, el cambio se aplica a ese elemento; si lo quitas, se crea uno nuevo.
- Se permiten estilos en línea, SVG, tablas, listas, enlaces y `https`/`data:image`. Se eliminan automáticamente
  `<script>`, `<iframe>`, formularios, eventos (`onclick`…) y URLs `javascript:`. Esto protege a quienes abren
  la presentación de código malicioso pegado por otra persona.
- Elementos especiales: `data-t="formula"` con `data-tex="…"` (el LaTeX), `data-t="linea"` (línea/flecha) y `data-t="tabla"` (con un `<table>` dentro).
- Atributos de animación: `data-anim="zoom"` (aparecer, arriba, abajo, izquierda, derecha, zoom, pop, desenfoque, barrido),
  `data-bucle="flotar"` (pulso, flotar, girar, rebote, parpadeo, latido), `data-disp="clic"`, y `--dur` / `--delay` en el `style` (por ejemplo `--dur:900ms`).
- Bloque de código: `<div data-t="codigo" data-lang="python" data-tema="oscuro" data-nums="1" data-barra="1" data-titulo="ejemplo.py" data-res="2,4-6"><pre>…tu código…</pre></div>`.
- **Animaciones propias con CSS**: al principio de la diapositiva puedes escribir un `<style>` con `@keyframes` y reglas de selectores simples
  (`.clase`, `#id`, `etiqueta`, `[data-t="texto"]`), por ejemplo `.latir { animation: mi-latido 1.2s infinite; }`, y poner `class="latir"` en un elemento.
  Se permiten solo propiedades visuales seguras; `@import`, `@media`, `url()` externas y `position:fixed` se eliminan. Los nombres de `@keyframes` son globales:
  usa nombres únicos (no empiecen por `pres-`). Las animaciones solo corren al presentar, en el HTML exportado y con «Probar».
- No se permiten `<script>` propios (por seguridad); para eso exporta el HTML autónomo y edítalo fuera de la página.

## Atajos

| Tecla | Acción |
|---|---|
| Doble clic / Enter | Escribir en un texto |
| Supr | Eliminar elemento |
| Flechas (+ Mayús) | Mover 1 px (10 px) |
| Ctrl+C / X / V / D | Copiar / cortar / pegar / duplicar |
| Ctrl+Z / Ctrl+Y | Deshacer / rehacer (solo tus cambios) |
| Ctrl+] / Ctrl+[ | Subir / bajar capa |
| Mayús al mover | Bloquear eje · Alt: sin imán |
| Tab / Mayús+Tab (en una tabla) | Celda siguiente / anterior |
| Enter (con una fórmula seleccionada) | Editar su LaTeX |
| Ctrl+Enter (en Código) | Aplicar el código |
| Ctrl+F / Ctrl+H (en Código) | Buscar / reemplazar |
| Ctrl+Espacio (en Código) | Autocompletar |
| Tab / Mayús+Tab (en Código) | Sangrar / quitar sangría |
| ← → / Espacio (presentar) | Anterior / siguiente · `F` pantalla completa · `N` notas · `Esc` salir |
| Espacio (stop motion) | Reproducir / pausar en el lienzo (Mayús+Espacio: desde el principio) |
| `,` / `.` (stop motion) | Fotograma anterior / siguiente |
| `+` (stop motion) | Copiar el fotograma como el siguiente |
| `O` (stop motion) | Papel cebolla sí / no |
| Ctrl/⌘ al arrastrar (stop motion) | Mover solo la pieza, no el personaje |

## Archivos

- `index.html`, `styles.css`, `slide.css` — estructura y estilos (`slide.css` también se usa al exportar).
- `app.js` (arranque y rutas), `lista.js`, `editor.js`, `presentar.js`, `exportar.js` — pantallas.
- `codigo-editor.js` — el editor de código (sin dependencias). `paneles.js` — divisores y modo dividido.
- `store.js` — acceso a datos (Firebase o modo local). `slides.js` — modelo de diapositivas. `sanitize.js` — limpieza del HTML.
- `json-editor.js` (editor del JSON), `temas.js` (cambio de tema), `importar.js` (guiones Markdown/HTML), `prompt-ia.js` (prompt para IA), `resaltar.js` (colores del código).
- `formula.js` (fórmulas LaTeX), `formato.js` (barra de formato de texto), `tabla.js` (operaciones de tablas), `vendor/katex/` (KaTeX 0.16, licencia MIT).
- `stopmotion.js` (línea de tiempo, papel cebolla, grupos, reproducción en el lienzo), `stopmotion-nucleo.js` (motor de reproducción, vibración, intermedios, personaje y escena),
  `stopmotion-visor.js` (pantalla completa y audio), `stopmotion-exportar.js` (video, GIF, PNG, ZIP de fotogramas, HTML animado), `gif.js` (codificador GIF), `zip.js` (empaquetador ZIP), `vendor/mp4-muxer/` (empaquetador MP4, licencia MIT), `animacion.js` (enlace `#animacion/<id>`).
- `version.js` — número de versión (aparece al final de la lista y en los avisos de error).
- `firebase-config.js` — **el único archivo que debes editar** para activar Firebase.
- `firestore.rules` — reglas de seguridad.
- `herramientas/` — motores y scripts de animación (Python + Chrome sin interfaz; la página no los usa); `CLAUDE.md` / `AGENTS.md` — contexto para asistentes de IA.

## Si algo se ve raro después de subir cambios

GitHub Pages tarda unos minutos en actualizar los archivos. Recarga con **Ctrl+Shift+R**. Al final de la lista de presentaciones aparece la
**versión**; si la página mezcla archivos viejos y nuevos, un aviso rojo lo indica. El aviso también muestra cualquier error y tiene un botón para copiar el detalle.
