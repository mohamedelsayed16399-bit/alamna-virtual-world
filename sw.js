// مسودة service worker محلية — دورة تطوير ثانية في حلقة 2026-11-30_0359 (مشتقة من قائمة ملفات المصدر الحقيقي، لم تُختبر بالتشغيل)
// المشروع: alamna-virtual-world | الكاش: alamna-virtual-world-v2 | CORE من لقطة المصدر الحقيقي (sources/alamna-virtual-world/) فقط
const CACHE = 'alamna-virtual-world-v7';
const PREFIX = 'alamna-virtual-world-';
function isOwnCache(k) { return k.startsWith(PREFIX) && k !== CACHE; }
const CORE = ['./', './index.html', './game.js', './game2.js', './game3.js', './game4.js', './game5.js'];
self.addEventListener('install', (e) => { e.waitUntil(caches.open(CACHE).then((c) => c.addAll(CORE)).then(() => self.skipWaiting())); });
self.addEventListener('activate', (e) => { e.waitUntil(caches.keys().then((keys) => Promise.all(keys.filter(isOwnCache).map((k) => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener('fetch', (e) => { e.respondWith(caches.match(e.request, { ignoreSearch: true }).then((r) => r || fetch(e.request).catch(() => caches.match('./index.html')))); });
// offline fallback: عند فشل الشبكة يُقدَّم index.html من الكاش إن وُجد (offline)
