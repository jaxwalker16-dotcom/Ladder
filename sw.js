// Network first, so updates show right away; the saved copy is used only when offline.
const C="ladder-v1";
self.addEventListener("install",e=>self.skipWaiting());
self.addEventListener("activate",e=>e.waitUntil(self.clients.claim()));
self.addEventListener("fetch",e=>{const r=e.request;if(r.method!="GET"||r.url.includes("version.json")||r.url.includes("firestore.googleapis.com")||r.url.includes("identitytoolkit")||r.url.includes("securetoken"))return;
  e.respondWith(fetch(r).then(res=>{if(res.ok||res.type=="opaque"){const c=res.clone();caches.open(C).then(x=>x.put(r,c))}return res}).catch(()=>caches.match(r,{ignoreSearch:true})))});
