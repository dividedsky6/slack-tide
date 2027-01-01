const V='shell-70e22b8a',FILES=['./','index.html','manifest.webmanifest','icon-180.png','icon-192.png','icon-512.png','fonts/serif-400.woff2','fonts/serif-700.woff2','fonts/sans-400.woff2','fonts/sans-700.woff2'];
self.addEventListener('install',e=>{self.skipWaiting();e.waitUntil(caches.open(V).then(c=>c.addAll(FILES.map(f=>new Request(f,{cache:'reload'})))))});
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(n=>n!==V&&n!=='tapes').map(n=>caches.delete(n)))).then(()=>clients.claim())));
/* the page itself looks after the recordings; this only makes sure the app opens with no signal */
self.addEventListener('fetch',e=>{const u=new URL(e.request.url);if(e.request.method!=='GET'||u.origin!==location.origin||u.pathname.includes('/p/'))return;
  if(e.request.mode==='navigate'){e.respondWith((async()=>{try{const r=await Promise.race([fetch(e.request),new Promise((_,n)=>setTimeout(n,3500))]);if(r.ok){(await caches.open(V)).put('index.html',r.clone());return r}throw 0}catch{return(await caches.match('index.html'))||Response.error()}})());return}
  e.respondWith(caches.match(e.request,{ignoreSearch:true}).then(h=>h||fetch(e.request)))});
