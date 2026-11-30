// Piezas isométricas y de interfaz (todas originales y genéricas).
'use strict';

const EDIF = ['#f7f3ea', '#e3ecef', '#d7e8e3', '#f2e6d8', '#e6e1f2'];
const TECHOS = [PAL.teal, PAL.rojo, PAL.amarillo, PAL.navy, PAL.naranja];
const AUTOS = [PAL.rojo, PAL.amarillo, PAL.azul, PAL.teal, PAL.naranja, '#ffffff', PAL.morado];

function rnd(seed) { let s = seed * 9301 + 49297; return () => { s = (s * 9301 + 49297) % 233280; return s / 233280; }; }

// ── Plataforma flotante (la «maqueta» de cada escena) ──
function plataforma(L, x, y, w, d, o = {}) {
  const grosor = o.grosor || 0.7;
  L.caja(x, y, -grosor, w, d, grosor, o.color || PAL.pasto, { cIzq: o.lado || '#c9a77c', cDer: tono(o.lado || '#c9a77c', 0.82), capa: 'suelo' });
  // sombra suave bajo la plataforma
  const [cx, cy] = L.P(x + w / 2, y + d / 2, -grosor);
  L.elipse('fondo', cx, cy + 50, (w + d) * L.cam.u * L.cam.s * 0.62, (w + d) * L.cam.u * L.cam.s * 0.16, '#1d2b36', { op: 0.08 });
}

function calleX(L, x, y, largo, ancho = 1.6, o = {}) {   // calle a lo largo del eje x
  L.losa(x, y, largo, ancho, o.color || PAL.asfalto, { z: 0.01 });
  const pts = [];
  for (let k = 0.4; k < largo - 0.4; k += 1.0) L.linea('suelo', [L.P(x + k, y + ancho / 2, 0.02), L.P(x + k + 0.5, y + ancho / 2, 0.02)], '#f4f1e8', 3 * L.cam.s);
}
function calleY(L, x, y, largo, ancho = 1.6, o = {}) {
  L.losa(x, y, ancho, largo, o.color || PAL.asfalto, { z: 0.01 });
  for (let k = 0.4; k < largo - 0.4; k += 1.0) L.linea('suelo', [L.P(x + ancho / 2, y + k, 0.02), L.P(x + ancho / 2, y + k + 0.5, 0.02)], '#f4f1e8', 3 * L.cam.s);
}

function edificio(L, x, y, w, d, h, i = 0, o = {}) {
  const c = o.color || EDIF[i % EDIF.length];
  const crec = o.crece == null ? 1 : o.crece;
  if (crec <= 0) return;
  const hh = h * eob(crec, 1.2);
  L.sombra(x, y, w, d);
  L.caja(x, y, 0, w, d, hh, c, { ventanas: hh > 0.8 ? [Math.max(2, Math.round(w * 1.6)), Math.max(2, Math.round(hh * 1.3)), o.vent || '#5b7f95'] : null });
  if (hh > 0.5) L.caja(x + 0.12, y + 0.12, hh, w - 0.24, d - 0.24, 0.14, o.techo || TECHOS[i % TECHOS.length]);
}

function arbol(L, x, y, s = 1, crece = 1) {
  if (crece <= 0) return;
  const k = eob(crece) * s;
  L.cilindro(x, y, 0, 0.07 * k, 0.35 * k, '#8a6a4b');
  L.esfera(x, y, 0.55 * k, 0.32 * k, PAL.verde);
}

// auto: eje 'x' (avanza hacia abajo-derecha) o 'y' (abajo-izquierda); x,y = centro
function auto(L, x, y, color, eje = 'x', o = {}) {
  if (o.op != null && o.op < 1) { if (o.op <= 0.01) return; const a0 = L.alfa; L.alfa *= o.op; auto(L, x, y, color, eje, { ...o, op: 1 }); L.alfa = a0; return; }
  const s = o.s || 1;
  const largo = 1.25 * s, ancho = 0.62 * s;
  const [w, d] = eje === 'x' ? [largo, ancho] : [ancho, largo];
  const x0 = x - w / 2, y0 = y - d / 2;
  const prof = x + y + 0.3;
  L.sombra(x0, y0, w, d, { op: 0.16 });
  L.caja(x0, y0, 0.12 * s, w, d, 0.32 * s, color, { prof });
  const [cw, cd] = eje === 'x' ? [largo * 0.55, ancho * 0.9] : [ancho * 0.9, largo * 0.55];
  const cx = eje === 'x' ? x0 + largo * 0.22 : x0 + ancho * 0.05, cy = eje === 'x' ? y0 + ancho * 0.05 : y0 + largo * 0.22;
  L.caja(cx, cy, 0.44 * s, cw, cd, 0.26 * s, '#dff3fb', { prof: prof + 0.01, cTop: tono(color, 1.15), cIzq: '#bfe3f1', cDer: '#9fcde0' });
  if (o.luces) {   // luces de freno rojas al frenar
    const [lx, ly] = L.P(eje === 'x' ? x0 : x0 + w / 2, eje === 'x' ? y0 + d / 2 : y0, 0.28 * s);
    L.elipse('obj', lx, ly, 9 * L.cam.s, 6 * L.cam.s, '#ff4d5a', { op: 0.9, prof: prof + 0.02 });
  }
  if (o.dispositivo) {
    const [dx, dy] = L.P(cx + cw * 0.5, cy + cd * 0.5, 0.72 * s);
    L.rect('obj', dx - 8 - L.dx, dy - 6 - L.dy, 16, 10, PAL.tinta, { r: 2, prof: prof + 0.05 });
    L.rect('obj', dx - 5 - L.dx, dy - 4 - L.dy, 10, 4, PAL.amarillo, { prof: prof + 0.06 });
  }
}

function persona(L, x, y, color, o = {}) {
  const s = o.s || 1, salto = o.salto || 0;
  L.sombra(x - 0.15 * s, y - 0.15 * s, 0.3 * s, 0.3 * s, { op: 0.14 });
  L.cilindro(x, y, salto, 0.14 * s, 0.5 * s, color);
  L.esfera(x, y, salto + 0.68 * s, 0.15 * s, o.piel || '#e9b993');
}

function agua(L, x, y, w, d, t, o = {}) {
  L.losa(x, y, w, d, PAL.agua, { z: o.z || -0.05 });
  for (let i = 0; i < 9; i++) {
    const fx = x + ((i * 3.7 + t * 0.35) % w), fy = y + (i * 2.3 % d);
    L.linea('suelo', [L.P(fx, fy, 0), L.P(Math.min(x + w, fx + 0.9), fy, 0)], '#bfe8f1', 3 * L.cam.s, { op: 0.7 });
  }
}

const ISLA = [[0.00, 0.52], [0.08, 0.30], [0.22, 0.20], [0.36, 0.10], [0.52, 0.08], [0.66, 0.16], [0.80, 0.14], [0.93, 0.28],
  [1.00, 0.46], [0.95, 0.64], [0.84, 0.78], [0.70, 0.86], [0.55, 0.92], [0.40, 0.88], [0.26, 0.82], [0.12, 0.72]];
function isla(L, x, y, w, d, h = 0.6, o = {}) {
  const pts = ISLA.map(([a, b]) => [x + a * w, y + b * d]);
  L.prisma(pts, 0, h * (o.crece == null ? 1 : eob(o.crece)), o.color || PAL.pasto, { cIzq: '#d9c39c', cDer: '#c4aa80' });
  return pts;
}

function portico(L, x, y, ancho, o = {}) {   // pórtico que cruza una calle a lo largo de y (postes en y y y+ancho)
  const h = 2.6 * (o.crece == null ? 1 : eob(o.crece)), op = o.op;
  L.caja(x, y - 0.25, 0, 0.25, 0.25, h, '#9aa7b0', { op });
  L.caja(x, y + ancho, 0, 0.25, 0.25, h, '#9aa7b0', { op });
  if (h > 2.3) {
    L.caja(x - 0.05, y - 0.3, h, 0.36, ancho + 0.6, 0.38, '#b7c3ca', { op });
    L.caja(x + 0.05, y + ancho / 2 - 0.7, h - 0.62, 0.12, 1.4, 0.55, PAL.navy, { op });
  }
}

function tren(L, x, y, z, vagones = 3, o = {}) {
  for (let i = 0; i < vagones; i++) {
    const vx = x + i * 2.6;
    L.caja(vx, y, z, 2.45, 0.8, 0.75, '#f4f6f8', { ventanas: [5, 1, PAL.navy], extra: [] , prof: o.prof });
    L.caja(vx, y, z + 0.1, 2.45, 0.8, 0.12, o.color || PAL.rojo, { prof: (o.prof || vx + y) + 0.01 });
  }
}

function viaducto(L, x, y, largo, z = 2.2) {
  L.caja(x, y - 0.1, z - 0.25, largo, 1.0, 0.25, '#c7d0d6', { prof: x + largo / 2 + y - 2 });
  for (let k = 1; k < largo; k += 4) L.caja(x + k, y + 0.3, 0, 0.35, 0.35, z - 0.25, '#b0bcc4');
}

function satelite(L, cx, cy, s = 1, rot = 0) {   // 2D en la capa de interfaz
  const c = Math.cos(rot), sn = Math.sin(rot);
  const R = (x, y) => [cx + (x * c - y * sn) * s, cy + (x * sn + y * c) * s];
  const rect = (x, y, w, h, col) => L.poly('ui', [R(x, y), R(x + w, y), R(x + w, y + h), R(x, y + h)].map(([a, b]) => [a + L.dx, b + L.dy]), col);
  rect(-150, -22, 100, 44, PAL.azul); rect(50, -22, 100, 44, PAL.azul);
  for (let k = -140; k < -50; k += 18) L.linea('ui', [R(k, -22), R(k, 22)].map(([a, b]) => [a + L.dx, b + L.dy]), '#bcd6ff', 2);
  for (let k = 60; k < 150; k += 18) L.linea('ui', [R(k, -22), R(k, 22)].map(([a, b]) => [a + L.dx, b + L.dy]), '#bcd6ff', 2);
  rect(-50, -40, 100, 80, '#dfe6ea');
  L.elipse('ui', R(0, 0)[0] + L.dx, R(0, 0)[1] + L.dy, 16 * s, 16 * s, PAL.amarillo);
}

function ondas(L, cx, cy, t, o = {}) {   // anillos que se expanden (señal inalámbrica)
  for (let i = 0; i < 3; i++) {
    const f = ((t * 0.9 + i / 3) % 1);
    L.elipse('ui', cx + L.dx, cy + L.dy, 20 + f * (o.r || 120), (20 + f * (o.r || 120)) * (o.achata || 0.5), null, { stroke: o.color || PAL.amarillo, sw: 4, op: (1 - f) * (o.op == null ? 1 : o.op) });
  }
}

// ── Interfaz 2D ──
function sombraTarjeta(L, x, y, w, h, op = 1) { L.rect('ui', x + 6, y + 10, w, h, '#1d2b36', { r: 22, op: 0.12 * op }); }
function tarjeta(L, x, y, w, h, o = {}) {
  const op = o.op == null ? 1 : o.op;
  sombraTarjeta(L, x, y, w, h, op);
  L.rect('ui', x, y, w, h, o.color || '#ffffff', { r: 22, op });
  if (o.franja) L.rect('ui', x, y, 14, h, o.franja, { r: 7, op });
}

// texto cinético: las palabras suben y aparecen en cascada a partir de t0
function titulo(L, t, t0, txt, x, y, size, color, o = {}) {
  const palabras = txt.split(' ');
  const al = o.al || 'left', peso = o.peso || 800;
  const esp = medir(' ', size, peso) * 1.05;
  const anchos = palabras.map((p) => medir(p, size, peso));
  const anchoTotal = anchos.reduce((a, b) => a + b, 0) + esp * (palabras.length - 1);
  let cx = al === 'center' ? x - anchoTotal / 2 : x;
  const dur = o.dur || 0.45, paso = o.paso || 0.07;
  palabras.forEach((p, i) => {
    const u = eo(seg(t, t0 + i * paso, t0 + i * paso + dur));
    const sal = o.fin ? seg(t, o.fin, o.fin + 0.35) : 0;
    L.texto('ui', cx, y + (1 - u) * size * 0.6 - sal * size * 0.5, p, size, color, { peso, op: u * (1 - sal) });
    cx += anchos[i] + esp;
  });
  return anchoTotal;
}

function pildora(L, t, t0, txt, x, y, size, fondo, color, o = {}) {   // etiqueta que aparece con rebote
  const u = eob(seg(t, t0, t0 + 0.4));
  const sal = o.fin ? seg(t, o.fin, o.fin + 0.3) : 0;
  if (u <= 0 || sal >= 1) return;
  const w = medir(txt, size, 700) + size * 1.3, h = size * 1.7;
  const k = 0.6 + 0.4 * u;
  const cx = x + w / 2, cy = y + h / 2;
  L.rect('ui', cx - w * k / 2 + 4, cy - h * k / 2 + 7, w * k, h * k, '#1d2b36', { r: h / 2, op: 0.15 * u * (1 - sal) });
  L.rect('ui', cx - w * k / 2, cy - h * k / 2, w * k, h * k, fondo, { r: h / 2, op: clamp(u) * (1 - sal) });
  L.texto('ui', cx, cy + size * 0.36 * k, txt, size * k, color, { peso: 700, al: 'center', op: clamp(u) * (1 - sal) });
}

function cifra(L, t, t0, x, y, w, valor, sufijo, etiqueta, color, o = {}) {   // tarjeta con número que cuenta
  const u = eo(seg(t, t0, t0 + 0.5));
  const sal = o.fin ? seg(t, o.fin, o.fin + 0.35) : 0;
  if (u <= 0 || sal >= 1) return;
  const h = o.h || 210, op = u * (1 - sal);
  const dy = (1 - u) * 40 - sal * 30;
  tarjeta(L, x, y + dy, w, h, { op, franja: color });
  const cuenta = o.texto != null ? o.texto : (o.decimales ? (valor * eo(seg(t, t0, t0 + (o.durCuenta || 1.2)))).toFixed(o.decimales).replace('.', ',') : Math.round(valor * eo(seg(t, t0, t0 + (o.durCuenta || 1.2)))).toLocaleString('es-CO'));
  L.texto('ui', x + w / 2, y + dy + (o.tam || 96) + 20, (o.prefijo || '') + cuenta + sufijo, o.tam || 96, color, { peso: 800, al: 'center', op });
  const lineas = String(etiqueta).split('\n');
  lineas.forEach((ln, i) => L.texto('ui', x + w / 2, y + dy + (o.tam || 96) + 64 + i * 34, ln, 26, PAL.tinta, { peso: 500, al: 'center', op }));
}

function sello(L, t, t0, txt, cx, cy, size, color, o = {}) {   // golpe de sello: entra grande y se asienta
  const u = seg(t, t0, t0 + 0.28);
  if (u <= 0) return;
  const k = 1 + (1 - eo(u)) * 0.6;
  const w = medir(txt, size, 800) + txt.length * 2 + 56, h = size * 1.6;
  L.rect('ui', cx - w * k / 2, cy - h * k / 2, w * k, h * k, null, { r: 14, stroke: color, sw: 7 * k, op: eo(u) * 0.95 });
  L.texto('ui', cx, cy + size * 0.36 * k, txt, size * k, color, { peso: 800, al: 'center', op: eo(u) * 0.95, esp: 2 });
}

function trazo(pts, f) {   // polilínea parcial (para que una línea se dibuje sola)
  if (f >= 1) return pts;
  let total = 0; const L = [];
  for (let i = 1; i < pts.length; i++) { const l = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); L.push(l); total += l; }
  let resto = total * clamp(f); const out = [pts[0]];
  for (let i = 1; i < pts.length; i++) {
    if (resto >= L[i - 1]) { out.push(pts[i]); resto -= L[i - 1]; continue; }
    const k = resto / L[i - 1]; out.push([lerp(pts[i - 1][0], pts[i][0], k), lerp(pts[i - 1][1], pts[i][1], k)]); break;
  }
  return out;
}

function tachar(L, t, t0, x, y, w, h, color = PAL.rojo) {
  const a = seg(t, t0, t0 + 0.25), b = seg(t, t0 + 0.15, t0 + 0.4);
  if (a > 0) L.linea('ui', trazo([L.P2(x, y), L.P2(x + w, y + h)], eo(a)), color, 14, { op: 0.95 });
  if (b > 0) L.linea('ui', trazo([L.P2(x + w, y), L.P2(x, y + h)], eo(b)), color, 14, { op: 0.95 });
}

function visto(L, t, t0, cx, cy, s = 1, color = PAL.verde) {
  const u = seg(t, t0, t0 + 0.45);
  if (u <= 0) return;
  L.elipse('ui', cx + L.dx, cy + L.dy, 70 * s * eob(u), 70 * s * eob(u), color, { op: 0.95 });
  L.linea('ui', trazo([L.P2(cx - 30 * s, cy), L.P2(cx - 8 * s, cy + 24 * s), L.P2(cx + 34 * s, cy - 22 * s)], eo(seg(t, t0 + 0.15, t0 + 0.5))), '#ffffff', 12 * s);
}

function flecha(L, t, t0, x1, y1, x2, y2, color = PAL.tinta, o = {}) {
  const u = eo(seg(t, t0, t0 + (o.dur || 0.5)));
  if (u <= 0) return;
  const xm = (x1 + x2) / 2, ym = Math.min(y1, y2) - (o.curva == null ? 40 : o.curva);
  const pts = []; for (let k = 0; k <= 20; k++) { const s = k / 20; pts.push([(1 - s) * (1 - s) * x1 + 2 * (1 - s) * s * xm + s * s * x2, (1 - s) * (1 - s) * y1 + 2 * (1 - s) * s * ym + s * s * y2]); }
  const tr = trazo(pts.map(([a, b]) => L.P2(a, b)), u);
  L.linea('ui', tr, color, o.sw || 7, { dash: o.dash });
  if (u > 0.95) {
    const [ax, ay] = tr[tr.length - 1], [bx, by] = tr[tr.length - 2];
    const an = Math.atan2(ay - by, ax - bx);
    L.linea('ui', [[ax - 22 * Math.cos(an - 0.5), ay - 22 * Math.sin(an - 0.5)], [ax, ay], [ax - 22 * Math.cos(an + 0.5), ay - 22 * Math.sin(an + 0.5)]], color, o.sw || 7);
  }
}

function reloj(L, cx, cy, r, horas, o = {}) {   // horas: valor continuo (las agujas giran)
  const op = o.op == null ? 1 : o.op;
  L.elipse('ui', cx + 6 + L.dx, cy + 9 + L.dy, r, r, '#1d2b36', { op: 0.12 * op });
  L.elipse('ui', cx + L.dx, cy + L.dy, r, r, o.color || '#ffffff', { op });
  for (let i = 0; i < 12; i++) { const a = i * Math.PI / 6; L.linea('ui', [L.P2(cx + Math.cos(a) * r * 0.78, cy + Math.sin(a) * r * 0.78), L.P2(cx + Math.cos(a) * r * 0.9, cy + Math.sin(a) * r * 0.9)], PAL.tinta, 4, { op }); }
  const ah = (horas % 12) / 12 * Math.PI * 2 - Math.PI / 2, am = (horas % 1) * Math.PI * 2 - Math.PI / 2;
  L.linea('ui', [L.P2(cx, cy), L.P2(cx + Math.cos(ah) * r * 0.5, cy + Math.sin(ah) * r * 0.5)], PAL.tinta, r * 0.09, { op });
  L.linea('ui', [L.P2(cx, cy), L.P2(cx + Math.cos(am) * r * 0.75, cy + Math.sin(am) * r * 0.75)], PAL.rojo, r * 0.05, { op });
  L.elipse('ui', cx + L.dx, cy + L.dy, r * 0.08, r * 0.08, PAL.tinta, { op });
}

function medidor(L, cx, cy, r, valor, vmax, o = {}) {   // velocímetro de media luna
  const op = o.op == null ? 1 : o.op;
  const P = (v, rr) => { const a = Math.PI + Math.PI * clamp(v / vmax); return L.P2(cx + Math.cos(a) * rr, cy + Math.sin(a) * rr); };
  const arco = (a, b, rr) => { const pts = []; for (let k = 0; k <= 30; k++) pts.push(P(a + (b - a) * k / 30, rr)); return pts; };
  const semi = arco(0, vmax, r); semi.push(L.P2(cx + r, cy + 10)); semi.push(L.P2(cx - r, cy + 10));
  L.poly('ui', semi.map(([x, y]) => [x + 6, y + 9]), '#1d2b36', { op: 0.12 * op });
  L.poly('ui', semi, '#ffffff', { op });
  L.linea('ui', arco(0, vmax, r * 0.82), '#e6ecef', r * 0.12, { op, cap: 'butt' });
  if (o.banda) L.linea('ui', arco(o.banda[0], o.banda[1], r * 0.82), PAL.verde, r * 0.12, { op, cap: 'butt' });
  for (let v = 0; v <= vmax; v += o.paso || 10) L.linea('ui', [P(v, r * 0.66), P(v, r * 0.58)], PAL.tinta, 3, { op });
  L.linea('ui', [L.P2(cx, cy), P(valor, r * 0.72)], PAL.rojo, r * 0.05, { op });
  L.elipse('ui', cx + L.dx, cy + L.dy, r * 0.07, r * 0.07, PAL.tinta, { op });
  if (o.texto) L.texto('ui', cx, cy + r * 0.32, o.texto, r * 0.2, PAL.tinta, { peso: 800, al: 'center', op });
}

function barra3D(L, x, y, alto, color, o = {}) { L.sombra(x, y, 1.2, 1.2); L.caja(x, y, 0, 1.2, 1.2, alto, color, { prof: o.prof }); }

function torta3D(L, cx, cy, r, frac, color, resto, o = {}) {   // disco inclinado con grosor; frac = porción coloreada
  const ry = r * 0.55, g = o.grosor || 34, op = o.op == null ? 1 : o.op;
  const punto = (a, dy = 0) => L.P2(cx + Math.cos(a) * r, cy + Math.sin(a) * ry + dy);
  const sector = (a0, a1, dy) => { const pts = [L.P2(cx, cy + dy)]; for (let k = 0; k <= 40; k++) pts.push(punto(a0 + (a1 - a0) * k / 40, dy)); return pts; };
  // costado (solo la mitad de adelante)
  const lado = (a0, a1, col) => { const pts = []; for (let k = 0; k <= 40; k++) pts.push(punto(a0 + (a1 - a0) * k / 40, 0)); for (let k = 40; k >= 0; k--) pts.push(punto(a0 + (a1 - a0) * k / 40, g)); L.poly('ui', pts, col, { op }); };
  const a0 = -Math.PI / 2, a1 = a0 + frac * Math.PI * 2;
  L.elipse('ui', cx + 8 + L.dx, cy + g + 14 + L.dy, r, ry, '#1d2b36', { op: 0.12 * op });
  const frente = (x0, x1, col) => { const s = Math.max(x0, 0), e = Math.min(x1, Math.PI); if (e > s) lado(s, e, tono(col, 0.75)); };
  // el arco 0..π es el frente visible
  const norm = (a) => ((a % (2 * Math.PI)) + 2 * Math.PI) % (2 * Math.PI);
  const A0 = norm(a0), A1 = A0 + frac * Math.PI * 2;
  for (const off of [0, 2 * Math.PI]) { frente(A0 - off, A1 - off, color); }
  frente(A1 - 2 * Math.PI, A0, resto); frente(A1, A0 + 2 * Math.PI, resto);
  L.poly('ui', sector(a1, a0 + Math.PI * 2, 0), resto, { op });
  if (frac > 0.001) L.poly('ui', sector(a0, a1, 0), color, { op });
}

if (typeof module !== 'undefined') module.exports = {};
