# Ejemplo: «¿Cómo se mueve la Ciudad Universitaria?» (recortes planos, 4:54)

Video de la Encuesta Origen-Destino UNAL 2026-II (Grupo 2) con cinco personajes originales que conversan, mapa de
Bogotá por localidades, barras, relojes y cifras; 12 fps, cuatro partes, bocas sincronizadas con la voz.

```bash
python3 herramientas/ejemplos/eod-unal-recortes/guion.py --pasada1             # quién habla en cada frase → hablantes.json
python3 herramientas/ejemplos/eod-unal-recortes/guion.py --audio voz.mp3       # → salida/EOD_UNAL_Parte{1..4}de4.json
```

| Parte | Empieza en el audio | Dura |
|---|---|---|
| 1 | 0:00.0 | 0:47.2 |
| 2 | 0:47.2 | 0:58.0 |
| 3 | 1:45.2 | 1:28.9 |
| 4 | 3:14.1 | 1:39.8 |

- `guion.py` — todo el video (fotogramas a mano con `F()`, `bloque()` para hablar, `caminar()`…, ajuste y sincronía).
- `frases.json` — `[inicio, fin]` de cada una de las 33 frases del audio (sacado de `transcripcion.json` y revisado a mano).
- `hablantes.json` — salida de la primera pasada (qué personaje dice cada frase).
- `narracion_tts.py` — el texto hablado de cada frase (cifras en palabras) y su duración estimada.
- `guion_elevenlabs.txt` — el guion con pausas que se usó para generar la voz (ver `herramientas/guion_voz.py`).
- `mapa_bogota.py` — mapa esquemático de Bogotá por localidades (Voronoi recortado al contorno urbano; necesita
  scipy y shapely). Reutilizable para otros videos de Bogotá.
- El audio no está en el repositorio: sin `--audio` se generan las partes igual, sin pista de labios.
