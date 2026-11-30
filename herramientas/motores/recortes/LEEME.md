# Motor «recortes planos» (personajes de papel que hablan)

![referencia](../../referencias/recortes.jpg)

Papel recortado plano: colores sin contorno, sombra suave de papel (`PAPEL`, `SOMBRA`), canto iluminado
(`BISEL`), paisajes con cerros y pinos, carteleras de datos y **personajes originales** con cabeza grande que
caminan, señalan, parpadean y **mueven la boca con la voz**.

- `piezas.py` — base (cajas, textos, personajes, vehículos, fondos). `recortes.py` la importa y la reemplaza con el
  estilo plano iluminado; **usa `recortes.py`** (`from recortes import *`).
- Personajes: `pj(tipo, cx, pie, s, …)` con `tipo` en `TIPOS` (`valen`, `santi`, `profe`, `luz`, `andres`; agrega los
  tuyos copiando un dict de colores). Se apoyan en `y = pie` (`PISO_CALLE` = 628 en la calle).
  - `boca`: `'sonrisa'`, `'plana'`, `'triste'`, `'o'`, `'grande'`… o `'auto'` → tres bocas `data-boca="0|1|2"` que la
    página elige cuadro a cuadro con la pista de labios.
  - `paso` (0–3, ciclo de caminar), `brazo` (`'saluda'`, `'senala'`, `'arriba'`), `mira` (1 / −1), `parpadeo`, `salto`, `cabeza`.
  - Ojos y bocas llevan `filter:none;box-shadow:none` (con sombra parecían ojeras).
- Fondos: `paisaje()`, `cielo_campus()`, `kraft()` (cartelera de datos), `grano()` (luz y fibra encima de todo).
- Datos: `tarjeta`, `cifra`, `burbuja`, `titulo_escena`, `reloj`, `farola`, vehículos (`bus_articulado`, `bus_zonal`,
  `carro`, `bici`, `moto`).

Ejemplo completo: `herramientas/ejemplos/eod-unal-recortes/guion.py` (video de 4:54 en 4 partes, con bocas).
Para un video nuevo con estas piezas conviene el motor de golpes (`comun/golpes.py`) como en el collage: las
piezas son listas de HTML y `desplazar` las mueve. Funciones y firmas: `herramientas/REFERENCIA.md`.
