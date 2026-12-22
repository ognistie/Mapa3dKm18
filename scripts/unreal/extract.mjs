// Extrai o trecho piloto para metros locais (X leste, Y norte, Z cima).
// Uso: node scripts/unreal/extract.mjs  ->  art/unreal/trecho.json + unreal/KM18/Content/Data/locais.json
import fs from 'node:fs';
const read = (f) => JSON.parse(fs.readFileSync(f)).features;
const K = 111320;
export const origin = { lon: -46.793872877353195, lat: -23.530233920229968 };
const C = Math.cos((origin.lat * Math.PI) / 180) * K;
const xy = (c) => [+((c[0] - origin.lon) * C).toFixed(3), +((c[1] - origin.lat) * K).toFixed(3)];
const relief = JSON.parse(fs.readFileSync('src/relief.json'));
const w = (t) => [(1 - t) ** 3, 4 - 6 * t * t + 3 * t ** 3, 1 + 3 * t + 3 * t * t - 3 * t ** 3, t ** 3];
function grade(x, y) {
  const lon = origin.lon + x / C, lat = origin.lat + y / K;
  const u = (lon + 47) * 3600 - relief.x0, v = (-23 - lat) * 3600 - relief.y0;
  const i = Math.floor(u), j = Math.floor(v), a = w(u - i), b = w(v - j);
  let h = 0;
  for (let r = 0; r < 4; r++) for (let c = 0; c < 4; c++)
    h += relief.heights[Math.min(79, Math.max(0, j + r - 1))][Math.min(99, Math.max(0, i + c - 1))] * a[c] * b[r];
  return h / 36;
}
const z0 = grade(0, 0), R = 700, STEP = 10, N = (2 * R) / STEP + 1;
const heights = Array.from({ length: N }, (_, j) => Array.from({ length: N }, (_, i) => +(grade(-R + i * STEP, -R + j * STEP) - z0).toFixed(3)));
const area = (q) => { let a = 0; for (let i = 0; i < q.length; i++) { const n = q[(i + 1) % q.length]; a += q[i][0] * n[1] - n[0] * q[i][1]; } return a / 2; };
const inside = (p, q) => { let r = false; for (let i = 0, j = q.length - 1; i < q.length; j = i++) if (q[i][1] > p[1] !== q[j][1] > p[1] && p[0] < ((q[j][0] - q[i][0]) * (p[1] - q[i][1])) / (q[j][1] - q[i][1]) + q[i][0]) r = !r; return r; };
const buildings = [];
for (const file of ['buildings', 'infill', 'plan']) for (const f of read(`public/data/${file}.geojson`)) {
  const polys = f.geometry.type === 'MultiPolygon' ? f.geometry.coordinates : [f.geometry.coordinates];
  polys.forEach((poly, k) => {
    let q = poly[0].slice(0, -1).map(xy);
    const c = [q.reduce((a, p) => a + p[0], 0) / q.length, q.reduce((a, p) => a + p[1], 0) / q.length];
    if (Math.max(Math.abs(c[0]), Math.abs(c[1])) > 640) return;
    if (area(q) < 0) q.reverse();
    if (area(q) < 14 || buildings.some((b) => inside(c, b.ring))) return;
    buildings.push({ id: f.id ?? f.properties.id ?? `${file}-${buildings.length}-${k}`, file, source: f.properties.source, ring: q, center: c, area: +area(q).toFixed(1) });
  });
}
const streets = read('public/data/streets.geojson').map((f) => ({ name: f.properties.name, kind: f.properties.kind, width: f.properties.width, sidewalk: f.properties.sidewalkWidth, osmId: f.properties.osmId, line: f.geometry.coordinates.map(xy) }))
  .filter((s) => s.line.some((p) => Math.max(Math.abs(p[0]), Math.abs(p[1])) < 680));
const seen = new Set();
const places = [...read('src/business.json'), ...read('public/data/places.geojson')].flatMap((f) => {
  const p = f.properties, at = xy(f.geometry.coordinates);
  if (Math.max(Math.abs(at[0]), Math.abs(at[1])) > 200) return [];
  const key = p.name.toLowerCase().normalize('NFD').replace(/[^a-z0-9]/g, '') + Math.round(at[0] / 30) + Math.round(at[1] / 30);
  if (seen.has(key)) return []; seen.add(key);
  const s = typeof p.source === 'object' ? p.source : { name: p.source };
  return [{ id: f.id ?? p.id, name: p.name, category: p.category, subtype: p.subtype ?? null, address: p.address ?? null, street: p.referenceStreet ?? null, at,
    lon: f.geometry.coordinates[0], lat: f.geometry.coordinates[1], entrance: null, entranceStatus: 'não verificada em campo',
    source: s.name, sourceUrl: s.url ?? null, license: s.license ?? null, sourceUpdatedAt: s.updatedAt ?? null, accessedAt: s.accessedAt ?? null }];
});
const lines = JSON.parse(fs.readFileSync('src/transit.json'));
const transit = (Array.isArray(lines) ? lines : Object.values(lines)).filter((l) => l.path?.some((p) => { const q = xy(p); return Math.hypot(q[0] + 83.4, q[1] - 32.8) < 45; })).map((l) => l.line);
fs.mkdirSync('art/unreal', { recursive: true }); fs.mkdirSync('unreal/KM18/Content/Data', { recursive: true });
fs.writeFileSync('art/unreal/trecho.json', JSON.stringify({ origin, units: 'm; X leste, Y norte, Z cima', z0: +z0.toFixed(3), relief: { x0: -R, y0: -R, step: STEP, heights }, streets, buildings, places }));
fs.writeFileSync('unreal/KM18/Content/Data/locais.json', JSON.stringify({ schema: 1, origin, note: 'Pontos de catálogo; a entrada física não foi verificada.', transitLinesNearStop: [...new Set(transit)], places }, null, 1));
console.log({ z0, ruas: streets.length, edificios: buildings.length, trecho: buildings.filter((b) => Math.abs(b.center[0]) < 150 && Math.abs(b.center[1]) < 150).length, locais: places.length, linhas: [...new Set(transit)], cotas: [heights.flat().reduce((a, b) => Math.min(a, b)), heights.flat().reduce((a, b) => Math.max(a, b))] });
