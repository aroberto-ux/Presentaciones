// Exportar la animación: video (MP4 o WebM, con audio opcional), GIF animado, PNG de un fotograma
// y una página HTML animada que funciona sin conexión.
//
// Cada fotograma se dibuja tal como se ve en el editor: su HTML se mete en un SVG (foreignObject)
// con los estilos y las fuentes incrustadas, y el navegador lo pinta en un lienzo.

import { h, aviso, modal, confirmar, descargar, nombreArchivo } from './ui.js?v=2026.11.29-f';
import { pintarDiapositiva, expDe } from './slides.js?v=2026.11.29-f';
import { motorAnimacion, azar01, componentesDe, formatoTiempo } from './stopmotion-nucleo.js?v=2026.11.29-f';
import { audioSesion, elegirAudio, quitarAudio, alCambiarAudio } from './stopmotion-visor.js?v=2026.11.29-f';
import { cssDiapositiva, cssKatex, hayFormulas } from './exportar.js?v=2026.11.29-f';
import { crearGif } from './gif.js?v=2026.11.29-f';
import { crearZip } from './zip.js?v=2026.11.29-f';

// ═════════════════════════════════════════════════════════════════════════
//  Recursos: fuentes e imágenes incrustadas
// ═════════════════════════════════════════════════════════════════════════

const GOOGLE = {
  Inter: 'Inter:wght@400;500;600;700;800', Poppins: 'Poppins:wght@400;500;600;700', Montserrat: 'Montserrat:wght@400;600;700',
  'Playfair Display': 'Playfair+Display:wght@400;700', Lora: 'Lora:wght@400;600', 'Roboto Slab': 'Roboto+Slab:wght@400;700',
  'Space Grotesk': 'Space+Grotesk:wght@400;600;700', Caveat: 'Caveat:wght@500;700',
};

function aDataUrl(blob) {
  return new Promise((res, rej) => { const r = new FileReader(); r.onload = () => res(r.result); r.onerror = rej; r.readAsDataURL(blob); });
}

const cacheFuentes = new Map();
/** @font-face de las fuentes de Google que usan los fotogramas, con los archivos incrustados (alfabeto latino). */
async function cssFuentes(slides) {
  const texto = slides.map((s) => Object.values(s.el || {}).map((e) => e.h).join('')).join('');
  const usadas = Object.keys(GOOGLE).filter((f) => f === 'Inter' || texto.includes(f));
  const partes = await Promise.all(usadas.map(async (f) => {
    if (cacheFuentes.has(f)) return cacheFuentes.get(f);
    try {
      const css = await (await fetch(`https://fonts.googleapis.com/css2?family=${GOOGLE[f]}&display=swap`)).text();
      const bloques = [...css.matchAll(/\/\*\s*([\w-]+)\s*\*\/\s*(@font-face\s*\{[^}]*\})/g)].filter((m) => m[1] === 'latin').map((m) => m[2]);
      const conDatos = await Promise.all(bloques.map(async (b) => {
        const m = /url\((https:[^)]+)\)/.exec(b);
        if (!m) return b;
        const datos = await aDataUrl(await (await fetch(m[1])).blob());
        return b.replace(m[1], datos);
      }));
      const r = conDatos.join('\n');
      cacheFuentes.set(f, r);
      return r;
    } catch { return ''; }
  }));
  return partes.join('\n');
}

/** Las imágenes por dirección web se convierten en datos (si el servidor lo permite) para poder dibujarlas. */
async function incrustarImagenes(raiz) {
  let fallidas = 0;
  const cache = new Map();
  await Promise.all(Array.from(raiz.querySelectorAll('img')).map(async (img) => {
    const src = img.getAttribute('src') || '';
    if (!/^https:/i.test(src)) return;
    try {
      if (!cache.has(src)) cache.set(src, fetch(src, { mode: 'cors' }).then((r) => { if (!r.ok) throw new Error(r.status); return r.blob(); }).then(aDataUrl));
      img.setAttribute('src', await cache.get(src));
    } catch { fallidas++; }
  }));
  return fallidas;
}

// ═════════════════════════════════════════════════════════════════════════
//  Dibujar fotogramas en un lienzo
// ═════════════════════════════════════════════════════════════════════════

function cargarImagen(url) {
  return new Promise((res, rej) => {
    const im = new Image();
    im.onload = () => res(im);
    im.onerror = () => rej(new Error('El navegador no pudo dibujar el fotograma.'));
    im.src = url;
  });
}

/**
 * Prepara el dibujo de los fotogramas: pinta todos en un contenedor oculto (para medir y aplicar la
 * vibración igual que en el editor) y reúne los estilos.
 */
async function prepararDibujo(slides, anim, { vib = anim.vib } = {}) {
  let css = await cssDiapositiva();
  if (hayFormulas(slides)) css += '\n' + (await cssKatex());
  css += '\n' + (await cssFuentes(slides));
  css += '\n.diap{transform:none!important;margin:0!important;left:0!important;top:0!important;position:relative!important}';
  const vivo = h('div', { class: 'sm-render', 'aria-hidden': 'true' });
  document.body.append(vivo);
  const cuadros = slides.map((s) => { const d = h('div', { class: 'diap' }); pintarDiapositiva(d, s); vivo.append(d); return d; });
  const fallidas = await incrustarImagenes(vivo);
  if (document.fonts && document.fonts.ready) await document.fonts.ready;
  const motor = motorAnimacion({ cuadros, exps: slides.map((s) => expDe(s, anim)), fps: anim.fps, bucle: false, vib, labios: anim.labios || '' });
  const ser = new XMLSerializer();

  /** Dibuja el fotograma i (variante de vibración v, nivel de boca b) en el contexto, al tamaño W×H. */
  async function dibujar(ctx, i, v, W, H, b = '0') {
    motor.mostrar(i, v, b);
    const envoltura = document.createElement('div');
    const st = document.createElement('style');
    st.textContent = css;
    const copia = cuadros[i].cloneNode(true);
    copia.style.display = '';
    envoltura.append(st, copia);
    const xhtml = ser.serializeToString(envoltura);
    const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 1280 720">` +
      `<foreignObject x="0" y="0" width="1280" height="720">${xhtml}</foreignObject></svg>`;
    const img = await cargarImagen('data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg));
    ctx.save();
    ctx.fillStyle = '#ffffff';
    ctx.fillRect(0, 0, W, H);
    ctx.drawImage(img, 0, 0, W, H);
    ctx.restore();
  }

  return { dibujar, fallidas, destruir: () => { motor.destruir(); vivo.remove(); } };
}

function lienzo(W, H) {
  const c = document.createElement('canvas');
  c.width = W; c.height = H;
  return c;
}

function aBlob(canvas, tipo, calidad) {
  return new Promise((res, rej) => {
    try { canvas.toBlob((b) => (b ? res(b) : rej(new Error('No se pudo crear la imagen.'))), tipo, calidad); }
    catch (e) { rej(new Error('Tu navegador no permite convertir los fotogramas en imagen (prueba con Chrome, Edge o Firefox).')); }
  });
}

/** Nivel de boca del cuadro T (pista de labios o aleteo genérico), igual que el motor. */
function nivelBoca(anim, T) {
  if (anim.labios) return anim.labios.charAt(T) || '0';
  return String([2, 1, 0, 1][Math.floor(T / 2) % 4]);
}

/** Línea de tiempo: un elemento por cuadro con el fotograma, su variante de vibración y el nivel de boca. */
function lineaDeTiempo(slides, anim, minimoTicks = 0) {
  const exps = slides.map((s) => expDe(s, anim));
  const ticks = [];
  let T = 0;
  do {
    for (let i = 0; i < slides.length; i++) {
      for (let k = 0; k < exps[i]; k++, T++) ticks.push({ i, v: anim.vib ? Math.floor(T / 2) % 3 : 0, b: nivelBoca(anim, T) });
    }
  } while (ticks.length < minimoTicks && slides.length);
  return ticks;
}

// ═════════════════════════════════════════════════════════════════════════
//  PNG y HTML
// ═════════════════════════════════════════════════════════════════════════

export async function descargarFotogramaPNG(pres, slide, indice) {
  if (!slide) return;
  aviso('Preparando la imagen…', 'info', 1500);
  let d = null;
  try {
    d = await prepararDibujo([slide], { fps: 12, exp: 1, bucle: false, vib: 0 });
    const c = lienzo(1920, 1080);
    await d.dibujar(c.getContext('2d'), 0, 0, 1920, 1080);
    const b = await aBlob(c, 'image/png');
    descargarBlob(`${nombreArchivo(pres && pres.titulo)}-fotograma-${String(indice + 1).padStart(3, '0')}.png`, b);
    aviso('Fotograma descargado (1920 × 1080).', 'ok');
  } catch (e) {
    console.error(e);
    aviso(e.message || 'No se pudo crear la imagen.', 'error', 6000);
  } finally { if (d) d.destruir(); }
}

function descargarBlob(nombre, blob) {
  const url = URL.createObjectURL(blob);
  const a = h('a', { href: url, download: nombre });
  document.body.append(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 4000);
}

const escapar = (t) => String(t).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

/** Un archivo HTML que reproduce la animación (con la vibración) en cualquier navegador. */
export async function descargarHTMLAnimado(pres, slides, anim) {
  try {
    let css = await cssDiapositiva();
    if (hayFormulas(slides)) css += '\n' + (await cssKatex());
    const cuadros = slides.map((s) => { const d = document.createElement('div'); d.className = 'diap'; pintarDiapositiva(d, s); return d.outerHTML; }).join('\n');
    const datos = JSON.stringify({ fps: anim.fps, bucle: anim.bucle, vib: anim.vib, labios: anim.labios || '', exps: slides.map((s) => expDe(s, anim)) }).replace(/</g, '\\u003c');
    const motor = [azar01, componentesDe, motorAnimacion].map((f) => f.toString()).join('\n');
    const html = `<!doctype html>
<html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>${escapar((pres && pres.titulo) || 'Animación')}</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Poppins:wght@400;500;600;700&family=Montserrat:wght@400;600;700&family=Playfair+Display:wght@400;700&family=Lora:wght@400;600&family=Roboto+Slab:wght@400;700&family=Space+Grotesk:wght@400;600;700&family=Caveat:wght@500;700&display=swap" rel="stylesheet">
<style>
${css}
html,body{margin:0;height:100%;background:#000;overflow:hidden;font-family:system-ui,sans-serif}
#esc{position:absolute;left:50%;top:50%;width:1280px;height:720px;margin:-360px 0 0 -640px;transform-origin:center center}
#esc>.diap{position:absolute;left:0;top:0}
#ctl{position:fixed;left:50%;bottom:14px;transform:translateX(-50%);display:flex;align-items:center;gap:8px;padding:6px 12px;border-radius:999px;background:rgba(0,0,0,.65);color:#fff;font-size:13px;transition:opacity .3s}
#ctl button{background:none;border:0;color:#fff;font-size:18px;cursor:pointer;width:32px;height:32px;border-radius:50%}
#ctl button:hover{background:rgba(255,255,255,.15)}
#ctl input{width:min(46vw,420px);accent-color:#3fb882}
#t{font-variant-numeric:tabular-nums;min-width:120px;text-align:center}
body.q #ctl{opacity:0;pointer-events:none}body.q{cursor:none}
</style></head><body>
<div id="esc">
${cuadros}
</div>
<div id="ctl"><button id="ant" title="Anterior (←)">‹</button><button id="pp" title="Reproducir / pausa (Espacio)">⏸</button><button id="sig" title="Siguiente (→)">›</button><input id="r" type="range" min="0" value="0"><span id="t"></span><button id="bu" title="Bucle (L)">🔁</button><button id="fs" title="Pantalla completa (F)">⛶</button></div>
<script>
${motor}
(function(){
  var A=${datos};
  var cuadros=[].slice.call(document.querySelectorAll('#esc>.diap'));
  var esc=document.getElementById('esc'),pp=document.getElementById('pp'),r=document.getElementById('r'),t=document.getElementById('t'),bu=document.getElementById('bu');
  function fmt(s){var m=Math.floor(s/60),x=s-m*60;return m+':'+(x<10?'0':'')+x.toFixed(2)}
  var m=motorAnimacion({cuadros:cuadros,exps:A.exps,fps:A.fps,bucle:A.bucle,vib:A.vib,labios:A.labios,
    alTick:function(i,k,total){r.max=total-1;r.value=k;t.textContent=(i+1)+'/'+cuadros.length+' · '+fmt(k/A.fps)+' / '+fmt(total/A.fps)},
    alTerminar:function(){pp.textContent='▶'}});
  function boton(){pp.textContent=m.jugando?'⏸':'▶';bu.style.opacity=A.bucle?1:.45}
  function alt(){m.alternar();boton()}
  function paso(d){m.pausa();m.ir(m.indice+d);boton()}
  function fs(){document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen()}
  function escalar(){esc.style.transform='scale('+Math.min(innerWidth/1280,innerHeight/720)+')'}
  pp.onclick=alt;document.getElementById('ant').onclick=function(){paso(-1)};document.getElementById('sig').onclick=function(){paso(1)};
  document.getElementById('fs').onclick=fs;
  bu.onclick=function(){A.bucle=!A.bucle;m.config({bucle:A.bucle});boton()};
  r.oninput=function(){m.irTick(+r.value);boton()};
  esc.onclick=alt;
  addEventListener('keydown',function(e){var k=e.key;if(k===' '||k==='k'){alt();e.preventDefault()}else if(k==='ArrowRight'||k==='.')paso(1);else if(k==='ArrowLeft'||k===',')paso(-1);else if(k==='Home')m.ir(0);else if(k==='End')m.ir(cuadros.length-1);else if(k==='f'||k==='F')fs();else if(k==='l'||k==='L')bu.onclick()});
  var q=null;function des(){document.body.classList.remove('q');clearTimeout(q);q=setTimeout(function(){document.body.classList.add('q')},2500)}
  addEventListener('pointermove',des);addEventListener('resize',escalar);
  escalar();des();m.ir(0);m.play();boton();
})();
</script></body></html>`;
    descargar(`${nombreArchivo(pres && pres.titulo)}-animacion.html`, html, 'text/html');
    aviso('Descargado. Ábrelo en cualquier navegador: se reproduce solo (Espacio pausa, F pantalla completa).', 'ok', 5000);
  } catch (e) {
    console.error(e);
    aviso('No se pudo generar el HTML animado.', 'error');
  }
}

// ═════════════════════════════════════════════════════════════════════════
//  Video
// ═════════════════════════════════════════════════════════════════════════

function tiposVideo(conAudio, preferido) {
  if (typeof MediaRecorder === 'undefined') return [];
  const mp4 = conAudio
    ? ['video/mp4;codecs=avc1.640028,mp4a.40.2', 'video/mp4;codecs=avc1,mp4a.40.2', 'video/mp4;codecs=avc1,opus', 'video/mp4']
    : ['video/mp4;codecs=avc1.640028', 'video/mp4;codecs=avc1', 'video/mp4'];
  const webm = conAudio
    ? ['video/webm;codecs=vp9,opus', 'video/webm;codecs=vp8,opus', 'video/webm']
    : ['video/webm;codecs=vp9', 'video/webm;codecs=vp8', 'video/webm'];
  const orden = preferido === 'webm' ? [...webm, ...mp4] : [...mp4, ...webm];
  return orden.filter((t) => { try { return MediaRecorder.isTypeSupported(t); } catch { return false; } });
}

export const puedeMP4 = () => tiposVideo(false, 'mp4').some((t) => t.startsWith('video/mp4'));
export const puedeVideo = () => tiposVideo(false, 'mp4').length > 0;

// Chrome guarda el WebM sin duración (no se puede adelantar en algunos reproductores). Se añade.
function leerVint(b, p) {
  const primero = b[p];
  let len = 1, mascara = 0x80;
  while (len <= 8 && !(primero & mascara)) { len++; mascara >>= 1; }
  if (len > 8) return null;
  let v = primero & (mascara - 1);
  let todos = v === mascara - 1;
  for (let k = 1; k < len; k++) { v = v * 256 + b[p + k]; if (b[p + k] !== 255) todos = false; }
  return { len, v, desconocido: todos };
}
function buscar(b, seq, desde, hasta) {
  fuera: for (let i = desde; i <= hasta - seq.length; i++) { for (let k = 0; k < seq.length; k++) if (b[i + k] !== seq[k]) continue fuera; return i; }
  return -1;
}
async function arreglarDuracionWebm(blob, ms) {
  try {
    const b = new Uint8Array(await blob.arrayBuffer());
    const lim = Math.min(b.length, 8192);
    const seg = buscar(b, [0x18, 0x53, 0x80, 0x67], 0, lim);
    const info = buscar(b, [0x15, 0x49, 0xa9, 0x66], 0, lim);
    if (seg < 0 || info < 0 || buscar(b, [0x11, 0x4d, 0x9b, 0x74], seg, info) >= 0) return blob;
    const segTam = leerVint(b, seg + 4);
    const tam = leerVint(b, info + 4);
    if (!segTam || !tam) return blob;
    const ini = info + 4 + tam.len, fin = ini + tam.v;
    if (buscar(b, [0x44, 0x89], ini, fin) >= 0) return blob;
    const dur = new Uint8Array(11);
    dur.set([0x44, 0x89, 0x88]);
    new DataView(dur.buffer).setFloat64(3, ms);
    const nuevo = tam.v + 11;
    const tamBytes = new Uint8Array(8);
    tamBytes[0] = 0x01;
    let x = nuevo;
    for (let k = 7; k >= 1; k--) { tamBytes[k] = x & 255; x = Math.floor(x / 256); }
    const crece = 8 + 11 - tam.len;
    const partes = [b.subarray(0, info + 4), tamBytes, b.subarray(ini, fin), dur, b.subarray(fin)];
    if (!segTam.desconocido) {
      // tamaño del segmento conocido: se reescribe con la misma longitud
      const cab = b.slice(0, info + 4);
      let v = segTam.v + crece;
      if (v >= 2 ** (7 * segTam.len) - 1) return blob;
      for (let k = segTam.len - 1; k >= 0; k--) { cab[seg + 4 + k] = v & 255; v = Math.floor(v / 256); }
      cab[seg + 4] |= 0x80 >> (segTam.len - 1);
      partes[0] = cab;
    }
    return new Blob(partes, { type: blob.type });
  } catch { return blob; }
}

const esperarHasta = (t) => new Promise((res) => {
  const f = () => { const d = t - performance.now(); if (d <= 1) res(); else setTimeout(f, Math.min(d, 50)); };
  f();
});

/**
 * Graba el video en tiempo real (el video dura lo mismo que la animación).
 * @returns {Promise<{blob:Blob, tipo:string}>}
 */
async function grabarVideo({ slides, anim, W, H, preferido, audio, repetirAudio, progreso, cancelado, contextoAudio }) {
  const conAudio = !!(audio && contextoAudio);
  const tipos = tiposVideo(conAudio, preferido);
  if (!tipos.length) throw new Error('Este navegador no puede grabar video. Prueba con Chrome, Edge o Firefox, o exporta un GIF.');
  const tipo = tipos[0];

  let bufferAudio = null;
  if (conAudio) {
    progreso(0, 'Leyendo el audio…');
    bufferAudio = await contextoAudio.decodeAudioData(await audio.arrayBuffer());
  }
  const tickMs = 1000 / anim.fps;
  const minimo = bufferAudio && repetirAudio ? Math.ceil(bufferAudio.duration * anim.fps) : 0;
  const ticks = lineaDeTiempo(slides, anim, minimo);

  // 1) dibujar cada fotograma distinto una vez
  const d = await prepararDibujo(slides, anim);
  const imagenes = new Map();
  try {
    const claves = [...new Set(ticks.map((t) => `${t.i}:${t.v}:${t.b}`))];
    const c = lienzo(W, H), ctx = c.getContext('2d');
    await d.dibujar(ctx, ticks[0].i, ticks[0].v, W, H, ticks[0].b); // calienta las fuentes
    for (let k = 0; k < claves.length; k++) {
      if (cancelado()) throw new Error('cancelado');
      const [i, v, b] = claves[k].split(':').map(Number);
      progreso(0.45 * (k / claves.length), `Dibujando fotogramas ${k + 1} de ${claves.length}…`);
      await d.dibujar(ctx, i, v, W, H, b);
      imagenes.set(claves[k], await aBlob(c, 'image/webp', 0.97).catch(() => aBlob(c, 'image/png')));
    }
  } finally { d.destruir(); }
  if (d.fallidas) aviso(`${d.fallidas} imagen(es) no se pudieron incluir (el sitio no lo permite).`, 'error', 6000);

  // 2) grabar
  const c = lienzo(W, H), ctx = c.getContext('2d');
  ctx.fillStyle = '#fff'; ctx.fillRect(0, 0, W, H);
  const stream = c.captureStream(0);
  const pista = stream.getVideoTracks()[0];
  let fuente = null;
  if (bufferAudio) {
    const destino = contextoAudio.createMediaStreamDestination();
    fuente = contextoAudio.createBufferSource();
    fuente.buffer = bufferAudio;
    fuente.connect(destino);
    stream.addTrack(destino.stream.getAudioTracks()[0]);
  }
  const bps = W * H >= 1920 * 1080 ? 12e6 : W * H >= 1280 * 720 ? 8e6 : 4e6;
  const rec = new MediaRecorder(stream, { mimeType: tipo, videoBitsPerSecond: bps, audioBitsPerSecond: 160000 });
  const trozos = [];
  rec.ondataavailable = (e) => { if (e.data && e.data.size) trozos.push(e.data); };
  const parado = new Promise((res) => { rec.onstop = res; });

  const decodificados = new Map();
  const decodificar = (clave) => {
    if (!decodificados.has(clave)) decodificados.set(clave, createImageBitmap(imagenes.get(clave)));
    if (decodificados.size > 6) { const [k0, p0] = decodificados.entries().next().value; decodificados.delete(k0); p0.then((bm) => bm.close && bm.close()).catch(() => {}); }
    return decodificados.get(clave);
  };
  const primero = await decodificar(`${ticks[0].i}:${ticks[0].v}`);
  ctx.drawImage(primero, 0, 0, W, H);

  rec.start(500);
  if (fuente) { if (contextoAudio.state === 'suspended') await contextoAudio.resume().catch(() => {}); fuente.start(); }
  const t0 = performance.now();
  let claveAnt = null;
  for (let k = 0; k < ticks.length; k++) {
    if (cancelado()) break;
    const clave = `${ticks[k].i}:${ticks[k].v}:${ticks[k].b}`;
    if (clave !== claveAnt) { ctx.drawImage(await decodificar(clave), 0, 0, W, H); claveAnt = clave; }
    if (pista.requestFrame) pista.requestFrame();
    // adelanta la decodificación del siguiente fotograma distinto
    for (let j = k + 1; j < Math.min(ticks.length, k + 30); j++) { const cj = `${ticks[j].i}:${ticks[j].v}:${ticks[j].b}`; if (cj !== clave) { decodificar(cj); break; } }
    if (k % 3 === 0) progreso(0.45 + 0.55 * (k / ticks.length), `Grabando ${formatoTiempo((k * tickMs) / 1000)} de ${formatoTiempo((ticks.length * tickMs) / 1000)}… (mantén esta pestaña visible)`);
    await esperarHasta(t0 + (k + 1) * tickMs);
  }
  if (pista.requestFrame) pista.requestFrame();
  await new Promise((r) => setTimeout(r, 120));
  if (fuente) { try { fuente.stop(); } catch { /* ya terminó */ } }
  rec.stop();
  await parado;
  stream.getTracks().forEach((t) => t.stop());
  for (const p of decodificados.values()) p.then((bm) => bm.close && bm.close()).catch(() => {});
  if (cancelado()) throw new Error('cancelado');
  let blob = new Blob(trozos, { type: tipo.split(';')[0] });
  if (tipo.startsWith('video/webm')) blob = await arreglarDuracionWebm(blob, ticks.length * tickMs);
  return { blob, tipo };
}

// ═════════════════════════════════════════════════════════════════════════
//  GIF
// ═════════════════════════════════════════════════════════════════════════

async function crearGifAnimado({ slides, anim, W, H, progreso, cancelado }) {
  const ticks = lineaDeTiempo(slides, anim);
  const tramos = [];
  for (const t of ticks) {
    const ult = tramos[tramos.length - 1];
    if (ult && ult.i === t.i && ult.v === t.v && ult.b === t.b) ult.n++; else tramos.push({ i: t.i, v: t.v, b: t.b, n: 1 });
  }
  const d = await prepararDibujo(slides, anim);
  try {
    const c = lienzo(W, H), ctx = c.getContext('2d', { willReadFrequently: true });
    const gif = crearGif(W, H, { bucle: anim.bucle });
    await d.dibujar(ctx, tramos[0].i, tramos[0].v, W, H, tramos[0].b);
    for (let k = 0; k < tramos.length; k++) {
      if (cancelado()) throw new Error('cancelado');
      progreso(k / tramos.length, `Fotograma ${k + 1} de ${tramos.length}…`);
      await d.dibujar(ctx, tramos[k].i, tramos[k].v, W, H, tramos[k].b);
      let img;
      try { img = ctx.getImageData(0, 0, W, H); } catch { throw new Error('Tu navegador no permite leer los fotogramas dibujados (prueba con Chrome, Edge o Firefox).'); }
      gif.agregar(img, (tramos[k].n * 1000) / anim.fps);
      await new Promise((r) => setTimeout(r, 0));
    }
    if (d.fallidas) aviso(`${d.fallidas} imagen(es) no se pudieron incluir (el sitio no lo permite).`, 'error', 6000);
    return gif.terminar();
  } finally { d.destruir(); }
}

// ═════════════════════════════════════════════════════════════════════════
//  MP4 cuadro a cuadro (WebCodecs): sin grabar en tiempo real, sin saltos
// ═════════════════════════════════════════════════════════════════════════

export const puedeMP4Exacto = () => typeof window.VideoEncoder === 'function' && typeof window.VideoFrame === 'function';

async function codecH264(W, H, fps, bitrate) {
  // High 4.0 → Main 4.0 → Baseline 3.1/4.0: el primero que el navegador sepa codificar a ese tamaño
  for (const codec of ['avc1.640028', 'avc1.4d0028', 'avc1.42001f', 'avc1.420028']) {
    const cfg = { codec, width: W, height: H, bitrate, framerate: fps, avc: { format: 'avc' } };
    try {
      const r = await VideoEncoder.isConfigSupported(cfg);
      if (r && r.supported) return cfg;
    } catch { /* probar el siguiente */ }
  }
  return null;
}

async function crearMP4Exacto({ slides, anim, W, H, progreso, cancelado }) {
  if (!puedeMP4Exacto()) throw new Error('Este navegador no puede codificar video cuadro a cuadro. Usa Chrome o Edge actualizados, o el MP4 en tiempo real.');
  const fps = anim.fps;
  const cfg = await codecH264(W, H, fps, Math.round(Math.min(12e6, W * H * fps * 0.3)));
  if (!cfg) throw new Error('Este navegador no puede codificar H.264 a ese tamaño. Prueba un tamaño menor o el MP4 en tiempo real.');
  const { Muxer, ArrayBufferTarget } = await import('./vendor/mp4-muxer/mp4-muxer.mjs');
  const muxer = new Muxer({ target: new ArrayBufferTarget(), video: { codec: 'avc', width: W, height: H, frameRate: fps }, fastStart: 'in-memory' });
  let falla = null;
  const enc = new VideoEncoder({ output: (chunk, meta) => muxer.addVideoChunk(chunk, meta), error: (e) => { falla = e; } });
  enc.configure(cfg);
  const ticks = lineaDeTiempo(slides, anim);
  const d = await prepararDibujo(slides, anim);
  const durUs = 1e6 / fps;
  try {
    const c = lienzo(W, H), ctx = c.getContext('2d');
    await d.dibujar(ctx, ticks[0].i, ticks[0].v, W, H, ticks[0].b); // calienta las fuentes
    let previo = '';
    for (let k = 0; k < ticks.length; k++) {
      if (cancelado()) throw new Error('cancelado');
      if (falla) throw falla;
      const clave = `${ticks[k].i}:${ticks[k].v}:${ticks[k].b}`;
      if (clave !== previo) { await d.dibujar(ctx, ticks[k].i, ticks[k].v, W, H, ticks[k].b); previo = clave; }
      const cuadro = new VideoFrame(c, { timestamp: Math.round(k * durUs), duration: Math.round(durUs) });
      enc.encode(cuadro, { keyFrame: k % (fps * 2) === 0 });
      cuadro.close();
      while (enc.encodeQueueSize > 8) await new Promise((r) => setTimeout(r, 5));
      if (k % 6 === 0) progreso(k / ticks.length, `Cuadro ${k + 1} de ${ticks.length} (${formatoTiempo(k / fps)} de ${formatoTiempo(ticks.length / fps)})…`);
    }
    await enc.flush();
    if (falla) throw falla;
    muxer.finalize();
    if (d.fallidas) aviso(`${d.fallidas} imagen(es) no se pudieron incluir (el sitio no lo permite).`, 'error', 6000);
    return new Blob([muxer.target.buffer], { type: 'video/mp4' });
  } finally {
    d.destruir();
    if (enc.state !== 'closed') enc.close();
  }
}

// ═════════════════════════════════════════════════════════════════════════
//  Fotogramas PNG (ZIP): secuencia numerada para editores de video
// ═════════════════════════════════════════════════════════════════════════

async function crearZipFotogramas({ slides, anim, W, H, modo, progreso, cancelado, nombre }) {
  const ticks = lineaDeTiempo(slides, anim);
  const zip = crearZip();
  const d = await prepararDibujo(slides, anim, modo === 'unicos' ? { vib: 0 } : {});
  const ancho = Math.max(4, String(ticks.length).length);
  try {
    const c = lienzo(W, H), ctx = c.getContext('2d');
    await d.dibujar(ctx, ticks[0].i, ticks[0].v, W, H, ticks[0].b);
    if (modo === 'unicos') {
      // un PNG por fotograma + tabla de duraciones (para quien quiera armar la línea de tiempo a mano)
      const filas = ['archivo,fotograma,inicio_s,duracion_s,cuadros'];
      let t = 0;
      for (let i = 0; i < slides.length; i++) {
        if (cancelado()) throw new Error('cancelado');
        progreso(i / slides.length, `Fotograma ${i + 1} de ${slides.length}…`);
        await d.dibujar(ctx, i, 0, W, H);
        const arch = `${nombre}_${String(i + 1).padStart(4, '0')}.png`;
        await zip.agregar(`fotogramas/${arch}`, await aBlob(c, 'image/png'));
        const n = expDe(slides[i], anim);
        filas.push(`${arch},${i + 1},${(t / anim.fps).toFixed(3)},${(n / anim.fps).toFixed(3)},${n}`);
        t += n;
      }
      await zip.agregar('duraciones.csv', filas.join('\n') + '\n');
    } else {
      // secuencia completa: un PNG por cuadro de 1/fps s; los cuadros repetidos comparten imagen
      const hechas = new Map();
      for (let k = 0; k < ticks.length; k++) {
        if (cancelado()) throw new Error('cancelado');
        const clave = `${ticks[k].i}:${ticks[k].v}:${ticks[k].b}`;
        let png = hechas.get(clave);
        if (!png) {
          await d.dibujar(ctx, ticks[k].i, ticks[k].v, W, H, ticks[k].b);
          png = await aBlob(c, 'image/png');
          hechas.set(clave, png);
        }
        await zip.agregar(`secuencia/${nombre}_${String(k).padStart(ancho, '0')}.png`, png);
        if (k % 6 === 0) progreso(k / ticks.length, `Cuadro ${k + 1} de ${ticks.length}…`);
      }
    }
    await zip.agregar('LEEME.txt', [
      `${nombre} · ${slides.length} fotogramas · ${ticks.length} cuadros a ${anim.fps} fps · ${formatoTiempo(ticks.length / anim.fps)}`,
      '',
      modo === 'unicos'
        ? 'Carpeta "fotogramas": un PNG por fotograma. "duraciones.csv" dice cuánto dura cada uno en pantalla.'
        : `Carpeta "secuencia": un PNG por cada cuadro de 1/${anim.fps} s, numerados desde 0. Impórtala como secuencia de imágenes a ${anim.fps} fps.`,
      '',
      'DaVinci Resolve: arrastra la carpeta al Media Pool (detecta la secuencia sola); pon la velocidad del clip en ' + anim.fps + ' fps.',
      'Premiere Pro: Archivo › Importar, elige la primera imagen y marca "Secuencia de imágenes".',
      'After Effects: Archivo › Importar › Archivo, primera imagen, marca "Secuencia PNG" y ajusta a ' + anim.fps + ' fps.',
      'CapCut no importa secuencias de imágenes como un solo clip: para CapCut usa el "MP4 cuadro a cuadro".',
    ].join('\n') + '\n');
    if (d.fallidas) aviso(`${d.fallidas} imagen(es) no se pudieron incluir (el sitio no lo permite).`, 'error', 6000);
    return zip.terminar();
  } finally { d.destruir(); }
}

// ═════════════════════════════════════════════════════════════════════════
//  Ventana de exportación
// ═════════════════════════════════════════════════════════════════════════

const TAM_VIDEO = [[1920, 1080, 'Full HD 1920 × 1080'], [1280, 720, 'HD 1280 × 720'], [854, 480, '854 × 480 (liviano)']];
const TAM_GIF = [[960, 540, '960 × 540'], [640, 360, '640 × 360 (recomendado)'], [480, 270, '480 × 270 (para chat)']];

export function abrirExportarAnimacion({ pres, slides, anim, formato = 'video' }) {
  if (!slides || !slides.length) { aviso('No hay fotogramas.'); return; }
  const total = slides.reduce((t, s) => t + expDe(s, anim), 0);
  const fmt = h('select', { 'aria-label': 'Formato' },
    h('option', { value: 'mp4x', disabled: !puedeMP4Exacto() }, `MP4 cuadro a cuadro · para CapCut${puedeMP4Exacto() ? '' : ' (usa Chrome o Edge)'}`),
    h('option', { value: 'mp4', disabled: !puedeMP4() }, `MP4 en tiempo real (con audio)${puedeMP4() ? '' : ' (este navegador no puede)'}`),
    h('option', { value: 'webm', disabled: !puedeVideo() }, `WebM en tiempo real (con audio)${puedeVideo() ? '' : ' (este navegador no puede)'}`),
    h('option', { value: 'png' }, 'Fotogramas PNG en ZIP (secuencia)'),
    h('option', { value: 'pngu' }, 'Fotogramas PNG en ZIP (uno por fotograma + duraciones)'),
    h('option', { value: 'gif' }, 'GIF animado'));
  fmt.value = formato === 'gif' ? 'gif' : formato === 'png' ? 'png' : puedeMP4Exacto() ? 'mp4x' : puedeMP4() ? 'mp4' : puedeVideo() ? 'webm' : 'gif';
  const tam = h('select', { 'aria-label': 'Tamaño' });
  const audioNom = h('span', { class: 'sm-audio-nom' });
  const btnAudio = h('button', { type: 'button', class: 'btn' });
  const repetir = h('input', { type: 'checkbox' });
  const filaAudio = h('div', { class: 'sm-exp-audio' },
    h('div', { class: 'fila', style: { alignItems: 'center' } }, h('span', { class: 'num' }, 'Audio (opcional)'), audioNom, btnAudio),
    h('label', { class: 'fila', style: { alignItems: 'center', gap: '8px' } }, repetir, 'Repetir la animación hasta que termine el audio'));
  const barra = h('div', { class: 'sm-progreso', hidden: true }, h('i'));
  const estado = h('p', { class: 'sm-estado', role: 'status' });
  const info = h('p', {}, `${slides.length} fotogramas · ${total} cuadros a ${anim.fps} fps · dura ${formatoTiempo(total / anim.fps)}${anim.vib ? ' · con vibración de recorte' : ''}.`);
  const nota = h('p', { class: 'sm-nota' });

  function pintar() {
    const gif = fmt.value === 'gif';
    const lista = gif ? TAM_GIF : TAM_VIDEO;
    const previo = tam.value;
    tam.replaceChildren(...lista.map(([w, hh, t]) => h('option', { value: `${w}x${hh}` }, t)));
    tam.value = lista.some(([w, hh]) => `${w}x${hh}` === previo) ? previo : gif ? '640x360' : '1280x720';
    filaAudio.hidden = !['mp4', 'webm'].includes(fmt.value);
    audioNom.textContent = audioSesion.url ? `${audioSesion.nombre}${audioSesion.duracion ? ` (${formatoTiempo(audioSesion.duracion)})` : ''}` : 'sin audio';
    btnAudio.textContent = audioSesion.url ? 'Quitar' : 'Elegir archivo…';
    nota.textContent = {
      gif: 'El GIF se arma fotograma por fotograma; tarda unos segundos. Los GIF tienen como máximo 256 colores por cuadro (ideal para colores planos).',
      mp4x: `Se codifica cuadro por cuadro a ${anim.fps} fps exactos: no se salta cuadros aunque el computador vaya lento y no hace falta mirar la pestaña. Sin audio: el audio se agrega en CapCut. Es lo que conviene llevar a CapCut, DaVinci o Premiere.`,
      png: `Un PNG por cada cuadro de 1/${anim.fps} s, numerados, para importar como secuencia en DaVinci Resolve, Premiere o After Effects. Incluye un LEEME con los pasos. CapCut no importa secuencias: para CapCut usa el MP4 cuadro a cuadro.`,
      pngu: 'Un PNG por fotograma (sin repeticiones) y un archivo duraciones.csv con el tiempo de cada uno. Útil para revisar o retocar fotogramas sueltos.',
    }[fmt.value] || 'El video se graba en tiempo real: tarda lo mismo que dura la animación. Mantén esta pestaña visible mientras tanto. Úsalo si quieres el audio ya incluido.';
  }
  fmt.addEventListener('change', pintar);
  btnAudio.addEventListener('click', () => (audioSesion.url ? quitarAudio() : elegirAudio()));
  const desAudio = alCambiarAudio(pintar);

  let ocupado = false, cancelar = false;
  const progreso = (f, txt) => { barra.hidden = false; barra.firstChild.style.width = `${Math.round(Math.max(0, Math.min(1, f)) * 100)}%`; estado.textContent = txt; };

  const m = modal({
    titulo: '🎬 Exportar animación', ancho: 520, cerrarFuera: false,
    cuerpo: [info,
      h('div', { class: 'fila' }, h('label', { class: 'num' }, 'Formato', fmt), h('label', { class: 'num' }, 'Tamaño', tam)),
      filaAudio, nota, barra, estado],
    alCerrar: () => { cancelar = true; desAudio(); },
    antesDeCerrar: () => !ocupado || confirmar('La exportación está en curso. Si cierras, se cancela.', 'Cancelar exportación', '¿Cancelar?'),
    acciones: [
      { texto: 'Cerrar', fn: (c) => c(null) },
      { texto: 'Exportar', primario: true, fn: async () => {
        if (ocupado) return;
        ocupado = true; cancelar = false;
        const [W, H] = tam.value.split('x').map(Number);
        const nombre = nombreArchivo(pres && pres.titulo);
        // el contexto de audio se crea aquí, con el clic, para que el navegador lo deje sonar
        let contextoAudio = null;
        if (['mp4', 'webm'].includes(fmt.value) && audioSesion.archivo) { try { contextoAudio = new (window.AudioContext || window.webkitAudioContext)(); } catch { contextoAudio = null; } }
        const botones = m.caja.querySelectorAll('.modal-acciones .btn');
        botones[botones.length - 1].disabled = true;
        try {
          if (fmt.value === 'mp4x') {
            const blob = await crearMP4Exacto({ slides, anim, W, H, progreso, cancelado: () => cancelar });
            descargarBlob(`${nombre}.mp4`, blob);
            progreso(1, `MP4 listo: ${(blob.size / 1048576).toFixed(1)} MB · ${anim.fps} fps exactos.`);
          } else if (fmt.value === 'png' || fmt.value === 'pngu') {
            const blob = await crearZipFotogramas({ slides, anim, W, H, modo: fmt.value === 'pngu' ? 'unicos' : 'secuencia', progreso, cancelado: () => cancelar, nombre });
            descargarBlob(`${nombre}-fotogramas.zip`, blob);
            progreso(1, `ZIP listo: ${(blob.size / 1048576).toFixed(1)} MB.`);
          } else if (fmt.value === 'gif') {
            const blob = await crearGifAnimado({ slides, anim, W, H, progreso, cancelado: () => cancelar });
            descargarBlob(`${nombre}.gif`, blob);
            progreso(1, `GIF listo: ${(blob.size / 1048576).toFixed(1)} MB.`);
          } else {
            const { blob, tipo } = await grabarVideo({
              slides, anim, W, H, preferido: fmt.value, audio: audioSesion.archivo, repetirAudio: repetir.checked,
              progreso, cancelado: () => cancelar, contextoAudio,
            });
            const ext = tipo.startsWith('video/mp4') ? 'mp4' : 'webm';
            descargarBlob(`${nombre}.${ext}`, blob);
            progreso(1, `Video ${ext.toUpperCase()} listo: ${(blob.size / 1048576).toFixed(1)} MB.${ext !== fmt.value ? ' (Este navegador no graba MP4; se usó WebM.)' : ''}`);
          }
          aviso('Exportación terminada.', 'ok');
        } catch (e) {
          if (e && e.message === 'cancelado') { estado.textContent = 'Exportación cancelada.'; }
          else { console.error(e); estado.textContent = (e && e.message) || 'No se pudo exportar.'; aviso('No se pudo exportar la animación.', 'error'); }
        } finally {
          ocupado = false;
          if (contextoAudio) contextoAudio.close().catch(() => {});
          botones[botones.length - 1].disabled = false;
        }
      } },
    ],
  });
  pintar();
  return m;
}
