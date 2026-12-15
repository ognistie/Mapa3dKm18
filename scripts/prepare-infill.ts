import { readFileSync, writeFileSync } from 'node:fs';
import {
  difference,
  bbox,
  booleanWithin,
  booleanIntersects,
  area,
  feature,
  featureCollection,
} from '@turf/turf';
import type { Feature, Polygon, MultiPolygon } from 'geojson';
import { BOUNDARY } from '../src/neighborhood';
const read = (path: string) => JSON.parse(readFileSync(path, 'utf8'));
const original = read('public/data/scene-buildings.geojson');
const surfaces = read('public/data/urban-surfaces.geojson');
const parks = read('src/parks.json');
type Shape = Feature<Polygon | MultiPolygon>;
const sidewalks = surfaces.features.shift();
const occupied = new Map<string, Shape[]>();
function cells(f: Shape) {
  const [l, b, r, t] = bbox(f),
    keys = [];
  for (let x = Math.floor(l * 2000); x <= Math.floor(r * 2000); x++)
    for (let y = Math.floor(b * 2000); y <= Math.floor(t * 2000); y++)
      keys.push(x + '/' + y);
  return keys;
}
function add(f: Shape) {
  for (const k of cells(f)) {
    if (!occupied.has(k)) occupied.set(k, []);
    occupied.get(k)!.push(f);
  }
}
for (const f of [
  ...original.features,
  ...parks.features,
  ...surfaces.features,
]) {
  if (f.geometry.type === 'MultiPolygon')
    for (const coordinates of f.geometry.coordinates)
      add(feature({ type: 'Polygon', coordinates }));
  else add(f);
}
const results: Shape[] = [];
type Entry = {
  id: string;
  shape: Polygon;
  sources: { dataset: string; confidence: number; license: string }[];
};
const rows: Entry[] = read('.cache/structures.json');
for (const row of rows.sort(
  (a, b) => b.sources[0].confidence - a.sources[0].confidence,
)) {
  const source = row.sources[0];
  if (
    source.dataset !== 'Google Open Buildings' ||
    source.license !== 'ODbL-1.0' ||
    !(source.confidence >= 0.75) ||
    row.shape.type !== 'Polygon'
  )
    continue;
  let f = feature(
    row.shape,
    {
      source: 'Google Open Buildings via Overture Maps',
      sourceUrl: 'https://explore.overturemaps.org/?id=' + row.id,
      license: 'ODbL-1.0',
      name: 'Edificação detectada',
      confidence: source.confidence,
      height: 6,
      heightSource: 'altura ilustrativa de 6 m; não medida',
      color: '#dfd8cb',
      roofColor: ['#bd8062', '#e2ddd0', '#a5afa9'][results.length % 3],
      renderAdjustment: 'Recorte KM 18 · Overture 2026-11-18.0',
    },
    { id: 'infill-' + row.id },
  );
  if (area(f) < 18 || !booleanWithin(f, BOUNDARY)) continue;
  const neighbors = new Set(cells(f).flatMap((k) => occupied.get(k) || []));
  const originalArea = area(f);
  const blockers = [...neighbors].filter((n) => booleanIntersects(n, f));
  if (blockers.length) {
    const clipped = difference(
      featureCollection<Polygon | MultiPolygon>([f, ...blockers]),
    );
    if (
      !clipped ||
      clipped.geometry.type !== 'Polygon' ||
      area(clipped) < 0.78 * originalArea
    )
      continue;
    f.geometry = clipped.geometry;
  }
  const side = difference(
    featureCollection<Polygon | MultiPolygon>([f, sidewalks]),
  );
  if (
    !side ||
    side.geometry.type !== 'Polygon' ||
    area(side) < 0.75 * originalArea ||
    area(side) < 18
  )
    continue;
  f.geometry = side.geometry;
  results.push(f);
  add(f);
}
writeFileSync(
  'public/data/infill.geojson',
  JSON.stringify(featureCollection(results)),
);
console.log(results.length, 'novos volumes');
