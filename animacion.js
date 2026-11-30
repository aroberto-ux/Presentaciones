// Ruta #animacion/<id>: reproduce la animación stop motion a pantalla completa (solo lectura),
// actualizada en vivo si alguien la está editando.

import { S } from './estado.js?v=2026.11.29-f';
import { aviso } from './ui.js?v=2026.11.29-f';
import { animDe } from './slides.js?v=2026.11.29-f';
import { abrirVisor } from './stopmotion-visor.js?v=2026.11.29-f';

let activo = false;
let subs = [];
let visor = null;
let pid = null;

export function entrarAnimacion(id, n) {
  if (activo && pid === id) return;
  if (activo) salirAnimacion();
  activo = true;
  pid = id;
  let pres = null, slides = null, t = null;
  const desde = Math.max(0, (parseInt(n, 10) || 1) - 1);
  const pintar = () => {
    if (!activo || !pres || !slides) return;
    if (!slides.length) { aviso('Esta animación no tiene fotogramas.', 'error'); return; }
    if (!visor) {
      visor = abrirVisor({
        titulo: pres.titulo || '', slides, anim: animDe(pres), desde, auto: true,
        alCerrar: () => { visor = null; if (activo) location.hash = `#presentaciones/${pid}`; },
      });
    } else {
      clearTimeout(t);
      t = setTimeout(() => { if (visor) { visor.setTitulo(pres.titulo || ''); visor.actualizar(slides, animDe(pres)); } }, 400);
    }
  };
  document.title = 'Animación';
  subs.push(S.store.suscribirPresentacion(id, (p) => {
    if (!activo) return;
    if (!p) { aviso('Esa animación no existe o ya no tienes acceso.', 'error'); location.hash = '#presentaciones'; return; }
    pres = p;
    document.title = `${p.titulo || 'Animación'} · Animación`;
    pintar();
  }));
  subs.push(S.store.suscribirDiapositivas(id, (lista) => { slides = lista; pintar(); }));
}

export function salirAnimacion() {
  if (!activo) return;
  activo = false;
  subs.forEach((f) => { try { f(); } catch { /* ignorar */ } });
  subs = [];
  if (visor) { const v = visor; visor = null; v.cerrar(); }
  document.title = 'Presentaciones';
  pid = null;
}
