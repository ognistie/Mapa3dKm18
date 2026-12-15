import { dist, projection, type XZ } from "./walk-world";

// Local +Z points towards the nearest street. Keep every corner inside
// all four inward half-planes, including roof overhangs and balconies.
export function fitLot(
  r: XZ[],
  roads: { a: XZ; b: XZ; width: number }[],
  id: number,
) {
  if (r.length !== 5) return;
  const points = r.slice(0, 4);
  const x = points.reduce((a, b) => a + b.x / 4, 0),
    z = points.reduce((a, b) => a + b.z / 4, 0);
  const center = { x, z };
  let nearest = 36,
    street: XZ | undefined,
    avenue = false;
  for (const s of roads) {
    if (s.width < 4) continue;
    const q = projection(center, s.a, s.b),
      d = dist(center, q);
    if (d < nearest) {
      nearest = d;
      street = q;
      avenue = s.width >= 8;
    }
  }
  if (!street) return;
  const edges = points.map((a, i) => {
    const b = r[i + 1],
      l = dist(a, b) || 1;
    const nx = (b.z - a.z) / l,
      nz = (a.x - b.x) / l;
    const h = (a.x - x) * nx + (a.z - z) * nz;
    return { nx: nx * Math.sign(h), nz: nz * Math.sign(h), h: Math.abs(h) };
  });
  const score = (e: (typeof edges)[number]) =>
    e.nx * (street.x - x) + e.nz * (street.z - z);
  const { nx, nz } = edges.reduce((a, b) => (score(a) > score(b) ? a : b));
  const width =
    2 *
    Math.max(...points.map((p) => Math.abs((p.x - x) * nz - (p.z - z) * nx)));
  const depth =
    2 *
    Math.max(...points.map((p) => Math.abs((p.x - x) * nx + (p.z - z) * nz)));
  const scale = Math.min(
    1,
    ...edges.map(
      (e) =>
        (2 * e.h) /
        (width * Math.abs(e.nx * nz - e.nz * nx) +
          depth * Math.abs(e.nx * nx + e.nz * nz)),
    ),
  );
  if (
    !(
      scale > 0.89 &&
      width >= 5.4 &&
      depth >= 6.6 &&
      width <= 28 &&
      depth <= 24
    )
  )
    return;
  const tower=width>=9&&width<=13&&depth>=9&&depth<=14&&id%4===0
  const columns=tower?1:Math.ceil(width/9.4)
  const rows=tower?1:Math.ceil(depth/12)
  if(width*scale/columns<4.9||depth*scale/rows<5.9)return
  const key =
    tower
      ? "PredioResidencial"
      : width < 8.2 && depth < 10.5 && (avenue || id % 3 === 0)
        ? id % 2
          ? "ComercioCafe"
          : "ComercioMercado"
        : id % 2
          ? "CasaTerrea"
          : "Sobrado";
  return {
    columns,rows,
    key,
    x,
    z,
    nx,
    nz,
    width: width * scale * 0.995,
    depth: depth * scale * 0.995,
  };
}
