import * as T from 'three';
import { bumps, profile, grade } from './elevation';
// Split long edges consistently on both sides of a triangle before draping.
export function drape(g: T.BufferGeometry, step: number) {
  const p = g.attributes.position,
    uv = g.attributes.uv,
    idx = g.index;
  const points: number[] = [],
    tex: number[] = [],
    faces: number[] = [],
    cache = new Map<string, number>();
  for (let i = 0; i < p.count; i++) {
    points.push(p.getX(i), p.getY(i), p.getZ(i));
    tex.push(uv.getX(i), uv.getY(i));
  }
  function length(a: number, b: number) {
    return (
      (points[3 * a] - points[3 * b]) ** 2 +
      (points[3 * a + 2] - points[3 * b + 2]) ** 2
    );
  }
  function split(a: number, b: number, c: number) {
    const ab = length(a, b),
      bc = length(b, c),
      ca = length(c, a);
    if (Math.max(ab, bc, ca) <= step * step) {
      faces.push(a, b, c);
      return;
    }
    if (bc > ab && bc >= ca) [a, b, c] = [b, c, a];
    else if (ca > ab) [a, b, c] = [c, a, b];
    const key = Math.min(a, b) + ':' + Math.max(a, b);
    let m = cache.get(key);
    if (m === undefined) {
      m = points.length / 3;
      cache.set(key, m);
      for (let k = 0; k < 3; k++)
        points.push((points[a * 3 + k] + points[b * 3 + k]) / 2);
      for (let k = 0; k < 2; k++)
        tex.push((tex[a * 2 + k] + tex[b * 2 + k]) / 2);
    }
    split(a, m, c);
    split(m, b, c);
  }
  for (let i = 0; i < (idx?.count ?? p.count); i += 3)
    split(
      idx ? idx.getX(i) : i,
      idx ? idx.getX(i + 1) : i + 1,
      idx ? idx.getX(i + 2) : i + 2,
    );
  for (let i = 0; i < points.length; i += 3)
    points[i + 1] += grade(points[i], points[i + 2]);
  g.dispose();
  const mesh = new T.BufferGeometry();
  mesh.setAttribute('position', new T.Float32BufferAttribute(points, 3));
  mesh.setAttribute('uv', new T.Float32BufferAttribute(tex, 2));
  mesh.setIndex(faces);
  mesh.computeVertexNormals();
  return mesh;
}
export function humps() {
  const points: number[] = [],
    colors: number[] = [];
  for (const b of bumps) {
    const half = b.width / 2 - 0.12;
    for (let i = 0; i < 14; i++)
      for (let j = 0; j < 12; j++) {
        const color = new T.Color(
          (j + Math.floor(Math.abs(i - 6.5) / 4)) % 2 ? '#e5ab38' : '#42454b',
        );
        for (const [a, c] of [
          [0, 0],
          [0, 1],
          [1, 0],
          [1, 0],
          [0, 1],
          [1, 1],
        ]) {
          const u = (i + a - 7) * 0.25,
            v = half * ((j + c) / 6 - 1),
            x = b.x + b.dx * u - b.dz * v,
            z = b.z + b.dz * u + b.dx * v;
          points.push(x, grade(x, z) + profile(u) + 0.012, z);
          colors.push(color.r, color.g, color.b);
        }
      }
  }
  const g = new T.BufferGeometry();
  g.setAttribute('position', new T.Float32BufferAttribute(points, 3));
  g.setAttribute('color', new T.Float32BufferAttribute(colors, 3));
  g.computeVertexNormals();
  const mesh = new T.Mesh(
    g,
    new T.MeshStandardMaterial({ vertexColors: true, roughness: 0.96 }),
  );
  mesh.receiveShadow = true;
  return mesh;
}
