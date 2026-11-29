// Codificador de GIF animado sin dependencias.
// Cada cuadro lleva su propia paleta (hasta 256 colores, ideal para dibujos de colores planos) y solo
// se guarda el rectángulo que cambió respecto al cuadro anterior, para que el archivo pese poco.

/** Paleta de hasta 256 colores: los más frecuentes (agrupados a 5 bits por canal), promediados. */
function cuantizar(datos) {
  const n = datos.length >> 2;
  const cuenta = new Uint32Array(32768), sr = new Float64Array(32768), sg = new Float64Array(32768), sb = new Float64Array(32768);
  const bins = new Uint16Array(n);
  for (let i = 0, p = 0; i < n; i++, p += 4) {
    const r = datos[p], g = datos[p + 1], b = datos[p + 2];
    const k = ((r >> 3) << 10) | ((g >> 3) << 5) | (b >> 3);
    bins[i] = k; cuenta[k]++; sr[k] += r; sg[k] += g; sb[k] += b;
  }
  const usados = [];
  for (let k = 0; k < 32768; k++) if (cuenta[k]) usados.push(k);
  usados.sort((a, b) => cuenta[b] - cuenta[a]);
  const elegidos = usados.slice(0, 256);
  const pal = new Uint8Array(256 * 3);
  const mapa = new Int16Array(32768).fill(-1);
  elegidos.forEach((k, j) => {
    pal[j * 3] = Math.round(sr[k] / cuenta[k]); pal[j * 3 + 1] = Math.round(sg[k] / cuenta[k]); pal[j * 3 + 2] = Math.round(sb[k] / cuenta[k]);
    mapa[k] = j;
  });
  const nPal = elegidos.length;
  // Los colores que no entraron van al más cercano de la paleta.
  for (let u = 256; u < usados.length; u++) {
    const k = usados[u];
    const r = sr[k] / cuenta[k], g = sg[k] / cuenta[k], b = sb[k] / cuenta[k];
    let mejor = 0, md = Infinity;
    for (let j = 0; j < nPal; j++) {
      const dr = r - pal[j * 3], dg = g - pal[j * 3 + 1], db = b - pal[j * 3 + 2];
      const d = dr * dr * 2 + dg * dg * 4 + db * db * 3;
      if (d < md) { md = d; mejor = j; }
    }
    mapa[k] = mejor;
  }
  const indices = new Uint8Array(n);
  for (let i = 0; i < n; i++) indices[i] = mapa[bins[i]];
  return { pal, nPal, indices };
}

class Bytes {
  constructor() { this.partes = []; this.buf = new Uint8Array(65536); this.pos = 0; }
  byte(b) { if (this.pos >= this.buf.length) this.volcar(); this.buf[this.pos++] = b; }
  u16(v) { this.byte(v & 255); this.byte((v >> 8) & 255); }
  arr(a) { for (let i = 0; i < a.length; i++) this.byte(a[i]); }
  volcar() { this.partes.push(this.buf.slice(0, this.pos)); this.buf = new Uint8Array(65536); this.pos = 0; }
  fin() { this.volcar(); return new Blob(this.partes, { type: 'image/gif' }); }
}

/** LZW de GIF; escribe los sub-bloques de datos. */
function lzw(salida, indices, minBits) {
  const clear = 1 << minBits, eoi = clear + 1;
  let bits = minBits + 1, siguiente = eoi + 1;
  let tabla = new Map();
  let acum = 0, nAcum = 0;
  const bloque = new Uint8Array(255);
  let nb = 0;
  const emitirByte = (b) => { bloque[nb++] = b; if (nb === 255) { salida.byte(255); salida.arr(bloque); nb = 0; } };
  const emitir = (code) => {
    acum |= code << nAcum; nAcum += bits;
    while (nAcum >= 8) { emitirByte(acum & 255); acum >>>= 8; nAcum -= 8; }
  };
  emitir(clear);
  let actual = indices[0];
  for (let i = 1; i < indices.length; i++) {
    const k = indices[i];
    const clave = (actual << 8) | k;
    const v = tabla.get(clave);
    if (v !== undefined) { actual = v; continue; }
    emitir(actual);
    if (siguiente === 4096) {
      emitir(clear);
      siguiente = eoi + 1; bits = minBits + 1; tabla = new Map();
    } else {
      if (siguiente >= (1 << bits)) bits++;
      tabla.set(clave, siguiente++);
    }
    actual = k;
  }
  emitir(actual);
  emitir(eoi);
  if (nAcum > 0) emitirByte(acum & 255);
  if (nb) { salida.byte(nb); salida.arr(bloque.subarray(0, nb)); }
  salida.byte(0);
}

/**
 * @param {number} w  ancho
 * @param {number} h  alto
 * @param {{bucle?:boolean}} o
 */
export function crearGif(w, h, { bucle = true } = {}) {
  const out = new Bytes();
  out.arr([71, 73, 70, 56, 57, 97]); // GIF89a
  out.u16(w); out.u16(h);
  out.byte(0); out.byte(0); out.byte(0); // sin paleta global
  if (bucle) { out.arr([0x21, 0xff, 11]); out.arr([...'NETSCAPE2.0'].map((c) => c.charCodeAt(0))); out.arr([3, 1, 0, 0, 0]); }
  let previo = null;
  let pendiente = null; // { rect, idx, pal, nPal, cs } (se escribe al saber su duración final)
  let cuadros = 0;
  let resto = 0;

  function escribir(p) {
    const { x, y, ww, hh, indices, pal, nPal } = p;
    let bitsPal = 1;
    while ((1 << bitsPal) < nPal) bitsPal++;
    const total = p.cs + resto; // se arrastra el redondeo para que la duración total sea exacta
    const cs = Math.max(2, Math.min(65535, Math.round(total)));
    resto = total - cs;
    out.arr([0x21, 0xf9, 4, 0b00000100, cs & 255, (cs >> 8) & 255, 0, 0]); // disposición 1: dejar
    out.byte(0x2c); out.u16(x); out.u16(y); out.u16(ww); out.u16(hh);
    out.byte(0x80 | (bitsPal - 1));
    const tam = 1 << bitsPal;
    for (let j = 0; j < tam; j++) { out.byte(pal[j * 3] || 0); out.byte(pal[j * 3 + 1] || 0); out.byte(pal[j * 3 + 2] || 0); }
    const minBits = Math.max(2, bitsPal);
    out.byte(minBits);
    lzw(out, indices, minBits);
    cuadros++;
  }

  return {
    /** Agrega un cuadro (ImageData del tamaño del GIF) que dura `ms` milisegundos. */
    agregar(img, ms) {
      const d = img.data;
      let x0 = 0, y0 = 0, x1 = w - 1, y1 = h - 1;
      if (previo) {
        x0 = w; y0 = h; x1 = -1; y1 = -1;
        for (let yy = 0; yy < h; yy++) {
          const fila = yy * w * 4;
          for (let xx = 0; xx < w; xx++) {
            const p = fila + xx * 4;
            if (d[p] !== previo[p] || d[p + 1] !== previo[p + 1] || d[p + 2] !== previo[p + 2]) {
              if (xx < x0) x0 = xx; if (xx > x1) x1 = xx; if (yy < y0) y0 = yy; if (yy > y1) y1 = yy;
            }
          }
        }
        if (x1 < 0) { if (pendiente) pendiente.cs += ms / 10; return; } // idéntico: se alarga el anterior
      }
      const ww = x1 - x0 + 1, hh = y1 - y0 + 1;
      const sub = new Uint8ClampedArray(ww * hh * 4);
      for (let yy = 0; yy < hh; yy++) sub.set(d.subarray(((y0 + yy) * w + x0) * 4, ((y0 + yy) * w + x0 + ww) * 4), yy * ww * 4);
      const q = cuantizar(sub);
      if (pendiente) escribir(pendiente);
      pendiente = { x: x0, y: y0, ww, hh, indices: q.indices, pal: q.pal, nPal: Math.max(2, q.nPal), cs: ms / 10 };
      previo = new Uint8ClampedArray(d);
    },
    terminar() {
      if (pendiente) escribir(pendiente);
      pendiente = null;
      out.byte(0x3b);
      return out.fin();
    },
    get cuadros() { return cuadros + (pendiente ? 1 : 0); },
  };
}
