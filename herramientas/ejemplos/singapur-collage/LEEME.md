# Ejemplo: «Cobro por congestión en Singapur» (collage de papel rasgado, 6:19)

71 golpes anclados a la narración, 27 escenas, secciones con letras recortadas, sellos, notas a mano, figuras de
papel y una capa de luz y fibra encima de todo. 12 fps, movimiento «en dos», vibración 2.

```bash
python3 herramientas/ejemplos/singapur-collage/guion.py        # → salida/Singapur_collage_Parte{1..4}de4.json
```

| Parte | Empieza en el audio | Dura |
|---|---|---|
| 1 | 0:00.0 | 1:29.2 |
| 2 | 1:29.2 | 1:27.4 |
| 3 | 2:56.7 | 1:22.6 |
| 4 | 4:19.2 | 2:00.2 |

- `guion.py` — el video completo con el motor de golpes (`herramientas/comun/golpes.py`); cada `X.golpe(seg, 'frase', …)`
  usa el segundo de `transcripcion.txt`.
- `transcripcion.json` / `.txt` — salida de `transcribir.py` (modelo small) sobre el audio original.
