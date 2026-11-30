const DOCS = new Map(); const SUBS = new Set();
window.__fs = { DOCS, commits: [], orden: [] };
const BORRAR = { __borrar: true };
export const deleteField = () => BORRAR;
export const initializeFirestore = () => ({});
export const getFirestore = () => ({});
export const persistentLocalCache = () => ({}); export const persistentMultipleTabManager = () => ({});
const rid = () => Math.random().toString(36).slice(2, 12);
export function collection(base, ...seg){ const pre = base && base.path ? base.path + '/' : ''; return { tipo:'col', path: pre + seg.join('/') }; }
export function doc(base, ...seg){
  if (base && base.tipo === 'col') { const id = seg.length ? seg.join('/') : rid(); return { tipo:'doc', path: base.path + '/' + id, id: id.split('/').pop() }; }
  const p = seg.join('/'); return { tipo:'doc', path: p, id: p.split('/').pop() };
}
export const orderBy = (c) => ({ orderBy: c }); export const limit = (n) => ({ limit: n });
export function query(col, ...cs){ return { ...col, cs }; }
// Límite "real" independiente de la estimación de la app: 2 KB por campo hoja
// de índice aprox. + bytes del JSON, tope 10 MiB.
function pesoReal(o){ let t = JSON.stringify(o).length; const r=(v)=>{ if (v && typeof v==='object') Object.values(v).forEach(r); else t += 2*Math.min(String(v).length,1500)+64; }; r(o); return t; }
function aplicar(path, data, merge){
  if (data === null) DOCS.delete(path);
  else if (merge) { const o = structuredClone(DOCS.get(path)); for (const [k,v] of Object.entries(data)) { const ks=k.split('.'); let x=o; ks.slice(0,-1).forEach(s=>x=x[s]??={}); if (v===BORRAR) delete x[ks.at(-1)]; else x[ks.at(-1)]=v; } DOCS.set(path,o); }
  else DOCS.set(path, structuredClone(data));
  window.__fs.orden.push((data===null?'del ':'set ')+path.split('/').length);
  queueMicrotask(notificar);
}
function snapDoc(path){ const d = DOCS.get(path); return { id: path.split('/').pop(), exists: () => !!d, data: () => d && structuredClone(d), ref: { tipo:'doc', path, id: path.split('/').pop() } }; }
function resolver(q){
  if (q.tipo === 'doc') return snapDoc(q.path);
  const pre = q.path + '/'; let docs = [...DOCS.keys()].filter(k => k.startsWith(pre) && !k.slice(pre.length).includes('/')).map(snapDoc);
  for (const c of q.cs || []) { if (c.orderBy) docs.sort((a,b)=> (a.data()[c.orderBy] > b.data()[c.orderBy] ? 1 : -1) * (c.orderBy==='actualizado'?-1:1)); if (c.limit) docs = docs.slice(0, c.limit); }
  return { docs, empty: !docs.length };
}
function notificar(){ SUBS.forEach(s => s.cb(resolver(s.q))); }
export function onSnapshot(q, cb){ const s = { q, cb }; SUBS.add(s); setTimeout(()=>cb(resolver(q))); return () => SUBS.delete(s); }
export async function getDocs(q){ return resolver(q); }
export async function getDoc(r){ return snapDoc(r.path); }
export async function setDoc(r, d){ aplicar(r.path, d); }
export async function updateDoc(r, d){ if (!DOCS.has(r.path)) throw new Error('not-found'); aplicar(r.path, d, true); }
export async function deleteDoc(r){ aplicar(r.path, null); }
export function writeBatch(){
  const ops = [];
  return { set(r,d){ ops.push([r.path,d]); }, delete(r){ ops.push([r.path,null]); }, update(r,d){ ops.push([r.path,d,true]); },
    async commit(){ const peso = ops.reduce((t,[,d])=>t+(d?pesoReal(d):100),0); window.__fs.commits.push({ n: ops.length, MB: +(peso/1048576).toFixed(2) });
      await new Promise(r=>setTimeout(r,30));
      if (peso > 10*1048576 || ops.length > 500) throw new Error('Transaction too big. Decrease transaction size.');
      ops.forEach(([p,d,m])=>aplicar(p,d,m)); } };
}
