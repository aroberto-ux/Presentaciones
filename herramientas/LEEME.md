# Herramientas de animación

Scripts para crear **videos animados sincronizados con una narración** que se importan en el modo stop motion de
la página y se exportan a MP4 (CapCut). Tres estilos con un video completo de ejemplo cada uno:

| Recortes planos (personajes que hablan) | Collage de papel rasgado | Ciudad isométrica 3D |
|---|---|---|
| ![](referencias/recortes.jpg) | ![](referencias/collage.jpg) | ![](referencias/isometrico.jpg) |

```bash
python3 -m pip install -r herramientas/requisitos.txt
python3 herramientas/probar_todo.py                       # regenera los 3 ejemplos y los prueba en la página
python3 herramientas/transcribir.py voz.mp3               # frases con su segundo de inicio
python3 herramientas/iso.py fotos herramientas/plantillas/escenas_iso.js --t 1,4,7,9
```

- **Guía completa (pensada para que una IA la retome en otra conversación):** [GUIA-IA.md](GUIA-IA.md)
- **Funciones de cada motor:** [REFERENCIA.md](REFERENCIA.md)
- Puntos de partida: [plantillas/](plantillas/) · ejemplos completos: [ejemplos/](ejemplos/)
