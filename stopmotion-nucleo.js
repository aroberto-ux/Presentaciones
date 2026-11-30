// Núcleo del stop motion: lógica sin interfaz.
//
// Cada diapositiva es un fotograma. La animación se reproduce a `fps` cuadros por segundo y cada
// fotograma se mantiene `exp` cuadros (exposición: 1 = «en unos», 2 = «en doses»…).
//
// Las funciones `azar01`, `componentesDe` y `motorAnimacion` no usan nada de fuera: se copian tal cual
// (con .toString()) dentro del HTML animado que se exporta, para que se vea igual que en el editor.

import { nodoDesdeHTML } from './sanitize.js?v=2026.11.29-f';
import { htmlDeNodo, nuevoId, r1, idsOrdenados, expDe, ANCHO, ALTO, limpiarHtmlElemento } from './slides.js?v=2026.11.29-f';

// ═════════════════════════════════════════════════════════════════════════
//  Funciones autónomas (también van dentro del HTML exportado)
// ═════════════════════════════════════════════════════════════════════════

/** Número pseudoaleatorio en [0, 1) que siempre es el mismo para (a, b). */
export function azar01(a, b) {
  var x = Math.imul((a | 0) ^ 0x9e3779b9, 0x85ebca6b) ^ Math.imul(((b | 0) + 0x632be5ab) | 0, 0xc2b2ae35);
  x ^= x >>> 15; x = Math.imul(x, 0x2c1b3c6d);
  x ^= x >>> 12; x = Math.imul(x, 0x297a2d39);
  x ^= x >>> 15;
  return (x >>> 0) / 4294967296;
}

/**
 * Agrupa las piezas de un fotograma.
 * - Las que tienen el mismo `g` (atributo data-grupo) forman un grupo.
 * - Las piezas pequeñas sin grupo que se tocan entre sí forman un «personaje» automático.
 * - Las grandes (fondos, suelo, colinas) quedan solas.
 * @param {{x:number,y:number,w:number,h:number,g?:string}[]} cajas
 * @returns {{m:number[], grupo:boolean}[]} conjuntos de índices
 */
export function componentesDe(cajas, W, H) {
  var n = cajas.length, padre = [], i, j;
  for (i = 0; i < n; i++) padre.push(i);
  function raiz(k) { while (padre[k] !== k) { padre[k] = padre[padre[k]]; k = padre[k]; } return k; }
  function unir(a, b) { a = raiz(a); b = raiz(b); if (a !== b) padre[b] = a; }
  var lim = W * H * 0.08, primero = {}, chico = [];
  for (i = 0; i < n; i++) {
    var c = cajas[i];
    chico.push(!c.g && c.w * c.h <= lim && c.w < W * 0.6 && c.h < H * 0.6);
    if (c.g) { if (primero[c.g] == null) primero[c.g] = i; else unir(primero[c.g], i); }
  }
  var t = 2;
  for (i = 0; i < n; i++) {
    if (!chico[i]) continue;
    var a = cajas[i];
    for (j = i + 1; j < n; j++) {
      if (!chico[j]) continue;
      var b = cajas[j];
      if (a.x - t < b.x + b.w && b.x - t < a.x + a.w && a.y - t < b.y + b.h && b.y - t < a.y + a.h) unir(i, j);
    }
  }
  var mapa = {}, out = [];
  for (i = 0; i < n; i++) {
    var r = raiz(i);
    if (!mapa[r]) { mapa[r] = { m: [], grupo: !!cajas[i].g }; out.push(mapa[r]); }
    mapa[r].m.push(i);
  }
  return out;
}

/**
 * Motor de reproducción. Recibe los fotogramas ya pintados (elementos .diap) y los muestra uno a uno.
 * @param {object} o
 * @param {HTMLElement[]} o.cuadros   un elemento .diap por fotograma (se ocultan y se muestran)
 * @param {number[]} o.exps           cuántos cuadros dura cada fotograma
 * @param {number} o.fps              cuadros por segundo
 * @param {boolean} o.bucle           volver a empezar al terminar
 * @param {number} o.vib              vibración de recorte (0 = ninguna … 3 = fuerte)
 * @param {HTMLMediaElement} [o.audio] audio que marca el tiempo (opcional)
 * @param {Function} [o.alTick]       (indice, tick, totalTicks) en cada cuadro nuevo
 * @param {Function} [o.alTerminar]   al llegar al final sin bucle
 */
export function motorAnimacion(o) {
  var cuadros = o.cuadros, exps = [], fps = 12, bucle = true, vib = 0, labios = '';
  var inicio = [], total = 0, actual = -1, tick = 0, jugando = false, raf = 0, t0 = 0, tick0 = 0;
  var unidadesCache = [], variante = -1;
  var AMP = [0, 0.9, 2, 3.6], ROT = [0, 0.45, 1, 1.8];
  var W = 1280, H = 720;

  function config(c) {
    if (c.exps) exps = c.exps.map(function (e) { return Math.max(1, Math.round(e) || 1); });
    if (c.fps) fps = c.fps;
    if (c.bucle != null) bucle = !!c.bucle;
    if (c.vib != null) { vib = c.vib | 0; if (actual >= 0) vibrar(actual, true); }
    if (c.labios != null) labios = typeof c.labios === 'string' ? c.labios : '';
    inicio = []; total = 0;
    for (var i = 0; i < cuadros.length; i++) { inicio.push(total); total += exps[i] || 1; }
  }

  function indiceDeTick(t) {
    var lo = 0, hi = inicio.length - 1;
    while (lo < hi) { var mid = (lo + hi + 1) >> 1; if (inicio[mid] <= t) lo = mid; else hi = mid - 1; }
    return lo;
  }

  // Unidades que vibran: grupos y personajes (3 piezas o más que se tocan). Los fondos no se mueven.
  function unidades(i) {
    if (unidadesCache[i]) return unidadesCache[i];
    var hijos = [], cajas = [], c = cuadros[i].children;
    for (var k = 0; k < c.length; k++) {
      var n = c[k];
      if (!n.getAttribute || n.getAttribute('data-t') === 'estilo') continue;
      hijos.push(n);
      // posición desde el estilo en línea: así también se mide bien una pieza oculta (p. ej. una boca que aún no se ve)
      var st = n.style, px = function (v, alt) { var f = parseFloat(v); return isFinite(f) ? f : alt; };
      cajas.push({ x: px(st.left, n.offsetLeft), y: px(st.top, n.offsetTop), w: px(st.width, n.offsetWidth), h: px(st.height, n.offsetHeight), g: n.getAttribute('data-grupo') || '' });
    }
    var comps = componentesDe(cajas, W, H), us = [];
    comps.forEach(function (cp) {
      if (!cp.grupo && cp.m.length < 3) return;
      var x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
      var miembros = cp.m.map(function (k) {
        var b = cajas[k];
        x0 = Math.min(x0, b.x); y0 = Math.min(y0, b.y); x1 = Math.max(x1, b.x + b.w); y1 = Math.max(y1, b.y + b.h);
        return { n: hijos[k], cx: b.x + b.w / 2, cy: b.y + b.h / 2 };
      });
      us.push({ miembros: miembros, cx: (x0 + x1) / 2, cy: (y0 + y1) / 2 });
    });
    unidadesCache[i] = us;
    return us;
  }

  function limpiar(i) {
    var c = cuadros[i].children;
    for (var k = 0; k < c.length; k++) if (c[k].style) { c[k].style.translate = ''; c[k].style.rotate = ''; }
  }

  /** Aplica la vibración del fotograma i con la variante v (0, 1 o 2). */
  function vibrar(i, forzar, v) {
    if (v == null) v = Math.floor(tick / 2) % 3;
    if (!forzar && v === variante) return;
    variante = v;
    if (!vib) { limpiar(i); return; }
    var amp = AMP[vib], rot = ROT[vib], semilla = i * 131 + v * 17 + 7;
    unidades(i).forEach(function (u, k) {
      var dx = (azar01(semilla, k * 3 + 1) * 2 - 1) * amp;
      var dy = (azar01(semilla, k * 3 + 2) * 2 - 1) * amp;
      var dr = (azar01(semilla, k * 3 + 3) * 2 - 1) * rot;
      var th = dr * Math.PI / 180, cs = Math.cos(th), sn = Math.sin(th);
      u.miembros.forEach(function (m) {
        var rx = m.cx - u.cx, ry = m.cy - u.cy;
        var tx = rx * cs - ry * sn - rx + dx, ty = rx * sn + ry * cs - ry + dy;
        m.n.style.translate = tx.toFixed(2) + 'px ' + ty.toFixed(2) + 'px';
        m.n.style.rotate = dr.toFixed(3) + 'deg';
      });
    });
  }

  /** Nivel de boca del cuadro t: de la pista de labios o, si no hay, un aleteo genérico. */
  function nivelBoca(t) {
    if (labios) return labios.charAt(t) || '0';
    return String([2, 1, 0, 1][Math.floor(t / 2) % 4]);
  }

  /** Muestra el fotograma i (y su vibración). v fija la variante de vibración y b el nivel de boca (para exportar). */
  function mostrar(i, v, b) {
    i = Math.max(0, Math.min(cuadros.length - 1, i));
    if (i !== actual) {
      if (actual >= 0 && cuadros[actual]) { cuadros[actual].style.display = 'none'; limpiar(actual); }
      cuadros[i].style.display = '';
      actual = i; variante = -1;
    }
    var nb = b != null ? String(b) : nivelBoca(tick);
    if (cuadros[i].getAttribute('data-nivel') !== nb) cuadros[i].setAttribute('data-nivel', nb);
    vibrar(i, v != null, v);
  }

  function irTick(t, avisar) {
    if (!total) return;
    tick = Math.max(0, Math.min(total - 1, t | 0));
    mostrar(indiceDeTick(tick));
    if (avisar !== false && o.alTick) o.alTick(actual, tick, total);
  }

  function ahoraTick() {
    if (o.audio && !o.audio.paused && o.audio.duration) return Math.floor(o.audio.currentTime * fps);
    return tick0 + Math.floor((performance.now() - t0) * fps / 1000);
  }

  function bucleRaf() {
    if (!jugando) return;
    var t = ahoraTick();
    if (t >= total) {
      if (bucle) {
        if (o.audio && !o.audio.paused && o.audio.duration) t = t % total;
        else { tick0 = 0; t0 = performance.now(); t = 0; }
      } else {
        irTick(total - 1);
        pausa();
        if (o.alTerminar) o.alTerminar();
        return;
      }
    }
    if (t !== tick) irTick(t);
    raf = requestAnimationFrame(bucleRaf);
  }

  function play() {
    if (jugando || !total) return;
    if (tick >= total - 1 && !bucle) tick = 0;
    jugando = true; tick0 = tick; t0 = performance.now();
    if (o.audio) { try { o.audio.currentTime = tick / fps; var p = o.audio.play(); if (p && p.catch) p.catch(function () {}); } catch (e) { /* sin audio */ } }
    irTick(tick);
    raf = requestAnimationFrame(bucleRaf);
  }

  function pausa() {
    jugando = false;
    cancelAnimationFrame(raf);
    if (o.audio) { try { o.audio.pause(); } catch (e) { /* ignorar */ } }
  }

  config({ exps: o.exps, fps: o.fps, bucle: o.bucle, vib: o.vib });
  for (var k = 0; k < cuadros.length; k++) cuadros[k].style.display = 'none';

  return {
    play: play,
    pausa: pausa,
    alternar: function () { if (jugando) pausa(); else play(); },
    ir: function (i) { var was = jugando; if (was) pausa(); irTick(inicio[Math.max(0, Math.min(cuadros.length - 1, i))] || 0); if (was) play(); },
    irTick: function (t) { var was = jugando; if (was) pausa(); irTick(t); if (was) play(); },
    mostrar: mostrar,
    config: config,
    get jugando() { return jugando; },
    get indice() { return actual; },
    get tick() { return tick; },
    get total() { return total; },
    get fps() { return fps; },
    inicioDe: function (i) { return inicio[i] || 0; },
    destruir: function () { pausa(); },
  };
}

// ═════════════════════════════════════════════════════════════════════════
//  Tiempo
// ═════════════════════════════════════════════════════════════════════════

/** «0:03.25» a partir de segundos. */
export function formatoTiempo(seg) {
  const s = Math.max(0, seg);
  const m = Math.floor(s / 60);
  const r = s - m * 60;
  return `${m}:${r < 10 ? '0' : ''}${r.toFixed(2)}`;
}

export function duracionTotal(slides, anim) {
  return slides.reduce((a, s) => a + expDe(s, anim), 0) / anim.fps;
}

// ═════════════════════════════════════════════════════════════════════════
//  Geometría de un elemento guardado (HTML)
// ═════════════════════════════════════════════════════════════════════════

const num = (v) => { const x = parseFloat(v); return Number.isFinite(x) ? x : null; };

function rotDe(st) {
  const m = /rotate\((-?[\d.]+)deg\)/.exec(st.transform || '');
  return m ? parseFloat(m[1]) : 0;
}

function fijarRot(st, deg) {
  let t = (st.transform || '').replace(/rotate\([^)]*\)/, '').trim();
  if (Math.abs(deg) > 0.001) t = (t + ` rotate(${r1(deg)}deg)`).trim();
  st.transform = t;
}

/** Firma de un elemento sin su posición, tamaño, giro ni opacidad (para emparejar piezas entre fotogramas). */
function firmaSinGeo(h) {
  const r = nodoDesdeHTML(h);
  if (!r) return h;
  const st = r.nodo.style;
  for (const p of ['left', 'top', 'width', 'height', 'transform', 'opacity', 'translate', 'rotate', 'z-index']) st.removeProperty(p);
  return r.nodo.outerHTML;
}

function geoDe(h) {
  const r = nodoDesdeHTML(h);
  if (!r) return null;
  const st = r.nodo.style;
  return {
    x: num(st.left) ?? 0, y: num(st.top) ?? 0, w: num(st.width), h: num(st.height),
    r: rotDe(st), o: num(st.opacity) ?? 1, t: r.nodo.getAttribute('data-t') || '',
  };
}

// ═════════════════════════════════════════════════════════════════════════
//  Papel cebolla: lo que cambió entre dos fotogramas
// ═════════════════════════════════════════════════════════════════════════

/** Elementos de `otro` que no están idénticos en `actual` (lo que se movió o cambió). */
export function diferenciaCebolla(otro, actual) {
  const iguales = new Set(Object.values((actual && actual.el) || {}).map((e) => e.h));
  const el = {};
  for (const [id, e] of Object.entries((otro && otro.el) || {})) {
    if (!iguales.has(e.h) && !/data-t="estilo"/.test(e.h)) el[id] = e;
  }
  return el;
}

// ═════════════════════════════════════════════════════════════════════════
//  Intermedios (interpolación entre dos fotogramas)
// ═════════════════════════════════════════════════════════════════════════

/** Empareja los elementos de A con los de B: mismo id, luego misma firma y, por último, mismo tipo y capa cercanos. */
export function emparejar(a, b) {
  const ea = a.el || {}, eb = b.el || {};
  const libresB = new Set(Object.keys(eb));
  const pares = [];
  const sinPar = [];
  const geo = {}, firma = {};
  const g = (lado, id, h) => (geo[lado + id] ||= geoDe(h));
  const f = (lado, id, h) => (firma[lado + id] ||= firmaSinGeo(h));
  const dist = (p, q) => Math.hypot((p.x + (p.w || 0) / 2) - (q.x + (q.w || 0) / 2), (p.y + (p.h || 0) / 2) - (q.y + (q.h || 0) / 2));

  const idsA = idsOrdenados(a);
  for (const id of idsA) if (libresB.has(id)) { pares.push([id, id]); libresB.delete(id); }
  const pendientes = idsA.filter((id) => !pares.some((p) => p[0] === id));
  for (const pasada of [1, 2]) {
    for (const id of pendientes.slice()) {
      const ga = g('a', id, ea[id].h);
      if (!ga) continue;
      let mejor = null, md = Infinity;
      for (const idb of libresB) {
        const gb = g('b', idb, eb[idb].h);
        if (!gb) continue;
        const ok = pasada === 1 ? f('a', id, ea[id].h) === f('b', idb, eb[idb].h) : (ga.t === gb.t && ea[id].z === eb[idb].z);
        if (!ok) continue;
        const d = dist(ga, gb);
        if (d < md && (pasada === 1 || d < 260)) { md = d; mejor = idb; }
      }
      if (mejor) { pares.push([id, mejor]); libresB.delete(mejor); pendientes.splice(pendientes.indexOf(id), 1); }
    }
  }
  for (const id of pendientes) sinPar.push(['a', id]);
  for (const id of libresB) sinPar.push(['b', id]);
  return { pares, sinPar };
}

const suave = (t) => t * t * (3 - 2 * t);
const lerp = (p, q, t) => p + (q - p) * t;

function interpolarHtml(ha, hb, t) {
  const base = nodoDesdeHTML(t < 0.5 ? ha : hb);
  const A = geoDe(ha), B = geoDe(hb);
  if (!base || !A || !B) return t < 0.5 ? ha : hb;
  const st = base.nodo.style;
  st.left = r1(lerp(A.x, B.x, t)) + 'px';
  st.top = r1(lerp(A.y, B.y, t)) + 'px';
  if (A.w != null && B.w != null) st.width = r1(lerp(A.w, B.w, t)) + 'px';
  if (A.h != null && B.h != null) st.height = r1(lerp(A.h, B.h, t)) + 'px';
  let dr = B.r - A.r;
  if (dr > 180) dr -= 360; else if (dr < -180) dr += 360;
  fijarRot(st, A.r + dr * t);
  const op = lerp(A.o, B.o, t);
  if (Math.abs(op - 1) < 0.005) st.removeProperty('opacity'); else st.opacity = String(Math.round(op * 1000) / 1000);
  return htmlDeNodo(base.nodo);
}

/**
 * Fotogramas intermedios entre A y B (sin incluirlos).
 * @returns {{bg:string, notas:string, el:object, exp?:number}[]}
 */
export function intermedios(a, b, n, { suavizar = true, exp = null } = {}) {
  const { pares, sinPar } = emparejar(a, b);
  const out = [];
  for (let k = 1; k <= n; k++) {
    const t0 = k / (n + 1);
    const t = suavizar ? suave(t0) : t0;
    const el = {};
    for (const [ida, idb] of pares) {
      const za = a.el[ida].z, zb = b.el[idb].z;
      el[ida] = { z: t < 0.5 ? za : zb, h: interpolarHtml(a.el[ida].h, b.el[idb].h, t) };
    }
    for (const [lado, id] of sinPar) {
      const src = lado === 'a' ? a : b;
      if ((lado === 'a' && t < 0.5) || (lado === 'b' && t >= 0.5)) el[el[id] ? nuevoId() : id] = { ...src.el[id] };
    }
    const notas = `Intermedio ${k}/${n}`;
    out.push({ bg: t < 0.5 ? (a.bg || '#ffffff') : (b.bg || '#ffffff'), notas, el, ...(exp ? { exp } : {}) });
  }
  return { fotogramas: out, emparejados: pares.length, sueltos: sinPar.length };
}

// ═════════════════════════════════════════════════════════════════════════
//  Grupos: mover, girar, escalar y voltear varias piezas como una
// ═════════════════════════════════════════════════════════════════════════

/**
 * Transforma nodos vivos del lienzo como una unidad.
 * @param {{n:HTMLElement, x,y,w,h,r}[]} piezas  con su caja (leerCaja)
 * @param {{dx?:number, dy?:number, giro?:number, escala?:number, voltear?:boolean}} op
 */
export function transformarPiezas(piezas, op) {
  if (!piezas.length) return;
  let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
  for (const p of piezas) { x0 = Math.min(x0, p.x); y0 = Math.min(y0, p.y); x1 = Math.max(x1, p.x + p.w); y1 = Math.max(y1, p.y + p.h); }
  const gx = (x0 + x1) / 2, gy = (y0 + y1) / 2;
  const th = ((op.giro || 0) * Math.PI) / 180, cs = Math.cos(th), sn = Math.sin(th);
  const k = op.escala || 1;
  for (const p of piezas) {
    const st = p.n.style;
    let cx = p.x + p.w / 2, cy = p.y + p.h / 2, w = p.w, h = p.h, r = p.r;
    if (op.voltear) { cx = 2 * gx - cx; r = -r; }
    if (k !== 1) {
      cx = gx + (cx - gx) * k; cy = gy + (cy - gy) * k; w *= k; h *= k;
      if (st.width) st.width = r1(w) + 'px';
      if (st.height) st.height = r1(h) + 'px';
      const fs = num(st.fontSize);
      if (fs) st.fontSize = r1(fs * k) + 'px';
      const bw = num(st.borderWidth);
      if (bw && bw > 1) st.borderWidth = r1(Math.max(1, bw * k)) + 'px';
    }
    if (th) {
      const rx = cx - gx, ry = cy - gy;
      cx = gx + rx * cs - ry * sn; cy = gy + rx * sn + ry * cs; r += op.giro;
    }
    cx += op.dx || 0; cy += op.dy || 0;
    st.left = r1(cx - w / 2) + 'px';
    st.top = r1(cy - h / 2) + 'px';
    if (op.voltear || th) fijarRot(st, ((r % 360) + 540) % 360 - 180);
  }
}

/** Cajas de los nodos vivos del lienzo (sin el elemento de estilo). */
export function cajasDeNodos(nodos) {
  return nodos.map((n) => {
    const s = n.style;
    const x = num(s.left) ?? n.offsetLeft ?? 0, y = num(s.top) ?? n.offsetTop ?? 0;
    return { id: n.dataset.eid, x, y, w: n.offsetWidth || num(s.width) || 0, h: n.offsetHeight || num(s.height) || 0, g: n.getAttribute('data-grupo') || '' };
  });
}

/**
 * Piezas que se mueven con `id`: su grupo (data-grupo) o, si no tiene, las piezas pequeñas que se tocan.
 * @returns {{ids:string[], tipo:'grupo'|'auto'|'pieza', nombre?:string}}
 */
export function unidadDe(nodos, id) {
  const cajas = cajasDeNodos(nodos);
  const i = cajas.findIndex((c) => c.id === id);
  if (i < 0) return { ids: [id], tipo: 'pieza' };
  const comp = componentesDe(cajas, ANCHO, ALTO).find((c) => c.m.includes(i));
  if (!comp || comp.m.length < 2) return { ids: [id], tipo: 'pieza' };
  return { ids: comp.m.map((k) => cajas[k].id), tipo: comp.grupo ? 'grupo' : 'auto', nombre: cajas[i].g || '' };
}

export function nombreGrupoNuevo(slides) {
  const usados = new Set();
  for (const s of slides) for (const e of Object.values(s.el || {})) { const m = /data-grupo="([\w-]+)"/.exec(e.h); if (m) usados.add(m[1]); }
  let k = 1;
  while (usados.has('personaje' + k)) k++;
  return 'personaje' + k;
}

// ═════════════════════════════════════════════════════════════════════════
//  Plantillas: personaje de papel recortado y escena
// ═════════════════════════════════════════════════════════════════════════

export const COLORES_PERSONAJE = [
  { nombre: 'Gorro naranja, chaqueta verde', gorro: '#ef6c00', ropa: '#1b5e20', pantalon: '#1e293b' },
  { nombre: 'Gorro amarillo, chaqueta turquesa', gorro: '#facc15', ropa: '#00796b', pantalon: '#1e293b' },
  { nombre: 'Gorro rojo, chaqueta azul', gorro: '#dc2626', ropa: '#1d4ed8', pantalon: '#334155' },
  { nombre: 'Gorro morado, chaqueta roja', gorro: '#7c3aed', ropa: '#b91c1c', pantalon: '#3f3f46' },
  { nombre: 'Gorro azul, chaqueta naranja', gorro: '#0369a1', ropa: '#ea580c', pantalon: '#1f2937' },
];

const PIEL = ['#fdd9b5', '#e8b48a', '#c68a5e', '#8d5a3b'];

/**
 * Personaje recortado (unas 17 piezas con el mismo data-grupo). (x, y) = esquina superior izquierda de la cabeza.
 * @returns {string[]} HTML de cada pieza, de atrás hacia adelante
 */
export function piezasPersonaje(x, y, colores = COLORES_PERSONAJE[0], grupo = 'personaje1', piel = PIEL[0]) {
  const B = 'border:3px solid #1c1917', S = 'box-shadow:4px 6px 0px rgba(0,0,0,0.22)';
  const p = (l, t, w, h, css) => `<div data-t="forma" data-grupo="${grupo}" style="position:absolute;left:${x + l}px;top:${y + t}px;width:${w}px;height:${h}px;${css}"></div>`;
  return [
    p(-16, 74, 34, 54, `background:#37474f;${B};border-radius:10px;${S}`), // mochila
    p(21, 136, 22, 36, `background:${colores.pantalon};${B};border-radius:4px;transform:rotate(-8deg)`), // pierna izq
    p(41, 136, 22, 36, `background:${colores.pantalon};${B};border-radius:4px;transform:rotate(8deg)`), // pierna der
    p(12, 166, 32, 14, `background:#0f172a;border-radius:8px 8px 2px 2px;box-shadow:2px 3px 0px rgba(0,0,0,0.3)`), // zapato izq
    p(44, 166, 32, 14, `background:#0f172a;border-radius:8px 8px 2px 2px;box-shadow:2px 3px 0px rgba(0,0,0,0.3)`), // zapato der
    p(-9, 82, 22, 44, `background:${colores.ropa};${B};border-radius:12px;transform:rotate(14deg)`), // brazo izq
    p(67, 82, 22, 44, `background:${colores.ropa};${B};border-radius:12px;transform:rotate(-14deg)`), // brazo der
    p(3, 72, 74, 72, `background:${colores.ropa};${B};border-radius:18px 18px 8px 8px;${S}`), // cuerpo
    p(-13, 116, 20, 20, `background:${colores.gorro};border:2px solid #1c1917;border-radius:50%`), // mano izq
    p(73, 116, 20, 20, `background:${colores.gorro};border:2px solid #1c1917;border-radius:50%`), // mano der
    p(36, 84, 6, 52, `background:#1c1917;border-radius:3px;opacity:0.5`), // cremallera
    p(0, 4, 80, 78, `background:${piel};${B};border-radius:50%;${S}`), // cabeza
    p(0, 0, 80, 32, `background:${colores.gorro};${B};border-radius:40px 40px 6px 6px`), // gorro
    p(28, -16, 24, 18, `background:#ffffff;border:2px solid #1c1917;border-radius:50%`), // pompón
    p(19, 32, 20, 24, `background:#ffffff;border:2px solid #1c1917;border-radius:50%;transform:rotate(-8deg)`), // ojo izq
    p(39, 32, 20, 24, `background:#ffffff;border:2px solid #1c1917;border-radius:50%;transform:rotate(8deg)`), // ojo der
    p(27, 41, 6, 6, 'background:#000000;border-radius:50%'), // pupila izq
    p(43, 41, 6, 6, 'background:#000000;border-radius:50%'), // pupila der
    p(31, 62, 18, 9, `background:#7f1d1d;border:2px solid #1c1917;border-radius:0 0 12px 12px`), // boca
  ];
}

/** Escena de papel recortado para empezar una animación. */
export function escenaInicial() {
  const B = 'border:3px solid #1c1917', S = 'box-shadow:4px 6px 0px rgba(0,0,0,0.22)';
  const f = (l, t, w, h, css) => `<div data-t="forma" style="position:absolute;left:${l}px;top:${t}px;width:${w}px;height:${h}px;${css}"></div>`;
  const els = [
    f(0, 0, 1280, 540, 'background:#d8f3dc'),
    f(1110, 40, 88, 88, `background:#fde68a;${B};border-radius:50%;${S}`),
    f(110, 60, 170, 52, `background:#ffffff;border:2px solid #1c1917;border-radius:30px;${S}`),
    f(880, 96, 190, 56, `background:#ffffff;border:2px solid #1c1917;border-radius:30px;${S}`),
    f(-80, 340, 620, 260, `background:#52b788;${B};border-radius:260px 260px 0 0;${S}`),
    f(420, 310, 540, 290, `background:#40916c;${B};border-radius:240px 240px 0 0;${S}`),
    f(840, 350, 520, 250, `background:#2d6a4f;${B};border-radius:220px 220px 0 0;${S}`),
    f(0, 520, 1280, 200, `background:#74c69d;border-top:3px solid #1c1917`),
    f(0, 555, 1280, 95, 'background:#475569;border-top:3px solid #1c1917;border-bottom:3px solid #1c1917'),
    ...[90, 350, 610, 870, 1110].map((x) => f(x, 598, 120, 10, 'background:#facc15;border-radius:4px')),
    f(330, 190, 620, 130, `background:#fffbeb;${B};border-radius:16px;transform:rotate(-1.5deg);box-shadow:7px 10px 0px rgba(0,0,0,0.28)`),
    `<div data-t="texto" style="position:absolute;left:350px;top:221px;width:580px;font-size:44px;font-weight:900;color:#102a1d;text-align:center;line-height:1.1;transform:rotate(-1.5deg);font-family:'Comic Sans MS','Chalkboard SE',sans-serif">Escribe tu título</div>`,
    ...piezasPersonaje(200, 368, COLORES_PERSONAJE[0], 'personaje1'),
  ];
  return els;
}

/** Datos de una diapositiva con la escena inicial (fondo, colinas, calle, cartel y un personaje). */
export function diapositivaEscena() {
  const el = {};
  escenaInicial().forEach((html, i) => {
    const limpio = limpiarHtmlElemento(html);
    if (limpio) el[nuevoId()] = { z: i + 1, h: limpio };
  });
  return { bg: '#d8f3dc', notas: 'Fotograma 1', el };
}

/**
 * Pista de labios a partir de un audio: un dígito por cuadro (0 cerrada, 1 entreabierta, 2 abierta).
 * Sigue las sílabas: la boca se abre en cada pico de la voz y se cierra en los valles entre sílabas.
 * muestras: Float32Array mono; sr: frecuencia; desde: segundo del audio en que empieza la animación.
 */
export function labiosDesdeAudio(muestras, sr, fps, desde, cuadros) {
  const PASO = 0.01, hop = Math.round(sr * PASO), n = Math.floor(muestras.length / hop);
  // envolvente en dB cada 10 ms (ventana de 20 ms), suavizada con media de 3
  const e = new Float64Array(n);
  for (let k = 0; k < n; k++) {
    let suma = 0, c = 0;
    for (let j = k * hop; j < Math.min(muestras.length, k * hop + 2 * hop); j++) { suma += muestras[j] * muestras[j]; c++; }
    e[k] = c ? 10 * Math.log10(suma / c + 1e-12) : -120;
  }
  const es = Float64Array.from(e);
  for (let k = 1; k < n - 1; k++) es[k] = (e[k - 1] + e[k] + e[k + 1]) / 3;
  const voz = Array.from(es).filter((v) => v > -60).sort((x, y) => x - y);
  if (!voz.length) return '0'.repeat(cuadros);
  const ref = voz[Math.floor(voz.length * 0.95)];
  const piso = Math.max(ref - 30, -50), rango = Math.max(1, ref - piso);
  const norm = (k) => (es[k] - piso) / rango;
  const sonora = new Uint8Array(n), pico = new Uint8Array(n), valle = new Uint8Array(n);
  for (let k = 0; k < n; k++) sonora[k] = norm(k) > 0.2 ? 1 : 0;
  const maxEn = (a, b) => { let m = -Infinity; for (let j = Math.max(0, a); j < Math.min(n, b); j++) if (es[j] > m) m = es[j]; return m; };
  const minEn = (a, b) => { let m = Infinity; for (let j = Math.max(0, a); j < Math.min(n, b); j++) if (es[j] < m) m = es[j]; return m; };
  for (let k = 0; k < n; k++) {
    // pico de sílaba: máximo en ±50 ms que sobresale ≥ 2,5 dB del valle más cercano (±80 ms)
    if (sonora[k] && es[k] >= maxEn(k - 5, k + 6) && es[k] - minEn(k - 8, k + 9) >= 2.5) pico[k] = 1;
    // valle entre sílabas: mínimo en ±40 ms que queda ≥ 3 dB bajo el pico vecino (±100 ms)
    if (es[k] <= minEn(k - 4, k + 5) && maxEn(k - 10, k + 11) - es[k] >= 3) valle[k] = 1;
  }
  const niv = new Array(cuadros);
  for (let t = 0; t < cuadros; t++) {
    let ka = Math.floor((desde + t / fps) / PASO);
    let kb = Math.max(ka + 1, Math.floor((desde + (t + 1) / fps) / PASO));
    ka = Math.min(ka, n); kb = Math.min(kb, n);
    let son = 0, picoMax = -Infinity, hayValle = false;
    for (let k = ka; k < kb; k++) { son += sonora[k]; if (pico[k]) picoMax = Math.max(picoMax, norm(k)); if (valle[k]) hayValle = true; }
    if (kb <= ka || son / (kb - ka) < 0.4) niv[t] = 0;
    else if (picoMax > -Infinity) niv[t] = picoMax >= 0.6 ? 2 : 1;
    else niv[t] = hayValle ? 0 : 1;
  }
  // una boca no queda abierta más de dos cuadros seguidos: al tercero se cierra (aleteo de habla)
  for (let t = 0, corrida = 0; t < cuadros; t++) {
    if (niv[t]) { corrida++; if (corrida === 3) { niv[t] = 0; corrida = 0; } } else corrida = 0;
  }
  // no repetir la misma boca abierta dos cuadros seguidos
  for (let t = 1; t < cuadros; t++) if (niv[t] && niv[t] === niv[t - 1]) niv[t] = niv[t] === 2 ? 1 : 2;
  // ruido suelto en el silencio
  for (let t = 1; t < cuadros - 1; t++) {
    if (niv[t] && !niv[t - 1] && !niv[t + 1] && !sonora[Math.min(n - 1, Math.floor((desde + (t + 0.5) / fps) / PASO))]) niv[t] = 0;
  }
  return niv.join('');
}
