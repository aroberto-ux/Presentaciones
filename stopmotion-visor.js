// Visor de la animación a pantalla completa (desde el editor o con el enlace #animacion/<id>).
// También guarda el audio elegido durante la sesión (no se sube a la base: solo sirve para
// ensayar la sincronía y para incluirlo al exportar el video).

import { h, aviso } from './ui.js?v=2026.11.29-f';
import { pintarDiapositiva, expDe } from './slides.js?v=2026.11.29-f';
import { motorAnimacion, formatoTiempo } from './stopmotion-nucleo.js?v=2026.11.29-f';

// ── Audio de la sesión ──────────────────────────────────────────────────

export const audioSesion = { archivo: null, url: '', nombre: '', duracion: 0 };
const oyentesAudio = new Set();
export function alCambiarAudio(fn) { oyentesAudio.add(fn); return () => oyentesAudio.delete(fn); }

/** Abre el selector de archivos y deja el audio listo para el visor y la exportación. */
export function elegirAudio() {
  return new Promise((res) => {
    const input = h('input', { type: 'file', accept: 'audio/*', hidden: true });
    input.addEventListener('change', () => {
      const f = input.files && input.files[0];
      input.remove();
      if (!f) { res(false); return; }
      if (audioSesion.url) URL.revokeObjectURL(audioSesion.url);
      audioSesion.archivo = f; audioSesion.url = URL.createObjectURL(f); audioSesion.nombre = f.name;
      const a = new Audio();
      a.preload = 'metadata';
      a.onloadedmetadata = () => { audioSesion.duracion = a.duration || 0; oyentesAudio.forEach((fn) => fn()); };
      a.onerror = () => { aviso('No se pudo leer ese audio.', 'error'); quitarAudio(); };
      a.src = audioSesion.url;
      oyentesAudio.forEach((fn) => fn());
      res(true);
    });
    document.body.append(input);
    input.click();
  });
}

export function quitarAudio() {
  if (audioSesion.url) URL.revokeObjectURL(audioSesion.url);
  Object.assign(audioSesion, { archivo: null, url: '', nombre: '', duracion: 0 });
  oyentesAudio.forEach((fn) => fn());
}

// ── Construcción de los cuadros ─────────────────────────────────────────

/** Pinta un .diap por fotograma dentro de `cont` y devuelve la lista. */
export function pintarCuadros(cont, slides) {
  cont.replaceChildren();
  return slides.map((s) => {
    const d = h('div', { class: 'diap sm-cuadro-diap' });
    pintarDiapositiva(d, s);
    cont.append(d);
    return d;
  });
}

// ── Visor ───────────────────────────────────────────────────────────────

let abierto = null;

/**
 * @param {object} o
 * @param {string} o.titulo
 * @param {object[]} o.slides
 * @param {object} o.anim       { fps, exp, bucle, vib }
 * @param {number} [o.desde]    índice inicial
 * @param {boolean} [o.auto]    empezar reproduciendo
 * @param {Function} [o.alCerrar] (indice)
 */
export function abrirVisor(o) {
  if (abierto) abierto.cerrar();
  let anim = { ...o.anim };
  let slides = o.slides;
  const escenario = h('div', { class: 'smv-escenario' });
  const lienzo = h('div', { class: 'smv-lienzo' }, escenario);
  const btnPlay = h('button', { class: 'btn-icono claro', 'aria-label': 'Reproducir', title: 'Reproducir / pausa (Espacio)' }, '▶');
  const rango = h('input', { type: 'range', min: 0, max: 0, step: 1, value: 0, 'aria-label': 'Posición en la animación', class: 'smv-rango' });
  const tiempo = h('span', { class: 'smv-tiempo' });
  const btnBucle = h('button', { class: 'btn-icono claro', title: 'Repetir en bucle', 'aria-label': 'Repetir en bucle' }, '🔁');
  const btnAudio = h('button', { class: 'btn-icono claro', title: 'Escuchar un audio a la vez (no se guarda)', 'aria-label': 'Audio' }, '♪');
  const btnFull = h('button', { class: 'btn-icono claro', title: 'Pantalla completa (F)', 'aria-label': 'Pantalla completa' }, '⛶');
  const btnCerrar = h('button', { class: 'btn-icono claro', title: 'Cerrar (Esc)', 'aria-label': 'Cerrar' }, '✕');
  const ctl = h('div', { class: 'smv-ctl' },
    h('button', { class: 'btn-icono claro', title: 'Fotograma anterior (,)', 'aria-label': 'Anterior', onclick: () => paso(-1) }, '‹'),
    btnPlay,
    h('button', { class: 'btn-icono claro', title: 'Fotograma siguiente (.)', 'aria-label': 'Siguiente', onclick: () => paso(1) }, '›'),
    rango, tiempo, btnBucle, btnAudio, btnFull, btnCerrar);
  const titulo = h('div', { class: 'smv-titulo' }, o.titulo || '');
  const raiz = h('div', { class: 'smv', role: 'dialog', 'aria-label': 'Reproducir animación' }, lienzo, titulo, ctl);
  document.body.append(raiz);
  document.body.classList.add('con-visor');

  let audio = null;
  const montarAudio = () => {
    if (audio) { audio.pause(); audio = null; }
    if (audioSesion.url) { audio = new Audio(audioSesion.url); audio.preload = 'auto'; }
    btnAudio.classList.toggle('activo', !!audio);
    btnAudio.title = audio ? `Audio: ${audioSesion.nombre} (clic para quitar)` : 'Escuchar un audio a la vez (no se guarda)';
  };

  let motor = null;
  function construir(indice = 0, seguir = false) {
    if (motor) motor.destruir();
    const cuadros = pintarCuadros(escenario, slides);
    motor = motorAnimacion({
      cuadros, exps: slides.map((s) => expDe(s, anim)), fps: anim.fps, bucle: anim.bucle, vib: anim.vib, labios: anim.labios || '', audio,
      alTick: (i, t, total) => {
        rango.max = String(Math.max(0, total - 1));
        rango.value = String(t);
        tiempo.textContent = `${i + 1}/${slides.length} · ${formatoTiempo(t / anim.fps)} / ${formatoTiempo(total / anim.fps)}`;
      },
      alTerminar: pintarBotones,
    });
    if (slides.length) motor.ir(Math.min(indice, slides.length - 1));
    if (seguir) motor.play();
    pintarBotones();
  }
  function pintarBotones() {
    btnPlay.textContent = motor && motor.jugando ? '⏸' : '▶';
    btnBucle.classList.toggle('activo', !!anim.bucle);
  }
  function paso(d) { if (!motor) return; motor.pausa(); motor.ir(motor.indice + d); pintarBotones(); }
  function escalar() {
    const r = lienzo.getBoundingClientRect();
    const s = Math.min(r.width / 1280, r.height / 720);
    escenario.style.transform = `scale(${s})`;
  }

  btnPlay.addEventListener('click', () => { motor.alternar(); pintarBotones(); });
  rango.addEventListener('input', () => { motor.irTick(Number(rango.value)); pintarBotones(); });
  btnBucle.addEventListener('click', () => { anim = { ...anim, bucle: !anim.bucle }; motor.config({ bucle: anim.bucle }); pintarBotones(); });
  btnAudio.addEventListener('click', async () => {
    if (audio) { quitarAudio(); } else { await elegirAudio(); }
  });
  const desAudio = alCambiarAudio(() => { const i = motor ? motor.indice : 0; montarAudio(); construir(i, false); });
  btnFull.addEventListener('click', pantallaCompleta);
  btnCerrar.addEventListener('click', () => cerrar());
  lienzo.addEventListener('click', () => { motor.alternar(); pintarBotones(); });

  function pantallaCompleta() {
    if (document.fullscreenElement) document.exitFullscreen().catch(() => {});
    else if (raiz.requestFullscreen) raiz.requestFullscreen().catch(() => {});
  }

  let quieto = null;
  const despertar = () => { raiz.classList.remove('quieto'); clearTimeout(quieto); quieto = setTimeout(() => raiz.classList.add('quieto'), 2500); };
  raiz.addEventListener('pointermove', despertar);

  function teclas(e) {
    if (e.target && e.target.closest && e.target.closest('input[type="text"],textarea')) return;
    const k = e.key;
    if (k === ' ' || k === 'k' || k === 'K') { e.preventDefault(); motor.alternar(); pintarBotones(); }
    else if (k === ',' || k === 'ArrowLeft') { e.preventDefault(); paso(-1); }
    else if (k === '.' || k === 'ArrowRight') { e.preventDefault(); paso(1); }
    else if (k === 'Home') { e.preventDefault(); motor.ir(0); }
    else if (k === 'End') { e.preventDefault(); motor.ir(slides.length - 1); }
    else if (k === 'f' || k === 'F') pantallaCompleta();
    else if (k === 'l' || k === 'L') btnBucle.click();
    else if (k === 'Escape' && !document.fullscreenElement) { e.preventDefault(); cerrar(); }
    else return;
    e.stopPropagation();
    despertar();
  }
  document.addEventListener('keydown', teclas, true);
  const ro = new ResizeObserver(escalar);
  ro.observe(lienzo);

  let cerrado = false;
  function cerrar() {
    if (cerrado) return;
    cerrado = true;
    const i = motor ? motor.indice : 0;
    if (motor) motor.destruir();
    if (audio) audio.pause();
    desAudio();
    ro.disconnect();
    document.removeEventListener('keydown', teclas, true);
    if (document.fullscreenElement) document.exitFullscreen().catch(() => {});
    raiz.remove();
    document.body.classList.remove('con-visor');
    clearTimeout(quieto);
    abierto = null;
    if (o.alCerrar) o.alCerrar(i);
  }

  montarAudio();
  construir(o.desde || 0, !!o.auto);
  escalar();
  despertar();

  abierto = {
    cerrar,
    /** Se llama cuando cambian los datos (otra persona edita): conserva la posición. */
    actualizar(nuevas, nuevoAnim) {
      const seguir = motor && motor.jugando;
      const i = motor ? motor.indice : 0;
      slides = nuevas; if (nuevoAnim) anim = { ...nuevoAnim, bucle: anim.bucle };
      titulo.textContent = o.titulo || '';
      construir(Math.max(0, i), seguir);
    },
    setTitulo(t) { o.titulo = t; titulo.textContent = t || ''; },
  };
  return abierto;
}

export const visorAbierto = () => abierto;
