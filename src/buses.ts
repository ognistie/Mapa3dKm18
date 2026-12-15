import * as T from "three";
import lines from "./transit.json";
import { dist, local, type XZ, type World } from "./walk-world";
import { surface } from "./elevation";
export type Signal = { x: number; z: number; px: number; pz: number };
export function phase(s: Signal, t: number) {
  return (t + Math.abs(Math.floor(s.x / 30 + s.z / 30))) % 22;
}
export function buses(scene: T.Scene, signals: Signal[], w: World) {
  const mesh = new T.InstancedMesh(
    new T.BoxGeometry(),
    new T.MeshStandardMaterial(),
    60,
  );
  mesh.frustumCulled = false;
  scene.add(mesh);
  const obj = new T.Object3D(),
    color = new T.Color();
  const routes = lines.map(({ line, path }, i) => {
    const points = path.map(local),
      lengths = [0];
    for (let j = 1; j < points.length; j++)
      lengths.push(lengths[j - 1] + dist(points[j], points[j - 1]));
    return {
      line,
      points,
      lengths,
      u: (lengths.at(-1)! * (i + 0.5)) / lines.length,
      wait: 0,
    };
  });
  const lamps = new T.InstancedMesh(
    new T.BoxGeometry(0.23, 0.18, 0.21),
    new T.MeshBasicMaterial(),
    signals.length,
  );
  lamps.frustumCulled = false;
  scene.add(lamps);
  return (p: XZ, t: number, dt: number) => {
    signals.forEach((s, i) => {
      const f = phase(s, t),
        red = f >= 11,
        yellow = f >= 9 && !red;
      obj.position.set(
        s.px,
        surface({ x: s.px, z: s.pz }) + 3.3 + (red ? 0.32 : yellow ? 0 : -0.32),
        s.pz,
      );
      obj.scale.setScalar(1);
      obj.rotation.y = 0;
      obj.updateMatrix();
      lamps.setMatrixAt(i, obj.matrix);
      lamps.setColorAt(
        i,
        color.setHex(red ? 0xff4238 : yellow ? 0xffc842 : 0x42ff91),
      );
    });
    lamps.instanceMatrix.needsUpdate = true;
    if (lamps.instanceColor) lamps.instanceColor.needsUpdate = true;
    let n = 0;
    for (const r of routes) {
      if (r.wait > 0) {
        r.wait -= dt;
        continue;
      }
      const j = r.lengths.findIndex((l) => l > r.u);
      if (j <= 0) {
        r.u = 0;
        r.wait = 12;
        continue;
      }
      const a = r.points[j - 1],
        b = r.points[j],
        d = r.lengths[j] - r.lengths[j - 1],
        dx = (b.x - a.x) / d,
        dz = (b.z - a.z) / d;
      const at = (u: number) => ({
        x: a.x + dx * (r.u - r.lengths[j - 1] + u),
        z: a.z + dz * (r.u - r.lengths[j - 1] + u),
      });
      const q = at(0);
      const stop = signals.some((s) => phase(s, t) > 9 && dist(s, at(8)) < 4);
      if (!stop && dist(p, at(4)) > 4.8) r.u += dt * 5.4;
      if (
        n >= 60 ||
        dist(q, p) > 105 ||
        dist(q, p) < 1.6 ||
        [-3, 0, 3].some(
          (v) =>
            w.blocked(at(v), 1.1) ||
            w.floor(at(v)) ||
            w.movers.some((m) => dist(m.p, at(v)) < m.r + 1.1),
        )
      )
        continue;
      for (const v of [-3, -1, 1, 3]) w.movers.push({ p: at(v), r: 1.15 });
      const y = surface(q);
      function part(
        u: number,
        h: number,
        width: number,
        height: number,
        length: number,
        c: number,
      ) {
        const pos = at(u);
        obj.position.set(pos.x, y + h, pos.z);
        obj.rotation.y = Math.atan2(dx, dz);
        obj.scale.set(width, height, length);
        obj.updateMatrix();
        mesh.setMatrixAt(n, obj.matrix);
        mesh.setColorAt(n++, color.setHex(c));
      }
      part(0, 0.9, 2.25, 1.25, 8, 0xeae8dd);
      part(0, 2.1, 2.24, 1.22, 8, 0x233949);
      part(0, 2.85, 2.27, 0.3, 8.1, 0xe4e2d2);
      part(0, 1.2, 2.3, 0.38, 8.05, 0x247bbc);
      for (const side of [-1, 1])
        part(side * 2.65, 0.37, 2.31, 0.74, 0.74, 0x202730);
    }
    mesh.count = n;
    mesh.instanceMatrix.needsUpdate = true;
    if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
  };
}
