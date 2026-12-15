import { readFileSync, writeFileSync } from 'node:fs';
import { union, featureCollection } from '@turf/turf';
import { inside } from '../src/neighborhood';
const read = (s: string) => JSON.parse(readFileSync(s, 'utf8'));
const [sidewalk, ...roads] = read(
  'public/data/urban-surfaces.geojson',
).features;
const asphalt = union(featureCollection(roads));
if (!asphalt) throw Error('Pavimento ausente');
type Node = {
  id: number;
  lon: number;
  lat: number;
  tags?: Record<string, string>;
};
const nodes: Node[] = read('.cache/osm-map.json').elements.filter(
  (e: { type: string }) => e.type === 'node',
);
const crossings = nodes
  .filter((n) => n.tags?.highway === 'crossing' && inside([n.lon, n.lat]))
  .map((n) => [n.lon, n.lat, n.id]);
writeFileSync(
  'public/data/walk.json',
  JSON.stringify({
    sidewalk: sidewalk.geometry,
    asphalt: asphalt.geometry,
    crossings,
    source:
      '© OpenStreetMap contributors, ODbL 1.0, 2026-12-04. Dimensões ilustrativas.',
  }),
);
console.log(crossings.length, 'travessias');
