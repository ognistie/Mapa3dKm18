import { grade, surface, bumps } from '../src/elevation';
import { it, expect } from 'vitest';
import { world, geo, local, slide, boom, route } from '../src/walk-world';
import { buildStreetGraph } from '../src/neighborhood';
import { readFileSync } from 'node:fs';
import { featureCollection, polygon } from '@turf/turf';
const square = (x: number) =>
  polygon([
    [
      [x, -1],
      [x + 1, -1],
      [x + 1, 1],
      [x, 1],
      [x, -1],
    ].map(([x, z]) => geo({ x, z })),
  ]);
const w = world(featureCollection([square(2)]), {
  sidewalk: square(0).geometry,
  asphalt: square(-1).geometry,
  crossings: [],
});
it('converts meters, steps onto curb, blocks thin walls and retracts camera', () => {
  const p = { x: 0, z: 0 };
  expect(local(geo({ x: 10, z: 5 })).x).toBeCloseTo(10);
  expect(w.floor(slide(w, p, 0.6, 0))).toBe(0.15);
  expect(slide(w, p, 5, 0).x).toBeLessThan(1.7);
  expect(boom(w, p, -Math.PI / 2)).toBeLessThan(2);
  expect(boom(w, p, 0)).toBeGreaterThan(4);
  expect(w.blocked({ x: NaN, z: 0 })).toBe(true);
});
it('routes along actual adjacent edges to the vicinity of Swift', () => {
  const g = buildStreetGraph(
    JSON.parse(readFileSync('public/data/streets.geojson', 'utf8')),
  );
  const r = route(g, [-46.7965, -23.52773], [-46.7944212, -23.5297611]);
  expect(r?.meters).toBeGreaterThan(250);
  expect(r?.path.length).toBeGreaterThan(80);
});
it('uses actual relief and raises the road only near OSM hump positions', () => {
  expect(bumps.length).toBe(26);
  const heights = bumps.map((p) => grade(p.x, p.z));
  expect(Math.max(...heights) - Math.min(...heights)).toBeGreaterThan(10);
  for (const p of bumps) {
    expect(surface(p) - grade(p.x, p.z)).toBeCloseTo(0.1);
    const q = { x: p.x + p.dx * 3, z: p.z + p.dz * 3 };
    expect(surface(q)).toBeCloseTo(grade(q.x, q.z));
  }
});
