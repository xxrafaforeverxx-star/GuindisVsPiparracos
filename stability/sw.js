"use strict";
const CACHE = __CACHE__;
const FILES = __FILES__;
const scope = new URL(self.registration.scope);
const urlFor = p => new URL(p, scope).href;
const shell = urlFor("index.html");
const resources = new Set(FILES.map(urlFor));

self.addEventListener("install", event => {
  event.waitUntil((async () => {
    const cache = await caches.open(CACHE);
    try {
      // Bypass the HTTP cache: a release must contain one coherent set of files.
      await cache.addAll(FILES.map(p => new Request(urlFor(p), {cache:"reload"})));
    } catch (error) {
      await caches.delete(CACHE);
      throw error;
    }
  })());
});
// Do not force takeover: finish the current session on its own cached release.
self.addEventListener("activate", event => {
  event.waitUntil((async () => {
    const names = await caches.keys();
    await Promise.all(names.filter(n=>n.startsWith("guindis-")&&n!==CACHE).map(n=>caches.delete(n)));
    await self.clients.claim();
  })());
});
self.addEventListener("fetch", event => {
  const request = event.request;
  if (request.method !== "GET") return;
  const url = new URL(request.url);
  if (url.origin !== scope.origin || !url.pathname.startsWith(scope.pathname)) return;
  if (request.mode === "navigate") {
    const normal = url.pathname===scope.pathname || url.pathname===scope.pathname+"index.html" || url.pathname===scope.pathname+"menu-272.html";
    if (!normal) return;
    event.respondWith(caches.open(CACHE).then(async cache => (await cache.match(shell)) || fetch(request)));
  } else if (resources.has(url.href)) {
    event.respondWith(caches.open(CACHE).then(async cache => (await cache.match(request)) || fetch(request)));
  }
});
