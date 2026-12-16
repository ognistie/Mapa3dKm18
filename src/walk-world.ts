import type { Polygon, MultiPolygon, FeatureCollection } from "geojson";
import { CENTER, inside, nearestNode, type StreetGraph } from "./neighborhood";
import type { Position2 } from "./navigation";
export type Surface = Polygon | MultiPolygon;
export type Land = {
  sidewalk: Surface;
  asphalt: Surface;
  crossings: number[][];
};
export type XZ = { x: number; z: number };
export const local = (p: number[]): XZ => ({
  x: (p[0] - CENTER[0]) * 102110,
  z: (CENTER[1] - p[1]) * 110753,
});
export const geo = (p: XZ): Position2 => [
  CENTER[0] + p.x / 102110,
  CENTER[1] - p.z / 110753,
];
export const dist = (a: XZ, b: XZ) => Math.hypot(a.x - b.x, a.z - b.z);
export const rings = (s: Surface) =>
  (s.type === "Polygon" ? [s.coordinates] : s.coordinates).map((poly) =>
    poly.map((r) => r.map(local)),
  );
export function projection(p: XZ, a: XZ, b: XZ) {
  const x = b.x - a.x,
    z = b.z - a.z,
    t = Math.max(
      0,
      Math.min(1, ((p.x - a.x) * x + (p.z - a.z) * z) / (x * x + z * z || 1)),
    );
  return { x: a.x + t * x, z: a.z + t * z };
}
function within(p: XZ, r: XZ[]) {
  let hit = false;
  for (let i = 1; i < r.length; i++) {
    const a = r[i - 1],
      b = r[i];
    if (
      a.z > p.z !== b.z > p.z &&
      p.x < a.x + ((b.x - a.x) * (p.z - a.z)) / (b.z - a.z)
    )
      hit = !hit;
  }
  return hit;
}
type Solid = { shape: XZ[][]; height: number; color: string; roof: string; seed: number; id: number };
export function world(buildings: FeatureCollection, land: Land) {
  const cells = new Map<string, Solid[]>(),
    walls: Solid[] = [];
  const key = (p: XZ) => Math.floor(p.x / 16) + "," + Math.floor(p.z / 16);
  for (const f of buildings.features) {
    for (const shape of rings(f.geometry as Surface)) {
      const wall = {
        shape,
        height: Number(f.properties?.height),
        color: f.properties?.color,
        roof: f.properties?.roofColor ?? "#a96952",
        seed: f.properties?.visualSeed ?? walls.length,
        id: walls.length,
      };
      walls.push(wall);
      const xs = shape[0].map((p) => p.x),
        zs = shape[0].map((p) => p.z);
      for (
        let x = Math.floor((Math.min(...xs) - 1) / 16);
        x <= Math.floor((Math.max(...xs) + 1) / 16);
        x++
      )
        for (
          let z = Math.floor((Math.min(...zs) - 1) / 16);
          z <= Math.floor((Math.max(...zs) + 1) / 16);
          z++
        ) {
          const k = x + "," + z;
          if (!cells.has(k)) cells.set(k, []);
          cells.get(k)!.push(wall);
        }
    }
  }
  const props: { p: XZ; r: number }[] = [];
  const obstacles = new Map<string, typeof props>();
  let indexed = 0;
  function nearbyProps(p: XZ, r: number) {
    if (r > 2) return props;
    while (indexed < props.length) {
      const o = props[indexed++],
        radius = o.r + 2;
      for (
        let i = Math.floor((o.p.x - radius) / 16);
        i <= Math.floor((o.p.x + radius) / 16);
        i++
      )
        for (
          let j = Math.floor((o.p.z - radius) / 16);
          j <= Math.floor((o.p.z + radius) / 16);
          j++
        ) {
          const k = i + "," + j;
          if (!obstacles.has(k)) obstacles.set(k, []);
          obstacles.get(k)!.push(o);
        }
    }
    return obstacles.get(key(p)) ?? [];
  }
  function blocked(p: XZ, r = 0.34) {
    if (!Number.isFinite(p.x + p.z) || !inside(geo(p))) return true;
    for (const o of nearbyProps(p, r))
      if (Math.abs(p.x - o.p.x) < r + o.r && dist(o.p, p) < r + o.r)
        return true;
    for (const { shape } of cells.get(key(p)) ?? []) {
      if (within(p, shape[0]) && !shape.slice(1).some((h) => within(p, h)))
        return true;
      for (const ring of shape)
        for (let i = 1; i < ring.length; i++)
          if (dist(p, projection(p, ring[i - 1], ring[i])) < r) return true;
    }
    return false;
  }
  const walks = rings(land.sidewalk);
  function floor(p: XZ) {
    return walks.some(
      (poly) => within(p, poly[0]) && !poly.slice(1).some((h) => within(p, h)),
    )
      ? 0.15
      : 0;
  }
  return { walls, props, blocked, floor,movers:[] as typeof props };
}
export type World = ReturnType<typeof world>;
export function slide(w: World, p: XZ, dx: number, dz: number) {
  const hits=(q:XZ)=>w.blocked(q)||w.movers?.some(m=>dist(q,m.p)<m.r+.31&&dist(q,m.p)<dist(p,m.p))
  const n = Math.max(1, Math.ceil(Math.hypot(dx, dz) / 0.12));
  for (let i = 0; i < n; i++) {
    const next = { x: p.x + dx / n, z: p.z + dz / n };
    if (!hits(next)) p = next;
    else if (!hits({ x: next.x, z: p.z })) p = { x: next.x, z: p.z };
    else if (!hits({ x: p.x, z: next.z })) p = { x: p.x, z: next.z };
  }
  return p;
}
export function boom(w: World, p: XZ, yaw: number, limit = 4.3) {
  for (let d = 0.1; d <= limit; d += 0.1)
    if (
      w.blocked(
        { x: p.x - Math.sin(yaw) * d, z: p.z + Math.cos(yaw) * d },
        0.18,
      )
    )
      return Math.max(0.08, d - 0.15);
  return limit;
}
// A* over the imported network. Endpoints are street references, never inferred doors.
export function route(graph: StreetGraph, start: Position2, end: Position2) {
  const a = nearestNode(graph, start),
    b = nearestNode(graph, end);
  if (!a || !b) return null;
  const open = new Set([a.id]),
    cost = new Map([[a.id, 0]]),
    score = new Map([[a.id, 0]]),
    parent = new Map<string, string>();
  const target = local(b.position);
  while (open.size) {
    let id = "",
      min = Infinity;
    for (const k of open)
      if (score.get(k)! < min) {
        id = k;
        min = score.get(k)!;
      }
    if (id === b.id) {
      const path: Position2[] = [];
      for (let k: string | undefined = id; k; k = parent.get(k))
        path.push(graph.get(k)!.position);
      return { path: path.reverse(), meters: Math.round(min) };
    }
    open.delete(id);
    const node = graph.get(id)!;
    for (const k of node.neighbors) {
      const q = local(graph.get(k)!.position),
        g = cost.get(id)! + dist(local(node.position), q);
      if (g >= (cost.get(k) ?? Infinity)) continue;
      parent.set(k, id);
      cost.set(k, g);
      score.set(k, g + dist(q, target));
      open.add(k);
    }
  }
  return null;
}
