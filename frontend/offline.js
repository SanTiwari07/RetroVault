const cacheName="retrovault-v3-"+self.registration.scope;
self.addEventListener("install",event=>event.waitUntil((async()=>{
 const cache=await caches.open(cacheName);await cache.addAll(["./","style.css","app.js","jsnes.js","catalog.json","manifest.json","icon.png"]);
 const games=await (await cache.match("catalog.json")).json();
 for(const game of games){await cache.add("rom/"+game.sha256);if(game.art)await cache.add(game.art)}
 await self.skipWaiting();
})()));
self.addEventListener("activate",event=>event.waitUntil(self.clients.claim()));
self.addEventListener("fetch",event=>{
 if(event.request.method!=="GET" || !event.request.url.startsWith(self.registration.scope) || event.request.url.includes("/state/"))return;
 event.respondWith((async()=>{const cache=await caches.open(cacheName);try{const r=await fetch(event.request);if(r.ok)await cache.put(event.request,r.clone());return r}catch{const r=await cache.match(event.request);return r||Response.error()}})());
});
