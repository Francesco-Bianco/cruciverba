const CACHE='cruciverba-v2';
const FILES=['./','index.html','manifest.webmanifest','icon-180.png','icon-192.png','icon-512.png'];
// scarica tutti i file dalla rete (non dalla cache HTTP); se uno manca non tocca la copia esistente
async function download(){
  const rs=await Promise.all(FILES.map(f=>fetch(new Request(f,{cache:'reload'})).then(r=>{if(!r.ok)throw new Error(f+' '+r.status);return [f,r]})));
  const c=await caches.open(CACHE);
  for(const [f,r] of rs)await c.put(f,r);
  for(const k of await caches.keys())if(k!==CACHE)await caches.delete(k);
}
async function ready(){const c=await caches.open(CACHE);for(const f of FILES)if(!(await c.match(f)))return false;return true}
self.addEventListener('install',e=>{e.waitUntil(download().then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==CACHE).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{if(e.request.method!=='GET')return;e.respondWith(caches.match(e.request,{ignoreSearch:true}).then(r=>r||fetch(e.request).catch(()=>caches.match('index.html'))))});
self.addEventListener('message',e=>{
  const d=e.data||{},port=e.ports&&e.ports[0];if(!port)return;
  if(d.type==='status')e.waitUntil(ready().then(ok=>port.postMessage({ready:ok,version:CACHE.replace('cruciverba-','')})));
  if(d.type==='refresh')e.waitUntil(download().then(()=>port.postMessage({ok:true}),err=>port.postMessage({ok:false,error:String(err)})));
});
