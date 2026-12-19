"use strict";
const CACHE = __CACHE__;
const FILES = __FILES__;
const scope = new URL(self.registration.scope);
const urlFor = p => new URL(p, scope).href;
// Cloudflare Pages redirects index.html to the canonical directory URL.
const shell = urlFor("./");
const resources = new Set(FILES.map(urlFor));

self.addEventListener("install", event => {
  event.waitUntil((async () => {
    const cache = await caches.open(CACHE);
    try {
      // Only canonical URLs; fail instead of storing a redirected shell.
      await cache.addAll(FILES.map(p => new Request(urlFor(p), {cache:"reload",redirect:"error"})));
      const entry = await cache.match(shell);
      if (!entry || !entry.ok || entry.redirected) throw new Error("Invalid app shell");
      // One-time recovery for affected V2.26.0 clients; future updates wait normally.
      const names = await caches.keys();
      if (self.registration.active && names.some(n => n.startsWith("guindis-v2.26.0-"))) {
        await self.skipWaiting();
      }
    } catch (error) {
      await caches.delete(CACHE);
      throw error;
    }
  })());
});
self.addEventListener("activate", event => {
  event.waitUntil((async () => {
    const names = await caches.keys();
    await Promise.all(names.filter(n=>n.startsWith("guindis-")&&n!==CACHE).map(n=>caches.delete(n)));
    await self.clients.claim();
  })());
});
// A new Response deliberately drops the URL/redirect metadata that WebKit
// rejects on a navigation. Keep response security headers and the HTML body.
function navigationResponse(response) {
  const headers = new Headers(response.headers);
  headers.delete("Content-Length");
  headers.delete("Content-Encoding");
  return new Response(response.body,{status:response.status,statusText:response.statusText,headers});
}
self.addEventListener("fetch", event => {
  const request = event.request;
  if (request.method !== "GET") return;
  const url = new URL(request.url);
  if (url.origin !== scope.origin || !url.pathname.startsWith(scope.pathname)) return;
  if (request.mode === "navigate") {
    const normal = url.pathname===scope.pathname || url.pathname===scope.pathname+"index.html" || url.pathname===scope.pathname+"menu-272.html" || url.pathname===scope.pathname+"menu-272";
    if (!normal) return;
    event.respondWith(caches.open(CACHE).then(async cache => {
      const entry=await cache.match(shell);
      return entry && entry.ok ? navigationResponse(entry) : fetch(request);
    }));
  } else if (resources.has(url.href)) {
    event.respondWith(caches.open(CACHE).then(async cache => (await cache.match(request)) || fetch(request)));
  }
});
