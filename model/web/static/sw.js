// literally nothing: app shell cache. network first (so updates arrive), cache when offline.
const CACHE = "ln-__VERSION__";
const SHELL = ["./", "app.js", "styles.css", "manifest.webmanifest", "icons/icon-192.png",
  "fonts/instrument-serif-latin-400-italic.woff2", "fonts/inter-latin-200-normal.woff2", "fonts/inter-latin-300-normal.woff2", "fonts/inter-latin-400-normal.woff2"];
self.addEventListener("install", e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(SHELL)).then(() => self.skipWaiting())); });
self.addEventListener("activate", e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener("fetch", e => {
  const r = e.request; if (r.method !== "GET" || new URL(r.url).origin !== location.origin) return;
  e.respondWith(fetch(r).then(res => { if (res.ok) { const copy = res.clone(); caches.open(CACHE).then(c => c.put(r, copy)); } return res; })
    .catch(() => caches.match(r, { ignoreSearch: true }).then(m => m || (r.mode === "navigate" ? caches.match("./") : Response.error()))));
});
