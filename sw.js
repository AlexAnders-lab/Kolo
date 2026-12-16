// Скоро втроём · service worker. A new cache name makes phones fetch the new version and drop the old cache.
const CACHE_NAME = 'kolo-20261215a';
const V = '20261215a-kolo';
const APP_SHELL = ['./', './index.html', './install.html', './manifest.webmanifest', `./style.css?v=${V}`, `./languages.js?v=${V}`, `./topics.js?v=${V}`, `./anims.js?v=${V}`, `./guide.js?v=${V}`, `./app.js?v=${V}`,
  './icons/icon.svg', './icons/icon-192.png', './icons/icon-512.png', './icons/apple-touch-icon.png'];
const PAGES = { '/': './index.html', '/index.html': './index.html', '/install.html': './install.html' };

self.addEventListener('install', event => {
  event.waitUntil(caches.open(CACHE_NAME).then(cache => cache.addAll(APP_SHELL)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', event => {
  event.waitUntil(
    caches.keys()
      .then(keys => Promise.all(keys.filter(key => key !== CACHE_NAME).map(key => caches.delete(key))))
      .then(() => self.clients.claim()),
  );
});

self.addEventListener('fetch', event => {
  const req = event.request;
  const url = new URL(req.url);
  if (req.method !== 'GET' || url.origin !== self.location.origin) return;
  if (req.mode === 'navigate') {
    // Pages: network first so updates show at once; offline falls back to the cached copy of that same page.
    const scope = new URL(self.registration.scope).pathname;
    const rel = '/' + url.pathname.slice(scope.length);
    const page = PAGES[rel];
    if (!page) return;
    event.respondWith(
      fetch(req)
        .then(res => { if (res.ok) { const copy = res.clone(); caches.open(CACHE_NAME).then(c => c.put(page, copy)); } return res; })
        .catch(() => caches.match(page)),
    );
    return;
  }
  // Versioned files: cache first.
  event.respondWith(
    caches.match(req).then(cached => cached || fetch(req).then(res => {
      if (res.ok) { const copy = res.clone(); caches.open(CACHE_NAME).then(c => c.put(req, copy)); }
      return res;
    })),
  );
});
