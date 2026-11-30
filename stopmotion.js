// Apartado «Stop motion» del editor: línea de tiempo de fotogramas, papel cebolla, reproducción en el
// lienzo, duración (exposición) de cada fotograma, intermedios, personajes recortados y grupos de piezas.
//
// El editor le pasa una `api` con lo que necesita (leer diapositivas, crear, aplicar cambios…); este
// módulo no toca la base de datos directamente.

import { h, aviso, modal, confirmar, abrirMenu } from './ui.js?v=2026.11.29-f';
import { pintarDiapositiva, leerCaja, ANCHO, ALTO, animDe, expDe, expSegura, FPS_VALIDOS, EXP_MAX } from './slides.js?v=2026.11.29-f';
import {
  motorAnimacion, formatoTiempo, diferenciaCebolla, intermedios, transformarPiezas, unidadDe,
  piezasPersonaje, COLORES_PERSONAJE, nombreGrupoNuevo,
} from './stopmotion-nucleo.js?v=2026.11.29-f';
import { abrirVisor, pintarCuadros, audioSesion, elegirAudio, quitarAudio, alCambiarAudio } from './stopmotion-visor.js?v=2026.11.29-f';
import { labiosDesdeAudio } from './stopmotion-nucleo.js?v=2026.11.29-f';
import { abrirExportarAnimacion, descargarFotogramaPNG, descargarHTMLAnimado } from './stopmotion-exportar.js?v=2026.11.29-f';

const CLAVE = 'pres.sm.v1';
const VIB_UI = [[0, 'Sin vibración'], [1, 'Vibración suave'], [2, 'Vibración media'], [3, 'Vibración fuerte']];

const prefsDef = () => ({
  abiertoEn: {},          // pid → true/false
  cebolla: true, ant: 1, sig: 0, opac: 0.4, color: true, soloCambios: true,
  arrastre: 'unidad',     // 'unidad' (grupo o piezas que se tocan) | 'pieza'
  paso: 5,
});

export function crearStopMotion(api) {
  let prefs = prefsDef();
  try { Object.assign(prefs, JSON.parse(localStorage.getItem(CLAVE) || '{}')); } catch { /* ignorar */ }
  const guardarPrefs = () => { try { localStorage.setItem(CLAVE, JSON.stringify(prefs)); } catch { /* ignorar */ } };

  let activo = false;
  let pid = null;
  let construido = false;
  const D = {}; // nodos del dock
  const tira = new Map(); // sid → { nodo, firma }
  let reproduccion = null; // { motor, desde, indiceEditor }
  let cacheUnidad = { clave: '', u: null };
  let versionCuadro = 0;
  let timers = {};

  const anim = () => animDe(api.pres());
  const indiceActual = () => api.slides().findIndex((s) => s.id === api.sid());

  // ═══════════════════════════════════════════════════════════════════════
  //  Construcción del dock (una vez)
  // ═══════════════════════════════════════════════════════════════════════

  function boton(texto, titulo, fn, clase = '') {
    return h('button', { type: 'button', class: ('btn ' + clase).trim(), title: titulo, 'aria-label': titulo, onclick: fn }, texto);
  }

  function construir() {
    if (construido) return;
    construido = true;
    const dock = api.E.dock;

    D.play = boton('▶', 'Reproducir en el lienzo (Espacio)', () => alternarReproduccion(), 'sm-play');
    D.contador = h('span', { class: 'sm-contador', 'aria-live': 'off' });
    D.expInput = h('input', { type: 'number', min: 1, max: EXP_MAX, step: 1, class: 'sm-exp', 'aria-label': 'Cuadros que dura este fotograma' });
    D.expInput.addEventListener('change', () => fijarExp(api.sid(), Number(D.expInput.value)));
    D.expSeg = h('span', { class: 'sm-seg' });
    D.cebolla = boton('🧅 Cebolla', 'Papel cebolla: ver el fotograma anterior encima (O)', () => { prefs.cebolla = !prefs.cebolla; guardarPrefs(); pintarCebolla(); pintarBarra(); });
    D.fps = h('select', { 'aria-label': 'Cuadros por segundo', title: 'Cuadros por segundo' }, FPS_VALIDOS.map((f) => h('option', { value: f }, `${f} fps`)));
    D.fps.addEventListener('change', () => guardarAnim({ fps: Number(D.fps.value) }));
    D.vib = h('select', { 'aria-label': 'Vibración de recorte', title: 'Vibración de papel recortado: los personajes tiemblan un poco en cada cuadro, como si se hubieran movido a mano' }, VIB_UI.map(([v, t]) => h('option', { value: v }, t)));
    D.vib.addEventListener('change', () => guardarAnim({ vib: Number(D.vib.value) }));
    D.bucle = boton('🔁', 'Repetir en bucle al reproducir', () => guardarAnim({ bucle: !anim().bucle }));
    D.audio = boton('♪', 'Audio para ensayar la sincronía y exportar (no se guarda)', () => (audioSesion.url ? quitarAudio() : elegirAudio()));
    D.bocas = boton('👄', 'Bocas según el audio: los personajes que hablan abren y cierran la boca con la voz', () => dialogoBocas());

    const barra = h('div', { class: 'sm-barra', role: 'toolbar', 'aria-label': 'Stop motion' },
      h('div', { class: 'sm-grupo' },
        boton('⏮', 'Primer fotograma (Inicio)', () => irIndice(0)),
        boton('‹', 'Fotograma anterior (,)', () => irRel(-1)),
        D.play,
        boton('›', 'Fotograma siguiente (.)', () => irRel(1)),
        boton('⏭', 'Último fotograma (Fin)', () => irIndice(api.slides().length - 1))),
      D.contador,
      h('div', { class: 'sm-grupo' },
        boton('＋ Fotograma', 'Copiar este fotograma como el siguiente para mover un poco las piezas (tecla +)', () => nuevoFotograma(), 'primario-suave'),
        boton('Intermedios…', 'Crear fotogramas intermedios entre este y el siguiente', () => dialogoIntermedios()),
        boton('🗑', 'Eliminar este fotograma', () => api.eliminar(api.sid()))),
      h('label', { class: 'sm-dura', title: 'Cuántos cuadros se mantiene este fotograma (exposición)' }, 'Dura',
        boton('−', 'Un cuadro menos', () => fijarExp(api.sid(), expDe(api.slideActual(), anim()) - 1)),
        D.expInput,
        boton('+', 'Un cuadro más', () => fijarExp(api.sid(), expDe(api.slideActual(), anim()) + 1)),
        D.expSeg),
      h('div', { class: 'sm-grupo' }, D.cebolla, D.fps, D.vib, D.bucle, D.audio, D.bocas,
        boton('⚙', 'Más ajustes de la animación', () => dialogoAjustes())),
      h('div', { class: 'sm-grupo' },
        boton('🧍 Personaje ▾', 'Insertar un personaje de papel recortado', (e) => menuPersonaje(e.currentTarget)),
        boton('⛶ Ver', 'Ver la animación a pantalla completa', () => verGrande()),
        boton('🎬 Exportar ▾', 'Exportar video, GIF, PNG o HTML animado', (e) => menuExportar(e.currentTarget), 'primario')));
    D.tira = h('div', { class: 'sm-tira', role: 'listbox', 'aria-label': 'Fotogramas' });
    D.tira.addEventListener('wheel', (e) => { if (Math.abs(e.deltaY) > Math.abs(e.deltaX)) { D.tira.scrollLeft += e.deltaY; e.preventDefault(); } }, { passive: false });
    dock.replaceChildren(barra, D.tira);

    api.E.vista.addEventListener('pointerdown', (e) => { e.preventDefault(); e.stopPropagation(); detenerReproduccion(true); });
    alCambiarAudio(() => pintarBarra());
  }

  // ═══════════════════════════════════════════════════════════════════════
  //  Activar / desactivar
  // ═══════════════════════════════════════════════════════════════════════

  function entrar(id) {
    pid = id;
    tira.clear();
    if (D.tira) D.tira.replaceChildren();
    const guardado = prefs.abiertoEn[id];
    activo = false;
    if (guardado) mostrar(true, false);
    else ocultarDock();
  }

  function salir() {
    detenerReproduccion(false);
    ocultarDock();
    pid = null;
  }

  function ocultarDock() {
    activo = false;
    api.E.dock.hidden = true;
    api.E.cebolla.replaceChildren();
    api.E.cajaGrupo.hidden = true;
    document.body.classList.remove('modo-stop');
    if (api.E.boton) api.E.boton.classList.remove('activo');
  }

  function mostrar(on, recordar = true) {
    if (on === activo) return;
    if (on) {
      construir();
      activo = true;
      api.E.dock.hidden = false;
      document.body.classList.add('modo-stop');
      if (api.E.boton) api.E.boton.classList.add('activo');
      pintarTodo();
    } else {
      detenerReproduccion(false);
      ocultarDock();
    }
    if (recordar && pid) { prefs.abiertoEn[pid] = on; guardarPrefs(); }
    api.refrescarPanel();
    requestAnimationFrame(() => { api.ajustarEscala(); api.actualizarOverlay(); });
  }

  /** Al cargar la presentación: si es una animación (o parece una), el apartado se abre solo. */
  function alCargarPres(p) {
    if (!pid || activo || prefs.abiertoEn[pid] === false) return;
    const pareceAnim = !!(p && p.anim) || (api.slides().length > 2 && api.slides().filter((s) => /fotograma/i.test(s.notas || '')).length >= api.slides().length / 2);
    if (pareceAnim) mostrar(true, false);
  }

  // ═══════════════════════════════════════════════════════════════════════
  //  Pintado
  // ═══════════════════════════════════════════════════════════════════════

  function pintarTodo() {
    if (!activo) return;
    versionCuadro++; // los datos pudieron cambiar (otra persona, deshacer…): se recalculan los grupos
    pintarTira();
    pintarBarra();
    pintarCebolla();
  }

  function pintarBarra() {
    if (!activo || !D.play) return;
    const a = anim();
    const slides = api.slides();
    const i = indiceActual();
    const sl = api.slideActual();
    const e = expDe(sl, a);
    const antes = slides.slice(0, Math.max(0, i)).reduce((t, s) => t + expDe(s, a), 0);
    const total = slides.reduce((t, s) => t + expDe(s, a), 0);
    if (!reproduccion) D.contador.textContent = slides.length ? `Fotograma ${i + 1} / ${slides.length} · ${formatoTiempo(antes / a.fps)} / ${formatoTiempo(total / a.fps)}` : '';
    if (document.activeElement !== D.expInput) D.expInput.value = String(e);
    D.expSeg.textContent = `cuadros · ${(e / a.fps).toLocaleString('es', { maximumFractionDigits: 2 })} s`;
    D.fps.value = String(a.fps);
    D.vib.value = String(a.vib);
    D.bucle.classList.toggle('activo', a.bucle);
    D.cebolla.classList.toggle('activo', prefs.cebolla);
    D.audio.classList.toggle('activo', !!audioSesion.url);
    D.audio.title = audioSesion.url ? `Audio: ${audioSesion.nombre} · clic para quitarlo` : 'Audio para ensayar la sincronía y exportar (no se guarda)';
    D.play.textContent = reproduccion ? '⏸' : '▶';
  }

  const firma = (s) => (s.bg || '') + '|' + JSON.stringify(s.el || {});

  function pintarTira() {
    if (!activo) return;
    const a = anim();
    const slides = api.slides();
    const vivos = new Set();
    slides.forEach((s, i) => {
      vivos.add(s.id);
      let t = tira.get(s.id);
      if (!t) {
        const diap = h('div', { class: 'diap' });
        const nodo = h('button', { type: 'button', class: 'sm-item', role: 'option', title: '' },
          h('span', { class: 'sm-mini' }, diap), h('span', { class: 'sm-num' }), h('span', { class: 'sm-expbadge' }));
        nodo.addEventListener('click', () => { if (reproduccion) detenerReproduccion(false); api.irA(s.id); });
        nodo.addEventListener('dblclick', () => { api.irA(s.id); iniciarReproduccion(); });
        t = { nodo, diap, firma: '' };
        tira.set(s.id, t);
      }
      if (D.tira.children[i] !== t.nodo) D.tira.insertBefore(t.nodo, D.tira.children[i] || null);
      const f = firma(s);
      if (t.firma !== f) { t.firma = f; pintarDiapositiva(t.diap, s); }
      const e = expDe(s, a);
      t.nodo.querySelector('.sm-num').textContent = String(i + 1);
      t.nodo.querySelector('.sm-expbadge').textContent = `×${e}`;
      t.nodo.style.setProperty('--ancho', `${Math.min(220, 84 + (e - 1) * 6)}px`);
      t.nodo.title = `${s.notas ? s.notas.split('\n')[0].slice(0, 80) + ' · ' : ''}${e} cuadro${e === 1 ? '' : 's'} (${(e / a.fps).toFixed(2)} s)`;
      const act = s.id === api.sid();
      t.nodo.classList.toggle('act', act);
      t.nodo.setAttribute('aria-selected', String(act));
    });
    for (const [id, t] of tira) if (!vivos.has(id)) { t.nodo.remove(); tira.delete(id); }
    marcarCebollaEnTira();
    const act = tira.get(api.sid());
    if (act && !reproduccion) act.nodo.scrollIntoView({ block: 'nearest', inline: 'nearest' });
  }

  function marcarCebollaEnTira() {
    const slides = api.slides();
    const i = indiceActual();
    slides.forEach((s, k) => {
      const t = tira.get(s.id);
      if (!t) return;
      const d = k - i;
      t.nodo.classList.toggle('ceb-ant', prefs.cebolla && d < 0 && -d <= prefs.ant);
      t.nodo.classList.toggle('ceb-sig', prefs.cebolla && d > 0 && d <= prefs.sig);
    });
  }

  /** Repinta la miniatura de la tira y el papel cebolla tras un cambio en una diapositiva. */
  function programarCuadro(sid) {
    if (!activo) return;
    versionCuadro++;
    clearTimeout(timers.tira);
    timers.tira = setTimeout(() => { pintarTira(); pintarBarra(); }, 250);
    const slides = api.slides();
    const i = indiceActual();
    const k = slides.findIndex((s) => s.id === sid);
    if (k >= 0 && Math.abs(k - i) <= Math.max(prefs.ant, prefs.sig)) {
      clearTimeout(timers.cebolla);
      timers.cebolla = setTimeout(pintarCebolla, 120);
    }
  }

  // ── Papel cebolla ───────────────────────────────────────────────────────

  function pintarCebolla() {
    const cont = api.E.cebolla;
    cont.replaceChildren();
    if (!activo || !prefs.cebolla || reproduccion) { marcarCebollaEnTira(); return; }
    const slides = api.slides();
    const i = indiceActual();
    const actual = slides[i];
    if (!actual) return;
    const capa = (k, d, tinte) => {
      const s = slides[k];
      if (!s) return;
      const el = prefs.soloCambios ? diferenciaCebolla(s, actual) : Object.fromEntries(Object.entries(s.el || {}).filter(([, e]) => !/data-t="estilo"/.test(e.h)));
      if (!Object.keys(el).length) return;
      const d0 = h('div', { class: 'diap cebolla-capa' });
      pintarDiapositiva(d0, { bg: 'transparent', el });
      d0.style.opacity = String(Math.max(0.08, prefs.opac * (1 - (d - 1) * 0.35)));
      if (prefs.color) d0.style.filter = tinte;
      cont.append(d0);
    };
    for (let d = prefs.sig; d >= 1; d--) capa(i + d, d, 'grayscale(1) sepia(1) saturate(9) hue-rotate(70deg) brightness(.85)');
    for (let d = prefs.ant; d >= 1; d--) capa(i - d, d, 'grayscale(1) sepia(1) saturate(9) hue-rotate(-35deg) brightness(.85)');
    marcarCebollaEnTira();
  }

  // ═══════════════════════════════════════════════════════════════════════
  //  Navegación y reproducción en el lienzo
  // ═══════════════════════════════════════════════════════════════════════

  function irIndice(i) {
    const s = api.slides()[Math.max(0, Math.min(api.slides().length - 1, i))];
    if (s) { if (reproduccion) detenerReproduccion(false); api.irA(s.id); }
  }
  function irRel(d) { irIndice(indiceActual() + d); }

  function iniciarReproduccion(desdeInicio = false) {
    if (reproduccion) return;
    const slides = api.slides();
    if (!slides.length) return;
    api.prepararReproduccion();
    const a = anim();
    const vista = api.E.vista;
    const cuadros = pintarCuadros(vista, slides);
    const desde = desdeInicio ? 0 : Math.max(0, indiceActual());
    let audio = null;
    if (audioSesion.url) audio = new Audio(audioSesion.url);
    const motor = motorAnimacion({
      cuadros, exps: slides.map((s) => expDe(s, a)), fps: a.fps, bucle: a.bucle, vib: a.vib, labios: a.labios || '', audio,
      alTick: (i, t, total) => {
        D.contador.textContent = `▶ Fotograma ${i + 1} / ${slides.length} · ${formatoTiempo(t / a.fps)} / ${formatoTiempo(total / a.fps)}`;
        tira.forEach((x) => x.nodo.classList.remove('rep'));
        const it = tira.get(slides[i].id);
        if (it) { it.nodo.classList.add('rep'); it.nodo.scrollIntoView({ block: 'nearest', inline: 'nearest' }); }
      },
      alTerminar: () => detenerReproduccion(false, true),
    });
    reproduccion = { motor, desde, slides, audio };
    vista.hidden = false;
    api.E.cebolla.replaceChildren();
    document.body.classList.add('sm-reproduciendo');
    motor.ir(desde);
    motor.play();
    pintarBarra();
  }

  /** @param {boolean} irAlCuadro  dejar el editor en el fotograma donde se pausó */
  function detenerReproduccion(irAlCuadro, terminado = false) {
    if (!reproduccion) return;
    const { motor, desde, slides, audio } = reproduccion;
    const i = motor.indice;
    motor.destruir();
    if (audio) audio.pause();
    reproduccion = null;
    api.E.vista.hidden = true;
    api.E.vista.replaceChildren();
    document.body.classList.remove('sm-reproduciendo');
    tira.forEach((x) => x.nodo.classList.remove('rep'));
    const destino = terminado ? slides[desde] : irAlCuadro ? slides[i] : null;
    if (destino && destino.id !== api.sid()) api.irA(destino.id);
    pintarTodo();
  }

  function alternarReproduccion(desdeInicio = false) {
    if (reproduccion) detenerReproduccion(true); else iniciarReproduccion(desdeInicio);
  }

  function verGrande() {
    detenerReproduccion(false);
    const p = api.pres() || {};
    abrirVisor({
      titulo: p.titulo || '', slides: api.slides(), anim: anim(), desde: Math.max(0, indiceActual()), auto: true,
      alCerrar: (i) => { const s = api.slides()[i]; if (s && api.slides().length) api.irA(s.id); },
    });
  }

  // ═══════════════════════════════════════════════════════════════════════
  //  Fotogramas: crear, duración, intermedios
  // ═══════════════════════════════════════════════════════════════════════

  async function nuevoFotograma() {
    if (reproduccion) detenerReproduccion(false);
    await api.duplicar(api.sid());
  }

  function fijarExp(sid, valor) {
    const s = api.slidePorId(sid);
    if (!s) return;
    const e = expSegura(valor) || 1;
    const def = anim().exp;
    if (expDe(s, anim()) === e && (s.exp != null || e === def)) { pintarBarra(); return; }
    api.guardarExp(sid, e);
    pintarTira(); pintarBarra();
  }

  async function aplicarExpATodos(e) {
    const v = expSegura(e);
    if (!v) return;
    for (const s of api.slides()) if (s.exp !== v) api.guardarExp(s.id, v);
    pintarTodo();
    aviso(`Todos los fotogramas duran ahora ${v} cuadro${v === 1 ? '' : 's'}.`, 'ok');
  }

  /** Calcula la pista de labios desde el audio cargado (o lo pide) y la guarda en la animación. */
  async function dialogoBocas() {
    const a = anim();
    const total = api.slides().reduce((t, s) => t + expDe(s, a), 0);
    const desde = h('input', { type: 'number', min: 0, step: 0.1, value: '0', 'aria-label': 'Segundo del audio en que empieza esta animación' });
    const nom = h('span', { class: 'sm-audio-nom' }, audioSesion.url ? audioSesion.nombre : 'sin audio');
    const elegir = h('button', { type: 'button', class: 'btn' }, audioSesion.url ? 'Cambiar…' : 'Elegir audio…');
    elegir.addEventListener('click', async () => { if (await elegirAudio()) { nom.textContent = audioSesion.nombre; elegir.textContent = 'Cambiar…'; } });
    const estado = h('p', { class: 'sm-estado', role: 'status' }, a.labios ? `Esta animación ya tiene bocas sincronizadas (${formatoTiempo(a.labios.length / a.fps)}).` : 'Esta animación aún no tiene bocas sincronizadas.');
    modal({
      titulo: '👄 Bocas según el audio', ancho: 480,
      cuerpo: [
        h('p', {}, 'Los personajes con boca «que habla» la abren y cierran según la voz, cuadro por cuadro. Se guarda con la animación y sale igual en el video, el GIF y los PNG.'),
        h('div', { class: 'fila', style: { alignItems: 'center' } }, h('span', { class: 'num' }, 'Audio'), nom, elegir),
        h('label', { class: 'num' }, 'Esta animación empieza en el segundo… del audio (si el video va en varias partes)', desde),
        estado],
      acciones: [
        ...(a.labios ? [{ texto: 'Quitar sincronía', fn: (c) => { const { labios, ...resto } = anim(); api.guardarAnim(resto); pintarTodo(); aviso('Bocas sin sincronía (aleteo genérico).', 'ok'); c(null); } }] : []),
        { texto: 'Cerrar', fn: (c) => c(null) },
        { texto: 'Sincronizar', primario: true, fn: async (c) => {
          if (!audioSesion.archivo) { estado.textContent = 'Primero elige el audio de la voz.'; return; }
          estado.textContent = 'Leyendo el audio…';
          try {
            const ctx = new (window.AudioContext || window.webkitAudioContext)();
            const buf = await ctx.decodeAudioData(await audioSesion.archivo.arrayBuffer());
            ctx.close().catch(() => {});
            const mono = new Float32Array(buf.length);
            for (let ch = 0; ch < buf.numberOfChannels; ch++) { const d = buf.getChannelData(ch); for (let k = 0; k < d.length; k++) mono[k] += d[k] / buf.numberOfChannels; }
            const labios = labiosDesdeAudio(mono, buf.sampleRate, a.fps, Math.max(0, Number(desde.value) || 0), total);
            guardarAnim({ labios });
            const hablando = labios.replace(/0/g, '').length;
            aviso(`Bocas sincronizadas: ${formatoTiempo(total / a.fps)} · voz en ${Math.round((100 * hablando) / total)} % de los cuadros.`, 'ok', 5000);
            c(null);
          } catch (e) { console.error(e); estado.textContent = 'No se pudo leer ese audio.'; }
        } },
      ],
    });
  }

  function guardarAnim(parche) {
    const nuevo = { ...anim(), ...parche };
    api.guardarAnim(nuevo);
    pintarTodo();
  }

  function dialogoIntermedios() {
    const slides = api.slides();
    const i = indiceActual();
    const a = slides[i], b = slides[i + 1];
    if (!a || !b) { aviso('Ve a un fotograma que tenga otro después: los intermedios se crean entre los dos.', 'info', 4500); return; }
    const n = h('input', { type: 'number', min: 1, max: 24, value: 2, 'aria-label': 'Cuántos intermedios' });
    const suave = h('input', { type: 'checkbox', checked: true });
    const exp = h('input', { type: 'number', min: 1, max: EXP_MAX, value: Math.max(1, Math.round(expDe(a, anim()) / 2)) || 1, 'aria-label': 'Duración de cada intermedio' });
    modal({
      titulo: `Intermedios entre ${i + 1} y ${i + 2}`, ancho: 460,
      cuerpo: [
        h('p', {}, 'Se crean fotogramas nuevos en los que cada pieza va de su posición, tamaño, giro y opacidad en el fotograma actual a la del siguiente. Las piezas se emparejan por su id, o por su forma y color si se copiaron aparte.'),
        h('label', { class: 'campo' }, h('span', {}, 'Cuántos fotogramas intermedios'), n),
        h('label', { class: 'campo' }, h('span', {}, 'Duración de cada uno (cuadros)'), exp),
        h('label', { class: 'fila', style: { alignItems: 'center', gap: '8px' } }, suave, 'Suavizar (empieza y termina despacio)'),
      ],
      acciones: [
        { texto: 'Cancelar', fn: (c) => c(null) },
        { texto: 'Crear intermedios', primario: true, fn: async (c) => {
          const k = Math.max(1, Math.min(24, Math.round(Number(n.value)) || 1));
          const r = intermedios(a, b, k, { suavizar: suave.checked, exp: expSegura(exp.value) });
          c(true);
          await api.crearVarias(r.fotogramas);
          aviso(`${k} intermedio${k === 1 ? '' : 's'} creado${k === 1 ? '' : 's'} · ${r.emparejados} pieza${r.emparejados === 1 ? '' : 's'} en movimiento${r.sueltos ? ` · ${r.sueltos} sin pareja (aparecen o desaparecen a la mitad)` : ''}.`, 'ok', 5000);
        } },
      ],
    });
    setTimeout(() => n.focus(), 30);
  }

  function dialogoAjustes() {
    const a = anim();
    const expDef = h('input', { type: 'number', min: 1, max: EXP_MAX, value: a.exp, 'aria-label': 'Exposición por defecto' });
    const ant = h('select', { 'aria-label': 'Fotogramas anteriores' }, [0, 1, 2, 3].map((v) => h('option', { value: v }, String(v))));
    const sig = h('select', { 'aria-label': 'Fotogramas siguientes' }, [0, 1, 2].map((v) => h('option', { value: v }, String(v))));
    ant.value = String(prefs.ant); sig.value = String(prefs.sig);
    const opac = h('input', { type: 'range', min: 10, max: 80, value: Math.round(prefs.opac * 100), 'aria-label': 'Opacidad del papel cebolla' });
    const color = h('input', { type: 'checkbox', checked: prefs.color });
    const solo = h('input', { type: 'checkbox', checked: prefs.soloCambios });
    const arrastre = h('select', { 'aria-label': 'Qué mueve el arrastre' },
      h('option', { value: 'unidad' }, 'El personaje completo (grupo o piezas que se tocan)'),
      h('option', { value: 'pieza' }, 'Solo la pieza'));
    arrastre.value = prefs.arrastre;
    const paso = h('input', { type: 'number', min: 1, max: 100, value: prefs.paso, 'aria-label': 'Paso al mover con los botones' });
    const fila = (...x) => h('div', { class: 'fila' }, ...x);
    const campo = (t, x) => h('label', { class: 'campo' }, h('span', {}, t), x);
    modal({
      titulo: 'Ajustes de stop motion', ancho: 520,
      cuerpo: [
        h('h3', { class: 'sm-sub' }, 'Animación (se guarda en la presentación)'),
        fila(campo('Duración por defecto de cada fotograma (cuadros)', expDef),
          h('button', { type: 'button', class: 'btn', onclick: async () => {
            if (await confirmar('Todos los fotogramas pasarán a durar lo mismo (los ajustes propios de cada uno se reemplazan).', 'Aplicar a todos', '¿Igualar la duración?', false)) aplicarExpATodos(Number(expDef.value));
          } }, 'Aplicar a todos')),
        h('p', {}, `A ${a.fps} fps, ${a.exp} cuadro${a.exp === 1 ? '' : 's'} = ${(a.exp / a.fps).toFixed(2)} s. En el cine de recortes se suele animar «en doses» (2 cuadros por fotograma a 12 o 24 fps).`),
        h('h3', { class: 'sm-sub' }, 'Papel cebolla (solo en este navegador)'),
        fila(campo('Anteriores', ant), campo('Siguientes', sig), campo('Opacidad', opac)),
        h('label', { class: 'fila', style: { alignItems: 'center', gap: '8px' } }, solo, 'Mostrar solo lo que cambió (no repite el fondo)'),
        h('label', { class: 'fila', style: { alignItems: 'center', gap: '8px' } }, color, 'Teñir: rojo el anterior, verde el siguiente'),
        h('h3', { class: 'sm-sub' }, 'Mover piezas'),
        campo('Al arrastrar una pieza se mueve', arrastre),
        h('p', {}, 'Con Ctrl (⌘ en Mac) al arrastrar se mueve solo la pieza aunque esté elegida la otra opción. Las flechas del teclado mueven lo mismo que el arrastre.'),
        campo('Paso de los botones de mover (px)', paso),
      ],
      acciones: [
        { texto: 'Cerrar', fn: (c) => c(null) },
        { texto: 'Guardar', primario: true, fn: (c) => {
          const e = expSegura(expDef.value);
          if (e && e !== a.exp) guardarAnim({ exp: e });
          Object.assign(prefs, {
            ant: Number(ant.value), sig: Number(sig.value), opac: Number(opac.value) / 100, color: color.checked,
            soloCambios: solo.checked, arrastre: arrastre.value, paso: Math.max(1, Math.min(100, Number(paso.value) || 5)),
          });
          guardarPrefs();
          pintarTodo();
          api.refrescarPanel();
          c(true);
        } },
      ],
    });
  }

  // ═══════════════════════════════════════════════════════════════════════
  //  Personajes y grupos
  // ═══════════════════════════════════════════════════════════════════════

  function menuPersonaje(ancla) {
    abrirMenu(ancla, [
      ...COLORES_PERSONAJE.map((c) => ({
        texto: c.nombre, icono: '🧍',
        fn: () => {
          const g = nombreGrupoNuevo(api.slides());
          const x = 160 + Math.round(Math.random() * 800), y = 360;
          const ids = api.agregarVarios(piezasPersonaje(x, y, c, g));
          if (ids && ids.length) { api.seleccionar(ids[ids.length - 1]); aviso(`Personaje «${g}» insertado: arrástralo entero o con Ctrl solo una pieza.`, 'ok', 4000); }
        },
      })),
    ]);
  }

  function nodosVivos() { return api.nodos(); }

  /** Ids que se mueven junto con `id` (según el modo de arrastre). */
  function unidad(id, { forzarPieza = false } = {}) {
    if (!activo || !id) return { ids: [id], tipo: 'pieza' };
    if (forzarPieza || prefs.arrastre === 'pieza') return { ids: [id], tipo: 'pieza' };
    const clave = `${api.sid()}|${id}|${versionCuadro}`;
    if (cacheUnidad.clave === clave) return cacheUnidad.u;
    const u = unidadDe(nodosVivos(), id);
    cacheUnidad = { clave, u };
    return u;
  }

  /** Recuadro punteado alrededor del grupo del elemento seleccionado. */
  function pintarCajaGrupo(selId) {
    const caja = api.E.cajaGrupo;
    if (!activo || !selId || reproduccion) { caja.hidden = true; return; }
    const u = unidad(selId);
    if (u.ids.length < 2) { caja.hidden = true; return; }
    let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
    for (const id of u.ids) {
      const n = api.nodoPorId(id);
      if (!n) continue;
      const c = leerCaja(n);
      x0 = Math.min(x0, c.x); y0 = Math.min(y0, c.y); x1 = Math.max(x1, c.x + c.w); y1 = Math.max(y1, c.y + c.h);
    }
    if (!Number.isFinite(x0)) { caja.hidden = true; return; }
    Object.assign(caja.style, { left: x0 - 6 + 'px', top: y0 - 6 + 'px', width: x1 - x0 + 12 + 'px', height: y1 - y0 + 12 + 'px' });
    caja.dataset.etq = u.tipo === 'grupo' ? `Grupo «${u.nombre}» · ${u.ids.length} piezas` : `${u.ids.length} piezas que se tocan`;
    caja.hidden = false;
  }

  let avisadoAgrupar = false;
  /** Convierte unas piezas que se tocan en un grupo con nombre (sin guardar: lo guarda quien llama). */
  function agruparNodos(ids) {
    const nombre = nombreGrupoNuevo(api.slides());
    for (const x of ids) { const n = api.nodoPorId(x); if (n && !n.getAttribute('data-grupo')) n.setAttribute('data-grupo', nombre); }
    versionCuadro++;
    if (!avisadoAgrupar) {
      avisadoAgrupar = true;
      aviso(`Esas ${ids.length} piezas quedaron agrupadas como «${nombre}», así no se mezclan con otras al acercarse. Con Ctrl/⌘ mueves una sola pieza.`, 'info', 6000);
    }
    return nombre;
  }

  /** Mueve / gira / escala / voltea la unidad del elemento seleccionado (un paso de deshacer). */
  function transformarUnidad(op, id = null) {
    const sel = id || api.selId();
    if (!sel) return;
    const u = unidad(sel);
    const antes = {};
    const piezas = [];
    for (const x of u.ids) {
      const n = api.nodoPorId(x);
      if (!n) continue;
      antes[x] = api.copiaEl(x);
      piezas.push({ n, ...leerCaja(n) });
    }
    if (u.tipo === 'auto') agruparNodos(u.ids);
    transformarPiezas(piezas, op);
    api.cometer(u.ids, antes);
    versionCuadro++;
    api.actualizarOverlay();
  }

  function cambiarGrupo(modo) {
    const sel = api.selId();
    if (!sel) return;
    const sl = api.slideActual();
    let ids, nombre = null;
    if (modo === 'agrupar') {
      const u = unidadDe(nodosVivos(), sel);
      ids = u.ids;
      nombre = u.tipo === 'grupo' ? u.nombre : nombreGrupoNuevo(api.slides());
    } else if (modo === 'quitar') ids = [sel];
    else if (modo === 'separar') {
      const g = api.nodoPorId(sel)?.getAttribute('data-grupo');
      ids = g ? Object.keys(sl.el).filter((k) => api.nodoPorId(k)?.getAttribute('data-grupo') === g) : [sel];
    }
    const antes = {};
    for (const x of ids) {
      const n = api.nodoPorId(x);
      if (!n) continue;
      antes[x] = api.copiaEl(x);
      if (nombre) n.setAttribute('data-grupo', nombre); else n.removeAttribute('data-grupo');
    }
    api.cometer(ids, antes);
    versionCuadro++;
    api.refrescarPanel();
    api.actualizarOverlay();
    if (modo === 'agrupar') aviso(`${ids.length} piezas forman el grupo «${nombre}». Al copiar el fotograma con «＋ Fotograma», el grupo se conserva.`, 'ok', 4500);
  }

  /** Sección del panel Diseño cuando hay un elemento seleccionado. */
  function seccionElemento(n) {
    const id = n.dataset.eid;
    const u = unidad(id);
    const g = n.getAttribute('data-grupo');
    const pasoPx = prefs.paso;
    const b = (t, titulo, op) => h('button', { type: 'button', class: 'btn', title: titulo, 'aria-label': titulo, onclick: () => transformarUnidad(op) }, t);
    const estado = u.tipo === 'grupo' ? `Pieza del grupo «${u.nombre}» (${u.ids.length} piezas).`
      : u.tipo === 'auto' ? `Se mueve junto con ${u.ids.length - 1} pieza${u.ids.length === 2 ? '' : 's'} que la tocan. Agrúpalas para que no dependa de que se toquen.`
        : prefs.arrastre === 'pieza' ? 'Modo «solo la pieza» (cámbialo en ⚙).' : 'Pieza suelta.';
    const cont = h('div', { class: 'sec sm-sec' },
      h('h3', {}, '🎞 Stop motion · personaje'),
      h('p', { class: 'vacio-panel' }, estado),
      h('div', { class: 'fila botones' },
        b('←', `Mover ${pasoPx}px a la izquierda`, { dx: -pasoPx }), b('↑', `Mover ${pasoPx}px arriba`, { dy: -pasoPx }),
        b('↓', `Mover ${pasoPx}px abajo`, { dy: pasoPx }), b('→', `Mover ${pasoPx}px a la derecha`, { dx: pasoPx })),
      h('div', { class: 'fila botones' },
        b('⟲ 5°', 'Girar 5° a la izquierda (alrededor del centro del grupo)', { giro: -5 }), b('⟳ 5°', 'Girar 5° a la derecha', { giro: 5 }),
        b('− 5 %', 'Achicar un 5 % (se aleja)', { escala: 0.95 }), b('+ 5 %', 'Agrandar un 5 % (se acerca)', { escala: 1.05 }),
        b('⇋', 'Voltear horizontalmente (mira hacia el otro lado)', { voltear: true })),
      h('div', { class: 'fila botones' },
        u.tipo !== 'grupo' && u.ids.length > 1 ? h('button', { type: 'button', class: 'btn', onclick: () => cambiarGrupo('agrupar') }, 'Agrupar estas piezas') : null,
        u.tipo === 'pieza' && !g ? h('button', { type: 'button', class: 'btn', title: 'Junta esta pieza con las que la tocan en un grupo con nombre', onclick: () => cambiarGrupo('agrupar') }, 'Crear grupo') : null,
        g ? h('button', { type: 'button', class: 'btn', onclick: () => cambiarGrupo('quitar') }, 'Sacar del grupo') : null,
        g ? h('button', { type: 'button', class: 'btn', onclick: () => cambiarGrupo('separar') }, 'Deshacer el grupo') : null),
      h('p', { class: 'vacio-panel' }, 'Arrastra para mover el personaje entero; con Ctrl/⌘ solo esta pieza. Las asas giran o cambian el tamaño solo de esta pieza (para doblar un brazo o una pierna).'));
    return cont;
  }

  /** Sección del panel Diseño sin elemento seleccionado: duración del fotograma. */
  function seccionFotograma() {
    const a = anim();
    const sl = api.slideActual();
    const e = expDe(sl, a);
    const sel = h('select', { 'aria-label': 'Duración rápida' },
      [1, 2, 3, 4, 6, 8, 12, 18, 24, 36, 48].map((v) => h('option', { value: v }, `${v} cuadro${v === 1 ? '' : 's'} · ${(v / a.fps).toFixed(2)} s`)));
    sel.value = String(e);
    if (sel.value !== String(e)) { sel.prepend(h('option', { value: e }, `${e} cuadros · ${(e / a.fps).toFixed(2)} s`)); sel.value = String(e); }
    sel.addEventListener('change', () => fijarExp(api.sid(), Number(sel.value)));
    return h('div', { class: 'sec sm-sec' },
      h('h3', {}, '🎞 Este fotograma'),
      h('div', { class: 'fila' }, h('label', { class: 'num' }, 'Duración', sel)),
      h('p', { class: 'vacio-panel' }, 'Teclas: Espacio reproduce · , y . cambian de fotograma · + copia el fotograma como el siguiente · O papel cebolla.'));
  }

  // ═══════════════════════════════════════════════════════════════════════
  //  Exportar
  // ═══════════════════════════════════════════════════════════════════════

  function menuExportar(ancla) {
    abrirMenu(ancla, [
      { texto: 'Video MP4 (para CapCut) o WebM…', icono: '🎬', fn: () => abrirExportarAnimacion({ pres: api.pres(), slides: api.slides(), anim: anim(), formato: 'video' }) },
      { texto: 'Fotogramas PNG (ZIP)…', icono: '🗂', fn: () => abrirExportarAnimacion({ pres: api.pres(), slides: api.slides(), anim: anim(), formato: 'png' }) },
      { texto: 'GIF animado…', icono: '🖼', fn: () => abrirExportarAnimacion({ pres: api.pres(), slides: api.slides(), anim: anim(), formato: 'gif' }) },
      { texto: 'Página HTML animada (sin conexión)', icono: '⇩', fn: () => descargarHTMLAnimado(api.pres(), api.slides(), anim()) },
      { texto: 'Este fotograma como PNG', icono: '📷', fn: () => descargarFotogramaPNG(api.pres(), api.slideActual(), indiceActual()) },
    ], { alineado: 'der' });
  }

  // ═══════════════════════════════════════════════════════════════════════
  //  Teclado
  // ═══════════════════════════════════════════════════════════════════════

  /** Atajos del modo stop motion. Devuelve true si la tecla se usó. */
  function teclas(e) {
    if (!activo) return false;
    const k = e.key;
    if (k === ' ') { alternarReproduccion(e.shiftKey); return true; }
    if (reproduccion && k === 'Escape') { detenerReproduccion(false); return true; }
    if (k === ',') { irRel(-1); return true; }
    if (k === '.') { irRel(1); return true; }
    if (k === 'Home' && !api.selId()) { irIndice(0); return true; }
    if (k === 'End' && !api.selId()) { irIndice(api.slides().length - 1); return true; }
    if (k === '+' || k === '=') { nuevoFotograma(); return true; }
    if (k === 'o' || k === 'O') { prefs.cebolla = !prefs.cebolla; guardarPrefs(); pintarCebolla(); pintarBarra(); return true; }
    if (reproduccion) { detenerReproduccion(false); return false; }
    return false;
  }

  return {
    entrar, salir, alCargarPres,
    activo: () => activo,
    reproduciendo: () => !!reproduccion,
    alternar: () => mostrar(!activo),
    mostrar,
    pintarTodo,
    programarCuadro,
    unidad,
    pintarCajaGrupo,
    transformarUnidad,
    agruparNodos,
    seccionElemento,
    seccionFotograma,
    detener: () => detenerReproduccion(false),
    teclas,
    pasoTeclado: () => prefs.paso,
    nuevoFotograma,
    abrirExportar: (formato) => abrirExportarAnimacion({ pres: api.pres(), slides: api.slides(), anim: anim(), formato }),
    exportarHTML: () => descargarHTMLAnimado(api.pres(), api.slides(), anim()),
    exportarPNG: () => descargarFotogramaPNG(api.pres(), api.slideActual(), indiceActual()),
    verGrande,
    marcarCambio: () => { versionCuadro++; },
  };
}
