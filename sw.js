// sw.js — عالمنا: أوفلاين شغال + التحديثات بتوصل (v9)
// اللي اتغير:
// 1) المكتبات الخارجية (three.js و mqtt) بتتخزن في الكاش — قبل كده العالم مكانش بيفتح أوفلاين.
// 2) الفولباك لـ index.html بقى للتنقّل بس، مش لأي ملف JS يفشل.
// 3) كل ملف بيتخزن لوحده، فلو واحد فشل الباقي بيكمّل.
// 4) الصفحة بقت network-first: أي تحديث بيوصل من أول زيارة، والكاش بديل لما النت يقطع.
const CACHE = 'alamna-virtual-world-v9';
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
  const url = new URL(req.url);
  const sameOrigin = url.origin === self.location.origin;

  // الصفحة: نجرب الشبكة الأول (عشان التحديثات)، والكاش بديل
  if (req.mode === 'navigate') {
    e.respondWith((async () => {
      try {
        const fresh = await fetch(req);
        const c = await caches.open(CACHE);
        c.put('./index.html', fresh.clone());
        return fresh;
      } catch (_) {
        const hit = await caches.match('./index.html');
        return hit || Response.error();
      }
    })());
    return;
  }

  // ملفات الموقع: من الكاش فورًا + تحديث في الخلفية
  if (sameOrigin) {
    e.respondWith((async () => {
      const hit = await caches.match(req, { ignoreSearch: true });
      const net = fetch(req).then((res) => {
        if (res && res.ok) caches.open(CACHE).then((c) => c.put(req, res.clone()));
        return res;
      }).catch(() => null);
      return hit || (await net) || Response.error();
    })());
    return;
  }

  // المكتبات الخارجية: من الكاش، وإلا الشبكة
  e.respondWith((async () => {
    const hit = await caches.match(req, { ignoreSearch: true });
    if (hit) return hit;
    try { return await fetch(req); } catch (_) { return Response.error(); }
  })());
});
