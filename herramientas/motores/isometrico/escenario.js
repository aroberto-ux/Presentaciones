// Marco de escenas del motor isométrico: lista de escenas con tiempos, transiciones entre ellas,
// «ambiente» (movimientos continuos que se congelan en la versión para la página) y fondo.
//
// Un archivo de escenas (ver herramientas/ejemplos/singapur-isometrico/escenas.js) solo hace:
//   DUR = 378.54;                                   // duración total (s) = la del audio
//   escena(ini, fin, { x, y, s }, (L, t) => { … });  // dibuja con L (Lienzo de motor.js) en el instante t
// y opcionalmente reasigna fondo(ctx) / FONDO_CSS para cambiar el fondo.
//
// Cada escena entra subiendo con rebote (0,75 s) y la anterior sale hacia arriba desvaneciéndose (0,35 s)
// mientras la nueva entra: así nunca hay cortes secos. Dentro de una escena la cámara se acerca un 3 %.
'use strict';

var DUR = 0;                       // lo fija el archivo de escenas
var AMB_CONGELADO = false;         // true en la versión simple (página): el ambiente queda quieto
var _ambT = 0;
// Tiempo para movimientos de AMBIENTE (tráfico que fluye, relojes, humo…): usa AMB(t) en vez de t para
// todo lo que se mueve sin parar; así la versión para la página puede congelarlo y deduplicar fotogramas.
function AMB(t) { return AMB_CONGELADO ? _ambT : t; }
var TRANSICION = { entra: 0.75, sale: 0.35, subida: 620, bajada: 260, acercamiento: 0.03 };

var fondo = function (ctx) {
  const g = ctx.createLinearGradient(0, 0, 0, H);
  g.addColorStop(0, '#eef6f3'); g.addColorStop(1, '#cfe4df');
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  ctx.globalAlpha = 0.35; ctx.fillStyle = '#ffffff';
  ctx.beginPath(); ctx.ellipse(300, 160, 380, 200, 0, 0, Math.PI * 2); ctx.fill();
  ctx.beginPath(); ctx.ellipse(1650, 900, 420, 220, 0, 0, Math.PI * 2); ctx.fill();
  ctx.globalAlpha = 1;
};
// El mismo fondo en CSS (la versión para la página lo pone en un div; sin ids de SVG, ver GUIA-IA.md)
var FONDO_CSS = 'background:radial-gradient(ellipse 30% 28% at 15% 15%,rgba(255,255,255,0.35),rgba(255,255,255,0) 100%),radial-gradient(ellipse 33% 30% at 86% 84%,rgba(255,255,255,0.35),rgba(255,255,255,0) 100%),linear-gradient(180deg,#eef6f3,#cfe4df)';
var FONDO_BG = '#dcece8';          // color de la diapositiva debajo del degradado

// ── Utilidades ──
const bordes = (x, a, b, m = 0.7) => clamp(Math.min(x - a, b - x) / m);   // opacidad: aparece/desaparece en los bordes de la plataforma
function conAlfa(L, op, fn) { if (op <= 0.01) return; const a0 = L.alfa; L.alfa *= op; fn(); L.alfa = a0; }

// ── Escenas ──
const ESCENAS = [];
/** ini, fin en segundos (fin = inicio de la siguiente); cam = { x, y, s } (centro de proyección y zoom). */
function escena(ini, fin, cam, dibujar) { ESCENAS.push({ ini, fin, cam, dibujar }); }

function escenasEn(t) {
  const out = [];
  ESCENAS.forEach((e, i) => {
    const sigue = i + 1 < ESCENAS.length;
    if (t >= e.ini && t < e.fin + (sigue ? TRANSICION.sale : 0)) out.push(e);
  });
  return out;
}

/** Los lienzos (uno por escena visible) del instante t, listos para dibujarCanvas o aSVG. */
function componer(t) {
  const lienzos = [];
  for (const e of escenasEn(t)) {
    const L = new Lienzo();
    L.cam = { ...L.cam, ...e.cam };
    if (!AMB_CONGELADO) L.cam.s *= 1 + TRANSICION.acercamiento * seg(t, e.ini, e.fin);   // acercamiento lento (solo en el MP4)
    const ent = seg(t, e.ini, e.ini + TRANSICION.entra), sal = seg(t, e.fin, e.fin + TRANSICION.sale);
    if (e.ini > 0.01 && ent < 1) { L.dy = (1 - eob(ent, 1.3)) * TRANSICION.subida; L.alfa = clamp(ent * 2.2); }
    if (sal > 0) { L.dy = -ei(sal) * TRANSICION.bajada; L.alfa = 1 - sal; }
    _ambT = Math.max(e.ini, e.fin - 1);
    e.dibujar(L, t);
    lienzos.push(L);
  }
  return lienzos;
}

function pintar(ctx, t) { fondo(ctx); for (const L of componer(t)) dibujarCanvas(ctx, L); }
