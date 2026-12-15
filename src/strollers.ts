import * as T from "three";
import type { XZ, World } from "./walk-world";
import { dist } from "./walk-world";
import { grade } from "./elevation";
type Street = { a: XZ; b: XZ; width: number; walk: number };
// Decorative pedestrians on short, sampled sidewalk spans. No live location data.
export function strollers(scene: T.Scene, streets: Street[], world: World) {
  const people = new T.InstancedMesh(
    new T.CapsuleGeometry(0.5, 1, 3, 6),
    new T.MeshStandardMaterial({ roughness: 0.88 }),
    84,
  );
  people.frustumCulled = false;
  people.castShadow = true;
  scene.add(people);
  const lanes = streets.flatMap(({ a, b, width, walk }, index) => {
    const len = dist(a, b);
    if (walk < 1 || len < 29) return [];
    const dx = (b.x - a.x) / len,
      dz = (b.z - a.z) / len,
      side = index % 2 ? 1 : -1;
    const x = a.x + dx * 5 - dz * side * (width / 2 + walk - 0.34),
      z = a.z + dz * 5 + dx * side * (width / 2 + walk - 0.34);
    return [{ x, z, dx, dz, len: len - 10, index }];
  });
  let active: typeof lanes = [],
    last: XZ | undefined;
  const temp = new T.Object3D(),
    color = new T.Color();
  return (p: XZ, t: number) => {
    if (!last || dist(p, last) > 10) {
      active = lanes
        .filter((l) => dist(p, l) < 78)
        .filter((l) => {
          for (let i = 0; i < l.len; i += 1.5) {
            const q = { x: l.x + l.dx * i, z: l.z + l.dz * i };
            if (!world.floor(q) || world.blocked(q, 0.19)) return false;
          }
          return true;
        })
        .slice(0, 12);
      last = p;
    }
    let count = 0;
    for (const l of active) {
      const s = (t * 1.12 + l.index * 11) % (l.len * 2),
        u = Math.min(s, 2 * l.len - s),
        sign = s < l.len ? 1 : -1;
      const x = l.x + l.dx * u,
        z = l.z + l.dz * u,
        y = grade(x, z) + 0.15;
      world.movers.push({ p: { x, z }, r: 0.27 });
      const nearby = dist(p, { x, z }) < 2.4;
      const shirt = [0xc15529, 0xf2d395, 0x29827d, 0x9c4156][l.index % 4];
      function part(
        side: number,
        forward: number,
        h: number,
        w: number,
        height: number,
        c: number,
      ) {
        temp.position.set(
          x + sign * (l.dx * forward - l.dz * side),
          y + h,
          z + sign * (l.dz * forward + l.dx * side),
        );
        temp.scale.set(w, height / 2, w);
        temp.updateMatrix();
        people.setMatrixAt(count, temp.matrix);
        people.setColorAt(count++, color.setHex(c));
      }
      part(0, 0, 1.115, 0.41, 0.75, shirt);
      part(0, 0, 1.595, 0.248, 0.32, 0xb87853);
      part(0, -0.02, 1.695, 0.26, 0.183, 0x392d2e);
      for (const side of [-1, 1]) {
        const stride = Math.sin(t * 6.6 + l.index) * 0.14 * side;
        part(side * 0.095, stride, 0.435, 0.168, 0.87, 0x253348);
        part(
          side * (nearby && side > 0 ? 0.34 : 0.23),
          -stride,
          nearby && side > 0 ? 1.52 : 1.108,
          0.124,
          0.59,
          shirt,
        );
      }
    }
    people.count = count;
    people.instanceMatrix.needsUpdate = true;
    if (people.instanceColor) people.instanceColor.needsUpdate = true;
  };
}
