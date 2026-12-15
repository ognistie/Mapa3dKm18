import { readFileSync, writeFileSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import { inside } from '../src/neighborhood';
import { local, dist, projection } from '../src/walk-world';
import type { FeatureCollection, LineString } from 'geojson';
const tile = gunzipSync(readFileSync('.cache/S24W047.hgt.gz'));
if (tile.length !== 3601 * 3601 * 2) throw Error('Grade incompatível');
const x0 = 680,
  y0 = 1860;
const heights = Array.from({ length: 80 }, (_, y) =>
  Array.from({ length: 100 }, (_, x) => {
    const value = tile.readInt16BE(2 * ((y + y0) * 3601 + x + x0));
    if (value < 500 || value > 1100) throw Error('Amostra inválida');
    return value;
  }),
);
const streets: FeatureCollection<LineString> = JSON.parse(
  readFileSync('public/data/streets.geojson', 'utf8'),
);
const roads = streets.features.flatMap((f) => {
  const p = f.geometry.coordinates.map(local);
  return p
    .slice(1)
    .map((b, i) => ({
      a: p[i],
      b,
      width: f.properties?.width,
      name: f.properties?.name,
    }));
});
const bumps = [];
for (const n of JSON.parse(readFileSync('.cache/osm-map.json', 'utf8'))
  .elements) {
  if (
    n.type !== 'node' ||
    n.tags?.traffic_calming !== 'hump' ||
    !inside([n.lon, n.lat])
  )
    continue;
  const p = local([n.lon, n.lat]);
  const s = roads.find(
    (s) => s.width >= 4 && dist(p, projection(p, s.a, s.b)) < 0.25,
  );
  if (!s) continue;
  const len = dist(s.a, s.b);
  if (!len) continue;
  bumps.push({
    id: n.id,
    lon: n.lon,
    lat: n.lat,
    name: s.name,
    width: s.width,
    dx: (s.b.x - s.a.x) / len,
    dz: (s.b.z - s.a.z) / len,
  });
}
writeFileSync(
  'src/relief.json',
  JSON.stringify({
    source:
      'Mapzen Terrain Tiles / AWS Skadi S24W047, 2026-12-14. Lombadas © OpenStreetMap ODbL 2026-12-04',
    x0,
    y0,
    heights,
    bumps,
  }),
);
console.log(
  bumps.length,
  bumps.map((b) => b.name),
  Math.min(...heights.flat()),
  Math.max(...heights.flat()),
);
