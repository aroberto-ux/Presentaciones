// Empaquetador ZIP mínimo (método "store", sin compresión): los PNG ya vienen comprimidos.
// Los archivos repetidos pueden compartir el mismo Blob; el CRC se calcula una sola vez por Blob.

const TABLA = (() => {
  const t = new Uint32Array(256);
  for (let n = 0; n < 256; n++) {
    let c = n;
    for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
    t[n] = c >>> 0;
  }
  return t;
})();

function crc32(bytes) {
  let c = 0xffffffff;
  for (let i = 0; i < bytes.length; i++) c = TABLA[(c ^ bytes[i]) & 0xff] ^ (c >>> 8);
  return (c ^ 0xffffffff) >>> 0;
}

const texto = new TextEncoder();

/** Crea un ZIP. agregar(nombre, blob) y luego terminar() → Blob application/zip. */
export function crearZip() {
  const partes = [];
  const central = [];
  const crcs = new WeakMap();
  let offset = 0;
  const ahora = new Date();
  const hora = (ahora.getHours() << 11) | (ahora.getMinutes() << 5) | (ahora.getSeconds() >> 1);
  const fecha = ((ahora.getFullYear() - 1980) << 9) | ((ahora.getMonth() + 1) << 5) | ahora.getDate();

  async function agregar(nombre, blob) {
    if (typeof blob === 'string') blob = new Blob([blob], { type: 'text/plain' });
    let crc = crcs.get(blob);
    if (crc === undefined) {
      crc = crc32(new Uint8Array(await blob.arrayBuffer()));
      crcs.set(blob, crc);
    }
    const nom = texto.encode(nombre);
    const tam = blob.size;
    if (offset + tam > 0xfffffff0) throw new Error('El ZIP pasaría de 4 GB; exporta en un tamaño menor.');
    const loc = new DataView(new ArrayBuffer(30));
    loc.setUint32(0, 0x04034b50, true);
    loc.setUint16(4, 20, true);        // versión necesaria
    loc.setUint16(6, 0x0800, true);    // nombres en UTF-8
    loc.setUint16(8, 0, true);         // store
    loc.setUint16(10, hora, true);
    loc.setUint16(12, fecha, true);
    loc.setUint32(14, crc, true);
    loc.setUint32(18, tam, true);
    loc.setUint32(22, tam, true);
    loc.setUint16(26, nom.length, true);
    loc.setUint16(28, 0, true);
    partes.push(loc.buffer, nom, blob);
    const cen = new DataView(new ArrayBuffer(46));
    cen.setUint32(0, 0x02014b50, true);
    cen.setUint16(4, 20, true);
    cen.setUint16(6, 20, true);
    cen.setUint16(8, 0x0800, true);
    cen.setUint16(10, 0, true);
    cen.setUint16(12, hora, true);
    cen.setUint16(14, fecha, true);
    cen.setUint32(16, crc, true);
    cen.setUint32(20, tam, true);
    cen.setUint32(24, tam, true);
    cen.setUint16(28, nom.length, true);
    cen.setUint32(42, offset, true);
    central.push(cen.buffer, nom);
    offset += 30 + nom.length + tam;
  }

  function terminar() {
    const n = central.length / 2;
    if (n > 0xffff) throw new Error('Demasiados archivos para un ZIP simple.');
    const tamCentral = central.reduce((t, p) => t + (p.byteLength ?? p.length), 0);
    const fin = new DataView(new ArrayBuffer(22));
    fin.setUint32(0, 0x06054b50, true);
    fin.setUint16(8, n, true);
    fin.setUint16(10, n, true);
    fin.setUint32(12, tamCentral, true);
    fin.setUint32(16, offset, true);
    return new Blob([...partes, ...central, fin.buffer], { type: 'application/zip' });
  }

  return { agregar, terminar };
}
