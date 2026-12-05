/* sw.js — service worker de las clases (modo sin conexión de verdad).
   Se publica en la RAÍZ del sitio (p. ej. https://USUARIO.github.io/clases/sw.js) y cubre todas las clases de ese sitio.
   - HTML de las clases: «red primero». Si hay internet se entrega la versión nueva (y se guarda); si no, la última guardada.
   - Imágenes y demás archivos del mismo sitio: «caché primero».
   - Solo GET del mismo origen. No toca el progreso del estudiante (vive en localStorage, no aquí).
   - Guarda como máximo 30 archivos (una clase pesa ~1,2 MB); al pasarse, borra los más antiguos.
   - La clase le pide guardarse a sí misma con postMessage({tipo:'guardar', url}) y recibe {tipo:'guardado'}. */
const VERSION = 'clases-v41', MAX = 30;

self.addEventListener('install', () => { self.skipWaiting(); });
self.addEventListener('activate', e => e.waitUntil(
  caches.keys().then(ks => Promise.all(ks.filter(k => k.indexOf('clases-') === 0 && k !== VERSION).map(k => caches.delete(k)))).then(() => self.clients.claim())
));

async function guardar(req, res) {
  if (!res || !res.ok || res.type === 'opaque') return;
  const c = await caches.open(VERSION); await c.put(req, res);
  const ks = await c.keys(); for (let i = 0; i < ks.length - MAX; i++) await c.delete(ks[i]);   // los más antiguos primero
}
function sinConexion() {
  return new Response('<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Sin conexión</title><body style="font-family:system-ui;text-align:center;padding:12vh 6vw;background:#1a0b45;color:#fff"><h1>📴 Sin internet</h1><p>Esta clase todavía no está guardada en este equipo. Conéctate una vez y ábrela: la próxima vez funcionará sin internet.</p></body>', { status: 503, headers: { 'Content-Type': 'text/html; charset=utf-8' } });
}
async function redPrimero(req, e) {
  try { const res = await fetch(req); e.waitUntil(guardar(req, res.clone()).catch(() => {})); return res; }
  catch (e) { return (await caches.match(req, { ignoreSearch: true })) || sinConexion(); }
}
async function cachePrimero(req, e) {
  const hit = await caches.match(req); if (hit) return hit;
  const res = await fetch(req); e.waitUntil(guardar(req, res.clone()).catch(() => {})); return res;
}

self.addEventListener('fetch', e => {
  const r = e.request; if (r.method !== 'GET') return;
  const u = new URL(r.url); if (u.origin !== self.location.origin) return;
  e.respondWith(r.mode === 'navigate' || /\.html?$/i.test(u.pathname) ? redPrimero(r, e) : cachePrimero(r, e));
});

self.addEventListener('message', e => {
  const d = e.data; if (!d || d.tipo !== 'guardar' || !d.url) return;
  const u = new URL(d.url, self.location.href); if (u.origin !== self.location.origin) return;
  e.waitUntil(fetch(u.href).then(res => guardar(new Request(u.href), res)).then(() => { if (e.source && e.source.postMessage) e.source.postMessage({ tipo: 'guardado', url: u.href }); }).catch(() => { /* sin red: se guardará en la próxima visita */ }));
});
