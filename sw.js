// Caches the game so the Quest app opens fast and keeps working on a flaky connection.
const CACHE = 'canopywar-v14';
const FILES = ['./', './index.html', './manifest.webmanifest', './lib/three.module.js', './lib/addons/utils/BufferGeometryUtils.js', './lib/peerjs.min.js', './icons/icon-192.png', './icons/icon-512.png', ...['grass','mud','stone','wood','bark','leaf','cloth','fur','skin'].map(k => './lib/tex/' + k + '.jpg')];
self.addEventListener('install', e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES)).then(() => self.skipWaiting())); });
self.addEventListener('activate', e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET' || new URL(e.request.url).origin !== location.origin) return;
  // network first so updates arrive, cache when offline
  e.respondWith(fetch(e.request).then(r => { const c = r.clone(); caches.open(CACHE).then(x => x.put(e.request, c)); return r; }).catch(() => caches.match(e.request)));
});
