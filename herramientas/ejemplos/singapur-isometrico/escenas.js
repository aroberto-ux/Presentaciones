// Guion visual isométrico «Cobro por congestión en Singapur», sincronizado con el audio (segundos).
// Motor: herramientas/motores/isometrico (motor.js = proyección y volúmenes, piezas.js = objetos y textos
// animados, escenario.js = escenas y transiciones). Los tiempos salen de la transcripción del audio
// (ver ../singapur-collage/transcripcion.txt): cada escena y cada aparición está anclada a su frase.
//
//   python3 herramientas/iso.py fotos  herramientas/ejemplos/singapur-isometrico/escenas.js --t 5,70,190
//   python3 herramientas/iso.py video  herramientas/ejemplos/singapur-isometrico/escenas.js --audio voz.mp3 --salida singapur.mp4
//   python3 herramientas/iso.py pagina herramientas/ejemplos/singapur-isometrico/escenas.js \
//       --titulo "Cobro por congestión en Singapur · Parte {p} de {n} (isométrico)" --salida salida/Singapur_isometrico
'use strict';

DUR = 378.54;   // duración del audio

// ── Utilidades de este video ──
function ciudadBase(L, t, o = {}) {
  plataforma(L, -8, -6, 16, 12);
  calleX(L, -8, 1.2, 16, 1.8);
  calleY(L, -1.2, -6, 12, 1.8);
  const crec = o.crece == null ? 1 : o.crece;
  const torres = [[-7.4, -5.4, 1.6, 1.6, 4.2], [-5.2, -5.2, 1.4, 2.0, 3.0], [-3.2, -5.4, 1.6, 1.4, 5.6], [1.2, -5.4, 1.8, 1.6, 6.4], [3.6, -5.0, 1.4, 1.4, 3.6],
    [5.6, -5.4, 1.6, 2.0, 4.8], [-7.2, -2.6, 1.8, 2.6, 2.6], [-4.6, -2.4, 1.6, 2.2, 3.4], [1.4, -2.4, 2.0, 2.4, 2.8], [4.4, -2.4, 1.6, 2.2, 5.0],
    [-7.0, 3.4, 1.6, 1.6, 2.2], [-4.4, 3.6, 2.0, 1.6, 3.0], [1.6, 3.4, 1.6, 2.0, 2.4], [4.4, 3.6, 2.4, 1.6, 3.2]];
  torres.forEach(([x, y, w, d, h], i) => edificio(L, x, y, w, d, h, i, { crece: seg(crec, i * 0.04, i * 0.04 + 0.5) }));
  [[-1.8, -3.0], [0.9, 4.2], [-2.0, 4.6], [6.8, 4.8], [-0.2, -5.6]].forEach(([x, y], i) => arbol(L, x, y, 1, seg(crec, 0.5 + i * 0.05, 0.9)));
}

function autosEnFila(L, t, n, x0, y, sep, eje = 'x', o = {}) {
  for (let i = 0; i < n; i++) auto(L, eje === 'x' ? x0 + i * sep : y, eje === 'x' ? y : x0 + i * sep, AUTOS[(i + (o.k || 0)) % AUTOS.length], eje, { luces: o.luces });
}

// ── Las escenas ──

// 1 · Intro: la ciudad, el atasco y el flujo
escena(0.0, 16.99, { x: 1080, y: 620, s: 1.15 }, (L, t) => {
  ciudadBase(L, t, { crece: seg(t, 0.3, 2.4) });
  const a = AMB(t);
  if (t < 9.27) {   // los autos llegan y se trancan
    const u = eo(seg(t, 7.35, 8.8));
    for (let i = 0; i < 9; i++) { const x = lerp(-7.2 + i * 1.5 - 9, -7.2 + i * 1.5, u); auto(L, x, 2.1, AUTOS[i % 7], 'x', { luces: u > 0.95, op: bordes(x, -8.6, 8) }); }
    for (let i = 0; i < 5; i++) { const y = lerp(-5.6 + i * 1.5 - 7, -5.6 + i * 1.5, u); auto(L, -0.3, y, AUTOS[(i + 3) % 7], 'y', { luces: u > 0.95, op: bordes(y, -6.6, 6) }); }
  } else {          // fluyen
    for (let i = 0; i < 5; i++) { const x = -7.4 + ((i * 3.4 + (a - 9.27) * 3.2) % 15.4); auto(L, x, 2.1, AUTOS[i % 7], 'x', { op: bordes(x, -7.6, 8) }); }
    for (let i = 0; i < 3; i++) { const y = -5.6 + ((i * 3.9 + (a - 9.27) * 2.6) % 11.4); auto(L, -0.3, y, AUTOS[(i + 3) % 7], 'y', { op: bordes(y, -5.8, 6) }); }
  }
  titulo(L, t, 0.6, 'COBRO POR CONGESTIÓN', 90, 150, 46, PAL.teal2, { peso: 700 });
  titulo(L, t, 1.0, 'Singapur', 86, 250, 104, PAL.tinta, { peso: 800 });
  L.rect('ui', 92, 278, 360 * eo(seg(t, 1.5, 2.3)), 10, PAL.rojo, { r: 5 });
  if (t > 7.35 && t < 9.27) { pildora(L, t, 7.6, 'caos vehicular', 1340, 140, 34, PAL.rojo, '#fff', { fin: 9.1 }); }
  if (t >= 9.27) { pildora(L, t, 9.6, 'calles saturadas', 1260, 130, 30, '#ffffff', PAL.rojo); flecha(L, t, 10.6, 1440, 200, 1560, 290, PAL.tinta, { curva: -40 }); pildora(L, t, 11.4, 'modelo de eficiencia', 1330, 300, 32, PAL.teal, '#fff'); }
});

// 2 · La evolución tecnológica: tres plataformitas
escena(16.99, 21.54, { x: 960, y: 640, s: 1 }, (L, t) => {
  const pos = [[-9.5, -3], [-1.5, -3], [6.5, -3]];
  pos.forEach(([x, y], i) => {
    const u = seg(t, 17.2 + i * 0.5, 17.9 + i * 0.5);
    if (u <= 0) return;
    L.dy = (1 - eob(u)) * 300;
    plataforma(L, x, y, 5, 5, { color: ['#f2e6d8', '#e3ecef', '#dfe6fb'][i] });
    if (i === 0) { L.caja(x + 1.2, y + 1.6, 0, 2.6, 1.6, 0.08, PAL.amarillo); }
    if (i === 1) { calleY(L, x + 1.7, y, 5, 1.6); portico(L, x + 2.4, y + 1.7, 1.6); }
    if (i === 2) { const [sx, sy] = L.P(x + 2.5, y + 2.5, 3.2); satelite(L, sx - L.dx, sy - L.dy, 0.55); }
    L.dy = 0;
    const [lx, ly] = L.P(x + 5, y + 5, 0);
    pildora(L, t, 17.6 + i * 0.5, ['licencia de papel', 'pórticos ERP', 'satélite'][i], lx - 210, ly + 36, 30, '#ffffff', PAL.tinta);
  });
  titulo(L, t, 17.1, 'Una evolución tecnológica', 960, 160, 56, PAL.tinta, { al: 'center' });
});

// 3 · La frustración del atasco
escena(21.54, 28.63, { x: 1000, y: 640, s: 1.35 }, (L, t) => {
  plataforma(L, -7, -3, 14, 6);
  calleX(L, -7, -1.4, 14, 2.6);
  const a = AMB(t);
  for (let i = 0; i < 9; i++) auto(L, -6.2 + i * 1.5 + Math.sin(a * 2 + i) * 0.03, -0.75, AUTOS[(i + 2) % 7], 'x', { luces: true });
  for (let i = 0; i < 9; i++) auto(L, -6.0 + i * 1.5, 0.45, AUTOS[(i + 5) % 7], 'x', { luces: true });
  reloj(L, 1580, 230, 110, 7.5 + (a - 21.54) * 0.45);
  pildora(L, t, 22.9, '…otra hora en el trancón', 120, 140, 34, '#ffffff', PAL.tinta);
  titulo(L, t, 23.2, '¿Quién no ha estado atrapado?', 120, 290, 50, PAL.tinta);
});
escena(28.63, 30.99, { x: 960, y: 560, s: 1 }, (L, t) => {   // un problema mundial
  const r = 250, a = AMB(t) * 0.6, cx = 960, cy = 520;
  L.elipse('ui', cx + 10, cy + 16, r, r, '#1d2b36', { op: 0.12 });
  L.elipse('ui', cx, cy, r, r, PAL.agua);
  for (let k = -2; k <= 2; k++) L.elipse('ui', cx, cy + k * r * 0.33, Math.sqrt(1 - (k * 0.33) ** 2) * r, 6, null, { stroke: '#ffffff', sw: 2, op: 0.35 });
  for (let k = 0; k < 6; k++) { const f = Math.cos(a + k * Math.PI / 6); L.elipse('ui', cx, cy, Math.abs(f) * r, r, null, { stroke: '#ffffff', sw: 2, op: 0.3 }); }
  [[-0.4, -0.3, 90], [0.3, 0.1, 110], [-0.1, 0.45, 70]].forEach(([fx, fy, rr], i) => { const x = cx + Math.sin(a + i * 2) * r * 0.6 + fx * 60; L.elipse('ui', x, cy + fy * r, rr * Math.abs(Math.cos(a + i * 2)), rr * 0.6, PAL.verde, { op: Math.cos(a + i * 2) > 0 ? 1 : 0 }); });
  for (let i = 0; i < 8; i++) { const an = a * 1.6 + i * Math.PI / 4; L.rect('ui', cx + Math.cos(an) * (r + 60) - 22, cy + Math.sin(an) * (r + 60) * 0.5 - 12, 44, 24, AUTOS[i % 7], { r: 8 }); }
  titulo(L, t, 28.8, 'Un dolor de cabeza mundial', 960, 160, 54, PAL.tinta, { al: 'center' });
});

// 4 · La isla
escena(30.99, 44.08, { x: 960, y: 560, s: 1.25 }, (L, t) => {
  agua(L, -10, -8, 20, 16, AMB(t));
  isla(L, -6, -4, 12, 8, 0.7, { crece: seg(t, 31.2, 32.0) });
  [[-2, -1, 2.4], [0, 0, 3.4], [1.6, -1.2, 2.2], [-0.6, 1.4, 1.8]].forEach(([x, y, h], i) => edificio(L, x, y, 1, 1, h, i, { crece: seg(t, 31.8 + i * 0.12, 32.6 + i * 0.12), vent: '#7aa0b5' }));
  pildora(L, t, 32.2, 'una pequeña isla', 160, 760, 34, '#ffffff', PAL.tinta);
  if (t < 40.45) { const u = eob(seg(t, 33.4, 34.0)); L.texto('ui', 1500, 420, '?', 260 * u, PAL.rojo, { peso: 800, al: 'center', op: clamp(u) }); }
  titulo(L, t, 36.6, 'Una solución de hace décadas', 120, 160, 50, PAL.tinta, { fin: 40.3 });
  if (t >= 40.45) {
    const u = eob(seg(t, 40.5, 40.9));
    L.rect('ui', 1250, 330, 360 * u, 110 * u, '#f1c9a5', { r: 50 * u });
    L.rect('ui', 1250 + 120 * u, 345, 120 * u, 80 * u, '#f8e2cd', { r: 12 });
    pildora(L, t, 40.7, 'curita temporal', 1270, 480, 30, '#ffffff', PAL.tinta);
    tachar(L, t, 41.2, 1230, 300, 400, 170);
    sello(L, t, 41.8, 'POLÍTICA SUPERAUDAZ', 600, 200, 52, PAL.rojo);
  }
});

// Tarjetas de sección: número extruido en 3D
function seccion(ini, fin, num, txt, color) {
  escena(ini, fin, { x: 960, y: 540, s: 1 }, (L, t) => {
    const u = eob(seg(t, ini + 0.05, ini + 0.6));
    for (let k = 14; k >= 0; k--) L.texto('ui', 960 + k * 2.2, 580 + k * 2.2 + (1 - u) * 80, String(num).padStart(2, '0'), 280, k ? tono(color, 0.55 + 0.02 * (14 - k)) : color, { peso: 800, al: 'center', op: clamp(u) });
    L.texto('ui', 960, 300, 'SECCIÓN', 40, PAL.tinta, { peso: 700, al: 'center', op: eo(seg(t, ini + 0.2, ini + 0.6)), esp: 10 });
    titulo(L, t, ini + 0.5, txt, 960, 730, 60, PAL.tinta, { al: 'center' });
  });
}
seccion(44.08, 46.89, 1, 'El problema del tráfico', PAL.rojo);

// 5 · Años 70 (tono sepia)
escena(46.89, 51.91, { x: 960, y: 600, s: 1.1 }, (L, t) => {
  plataforma(L, -7, -4, 14, 8, { color: '#d9c7a3', lado: '#a88b62' });
  calleX(L, -7, -0.9, 14, 1.8, { color: '#6b6156' });
  [[-6, -3.6, 2, 2, 3, '#e8d9bd'], [-3, -3.6, 1.6, 2, 2.2, '#dccaa6'], [2, -3.6, 2.2, 2, 3.6, '#e8d9bd'], [5, -3.2, 1.6, 1.6, 2.4, '#cfb98f']].forEach(([x, y, w, d, h, c], i) => edificio(L, x, y, w, d, h, i, { color: c, techo: '#9c7b52', vent: '#7d6a50' }));
  for (let i = 0; i < 8; i++) auto(L, -6 + i * 1.6, 0, ['#a0522d', '#c2a26d', '#7f6a4f', '#b5651d'][i % 4], 'x', { luces: true });
  titulo(L, t, 47.0, 'Años 70', 120, 190, 96, '#7a5a2f');
  if (t > 50.6) sello(L, t, 50.72, 'INSOSTENIBLE', 1440, 220, 60, PAL.rojo);
});

// 6 · Isla con poca tierra, boom industrial, autos sin control, economía estancada
escena(51.91, 68.12, { x: 980, y: 580, s: 1.25 }, (L, t) => {
  agua(L, -10, -8, 20, 16, AMB(t));
  isla(L, -6, -4, 12, 8, 0.7);
  [[2.6, 0.2, 2.4], [3.4, -1.2, 3.2], [-4.2, 0.8, 1.8]].forEach(([x, y, h], i) => edificio(L, x, y, 1, 1, h, i + 3, { vent: '#7aa0b5' }));
  pildora(L, t, 52.2, 'escasez de tierra', 140, 150, 34, '#ffffff', PAL.tinta);
  // boom industrial: fábricas y grúas
  const fb = seg(t, 55.0, 56.2);
  [[-3.6, -1.6], [-1.4, -2.4], [1.0, -1.8]].forEach(([x, y], i) => {
    const u = seg(fb, i * 0.2, 0.6 + i * 0.2);
    if (u <= 0) return;
    edificio(L, x, y, 1.6, 1.2, 1.2, i, { color: '#cfd8dc', techo: '#90a4ae', crece: u, vent: '#607d8b' });
    L.cilindro(x + 1.2, y + 0.2, 0, 0.18, 2.4 * eob(u), PAL.rojo2);
    if (u >= 1) for (let k = 0; k < 3; k++) { const f = (AMB(t) * 0.5 + k / 3) % 1; const [hx, hy] = L.P(x + 1.2, y + 0.2, 2.6 + f * 2.2); L.elipse('obj', hx + f * 30, hy, 22 + f * 26, 18 + f * 18, '#e1e5e8', { op: 0.85 * (1 - f), prof: 999 }); }
  });
  if (fb > 0) pildora(L, t, 55.2, '¡boom industrial!', 1380, 150, 34, PAL.amarillo, PAL.tinta);
  // autos que se multiplican
  const nA = Math.floor(28 * eo(seg(t, 58.3, 62.5)));
  const rr = rnd(5);
  for (let i = 0; i < nA; i++) { const x = -4.6 + rr() * 9.6, y = -2.4 + rr() * 5.6; auto(L, x, y, AUTOS[i % 7], i % 2 ? 'x' : 'y', { s: 0.55 }); }
  if (t > 58.4) titulo(L, t, 59.0, 'autos sin control…', 120, 280, 44, PAL.rojo2);
  if (t > 61.5) titulo(L, t, 62.0, '…la economía se asfixia', 120, 345, 44, PAL.rojo2);
  if (t > 64.0) { pildora(L, t, 64.3, 'negocios estancados', 1260, 760, 32, '#ffffff', PAL.tinta); pildora(L, t, 65.6, 'combustible desperdiciado', 1180, 850, 32, PAL.tinta, '#ffffff'); }
});

// 7 · Pura matemática: el 15 % ya era asfalto; no caben más calles; gestionar la demanda
escena(68.12, 83.46, { x: 1060, y: 600, s: 1 }, (L, t) => {
  // cuadrícula 10×10 = 100 % del territorio; se pintan 15 celdas de asfalto
  plataforma(L, -5, -5, 10, 10, { color: PAL.pasto });
  const n = Math.round(15 * eo(seg(t, 70.4, 72.6)));
  for (let i = 0; i < 100; i++) {
    const x = -5 + (i % 10), y = -5 + Math.floor(i / 10);
    const es = [3, 13, 23, 33, 43, 53, 63, 73, 83, 93, 40, 41, 42, 44, 45].indexOf(i);
    const col = es >= 0 && es < n ? PAL.asfalto : (i % 2 ? PAL.pasto : PAL.pasto2);
    L.losa(x + 0.04, y + 0.04, 0.92, 0.92, col, { z: 0.01 });
  }
  titulo(L, t, 68.3, 'Pura matemática', 90, 150, 56, PAL.tinta);
  cifra(L, t, 70.4, 90, 230, 420, 15, ' %', 'de la superficie del país\nya era asfalto', PAL.rojo, { h: 250, fin: 78.3 });
  if (t > 74.58) {   // una carretera crece hasta el borde… y no hay más
    const u = eo(seg(t, 74.8, 76.0));
    L.losa(-5, 5.2, 10 * u, 1.2, PAL.asfalto, { z: 0.02 });
    pildora(L, t, 75.2, '¿más carreteras?', 1340, 160, 34, '#ffffff', PAL.tinta);
    tachar(L, t, 76.2, 1330, 130, 340, 110);
    pildora(L, t, 76.6, 'físicamente imposible', 1320, 290, 32, PAL.rojo, '#ffffff');
  }
  if (t > 78.45) {   // el gobierno
    const u = seg(t, 78.6, 79.4);
    L.dy = (1 - eob(u)) * 200;
    const gx = -12.5, gy = -1;
    plataforma(L, gx, gy, 4, 4, { color: '#e9e4d8' });
    for (let k = 0; k < 4; k++) L.caja(gx + 0.4 + k * 0.9, gy + 2.6, 0, 0.3, 0.3, 1.8, '#ffffff');
    L.caja(gx + 0.2, gy + 0.4, 0, 3.6, 2.4, 1.8, '#f4efe4');
    L.caja(gx + 0.1, gy + 0.3, 1.8, 3.8, 3.0, 0.3, PAL.rojo2);
    L.dy = 0;
    pildora(L, t, 79.2, 'el gobierno', 120, 820, 32, '#ffffff', PAL.tinta);
    pildora(L, t, 80.4, 'no más calles', 120, 900, 32, PAL.rojo, '#ffffff');
  }
});
escena(83.46, 89.21, { x: 960, y: 640, s: 1.55 }, (L, t) => {   // gestionar la demanda: una barrera que deja pasar pocos autos
  plataforma(L, -9, -3, 18, 6);
  calleX(L, -9, -0.9, 18, 1.8);
  const a = AMB(t);
  L.caja(0, -1.5, 0, 0.5, 0.5, 1.6, '#9aa7b0');
  const abre = (Math.sin(a * 2) > 0.3) ? 1 : 0;
  L.caja(0.08, -1.0, 1.25, 0.34, 2.6, 0.22, abre ? '#7df0b0' : PAL.rojo);
  const [bx, by] = L.P(0.2, -1.2, 2.2);
  L.rect('ui', bx - 70 - L.dx, by - 70 - L.dy, 140, 56, PAL.tinta, { r: 12 });
  L.texto('ui', bx, by - 30, abre ? 'PASA' : 'ALTO', 30, abre ? '#7df0b0' : '#ff6b6b', { peso: 800, al: 'center' });
  for (let i = 0; i < 4; i++) auto(L, -8 + i * 1.5, 0, AUTOS[i % 7], 'x', { luces: true });
  { const x = 2.5 + ((a * 1.6) % 6); auto(L, x, 0, PAL.teal, 'x', { op: bordes(x, 2.3, 9) }); }
  titulo(L, t, 83.6, 'Gestionar la demanda', 960, 170, 60, PAL.tinta, { al: 'center' });
  pildora(L, t, 85.0, 'controlar cuántos vehículos usan las vías', 600, 860, 30, '#ffffff', PAL.tinta);
});

seccion(89.21, 93.03, 2, 'La primera solución', PAL.teal);

// 8 · El comité de 1974, 1975 primero del mundo, 1989 también en la tarde
function calendario(L, t, cx, cy, años, tiempos) {
  let idx = 0; tiempos.forEach((tt, i) => { if (t >= tt) idx = i; });
  const flip = seg(t, tiempos[idx], tiempos[idx] + 0.35);
  tarjeta(L, cx - 150, cy - 110, 300, 230);
  L.rect('ui', cx - 150, cy - 110, 300, 60, PAL.rojo, { r: 22 });
  L.rect('ui', cx - 150, cy - 80, 300, 30, PAL.rojo);
  const k = flip < 1 ? Math.abs(Math.cos(flip * Math.PI)) : 1;
  const txt = flip < 0.5 && idx > 0 ? años[idx - 1] : años[idx];
  L.texto('ui', cx, cy + 70 - (1 - k) * 20, txt, 110 * Math.max(0.15, k), PAL.tinta, { peso: 800, al: 'center' });
}
escena(93.03, 111.66, { x: 1040, y: 600, s: 1.55 }, (L, t) => {
  plataforma(L, -5, -4, 10, 8, { color: '#efe9dd', lado: '#bda57f' });
  L.caja(-2.6, -1.4, 0.8, 5.2, 2.2, 0.18, '#a97c50');
  [[-2.4, -1.2], [2.3, -1.2], [-2.4, 0.6], [2.3, 0.6]].forEach(([x, y]) => L.caja(x, y, 0, 0.2, 0.2, 0.8, '#8a6440'));
  const gente = [[-3.4, -0.4, PAL.teal], [3.6, -0.6, PAL.rojo], [-1.0, -2.6, PAL.amarillo], [1.4, -2.6, PAL.navy], [0, 2.6, PAL.naranja]];
  gente.forEach(([x, y, c], i) => { const u = seg(t, 93.2 + i * 0.12, 93.8 + i * 0.12); if (u > 0) persona(L, x, y, c, { s: 1.6, salto: (1 - eob(u)) * 2 + (t > 98.6 && t < 100 ? Math.abs(Math.sin((t - 98.6) * 9)) * 0.25 : 0) }); });
  L.caja(-0.6, -0.8, 0.98, 1.2, 0.8, 0.04, '#ffffff');
  titulo(L, t, 93.2, 'Actuaron rapidísimo', 90, 150, 52, PAL.tinta, { fin: 104.0 });
  calendario(L, t, 1560, 300, ['1974', '1975', '1989'], [94.76, 98.59, 106.37]);
  pildora(L, t, 95.3, 'un comité arma la política', 90, 250, 30, '#ffffff', PAL.tinta, { fin: 98.4 });
  if (t > 99.9) sello(L, t, 100.1, '¡PRIMERO DEL MUNDO!', 560, 280, 46, PAL.teal2);
  if (t > 104.14) {
    reloj(L, 220, 820, 90, 8 + seg(t, 104.3, 106) * 0.5);
    pildora(L, t, 104.5, 'mañana', 140, 930, 28, PAL.amarillo, PAL.tinta);
    reloj(L, 460, 820, 90, 17.5 + seg(t, 106.4, 108) * 0.5, { color: '#ffe8cc', op: eo(seg(t, 106.4, 106.9)) });
    pildora(L, t, 106.8, '+ tarde', 400, 930, 28, PAL.naranja, '#ffffff');
  }
});

// 9 · Sin computadoras: ALS manual
escena(111.66, 119.18, { x: 960, y: 560, s: 1 }, (L, t) => {
  const u = eob(seg(t, 111.8, 112.4));
  L.rect('ui', 760, 300 + (1 - u) * 80, 400, 260, '#c9d3d8', { r: 24, op: clamp(u) });
  L.rect('ui', 784, 324 + (1 - u) * 80, 352, 200, PAL.navy, { r: 12, op: clamp(u) });
  L.rect('ui', 910, 560 + (1 - u) * 80, 100, 40, '#9aa7b0', { op: clamp(u) });
  tachar(L, t, 113.0, 720, 270, 480, 360);
  titulo(L, t, 111.8, '¿Sin computadoras?', 960, 200, 56, PAL.tinta, { al: 'center' });
  pildora(L, t, 114.8, 'Area Licensing Scheme · ALS', 620, 720, 40, PAL.teal, '#ffffff');
  if (t > 117.6) sello(L, t, 117.7, '100 % MANUAL', 1500, 430, 50, PAL.rojo);
});

// 10 · La licencia de papel (S$3/día) y los autos compartidos (4+ gratis)
escena(119.18, 134.30, { x: 900, y: 600, s: 1.7 }, (L, t) => {
  plataforma(L, -8, -3, 16, 6);
  calleX(L, -8, -0.9, 16, 1.8);
  // límite de la zona central
  for (let k = 0; k < 6; k++) L.caja(1.8, -2.8 + k * 0.9, 0, 0.16, 0.16, 0.9, k % 2 ? '#ffffff' : PAL.rojo);
  L.losa(2.1, -3, 5.9, 6, PAL.rojo, { op: 0.08, z: 0.03 });
  const x1 = lerp(-9.5, -1.4, eo(seg(t, 119.5, 121.0)));
  const x2 = lerp(-1.4, 4.4, eio(seg(t, 123.5, 125.3)));
  if (t < 126.26) auto(L, t < 123.5 ? x1 : x2, 0, PAL.azul, 'x', { s: 1.2, op: bordes(x1, -9.2, 9) });
  else {
    const x = lerp(-9.5, 3.0, eo(seg(t, 126.4, 128.0)));
    auto(L, x, 0, PAL.naranja, 'x', { s: 1.3, op: bordes(x, -9.2, 9) });
    if (x > -8) for (let i = 0; i < 4; i++) L.esfera(x - 0.42 + i * 0.28, -0.05, 1.18, 0.17, ['#e9b993', '#b9805a', '#7c4f35', '#f1c9a5'][i], { prof: x + 50 });
  }
  if (t < 126.26) {   // la licencia de papel
    const u = eob(seg(t, 120.4, 120.9));
    if (u > 0) {
      tarjeta(L, 1340, 140 + (1 - u) * 60, 440, 280, { color: PAL.amarillo, op: clamp(u) });
      L.texto('ui', 1560, 215 + (1 - u) * 60, 'LICENCIA DE ÁREA', 32, PAL.tinta, { peso: 700, al: 'center', op: clamp(u), esp: 2 });
      L.texto('ui', 1560, 330 + (1 - u) * 60, 'S$3', 120, PAL.rojo2, { peso: 800, al: 'center', op: clamp(u) });
      L.texto('ui', 1560, 390 + (1 - u) * 60, 'por día · hora pico', 30, PAL.tinta, { peso: 500, al: 'center', op: clamp(u) });
    }
    pildora(L, t, 121.6, 'zona central', 120, 160, 34, PAL.rojo, '#ffffff');
  } else {
    sello(L, t, 129.0, '4+ PERSONAS = GRATIS', 1380, 240, 48, PAL.teal2);
    pildora(L, t, 130.9, 'viajes compartidos', 1220, 380, 36, PAL.teal, '#ffffff');
  }
});

// 11 · El resultado: −45 %, menos accidentes y contaminación, éxito total
escena(134.30, 152.34, { x: 1050, y: 640, s: 1.05 }, (L, t) => {
  plataforma(L, -4, -3, 8, 6, { color: '#eef1f3', lado: '#b8c2c8' });
  const caida = eo(seg(t, 139.8, 141.4));
  L.caja(-3, -1.2, 0, 2, 2, 6, '#9aa7b0');
  L.caja(1, -1.2, 0, 2, 2, 6 * (1 - 0.45 * caida), PAL.teal);
  L.texto('ui', 0, 0, '', 1, '#000');
  const [ax, ay] = L.P(-2, 0.8, 0), [bx, by] = L.P(2, 0.8, 0);
  pildora(L, t, 137.0, 'antes', ax - 130, ay + 40, 30, '#ffffff', PAL.tinta);
  pildora(L, t, 139.9, 'después', bx - 70, by + 40, 30, PAL.teal, '#ffffff');
  titulo(L, t, 134.4, 'Resultado instantáneo', 90, 150, 54, PAL.tinta);
  cifra(L, t, 136.7, 90, 220, 440, 45, ' %', 'menos tráfico entrando\na la zona restringida', PAL.rojo, { prefijo: '−', tam: 120, h: 280 });
  if (t > 144.98) {
    pildora(L, t, 145.4, 'menos accidentes', 1340, 250, 32, '#ffffff', PAL.tinta);
    pildora(L, t, 147.9, 'menos contaminación', 1340, 340, 32, '#ffffff', PAL.tinta);
    sello(L, t, 150.5, 'ÉXITO TOTAL', 1520, 520, 60, PAL.verde);
  }
});

seccion(152.34, 155.94, 3, 'El salto tecnológico', PAL.azul);

// 12 · El papelito se rompe; 1998 nace el ERP
escena(155.94, 162.42, { x: 960, y: 540, s: 1 }, (L, t) => {
  if (t < 158.45) {
    const g = eo(seg(t, 156.6, 157.8));
    L.poly('ui', [[760 - g * 60, 340 + g * 120], [960 - g * 40, 340 + g * 150], [940 - g * 40, 600 + g * 190], [760 - g * 60, 600 + g * 160]], PAL.amarillo, { op: 1 - g * 0.6 });
    L.poly('ui', [[960 + g * 40, 340 + g * 180], [1160 + g * 60, 340 + g * 140], [1160 + g * 60, 600 + g * 170], [940 + g * 40, 600 + g * 210]], PAL.amarillo, { op: 1 - g * 0.6 });
    titulo(L, t, 156.1, 'El papelito quedó obsoleto', 960, 220, 54, PAL.tinta, { al: 'center' });
  } else {
    calendario(L, t, 960, 330, ['1998'], [158.5]);
    titulo(L, t, 159.2, 'ERP', 960, 650, 150, PAL.azul, { al: 'center' });
    titulo(L, t, 160.2, 'Electronic Road Pricing', 960, 740, 48, PAL.tinta, { al: 'center', peso: 600 });
  }
});

// 13 · Pórticos, dispositivo con tarjeta; cobro sin frenar
escena(162.42, 176.64, { x: 960, y: 640, s: 1.55 }, (L, t) => {
  plataforma(L, -9, -3.5, 18, 7);
  calleX(L, -9, -1.6, 18, 3.2);
  portico(L, 0, -1.6, 3.2, { crece: seg(t, 162.6, 163.6) });
  const a = AMB(t);
  if (t < 169.71) {
    { const x = lerp(-10, -4, eo(seg(t, 165.1, 166.5))); auto(L, x, -0.8, PAL.rojo, 'x', { s: 1.15, dispositivo: true, op: bordes(x, -9.6, 9) }); }
    if (t > 165.8) {
      tarjeta(L, 1320, 150, 480, 300);
      L.rect('ui', 1370, 210, 200, 130, PAL.tinta, { r: 14 }); L.rect('ui', 1395, 235, 120, 50, PAL.verde, { r: 6 });
      L.rect('ui', 1600, 220, 140, 90, PAL.celeste, { r: 12 }); L.rect('ui', 1620, 245, 34, 26, PAL.amarillo, { r: 4 });
      L.texto('ui', 1560, 410, 'dispositivo + tarjeta inteligente', 28, PAL.tinta, { peso: 600, al: 'center' });
    }
    titulo(L, t, 162.6, 'Pórticos sobre las avenidas', 90, 150, 50, PAL.tinta);
  } else {
    for (let i = 0; i < 4; i++) {
      const x = -9 + ((i * 4.6 + (t - 169.71) * 5.5) % 19);
      auto(L, x, i % 2 ? -0.8 : 0.8, AUTOS[i % 7], 'x', { s: 1.1, dispositivo: true, op: bordes(x, -9, 9.6) });
      if (x > -0.6 && x < 0.9) { const [px, py] = L.P(0, -0.8, 2.6); ondas(L, px, py, a, { r: 110 }); pildora(L, t, t - 0.01, '− S$', px + 60, py - 120, 30, PAL.amarillo, PAL.tinta); }
    }
    titulo(L, t, 169.8, 'Cobro inalámbrico', 90, 150, 54, PAL.tinta);
    if (t > 172.8) pildora(L, t, 172.9, 'a velocidad de autopista', 90, 230, 32, '#ffffff', PAL.tinta);
    if (t > 174.5) sello(L, t, 174.6, 'CERO FRENADAS', 1520, 230, 52, PAL.teal2);
  }
});

// 14 · Precio dinámico: tablero, camión vs auto, cada 3 meses, 45–65 km/h, pagas pero ganas
escena(176.64, 198.13, { x: 960, y: 620, s: 1 }, (L, t) => {
  if (t < 181.48) {
    const u = eob(seg(t, 176.8, 177.4));
    L.rect('ui', 660, 280 + (1 - u) * 60, 600, 360, PAL.tinta, { r: 28, op: clamp(u) });
    L.texto('ui', 960, 350 + (1 - u) * 60, 'TARIFA AHORA', 34, PAL.amarillo, { peso: 700, al: 'center', op: clamp(u), esp: 4 });
    const precios = ['$', '$$', '$$$', '$$', '$'];
    L.texto('ui', 960, 540 + (1 - u) * 60, precios[Math.floor(AMB(t) * 1.5) % 5], 170, '#7df0b0', { peso: 800, al: 'center', op: clamp(u) });
    titulo(L, t, 176.9, 'La magia: lógica dinámica', 960, 170, 54, PAL.tinta, { al: 'center' });
    if (t > 180.1) pildora(L, t, 180.2, 'el precio no es fijo', 760, 720, 36, PAL.rojo, '#ffffff');
  } else if (t < 184.85) {
    L.cam.s = 1.6; L.cam.y = 640;
    plataforma(L, -8, -3, 16, 6);
    calleX(L, -8, -0.9, 16, 1.8);
    const u = eo(seg(t, 181.6, 182.8));
    const cx = lerp(-10, -3.5, u), ax2 = lerp(10, 3.5, u);
    conAlfa(L, bordes(cx, -10.2, 9, 1.2), () => { L.sombra(cx - 1.3, -0.4, 2.6, 0.9); L.caja(cx - 1.3, -0.45, 0.2, 2.0, 0.9, 1.1, PAL.navy); L.caja(cx + 0.7, -0.45, 0.2, 0.7, 0.9, 0.8, PAL.azul); });
    auto(L, ax2, 0, PAL.amarillo, 'x', { op: bordes(ax2, -9, 9.6) });
    const [ax, ay] = L.P(cx, 0, 1.6), [bx, by] = L.P(ax2, 0, 1.2);
    pildora(L, t, 182.6, '$$$', ax - 70, ay - 150, 46, PAL.rojo, '#ffffff');
    pildora(L, t, 182.9, '$', bx - 40, by - 140, 46, PAL.verde, '#ffffff');
    titulo(L, t, 181.6, 'Más grande, más paga', 90, 150, 52, PAL.tinta);
    pildora(L, t, 183.3, 'más tráfico = tarifa más alta', 90, 230, 30, '#ffffff', PAL.tinta);
  } else if (t < 187.99) {
    tarjeta(L, 660, 250, 600, 440);
    L.rect('ui', 660, 250, 600, 80, PAL.rojo, { r: 22 }); L.rect('ui', 660, 290, 600, 40, PAL.rojo);
    L.texto('ui', 960, 310, 'UN AÑO', 36, '#ffffff', { peso: 700, al: 'center', esp: 4 });
    for (let i = 0; i < 12; i++) { const x = 700 + (i % 4) * 136, y = 360 + Math.floor(i / 4) * 100; L.rect('ui', x, y, 112, 76, '#eef2f4', { r: 10 }); }
    for (let q = 0; q < 4; q++) { const u = eo(seg(t, 185.2 + q * 0.35, 185.6 + q * 0.35)); const i = q * 3 + 2; const x = 756 + (i % 4) * 136, y = 398 + Math.floor(i / 4) * 100; L.elipse('ui', x, y, 64 * u, 46 * u, null, { stroke: PAL.rojo, sw: 7, op: clamp(u) }); }
    titulo(L, t, 185.0, 'Se revisan cada 3 meses', 960, 170, 54, PAL.tinta, { al: 'center' });
  } else if (t < 194.32) {
    const v = lerp(0, 55, eob(seg(t, 188.3, 189.6)));
    medidor(L, 960, 700, 330, v, 100, { banda: [45, 65], paso: 10, texto: Math.round(v) + ' km/h' });
    titulo(L, t, 188.1, 'Velocidad fluida garantizada', 960, 170, 54, PAL.tinta, { al: 'center' });
    pildora(L, t, 191.4, 'entre 45 y 65 km/h', 790, 760, 40, PAL.verde, '#ffffff');
  } else {
    const inc = Math.sin(seg(t, 194.6, 196.4) * Math.PI) * 0.0 + (1 - eo(seg(t, 194.6, 196.0))) * -0.12;
    L.rect('ui', 945, 380, 30, 380, PAL.navy, { r: 8 });
    L.poly('ui', [[620, 400 - inc * 300], [1300, 400 + inc * 300], [1300, 420 + inc * 300], [620, 420 - inc * 300]], PAL.navy);
    L.elipse('ui', 690, 330 - inc * 300, 70, 70, PAL.amarillo); L.texto('ui', 690, 360 - inc * 300, '$', 80, PAL.tinta, { peso: 800, al: 'center' });
    reloj(L, 1230, 330 + inc * 300, 70, 9.2);
    pildora(L, t, 195.2, 'pagas', 610, 470, 32, '#ffffff', PAL.tinta);
    pildora(L, t, 195.8, 'ganas tiempo', 1130, 470, 32, PAL.verde, '#ffffff');
    titulo(L, t, 194.5, 'El beneficio es real', 960, 200, 56, PAL.tinta, { al: 'center' });
  }
});

// 15 · ERP 2.0 satelital, información en tiempo real, peajes + parqueo
escena(198.13, 216.53, { x: 960, y: 680, s: 1.5 }, (L, t) => {
  if (t < 208.86) {
    plataforma(L, -9, -3.5, 18, 7);
    calleX(L, -9, -1.6, 18, 3.2);
    const baja = eo(seg(t, 206.0, 207.4));
    if (baja < 1) portico(L, 0, -1.6, 3.2, { crece: 1 - baja, op: 1 - baja * 0.5 });
    for (let i = 0; i < 3; i++) { const x = -9 + ((i * 6 + (AMB(t) - 198) * 3.2) % 19); auto(L, x, i % 2 ? -0.8 : 0.8, AUTOS[i + 2], 'x', { dispositivo: true, op: bordes(x, -9, 9.6) }); }
    titulo(L, t, 198.3, 'ERP 2.0', 90, 190, 110, PAL.azul);
    if (t > 203.38) {
      const u = eo(seg(t, 203.5, 204.6));
      const sx = lerp(2100, 1500, u), sy = 230 + Math.sin(AMB(t)) * 10;
      satelite(L, sx, sy, 0.9, 0.12);
      ondas(L, sx, sy + 120, AMB(t), { r: 160, achata: 0.45, op: u });
      pildora(L, t, 204.0, 'sistema satelital', 90, 290, 34, PAL.azul, '#ffffff');
      if (t > 205.88) pildora(L, t, 206.0, 'adiós a los pórticos', 90, 370, 32, '#ffffff', PAL.tinta);
    }
  } else if (t < 211.35) {
    const u = eob(seg(t, 209.0, 209.6));
    L.rect('ui', 460, 280 + (1 - u) * 60, 1000, 500, PAL.tinta, { r: 36, op: clamp(u) });
    L.rect('ui', 490, 310 + (1 - u) * 60, 940, 440, '#18324a', { r: 22, op: clamp(u) });
    const pts = []; for (let k = 0; k <= 40; k++) pts.push(L.P2(530 + k * 21.5, 640 - Math.sin(k / 5) * 70 - k * 5));
    L.linea('ui', trazo(pts, eo(seg(t, 209.5, 210.6))), '#7df0b0', 12);
    L.texto('ui', 540, 380 + (1 - u) * 60, 'Tarifa en vivo · ruta sugerida', 36, PAL.amarillo, { peso: 700, op: clamp(u) });
    titulo(L, t, 209.0, 'Información en tiempo real', 960, 180, 54, PAL.tinta, { al: 'center' });
  } else {
    const u = eo(seg(t, 211.5, 212.6)), junta = eo(seg(t, 213.4, 214.4));
    const xa = lerp(300, 760 - junta * 120, u), xb = lerp(1620, 1160 + junta * 120, u);
    tarjeta(L, xa - 130, 360, 260, 260, { color: PAL.azul }); L.texto('ui', xa, 520, 'peaje', 48, '#ffffff', { peso: 700, al: 'center' });
    tarjeta(L, xb - 130, 360, 260, 260, { color: PAL.teal }); L.texto('ui', xb, 560, 'P', 170, '#ffffff', { peso: 800, al: 'center' });
    L.texto('ui', 960, 540, '+', 120, PAL.tinta, { peso: 800, al: 'center', op: 1 - junta });
    if (junta > 0.5) visto(L, t, 214.2, 960, 490, 1.1);
    titulo(L, t, 211.5, 'Un solo ecosistema', 960, 220, 56, PAL.tinta, { al: 'center' });
  }
});

seccion(216.53, 219.86, 4, 'El impacto en números', PAL.naranja);

// 16 · Velocidades: 11 mph (tortuga) → 30–40 mph
function tortuga(L, x, y, k) {
  L.sombra(x - 0.6, y - 0.4, 1.2, 0.8);
  [[-0.35, -0.25], [0.35, -0.25], [-0.35, 0.25], [0.35, 0.25]].forEach(([dx, dy], i) => L.cilindro(x + dx + (i % 2 ? 0.04 : -0.04) * Math.sin(k), y + dy, 0, 0.1, 0.22, '#7cc08a'));
  L.esfera(x + 0.62, y + 0.1, 0.32, 0.18, '#7cc08a');
  L.cilindro(x, y, 0.18, 0.5, 0.22, PAL.verde);
  L.esfera(x, y, 0.42, 0.42, PAL.teal2);
}
escena(219.86, 239.28, { x: 1000, y: 800, s: 0.95 }, (L, t) => {
  plataforma(L, -9, -2, 18, 4);
  calleX(L, -9, -0.9, 18, 1.8);
  titulo(L, t, 220.0, 'Un contraste abismal', 960, 140, 56, PAL.tinta, { al: 'center' });
  if (t > 223.06) {
    const v = lerp(0, 11, eo(seg(t, 225.3, 226.4)));
    medidor(L, 480, 470, 200, v, 80, { paso: 10, texto: Math.round(v) + ' mph' });
    pildora(L, t, 225.6, 'antes del cobro', 345, 575, 30, PAL.rojo, '#ffffff');
    if (t > 229.4) tortuga(L, lerp(-8, -4, seg(AMB(t), 229.6, 238)), 0, AMB(t) * 6);
  }
  if (t > 231.35) {
    const v = lerp(0, 35, eob(seg(t, 232.6, 233.8)));
    medidor(L, 1440, 470, 200, v, 80, { paso: 10, banda: [30, 40], texto: Math.round(v) + ' mph' });
    pildora(L, t, 233.0, 'hoy, con ERP', 1340, 575, 30, PAL.verde, '#ffffff');
    { const x = lerp(-9, 9.6, ((AMB(t) - 233) * 0.35) % 1); auto(L, x, 0, PAL.azul, 'x', { s: 1.1, op: bordes(x, -9.2, 9.6) }); }
  }
});

// 17 · 65 % en transporte público; trenes y buses; dejar el auto en casa
escena(239.28, 246.51, { x: 960, y: 560, s: 1 }, (L, t) => {
  torta3D(L, 620, 520, 300, 0.65 * eo(seg(t, 241.6, 243.4)), PAL.teal, '#e6ecef', { grosor: 50 });
  titulo(L, t, 239.4, 'Un dato contundente', 960, 160, 56, PAL.tinta, { al: 'center' });
  cifra(L, t, 241.6, 1100, 330, 640, 65, ' %', 'de quienes van al centro\nusan transporte público', PAL.teal2, { tam: 140, h: 320 });
});
escena(246.51, 255.09, { x: 960, y: 640, s: 1 }, (L, t) => {
  ciudadBase(L, t);
  viaducto(L, -8, 1.6, 16, 2.6);
  { const x = lerp(-14, 10, ((AMB(t) - 247.7) * 0.11) % 1); conAlfa(L, bordes(x, -10, 12, 1.5), () => tren(L, x, 1.6, 2.6, 3, { prof: 40 })); }
  for (let i = 0; i < 2; i++) { const x = -8 + ((i * 8 + (AMB(t) - 246) * 2.2) % 17); conAlfa(L, bordes(x, -7.8, 9), () => { L.sombra(x - 1.4, -0.6, 2.8, 1); L.caja(x - 1.4, -0.4, 0.2, 2.8, 1.0, 1.1, PAL.verde, { ventanas: [5, 1, '#dff3fb'] }); }); }
  titulo(L, t, 247.0, 'Trenes y buses de primer nivel', 90, 150, 50, PAL.tinta);
  pildora(L, t, 249.0, 'inversión masiva', 90, 230, 32, PAL.amarillo, PAL.tinta);
});
escena(255.09, 259.26, { x: 960, y: 620, s: 1.15 }, (L, t) => {
  plataforma(L, -8, -3, 16, 6);
  calleX(L, -8, 1.0, 16, 1.6);
  L.caja(-7, -2.5, 0, 2.6, 2.4, 1.8, '#f7f3ea', { ventanas: [3, 2, '#7aa0b5'] });
  L.prisma([[-7.1, -2.6], [-4.3, -2.6], [-4.3, -0.0], [-7.1, -0.0]], 1.8, 0.8, PAL.rojo2);
  auto(L, -5.6, 0.4, PAL.rosa || '#e79aa0', 'x');
  L.caja(4, -2.6, 0, 3, 2.4, 2.2, PAL.rojo, { ventanas: [3, 2, '#ffffff'] });
  const [ex, ey] = L.P(5.5, -1.4, 2.6); pildora(L, t, 255.4, 'estación', ex - 90, ey - 110, 30, '#ffffff', PAL.tinta);
  const f = seg(t, 255.6, 258.8);
  persona(L, lerp(-4, 3.4, f), -0.6, PAL.naranja, { salto: Math.abs(Math.sin(f * 30)) * 0.08 });
  titulo(L, t, 255.3, 'Dejar el auto en casa', 90, 150, 52, PAL.tinta);
});

seccion(259.26, 263.21, 5, 'Dinero, política y aceptación', PAL.morado);

// 18 · Las cuentas: 125, 25 y 100 millones; gestionar, no recaudar
escena(263.21, 285.85, { x: 960, y: 860, s: 0.95 }, (L, t) => {
  if (t < 277.32) {
    plataforma(L, -6, -3, 12, 6, { color: '#eef1f3', lado: '#b8c2c8' });
    const pila = (x, y, alto, c) => { const n = Math.round(alto / 0.25); for (let k = 0; k < n; k++) L.caja(x, y, k * 0.25, 1.6, 1.0, 0.22, c, { cTop: tono(c, 1.1), prof: x + y + k * 0.01 }); };
    pila(-4.5, -0.6, 7.5 * eo(seg(t, 267.4, 269.0)), PAL.verde);
    if (t > 270.94) pila(-1.0, -0.6, 1.5 * eo(seg(t, 271.1, 272.0)), PAL.rojo);
    if (t > 273.89) pila(2.6, -0.6, 6.0 * eo(seg(t, 274.0, 275.4)), PAL.azul);
    titulo(L, t, 263.4, 'Sumamente rentable', 90, 140, 54, PAL.tinta);
    cifra(L, t, 267.4, 70, 210, 480, 125, ' M', 'ingresos brutos al año', PAL.verde, { prefijo: 'US$', tam: 68, h: 180 });
    cifra(L, t, 271.1, 720, 210, 480, 25, ' M', 'cuesta operarlo', PAL.rojo, { prefijo: 'US$', tam: 68, h: 180 });
    cifra(L, t, 274.0, 1370, 210, 480, 100, ' M', 'de superávit', PAL.azul, { prefijo: 'US$', tam: 68, h: 180 });
  } else {
    // cono (gestionar) vs alcancía (recaudar)
    const u = eob(seg(t, 277.5, 278.1));
    L.poly('ui', [[560, 700], [660, 380 + (1 - u) * 80], [760, 700]], PAL.naranja, { op: clamp(u) });
    L.rect('ui', 600, 520 + (1 - u) * 40, 120, 40, '#ffffff', { op: clamp(u) });
    L.rect('ui', 520, 690, 280, 40, PAL.naranja, { r: 10, op: clamp(u) });
    [[1190, 650], [1250, 670], [1350, 670], [1410, 650]].forEach(([x, y]) => L.rect('ui', x - 18, y - 10, 36, 50 * u, '#e48d9c', { r: 8, op: clamp(u) }));
    L.poly('ui', [[1180, 450], [1215, 400], [1240, 460]], '#e48d9c', { op: clamp(u) });
    L.elipse('ui', 1300, 560, 190 * u, 140 * u, '#f3a6b3', { op: clamp(u) });
    L.elipse('ui', 1110, 570, 40 * u, 48 * u, '#e48d9c', { op: clamp(u) });
    L.elipse('ui', 1100, 556, 6, 9, '#b25d6d', { op: clamp(u) }); L.elipse('ui', 1100, 584, 6, 9, '#b25d6d', { op: clamp(u) });
    L.elipse('ui', 1200, 520, 10, 12, PAL.tinta, { op: clamp(u) });
    L.rect('ui', 1270, 430, 60, 14, PAL.tinta, { r: 6, op: clamp(u) });
    pildora(L, t, 278.4, 'gestionar el tráfico', 470, 780, 32, PAL.teal, '#ffffff');
    pildora(L, t, 279.6, 'recaudar', 1220, 780, 32, '#ffffff', PAL.tinta);
    tachar(L, t, 280.4, 1100, 400, 400, 330);
    titulo(L, t, 277.5, 'El objetivo oficial', 960, 200, 54, PAL.tinta, { al: 'center' });
    if (t > 282.6) sello(L, t, 282.8, 'FINANZAS SÓLIDAS', 960, 320, 50, PAL.azul);
  }
});

// 19 · El acuerdo ciudadano: neutral, descuentos, de tener a usar
escena(285.85, 308.18, { x: 960, y: 620, s: 1 }, (L, t) => {
  if (t < 291.70) {
    const u = eo(seg(t, 289.1, 290.0));
    L.rect('ui', lerp(-700, 420, u), 480, 520, 110, PAL.azul, { r: 50 });
    L.rect('ui', lerp(2620, 980, u), 480, 520, 110, PAL.rojo, { r: 50 });
    const ap = t > 290 ? Math.sin((t - 290) * 7) * 10 * (1 - seg(t, 290, 291.4)) : 0;
    L.elipse('ui', lerp(-200, 900, u), 535 + ap, 90, 70, '#e9b993'); L.elipse('ui', lerp(2720, 1020, u), 535 + ap, 90, 70, '#b9805a');
    titulo(L, t, 286.3, '¿Cómo lo aceptó la gente?', 960, 200, 56, PAL.tinta, { al: 'center' });
    pildora(L, t, 289.6, 'un gran acuerdo ciudadano', 690, 720, 38, PAL.amarillo, PAL.tinta);
  } else if (t < 297.48) {
    const inc = (1 - eob(seg(t, 291.9, 293.0))) * 0.15;
    L.rect('ui', 945, 380, 30, 380, PAL.navy, { r: 8 });
    L.poly('ui', [[600, 400 + inc * 300], [1320, 400 - inc * 300], [1320, 420 - inc * 300], [600, 420 + inc * 300]], PAL.navy);
    tarjeta(L, 560, 300 + inc * 300, 260, 90, { color: PAL.verde }); L.texto('ui', 690, 358 + inc * 300, 'ingresos', 34, '#ffffff', { peso: 700, al: 'center' });
    tarjeta(L, 1100, 300 - inc * 300, 260, 90, { color: PAL.azul }); L.texto('ui', 1230, 358 - inc * 300, 'devueltos', 34, '#ffffff', { peso: 700, al: 'center' });
    titulo(L, t, 291.9, 'Financieramente neutral', 960, 200, 56, PAL.tinta, { al: 'center' });
  } else if (t < 301.87) {
    tarjeta(L, 660, 230, 600, 560);
    L.texto('ui', 960, 310, 'IMPUESTO DE REGISTRO', 34, PAL.tinta, { peso: 700, al: 'center', esp: 2 });
    for (let k = 0; k < 7; k++) L.rect('ui', 720, 360 + k * 52, 480 * (0.6 + (k * 37 % 40) / 100), 16, '#dde3e6', { r: 8 });
    sello(L, t, 298.6, '− DESCUENTO', 1180, 640, 52, PAL.verde);
  } else {
    const u = eo(seg(t, 302.0, 302.8)), v = eo(seg(t, 304.8, 305.6));
    tarjeta(L, 200, 300 + (1 - u) * 60, 620, 460, { op: u, franja: PAL.rojo });
    L.texto('ui', 510, 380 + (1 - u) * 60, 'ANTES', 44, PAL.rojo, { peso: 800, al: 'center', op: u, esp: 4 });
    L.texto('ui', 510, 470 + (1 - u) * 60, 'pagar caro por', 40, PAL.tinta, { peso: 500, al: 'center', op: u });
    L.texto('ui', 510, 540 + (1 - u) * 60, 'TENER un auto', 56, PAL.tinta, { peso: 800, al: 'center', op: u });
    L.texto('ui', 510, 660 + (1 - u) * 60, '$$$', 70, PAL.rojo, { peso: 800, al: 'center', op: u });
    flecha(L, t, 304.4, 840, 520, 1080, 520, PAL.tinta, { curva: 60 });
    tarjeta(L, 1100, 300 + (1 - v) * 60, 620, 460, { op: v, franja: PAL.teal });
    L.texto('ui', 1410, 380 + (1 - v) * 60, 'AHORA', 44, PAL.teal2, { peso: 800, al: 'center', op: v, esp: 4 });
    L.texto('ui', 1410, 470 + (1 - v) * 60, 'pagar por', 40, PAL.tinta, { peso: 500, al: 'center', op: v });
    L.texto('ui', 1410, 540 + (1 - v) * 60, 'USARLO', 56, PAL.tinta, { peso: 800, al: 'center', op: v });
    L.texto('ui', 1410, 610 + (1 - v) * 60, 'donde hay congestión', 34, PAL.tinta, { peso: 500, al: 'center', op: v });
    L.texto('ui', 1410, 690 + (1 - v) * 60, '$', 70, PAL.teal2, { peso: 800, al: 'center', op: v });
  }
});

// 20 · La opinión pública: 1974 → 1998 → ERP 2.0
function carita(L, cx, cy, r, animo, op) {   // animo: -1 enojado, 0 neutro, 1 feliz
  L.elipse('ui', cx + L.dx, cy + L.dy, r, r, animo < 0 ? '#ff8a80' : animo > 0 ? '#9be7b0' : '#ffe082', { op });
  L.elipse('ui', cx - r * 0.33 + L.dx, cy - r * 0.15 + L.dy, r * 0.09, r * 0.12, PAL.tinta, { op });
  L.elipse('ui', cx + r * 0.33 + L.dx, cy - r * 0.15 + L.dy, r * 0.09, r * 0.12, PAL.tinta, { op });
  const pts = []; for (let k = 0; k <= 10; k++) { const x = -0.4 + 0.8 * k / 10; pts.push(L.P2(cx + x * r, cy + r * 0.3 + animo * r * 0.22 * (1 - (x / 0.4) ** 2))); }
  L.linea('ui', pts, PAL.tinta, r * 0.08, { op });
  if (animo < 0) { L.linea('ui', [L.P2(cx - r * 0.5, cy - r * 0.45), L.P2(cx - r * 0.15, cy - r * 0.3)], PAL.tinta, r * 0.07, { op }); L.linea('ui', [L.P2(cx + r * 0.5, cy - r * 0.45), L.P2(cx + r * 0.15, cy - r * 0.3)], PAL.tinta, r * 0.07, { op }); }
}
escena(308.18, 336.93, { x: 960, y: 560, s: 1 }, (L, t) => {
  titulo(L, t, 308.4, 'La opinión pública cambia', 960, 170, 56, PAL.tinta, { al: 'center' });
  L.linea('ui', trazo([L.P2(220, 560), L.P2(1700, 560)], eo(seg(t, 308.8, 310.2))), PAL.tinta, 8);
  const hitos = [[311.0, 420, '1974', -1, 'rechazo total'], [317.08, 960, '1998', 1, 'aceptación pragmática'], [324.3, 1500, 'ERP 2.0', 0, 'fricción: aparatos grandes']];
  hitos.forEach(([t0, x, año, animo, txt], i) => {
    const u = eob(seg(t, t0, t0 + 0.5));
    if (u <= 0) return;
    L.elipse('ui', x + L.dx, 560 + L.dy, 16 * u, 16 * u, PAL.tinta);
    carita(L, x, 430 - (1 - u) * 40, 70 * clamp(u), animo, clamp(u));
    pildora(L, t, t0 + 0.2, año, x - 70 - (año.length - 4) * 12, 600, 36, PAL.amarillo, PAL.tinta);
    pildora(L, t, t0 + 0.6, txt, x - txt.length * 9.5 - 22, 690, 30, '#ffffff', PAL.tinta);
  });
  if (t > 314.6) pildora(L, t, 314.7, 'miedo por el comercio local', 230, 790, 28, PAL.rojo, '#ffffff', { fin: 316.9 });
  if (t > 329.4) pildora(L, t, 329.5, 'el gobierno ajustó su estrategia', 1170, 790, 28, PAL.teal, '#ffffff');
});

// 21 · Cierre: funciona; ¿el precio es el único camino?; Bogotá vs Singapur; el futuro; gracias
escena(336.93, 345.27, { x: 960, y: 640, s: 1 }, (L, t) => {
  ciudadBase(L, t);
  for (let i = 0; i < 5; i++) { const x = -7.4 + ((i * 3.4 + (AMB(t) - 336) * 3.2) % 15.4); auto(L, x, 2.1, AUTOS[i % 7], 'x', { op: bordes(x, -7.6, 8) }); }
  titulo(L, t, 337.1, 'Cobrar por el espacio urbano', 90, 150, 50, PAL.tinta);
  pildora(L, t, 340.4, 'tecnología dinámica', 90, 230, 32, PAL.azul, '#ffffff');
  pildora(L, t, 342.0, 'reinversión', 520, 230, 32, PAL.teal, '#ffffff');
  if (t > 342.8) visto(L, t, 342.9, 1680, 200, 1.2);
});
escena(345.27, 349.48, { x: 960, y: 540, s: 1 }, (L, t) => {
  const u = eob(seg(t, 345.4, 346.0));
  L.texto('ui', 960, 620, '?', 520 * clamp(u, 0, 1.2), PAL.rojo, { peso: 800, al: 'center', op: clamp(u) });
  titulo(L, t, 346.7, '¿Es el precio el único camino?', 960, 860, 58, PAL.tinta, { al: 'center' });
});
escena(349.48, 368.69, { x: 960, y: 600, s: 1 }, (L, t) => {
  const u = eo(seg(t, 349.6, 350.5)), v = eo(seg(t, 350.0, 350.9));
  tarjeta(L, lerp(-700, 140, u), 160, 760, 720, { franja: PAL.amarillo });
  tarjeta(L, lerp(2600, 1020, v), 160, 760, 720, { franja: PAL.teal });
  const bx = lerp(-700, 140, u), sx = lerp(2600, 1020, v);
  L.texto('ui', bx + 380, 260, 'BOGOTÁ', 56, PAL.tinta, { peso: 800, al: 'center', esp: 4 });
  L.texto('ui', bx + 380, 320, 'pico y placa solidario', 36, PAL.rojo2, { peso: 600, al: 'center' });
  L.rect('ui', bx + 200, 370, 360, 140, PAL.amarillo, { r: 16 });
  L.texto('ui', bx + 380, 470, 'ABC·123', 72, PAL.tinta, { peso: 800, al: 'center' });
  L.texto('ui', sx + 380, 260, 'SINGAPUR', 56, PAL.tinta, { peso: 800, al: 'center', esp: 4 });
  L.texto('ui', sx + 380, 320, 'cobro electrónico (ERP)', 36, PAL.azul, { peso: 600, al: 'center' });
  L.rect('ui', sx + 180, 380, 400, 40, '#b7c3ca', { r: 8 }); L.rect('ui', sx + 200, 420, 28, 110, '#9aa7b0'); L.rect('ui', sx + 532, 420, 28, 110, '#9aa7b0');
  L.rect('ui', sx + 300, 425, 160, 50, PAL.navy, { r: 6 }); L.texto('ui', sx + 380, 462, 'ERP', 32, '#ffffff', { peso: 700, al: 'center' });
  if (t > 354.48) {
    const a = eo(seg(t, 354.6, 355.2));
    L.texto('ui', bx + 380, 600, 'pagas para saltarte', 34, PAL.tinta, { peso: 500, al: 'center', op: a });
    L.texto('ui', bx + 380, 645, 'la restricción por placa', 34, PAL.tinta, { peso: 500, al: 'center', op: a });
    pildora(L, t, 358.2, 'objetivo: recaudo', bx + 200, 700, 34, PAL.rojo, '#ffffff');
  }
  if (t > 360.68) {
    const a = eo(seg(t, 360.8, 361.4));
    L.texto('ui', sx + 380, 600, 'el precio cambia', 34, PAL.tinta, { peso: 500, al: 'center', op: a });
    L.texto('ui', sx + 380, 645, 'minuto a minuto', 34, PAL.tinta, { peso: 500, al: 'center', op: a });
    pildora(L, t, 363.3, 'objetivo: vía despejada', sx + 150, 700, 34, PAL.teal, '#ffffff');
  }
  if (t > 366.04) {
    const k = eob(seg(t, 366.1, 366.6));
    L.elipse('ui', 960, 520, 110 * k, 110 * k, '#ffffff');
    L.texto('ui', 960, 572, '≠', 150 * k, PAL.rojo, { peso: 800, al: 'center' });
  }
});
escena(368.69, 379.5, { x: 1150, y: 760, s: 0.85 }, (L, t) => {
  ciudadBase(L, t);
  for (let i = 0; i < 4; i++) { const x = -7.4 + ((i * 3.8 + (AMB(t) - 368) * 3) % 15.4); auto(L, x, 2.1, AUTOS[i % 7], 'x', { op: bordes(x, -7.6, 8) }); }
  [[-0.4, 4.0, PAL.rojo], [0.2, 4.4, PAL.teal], [0.8, 4.0, PAL.amarillo], [1.4, 4.4, PAL.navy]].forEach(([x, y, c], i) => persona(L, x, y, c, { salto: t > 372.9 ? Math.abs(Math.sin((t - 372.9) * 6 + i)) * 0.3 : 0 }));
  if (t < 372.9) {
    titulo(L, t, 368.8, 'Un tema para reflexionar', 90, 150, 50, PAL.tinta, { fin: 372.6 });
    titulo(L, t, 370.5, '¿Hacia dónde van nuestras ciudades?', 90, 230, 44, PAL.teal2, { fin: 372.6 });
  } else {
    titulo(L, t, 373.0, '¡Gracias!', 90, 260, 120, PAL.tinta);
    titulo(L, t, 373.6, 'Cobro por congestión en Singapur', 96, 340, 40, PAL.teal2, { peso: 600 });
  }
});
