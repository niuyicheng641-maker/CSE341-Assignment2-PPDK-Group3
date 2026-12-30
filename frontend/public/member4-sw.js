/* Only immutable first-party Vite built assets, never API/HTML, credentials or
 * learner data. Already-open activities can save to IndexedDB in dev and prod.
 * This worker does not provide offline login/navigation or background auth. */
const CACHE = "ppdk-static-member4-v1";
self.addEventListener("install", () => self.skipWaiting());
self.addEventListener("activate", event => event.waitUntil((async () => {
  for (const key of await caches.keys()) {
    if (key.startsWith("ppdk-static-member4-") && key !== CACHE) await caches.delete(key);
  }
  await self.clients.claim();
})()));
self.addEventListener("fetch", event => {
  const req = event.request;
  const url = new URL(req.url);
  if (req.method !== "GET" || url.origin !== self.location.origin ||
      !url.pathname.startsWith("/assets/") || !/\.[a-zA-Z0-9]+$/.test(url.pathname) ||
      !["script","style","image","font"].includes(req.destination)) return;
  event.respondWith((async () => {
    const cache = await caches.open(CACHE);
    const cached = await cache.match(req);
    if (cached) return cached;
    const res = await fetch(req);
    if (res.ok && res.type === "basic") await cache.put(req, res.clone());
    return res;
  })());
});
