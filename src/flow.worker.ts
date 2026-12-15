import { grade } from "./elevation";
import { geo } from "./walk-world";
import { inside } from "./neighborhood";
// D8 routing on a 30 m grid. A cell retains 4 mm before forwarding excess.
self.onmessage = ({ data: mm }) => {
  const cells = new Map<
    number,
    { x: number; z: number; h: number; water: number }
  >();
  for (let x = -1200; x <= 1200; x += 30)
    for (let z = -900; z <= 900; z += 30)
      if (inside(geo({ x, z })))
        cells.set(x * 10000 + z, { x, z, h: grade(x, z), water: mm });
  for (const c of [...cells.values()].sort((a, b) => b.h - a.h)) {
    let next = c,
      slope = 0;
    for (const dx of [-30, 0, 30])
      for (const dz of [-30, 0, 30]) {
        const n = cells.get((c.x + dx) * 10000 + c.z + dz);
        if (n && n !== c && (c.h - n.h) / Math.hypot(dx, dz) > slope) {
          next = n;
          slope = (c.h - n.h) / Math.hypot(dx, dz);
        }
      }
    if (next !== c && c.water > 4) {
      next.water += c.water - 4;
      c.water = 4;
    }
  }
  self.postMessage(
    [...cells.values()]
      .filter((c) => c.water > mm && mm > 0)
      .map((c) => ({
        type: "Feature",
        geometry: { type: "Point", coordinates: geo(c) },
        properties: { layer: "fluxo", weight: Math.log2(c.water / mm + 1) },
      })),
  );
};
