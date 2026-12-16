import { buses, phase, type Signal } from "./buses";
import * as T from "three";
import { dist, projection, type World, type XZ } from "./walk-world";
import { surface } from "./elevation";
type Road = { a: XZ; b: XZ; width: number };
// Decorative traffic on isolated straight spans. No inferred turns or real traffic data.
export function traffic(
  scene: T.Scene,
  roads: Road[],
  world: World,
  signals: Signal[],
) {
  const transit = buses(scene, signals, world);
  const lanes = roads.flatMap(({ a, b, width }, i) => {
    const length = dist(a, b);
    if (length < 46 || width < 6) return [];
    const dx = (b.x - a.x) / length,
      dz = (b.z - a.z) / length;
    const at = (u: number) => ({
      x: a.x + dx * u - dz * 0.93,
      z: a.z + dz * u + dx * 0.93,
    });
    for (let u = 7; u < length - 6; u += 2) {
      const q = at(u);
      if (world.blocked(q, 0.86) || world.floor(q)) return [];
    }
    return [
      {
        at,
        dx,
        dz,
        length,
        i,
        u: 8 + (length - 16) * (((i * 17) % 37) / 37),
        wait: 0,
      },
    ];
  });
  const mesh = new T.InstancedMesh(
    new T.BoxGeometry(),
    new T.MeshStandardMaterial(),
    240,
  );
  mesh.frustumCulled = false;
  scene.add(mesh);
  const o = new T.Object3D(),
    tint = new T.Color();
  let last = 0;
  return (p: XZ, t: number) => {
    let n = 0;
    const dt = Math.min(0.16, Math.max(0, t - last));
    last = t;
    transit(p, t, dt);
    for (const l of lanes) {
      if (
        n + 24 > mesh.instanceMatrix.count ||
        (dist(p, l.at(l.u)) > 98 && dist(p, l.at(l.length / 2)) > 120)
      )
        continue;
      const q = l.at(l.u);
      if (l.wait > 0) {
        l.wait -= dt;
        continue;
      }
      const ahead = l.at(l.u + 5);
      const red = signals.some(
        (s) => phase(s, t) >= 9 && dist(s, l.at(l.u + 8)) < 3,
      );
      const occupied = world.movers.some(
        (m) => dist(m.p, projection(m.p, q, ahead)) < m.r + 0.94,
      );
      if (!red && !occupied && dist(p, projection(p, q, ahead)) > 2.2)
        l.u += dt * 5;
      if (world.movers.some((m) => dist(m.p, q) < m.r + 1)) continue;
      for (const v of [-1, 0, 1])
        world.movers.push({ p: l.at(l.u + v), r: 0.84 });
      if (l.u >= l.length - 7) {
        l.u = 7;
        l.wait = 5;
        continue;
      }
      const y = surface(q);
      const part = (
        side: number,
        along: number,
        h: number,
        w: number,
        d: number,
        height: number,
        c: number,
      ) => {
        o.position.set(
          q.x + l.dx * along - l.dz * side,
          y + h,
          q.z + l.dz * along + l.dx * side,
        );
        o.rotation.y = Math.atan2(l.dx, l.dz);
        o.scale.set(w, height, d);
        o.updateMatrix();
        mesh.setMatrixAt(n, o.matrix);
        mesh.setColorAt(n++, tint.setHex(c));
      };
      part(
        0,
        0,
        0.55,
        1.63,
        3.72,
        0.65,
        [0x2a687a, 0xb34b35, 0xf7eee3][l.i % 3],
      );
      const paint = [0x2a687a, 0xb34b35, 0xf7eee3][l.i % 3];
      part(0, -0.22, 1.07, 1.44, 2.15, 0.49, 0x304450);
      part(0, -0.25, 1.34, 1.46, 2.1, 0.09, paint);
      part(0, 1.87, .43, 1.46, .09, .135, 0x252b2c);
      part(0, 1.87, .69, .71, .045, .21, 0x242b31);
      part(0, 1.91, .47, .39, .03, .12, 0xe2e3dd);
      part(0, -1.87, .45, 1.53, .08, .13, 0x343737);
      for (const s of [-1, 1]) {
        part(.73*s,-.19,1.09,.05,.105,.48,paint);
        part(.83*s,.78,.97,.19,.175,.1,paint);
        part(0.57 * s, 1.86, 0.63, 0.32, 0.06, 0.17, 0xffefbe);
        part(0.57 * s, -1.86, 0.63, 0.32, 0.06, 0.17, 0xee2424);
        for (const a of [-1, 1])
          part(0.77 * s, a * 1.17, 0.29, 0.18, 0.58, 0.55, 0x202730);
      }
    }
    mesh.count = n;
    mesh.instanceMatrix.needsUpdate = true;
    if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
  };
}
