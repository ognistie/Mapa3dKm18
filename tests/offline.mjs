import {preview} from 'vite'
import assert from 'node:assert/strict'
import {resolve} from 'node:path'
process.env.PLAYWRIGHT_BROWSERS_PATH=resolve('.cache/browsers')
const {chromium}=await import('playwright')
const server=await preview({base:'/Mapa3dKm18/',preview:{host:'127.0.0.1',port:4183,strictPort:true}})
let browser
try{
browser=await chromium.launch()
const ctx=await browser.newContext({viewport:{width:390,height:844}})
const p=await ctx.newPage()
const errors=[]
p.on('pageerror',e=>errors.push(e.message))
await p.goto('http://127.0.0.1:4183/Mapa3dKm18/')
await p.waitForFunction(()=>!!navigator.serviceWorker.controller,undefined,{timeout:60000})
await ctx.setOffline(true)
await p.reload()
await p.getByRole('button',{name:'Passeio em terceira pessoa'}).click({timeout:35000})
await p.locator('canvas[data-clip=Idle]').waitFor({timeout:60000})
assert.deepEqual(errors,[])
console.log('Offline · mapa, passeio e visitante carregados')
}finally{await browser?.close();server.httpServer.closeAllConnections();server.httpServer.close()}