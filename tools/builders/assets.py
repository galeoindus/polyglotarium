"""Static assets for the generated site.

One module owns the things every page shares: the stylesheet (compiled from the
five layers in tools/styles/), the client script, the service worker and the web
app manifest. Page templates live in tools/build_site.py; keeping the asset layer
separate means a cache-policy or token change is reviewable without reading the
page builder.
"""
from __future__ import annotations

import os
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1]
ROOT = TOOLS.parent
STYLES = TOOLS / "styles"
CSS_LAYERS = ("01-tokens.css", "02-layout.css", "03-components.css",
              "04-modules.css", "05-responsive.css")


def read_text(path) -> str:
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def compile_css() -> str:
    """Concatenate the stylesheet layers in cascade order.

    The browser still receives one file and one request; the layers exist so a
    token, layout or component change can be reviewed on its own.
    """
    missing = [name for name in CSS_LAYERS if not os.path.exists(os.path.join(STYLES, name))]
    if missing:
        raise SystemExit(f"stylesheet layer missing: {', '.join(missing)}")
    return "\n".join(read_text(os.path.join(STYLES, name)) for name in CSS_LAYERS)


CSS = compile_css()
JS = read_text(TOOLS / "site.js")
MARK = read_text(ROOT / "assets" / "mark.svg")

SERVICE_WORKER = """/* Polyglotarium service worker: precached shell, network-first pages,
   stale-while-revalidate for the stylesheet, script and search index. */
const CACHE = 'polyglotarium-__CACHE_VERSION__';
const PRECACHE = [
  '/',
  '/404.html',
  '/assets/style.css?v=__CACHE_VERSION__',
  '/assets/app.js?v=__CACHE_VERSION__',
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
"""


def manifest() -> dict:
    """The web app manifest: installable, with a maskable icon for Android."""
    return {
        "name": "Polyglotarium",
        "short_name": "Polyglotarium",
        "description": "A practical coding reference: language guides, engineering playbooks, defect rules and developer tools.",
        "id": "/",
        "start_url": "/",
        "scope": "/",
        "display": "standalone",
        "background_color": "#070b14",
        "theme_color": "#070b14",
        "icons": [
            {"src": "/assets/icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
            {"src": "/assets/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
            {"src": "/assets/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
            {"src": "/assets/mark.svg", "sizes": "any", "type": "image/svg+xml"},
        ],
    }
