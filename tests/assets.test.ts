import { describe, it, expect } from "vitest";
import { readFileSync } from "node:fs";
import {fitLot} from '../src/lot'
import {world,geo} from '../src/walk-world'
import {polygon,featureCollection} from '@turf/turf'

it('mantém projeção, orientação e bloqueio da pegada nas duas ordens de vértices',()=>{
 const ring=[[-3,-4],[3,-4],[3,4],[-3,4],[-3,-4]].map(([x,z])=>({x,z}))
 const road=[{a:{x:-10,z:12},b:{x:10,z:12},width:8}]
 for(const r of [ring,ring.slice().reverse()]){
 const lot=fitLot(r,road,3)!
 expect(lot.key).toBe('ComercioCafe')
 expect(lot.nz).toBeCloseTo(1)
 expect(lot.width).toBeLessThan(6)
 expect(lot.depth).toBeLessThan(8)
 }
 const f=polygon([ring.map(geo)],{height:6})
 const w=world(featureCollection([f]),{sidewalk:f.geometry,asphalt:f.geometry,crossings:[]})
 expect(w.blocked({x:0,z:0})).toBe(true)
 expect(w.blocked({x:0,z:6})).toBe(false)
 expect(fitLot(ring.slice(1),road,3)).toBeUndefined()
 expect(fitLot(ring,[],3)).toBeUndefined()
})
function glb(file: string) {
  const bytes = readFileSync(
    new URL("../public/models/" + file, import.meta.url),
  );
  expect(bytes.toString("ascii", 0, 4)).toBe("glTF");
  expect(bytes.readUInt32LE(4)).toBe(2);
  expect(bytes.readUInt32LE(8)).toBe(bytes.length);
  const length = bytes.readUInt32LE(12);
  const data = JSON.parse(bytes.toString("utf8", 20, 20 + length));
  expect(data.buffers[0].byteLength).toBeLessThanOrEqual(
    bytes.length - 28 - length,
  );
  return data;
}
describe("portable original asset contracts", () => {
  it("exports named metric modules with vertex colours for the existing instancing loader", () => {
    const data = glb("km18-pro.glb");
    const names = [
      "CasaTerrea",
      "Sobrado",
      "ComercioCafe",
      "ComercioMercado",
      "PredioResidencial",
      "ArvoreOiti",
      "ArvoreIpe",
      "Floreira",
      "BancoPro",
      "AbrigoPro",
      "PosteLED",
      "RuaCalcada",
    ];
    for (const name of names) {
      const node = data.nodes.find((n: { name: string }) => n.name === name);
      expect(node, name).toBeDefined();
      expect(node.translation ?? [0, 0, 0]).toEqual([0, 0, 0]);
      const primitives = data.meshes[node.mesh].primitives;
      expect(primitives).toHaveLength(1);
      const primitive = primitives[0];
      expect(primitive.attributes.COLOR_0).toBeDefined();
      const bounds = data.accessors[primitive.attributes.POSITION];
      expect(bounds.min.every(Number.isFinite)).toBe(true);
      expect(bounds.max.every(Number.isFinite)).toBe(true);
      if (name === "BancoPro") {
        expect(bounds.max[0] - bounds.min[0]).toBeCloseTo(1.95, 1);
        expect(bounds.min[1]).toBeGreaterThanOrEqual(-0.01);
        expect(bounds.max[1]).toBeLessThan(1.1);
      }
    }
  });
  it("exports a skinned visitor with complete, nonempty idle/walk/run clips", () => {
    const data = glb("visitor.glb");
    expect(data.skins.length).toBe(1);
    expect(data.skins[0].joints.length).toBeGreaterThanOrEqual(11);
    for (const name of ["Idle", "Walk", "Run"]) {
      const clip = data.animations.find(
        (a: { name: string }) => a.name === name,
      );
      expect(clip, name).toBeDefined();
      expect(clip.channels.length).toBeGreaterThan(8);
      expect(clip.samplers.length).toBeGreaterThan(0);
      expect(data.accessors[clip.samplers[0].input].max[0]).toBeGreaterThan(
        0.8,
      );
    }
  });
});
