import data from './relief.json';
import { geo, local, type XZ } from './walk-world';
export const bumps = data.bumps.map((b) => ({
  ...b,
  ...local([b.lon, b.lat]),
}));
// Cubic B-spline smooths building and canopy noise without exaggerating gradients.
function weights(t: number) {
  return [
    (1 - t) ** 3,
    4 - 6 * t * t + 3 * t ** 3,
    1 + 3 * t + 3 * t * t - 3 * t ** 3,
    t ** 3,
  ];
}
export function grade(x: number, z: number) {
  const [lon, lat] = geo({ x, z }),
    u = (lon + 47) * 3600 - data.x0,
    v = (-23 - lat) * 3600 - data.y0;
  const i = Math.floor(u),
    j = Math.floor(v),
    a = weights(u - i),
    b = weights(v - j);
  let y = 0;
  for (let row = 0; row < 4; row++)
    for (let col = 0; col < 4; col++)
      y +=
        data.heights[Math.min(79, Math.max(0, j + row - 1))][
          Math.min(99, Math.max(0, i + col - 1))
        ] *
        a[col] *
        b[row];
  return y / 36 - 740;
}
export const profile = (along: number) =>
  0.1 * Math.max(0, 1 - (along / 1.75) ** 2);
export function surface(p: XZ) {
  let height = grade(p.x, p.z);
  for (const b of bumps) {
    const x = p.x - b.x,
      z = p.z - b.z;
    if (Math.abs(z * b.dx - x * b.dz) < b.width / 2 - 0.12)
      height += profile(x * b.dx + z * b.dz);
  }
  return height;
}
