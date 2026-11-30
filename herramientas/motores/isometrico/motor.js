// Motor de animación isométrica (motion graphics). Una escena se describe como primitivas 2D
// (polígonos, elipses, texto) en capas; luego se dibujan en canvas (MP4 a 24 fps) o se pasan a SVG (página).
'use strict';

const W = 1920, H = 1080;
const C30 = Math.cos(Math.PI / 6), S30 = 0.5;

// ── Tiempo y curvas ─────────────────────────────────────────────────────
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const lerp = (a, b, t) => a + (b - a) * t;
const seg = (t, a, b) => clamp((t - a) / (b - a));
const eio = (t) => { t = clamp(t); return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; };
const eo = (t) => { t = clamp(t); return 1 - Math.pow(1 - t, 3); };
const ei = (t) => { t = clamp(t); return t * t * t; };
const eob = (t, k = 1.7) => { t = clamp(t); const c = k + 1; return 1 + c * Math.pow(t - 1, 3) + k * Math.pow(t - 1, 2); };
const elas = (t) => { t = clamp(t); return t === 0 || t === 1 ? t : Math.pow(2, -10 * t) * Math.sin((t * 10 - 0.75) * (2 * Math.PI) / 3) + 1; };

// ── Color ───────────────────────────────────────────────────────────────
function rgb(hex) { const v = parseInt(hex.slice(1), 16); return [(v >> 16) & 255, (v >> 8) & 255, v & 255]; }
function hex(r, g, b) { return '#' + [r, g, b].map((x) => Math.round(clamp(x, 0, 255)).toString(16).padStart(2, '0')).join(''); }
function tono(c, k) { const [r, g, b] = rgb(c); return k <= 1 ? hex(r * k, g * k, b * k) : hex(r + (255 - r) * (k - 1), g + (255 - g) * (k - 1), b + (255 - b) * (k - 1)); }
function mezcla(a, b, t) { const A = rgb(a), B = rgb(b); return hex(lerp(A[0], B[0], t), lerp(A[1], B[1], t), lerp(A[2], B[2], t)); }

const PAL = {
  fondo1: '#e8f1ee', fondo2: '#cfe3df', tinta: '#1d2b36', blanco: '#ffffff', crema: '#f7f3ea',
  rojo: '#e63946', rojo2: '#b8232f', teal: '#2a9d8f', teal2: '#1f7a70', navy: '#264653', amarillo: '#f2c14e',
  naranja: '#f4a261', celeste: '#8ecae6', azul: '#3a86ff', gris: '#c9d3d8', gris2: '#8d9aa3', asfalto: '#4a5560',
  pasto: '#9fd3a5', pasto2: '#7cc08a', agua: '#6cc3d5', agua2: '#4aa8bd', arena: '#f1e3c6', verde: '#2fa36b', morado: '#7b6cf6',
};
const FUENTE = "Poppins, 'Inter', sans-serif";
let _ctxMedir = null;
function medir(txt, size, peso = 700, fuente = FUENTE) {   // ancho real del texto con la fuente
  if (typeof document === 'undefined') return String(txt).length * size * 0.56;
  if (!_ctxMedir) _ctxMedir = document.createElement('canvas').getContext('2d');
  _ctxMedir.font = `${peso} ${size}px ${fuente}`;
  return _ctxMedir.measureText(String(txt)).width;
}

// ── Lienzo de primitivas ────────────────────────────────────────────────
// Capas: 'fondo' (2D), 'suelo' (iso plano, en orden), 'obj' (iso con profundidad), 'ui' (2D encima)
class Lienzo {
  constructor() { this.capas = { fondo: [], suelo: [], obj: [], ui: [] }; this.alfa = 1; this.dy = 0; this.dx = 0; this.cam = { x: W / 2, y: H / 2 + 60, s: 1, u: 44 }; }
  // proyección isométrica (x hacia abajo-derecha, y hacia abajo-izquierda, z arriba)
  P(x, y, z = 0) { const c = this.cam, u = c.u * c.s; return [c.x + (x - y) * C30 * u + this.dx, c.y + (x + y) * S30 * u - z * u + this.dy]; }
  _push(capa, p, prof = 0) { p.op = (p.op == null ? 1 : p.op) * this.alfa; if (p.op <= 0.003) return; p.prof = prof; this.capas[capa].push(p); }
  poly(capa, pts, fill, o = {}) { this._push(capa, { t: 'poly', pts, fill, stroke: o.stroke, sw: o.sw, op: o.op }, o.prof || 0); }
  elipse(capa, cx, cy, rx, ry, fill, o = {}) { this._push(capa, { t: 'elipse', cx, cy, rx, ry, fill, stroke: o.stroke, sw: o.sw, op: o.op }, o.prof || 0); }
  linea(capa, pts, color, sw, o = {}) { this._push(capa, { t: 'linea', pts, stroke: color, sw, op: o.op, dash: o.dash, cap: o.cap || 'round' }, o.prof || 0); }
  texto(capa, x, y, txt, size, color, o = {}) {
    this._push(capa, { t: 'texto', x: x + this.dx, y: y + this.dy, txt, size, fill: color, peso: o.peso || 700, al: o.al || 'left', op: o.op, fuente: o.fuente || FUENTE, esp: o.esp || 0 }, o.prof || 0);
  }
  rect(capa, x, y, w, h, fill, o = {}) {
    const r = Math.min(o.r || 0, w / 2, h / 2);
    x += this.dx; y += this.dy;
    if (!r) return this.poly(capa, [[x, y], [x + w, y], [x + w, y + h], [x, y + h]], fill, o);
    const pts = [];
    const esq = [[x + w - r, y + r, -90], [x + w - r, y + h - r, 0], [x + r, y + h - r, 90], [x + r, y + r, 180]];
    for (const [cx, cy, a0] of esq) for (let k = 0; k <= 5; k++) { const a = (a0 + k * 18) * Math.PI / 180; pts.push([cx + r * Math.cos(a), cy + r * Math.sin(a)]); }
    this.poly(capa, pts, fill, o);
  }
  // con desplazamiento ya aplicado (para primitivas 2D de UI)
  P2(x, y) { return [x + this.dx, y + this.dy]; }

  // ── Volúmenes iso ──
  caja(x, y, z, w, d, h, color, o = {}) {
    if (h <= 0.001 || w <= 0 || d <= 0) return;
    const P = (a, b, c) => this.P(a, b, c);
    const top = [P(x, y, z + h), P(x + w, y, z + h), P(x + w, y + d, z + h), P(x, y + d, z + h)];
    const izq = [P(x, y + d, z), P(x + w, y + d, z), P(x + w, y + d, z + h), P(x, y + d, z + h)];   // cara +y
    const der = [P(x + w, y, z), P(x + w, y + d, z), P(x + w, y + d, z + h), P(x + w, y, z + h)];   // cara +x
    const prof = o.prof != null ? o.prof : (x + w / 2) + (y + d / 2) + z * 0.02;
    const grupo = { t: 'grupo', hijos: [] };
    const op = o.op;
    grupo.hijos.push({ t: 'poly', pts: izq, fill: o.cIzq || tono(color, 0.84), op });
    grupo.hijos.push({ t: 'poly', pts: der, fill: o.cDer || tono(color, 0.7), op });
    grupo.hijos.push({ t: 'poly', pts: top, fill: o.cTop || color, op });
    if (o.ventanas) {
      const [cols, filas, cv] = o.ventanas;
      for (let i = 0; i < cols; i++) for (let j = 0; j < filas; j++) {
        const a = x + (i + 0.25) * w / cols, b = x + (i + 0.75) * w / cols;
        const zz = z + h - (j + 0.35) * h / filas, z2 = z + h - (j + 0.8) * h / filas;
        if (zz > z + 0.15) grupo.hijos.push({ t: 'poly', pts: [P(a, y + d, zz), P(b, y + d, zz), P(b, y + d, z2), P(a, y + d, z2)], fill: cv, op });
        const a2 = y + (i + 0.25) * d / cols, b2 = y + (i + 0.75) * d / cols;
        if (zz > z + 0.15) grupo.hijos.push({ t: 'poly', pts: [P(x + w, a2, zz), P(x + w, b2, zz), P(x + w, b2, z2), P(x + w, a2, z2)], fill: tono(cv, 0.86), op });
      }
    }
    if (o.extra) for (const e of o.extra) grupo.hijos.push(e);
    this._push(o.capa || 'obj', grupo, prof);
  }
  // prisma vertical sobre un polígono del suelo (p. ej. la isla)
  prisma(pts, z, h, color, o = {}) {
    const P = (a, b, c) => this.P(a, b, c);
    const grupo = { t: 'grupo', hijos: [] };
    const caras = [];
    for (let i = 0; i < pts.length; i++) {
      const [x1, y1] = pts[i], [x2, y2] = pts[(i + 1) % pts.length];
      const nx = y2 - y1, ny = -(x2 - x1);              // normal (sentido horario en pantalla)
      if (nx + ny <= 0) continue;
      caras.push({ m: (x1 + x2) / 2 + (y1 + y2) / 2, pts: [P(x1, y1, z), P(x2, y2, z), P(x2, y2, z + h), P(x1, y1, z + h)], f: nx > ny ? (o.cDer || tono(color, 0.7)) : (o.cIzq || tono(color, 0.84)) });
    }
    caras.sort((a, b) => a.m - b.m).forEach((c) => grupo.hijos.push({ t: 'poly', pts: c.pts, fill: c.f, op: o.op }));
    grupo.hijos.push({ t: 'poly', pts: pts.map(([a, b]) => P(a, b, z + h)), fill: o.cTop || color, op: o.op });
    this._push(o.capa || 'obj', grupo, o.prof != null ? o.prof : -500);
  }
  cilindro(x, y, z, r, h, color, o = {}) {
    const [cx, cyb] = this.P(x, y, z), [, cyt] = this.P(x, y, z + h);
    const u = this.cam.u * this.cam.s, rx = r * u * 1.22, ry = rx * 0.5;
    const grupo = { t: 'grupo', hijos: [] };
    grupo.hijos.push({ t: 'elipse', cx, cy: cyb, rx, ry, fill: tono(color, 0.72), op: o.op });
    grupo.hijos.push({ t: 'poly', pts: [[cx - rx, cyb], [cx + rx, cyb], [cx + rx, cyt], [cx - rx, cyt]], fill: tono(color, 0.8), op: o.op });
    grupo.hijos.push({ t: 'elipse', cx, cy: cyt, rx, ry, fill: color, op: o.op });
    this._push(o.capa || 'obj', grupo, o.prof != null ? o.prof : x + y + z * 0.02);
  }
  esfera(x, y, z, r, color, o = {}) {
    const [cx, cy] = this.P(x, y, z), u = this.cam.u * this.cam.s;
    const grupo = { t: 'grupo', hijos: [
      { t: 'elipse', cx, cy, rx: r * u, ry: r * u, fill: color, op: o.op },
      { t: 'elipse', cx: cx - r * u * 0.3, cy: cy - r * u * 0.3, rx: r * u * 0.35, ry: r * u * 0.3, fill: tono(color, 1.25), op: (o.op == null ? 1 : o.op) * 0.6 },
    ] };
    this._push(o.capa || 'obj', grupo, o.prof != null ? o.prof : x + y + z * 0.02);
  }
  // rombo plano en el suelo (losa, calle, agua)
  losa(x, y, w, d, color, o = {}) {
    const z = o.z || 0;
    this.poly(o.capa || 'suelo', [this.P(x, y, z), this.P(x + w, y, z), this.P(x + w, y + d, z), this.P(x, y + d, z)], color, o);
  }
  sombra(x, y, w, d, o = {}) { this.losa(x + 0.08, y + 0.1, w, d, '#1d2b36', { op: o.op == null ? 0.12 : o.op, capa: 'suelo' }); }
}

// ── Salida 1: canvas ────────────────────────────────────────────────────
function dibujarCanvas(ctx, L) {
  ctx.save();
  const una = (p) => {
    if (p.t === 'grupo') { p.hijos.forEach((h) => una({ ...h, op: (h.op == null ? 1 : h.op) * (p.op == null ? 1 : p.op) })); return; }
    ctx.globalAlpha = clamp(p.op == null ? 1 : p.op);
    if (p.t === 'poly') {
      ctx.beginPath(); p.pts.forEach(([x, y], i) => (i ? ctx.lineTo(x, y) : ctx.moveTo(x, y))); ctx.closePath();
      if (p.fill) { ctx.fillStyle = p.fill; ctx.fill(); }
      if (p.stroke) { ctx.strokeStyle = p.stroke; ctx.lineWidth = p.sw || 1; ctx.lineJoin = 'round'; ctx.stroke(); }
    } else if (p.t === 'elipse') {
      ctx.beginPath(); ctx.ellipse(p.cx, p.cy, Math.max(0.1, p.rx), Math.max(0.1, p.ry), 0, 0, Math.PI * 2);
      if (p.fill) { ctx.fillStyle = p.fill; ctx.fill(); }
      if (p.stroke) { ctx.strokeStyle = p.stroke; ctx.lineWidth = p.sw || 1; ctx.stroke(); }
    } else if (p.t === 'linea') {
      ctx.beginPath(); p.pts.forEach(([x, y], i) => (i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)));
      ctx.strokeStyle = p.stroke; ctx.lineWidth = p.sw; ctx.lineCap = p.cap; ctx.lineJoin = 'round';
      ctx.setLineDash(p.dash || []); ctx.stroke(); ctx.setLineDash([]);
    } else if (p.t === 'texto') {
      ctx.fillStyle = p.fill; ctx.font = `${p.peso} ${p.size}px ${p.fuente}`; ctx.textAlign = p.al; ctx.textBaseline = 'alphabetic';
      if (p.esp) ctx.letterSpacing = p.esp + 'px';
      ctx.fillText(p.txt, p.x, p.y);
      if (p.esp) ctx.letterSpacing = '0px';
    }
  };
  for (const capa of ['fondo', 'suelo', 'obj', 'ui']) {
    const l = L.capas[capa];
    if (capa === 'obj') l.sort((a, b) => a.prof - b.prof);
    l.forEach(una);
  }
  ctx.restore();
}

// ── Salida 2: SVG (para la página) ──────────────────────────────────────
function aSVG(L, escala = 2 / 3) {
  const f = (v) => Math.round(v * escala * 10) / 10;
  const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  const out = [];
  const una = (p, opPadre = 1) => {
    if (p.t === 'grupo') { p.hijos.forEach((h) => una(h, opPadre * (p.op == null ? 1 : p.op))); return; }
    const op = clamp((p.op == null ? 1 : p.op) * opPadre);
    const o = op < 0.999 ? ` opacity="${Math.round(op * 100) / 100}"` : '';
    if (p.t === 'poly') out.push(`<polygon points="${p.pts.map(([x, y]) => f(x) + ',' + f(y)).join(' ')}" fill="${p.fill || 'none'}"${p.stroke ? ` stroke="${p.stroke}" stroke-width="${f(p.sw || 1)}"` : ''}${o}/>`);
    else if (p.t === 'elipse') out.push(`<ellipse cx="${f(p.cx)}" cy="${f(p.cy)}" rx="${f(p.rx)}" ry="${f(p.ry)}" fill="${p.fill || 'none'}"${p.stroke ? ` stroke="${p.stroke}" stroke-width="${f(p.sw || 1)}"` : ''}${o}/>`);
    else if (p.t === 'linea') out.push(`<polyline points="${p.pts.map(([x, y]) => f(x) + ',' + f(y)).join(' ')}" fill="none" stroke="${p.stroke}" stroke-width="${f(p.sw)}" stroke-linecap="${p.cap}" stroke-linejoin="round"${p.dash ? ` stroke-dasharray="${p.dash.map(f).join(' ')}"` : ''}${o}/>`);
    else if (p.t === 'texto') out.push(`<text x="${f(p.x)}" y="${f(p.y)}" font-size="${f(p.size)}" font-weight="${p.peso}" font-family="Poppins, sans-serif" fill="${p.fill}" text-anchor="${p.al === 'center' ? 'middle' : p.al === 'right' ? 'end' : 'start'}"${p.esp ? ` style="letter-spacing:${f(p.esp)}px"` : ''}${o}>${esc(p.txt)}</text>`);
  };
  for (const capa of ['fondo', 'suelo', 'obj', 'ui']) {
    const l = L.capas[capa];
    if (capa === 'obj') l.sort((a, b) => a.prof - b.prof);
    l.forEach((p) => una(p));
  }
  return out;
}

if (typeof module !== 'undefined') module.exports = { Lienzo, dibujarCanvas, aSVG, PAL, tono, mezcla, clamp, lerp, seg, eio, eo, ei, eob, elas, W, H, FUENTE };
