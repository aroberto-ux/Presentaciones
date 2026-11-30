// PLANTILLA · video isométrico. Pruébala con:
//   python3 herramientas/iso.py fotos herramientas/plantillas/escenas_iso.js --t 1,4,7,9
// Cada escena: escena(inicio, fin, cámara, (L, t) => { … }). Usa AMB(t) para lo que se mueve sin parar.
'use strict';
DUR = 10;   // = duración del audio

escena(0, 5, { x: 960, y: 600, s: 1.1 }, (L, t) => {
  plataforma(L, -6, -4, 12, 8);
  calleX(L, -6, 0.2, 12, 1.8);
  [[-5, -3.4, 2.4], [-2.4, -3.2, 4.2], [1.6, -3.4, 3.2], [4, 2.6, 2.2]].forEach(([x, y, h], i) =>
    edificio(L, x, y, 1.6, 1.6, h, i, { crece: seg(t, 0.3 + i * 0.15, 1.1 + i * 0.15) }));   // crecen al empezar
  for (let i = 0; i < 3; i++) {                                                               // tráfico continuo
    const x = -6 + ((i * 4 + AMB(t) * 2.5) % 12);
    auto(L, x, 1.1, AUTOS[i], 'x', { op: bordes(x, -6, 6) });
  }
  titulo(L, t, 0.4, 'Mi ciudad', 90, 160, 80, PAL.tinta);                                    // aparece en t0 = 0.4
  pildora(L, t, 2.0, 'tráfico fluido', 90, 230, 32, PAL.teal, '#fff');
});

escena(5, 10, { x: 960, y: 560, s: 1 }, (L, t) => {
  torta3D(L, 640, 520, 260, 0.45 * eo(seg(t, 5.6, 7)), PAL.teal, '#e6ecef', { grosor: 46 });
  cifra(L, t, 5.6, 1060, 340, 600, 45, ' %', 'usa transporte público', PAL.teal2, { tam: 120, h: 300 });
  sello(L, t, 8.2, '¡DATO!', 1500, 240, 52, PAL.rojo);
});
