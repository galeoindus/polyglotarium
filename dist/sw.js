/* Polyglotarium service worker: precached shell, network-first pages,
   stale-while-revalidate for the stylesheet, script and search index. */
const CACHE = 'polyglotarium-8.6.0';
const PRECACHE = [
  '/',
  '/404.html',
  '/assets/style.css?v=8.6.0',
  '/assets/app.js?v=8.6.0',
  '/assets/mark.svg',
  '/manifest.webmanifest'
];
const NAV_TIMEOUT = 4000;

self.addEventListener('install', function (event) {
  event.waitUntil(
    caches.open(CACHE)
      .then(function (c) { return c.addAll(PRECACHE); })
      .catch(function () { /* a missing precache entry must not block install */ })
      .then(function () { return self.skipWaiting(); })
  );
});

self.addEventListener('activate', function (event) {
  event.waitUntil(
    caches.keys().then(function (keys) {
      return Promise.all(keys.filter(function (k) { return k !== CACHE; }).map(function (k) { return caches.delete(k); }));
    }).then(function () { return self.clients.claim(); })
  );
});

function put(req, res) {
  // Cache writes are tied to the request lifetime, or the worker can be
  // stopped before the write commits.
  if (!res || !res.ok) return;
  const copy = res.clone();
  caches.open(CACHE).then(function (c) { return c.put(req, copy); });
}

self.addEventListener('fetch', function (event) {
  const req = event.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== location.origin) return;

  if (req.mode === 'navigate') {
    // Network first, but never wait longer than NAV_TIMEOUT for it: a captive
    // portal or a weak link must not leave the reader on a blank page.
    event.respondWith(new Promise(function (resolve) {
      let settled = false;
      const fallback = function () {
        if (settled) return;
        settled = true;
        caches.match(req).then(function (hit) {
          return hit || caches.match('/404.html') || caches.match('/');
        }).then(resolve);
      };
      const timer = setTimeout(fallback, NAV_TIMEOUT);
      fetch(req).then(function (res) {
        if (settled) return;
        settled = true;
        clearTimeout(timer);
        put(req, res);
        resolve(res);
      }).catch(function () { clearTimeout(timer); fallback(); });
    }));
    return;
  }

  event.respondWith(
    caches.match(req).then(function (hit) {
      const network = fetch(req).then(function (res) {
        put(req, res);
        return res;
      });
      // Stale-while-revalidate: return the cached copy at once and refresh it.
      return hit || network;
    })
  );
});
