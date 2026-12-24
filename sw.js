// رحلة عمر — العمل بدون إنترنت
// الصفحة نفسها: من الشبكة أولًا ثم المخزّن. باقي الملفات (الخطوط، الخريطة، الصور التي فُتحت): من المخزّن أولًا.
// بيانات الدول d/*.json: تديرها الصفحة نفسها (load_addon.html) في مخزن rahhal-data، فلا نلمسها هنا.
const V = "rahhal-v10", IMG = "rahhal-img", DATA = "rahhal-data";
const SHELL = ["./", "index.html", "icon.svg", "icon.png", "manifest.json",
  "https://unpkg.com/leaflet@1.9.4/dist/leaflet.css", "https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"];
const RUNTIME = /^(https:\/\/(unpkg\.com|fonts\.googleapis\.com|fonts\.gstatic\.com|upload\.wikimedia\.org|thumb\.wikimedia\.org|[abc]\.tile\.openstreetmap\.org))/;
const MAX = 600;

self.addEventListener("install", e => {
  e.waitUntil(caches.open(V).then(c => Promise.allSettled(SHELL.map(u => c.add(u)))).then(() => self.skipWaiting()));
});
self.addEventListener("activate", e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => ![V, IMG, DATA].includes(k)).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
async function trim(c) {
  const ks = await c.keys();
  for (let i = 0; i < ks.length - MAX; i++) await c.delete(ks[i]);
}
self.addEventListener("fetch", e => {
  const r = e.request;
  if (r.method !== "GET") return;
  const u = new URL(r.url);
  if (u.origin === location.origin && /\/d\/[^/]+\.json$/.test(u.pathname)) return;
  if (r.mode === "navigate" || (u.origin === location.origin && /\/(index\.html)?$/.test(u.pathname))) {
    e.respondWith(fetch(r).then(res => { if (res.ok) { const cp = res.clone(); caches.open(V).then(c => c.put("index.html", cp)); } return res; })
      .catch(() => caches.match("index.html")));
    return;
  }
  if (u.origin === location.origin || RUNTIME.test(r.url)) {
    e.respondWith(caches.match(r).then(hit => hit || fetch(r).then(res => {
      if (res.ok || res.type === "opaque") { const cp = res.clone(); caches.open(IMG).then(c => c.put(r, cp).then(() => trim(c))); }
      return res;
    })));
  }
});
