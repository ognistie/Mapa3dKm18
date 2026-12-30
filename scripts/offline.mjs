import { writeFileSync, readdirSync, readFileSync } from "node:fs";
import { createHash } from "node:crypto";
const paths = readdirSync("dist", { recursive: true, withFileTypes: true })
  .filter((e) => e.isFile())
  .map((e) => (e.parentPath + "/" + e.name).replaceAll("\\", "/").slice(5))
  .filter(
    // leve/ tem 75 MB e chega por quadra, conforme se anda: guardar tudo na primeira visita travaria a página.
    (p) => !["sw.js", "monitor.json"].includes(p) && !p.endsWith(".blend") && !p.startsWith("leve/"),
  );
const hash = createHash("sha256");
for (const p of paths.sort()) hash.update(p).update(readFileSync("dist/" + p));
writeFileSync(
  "dist/sw.js",
  `
const prefix='km18-offline-',cacheId=prefix+'${hash.digest("hex").slice(0, 14)}', files=${JSON.stringify(paths)}
self.addEventListener('install',e=>e.waitUntil(caches.open(cacheId).then(c=>c.addAll(files.map(p=>new Request(p,{cache:'reload'}))))))
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(k=>k.startsWith(prefix)&&k!==cacheId).map(k=>caches.delete(k)))).then(()=>self.clients.claim())))
self.addEventListener('fetch',e=>{
 const r=e.request
 if(r.method!=='GET'||!r.url.startsWith(self.registration.scope))return
 const name=r.mode==='navigate'?'index.html':r.url.slice(self.registration.scope.length)
 if(!files.includes(name))return
 e.respondWith(caches.open(cacheId).then(c=>c.match(name)).then(v=>v||fetch(r)))
})`,
);
