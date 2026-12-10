// sw.js — عالمنا: أوفلاين شغال فعلاً (v8)
// اللي اتغير عن النسخة القديمة:
// 1) المكتبات الخارجية (three.js و mqtt) بقت بتتخزن في الكاش، قبل كده مكانت بتتخزن فالعالم مكانش بيفتح أوفلاين.
// 2) الفولباك لملف index.html بقى للتنقّل بس (mode === 'navigate')، قبل كده كان بيرجّع HTML مكان أي ملف JS يفشل.
// 3) كل ملف بيتخزن لوحده، فلو حاجة واحدة فشلت الباقي بيكمّل (قبل كده addAll كان بيفشل التثبيت كله).
const CACHE = 'alamna-virtual-world-v8';
const PREFIX = 'alamna-virtual-world-';
const CORE = [
  './',
  './index.html',
  './game.js',
  './game2.js',
  './game3.js',
  './game4.js',
  './game5.js',
  './install.js',
  './manifest.json',
  './icon.svg'
];
const LIBS = [
  'https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js',
  'https://unpkg.com/mqtt@4.3.7/dist/mqtt.min.js'
];

function isOwnCache(k) { return k.startsWith(PREFIX) && k !== CACHE; }

self.addEventListener('install', (e) => {
  e.waitUntil((async () => {
    const c = await caches.open(CACHE);
    for (const u of CORE) {
      try { await c.add(new Request(u, { cache: 'reload' })); } catch (_) {}
    }
    for (const u of LIBS) {
      try { await c.add(new Request(u, { mode: 'cors' })); } catch (_) {}
    }
    await self.skipWaiting();
  })());
});

self.addEventListener('activate', (e) => {
  e.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter(isOwnCache).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (e) => {
  const req = e.request;
  if (req.method !== 'GET') return;
  e.respondWith((async () => {
    const hit = await caches.match(req, { ignoreSearch: true });
    if (hit) return hit;
    try {
      return await fetch(req);
    } catch (err) {
      if (req.mode === 'navigate') {
        const page = await caches.match('./index.html');
        if (page) return page;
      }
      return Response.error();
    }
  })());
});
