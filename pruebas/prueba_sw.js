// Prueba del service worker (sw.js) con un entorno simulado: sin navegador, sin red real.
const fs = require('fs'), vm = require('vm'), path = require('path');
let pasos = 0, fallos = 0; const ok = (c, m) => { pasos++; if (!c) { fallos++; console.log('  ✗ ' + m); } else console.log('  ✅ ' + m); };
const codigo = fs.readFileSync(path.join(__dirname, '..', 'sw.js'), 'utf8');

function entorno() {
  const L = {}, almacen = new Map(), net = { activa: true, llamadas: [], contenido: {} }, msgs = [];
  const cache = { put: async (r, res) => { almacen.set(r.url || r, res); }, keys: async () => [...almacen.keys()].map(u => ({ url: u })), delete: async r => { almacen.delete(r.url || r); } };
  const caches = { open: async () => cache, keys: async () => ['clases-v1', 'otra-cosa', 'clases-v41'], delete: async k => { caches.borradas.push(k); }, borradas: [], match: async r => { const u = r.url || r; const k = [...almacen.keys()].find(x => x === u || x.split('?')[0] === String(u).split('?')[0]); return k ? almacen.get(k) : undefined; } };
  const self = { addEventListener: (t, f) => { L[t] = f; }, skipWaiting: () => { self.saltado = true; }, clients: { claim: async () => { self.reclamado = true; } }, location: { href: 'https://luis.github.io/clases/sw.js', origin: 'https://luis.github.io' } };
  const fetch = async r => { const u = r.url || r; net.llamadas.push(u); if (!net.activa) throw new Error('sin red'); return { ok: true, type: 'basic', url: u, clone() { return this; }, _c: net.contenido[u] || 'x' }; };
  class Request { constructor(u) { this.url = u; this.method = 'GET'; } }
  const ctx = { self, caches, fetch, Request, Response: class { constructor(b, o) { this.body = b; this.status = (o && o.status) || 200; this.ok = this.status < 400; } }, URL, Promise, Math };
  vm.runInNewContext(codigo, ctx);
  return { L, almacen, net, caches, self, msgs };
}
const pedir = async (E, url, extra = {}) => { let p; const pend = []; E.L.fetch({ request: Object.assign({ url, method: 'GET', mode: 'navigate' }, extra), respondWith: x => { p = x; }, waitUntil: x => pend.push(x) }); const r = await p; await Promise.all(pend); return r; };

(async () => {
  console.log('T-SW · service worker de las clases');
  let E = entorno();
  ok(typeof E.L.install === 'function' && typeof E.L.fetch === 'function' && typeof E.L.activate === 'function' && typeof E.L.message === 'function', 'registra install, activate, fetch y message');
  E.L.install(); ok(E.self.saltado === true, 'install activa el nuevo SW enseguida');
  let esp; E.L.activate({ waitUntil: p => { esp = p; } }); await esp; ok(E.caches.borradas.join() === 'clases-v1' && E.self.reclamado, 'activate borra cachés viejas de clases (y solo esas) y toma el control');
  // HTML: red primero y se guarda
  const u = 'https://luis.github.io/clases/plantilla/ejemplos/mat4.html?est=ana';
  let r = await pedir(E, u); ok(r._c === 'x' && E.almacen.size === 1, 'con internet entrega la clase y la guarda');
  // sin red: sale la guardada (ignorando ?est=)
  E.net.activa = false; r = await pedir(E, 'https://luis.github.io/clases/plantilla/ejemplos/mat4.html?est=luis'); ok(r && r._c === 'x', 'sin internet abre la clase guardada aunque cambie el ?est=');
  r = await pedir(E, 'https://luis.github.io/clases/otra.html'); ok(r.status === 503 && /Sin internet/.test(r.body), 'sin internet y sin copia muestra una página amable (503), no un error del navegador');
  // otros orígenes y métodos no se tocan
  let tocado = false; E.L.fetch({ request: { url: 'https://api.externa.com/x', method: 'GET', mode: 'cors' }, respondWith: () => { tocado = true; }, waitUntil() {} }); ok(!tocado, 'no intercepta otros sitios');
  tocado = false; E.L.fetch({ request: { url: 'https://luis.github.io/clases/guardar', method: 'POST', mode: 'cors' }, respondWith: () => { tocado = true; } }); ok(!tocado, 'no intercepta POST');
  // tope de 30 archivos
  E = entorno(); for (let i = 0; i < 35; i++) await pedir(E, 'https://luis.github.io/clases/c' + i + '.html');
  ok(E.almacen.size === 30 && ![...E.almacen.keys()].some(k => k.endsWith('/c0.html')) && [...E.almacen.keys()].some(k => k.endsWith('/c34.html')), 'guarda como máximo 30 archivos y borra los más antiguos');
  // imágenes: caché primero
  E = entorno(); await pedir(E, 'https://luis.github.io/clases/img/a.png', { mode: 'no-cors' }); const n1 = E.net.llamadas.length; await pedir(E, 'https://luis.github.io/clases/img/a.png', { mode: 'no-cors' }); ok(E.net.llamadas.length === n1, 'las imágenes ya guardadas no vuelven a pedirse a la red');
  // mensaje «guardar»
  E = entorno(); let enviados = []; let w; E.L.message({ data: { tipo: 'guardar', url: 'https://luis.github.io/clases/plantilla/ejemplos/x.html' }, source: { postMessage: m => enviados.push(m) }, waitUntil: p => { w = p; } }); await w;
  ok(E.almacen.size === 1 && enviados[0] && enviados[0].tipo === 'guardado', 'la clase puede pedir guardarse y recibe la confirmación');
  w = null; E.L.message({ data: { tipo: 'guardar', url: 'https://otro.com/x.html' }, source: { postMessage: m => enviados.push(m) }, waitUntil: p => { w = p; } }); ok(!w && E.almacen.size === 1, 'rechaza guardar páginas de otros sitios');
  console.log(`\n${pasos - fallos}/${pasos} comprobaciones OK`); process.exit(fallos ? 1 : 0);
})();
