# Motor «collage de papel rasgado»

![referencia](../../referencias/collage.jpg)

Recortes con **borde rasgado** que deja ver el alma blanca del papel, sobre cartón kraft con fibra; papel
periódico, papeles con trama, títulos en **letras de rescate** (cada letra en su papelito), tiras de texto, sellos
de goma, notas a mano (Caveat) y figuras esbeltas sin boca (la voz es de un narrador).

- `recorte(x, y, w, h, color, forma, seed, rot, …)` — la pieza básica (rect, ovalo, tri o `pts` propios); `detalle`
  = SVG extra dentro (ventanas, rayas…). El borde se genera con pasos adaptativos para que el atributo `d` quede
  **por debajo de 1900 caracteres** (la página borra los de 2000+).
- Texto: `tira`, `letras_recortadas` (+ `ancho_letras` para centrar), `sello`, `nota`, `tarjeta_dato`, `cinta`.
- Escenario: `mesa_kraft`, `escenario` (cielo + suelo rasgados), `calle`, `skyline`, `mar`, `isla`, `luz()` (capa final:
  luz cálida, penumbra y fibra; va encima de cada fotograma).
- Objetos: `figura`, `auto`, `bus`, `tren`, `portico`, `reloj`, `velocimetro`, `billetes`, `fabrica`, `grua`, `casa`,
  `tortuga`, `satelite`, `ondas`, `flecha`, `tachon`, `visto`.
- Se anima con el motor de golpes (`herramientas/comun/golpes.py`): movimiento «en dos» (exp 2) y vibración 2.

Ejemplo completo: `herramientas/ejemplos/singapur-collage/guion.py` (6:19, 71 golpes anclados a la voz).
