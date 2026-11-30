# Ejemplo: «Cobro por congestión en Singapur» (ciudad isométrica 3D, 6:19)

El mismo audio que el collage, con un estilo completamente distinto: 28 escenas de islas flotantes que suben con
rebote, ciudad que crece, tráfico, trenes, pórticos, satélite, medidores, torta 3D y textos cinéticos.

```bash
H=herramientas; E=$H/ejemplos/singapur-isometrico
python3 $H/iso.py fotos  $E/escenas.js --t 5,70,120,190,268,352 --salida hoja.png
python3 $H/iso.py video  $E/escenas.js --audio voz.mp3 --salida Singapur_isometrico_24fps.mp4      # ~90 s
python3 $H/iso.py pagina $E/escenas.js --titulo "Cobro por congestión en Singapur · Parte {p} de {n} (isométrico)" \
        --salida $E/salida/Singapur_isometrico
```

| Parte (página) | Empieza en el audio | Dura |
|---|---|---|
| 1 | 0:00.0 | 1:29.3 |
| 2 | 1:29.3 | 1:27.3 |
| 3 | 2:56.7 | 1:26.7 |
| 4 | 4:23.3 | 1:55.2 |

- El MP4 (1920×1080, 24 fps) es la versión principal; las partes JSON son una versión simplificada (ambiente quieto,
  6 dibujos por segundo a 12 fps, sin acercamiento de cámara).
- Los tiempos de cada escena salen de `../singapur-collage/transcripcion.txt`.
