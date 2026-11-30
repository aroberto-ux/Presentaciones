# Presentaciones — contexto para asistentes de IA

Página web estática (GitHub Pages) para crear, presentar y animar diapositivas entre varias personas, con
datos en Firebase (Firestore + Auth anónima). Todo el código, los comentarios y la interfaz están en **español**;
responde en español y de forma organizada.

## Si la tarea es una ANIMACIÓN o un VIDEO

Lee **`herramientas/GUIA-IA.md`** antes de nada. Ahí están los tres motores (recortes planos con personajes que
hablan, collage de papel rasgado, ciudad isométrica 3D), el flujo voz → transcripción → golpes → partes JSON → MP4,
los límites de la página, los errores que ya pasaron y las preferencias de quien usa la página.
Comprobación rápida de que todo funciona: `python3 herramientas/probar_todo.py`.

## La página

- **Sin compilación**: módulos ES nativos (`import … from './x.js?v=VERSION'`). Se prueba con
  `python3 -m http.server 8000` en esta carpeta (no con doble clic).
- **Versión y caché**: cada `import`, `<script>` y `<link>` lleva `?v=VERSION` y `version.js` exporta el mismo valor.
  Si cambias cualquier archivo de la página, sube la versión en TODOS a la vez (fuera de `herramientas/`):
  `grep -rl "2026.11.29-f" --include=*.js --include=*.html . | grep -v herramientas | xargs sed -i "s/2026.11.29-f/NUEVA/g"`.
  Si mezclas versiones, la página muestra un aviso rojo.
- Archivos principales: `app.js` (rutas), `editor.js`, `store.js` (Firestore / modo local, importación en tandas),
  `slides.js` (modelo, `sanearImportado`, límites), `sanitize.js` (limpiador de HTML/CSS: la seguridad de la página),
  `stopmotion*.js` (línea de tiempo, motor de reproducción, vibración, bocas, exportar video/PNG/GIF), `README.md`.
- **Seguridad**: todo HTML que entra (pegado, importado, JSON) pasa por `sanitize.js`. No agregues vías que lo
  salten ni permitas scripts; `firebase-config.js` no es secreto (las reglas están en `firestore.rules`).
- Lienzo de 1280 × 720 px; elementos `position:absolute` con `data-t` (texto, forma, img, formula, linea, tabla, codigo).

## Probar sin tocar Firebase

`herramientas/importar.py archivo.json` abre la página en Chrome sin interfaz con los módulos de Firebase
reemplazados por `herramientas/pruebas/mock-*.js` (guardan en memoria) e importa el archivo; con `--mp4` exporta
el video con el exportador de la página. Para otras pruebas con Playwright usa `herramientas/comun/entorno.py`
(`servidor()`, `lanzar()`, `contexto_pagina()`).

## Al terminar un cambio

- Página: sube la versión, prueba en local (y con `importar.py` si toca importación o stop motion), actualiza el README.
- Herramientas: `python3 herramientas/probar_todo.py` y `python3 herramientas/generar_referencia.py`; anota los
  errores nuevos y su arreglo en `herramientas/GUIA-IA.md` §8.
