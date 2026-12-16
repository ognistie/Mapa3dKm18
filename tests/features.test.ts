import {it,expect} from 'vitest'
import {readFileSync} from 'node:fs'
import {phase} from '../src/buses'
import {inside} from '../src/neighborhood'
import lines from '../src/transit.json'
import {slide,world,type World} from '../src/walk-world'
it('mantém os contornos da planta dentro do KM 18 e bloqueia as paredes no passeio',()=>{
 const plan=JSON.parse(readFileSync('public/data/plan.geojson','utf8'))
 const land=JSON.parse(readFileSync('public/data/walk.json','utf8'))
 const w=world(plan,land)
 expect(w.walls.length).toBe(93)
 for(const wall of w.walls){
   expect(w.blocked(wall.shape[0][0])).toBe(true)
 }
 for(const f of plan.features){
   expect(f.geometry.coordinates[0].every((p:number[])=>inside(p))).toBe(true)
 }
})
it('mantém trechos GTFS dentro do bairro com uma entrada por linha',()=>{
 expect(new Set(lines.map(r=>r.line)).size).toBe(27)
 expect(lines.every(r=>r.path.length>2&&r.path.every(p=>inside(p)))).toBe(true)
})
it('sincroniza vermelho, amarelo e verde no mesmo ciclo',()=>{
 const s={x:0,z:0,px:0,pz:0}
 expect([0,9,11,22].map(t=>phase(s,t))).toEqual([0,9,11,0])
})
it('bloqueia avanço contra agente móvel e permite afastamento',()=>{
 const w={blocked:()=>false,movers:[{p:{x:0,z:0},r:.8}]} as unknown as World
 expect(slide(w,{x:-2,z:0},3,0).x).toBeLessThan(-1)
 expect(slide(w,{x:-.8,z:0},-1,0).x).toBeLessThan(-1)
})
it('distingue referência da avenida da ocorrência sem coordenadas',()=>{
 const get=(s:string)=>JSON.parse(readFileSync('public/data/'+s+'.geojson','utf8')).features
 expect(get('territory').filter((f:any)=>f.properties.layer==='historico')).toHaveLength(1)
 expect(get('records')[0].geometry).toBeNull()
})
it('entrega os artefatos comprimidos com formatos corretos',()=>{
 const buf=readFileSync('public/models/kit-small.glb')
 expect(buf.length).toBeLessThan(readFileSync('public/models/km18-pro.glb').length)
 expect(buf.includes('EXT_meshopt_compression')).toBe(true)
 for(const name of ['concrete','asphalt','plaster'])expect(readFileSync('public/basis/'+name+'.ktx2').subarray(1,7).toString()).toBe('KTX 20')
})
import {fitLot} from '../src/lot'
it('divide um lote largo sem ultrapassar o contorno e orienta a frente para a rua',()=>{
 const ring=[[-10,-10],[10,-10],[10,10],[-10,10],[-10,-10]].map(([x,z])=>({x,z}))
 const lot=fitLot(ring,[{a:{x:-20,z:14},b:{x:20,z:14},width:6}],1)!
 expect([lot.columns,lot.rows,lot.nz]).toEqual([3,2,1])
 expect(Math.max(lot.width,lot.depth)).toBeLessThan(20)
})
import {referenceSeed,upperFloors} from '../src/baptistone'
import {booleanWithin} from '@turf/turf'
import gardens from '../src/gardens.json'
import {geo} from '../src/walk-world'

it('mantém o volume superior ilustrativo dentro da edificação da Baptistone',()=>{
 const buildings = JSON.parse(readFileSync('public/data/scene-buildings.geojson','utf8'))
 const base=buildings.features.find((f:GeoJSON.Feature<GeoJSON.Polygon>)=>
   Array.from(JSON.stringify(f.geometry.coordinates)).reduce((h,c)=>Math.imul(h^c.charCodeAt(0),16777619)>>>0,2166136261)===referenceSeed)
 expect(base).toBeDefined()
 expect(booleanWithin(upperFloors(),base)).toBe(true)
 expect(gardens.every(([x,z])=>inside(geo({x,z})))).toBe(true)
})
