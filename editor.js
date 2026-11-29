// Editor: lienzo visual tipo Canva + editor de código + colaboración en vivo.

import { S, E } from './estado.js?v=2026.11.29-a';
import { h, $, $$, aviso, modal, pedir, confirmar, abrirMenu, cerrarMenu, hayModal, copiarTexto, iniciales } from './ui.js?v=2026.11.29-a';
import {
  ANCHO, ALTO, LIMITE_BYTES, TEMAS, LAYOUTS, r1, nuevoId, elementoNuevo, htmlImagen, htmlTexto,
  diapositivaDesdeLayout, reconciliar, pintarDiapositiva, aplicarFondo, htmlDeNodo, limpiarHtmlElemento,
  leerCaja, fijarRotacion, idsOrdenados, serializarCodigo, serializarElemento, parsearCodigo, parsearElemento,
  pesoDiapositiva, esEstilo, temaDePres, paletaSegura,
} from './slides.js?v=2026.11.29-a';
import { retemarDiapositiva, escalarTextoHtml } from './temas.js?v=2026.11.29-a';
import { abrirImportador } from './importar.js?v=2026.11.29-a';
import { abrirPromptIA } from './prompt-ia.js?v=2026.11.29-a';
import { abrirEditorJson } from './json-editor.js?v=2026.11.29-a';
import { nodoDesdeHTML } from './sanitize.js?v=2026.11.29-a';
import { descargarHTML, descargarJSON, imprimir } from './exportar.js?v=2026.11.29-a';
import { crearEditorCodigo, crearEditorPlano } from './codigo-editor.js?v=2026.11.29-a';
import { pintarFormula, errorTex, texAHtml, EJEMPLOS, PALETA } from './formula.js?v=2026.11.29-a';
import { interiorLinea, contraste } from './slides.js?v=2026.11.29-a';
import { crearBarraTexto } from './formato.js?v=2026.11.29-a';
import { LENGUAJES, TEMAS_CODIGO, pintarCodigo, textoDeCodigo } from './resaltar.js?v=2026.11.29-a';
import { agregarFila, quitarFila, agregarColumna, quitarColumna, alternarEncabezado, tieneEncabezado, celdaVecina } from './tabla.js?v=2026.11.29-a';
import { iniciarPaneles, alternarModoCodigo, pestanaActiva, aplicar as aplicarPaneles } from './paneles.js?v=2026.11.29-a';
import { crearStopMotion } from './stopmotion.js?v=2026.11.29-a';
import { diapositivaEscena } from './stopmotion-nucleo.js?v=2026.11.29-a';
import { visorAbierto } from './stopmotion-visor.js?v=2026.11.29-a';

let enEditor = false;
let cableado = false;
let subs = [];
let timers = {};
let miniaturas = new Map();
let indiceInicial = 0;
let irAPend = null;
let creandoInicial = false;
let panelClave = '';
let barraTexto = null;
let P = {};
let tabActual = 'diseno';
let codigoSucio = false;
let codigoBase = '';
let codigoPendiente = false;
let CE = null;                 // editor de código
let sesionAuto = null;         // cambios hechos con «aplicar al escribir» (un solo paso de deshacer)
let sincronizandoCursor = false;
let moverPendiente = false;
const ajustesCE = { tam: 13, ajuste: true, auto: false };
let arrastrandoDiap = null;
let nudge = null;
let pegados = 0;
const empuje = new Map();
let SM = null;                 // apartado de stop motion (stopmotion.js)

// ── Acceso rápido ───────────────────────────────────────────────────────

const slideActual = () => S.slides.find((s) => s.id === S.sid) || null;
const slidePorId = (id) => S.slides.find((s) => s.id === id) || null;
const nodoPorId = (id) => (id ? Array.from(E.stage.children).find((c) => c.dataset && c.dataset.eid === id) || null : null);
const nodoSel = () => nodoPorId(S.sel);
const tema = () => temaDePres(S.pres);
const copiaEl = (id) => {
  const sl = slideActual();
  const e = sl && sl.el && sl.el[id];
  return e ? { z: e.z, h: e.h } : null;
};
const maxZ = (sl) => Object.values((sl && sl.el) || {}).reduce((m, e) => Math.max(m, e.z), 0);
const esc = (t) => String(t).replace(/[&<>]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]));
const escribiendoEn = (t) => !!(t && t.closest && t.closest('input,textarea,select,[contenteditable="true"]'));

function hashStr(s) {
  let x = 2166136261;
  for (let i = 0; i < s.length; i++) { x ^= s.charCodeAt(i); x = Math.imul(x, 16777619); }
  return (x >>> 0).toString(36) + s.length;
}
const firma = (s) => hashStr((s.bg || '') + JSON.stringify(s.el || {}));

// ═════════════════════════════════════════════════════════════════════════
//  Entrada y salida
// ═════════════════════════════════════════════════════════════════════════

export function entrarEditor(pid, n) {
  prepararUnaVez();
  const idx = Math.max(0, (parseInt(n, 10) || 1) - 1);
  if (enEditor && S.pid === pid) {
    const s = S.slides[idx];
    if (s) irADiapositiva(s.id);
    return;
  }
  if (enEditor) salirEditor();

  enEditor = true;
  S.pid = pid; S.pres = null; S.slides = []; S.sid = null; S.sel = null; S.editando = null;
  S.undo = []; S.redo = []; S.usuarios = []; S.ocupado = new Set();
  indiceInicial = idx; irAPend = null; creandoInicial = false; panelClave = ''; codigoSucio = false; codigoBase = '';
  document.body.classList.add('modo-editor');
  E.vistaEditor.hidden = false;
  aplicarPaneles();
  E.stage.replaceChildren();
  E.listaDiap.replaceChildren(); miniaturas = new Map();
  E.titulo.value = '';
  E.presencia.hidden = S.store.modo !== 'firebase';
  actualizarBotonesUndo();
  cambiarTab('diseno');
  SM.entrar(pid);
  ajustarEscala();

  subs.push(S.store.suscribirPresentacion(pid, (p) => {
    if (!enEditor) return;
    if (!p) { aviso('Esa presentación no existe o ya no tienes acceso.', 'error'); location.hash = '#presentaciones'; return; }
    const animAntes = JSON.stringify((S.pres && S.pres.anim) || null);
    S.pres = p;
    if (document.activeElement !== E.titulo) E.titulo.value = p.titulo || '';
    document.title = `${p.titulo || 'Presentación'} · Presentaciones`;
    SM.alCargarPres(p);
    if (SM.activo() && animAntes !== JSON.stringify(p.anim || null)) { SM.pintarTodo(); if (!S.sel) { panelClave = ''; actualizarPanel(); } }
  }));
  subs.push(S.store.suscribirDiapositivas(pid, alRecibirSlides));
  subs.push(S.store.suscribirPresencia(pid, (lista) => { S.usuarios = lista; refrescarPresencia(); }));
  subs.push(S.store.suscribirEstado(pintarEstado));

  timers.latido = setInterval(() => publicarPresenciaYa(), 15000);
  timers.limpieza = setInterval(refrescarPresencia, 10000);
  publicarPresencia();
  pedirNombreSiHaceFalta();
  setTimeout(ajustarEscala, 0);
}

export function salirEditor() {
  if (!enEditor) return;
  if (S.editando) finalizarEdicion();
  vaciarPendientes();
  SM.salir();
  const v = visorAbierto(); if (v) v.cerrar();
  enEditor = false;
  subs.forEach((f) => { try { f(); } catch { /* ignorar */ } });
  subs = [];
  Object.values(timers).forEach((t) => { clearTimeout(t); clearInterval(t); });
  timers = {};
  if (S.pid) S.store.salirPresencia(S.pid);
  S.pid = null; S.pres = null; S.slides = []; S.sid = null; S.sel = null;
  E.vistaEditor.hidden = true;
  E.panelDer.classList.remove('abierto');
  document.body.classList.remove('modo-editor');
  document.title = 'Presentaciones';
}

function vaciarPendientes() {
  if (CE && codigoSucio && E.autoAplicar.checked) { clearTimeout(timers.auto); aplicarCodigo({ auto: true }); }
  cerrarSesionAuto();
  guardarNotas();
  if (nudge) { clearTimeout(nudge.t); const { id, antes, ids } = nudge; nudge = null; if (ids) cometerVarios(ids, antes); else terminarGesto(id, antes); }
  for (const [id, t] of empuje) { clearTimeout(t); empuje.delete(id); enviarEl(id); }
}

async function pedirNombreSiHaceFalta() {
  if (S.store.modo !== 'firebase') return;
  let guardado = '';
  try { guardado = localStorage.getItem('pres.nombre') || ''; } catch { /* ignorar */ }
  if (guardado || S.store.usuario.nombre !== 'Anónimo') return;
  await cambiarNombre('¿Cómo te llamas?');
}

async function cambiarNombre(titulo = 'Tu nombre') {
  const r = await pedir({ titulo, etiqueta: 'Así te verán las demás personas que editan', valor: S.store.usuario.nombre === 'Anónimo' ? '' : S.store.usuario.nombre, ok: 'Guardar' });
  if (r && enEditor) { S.store.setNombre(r.valor); publicarPresenciaYa(); refrescarPresencia(); }
}

// ═════════════════════════════════════════════════════════════════════════
//  Datos que llegan de la base
// ═════════════════════════════════════════════════════════════════════════

function alRecibirSlides(lista) {
  if (!enEditor) return;
  const idxPrev = Math.max(0, S.slides.findIndex((s) => s.id === S.sid));
  S.slides = lista;
  let cambioDeSlide = false;
  if (irAPend && lista.some((s) => s.id === irAPend)) {
    S.sid = irAPend; irAPend = null; cambioDeSlide = true;
  } else if (!S.sid && lista.length) {
    S.sid = lista[Math.min(indiceInicial, lista.length - 1)].id; cambioDeSlide = true;
  } else if (S.sid && !lista.some((s) => s.id === S.sid)) {
    S.sid = lista.length ? lista[Math.min(idxPrev, lista.length - 1)].id : null;
    cambioDeSlide = true;
  }
  if (cambioDeSlide) { S.sel = null; S.ocupado.clear(); E.stage.replaceChildren(); codigoSucio = false; }
  if (!lista.length && !creandoInicial) {
    creandoInicial = true;
    timers.inicial = setTimeout(async () => {
      if (enEditor && !S.slides.length) await nuevaDiapositiva('blanco', null);
      creandoInicial = false;
    }, 1800);
  }
  pintarMiniaturas();
  pintarLienzo();
  if (cambioDeSlide) actualizarHash();
  SM.alCargarPres(S.pres);
  SM.pintarTodo();
}

function pintarLienzo() {
  const sl = slideActual();
  reconciliar(E.stage, sl, S.ocupado);
  if (S.sel && !nodoSel()) S.sel = null;
  actualizarOverlay();
  actualizarPanel();
  sincronizarCodigo();
  sincronizarNotas();
  actualizarInfo();
  pintarRemotos();
  actualizarBotonesUndo();
}

function actualizarInfo() {
  const i = S.slides.findIndex((s) => s.id === S.sid);
  const sl = slideActual();
  let t = S.slides.length ? `Diapositiva ${i + 1} de ${S.slides.length}` : '';
  if (sl && pesoDiapositiva(sl) > LIMITE_BYTES * 0.85) t += ' · ¡casi al límite de tamaño!';
  E.info.textContent = t;
}

function actualizarHash() {
  const i = S.slides.findIndex((s) => s.id === S.sid);
  if (i < 0 || !S.pid) return;
  try { history.replaceState(null, '', `#presentaciones/${S.pid}/${i + 1}`); } catch { /* ignorar */ }
}

function pintarEstado(est) {
  S.estadoPendiente = est.pendientes > 0;
  const e = E.estado;
  e.classList.remove('error');
  if (S.store.modo === 'local') e.textContent = est.error ? 'No se pudo guardar en el navegador' : 'Guardado en este navegador';
  else if (est.error) {
    e.classList.add('error');
    const cod = est.error && est.error.code;
    e.textContent = cod === 'permission-denied' ? 'Sin permiso: revisa las reglas de Firestore' : 'Error al guardar';
    e.title = String((est.error && est.error.message) || est.error);
  } else if (est.pendientes > 0) e.textContent = est.enLinea ? 'Guardando…' : 'Sin conexión · se guardará al volver';
  else e.textContent = est.enLinea ? 'Guardado ✓' : 'Sin conexión';
}

// ═════════════════════════════════════════════════════════════════════════
//  Miniaturas
// ═════════════════════════════════════════════════════════════════════════

function crearMini(sid) {
  const m = h('div', { class: 'mini', dataset: { sid }, draggable: true, tabindex: 0, role: 'button', 'aria-label': 'Diapositiva' },
    h('span', { class: 'mini-num' }),
    h('div', { class: 'mini-lienzo' }, h('div', { class: 'diap' }), h('div', { class: 'mini-puntos' })),
    h('button', { class: 'mini-menu', 'aria-label': 'Opciones de la diapositiva', onclick: (e) => { e.stopPropagation(); menuDiap(e.currentTarget, sid); } }, '⋯'));
  m.addEventListener('click', () => irADiapositiva(sid));
  m.addEventListener('keydown', (e) => {
    if (e.target === m && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); irADiapositiva(sid); }
  });
  m.addEventListener('dragstart', (e) => {
    arrastrandoDiap = sid;
    e.dataTransfer.effectAllowed = 'move';
    try { e.dataTransfer.setData('text/plain', sid); } catch { /* ignorar */ }
  });
  m.addEventListener('dragend', () => { arrastrandoDiap = null; limpiarMarcasDrag(); });
  m.addEventListener('dragover', (e) => {
    if (!arrastrandoDiap || arrastrandoDiap === sid) return;
    e.preventDefault();
    const r = m.getBoundingClientRect();
    const horiz = getComputedStyle(E.listaDiap).flexDirection === 'row';
    const despues = horiz ? e.clientX - r.left > r.width / 2 : e.clientY - r.top > r.height / 2;
    limpiarMarcasDrag();
    m.classList.add(despues ? 'abajo' : 'arriba');
  });
  m.addEventListener('drop', (e) => {
    if (!arrastrandoDiap || arrastrandoDiap === sid) return;
    e.preventDefault();
    const despues = m.classList.contains('abajo');
    const mover = arrastrandoDiap;
    arrastrandoDiap = null; limpiarMarcasDrag();
    const otros = S.slides.filter((s) => s.id !== mover);
    let destino = otros.findIndex((s) => s.id === sid);
    if (despues) destino++;
    moverDiap(mover, destino);
  });
  return m;
}

function limpiarMarcasDrag() { $$('.mini.arriba,.mini.abajo', E.listaDiap).forEach((m) => m.classList.remove('arriba', 'abajo')); }

function pintarMiniaturas() {
  const cont = E.listaDiap;
  const vivos = new Set();
  S.slides.forEach((s, i) => {
    vivos.add(s.id);
    let m = miniaturas.get(s.id);
    if (!m) { m = crearMini(s.id); miniaturas.set(s.id, m); }
    if (cont.children[i] !== m) cont.insertBefore(m, cont.children[i] || null);
    m.querySelector('.mini-num').textContent = i + 1;
    const f = firma(s);
    if (m.__firma !== f) { m.__firma = f; pintarDiapositiva(m.querySelector('.diap'), s); }
    const activa = s.id === S.sid;
    m.classList.toggle('act', activa);
    if (activa) m.setAttribute('aria-current', 'true'); else m.removeAttribute('aria-current');
  });
  for (const [id, m] of miniaturas) if (!vivos.has(id)) { m.remove(); miniaturas.delete(id); }
  pintarPuntosPresencia();
  const act = miniaturas.get(S.sid);
  if (act && act.scrollIntoView) act.scrollIntoView({ block: 'nearest', inline: 'nearest' });
}

function programarMiniatura(sid) {
  clearTimeout(timers['m' + sid]);
  timers['m' + sid] = setTimeout(() => {
    const m = miniaturas.get(sid), s = slidePorId(sid);
    if (!m || !s) return;
    m.__firma = firma(s);
    pintarDiapositiva(m.querySelector('.diap'), s);
  }, 350);
  SM.programarCuadro(sid);
}

function menuDiap(ancla, sid) {
  const i = S.slides.findIndex((s) => s.id === sid);
  abrirMenu(ancla, [
    { texto: 'Duplicar', icono: '⧉', fn: () => duplicarDiap(sid) },
    { texto: 'Mover arriba', icono: '↑', deshabilitado: i <= 0, fn: () => moverDiap(sid, i - 1) },
    { texto: 'Mover abajo', icono: '↓', deshabilitado: i >= S.slides.length - 1, fn: () => moverDiap(sid, i + 1) },
    '-',
    { texto: 'Eliminar', icono: '🗑', peligro: true, fn: () => eliminarDiap(sid) },
  ], { alineado: 'der' });
}

// ═════════════════════════════════════════════════════════════════════════
//  Diapositivas: crear, mover, duplicar, eliminar
// ═════════════════════════════════════════════════════════════════════════

function ordenTras(sid) {
  const i = S.slides.findIndex((s) => s.id === sid);
  const prev = S.slides[i], sig = S.slides[i + 1];
  if (prev && sig) return (prev.orden + sig.orden) / 2;
  if (prev) return prev.orden + 1;
  return (S.slides[S.slides.length - 1] ? S.slides[S.slides.length - 1].orden : 0) + 1;
}

async function nuevaDiapositiva(layoutId, tras = S.sid) {
  const datos = { ...diapositivaDesdeLayout(layoutId, tema()), orden: ordenTras(tras) };
  const id = 's' + nuevoId().slice(1);
  irAPend = id;
  const r = await S.store.crearDiapositiva(S.pid, datos, id);
  if (!r) { irAPend = null; aviso('No se pudo crear la diapositiva.', 'error'); }
}

/** Crea varias diapositivas seguidas después de la actual (importación de guiones o de HTML). */
async function crearVarias(datos, ignoradas = 0) {
  if (!datos.length) return;
  const ref = slidePorId(S.sid);
  const prev = ref ? ref.orden : (S.slides[S.slides.length - 1] ? S.slides[S.slides.length - 1].orden : 0);
  const sig = ref ? (S.slides.find((s) => s.orden > prev) || null) : null;
  const tope = sig ? sig.orden : prev + datos.length + 1;
  let primero = null;
  for (let i = 0; i < datos.length; i++) {
    const id = 's' + nuevoId().slice(1);
    if (!primero) { primero = id; irAPend = id; }
    const orden = prev + ((tope - prev) * (i + 1)) / (datos.length + 1);
    const r = await S.store.crearDiapositiva(S.pid, { ...datos[i], orden }, id);
    if (!r) { aviso('No se pudieron crear todas las diapositivas.', 'error'); return; }
  }
  aviso(`${datos.length} diapositiva${datos.length === 1 ? '' : 's'} creada${datos.length === 1 ? '' : 's'}${ignoradas ? `; se omitieron ${ignoradas} imagen(es) sin dirección https` : ''}.`, 'ok', 4500);
}

async function duplicarDiap(sid) {
  const s = slidePorId(sid);
  if (!s) return;
  const { id, ...resto } = s;
  const nuevo = { ...JSON.parse(JSON.stringify(resto)), orden: ordenTras(sid) };
  const nid = 's' + nuevoId().slice(1);
  irAPend = nid;
  await S.store.crearDiapositiva(S.pid, nuevo, nid);
}

async function eliminarDiap(sid) {
  if (S.slides.length <= 1) { aviso('La presentación necesita al menos una diapositiva.'); return; }
  if (!(await confirmar('Esta diapositiva se eliminará para todas las personas que editan. No se puede deshacer.', 'Eliminar', '¿Eliminar diapositiva?'))) return;
  S.undo = S.undo.filter((op) => op.sid !== sid);
  S.redo = S.redo.filter((op) => op.sid !== sid);
  await S.store.eliminarDiapositiva(S.pid, sid);
}

async function moverDiap(sid, destino) {
  const otros = S.slides.filter((s) => s.id !== sid);
  destino = Math.max(0, Math.min(otros.length, destino));
  const prev = otros[destino - 1], sig = otros[destino];
  let orden;
  if (prev && sig) orden = (prev.orden + sig.orden) / 2;
  else if (prev) orden = prev.orden + 1;
  else if (sig) orden = sig.orden - 1;
  else orden = 1;
  const agotado = (prev && orden <= prev.orden) || (sig && orden >= sig.orden);
  if (agotado) {
    const final = [...otros.slice(0, destino), slidePorId(sid), ...otros.slice(destino)];
    for (let i = 0; i < final.length; i++) {
      if (final[i].orden !== i + 1) { final[i].orden = i + 1; S.store.actualizarDiapositiva(S.pid, final[i].id, { orden: i + 1 }); }
    }
  } else {
    const s = slidePorId(sid);
    if (s) s.orden = orden;
    S.store.actualizarDiapositiva(S.pid, sid, { orden });
  }
  S.slides.sort((a, b) => a.orden - b.orden);
  pintarMiniaturas();
  actualizarInfo();
  actualizarHash();
}

function irADiapositiva(sid) {
  if (!slidePorId(sid) || sid === S.sid) return;
  if (S.editando) finalizarEdicion();
  vaciarPendientes();
  S.sid = sid; S.sel = null; S.ocupado.clear(); panelClave = '';
  codigoSucio = false;
  E.stage.replaceChildren();
  pintarMiniaturas();
  pintarLienzo();
  sincronizarCodigo(true);
  actualizarHash();
  publicarPresencia();
  SM.pintarTodo();
}

function irRelativo(d) {
  const i = S.slides.findIndex((s) => s.id === S.sid);
  const s = S.slides[Math.max(0, Math.min(S.slides.length - 1, i + d))];
  if (s) irADiapositiva(s.id);
}

// ═════════════════════════════════════════════════════════════════════════
//  Cambios sobre elementos (todo pasa por aquí)
// ═════════════════════════════════════════════════════════════════════════

function aplicarCambios(sid, cambios, bg, { registrar = true } = {}) {
  const sl = slidePorId(sid);
  if (!sl) return;
  sl.el = sl.el || {};
  const parche = {};
  for (const c of cambios) {
    if (c.despues) {
      sl.el[c.id] = { z: c.despues.z, h: c.despues.h };
      parche['el.' + c.id] = { z: c.despues.z, h: c.despues.h };
    } else {
      delete sl.el[c.id];
      parche['el.' + c.id] = S.store.BORRAR;
    }
  }
  if (bg) { sl.bg = bg.despues; parche.bg = bg.despues; }
  if (Object.keys(parche).length) S.store.actualizarDiapositiva(S.pid, sid, parche);
  if (registrar) registrarOp({ sid, cambios: cambios.map((c) => ({ id: c.id, antes: c.antes, despues: c.despues })), bg });
  if (sid === S.sid) { reconciliar(E.stage, sl, S.ocupado); programarSyncCodigo(); }
  programarMiniatura(sid);
  if (pesoDiapositiva(sl) > LIMITE_BYTES) aviso('Esta diapositiva ya es demasiado pesada y puede no guardarse. Quita imágenes incrustadas o usa direcciones web.', 'error', 6000);
}

function registrarOp(op) {
  S.undo.push(op);
  if (S.undo.length > 100) S.undo.shift();
  S.redo = [];
  actualizarBotonesUndo();
}

function actualizarBotonesUndo() {
  E.btnDeshacer.disabled = !S.undo.length && !sesionAuto;
  E.btnRehacer.disabled = !S.redo.length;
}

function revertir(op, atras) {
  if (op.grupo) { // cambio que toca varias diapositivas (tema, tamaño del texto)
    for (const g of atras ? op.grupo.slice().reverse() : op.grupo) {
      if (!slidePorId(g.sid)) continue;
      const cambios = g.cambios.map((c) => (atras ? { id: c.id, antes: c.despues, despues: c.antes } : c));
      const bg = g.bg ? (atras ? { antes: g.bg.despues, despues: g.bg.antes } : g.bg) : null;
      aplicarCambios(g.sid, cambios, bg, { registrar: false });
    }
    if (op.pres) guardarTemaPres(atras ? op.pres.antes : op.pres.despues);
    refrescarTrasCambio();
    return;
  }
  if (op.sid !== S.sid) { if (!slidePorId(op.sid)) return; irADiapositiva(op.sid); }
  const cambios = op.cambios.map((c) => (atras ? { id: c.id, antes: c.despues, despues: c.antes } : c));
  const bg = op.bg ? (atras ? { antes: op.bg.despues, despues: op.bg.antes } : op.bg) : null;
  aplicarCambios(op.sid, cambios, bg, { registrar: false });
  refrescarTrasCambio();
}

function deshacer() {
  if (S.editando) return;
  cerrarSesionAuto();
  const op = S.undo.pop();
  if (!op) return;
  S.redo.push(op);
  revertir(op, true);
  actualizarBotonesUndo();
}

function rehacer() {
  if (S.editando) return;
  cerrarSesionAuto();
  const op = S.redo.pop();
  if (!op) return;
  S.undo.push(op);
  revertir(op, false);
  actualizarBotonesUndo();
}

function refrescarTrasCambio() {
  if (S.sel && !nodoSel()) S.sel = null;
  actualizarOverlay();
  actualizarPanel();
  sincronizarCodigo();
  pintarRemotos();
  publicarPresencia();
}

/** Envía a la base el estado actual de un nodo (sin registrar en el historial). */
function enviarEl(id) {
  const n = nodoPorId(id), sl = slideActual();
  if (!n || !sl || !sl.el || !sl.el[id]) return;
  const hn = htmlDeNodo(n);
  n.__h = hn;
  sl.el[id] = { z: sl.el[id].z, h: hn };
  S.store.actualizarDiapositiva(S.pid, sl.id, { ['el.' + id]: { z: sl.el[id].z, h: hn } });
  programarMiniatura(sl.id);
  programarSyncCodigo();
}

function empujarEl(id) {
  if (empuje.has(id)) return;
  empuje.set(id, setTimeout(() => { empuje.delete(id); enviarEl(id); }, 220));
}

/** Cierra un gesto (mover, redimensionar, editar texto…) y lo registra para deshacer. */
function terminarGesto(id, antes) {
  clearTimeout(empuje.get(id)); empuje.delete(id);
  const n = nodoPorId(id), sl = slideActual();
  if (!n || !sl) return;
  const hn = htmlDeNodo(n);
  n.__h = hn;
  if (antes && antes.h === hn) return;
  const z = sl.el && sl.el[id] ? sl.el[id].z : (antes ? antes.z : maxZ(sl) + 1);
  aplicarCambios(sl.id, [{ id, antes, despues: { z, h: hn } }], null);
}

function seleccionar(id) {
  if (S.editando && S.editando !== id) finalizarEdicion();
  if (nudge && nudge.id !== id && !(nudge.ids && nudge.ids.includes(id))) { clearTimeout(nudge.t); const { id: nid, antes, ids } = nudge; nudge = null; if (ids) cometerVarios(ids, antes); else terminarGesto(nid, antes); }
  S.sel = id;
  actualizarOverlay();
  actualizarPanel();
  if (E.alcance.value === 'elemento') sincronizarCodigo(true);
  else marcarElementoEnCodigo({ mover: !!id });
  publicarPresencia();
}

// ═════════════════════════════════════════════════════════════════════════
//  Crear, copiar y borrar elementos
// ═════════════════════════════════════════════════════════════════════════

function agregarEl(html, { editar = false, codigo = false, formula = false } = {}) {
  const sl = slideActual();
  if (!sl) return null;
  const limpio = limpiarHtmlElemento(html);
  if (!limpio) { aviso('No se pudo insertar el elemento.', 'error'); return null; }
  const id = nuevoId();
  const nuevo = { z: maxZ(sl) + 1, h: limpio };
  if (pesoDiapositiva({ ...sl, el: { ...(sl.el || {}), [id]: nuevo } }) > LIMITE_BYTES) {
    aviso('La diapositiva ya pesa demasiado para añadir más.', 'error');
    return null;
  }
  aplicarCambios(sl.id, [{ id, antes: null, despues: nuevo }], null);
  seleccionar(id);
  if (editar) { const n = nodoPorId(id); if (n) iniciarEdicion(n, true); }
  if (codigo) { cambiarTab('codigo'); E.alcance.value = 'elemento'; sincronizarCodigo(true); }
  if (formula) editarFormula();
  return id;
}

function eliminarSel() {
  const id = S.sel;
  if (!id) return;
  if (S.editando) finalizarEdicion();
  const sl = slideActual();
  const antes = copiaEl(id);
  if (!antes) return;
  S.sel = null;
  aplicarCambios(sl.id, [{ id, antes, despues: null }], null);
  refrescarTrasCambio();
}

function copiarSel() {
  const e = copiaEl(S.sel);
  if (!e) return false;
  S.portapapeles = { h: e.h };
  try { localStorage.setItem('pres.portapapeles', JSON.stringify(S.portapapeles)); } catch { /* ignorar */ }
  pegados = 0;
  return true;
}

function desplazarHtml(html, dx, dy) {
  const r = nodoDesdeHTML(html);
  if (!r) return html;
  const x = parseFloat(r.nodo.style.left) || 0, y = parseFloat(r.nodo.style.top) || 0;
  r.nodo.style.left = r1(x + dx) + 'px';
  r.nodo.style.top = r1(y + dy) + 'px';
  return htmlDeNodo(r.nodo);
}

function pegarEl() {
  let pc = S.portapapeles;
  if (!pc) { try { pc = JSON.parse(localStorage.getItem('pres.portapapeles') || 'null'); } catch { pc = null; } }
  if (!pc || typeof pc.h !== 'string') return;
  pegados++;
  agregarEl(desplazarHtml(pc.h, 24 * pegados, 24 * pegados));
}

function duplicarSel() {
  if (!copiarSel()) return;
  pegarEl();
}

function ordenCapas(modo) {
  const sl = slideActual(), id = S.sel;
  if (!sl || !id) return;
  const ids = idsOrdenados(sl).filter((x) => !esEstilo(sl.el[x].h)); // el elemento de estilo es invisible
  const i = ids.indexOf(id);
  let orden;
  if (modo === 'frente') orden = [...ids.filter((x) => x !== id), id];
  else if (modo === 'fondo') orden = [id, ...ids.filter((x) => x !== id)];
  else {
    const j = modo === 'adelante' ? i + 1 : i - 1;
    if (j < 0 || j >= ids.length) return;
    orden = ids.slice(); orden[i] = orden[j]; orden[j] = id;
  }
  const cambios = [];
  orden.forEach((x, k) => {
    const a = sl.el[x];
    if (a.z !== k + 1) cambios.push({ id: x, antes: { z: a.z, h: a.h }, despues: { z: k + 1, h: a.h } });
  });
  if (cambios.length) { aplicarCambios(sl.id, cambios, null); actualizarPanel(); }
}

// ═════════════════════════════════════════════════════════════════════════
//  Imágenes
// ═════════════════════════════════════════════════════════════════════════

function cargarImagen(src) {
  return new Promise((res, rej) => {
    const i = new Image();
    i.onload = () => res(i);
    i.onerror = () => rej(new Error('No se pudo cargar la imagen.'));
    i.src = src;
  });
}

async function comprimirImagen(file) {
  if (!/^image\//.test(file.type)) throw new Error('El archivo no es una imagen.');
  const url = await new Promise((res, rej) => {
    const fr = new FileReader();
    fr.onload = () => res(fr.result);
    fr.onerror = () => rej(new Error('No se pudo leer el archivo.'));
    fr.readAsDataURL(file);
  });
  const img = await cargarImagen(url);
  if (file.type === 'image/svg+xml' || file.type === 'image/gif') {
    if (url.length > 450000) throw new Error('Este archivo pesa demasiado; usa una dirección web.');
    return { src: url, w: img.naturalWidth || 600, h: img.naturalHeight || 400 };
  }
  let escala = Math.min(1, 1280 / Math.max(img.naturalWidth, img.naturalHeight));
  for (let intento = 0; intento < 6; intento++) {
    const w = Math.max(1, Math.round(img.naturalWidth * escala)), hh = Math.max(1, Math.round(img.naturalHeight * escala));
    const c = document.createElement('canvas');
    c.width = w; c.height = hh;
    c.getContext('2d').drawImage(img, 0, 0, w, hh);
    const q = [0.85, 0.75, 0.6][Math.min(intento, 2)];
    let out = c.toDataURL('image/webp', q);
    if (!out.startsWith('data:image/webp')) out = c.toDataURL('image/jpeg', q);
    if (out.length < 420000) return { src: out, w, h: hh };
    escala *= 0.8;
  }
  throw new Error('No se pudo reducir la imagen lo suficiente; usa una dirección web.');
}

function cajaImagen(w, hh) {
  const k = Math.min(1, 760 / w, 440 / hh);
  const W = Math.round(w * k), H = Math.round(hh * k);
  return { x: Math.round((ANCHO - W) / 2), y: Math.round((ALTO - H) / 2), w: W, h: H };
}

let reemplazoId = null;

async function usarImagen(src, w, hh) {
  if (reemplazoId) {
    const id = reemplazoId; reemplazoId = null;
    const n = nodoPorId(id);
    if (n && n.localName === 'img') {
      const antes = copiaEl(id);
      n.setAttribute('src', src);
      terminarGesto(id, antes);
      actualizarPanel();
      return;
    }
  }
  const b = cajaImagen(w || 600, hh || 400);
  agregarEl(htmlImagen(src, b.x, b.y, b.w, b.h));
}

async function insertarImagenArchivo(file) {
  try {
    aviso('Procesando imagen…', 'info', 1200);
    const r = await comprimirImagen(file);
    await usarImagen(r.src, r.w, r.h);
  } catch (e) {
    reemplazoId = null;
    aviso(e.message || 'No se pudo insertar la imagen.', 'error', 5000);
  }
}

async function insertarImagenURL() {
  const r = await pedir({ titulo: 'Imagen desde una dirección web', etiqueta: 'Dirección (debe empezar por https://)', valor: 'https://', ok: 'Insertar' });
  if (!r) return;
  const url = r.valor.trim();
  if (!/^https:\/\/\S+$/i.test(url)) { aviso('La dirección debe empezar por https://', 'error'); reemplazoId = null; return; }
  try {
    const img = await cargarImagen(url);
    await usarImagen(url, img.naturalWidth, img.naturalHeight);
  } catch {
    aviso('No se pudo cargar esa imagen. ¿Es pública y https?', 'error', 5000);
    reemplazoId = null;
  }
}

function elegirImagen(id = null) {
  reemplazoId = id;
  E.inputImagen.click();
}

// ═════════════════════════════════════════════════════════════════════════
//  Edición de texto en el lienzo
// ═════════════════════════════════════════════════════════════════════════

function iniciarEdicion(n, seleccionarTodo = true) {
  const id = n.dataset.eid;
  if (S.editando === id) return;
  if (S.editando) finalizarEdicion();
  S.editando = id;
  S.ocupado.add(id);
  S.antesEdicion = copiaEl(id);
  n.contentEditable = 'true';
  n.spellcheck = false;
  n.addEventListener('keydown', teclasEdicion);
  n.addEventListener('paste', pegarTextoPlano);
  n.addEventListener('blur', alPerderFoco, { once: true });
  n.focus();
  const rango = document.createRange();
  const celdaIni = n.dataset.t === 'tabla' ? ((n.__celda && n.contains(n.__celda)) ? n.__celda : n.querySelector('td,th')) : null;
  rango.selectNodeContents(celdaIni || n);
  if (!seleccionarTodo) rango.collapse(false);
  const sel = getSelection();
  sel.removeAllRanges();
  sel.addRange(rango);
  actualizarOverlay();
  if (barraTexto) barraTexto.mostrar();
}

function alPerderFoco() {
  // Si el foco se fue a un campo del panel, se cierra la edición de todos modos.
  setTimeout(() => { if (S.editando) finalizarEdicion(); }, 0);
}

function celdaEnSeleccion(n) {
  const s = getSelection();
  const el = s && s.anchorNode ? (s.anchorNode.nodeType === 1 ? s.anchorNode : s.anchorNode.parentElement) : null;
  const c = el && el.closest ? el.closest('td,th') : null;
  return c && n.contains(c) ? c : null;
}

function enfocarCelda(c) {
  const r = document.createRange();
  r.selectNodeContents(c);
  const s = getSelection();
  s.removeAllRanges();
  s.addRange(r);
}

function teclasEdicion(e) {
  e.stopPropagation();
  if (e.key === 'Escape') { e.preventDefault(); finalizarEdicion(); return; }
  if (e.key === 'Tab') {
    const n = nodoPorId(S.editando);
    const t = n && n.querySelector('table');
    if (!t) return;
    e.preventDefault();
    const v = celdaVecina(t, celdaEnSeleccion(n) || n.__celda || t.querySelector('td,th'), e.shiftKey);
    if (v) { n.__celda = v; enfocarCelda(v); actualizarOverlay(); }
  }
}

/** Recuerda la celda de la tabla donde está el cursor (los botones del panel la usan). */
function rastrearCelda() {
  if (!S.editando) return;
  const n = nodoPorId(S.editando);
  const c = n && celdaEnSeleccion(n);
  if (c) n.__celda = c;
}

function pegarTextoPlano(e) {
  e.preventDefault();
  const t = (e.clipboardData || window.clipboardData).getData('text/plain');
  document.execCommand('insertText', false, t);
}

function finalizarEdicion() {
  const id = S.editando;
  if (!id) return;
  const n = nodoPorId(id);
  S.editando = null;
  S.ocupado.delete(id);
  if (barraTexto) barraTexto.ocultar();
  if (n) {
    n.removeEventListener('keydown', teclasEdicion);
    n.removeEventListener('paste', pegarTextoPlano);
    n.removeEventListener('blur', alPerderFoco);
    n.removeAttribute('contenteditable');
    n.removeAttribute('spellcheck');
    const sel = getSelection();
    if (sel) sel.removeAllRanges();
    const vacio = n.dataset.t === 'texto' && !n.textContent.trim() && !n.querySelector('img,svg');
    if (vacio) {
      S.sel = id;
      const antes = S.antesEdicion;
      if (antes) { S.sel = null; aplicarCambios(slideActual().id, [{ id, antes, despues: null }], null); }
      else { S.sel = null; n.remove(); }
    } else {
      terminarGesto(id, S.antesEdicion);
    }
  }
  S.antesEdicion = null;
  refrescarTrasCambio();
}

// ═════════════════════════════════════════════════════════════════════════
//  Interacción con el ratón / dedo
// ═════════════════════════════════════════════════════════════════════════

function aStage(e) {
  const r = E.stage.getBoundingClientRect();
  return { x: (e.clientX - r.left) / S.escala, y: (e.clientY - r.top) / S.escala };
}

function arrastrar(e, mover, fin) {
  const pid = e.pointerId;
  const mv = (ev) => { if (ev.pointerId === pid) mover(ev); };
  const up = (ev) => {
    if (ev.pointerId !== pid) return;
    window.removeEventListener('pointermove', mv);
    window.removeEventListener('pointerup', up);
    window.removeEventListener('pointercancel', up);
    fin(ev);
  };
  window.addEventListener('pointermove', mv);
  window.addEventListener('pointerup', up);
  window.addEventListener('pointercancel', up);
}

function alPresionarLienzo(e) {
  if (e.button > 0) return;
  const n = e.target.closest ? e.target.closest('[data-eid]') : null;
  if (n) { const c = e.target.closest('td,th'); if (c && n.contains(c)) n.__celda = c; }
  if (S.editando) {
    if (n && n.dataset.eid === S.editando) return;
    finalizarEdicion();
  }
  if (!n || n.parentNode !== E.stage) { seleccionar(null); return; }
  e.preventDefault();
  seleccionar(n.dataset.eid);
  iniciarMover(e, n);
}

function cajasOtros(id) {
  return Array.from(E.stage.children).filter((c) => c.dataset && c.dataset.eid && c.dataset.eid !== id && c.dataset.t !== 'estilo').map(leerCaja);
}

function ajustarSnap(x, y, w, hh, otros) {
  const umbral = 6 / S.escala;
  const xs = [0, ANCHO / 2, ANCHO], ys = [0, ALTO / 2, ALTO];
  for (const o of otros) { xs.push(o.x, o.x + o.w / 2, o.x + o.w); ys.push(o.y, o.y + o.h / 2, o.y + o.h); }
  let gx = null, gy = null, mx = umbral, my = umbral, nx = x, ny = y;
  for (const m of [0, w / 2, w]) for (const c of xs) { const d = Math.abs(x + m - c); if (d < mx) { mx = d; nx = c - m; gx = c; } }
  for (const m of [0, hh / 2, hh]) for (const c of ys) { const d = Math.abs(y + m - c); if (d < my) { my = d; ny = c - m; gy = c; } }
  return { x: nx, y: ny, gx, gy };
}

function mostrarGuias(gx, gy) {
  E.guiaV.hidden = gx == null; if (gx != null) E.guiaV.style.left = gx + 'px';
  E.guiaH.hidden = gy == null; if (gy != null) E.guiaH.style.top = gy + 'px';
}

function iniciarMover(e, n) {
  const id = n.dataset.eid;
  if (SM.activo()) {
    const u = SM.unidad(id, { forzarPieza: e.ctrlKey || e.metaKey });
    if (u.ids.length > 1) { iniciarMoverGrupo(e, u.ids, u.tipo); return; }
  }
  const inicio = aStage(e);
  const c0 = leerCaja(n);
  const antes = copiaEl(id);
  const otros = cajasOtros(id);
  let movido = false;
  S.ocupado.add(id);
  arrastrar(e, (ev) => {
    const p = aStage(ev);
    const dx = p.x - inicio.x, dy = p.y - inicio.y;
    if (!movido && Math.hypot(dx, dy) * S.escala < 3) return;
    movido = true;
    let x = c0.x + dx, y = c0.y + dy;
    if (ev.shiftKey) { if (Math.abs(dx) > Math.abs(dy)) y = c0.y; else x = c0.x; }
    let gx = null, gy = null;
    if (!ev.altKey) { const s = ajustarSnap(x, y, c0.w, c0.h, otros); x = s.x; y = s.y; gx = s.gx; gy = s.gy; }
    mostrarGuias(gx, gy);
    n.style.left = r1(x) + 'px';
    n.style.top = r1(y) + 'px';
    actualizarOverlay();
    empujarEl(id);
  }, () => {
    mostrarGuias(null, null);
    S.ocupado.delete(id);
    if (movido) { terminarGesto(id, antes); refrescarTrasCambio(); }
  });
}

/** Mueve varias piezas a la vez (un personaje del stop motion). Un solo paso de deshacer. */
function iniciarMoverGrupo(e, ids, tipo = 'grupo') {
  const nodos = ids.map(nodoPorId).filter(Boolean);
  const cajas = nodos.map(leerCaja);
  const antes = {};
  for (const n of nodos) antes[n.dataset.eid] = copiaEl(n.dataset.eid);
  let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
  for (const c of cajas) { x0 = Math.min(x0, c.x); y0 = Math.min(y0, c.y); x1 = Math.max(x1, c.x + c.w); y1 = Math.max(y1, c.y + c.h); }
  const enGrupo = new Set(ids);
  const otros = Array.from(E.stage.children).filter((c) => c.dataset && c.dataset.eid && !enGrupo.has(c.dataset.eid) && c.dataset.t !== 'estilo').map(leerCaja);
  const inicio = aStage(e);
  let movido = false;
  ids.forEach((x) => S.ocupado.add(x));
  arrastrar(e, (ev) => {
    const p = aStage(ev);
    let dx = p.x - inicio.x, dy = p.y - inicio.y;
    if (!movido && Math.hypot(dx, dy) * S.escala < 3) return;
    movido = true;
    if (ev.shiftKey) { if (Math.abs(dx) > Math.abs(dy)) dy = 0; else dx = 0; }
    let gx = null, gy = null;
    if (!ev.altKey) {
      const sn = ajustarSnap(x0 + dx, y0 + dy, x1 - x0, y1 - y0, otros);
      dx = sn.x - x0; dy = sn.y - y0; gx = sn.gx; gy = sn.gy;
    }
    mostrarGuias(gx, gy);
    nodos.forEach((n, k) => { n.style.left = r1(cajas[k].x + dx) + 'px'; n.style.top = r1(cajas[k].y + dy) + 'px'; });
    actualizarOverlay();
  }, () => {
    mostrarGuias(null, null);
    ids.forEach((x) => S.ocupado.delete(x));
    if (movido) {
      if (tipo === 'auto') SM.agruparNodos(ids); // queda como grupo para que no se mezcle con otras piezas al acercarse
      cometerVarios(ids, antes); refrescarTrasCambio();
    }
  });
}

/** Registra en un solo paso de deshacer los cambios hechos a mano sobre varios nodos del lienzo. */
function cometerVarios(ids, antes) {
  const sl = slideActual();
  if (!sl) return;
  const cambios = [];
  for (const id of ids) {
    const n = nodoPorId(id);
    if (!n || !antes[id]) continue;
    clearTimeout(empuje.get(id)); empuje.delete(id);
    const hn = htmlDeNodo(n);
    n.__h = hn;
    if (hn !== antes[id].h) cambios.push({ id, antes: antes[id], despues: { z: sl.el && sl.el[id] ? sl.el[id].z : antes[id].z, h: hn } });
  }
  if (cambios.length) aplicarCambios(sl.id, cambios, null);
  SM.marcarCambio();
}

/** Agrega varios elementos de una vez (un personaje recortado). Devuelve sus ids. */
function agregarVarios(htmls) {
  const sl = slideActual();
  if (!sl) return [];
  let z = maxZ(sl);
  const cambios = [];
  for (const html of htmls) {
    const limpio = limpiarHtmlElemento(html);
    if (limpio) cambios.push({ id: nuevoId(), antes: null, despues: { z: ++z, h: limpio } });
  }
  const el = { ...(sl.el || {}) };
  for (const c of cambios) el[c.id] = c.despues;
  if (pesoDiapositiva({ ...sl, el }) > LIMITE_BYTES) { aviso('La diapositiva ya pesa demasiado para añadir más.', 'error'); return []; }
  aplicarCambios(sl.id, cambios, null);
  SM.marcarCambio();
  return cambios.map((c) => c.id);
}

function iniciarRedimension(e, dir) {
  const n = nodoSel();
  if (!n) return;
  const id = n.dataset.eid;
  const antes = copiaEl(id);
  const c0 = leerCaja(n);
  const tipo = n.dataset.t;
  const hx = dir.includes('e') ? 1 : dir.includes('w') ? -1 : 0;
  const hy = dir.includes('s') ? 1 : dir.includes('n') ? -1 : 0;
  const th = (c0.r * Math.PI) / 180, cos = Math.cos(th), sin = Math.sin(th);
  const inicio = aStage(e);
  const fs0 = parseFloat(getComputedStyle(n).fontSize) || 28;
  const esquina = hx !== 0 && hy !== 0;
  const tieneAlto = !!n.style.height;
  S.ocupado.add(id);
  arrastrar(e, (ev) => {
    const p = aStage(ev);
    const dx = p.x - inicio.x, dy = p.y - inicio.y;
    const dxl = dx * cos + dy * sin, dyl = -dx * sin + dy * cos;
    let w = c0.w + hx * dxl, hh = c0.h + hy * dyl;
    let esc = 1;
    if (tipo === 'formula') {
      esc = esquina ? Math.max(w / c0.w, hh / c0.h) : (hx !== 0 ? w / c0.w : hh / c0.h);
      esc = Math.max(esc, 24 / c0.w, 12 / c0.h);
      w = c0.w * esc; hh = c0.h * esc;
    } else if (esquina && (tipo === 'texto' || tipo === 'tabla' || tipo === 'codigo' || tipo === 'img' || ev.shiftKey)) {
      esc = Math.max(w / c0.w, hh / c0.h);
      esc = Math.max(esc, 24 / c0.w);
      w = c0.w * esc; hh = c0.h * esc;
    }
    w = Math.max(24, w);
    hh = Math.max(12, hh);
    // el ancla (lado opuesto) se queda fija en pantalla aunque el elemento esté girado
    const ax = -hx * c0.w / 2, ay = -hy * c0.h / 2;
    const cx0 = c0.x + c0.w / 2, cy0 = c0.y + c0.h / 2;
    const Ax = cx0 + ax * cos - ay * sin, Ay = cy0 + ax * sin + ay * cos;
    const bx = hx * w / 2, by = hy * hh / 2;
    const cx = Ax + bx * cos - by * sin, cy = Ay + bx * sin + by * cos;
    n.style.left = r1(cx - w / 2) + 'px';
    n.style.top = r1(cy - hh / 2) + 'px';
    if (tipo === 'formula') {
      n.style.fontSize = r1(Math.max(8, fs0 * esc)) + 'px'; // el ancho y el alto salen solos del tamaño de letra
    } else if (hx !== 0) n.style.width = r1(w) + 'px';
    if (tipo === 'formula') { /* ya escalada */ } else if (tipo === 'texto' || tipo === 'tabla' || tipo === 'codigo') {
      if (esquina) n.style.fontSize = r1(Math.max(8, fs0 * esc)) + 'px';
    } else if (hy !== 0 || (esquina) || tieneAlto) {
      if (hy !== 0 || tieneAlto) n.style.height = r1(hh) + 'px';
    }
    actualizarOverlay();
    empujarEl(id);
  }, () => {
    S.ocupado.delete(id);
    terminarGesto(id, antes);
    refrescarTrasCambio();
  });
}

function iniciarRotacion(e) {
  const n = nodoSel();
  if (!n) return;
  const id = n.dataset.eid;
  const antes = copiaEl(id);
  const c0 = leerCaja(n);
  const cx = c0.x + c0.w / 2, cy = c0.y + c0.h / 2;
  S.ocupado.add(id);
  arrastrar(e, (ev) => {
    const p = aStage(ev);
    let a = (Math.atan2(p.y - cy, p.x - cx) * 180) / Math.PI + 90;
    a = ((a % 360) + 540) % 360 - 180;
    if (ev.shiftKey) a = Math.round(a / 15) * 15;
    else for (const t of [-180, -90, 0, 90, 180]) if (Math.abs(a - t) < 3) a = t;
    fijarRotacion(n, r1(a));
    actualizarOverlay();
    empujarEl(id);
  }, () => {
    S.ocupado.delete(id);
    terminarGesto(id, antes);
    refrescarTrasCambio();
  });
}

function alPresionarManija(e) {
  const t = e.target.closest ? e.target.closest('[data-h]') : null;
  if (!t || S.lectura) return;
  e.preventDefault();
  e.stopPropagation();
  if (t.dataset.h === 'rot') iniciarRotacion(e); else iniciarRedimension(e, t.dataset.h);
}

function colocarCursorEn(x, y, n) {
  let r = null;
  if (document.caretRangeFromPoint) r = document.caretRangeFromPoint(x, y);
  else if (document.caretPositionFromPoint) {
    const p = document.caretPositionFromPoint(x, y);
    if (p) { r = document.createRange(); r.setStart(p.offsetNode, p.offset); r.collapse(true); }
  }
  if (!r || !n.contains(r.startContainer)) return;
  const s = getSelection();
  s.removeAllRanges();
  s.addRange(r);
}

/** Lleva el foco al cuadro de LaTeX de la fórmula seleccionada. */
function editarFormula() {
  cambiarTab('diseno');
  E.panelDer.classList.add('abierto');
  actualizarPanel();
  if (P.tex) { P.tex.focus(); P.tex.select(); }
}

/** Lleva el foco al cuadro de texto del bloque de código seleccionado. */
function editarCodigoBloque() {
  cambiarTab('diseno');
  E.panelDer.classList.add('abierto');
  actualizarPanel();
  if (P.cbTa) P.cbTa.focus();
}

function alDobleClic(e) {
  const n = e.target.closest ? e.target.closest('[data-eid]') : null;
  if (!n) return;
  e.preventDefault();
  const tipo = n.dataset.t;
  if (tipo === 'img') { elegirImagen(n.dataset.eid); return; }
  if (tipo === 'html') { seleccionar(n.dataset.eid); cambiarTab('codigo'); E.alcance.value = 'elemento'; sincronizarCodigo(true); return; }
  if (tipo === 'formula') { seleccionar(n.dataset.eid); editarFormula(); return; }
  if (tipo === 'codigo') { seleccionar(n.dataset.eid); editarCodigoBloque(); return; }
  seleccionar(n.dataset.eid);
  iniciarEdicion(n, false);
  if (tipo === 'tabla') colocarCursorEn(e.clientX, e.clientY, n);
}

// ═════════════════════════════════════════════════════════════════════════
//  Selección: recuadro y asas
// ═════════════════════════════════════════════════════════════════════════

function actualizarOverlay() {
  const n = nodoSel();
  SM.pintarCajaGrupo(n ? S.sel : null);
  if (!n) { E.selbox.hidden = true; return; }
  const c = leerCaja(n);
  const st = E.selbox.style;
  st.left = c.x + 'px'; st.top = c.y + 'px'; st.width = c.w + 'px'; st.height = c.h + 'px';
  st.transform = c.r ? `rotate(${c.r}deg)` : '';
  E.selbox.dataset.tipo = n.dataset.t || '';
  E.selbox.classList.toggle('editando', S.editando === S.sel);
  E.selbox.hidden = false;
  sincronizarValores();
  if (barraTexto && S.editando) barraTexto.posicionar();
}

// ═════════════════════════════════════════════════════════════════════════
//  Presencia
// ═════════════════════════════════════════════════════════════════════════

const usuariosActivos = () => S.usuarios.filter((u) => u.uid !== S.store.usuario.uid && Date.now() - (u.ts || 0) < 45000);

function publicarPresencia() {
  clearTimeout(timers.pres);
  timers.pres = setTimeout(publicarPresenciaYa, 250);
}

function publicarPresenciaYa() {
  if (!enEditor || !S.pid) return;
  S.store.publicarPresencia(S.pid, { diap: S.sid, sel: S.sel });
}

function refrescarPresencia() {
  if (!enEditor) return;
  pintarPresencia();
  pintarPuntosPresencia();
  pintarRemotos();
}

function colorSeguro(c) { return /^(hsl|rgb)a?\([\d\s.,%\/]+\)$|^#[0-9a-f]{3,8}$/i.test(c || '') ? c : '#666'; }

function pintarPresencia() {
  if (S.store.modo !== 'firebase') return;
  const yo = S.store.usuario;
  const todos = [{ ...yo, propio: true }, ...usuariosActivos()];
  const av = (u) => {
    const a = h(u.propio ? 'button' : 'span', {
      class: 'avatar', title: `${u.nombre}${u.propio ? ' (tú) · clic para cambiar tu nombre' : ''}`,
      'aria-label': u.nombre,
    }, iniciales(u.nombre));
    a.style.setProperty('--c', colorSeguro(u.color));
    if (u.propio) { a.style.cursor = 'pointer'; a.style.border = '2px solid var(--sup)'; a.addEventListener('click', () => cambiarNombre()); }
    return a;
  };
  const nodos = todos.slice(0, 6).map(av);
  if (todos.length > 6) { const m = h('span', { class: 'avatar', title: todos.slice(6).map((u) => u.nombre).join(', ') }, `+${todos.length - 6}`); m.style.setProperty('--c', '#555'); nodos.push(m); }
  E.presencia.replaceChildren(...nodos);
}

function pintarPuntosPresencia() {
  const otros = usuariosActivos();
  for (const [sid, m] of miniaturas) {
    const cont = m.querySelector('.mini-puntos');
    const aqui = otros.filter((u) => u.diap === sid);
    cont.replaceChildren(...aqui.map((u) => { const i = h('i', { title: u.nombre }); i.style.setProperty('--c', colorSeguro(u.color)); return i; }));
  }
}

function pintarRemotos() {
  E.remotos.replaceChildren();
  for (const u of usuariosActivos()) {
    if (u.diap !== S.sid || !u.sel) continue;
    const n = nodoPorId(u.sel);
    if (!n) continue;
    const c = leerCaja(n);
    const d = h('div', { class: 'remoto' }, h('span', {}, String(u.nombre || '')));
    d.style.cssText = `left:${c.x}px;top:${c.y}px;width:${c.w}px;height:${c.h}px;${c.r ? `transform:rotate(${c.r}deg);` : ''}`;
    d.style.setProperty('--c', colorSeguro(u.color));
    E.remotos.append(d);
  }
}

// ═════════════════════════════════════════════════════════════════════════
//  Panel «Diseño»
// ═════════════════════════════════════════════════════════════════════════

const FUENTES = [
  ['Inter', "'Inter',system-ui,sans-serif"], ['Poppins', "'Poppins',system-ui,sans-serif"],
  ['Montserrat', "'Montserrat',system-ui,sans-serif"], ['Space Grotesk', "'Space Grotesk',system-ui,sans-serif"],
  ['Playfair Display', "'Playfair Display',Georgia,serif"], ['Lora', "'Lora',Georgia,serif"],
  ['Roboto Slab', "'Roboto Slab',Georgia,serif"], ['Caveat (manuscrita)', "'Caveat',cursive"],
  ['Georgia', 'Georgia,serif'], ['Arial', 'Arial,Helvetica,sans-serif'], ['Courier New', "'Courier New',monospace"],
];

const FONDOS = [
  '#ffffff', '#f3f4f6', '#14181d', '#fbf6ee', '#eaf3ee', '#f2c94c',
  'linear-gradient(135deg,#0b3d2a,#1f7a4d)', 'linear-gradient(135deg,#1e3a8a,#7c3aed)', 'linear-gradient(135deg,#f97316,#ec4899)',
  'linear-gradient(135deg,#0f172a,#334155)', 'linear-gradient(135deg,#fde68a,#fca5a5)', 'linear-gradient(135deg,#a7f3d0,#93c5fd)',
];

function aHex(c) {
  const m = /rgba?\(([^)]+)\)/.exec(c || '');
  if (!m) return /^#[0-9a-f]{6}$/i.test(c || '') ? c.toLowerCase() : '#000000';
  const p = m[1].split(/[\s,\/]+/).map(parseFloat);
  return '#' + [0, 1, 2].map((i) => Math.round(p[i] || 0).toString(16).padStart(2, '0')).join('');
}
const esTransparente = (c) => !c || c === 'transparent' || /rgba\(.*[,\/]\s*0\)$/.test(c);

function setVal(input, v) {
  if (!input || document.activeElement === input) return;
  const s = String(v);
  if (input.value !== s) input.value = s;
}

function campoNum(etiqueta, clave, alCambiar, { min, max, paso = 1 } = {}) {
  const input = h('input', { type: 'number', step: paso, min, max, 'aria-label': etiqueta });
  input.addEventListener('change', () => { const v = parseFloat(input.value); if (Number.isFinite(v)) alCambiar(v); else sincronizarValores(); });
  P[clave] = input;
  return h('label', { class: 'num' }, etiqueta, input);
}

function botonCorto(texto, alClic, { titulo, clave, clase = '' } = {}) {
  const b = h('button', { class: `btn ${clase}`.trim(), title: titulo || texto, 'aria-label': titulo || texto, onclick: alClic }, texto);
  if (clave) P[clave] = b;
  return b;
}

/** Color con vista previa en vivo y un solo registro en el historial. */
function campoColor(clave, etiqueta, propiedad, alDefinir) {
  const input = h('input', { type: 'color', 'aria-label': etiqueta, title: etiqueta });
  let antes = null, id = null;
  input.addEventListener('input', () => {
    const n = nodoSel();
    if (!n) return;
    if (!antes) { id = n.dataset.eid; antes = copiaEl(id); S.ocupado.add(id); }
    if (alDefinir) alDefinir(n, input.value); else n.style.setProperty(propiedad, input.value);
    actualizarOverlay();
    empujarEl(id);
  });
  input.addEventListener('change', () => {
    if (!antes) return;
    S.ocupado.delete(id);
    terminarGesto(id, antes);
    antes = null; id = null;
  });
  P[clave] = input;
  return input;
}

function estilo(prop, valor) {
  const n = nodoSel();
  if (!n) return;
  const id = n.dataset.eid, antes = copiaEl(id);
  if (valor === '' || valor == null) n.style.removeProperty(prop); else n.style.setProperty(prop, valor);
  terminarGesto(id, antes);
  actualizarOverlay();
}

function aplicarCaja(k, v) {
  const n = nodoSel();
  if (!n) return;
  const id = n.dataset.eid, antes = copiaEl(id);
  if (k === 'x') n.style.left = r1(v) + 'px';
  else if (k === 'y') n.style.top = r1(v) + 'px';
  else if (k === 'w') n.style.width = Math.max(8, r1(v)) + 'px';
  else if (k === 'h') n.style.height = Math.max(8, r1(v)) + 'px';
  else if (k === 'r') fijarRotacion(n, r1(((v % 360) + 540) % 360 - 180));
  terminarGesto(id, antes);
  actualizarOverlay();
}

function aplicarBorde() {
  const g = parseFloat(P.bordeGrosor.value) || 0;
  if (g <= 0) estilo('border', '');
  else estilo('border', `${g}px solid ${P.bordeColor.value}`);
}

function seccion(titulo, ...hijos) { return h('div', { class: 'sec' }, h('h3', {}, titulo), ...hijos); }

/** Panel de una fórmula: código LaTeX con vista previa en el lienzo, símbolos y ejemplos. */
function seccionFormula(n) {
  const ta = h('textarea', { class: 'tex-ta', rows: 4, spellcheck: 'false', 'aria-label': 'Código LaTeX', placeholder: 'Escribe LaTeX, por ejemplo: \\frac{a}{b}' });
  const err = h('p', { class: 'tex-err', role: 'status' });
  const disp = h('input', { type: 'checkbox' });
  let antes = null, id = null;

  const abrir = () => {
    const nn = nodoSel();
    if (!nn) return null;
    if (!antes) { id = nn.dataset.eid; antes = copiaEl(id); S.ocupado.add(id); }
    return nn;
  };
  const cerrar = () => {
    if (!antes) return;
    S.ocupado.delete(id);
    terminarGesto(id, antes);
    antes = null; id = null;
  };
  const aplicar = () => {
    const nn = abrir();
    if (!nn) return;
    nn.setAttribute('data-tex', ta.value);
    if (disp.checked) nn.setAttribute('data-d', '1'); else nn.removeAttribute('data-d');
    pintarFormula(nn);
    err.textContent = errorTex(ta.value, disp.checked);
    actualizarOverlay();
    empujarEl(id);
  };
  ta.addEventListener('input', aplicar);
  ta.addEventListener('blur', cerrar);
  ta.addEventListener('keydown', (ev) => { if (ev.key === 'Escape') { ev.preventDefault(); ta.blur(); } });
  disp.addEventListener('change', () => { aplicar(); cerrar(); });

  const insertar = (txt) => {
    ta.focus();
    if (!document.execCommand('insertText', false, txt)) {
      ta.setRangeText(txt, ta.selectionStart, ta.selectionEnd, 'end');
      ta.dispatchEvent(new Event('input'));
    }
  };

  // La paleta se construye al abrirla (dibuja cada botón con KaTeX).
  const paleta = h('details', { class: 'paleta' }, h('summary', {}, 'Símbolos y estructuras'));
  paleta.addEventListener('toggle', () => {
    if (!paleta.open || paleta.dataset.listo) return;
    paleta.dataset.listo = '1';
    for (const [grupo, items] of PALETA) {
      const rejilla = h('div', { class: 'paleta-grid' });
      for (const [etq, codigo] of items) {
        const b = h('button', { type: 'button', class: 'btn-tex', title: codigo, 'aria-label': codigo });
        b.innerHTML = texAHtml(etq) || etq; // HTML generado por KaTeX, no entrada del usuario
        b.addEventListener('mousedown', (ev) => ev.preventDefault()); // no quita el foco al cuadro de LaTeX
        b.addEventListener('click', () => insertar(codigo));
        rejilla.append(b);
      }
      paleta.append(h('h4', {}, grupo), rejilla);
    }
  });

  const ejemplos = h('select', { 'aria-label': 'Insertar un ejemplo' }, h('option', { value: '' }, 'Ejemplos…'),
    EJEMPLOS.map((x, i) => h('option', { value: String(i) }, x.nombre)));
  ejemplos.addEventListener('change', () => {
    const x = EJEMPLOS[Number(ejemplos.value)];
    ejemplos.value = '';
    if (!x) return;
    ta.value = x.tex;
    aplicar(); cerrar();
  });

  P.tex = ta; P.texErr = err; P.texDisp = disp;
  return seccion('Fórmula (LaTeX)',
    ta, err,
    h('label', { class: 'fila', style: { alignItems: 'center', gap: '8px' } }, disp, 'Estilo de ecuación destacada (más grande)'),
    h('div', { class: 'fila' }, h('label', { class: 'num' }, 'Ejemplo', ejemplos)),
    paleta,
    h('p', { class: 'vacio-panel' }, 'Doble clic en la fórmula para editarla. El tamaño se cambia con las esquinas o en «Texto → Tamaño».'));
}

function aplicarLinea() {
  const n = nodoSel();
  if (!n || n.dataset.t !== 'linea') return;
  const id = n.dataset.eid, antes = copiaEl(id);
  const g = Math.max(1, Math.min(40, Math.round(parseFloat(P.lGrosor.value) || 6)));
  const puntas = parseInt(P.lPuntas.value, 10) || 0;
  const estilo = P.lEstilo.value;
  n.setAttribute('data-g', String(g));
  n.setAttribute('data-puntas', String(puntas));
  n.setAttribute('data-estilo', estilo);
  n.innerHTML = interiorLinea(puntas, g, estilo);
  const minAlto = Math.max(10, Math.round(g * 2.2)) * 2;
  if ((parseFloat(n.style.height) || 0) < minAlto) n.style.height = minAlto + 'px';
  terminarGesto(id, antes);
  actualizarOverlay();
}

function seccionLinea() {
  const puntas = h('select', { 'aria-label': 'Puntas' },
    h('option', { value: '0' }, 'Sin puntas'), h('option', { value: '1' }, 'Flecha al final'), h('option', { value: '2' }, 'Flecha en ambos extremos'));
  const estilo = h('select', { 'aria-label': 'Estilo de la línea' },
    h('option', { value: 'solid' }, 'Continua'), h('option', { value: 'dashed' }, 'Discontinua'), h('option', { value: 'dotted' }, 'Punteada'));
  puntas.addEventListener('change', aplicarLinea);
  estilo.addEventListener('change', aplicarLinea);
  P.lPuntas = puntas; P.lEstilo = estilo;
  return seccion('Línea y flecha',
    h('div', { class: 'fila' }, campoNum('Grosor', 'lGrosor', () => aplicarLinea(), { min: 1, max: 40 }),
      h('label', { class: 'num' }, 'Color', campoColor('lColor', 'Color de la línea', 'color'))),
    h('div', { class: 'fila' }, h('label', { class: 'num' }, 'Puntas', puntas)),
    h('div', { class: 'fila' }, h('label', { class: 'num' }, 'Estilo', estilo)),
    h('p', { class: 'vacio-panel' }, 'Se alarga con los puntos de los extremos y se gira con el punto de arriba.'));
}

/** Celda de la tabla donde está el cursor, o la última pulsada. */
function celdaActiva(n) {
  return celdaEnSeleccion(n) || (n.__celda && n.contains(n.__celda) ? n.__celda : null);
}

function operarTabla(fn) {
  const n = nodoSel();
  const t = n && n.dataset.t === 'tabla' ? n.querySelector('table') : null;
  if (!t) return;
  const id = n.dataset.eid, antes = copiaEl(id);
  const c = fn(t, celdaActiva(n));
  if (c) n.__celda = c;
  terminarGesto(id, antes);
  actualizarOverlay();
}

function seccionTabla() {
  const op = (txt, fn, titulo) => botonCorto(txt, () => operarTabla(fn), { titulo });
  const enc = h('input', { type: 'checkbox' });
  enc.addEventListener('change', () => operarTabla((t) => { alternarEncabezado(t); return null; }));
  const ceb = h('input', { type: 'checkbox' });
  ceb.addEventListener('change', () => {
    const nn = nodoSel();
    if (!nn) return;
    const id = nn.dataset.eid, antes = copiaEl(id);
    if (ceb.checked) nn.setAttribute('data-cebra', '1'); else nn.removeAttribute('data-cebra');
    terminarGesto(id, antes);
  });
  P.tbEnc = enc; P.tbCebra = ceb;
  const colEnc = campoColor('tbEncColor', 'Color del encabezado', '--tb-enc', (nn, v) => {
    nn.style.setProperty('--tb-enc', v);
    nn.style.setProperty('--tb-encfg', contraste(v));
  });
  const colLinea = campoColor('tbLineaColor', 'Color de las líneas', '--tb-linea');
  return seccion('Tabla',
    h('div', { class: 'fila botones' },
      op('＋ Fila', agregarFila, 'Añadir una fila debajo de la celda activa'), op('－ Fila', quitarFila, 'Quitar la fila de la celda activa'),
      op('＋ Columna', agregarColumna, 'Añadir una columna a la derecha de la celda activa'), op('－ Columna', quitarColumna, 'Quitar la columna de la celda activa')),
    h('label', { class: 'fila', style: { alignItems: 'center', gap: '8px' } }, enc, 'Fila de encabezado'),
    h('label', { class: 'fila', style: { alignItems: 'center', gap: '8px' } }, ceb, 'Filas alternas'),
    h('div', { class: 'fila' }, h('label', { class: 'num' }, 'Encabezado', colEnc), h('label', { class: 'num' }, 'Líneas', colLinea)),
    h('p', { class: 'vacio-panel' }, 'Doble clic para escribir en una celda. Con Tab pasas a la siguiente (y al final se crea otra fila). Las filas y columnas se añaden junto a la celda activa.'));
}

/** Cambia atributos del elemento seleccionado como un solo paso de deshacer. */
function editarAtributos(fn, { pintar = false } = {}) {
  const n = nodoSel();
  if (!n) return;
  const id = n.dataset.eid, antes = copiaEl(id);
  fn(n);
  if (pintar) pintarCodigo(n);
  terminarGesto(id, antes);
  actualizarOverlay();
}

function attr(n, k, v) { if (v == null || v === '') n.removeAttribute(k); else n.setAttribute(k, v); }

function seccionCodigo(n) {
  const ta = h('textarea', { class: 'tex-ta cb-ta', rows: 9, spellcheck: 'false', wrap: 'off', 'aria-label': 'Código', placeholder: 'Pega o escribe el código aquí' });
  let antes = null, id = null;
  const abrir = () => {
    const nn = nodoSel();
    if (!nn) return null;
    if (!antes) { id = nn.dataset.eid; antes = copiaEl(id); S.ocupado.add(id); }
    return nn;
  };
  const cerrar = () => { if (!antes) return; S.ocupado.delete(id); terminarGesto(id, antes); antes = null; id = null; };
  ta.addEventListener('input', () => {
    const nn = abrir();
    if (!nn) return;
    pintarCodigo(nn, ta.value);
    actualizarOverlay();
    empujarEl(id);
  });
  ta.addEventListener('blur', cerrar);
  ta.addEventListener('keydown', (ev) => {
    if (ev.key === 'Escape') { ev.preventDefault(); ta.blur(); }
    else if (ev.key === 'Tab' && !ev.shiftKey && !ev.ctrlKey && !ev.altKey) {
      ev.preventDefault();
      if (!document.execCommand('insertText', false, '    ')) { ta.setRangeText('    ', ta.selectionStart, ta.selectionEnd, 'end'); ta.dispatchEvent(new Event('input')); }
    }
  });
  // El texto se guarda tal cual: el código pegado no se interpreta nunca como HTML.
  const lang = h('select', { 'aria-label': 'Lenguaje' }, LENGUAJES.map(([v, t]) => h('option', { value: v }, t)));
  const tema = h('select', { 'aria-label': 'Tema de colores' }, TEMAS_CODIGO.map(([v, t]) => h('option', { value: v }, t)));
  lang.addEventListener('change', () => editarAtributos((nn) => attr(nn, 'data-lang', lang.value), { pintar: true }));
  tema.addEventListener('change', () => editarAtributos((nn) => attr(nn, 'data-tema', tema.value)));
  const casilla = (clave, atributo, texto) => {
    const c = h('input', { type: 'checkbox' });
    c.addEventListener('change', () => editarAtributos((nn) => attr(nn, atributo, c.checked ? '1' : null), { pintar: true }));
    P[clave] = c;
    return h('label', { class: 'fila', style: { alignItems: 'center', gap: '8px' } }, c, texto);
  };
  const tit = h('input', { type: 'text', maxlength: 60, placeholder: 'ejemplo.py', 'aria-label': 'Título de la ventana' });
  tit.addEventListener('change', () => editarAtributos((nn) => attr(nn, 'data-titulo', tit.value.trim()), { pintar: true }));
  const res = h('input', { type: 'text', maxlength: 40, placeholder: 'Ej.: 2, 4-6', 'aria-label': 'Líneas resaltadas' });
  res.addEventListener('change', () => {
    const limpio = res.value.replace(/[^0-9,\- ]/g, '').trim();
    editarAtributos((nn) => attr(nn, 'data-res', limpio), { pintar: true });
  });
  P.cbTa = ta; P.cbLang = lang; P.cbTema = tema; P.cbTit = tit; P.cbRes = res;
  return seccion('Bloque de código',
    ta,
    h('div', { class: 'fila' }, h('label', { class: 'num' }, 'Lenguaje', lang), h('label', { class: 'num' }, 'Tema', tema)),
    casilla('cbNums', 'data-nums', 'Números de línea'),
    casilla('cbBarra', 'data-barra', 'Barra de ventana con título'),
    h('div', { class: 'fila' }, h('label', { class: 'num' }, 'Título', tit)),
    h('div', { class: 'fila' }, h('label', { class: 'num' }, 'Líneas resaltadas', res)),
    casilla('cbLin', 'data-lin-anim', 'Mostrar línea por línea al presentar'),
    h('p', { class: 'vacio-panel' }, 'Doble clic en el bloque para editar el código. Las esquinas cambian el tamaño de la letra; los lados, el ancho.'));
}

const ENTRADAS_UI = [['', 'Ninguna'], ['aparecer', 'Aparecer'], ['arriba', 'Subir'], ['abajo', 'Bajar'], ['izquierda', 'Entrar desde la izquierda'],
  ['derecha', 'Entrar desde la derecha'], ['zoom', 'Zoom'], ['pop', 'Rebote al aparecer'], ['desenfoque', 'Desenfoque'], ['barrido', 'Barrido (revelar)']];
const BUCLES_UI = [['', 'Ninguno'], ['pulso', 'Pulso'], ['flotar', 'Flotar'], ['girar', 'Girar'], ['rebote', 'Saltar'], ['parpadeo', 'Parpadeo'], ['latido', 'Latido']];

let pruebaT = null;
/** Reproduce las animaciones de la diapositiva en el propio editor (sin guardar nada). */
function probarAnimaciones() {
  detenerPrueba();
  const clics = Array.from(E.stage.querySelectorAll('[data-disp="clic"]'));
  E.stage.classList.add('anima', 'probando');
  clics.forEach((c, i) => setTimeout(() => { if (E.stage.classList.contains('probando')) c.classList.add('visto'); }, 700 + i * 900));
  pruebaT = setTimeout(detenerPrueba, 4000 + clics.length * 900);
  document.addEventListener('pointerdown', detenerPrueba, { once: true, capture: true });
}
function detenerPrueba() {
  clearTimeout(pruebaT); pruebaT = null;
  E.stage.classList.remove('anima', 'probando');
  E.stage.querySelectorAll('.visto').forEach((n) => n.classList.remove('visto'));
}

function seccionAnimacion(n) {
  const sel = (opts, etq) => h('select', { 'aria-label': etq }, opts.map(([v, t]) => h('option', { value: v }, t)));
  const ent = sel(ENTRADAS_UI, 'Efecto de entrada');
  const bucle = sel(BUCLES_UI, 'Movimiento continuo');
  const disp = sel([['', 'Automáticamente'], ['clic', 'Con un clic o tecla']], 'Cuándo empieza');
  ent.addEventListener('change', () => editarAtributos((nn) => attr(nn, 'data-anim', ent.value)));
  bucle.addEventListener('change', () => editarAtributos((nn) => attr(nn, 'data-bucle', bucle.value)));
  disp.addEventListener('change', () => editarAtributos((nn) => attr(nn, 'data-disp', disp.value)));
  const tiempo = (v, k) => editarAtributos((nn) => { if (v == null) nn.style.removeProperty(k); else nn.style.setProperty(k, `${Math.max(0, Math.min(10000, Math.round(v)))}ms`); });
  P.anEnt = ent; P.anBucle = bucle; P.anDisp = disp;
  return seccion('Animación',
    h('div', { class: 'fila' }, h('label', { class: 'num' }, 'Entrada', ent)),
    h('div', { class: 'fila' }, h('label', { class: 'num' }, 'Movimiento continuo', bucle)),
    h('div', { class: 'fila' }, h('label', { class: 'num' }, 'Empieza', disp)),
    h('div', { class: 'fila' }, campoNum('Duración ms', 'anDur', (v) => tiempo(v, '--dur'), { min: 100, max: 10000, paso: 100 }),
      campoNum('Retraso ms', 'anRet', (v) => tiempo(v, '--delay'), { min: 0, max: 10000, paso: 100 })),
    h('div', { class: 'fila' }, botonCorto('▶ Probar animaciones', probarAnimaciones, { titulo: 'Reproduce las animaciones de esta diapositiva' })),
    h('p', { class: 'vacio-panel' }, 'Solo se ven al presentar (o con «Probar»). Los elementos «con un clic» aparecen uno a uno con la barra espaciadora o la flecha →.'));
}

function panelElemento(n) {
  P = {};
  const tipo = n.dataset.t || 'html';
  const nombres = { texto: 'Texto', forma: 'Forma', img: 'Imagen', html: 'Bloque HTML', formula: 'Fórmula', linea: 'Línea / flecha', tabla: 'Tabla', codigo: 'Bloque de código' };
  const raiz = h('div');
  raiz.append(h('div', { class: 'tipo-sel' }, nombres[tipo] || 'Elemento',
    h('span', { class: 'grupo' }, botonCorto('⧉', duplicarSel, { titulo: 'Duplicar (Ctrl+D)' }), botonCorto('🗑', eliminarSel, { titulo: 'Eliminar (Supr)', clase: 'peligro' }))));

  if (SM.activo()) raiz.append(SM.seccionElemento(n));
  if (tipo === 'formula') raiz.append(seccionFormula(n));
  if (tipo === 'linea') raiz.append(seccionLinea(n));
  if (tipo === 'tabla') raiz.append(seccionTabla(n));
  if (tipo === 'codigo') raiz.append(seccionCodigo(n));
  raiz.append(seccionAnimacion(n));

  raiz.append(seccion('Posición y tamaño',
    h('div', { class: 'fila' }, campoNum('X', 'x', (v) => aplicarCaja('x', v)), campoNum('Y', 'y', (v) => aplicarCaja('y', v))),
    h('div', { class: 'fila' }, campoNum('Ancho', 'w', (v) => aplicarCaja('w', v), { min: 8 }), campoNum('Alto', 'h', (v) => aplicarCaja('h', v), { min: 8 }),
      campoNum('Giro °', 'r', (v) => aplicarCaja('r', v)))));

  if (tipo !== 'img' && tipo !== 'linea' && tipo !== 'codigo') {
    const fuente = h('select', { 'aria-label': 'Fuente' }, h('option', { value: '' }, 'Personalizada'), FUENTES.map(([nom, val]) => h('option', { value: val }, nom)));
    fuente.addEventListener('change', () => { if (fuente.value) estilo('font-family', fuente.value); });
    P.fuente = fuente;
    raiz.append(seccion('Texto',
      h('div', { class: 'fila' }, h('label', { class: 'num' }, 'Fuente', fuente)),
      h('div', { class: 'fila' }, campoNum('Tamaño', 'tam', (v) => estilo('font-size', Math.max(6, v) + 'px'), { min: 6 }),
        campoNum('Interlineado', 'lh', (v) => estilo('line-height', String(Math.max(0.6, v))), { min: 0.6, paso: 0.05 }),
        h('label', { class: 'num' }, 'Color', campoColor('color', 'Color del texto', 'color'))),
      h('div', { class: 'fila' },
        h('span', { class: 'grupo' },
          botonCorto('B', () => estilo('font-weight', parseInt(getComputedStyle(nodoSel()).fontWeight, 10) >= 600 ? '400' : '700'), { titulo: 'Negrita', clave: 'neg', clase: 'neg' }),
          botonCorto('I', () => estilo('font-style', getComputedStyle(nodoSel()).fontStyle === 'italic' ? 'normal' : 'italic'), { titulo: 'Cursiva', clave: 'cur' }),
          botonCorto('U', () => estilo('text-decoration', /underline/.test(getComputedStyle(nodoSel()).textDecorationLine) ? 'none' : 'underline'), { titulo: 'Subrayado', clave: 'sub' })),
        h('span', { class: 'grupo' },
          botonCorto('⇤', () => estilo('text-align', 'left'), { titulo: 'Alinear a la izquierda', clave: 'al-left' }),
          botonCorto('↔', () => estilo('text-align', 'center'), { titulo: 'Centrar', clave: 'al-center' }),
          botonCorto('⇥', () => estilo('text-align', 'right'), { titulo: 'Alinear a la derecha', clave: 'al-right' })))));
    P.neg.style.fontWeight = '800'; P.cur.style.fontStyle = 'italic'; P.sub.style.textDecoration = 'underline';

    raiz.append(seccion('Relleno',
      h('div', { class: 'fila' },
        h('label', { class: 'num' }, 'Color de fondo', campoColor('fondo', 'Color de relleno', 'background-color', (nn, v) => { nn.style.setProperty('background', v); })),
        botonCorto('Sin relleno', () => estilo('background', 'none'), { titulo: 'Quitar relleno' }))));
  }

  const bordeColor = campoColor('bordeColor', 'Color del borde', 'border-color', () => { /* se aplica abajo */ });
  bordeColor.addEventListener('input', () => { const nn = nodoSel(); if (nn && parseFloat(P.bordeGrosor.value) > 0) nn.style.setProperty('border', `${P.bordeGrosor.value}px solid ${bordeColor.value}`); });
  raiz.append(seccion('Borde y efectos',
    h('div', { class: 'fila' }, campoNum('Grosor borde', 'bordeGrosor', () => aplicarBorde(), { min: 0, max: 40 }),
      h('label', { class: 'num' }, 'Color', bordeColor),
      campoNum('Radio', 'radio', (v) => estilo('border-radius', Math.max(0, v) + 'px'), { min: 0 })),
    h('div', { class: 'fila' }, h('label', { class: 'num' }, 'Opacidad', (() => {
      const r = h('input', { type: 'range', min: 5, max: 100, step: 1, 'aria-label': 'Opacidad' });
      let antes = null, id = null;
      r.addEventListener('input', () => {
        const nn = nodoSel(); if (!nn) return;
        if (!antes) { id = nn.dataset.eid; antes = copiaEl(id); S.ocupado.add(id); }
        nn.style.opacity = String(r.value / 100); empujarEl(id);
      });
      r.addEventListener('change', () => { if (!antes) return; S.ocupado.delete(id); terminarGesto(id, antes); antes = null; });
      P.opac = r; return r;
    })())),
    h('label', { class: 'fila', style: { alignItems: 'center', gap: '8px' } }, (() => {
      const c = h('input', { type: 'checkbox' });
      c.addEventListener('change', () => estilo('filter', c.checked ? 'drop-shadow(0 8px 14px rgba(0,0,0,.3))' : ''));
      P.sombra = c; return c;
    })(), 'Sombra')));

  if (tipo === 'img') {
    const aj = h('select', { 'aria-label': 'Ajuste de la imagen' },
      h('option', { value: 'cover' }, 'Rellenar (recortar)'), h('option', { value: 'contain' }, 'Contener'), h('option', { value: 'fill' }, 'Estirar'));
    aj.addEventListener('change', () => estilo('object-fit', aj.value));
    P.ajuste = aj;
    raiz.append(seccion('Imagen',
      h('div', { class: 'fila' }, h('label', { class: 'num' }, 'Ajuste', aj)),
      h('div', { class: 'fila' }, botonCorto('Cambiar imagen…', () => elegirImagen(n.dataset.eid)))));
  }

  if (tipo === 'html') {
    raiz.append(seccion('Código', h('div', { class: 'fila' }, botonCorto('Editar el HTML de este bloque', () => { cambiarTab('codigo'); E.alcance.value = 'elemento'; sincronizarCodigo(true); }))));
  }

  raiz.append(seccion('Capas',
    h('div', { class: 'fila' },
      botonCorto('Al frente', () => ordenCapas('frente')), botonCorto('Adelante', () => ordenCapas('adelante')),
      botonCorto('Atrás', () => ordenCapas('atras')), botonCorto('Al fondo', () => ordenCapas('fondo')))));
  return raiz;
}

function cambiarFondo(valor, { registrar = true } = {}) {
  const sl = slideActual();
  if (!sl) return;
  const antes = sl.bg || '#ffffff';
  if (antes === valor) return;
  aplicarCambios(sl.id, [], { antes, despues: valor }, { registrar });
}

/** Guarda el tema (y la paleta personalizada) en la presentación. */
function guardarTemaPres(t) {
  if (S.pres) { S.pres.tema = t.tema; if (t.paleta) S.pres.paleta = t.paleta; else delete S.pres.paleta; }
  S.store.actualizarPresentacion(S.pid, { tema: t.tema, paleta: t.paleta || S.store.BORRAR });
  panelClave = '';
  actualizarPanel();
}

/** Aplica un cambio a varias diapositivas como un solo paso de deshacer. */
function aplicarGrupo(grupo, pres = null) {
  if (S.editando) finalizarEdicion();
  cerrarSesionAuto();
  for (const g of grupo) aplicarCambios(g.sid, g.cambios, g.bg, { registrar: false });
  if (pres) guardarTemaPres(pres.despues);
  registrarOp({ grupo, pres });
  refrescarTrasCambio();
}

async function aplicarTema(id, paleta = null) {
  const dest = id === 'personalizado' ? paletaSegura(paleta) : TEMAS[id];
  if (!dest) { aviso('Esos colores o fuentes no son válidos.', 'error'); return; }
  if (!(await confirmar('Se cambiarán los colores y las fuentes de todas las diapositivas. Los elementos con colores propios se respetan. Podrás deshacerlo con Ctrl+Z.', 'Aplicar tema', `¿Aplicar el tema «${dest.nombre}»?`, false))) return;
  const de = tema();
  const grupo = [];
  for (const sl of S.slides) {
    const r = retemarDiapositiva(sl, de, dest);
    if (r.cambios.length || r.bg) grupo.push({ sid: sl.id, cambios: r.cambios, bg: r.bg });
  }
  const pres = {
    antes: { tema: (S.pres && S.pres.tema) || 'claro', paleta: (S.pres && S.pres.paleta) || null },
    despues: { tema: id, paleta: id === 'personalizado' ? dest : null },
  };
  aplicarGrupo(grupo, pres);
  aviso(`Tema «${dest.nombre}» aplicado.`, 'ok');
}

function escalarTextoDeck(factor) {
  const grupo = [];
  for (const sl of S.slides) {
    const cambios = [];
    for (const [id, e] of Object.entries(sl.el || {})) {
      const hn = escalarTextoHtml(e.h, factor);
      if (hn !== e.h) cambios.push({ id, antes: { z: e.z, h: e.h }, despues: { z: e.z, h: hn } });
    }
    if (cambios.length) grupo.push({ sid: sl.id, cambios, bg: null });
  }
  if (!grupo.length) { aviso('No hay texto que ajustar.'); return; }
  aplicarGrupo(grupo, null);
  aviso(factor > 1 ? 'Texto agrandado en toda la presentación.' : 'Texto reducido en toda la presentación.', 'ok');
}

function colorHex(v, defecto) {
  const m = /#[0-9a-f]{6}/i.exec(v || '');
  if (m) return m[0].toLowerCase();
  const r = /rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)/i.exec(v || '');
  if (r) return '#' + [r[1], r[2], r[3]].map((x) => Number(x).toString(16).padStart(2, '0')).join('');
  return defecto;
}

function seccionTema() {
  const actual = (S.pres && S.pres.tema) || 'claro';
  const t0 = tema();
  const opciones = Object.entries(TEMAS).map(([id, t]) => {
    const mini = h('span', { class: 'tema-mini' }, h('b', {}, 'Aa'), h('i'));
    mini.style.background = t.bg; mini.style.color = t.fg; mini.firstChild.style.fontFamily = t.titulo; mini.lastChild.style.background = t.ac;
    const b = h('button', { type: 'button', class: 'tema-op' + (id === actual ? ' activo' : ''), title: t.nombre, 'aria-label': `Tema ${t.nombre}`, 'aria-pressed': String(id === actual) },
      mini, h('span', { class: 'tema-nom' }, t.nombre));
    b.addEventListener('click', () => { if (id !== actual) aplicarTema(id); });
    return b;
  });

  const col = (etq, val) => { const i = h('input', { type: 'color', value: val, 'aria-label': etq, title: etq }); return h('label', { class: 'num' }, etq, i); };
  const cFondo = col('Fondo', colorHex(t0.bg, '#ffffff')), cTexto = col('Texto', colorHex(t0.fg, '#1c1f23'));
  const cAcento = col('Acento', colorHex(t0.ac, '#1f7a4d')), cSuave = col('Fondo suave', colorHex(t0.suave, '#eaf3ee'));
  const sel = (etq, val) => {
    const x = h('select', { 'aria-label': etq }, FUENTES.map(([nom, v]) => h('option', { value: v }, nom)));
    x.value = FUENTES.some(([, v]) => v === val) ? val : FUENTES[0][1];
    return x;
  };
  const fTit = sel('Fuente de los títulos', t0.titulo), fCue = sel('Fuente del texto', t0.fuente);
  const val = (c) => c.querySelector('input').value;
  const aplicar = h('button', { type: 'button', class: 'btn primario' }, 'Aplicar a toda la presentación');
  aplicar.addEventListener('click', () => aplicarTema('personalizado', {
    bg: val(cFondo), fg: val(cTexto), ac: val(cAcento), suave: val(cSuave), fuente: fCue.value, titulo: fTit.value,
  }));
  const pers = h('details', { class: 'paleta', open: actual === 'personalizado' }, h('summary', {}, 'Personalizar colores y fuentes'),
    h('div', { class: 'fila' }, cFondo, cTexto, cAcento),
    h('div', { class: 'fila' }, cSuave),
    h('div', { class: 'fila' }, h('label', { class: 'num' }, 'Títulos', fTit)),
    h('div', { class: 'fila' }, h('label', { class: 'num' }, 'Texto', fCue)),
    h('div', { class: 'fila' }, aplicar));

  return seccion('Tema de la presentación',
    h('div', { class: 'temas' }, opciones),
    pers,
    h('div', { class: 'fila', style: { marginTop: '10px', alignItems: 'center' } }, h('span', { class: 'num' }, 'Tamaño de todo el texto'),
      botonCorto('A−', () => escalarTextoDeck(0.9), { titulo: 'Reducir todo el texto un 10 %' }),
      botonCorto('A+', () => escalarTextoDeck(1.1), { titulo: 'Agrandar todo el texto un 10 %' })),
    h('p', { class: 'vacio-panel' }, 'Cambia colores y fuentes de todas las diapositivas a la vez. Las diapositivas nuevas usan el tema elegido.'));
}

function panelSlide() {
  P = {};
  const raiz = h('div');
  const color = h('input', { type: 'color', 'aria-label': 'Color de fondo', title: 'Color de fondo' });
  let antes = null;
  color.addEventListener('input', () => { if (antes == null) antes = (slideActual() || {}).bg || '#ffffff'; aplicarFondo(E.stage, color.value); });
  color.addEventListener('change', () => {
    const sl = slideActual();
    if (!sl || antes == null) return;
    sl.bg = antes; // para que cambiarFondo registre el valor anterior correcto
    cambiarFondo(color.value);
    antes = null;
  });
  P.bgColor = color;
  if (SM.activo()) raiz.append(SM.seccionFotograma());
  raiz.append(seccionTema());
  raiz.append(seccion('Fondo de la diapositiva',
    h('div', { class: 'fila' }, h('label', { class: 'num' }, 'Color', color)),
    h('div', { class: 'fondos' }, FONDOS.map((f) => {
      const b = h('button', { class: 'fondo-op', 'aria-label': 'Usar este fondo', title: f.startsWith('#') ? f : 'Degradado' });
      b.style.background = f;
      b.addEventListener('click', () => cambiarFondo(f));
      return b;
    })),
    h('div', { class: 'fila', style: { marginTop: '10px' } }, botonCorto('Aplicar este fondo a todas', async () => {
      const sl = slideActual();
      if (!sl) return;
      if (!(await confirmar('El fondo de esta diapositiva se copiará a todas las demás.', 'Aplicar', '¿Aplicar a todas?'))) return;
      for (const s of S.slides) if (s.id !== sl.id && s.bg !== sl.bg) { s.bg = sl.bg; S.store.actualizarDiapositiva(S.pid, s.id, { bg: sl.bg }); programarMiniatura(s.id); }
      aviso('Fondo aplicado a todas las diapositivas.', 'ok');
    }))));
  raiz.append(seccion('Animaciones', h('div', { class: 'fila' }, botonCorto('▶ Probar animaciones', probarAnimaciones)),
    h('p', { class: 'vacio-panel' }, 'Selecciona un elemento para darle un efecto de entrada o un movimiento continuo.')));
  raiz.append(seccion('Consejos', h('p', { class: 'vacio-panel' },
    'Haz clic en un elemento para moverlo, redimensionarlo o girarlo. Doble clic en un texto para escribir. ' +
    'Con Mayús al mover se bloquea el eje; con Alt se desactiva el imán. En «Código» puedes editar el HTML.')));
  return raiz;
}

function actualizarPanel() {
  const n = nodoSel();
  const clave = `${S.sid}|${S.sel}|${n ? n.dataset.t : ''}|${SM.activo() ? 'sm' : ''}`;
  if (clave !== panelClave) {
    panelClave = clave;
    E.tabDiseno.replaceChildren(n ? panelElemento(n) : panelSlide());
  }
  sincronizarValores();
}

function sincronizarValores() {
  const sl = slideActual();
  const n = nodoSel();
  if (!n) {
    if (P.bgColor && sl && document.activeElement !== P.bgColor) {
      const m = /^#[0-9a-f]{6}$/i.test(sl.bg || '') ? sl.bg : '#ffffff';
      P.bgColor.value = m;
    }
    return;
  }
  if (P.tex) {
    const t = n.getAttribute('data-tex') || '';
    if (document.activeElement !== P.tex && P.tex.value !== t) { P.tex.value = t; P.texErr.textContent = errorTex(t, n.getAttribute('data-d') === '1'); }
    if (P.texDisp) P.texDisp.checked = n.getAttribute('data-d') === '1';
  }
  if (P.cbTa) {
    const t = textoDeCodigo(n);
    if (document.activeElement !== P.cbTa && P.cbTa.value !== t) P.cbTa.value = t;
    P.cbLang.value = n.getAttribute('data-lang') || 'texto';
    P.cbTema.value = n.getAttribute('data-tema') || 'oscuro';
    P.cbNums.checked = n.getAttribute('data-nums') === '1';
    P.cbBarra.checked = n.getAttribute('data-barra') === '1';
    P.cbLin.checked = n.getAttribute('data-lin-anim') === '1';
    if (document.activeElement !== P.cbTit) P.cbTit.value = n.getAttribute('data-titulo') || '';
    if (document.activeElement !== P.cbRes) P.cbRes.value = n.getAttribute('data-res') || '';
    P.cbTit.disabled = !P.cbBarra.checked;
  }
  if (P.anEnt) {
    P.anEnt.value = n.getAttribute('data-anim') || '';
    P.anBucle.value = n.getAttribute('data-bucle') || '';
    P.anDisp.value = n.getAttribute('data-disp') === 'clic' ? 'clic' : '';
    const num = (v) => { const m = /^(-?[\d.]+)ms$/.exec(String(v || '').trim()); return m ? Number(m[1]) : null; };
    if (document.activeElement !== P.anDur) setVal(P.anDur, num(n.style.getPropertyValue('--dur')) ?? 600);
    if (document.activeElement !== P.anRet) setVal(P.anRet, num(n.style.getPropertyValue('--delay')) ?? 0);
  }
  if (P.lGrosor) {
    setVal(P.lGrosor, n.getAttribute('data-g') || 6);
    P.lPuntas.value = n.getAttribute('data-puntas') || '0';
    P.lEstilo.value = n.getAttribute('data-estilo') || 'solid';
    if (document.activeElement !== P.lColor) P.lColor.value = aHex(getComputedStyle(n).color);
  }
  if (P.tbEnc) {
    const t = n.querySelector('table');
    P.tbEnc.checked = !!t && tieneEncabezado(t);
    P.tbCebra.checked = n.getAttribute('data-cebra') === '1';
    const ve = n.style.getPropertyValue('--tb-enc').trim(), vl = n.style.getPropertyValue('--tb-linea').trim();
    if (/^#[0-9a-f]{6}$/i.test(ve) && document.activeElement !== P.tbEncColor) P.tbEncColor.value = ve;
    if (document.activeElement !== P.tbLineaColor) P.tbLineaColor.value = /^#[0-9a-f]{6}$/i.test(vl) ? vl : aHex(getComputedStyle(n).color);
  }
  if (!P.x) return;
  const c = leerCaja(n);
  const cs = getComputedStyle(n);
  setVal(P.x, r1(c.x)); setVal(P.y, r1(c.y)); setVal(P.w, r1(c.w)); setVal(P.h, r1(c.h)); setVal(P.r, r1(c.r));
  if (P.tam) {
    const fs = parseFloat(cs.fontSize) || 0;
    setVal(P.tam, Math.round(fs * 10) / 10);
    const lh = parseFloat(cs.lineHeight);
    setVal(P.lh, Number.isFinite(lh) && fs ? Math.round((lh / fs) * 100) / 100 : 1.2);
    if (document.activeElement !== P.color) P.color.value = aHex(cs.color);
    const fam = (cs.fontFamily.split(',')[0] || '').replace(/["']/g, '').trim().toLowerCase();
    const op = Array.from(P.fuente.options).find((o) => o.value && o.value.toLowerCase().replace(/['"]/g, '').startsWith(fam));
    P.fuente.value = op ? op.value : '';
    P.neg.classList.toggle('activo', parseInt(cs.fontWeight, 10) >= 600);
    P.cur.classList.toggle('activo', cs.fontStyle === 'italic');
    P.sub.classList.toggle('activo', /underline/.test(cs.textDecorationLine));
    const al = cs.textAlign === 'start' ? 'left' : cs.textAlign === 'end' ? 'right' : cs.textAlign;
    for (const k of ['left', 'center', 'right']) P['al-' + k].classList.toggle('activo', al === k);
  }
  if (P.fondo && document.activeElement !== P.fondo && !esTransparente(cs.backgroundColor)) P.fondo.value = aHex(cs.backgroundColor);
  const bg = parseFloat(cs.borderTopWidth) || 0;
  setVal(P.bordeGrosor, bg);
  if (document.activeElement !== P.bordeColor && bg > 0) P.bordeColor.value = aHex(cs.borderTopColor);
  const rad = cs.borderTopLeftRadius;
  setVal(P.radio, rad.endsWith('%') ? '' : Math.round(parseFloat(rad) || 0));
  if (document.activeElement !== P.opac) P.opac.value = String(Math.round((parseFloat(cs.opacity) || 1) * 100));
  P.sombra.checked = /drop-shadow/.test(n.style.filter || '');
  if (P.ajuste) P.ajuste.value = n.style.objectFit || 'cover';
}

// ═════════════════════════════════════════════════════════════════════════
//  Panel «Código»
// ═════════════════════════════════════════════════════════════════════════

function estadoCodigo(texto, tipo = '') {
  E.codigoEstado.textContent = texto;
  E.codigoEstado.className = 'codigo-estado' + (tipo ? ' ' + tipo : '');
}

function textoCodigo() {
  const sl = slideActual();
  if (!sl) return '';
  if (E.alcance.value === 'elemento') return S.sel ? serializarElemento(S.sel, sl) : '';
  return serializarCodigo(sl);
}

// Relación entre líneas del código y elementos del lienzo. Cada elemento empieza en una
// línea con «<etiqueta data-eid="…"», así que basta mirar hacia arriba desde el cursor.
const RE_EID = /^\s*<[A-Za-z][\w:-]*\s+data-eid="(e[a-z0-9]+)"/;
const RE_SECCION = /^\s*<\/?section/;

function eidEnLinea(texto, linea) {
  const ls = texto.split('\n');
  if (linea < 0 || linea >= ls.length || RE_SECCION.test(ls[linea])) return null;
  for (let i = linea; i >= 0; i--) {
    if (RE_SECCION.test(ls[i])) return null;
    const m = RE_EID.exec(ls[i]);
    if (m) return m[1];
  }
  return null;
}

function rangoDeEid(texto, id) {
  const ls = texto.split('\n');
  const ini = ls.findIndex((l) => { const m = RE_EID.exec(l); return m && m[1] === id; });
  if (ini < 0) return null;
  let fin = ls.length - 1;
  for (let i = ini + 1; i < ls.length; i++) if (RE_EID.test(ls[i]) || RE_SECCION.test(ls[i])) { fin = i - 1; break; }
  while (fin > ini && !ls[fin].trim()) fin--;
  return { ini, fin };
}

/** Resalta en el código el elemento seleccionado y, si se pide, lleva el cursor hasta él. */
function marcarElementoEnCodigo({ mover = false } = {}) {
  if (!CE || tabActual !== 'codigo') return;
  if (E.alcance.value !== 'slide' || !S.sel) { CE.resaltarRango(null); return; }
  const r = rangoDeEid(CE.getValor(), S.sel);
  if (!r) { CE.resaltarRango(null); if (mover) moverPendiente = true; return; }
  CE.resaltarRango(r.ini, r.fin);
  if (mover && !sincronizandoCursor) {
    const l = CE.cursor().linea;
    if (l < r.ini || l > r.fin) CE.irALinea(r.ini);
  }
}

function alCursorCodigo(info, porUsuario) {
  E.codigoPos.textContent = `Ln ${info.linea + 1}, Col ${info.col}`;
  if (!porUsuario || E.alcance.value !== 'slide') return;
  const id = eidEnLinea(CE.getValor(), info.linea);
  if (id && id !== S.sel && nodoPorId(id)) {
    sincronizandoCursor = true;
    try { seleccionar(id); } finally { sincronizandoCursor = false; }
  }
}

function programarSyncCodigo() {
  if (!CE || tabActual !== 'codigo' || timers.syncCodigo) return;
  timers.syncCodigo = setTimeout(() => { timers.syncCodigo = 0; if (enEditor) sincronizarCodigo(); }, 160);
}

function sincronizarCodigo(forzar = false) {
  if (!CE) return;
  if (tabActual !== 'codigo') { codigoPendiente = true; if (forzar) codigoSucio = false; return; }
  const esEl = E.alcance.value === 'elemento';
  if (esEl && !S.sel) {
    CE.setValor('');
    CE.setDeshabilitado(true, 'Selecciona un elemento en el lienzo para editar su HTML.');
    codigoSucio = false; codigoBase = ''; estadoCodigo('');
    return;
  }
  CE.setDeshabilitado(false);
  const texto = textoCodigo();
  if (codigoSucio && !forzar) {
    if (texto !== codigoBase) estadoCodigo('Alguien cambió esta diapositiva. «Recargar» descarta tu texto y muestra la versión nueva.', 'error');
    return;
  }
  if (CE.tieneFoco() && !forzar) return; // no pisar lo que la persona está escribiendo
  if (CE.getValor() !== texto) CE.setValor(texto);
  codigoBase = texto; codigoSucio = false; codigoPendiente = false;
  if (forzar) estadoCodigo('');
  marcarElementoEnCodigo({ mover: moverPendiente });
  moverPendiente = false;
}

function alCambiarCodigo() {
  codigoSucio = CE.getValor() !== codigoBase;
  if (!codigoSucio) { estadoCodigo(''); return; }
  if (E.autoAplicar.checked) {
    estadoCodigo('Se aplicará al dejar de escribir…');
    clearTimeout(timers.auto);
    timers.auto = setTimeout(() => { if (enEditor && codigoSucio) aplicarCodigo({ auto: true }); }, 900);
  } else {
    estadoCodigo('Cambios sin aplicar · Ctrl+Enter para aplicar');
  }
}

/** Convierte en UN solo paso de deshacer todo lo aplicado automáticamente mientras se escribía. */
function cerrarSesionAuto() {
  const ses = sesionAuto;
  sesionAuto = null;
  if (!ses) return;
  const sl = slidePorId(ses.sid);
  if (!sl) return;
  const cambios = [];
  for (const [id, antes] of ses.antes) {
    const despues = sl.el && sl.el[id] ? { z: sl.el[id].z, h: sl.el[id].h } : null;
    if (!antes && !despues) continue;
    if (antes && despues && antes.z === despues.z && antes.h === despues.h) continue;
    cambios.push({ id, antes, despues });
  }
  const bgAhora = sl.bg || '#ffffff';
  const bg = ses.bgAntes !== undefined && ses.bgAntes !== bgAhora ? { antes: ses.bgAntes, despues: bgAhora } : null;
  if (cambios.length || bg) registrarOp({ sid: ses.sid, cambios, bg });
}

function aplicarCodigo({ auto = false } = {}) {
  const sl = slideActual();
  if (!sl || !CE) return;
  const txt = CE.getValor();
  let cambios = [], bg = null, info;
  if (E.alcance.value === 'elemento') {
    if (!S.sel) return;
    const r = parsearElemento(txt, S.sel, sl);
    if (!r.h) { estadoCodigo(r.avisos[0] || 'El código no contiene un elemento válido.', 'error'); return; }
    const antes = copiaEl(S.sel);
    if (!antes) { estadoCodigo('Ese elemento ya no existe.', 'error'); return; }
    if (antes.h !== r.h) cambios.push({ id: S.sel, antes, despues: { z: antes.z, h: r.h } });
    info = r;
  } else {
    const r = parsearCodigo(txt, sl);
    const ids = new Set([...Object.keys(sl.el || {}), ...Object.keys(r.el)]);
    for (const id of ids) {
      const a = (sl.el || {})[id] || null, d = r.el[id] || null;
      if (!a && !d) continue;
      if (a && d && a.h === d.h && a.z === d.z) continue;
      cambios.push({ id, antes: a ? { z: a.z, h: a.h } : null, despues: d });
    }
    if (r.bg && r.bg !== (sl.bg || '')) bg = { antes: sl.bg || '#ffffff', despues: r.bg };
    if (pesoDiapositiva({ el: r.el, bg: r.bg || sl.bg, notas: sl.notas }) > LIMITE_BYTES) {
      estadoCodigo('Esa diapositiva pesaría demasiado (límite ≈ 1 MB). Quita imágenes incrustadas.', 'error'); return;
    }
    info = r;
  }
  const extra = [...(info.avisos || [])];
  if (info.quitados) extra.push(`Se eliminaron ${info.quitados} etiquetas o atributos no permitidos.`);
  if (!cambios.length && !bg) {
    if (auto) { codigoBase = txt; codigoSucio = false; estadoCodigo(extra.join(' ')); }
    else estadoCodigo(['Sin cambios.', ...extra].join(' '));
    return;
  }
  if (auto) {
    // Se aplica en vivo, pero el historial recibe un único paso al terminar de escribir.
    if (sesionAuto && sesionAuto.sid !== sl.id) cerrarSesionAuto();
    if (!sesionAuto) sesionAuto = { sid: sl.id, antes: new Map(), bgAntes: undefined };
    for (const c of cambios) if (!sesionAuto.antes.has(c.id)) sesionAuto.antes.set(c.id, c.antes);
    if (bg && sesionAuto.bgAntes === undefined) sesionAuto.bgAntes = bg.antes;
    aplicarCambios(sl.id, cambios, bg, { registrar: false });
    actualizarBotonesUndo();
    codigoBase = txt; codigoSucio = false;
    refrescarTrasCambio();
    estadoCodigo(['Aplicado automáticamente.', ...extra].join(' '), 'ok');
    return;
  }
  cerrarSesionAuto();
  aplicarCambios(sl.id, cambios, bg);
  codigoSucio = false;
  refrescarTrasCambio();
  sincronizarCodigo(true);
  estadoCodigo([`Aplicado (${cambios.length} elemento${cambios.length === 1 ? '' : 's'} cambiado${cambios.length === 1 ? '' : 's'}).`, ...extra].join(' '), 'ok');
}

function sincronizarNotas() {
  if (document.activeElement === E.notas) return;
  const sl = slideActual();
  const v = sl ? (sl.notas || '') : '';
  if (E.notas.value !== v) E.notas.value = v;
}

function guardarNotas() {
  clearTimeout(timers.notas);
  const sl = slideActual();
  if (!sl || !enEditor) return;
  const v = E.notas.value;
  if (v === (sl.notas || '')) return;
  sl.notas = v;
  S.store.actualizarDiapositiva(S.pid, sl.id, { notas: v });
}

function cambiarTab(t) {
  tabActual = t;
  pestanaActiva(t);
  $$('.tab', E.panelDer).forEach((b) => { const a = b.dataset.tab === t; b.classList.toggle('activa', a); b.setAttribute('aria-selected', a); });
  E.tabDiseno.hidden = t !== 'diseno';
  E.tabCodigo.hidden = t !== 'codigo';
  E.tabNotas.hidden = t !== 'notas';
  if (t === 'codigo') { sincronizarCodigo(); if (CE) CE.refrescar(); }
  if (t === 'notas') sincronizarNotas();
}

// ═════════════════════════════════════════════════════════════════════════
//  Zoom
// ═════════════════════════════════════════════════════════════════════════

function ajustarEscala() {
  const l = E.lienzo;
  if (!l) return;
  const cs = getComputedStyle(l);
  const dw = l.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight);
  const dh = l.clientHeight - parseFloat(cs.paddingTop) - parseFloat(cs.paddingBottom);
  let s = S.zoom === 'ajustar' ? Math.min(dw / ANCHO, dh / ALTO) : parseFloat(S.zoom);
  if (!Number.isFinite(s) || s <= 0.05) return;
  s = Math.min(s, 2);
  S.escala = s;
  E.marco.style.width = ANCHO * s + 'px';
  E.marco.style.height = ALTO * s + 'px';
  E.marco.style.setProperty('--s', String(s));
}

// ═════════════════════════════════════════════════════════════════════════
//  Barra de inserción, compartir, exportar
// ═════════════════════════════════════════════════════════════════════════

function menuTexto(ancla) {
  abrirMenu(ancla, [
    { texto: 'Título', icono: 'T', fn: () => agregarEl(elementoNuevo('titulo', tema()), { editar: true }) },
    { texto: 'Subtítulo', icono: 't', fn: () => agregarEl(elementoNuevo('subtitulo', tema()), { editar: true }) },
    { texto: 'Párrafo', icono: '¶', fn: () => agregarEl(elementoNuevo('cuerpo', tema()), { editar: true }) },
    { texto: 'Lista con viñetas', icono: '•', fn: () => agregarEl(elementoNuevo('lista', tema()), { editar: true }) },
  ]);
}

function menuFormas(ancla) {
  const f = (t, n, i) => ({ texto: n, icono: i, fn: () => agregarEl(elementoNuevo(t, tema())) });
  abrirMenu(ancla, [f('rect', 'Rectángulo', '▭'), f('circulo', 'Círculo', '●'), f('triangulo', 'Triángulo', '▲'),
    f('rombo', 'Rombo', '◆'), f('hexagono', 'Hexágono', '⬢'), f('estrella', 'Estrella', '★'), f('flecha', 'Flecha de bloque', '➜'),
    '-', f('linea-recta', 'Línea', '―'), f('flecha-linea', 'Flecha', '→'), f('flecha-doble', 'Flecha de doble punta', '↔'),
    f('linea-punteada', 'Línea punteada', '┄')]);
}

function menuCodigo(ancla) {
  abrirMenu(ancla, [
    { texto: 'Bloque de código con colores', icono: '⌨', fn: () => agregarEl(elementoNuevo('codigo'), { editar: false }) },
    { texto: 'Bloque HTML (código a mano)', icono: '‹/›', fn: () => agregarEl(elementoNuevo('html'), { codigo: true }) },
  ]);
}

function menuTabla(ancla) {
  const f = (filas, cols) => ({ texto: `${filas} filas × ${cols} columnas`, icono: '▦', fn: () => agregarEl(elementoNuevo(`tabla:${filas}x${cols}`, tema()), { editar: true }) });
  abrirMenu(ancla, [f(2, 2), f(3, 3), f(4, 3), f(5, 4), f(6, 5)]);
}

function menuImagen(ancla) {
  abrirMenu(ancla, [
    { texto: 'Subir desde mi equipo…', icono: '⇪', fn: () => elegirImagen(null) },
    { texto: 'Desde una dirección web…', icono: '🔗', fn: () => { reemplazoId = null; insertarImagenURL(); } },
  ]);
}

function compartir() {
  const base = location.origin + location.pathname;
  const fila = (etq, url) => {
    const input = h('input', { type: 'text', value: url, readonly: true, 'aria-label': etq });
    input.addEventListener('focus', () => input.select());
    return h('label', { class: 'campo' }, h('span', {}, etq),
      h('div', { class: 'enlace-fila' }, input, h('button', { class: 'btn', onclick: () => copiarTexto(url).then(() => aviso('Enlace copiado', 'ok')) }, 'Copiar')));
  };
  const cuerpo = [
    fila('Para editar', `${base}#presentaciones/${S.pid}`),
    fila('Para presentar (solo lectura)', `${base}#presentar/${S.pid}/1`),
    fila('Para ver la animación stop motion (solo lectura)', `${base}#animacion/${S.pid}`),
  ];
  if (S.store.modo === 'local') cuerpo.push(h('p', {}, 'Estás en modo local: estos enlaces solo funcionan en este navegador. Configura Firebase para compartir de verdad.'));
  else cuerpo.push(h('p', {}, 'Quien tenga el enlace y acceso a la página podrá editar, según las reglas de Firestore que hayas publicado.'));
  modal({ titulo: 'Compartir presentación', cuerpo, acciones: [{ texto: 'Listo', primario: true, fn: (c) => c(true) }], ancho: 520 });
}

/** Abre el editor del JSON de la presentación completa. */
function editarJson() {
  if (S.editando) finalizarEdicion();
  cerrarSesionAuto();
  vaciarPendientes();
  abrirEditorJson({ pid: S.pid, estado: () => ({ pres: S.pres || {}, slides: S.slides }), BORRAR: S.store.BORRAR, aplicar: aplicarPlanJson });
}

async function aplicarPlanJson(plan) {
  S.undo = []; S.redo = []; S.sel = null;
  actualizarBotonesUndo();
  if (plan.pres) {
    if (S.pres) {
      S.pres.titulo = plan.pres.titulo; S.pres.tema = plan.pres.tema;
      if (plan.pres.paleta) S.pres.paleta = plan.pres.paleta; else delete S.pres.paleta;
      if (plan.pres.anim) S.pres.anim = plan.pres.anim; else delete S.pres.anim;
    }
    await S.store.actualizarPresentacion(S.pid, { titulo: plan.pres.titulo, tema: plan.pres.tema, paleta: plan.pres.paleta || S.store.BORRAR, anim: plan.pres.anim || S.store.BORRAR });
  }
  for (const c of plan.crear) await S.store.crearDiapositiva(S.pid, { ...c.datos, orden: c.orden }, c.id);
  for (const u of plan.actualizar) { await S.store.actualizarDiapositiva(S.pid, u.id, u.parche); programarMiniatura(u.id); }
  for (const id of plan.eliminar) await S.store.eliminarDiapositiva(S.pid, id);
  panelClave = '';
  refrescarTrasCambio();
}

function menuExportar(ancla) {
  abrirMenu(ancla, [
    { texto: 'Editar el JSON de la presentación…', icono: '{ }', fn: editarJson },
    '-',
    { texto: 'Descargar como HTML (para presentar sin conexión)', icono: '⇩', fn: () => descargarHTML(S.pres, S.slides) },
    { texto: 'Copia de seguridad (.json)', icono: '⇩', fn: () => descargarJSON(S.pid).catch(() => aviso('No se pudo exportar.', 'error')) },
    { texto: 'Imprimir / guardar como PDF', icono: '🖶', fn: () => imprimir(S.slides) },
    '-',
    { texto: 'Animación stop motion: video MP4 / WebM…', icono: '🎬', fn: () => { vaciarPendientes(); SM.abrirExportar('video'); } },
    { texto: 'Animación stop motion: GIF animado…', icono: '🖼', fn: () => { vaciarPendientes(); SM.abrirExportar('gif'); } },
    { texto: 'Animación stop motion: HTML animado', icono: '⇩', fn: () => { vaciarPendientes(); SM.exportarHTML(); } },
    { texto: 'Esta diapositiva como imagen PNG', icono: '📷', fn: () => { vaciarPendientes(); SM.exportarPNG(); } },
  ], { alineado: 'der' });
}

// ═════════════════════════════════════════════════════════════════════════
//  Teclado y portapapeles
// ═════════════════════════════════════════════════════════════════════════

function empujarTeclado(dx, dy) {
  const n = nodoSel();
  if (!n) return;
  const id = n.dataset.eid;
  if (SM.activo()) {
    const u = SM.unidad(id);
    if (u.ids.length > 1) {
      const clave = u.ids.join(',');
      if (!nudge || nudge.clave !== clave) {
        if (nudge) { clearTimeout(nudge.t); const { id: nid, antes: a, ids: nids } = nudge; nudge = null; if (nids) cometerVarios(nids, a); else terminarGesto(nid, a); }
        const antes = {};
        for (const x of u.ids) antes[x] = copiaEl(x);
        nudge = { id, ids: u.ids, clave, antes };
        if (u.tipo === 'auto') SM.agruparNodos(u.ids);
      }
      for (const x of u.ids) { const m = nodoPorId(x); if (!m) continue; const c = leerCaja(m); m.style.left = r1(c.x + dx) + 'px'; m.style.top = r1(c.y + dy) + 'px'; }
      actualizarOverlay();
      clearTimeout(nudge.t);
      nudge.t = setTimeout(() => { const nn = nudge; nudge = null; if (nn) { cometerVarios(nn.ids, nn.antes); refrescarTrasCambio(); } }, 350);
      return;
    }
  }
  if (nudge && nudge.ids) { clearTimeout(nudge.t); const nn = nudge; nudge = null; cometerVarios(nn.ids, nn.antes); }
  if (!nudge || nudge.id !== id) nudge = { id, antes: copiaEl(id) };
  const c = leerCaja(n);
  n.style.left = r1(c.x + dx) + 'px';
  n.style.top = r1(c.y + dy) + 'px';
  actualizarOverlay();
  clearTimeout(nudge.t);
  nudge.t = setTimeout(() => { const a = nudge && nudge.antes; nudge = null; terminarGesto(id, a); refrescarTrasCambio(); }, 350);
}

function alTeclear(e) {
  if (!enEditor || hayModal()) return;
  const escribiendo = escribiendoEn(e.target);
  const mod = e.ctrlKey || e.metaKey;
  if (mod) {
    if (escribiendo) return;
    const k = e.key.toLowerCase();
    if (k === 'z') { e.preventDefault(); if (e.shiftKey) rehacer(); else deshacer(); }
    else if (k === 'y') { e.preventDefault(); rehacer(); }
    else if (k === 'd') { e.preventDefault(); duplicarSel(); }
    else if (k === 'c' && S.sel) { copiarSel(); e.preventDefault(); }
    else if (k === 'x' && S.sel) { copiarSel(); eliminarSel(); e.preventDefault(); }
    else if (e.key === ']') { e.preventDefault(); ordenCapas(e.shiftKey ? 'frente' : 'adelante'); }
    else if (e.key === '[') { e.preventDefault(); ordenCapas(e.shiftKey ? 'fondo' : 'atras'); }
    return;
  }
  if (escribiendo) return;
  if (SM.activo() && !e.altKey && SM.teclas(e)) { e.preventDefault(); return; }
  const paso = e.shiftKey ? 10 : 1;
  switch (e.key) {
    case 'Delete': case 'Backspace': if (S.sel) { e.preventDefault(); eliminarSel(); } break;
    case 'Escape': if (S.sel) seleccionar(null); break;
    case 'ArrowLeft': if (S.sel) { e.preventDefault(); empujarTeclado(-paso, 0); } break;
    case 'ArrowRight': if (S.sel) { e.preventDefault(); empujarTeclado(paso, 0); } break;
    case 'ArrowUp': if (S.sel) { e.preventDefault(); empujarTeclado(0, -paso); } break;
    case 'ArrowDown': if (S.sel) { e.preventDefault(); empujarTeclado(0, paso); } break;
    case 'PageUp': e.preventDefault(); irRelativo(-1); break;
    case 'PageDown': e.preventDefault(); irRelativo(1); break;
    case 'Enter': if (S.sel) { const n = nodoSel(); if (n && n.dataset.t === 'formula') { e.preventDefault(); editarFormula(); } else if (n && n.dataset.t === 'codigo') { e.preventDefault(); editarCodigoBloque(); } else if (n && n.dataset.t !== 'img' && n.dataset.t !== 'html') { e.preventDefault(); iniciarEdicion(n, false); } } break;
    default:
  }
}

async function alPegar(e) {
  if (!enEditor || hayModal() || escribiendoEn(e.target)) return;
  const archivos = Array.from((e.clipboardData && e.clipboardData.files) || []).filter((f) => f.type.startsWith('image/'));
  if (archivos.length) { e.preventDefault(); reemplazoId = null; await insertarImagenArchivo(archivos[0]); return; }
  let hayEl = !!S.portapapeles;
  if (!hayEl) { try { hayEl = !!localStorage.getItem('pres.portapapeles'); } catch { /* ignorar */ } }
  const txt = e.clipboardData && e.clipboardData.getData('text/plain');
  if (txt && txt.trim() && !hayEl) {
    e.preventDefault();
    agregarEl(htmlTexto(120, 300, 760, esc(txt.trim()).replace(/\n/g, '<br>'), { size: 28, color: tema().fg }));
    return;
  }
  if (hayEl) { e.preventDefault(); pegarEl(); }
}

// ═════════════════════════════════════════════════════════════════════════
//  Cableado de eventos (una sola vez)
// ═════════════════════════════════════════════════════════════════════════

function prepararUnaVez() {
  if (cableado) return;
  cableado = true;

  SM = crearStopMotion({
    E: { dock: $('#sm-dock'), cebolla: $('#cebolla'), vista: $('#sm-vista'), cajaGrupo: $('#sm-caja-grupo'), boton: $('#btn-stop') },
    pres: () => S.pres, slides: () => S.slides, sid: () => S.sid, selId: () => S.sel,
    slideActual, slidePorId, nodoPorId, copiaEl,
    nodos: () => Array.from(E.stage.children).filter((c) => c.dataset && c.dataset.eid && c.dataset.t !== 'estilo'),
    irA: (sid) => { if (sid === S.sid) { pintarMiniaturas(); SM.pintarTodo(); } else irADiapositiva(sid); },
    duplicar: duplicarDiap,
    eliminar: eliminarDiap,
    crearVarias: (datos) => crearVarias(datos),
    agregarVarios,
    cometer: (ids, antes) => { cometerVarios(ids, antes); refrescarTrasCambio(); },
    seleccionar,
    guardarExp: (sid, exp) => {
      const sl = slidePorId(sid);
      if (!sl) return;
      sl.exp = exp;
      S.store.actualizarDiapositiva(S.pid, sid, { exp });
      if (sid === S.sid && !S.sel) { panelClave = ''; actualizarPanel(); }
    },
    guardarAnim: (anim) => {
      if (S.pres) S.pres.anim = anim;
      S.store.actualizarPresentacion(S.pid, { anim });
    },
    prepararReproduccion: () => { if (S.editando) finalizarEdicion(); vaciarPendientes(); seleccionar(null); },
    refrescarPanel: () => { panelClave = ''; actualizarPanel(); },
    actualizarOverlay: () => actualizarOverlay(),
    ajustarEscala: () => ajustarEscala(),
  });
  $('#btn-stop').addEventListener('click', () => { if (S.editando) finalizarEdicion(); SM.alternar(); });

  E.stage.addEventListener('pointerdown', alPresionarLienzo);
  E.stage.addEventListener('dblclick', alDobleClic);
  E.stage.addEventListener('dragstart', (e) => e.preventDefault());
  E.stage.addEventListener('click', (e) => { if (e.target.closest && e.target.closest('a')) e.preventDefault(); });
  E.selbox.addEventListener('pointerdown', alPresionarManija);

  document.addEventListener('keydown', alTeclear);
  document.addEventListener('paste', alPegar);
  addEventListener('pagehide', () => { if (enEditor && S.pid) { vaciarPendientes(); S.store.salirPresencia(S.pid); } });
  addEventListener('beforeunload', (e) => { if (enEditor && S.store.modo === 'firebase' && S.estadoPendiente) { e.preventDefault(); e.returnValue = ''; } });

  if (typeof ResizeObserver !== 'undefined') new ResizeObserver(() => { if (enEditor) { ajustarEscala(); actualizarOverlay(); } }).observe(E.lienzo);
  addEventListener('resize', () => { if (enEditor) ajustarEscala(); });

  $('#btn-volver').addEventListener('click', () => { location.hash = '#presentaciones'; });
  $('#btn-deshacer').addEventListener('click', deshacer);
  $('#btn-rehacer').addEventListener('click', rehacer);
  $('#btn-compartir').addEventListener('click', compartir);
  $('#btn-json').addEventListener('click', editarJson);
  $('#btn-exportar').addEventListener('click', (e) => menuExportar(e.currentTarget));
  $('#btn-presentar').addEventListener('click', () => {
    SM.detener();
    vaciarPendientes();
    const i = Math.max(0, S.slides.findIndex((s) => s.id === S.sid));
    location.hash = `#presentar/${S.pid}/${i + 1}`;
  });
  $('#btn-panel').addEventListener('click', () => E.panelDer.classList.toggle('abierto'));
  $('#btn-nueva-diap').addEventListener('click', (e) => {
    abrirMenu(e.currentTarget, [
      ...LAYOUTS.map((l) => ({ texto: l.nombre, icono: '▫', fn: () => nuevaDiapositiva(l.id) })),
      { texto: 'Escena de papel recortado (stop motion)', icono: '🎞', fn: () => crearVarias([diapositivaEscena()]) },
      '-',
      { texto: 'Importar guion o HTML…', icono: '⇪', fn: () => abrirImportador({ tema, alCrear: crearVarias }) },
      { texto: 'Crear con una IA (copiar prompt)…', icono: '✦', fn: () => abrirPromptIA({ tema }) },
    ]);
  });
  $('#ins-texto').addEventListener('click', (e) => menuTexto(e.currentTarget));
  $('#ins-forma').addEventListener('click', (e) => menuFormas(e.currentTarget));
  $('#ins-imagen').addEventListener('click', (e) => menuImagen(e.currentTarget));
  $('#ins-html').addEventListener('click', (e) => menuCodigo(e.currentTarget));
  $('#ins-tabla').addEventListener('click', (e) => menuTabla(e.currentTarget));
  $('#ins-formula').addEventListener('click', () => agregarEl(elementoNuevo('formula', tema()), { formula: true }));
  E.zoom.addEventListener('change', () => { S.zoom = E.zoom.value; ajustarEscala(); actualizarOverlay(); });
  E.inputImagen.addEventListener('change', async () => {
    const f = E.inputImagen.files && E.inputImagen.files[0];
    E.inputImagen.value = '';
    if (f) await insertarImagenArchivo(f); else reemplazoId = null;
  });

  E.titulo.addEventListener('change', () => {
    const t = E.titulo.value.trim();
    if (!t) { E.titulo.value = (S.pres && S.pres.titulo) || ''; return; }
    if (S.pres) S.pres.titulo = t;
    S.store.actualizarPresentacion(S.pid, { titulo: t });
  });
  E.titulo.addEventListener('keydown', (e) => { if (e.key === 'Enter') E.titulo.blur(); });

  $$('.tab', E.panelDer).forEach((b) => b.addEventListener('click', () => cambiarTab(b.dataset.tab)));

  barraTexto = crearBarraTexto({
    nodo: () => (S.editando ? nodoPorId(S.editando) : null),
    selbox: E.selbox, lienzo: E.lienzo,
    alCambiar: () => actualizarOverlay(),
  });
  document.addEventListener('selectionchange', rastrearCelda);

  // Editor de código (inspirado en Overleaf)
  try { Object.assign(ajustesCE, JSON.parse(localStorage.getItem('pres.ce.v1') || '{}')); } catch { /* ignorar */ }
  const guardarCE = () => { try { localStorage.setItem('pres.ce.v1', JSON.stringify(ajustesCE)); } catch { /* ignorar */ } };
  const opcionesCE = {
    tam: ajustesCE.tam, ajuste: ajustesCE.ajuste,
    alCambiar: alCambiarCodigo,
    alAplicar: () => aplicarCodigo(),
    alCursor: alCursorCodigo,
    alPerderFoco: () => { cerrarSesionAuto(); if (enEditor) sincronizarCodigo(); },
  };
  try {
    CE = crearEditorCodigo(E.codigoEd, opcionesCE);
  } catch (err) {
    console.error('No se pudo iniciar el editor de código avanzado', err);
    E.codigoEd.replaceChildren();
    CE = crearEditorPlano(E.codigoEd, opcionesCE);
    aviso('El editor de código avanzado no pudo iniciarse; se usa uno básico. (' + (err && err.message ? err.message : err) + ')', 'error', 10000);
  }
  E.autoAplicar.checked = !!ajustesCE.auto;
  const pintarAjuste = () => { $('#btn-ajuste').setAttribute('aria-pressed', String(CE.getAjuste())); };
  pintarAjuste();

  iniciarPaneles(() => { CE.refrescar(); ajustarEscala(); actualizarOverlay(); });
  $('#btn-expandir').addEventListener('click', () => {
    const on = alternarModoCodigo();
    if (on) cambiarTab('codigo');
    CE.refrescar(); ajustarEscala(); actualizarOverlay();
    if (on) CE.enfocar();
  });
  $('#btn-fuente-mas').addEventListener('click', () => { ajustesCE.tam = CE.setTam(CE.getTam() + 1); guardarCE(); });
  $('#btn-fuente-menos').addEventListener('click', () => { ajustesCE.tam = CE.setTam(CE.getTam() - 1); guardarCE(); });
  $('#btn-ajuste').addEventListener('click', () => { ajustesCE.ajuste = CE.setAjuste(!CE.getAjuste()); pintarAjuste(); guardarCE(); });
  $('#btn-buscar').addEventListener('click', () => CE.abrirBuscar(false));
  E.autoAplicar.addEventListener('change', () => {
    ajustesCE.auto = E.autoAplicar.checked; guardarCE();
    if (E.autoAplicar.checked) { if (codigoSucio) alCambiarCodigo(); }
    else { clearTimeout(timers.auto); cerrarSesionAuto(); if (codigoSucio) estadoCodigo('Cambios sin aplicar · Ctrl+Enter para aplicar'); }
  });

  E.alcance.addEventListener('change', () => { cerrarSesionAuto(); codigoSucio = false; sincronizarCodigo(true); });
  $('#btn-aplicar').addEventListener('click', () => aplicarCodigo());
  $('#btn-recargar').addEventListener('click', () => { clearTimeout(timers.auto); cerrarSesionAuto(); codigoSucio = false; sincronizarCodigo(true); estadoCodigo('Código recargado.'); });

  E.notas.addEventListener('input', () => { clearTimeout(timers.notas); timers.notas = setTimeout(guardarNotas, 700); });
  E.notas.addEventListener('blur', guardarNotas);
}
