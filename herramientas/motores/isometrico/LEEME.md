# Motor «isométrico 3D» (ciudad flotante, motion graphics)

![referencia](../../referencias/isometrico.jpg)

Islas/plataformas isométricas que suben con rebote, edificios que crecen, tráfico, trenes, pórticos y una capa de
interfaz con títulos palabra por palabra, píldoras, cifras que cuentan, sellos, medidores, relojes y tortas 3D.
Se dibuja en `<canvas>` (video MP4 fluido a 24 fps) y la misma escena se puede volcar a SVG (versión para la página).

- `motor.js` — proyección `L.P(x, y, z)` (x abajo-derecha, y abajo-izquierda, z arriba; 1 unidad = 44 px × zoom),
  capas `fondo` → `suelo` → `obj` (ordenada por profundidad `prof` ≈ x + y) → `ui`; volúmenes `caja`, `prisma`,
  `cilindro`, `esfera`, `losa`, `sombra`; 2D `poly`, `elipse`, `linea`, `texto`, `rect`; curvas `eo`, `eio`, `eob`
  (rebote), `elas`; colores `PAL`, `tono`, `mezcla`; `medir()` (ancho real del texto); salidas `dibujarCanvas` y `aSVG`.
- `piezas.js` — objetos de la ciudad (`plataforma`, `calleX/Y`, `edificio`, `arbol`, `auto`, `persona`, `agua`, `isla`,
  `portico`, `tren`, `viaducto`, `satelite`, `ondas`) y piezas de interfaz animadas con firma `(L, t, t0, …)`: aparecen
  en `t0` (`titulo`, `pildora`, `cifra`, `sello`, `tachar`, `visto`, `flecha`, `reloj`, `medidor`, `barra3D`, `torta3D`).
- `escenario.js` — `escena(ini, fin, cam, (L, t) => …)`, transiciones automáticas, `AMB(t)` para el ambiente,
  `bordes()` y `conAlfa()` para que nada aparezca de golpe fuera de la plataforma.
- `lienzo.html` — página que usa `herramientas/iso.py` (fotos, video, versión para la página).

Ejemplo completo: `herramientas/ejemplos/singapur-isometrico/escenas.js`.
