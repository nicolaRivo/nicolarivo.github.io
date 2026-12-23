// Offline cache for Le note del piano. Bump VERSION when files change.
const VERSION='resources-piano-notes-v1';
const FILES=['./','index.html','fonts.css','manifest.webmanifest','apple-touch-icon.png','icon-192.png','icon-512.png','favicon-32.png','icon.svg',
 'fonts/Archivo-700.woff2','fonts/Archivo-800.woff2','fonts/Inter-400.woff2','fonts/Inter-600.woff2','fonts/Inter-700.woff2',
 'audio/A2.mp3','audio/Ds3.mp3','audio/A3.mp3','audio/Ds4.mp3','audio/A4.mp3','audio/C5.mp3'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(VERSION).then(c=>c.addAll(FILES)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(n=>n.startsWith('resources-piano-notes-')&&n!==VERSION).map(n=>caches.delete(n)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{
  if(e.request.method!=='GET')return;
  // Network first for the page (to get updates), cache first for everything else.
  if(e.request.mode==='navigate'){
    e.respondWith(fetch(e.request).then(r=>{const c=r.clone();caches.open(VERSION).then(x=>x.put('index.html',c));return r}).catch(()=>caches.match('index.html')));
    return;
  }
  e.respondWith(caches.match(e.request).then(r=>r||fetch(e.request)));
});
