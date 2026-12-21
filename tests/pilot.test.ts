import { it, expect } from 'vitest'
import * as T from 'three'
import { staticVisibility, streetVisibility } from '../src/street-visibility'
import { readFileSync } from 'node:fs'

it('restaura cores e transformações depois de girar e reativar sombras', () => {
  const mesh = new T.InstancedMesh(new T.BoxGeometry(), new T.MeshStandardMaterial(), 2)
  const scene = new T.Scene(), camera = new T.PerspectiveCamera(60,1,.1,100)
  scene.add(mesh)
  for(let i=0;i<2;i++){
    mesh.setMatrixAt(i,new T.Matrix4().makeTranslation(0,0,i?-5:5))
    mesh.setColorAt(i,new T.Color(i?'red':'blue'))
  }
  staticVisibility(mesh)
  const update = streetVisibility()
  update(scene,camera,true)
  expect(mesh.count).toBe(1)
  expect(mesh.instanceColor!.getX(0)).toBe(1)
  camera.rotation.y=Math.PI
  update(scene,camera,true)
  expect(mesh.instanceColor!.getZ(0)).toBe(1)
  update(scene,camera,false)
  expect(mesh.count).toBe(2)
  expect(mesh.instanceMatrix.array[30]).toBe(-5)
})

it('preserva o metro e a frente +Z dos módulos Blender', () => {
  const raw=readFileSync('public/models/baptistone.glb')
  const gltf=JSON.parse(raw.subarray(20,20+raw.readUInt32LE(12)).toString())
  expect(gltf.meshes.map((m:{name:string})=>m.name).sort()).toEqual(['JanelaJardim','Portal0','Portal1','Portal2'])
  for(const mesh of gltf.meshes){
    const a=mesh.primitives[0].attributes
    expect(a.COLOR_0).toBeDefined()
    const {min,max}=gltf.accessors[a.POSITION]
    expect(max[2]).toBeGreaterThan(.35)
    expect(min[2]).toBeGreaterThan(-.1)
    if(mesh.name.startsWith('Portal')) expect(max[0]-min[0]).toBeCloseTo(5,1)
  }
})
