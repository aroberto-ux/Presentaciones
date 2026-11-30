const u = { uid: 'u_prueba', displayName: 'Prueba' };
export function getAuth(){ return { currentUser: u }; }
export function onAuthStateChanged(a, cb){ setTimeout(()=>cb(u)); return ()=>{}; }
export async function signInAnonymously(){ return { user: u }; }
export async function signInWithPopup(){ return { user: u }; }
export class GoogleAuthProvider {}
export async function signOut(){}
