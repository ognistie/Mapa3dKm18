import {chromium} from 'playwright'
import {mkdirSync,writeFileSync} from 'node:fs'
const dir='artifacts/'+(process.argv[2]||'pilot')
mkdirSync(dir,{recursive:true})
const b=await chromium.launch()
try {
const page=await b.newPage({viewport:{width:1280,height:800},deviceScaleFactor:1})
const errors=[]
page.on('pageerror',e=>errors.push(e.message))
page.on('console',m=>{if(m.text().includes('Shader Error'))errors.push(m.text())})
const shot=name=>page.screenshot({path:dir+'/'+name+'.jpg',quality:94})
await page.goto('http://127.0.0.1:5173/')
const select=page.getByLabel('Escolher rua do KM 18')
await select.waitFor()
await page.waitForTimeout(2800)
await shot('bairro')
const start=Date.now()
await select.selectOption({label:'Rua Alexandre Baptistone'})
const c=page.locator('canvas[data-clip=Idle]')
await c.waitFor({timeout:60000})
const load=Date.now()-start
await page.waitForTimeout(5000)
await shot('rua')
await c.focus()
await page.keyboard.down('w')
const data=await page.evaluate(async()=>{
 const canvas=document.querySelector('canvas[data-clip]')
 const gl=canvas.getContext('webgl2'),ext=gl.getExtension('WEBGL_debug_renderer_info')
 const times=[]
 const start=performance.now()
 let last=start
 while(last-start<8500){await new Promise(requestAnimationFrame);const t=performance.now();times.push(t-last);last=t}
 times.sort((a,b)=>a-b)
 return {gpu:ext&&gl.getParameter(ext.UNMASKED_RENDERER_WEBGL),fps:1000*times.length/(last-start),median:times[Math.floor(times.length/2)],p95:times[Math.floor(times.length*.95)],max:times.at(-1),buffer:[canvas.width,canvas.height],heap:performance.memory?.usedJSHeapSize,models:performance.getEntriesByType('resource').filter(e=>e.name.includes('.glb')).reduce((s,e)=>s+e.transferSize,0)}
})
await page.keyboard.up('w')
await page.waitForTimeout(600)
await shot('percurso')
await page.getByRole('button',{name:'Ajustes',exact:true}).click()
const hud=(await page.locator('body').innerText()).match(/.{0,10}FPS[^]*?geometrias/gi)
const results={load,...data,hud,errors}
console.log(results)
writeFileSync(dir+'/medidas.json',JSON.stringify(results,null,2))
if(errors.length)process.exitCode=1
} finally {await b.close()}
