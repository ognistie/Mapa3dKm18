import { existsSync, readFileSync, writeFileSync } from 'node:fs';
import { buffer, featureCollection, intersect, union, difference, polygon, along, length, lineString, bbox } from '@turf/turf';
import type { Feature, FeatureCollection, LineString, Polygon, MultiPolygon, Position } from 'geojson';
import { BOUNDARY } from '../src/neighborhood';
import { streetDimensions } from '../src/street-dimensions';
type Surface = Feature<Polygon | MultiPolygon>;
const roads = JSON.parse(readFileSync('public/data/streets.geojson', 'utf8')) as FeatureCollection<LineString>;
const buildings = JSON.parse(readFileSync('public/data/buildings.geojson', 'utf8')) as FeatureCollection<Polygon | MultiPolygon>;
const raw = existsSync('.cache/osm-map.json') ? JSON.parse(readFileSync('.cache/osm-map.json', 'utf8')).elements : [];
const tags = new Map<number, Record<string, unknown>>(raw.filter((e: any) => e.type === 'way').map((e: any) => [e.id, e.tags || {}]));
const roadBuffers: Surface[] = [], outerBuffers: Surface[] = [], surfaces: Surface[] = [], details: Surface[] = [];
const roadSegments: { a: Position; b: Position }[] = [];
const clip = (f: Surface) => intersect(featureCollection([f, BOUNDARY]));
for (const road of roads.features) {
  const props = road.properties!;
  const source = tags.get(Number(props.osmId)) ?? props;
  const dimensions = streetDimensions(source);
  Object.assign(props, dimensions, { sidewalkSource: 'largura e desnível ilustrativos; não levantados', surface: source.surface ?? 'desconhecida' });
  const roadBuffer = buffer(road, dimensions.width / 2, { units: 'meters', steps: 3 });
  if (roadBuffer) {
    const f = clip(roadBuffer); if (f) { roadBuffers.push(f); surfaces.push({ ...f, properties: { ...props, type: dimensions.pedestrian ? 'alley' : 'road', base: 0, top: 0.025 } }); }
  }
  if (dimensions.sidewalkWidth) {
    const outer = buffer(road, dimensions.width / 2 + dimensions.sidewalkWidth, { units: 'meters', steps: 3 });
    if (outer) { const f = clip(outer); if (f) outerBuffers.push(f); }
  }
  const coords = road.geometry.coordinates;
  for (let i = 1; i < coords.length; i++) roadSegments.push({ a: coords[i - 1], b: coords[i] });
  if (!dimensions.pedestrian && dimensions.width >= 6 && length(road, { units: 'meters' }) > 15) {
    const total = length(road, { units: 'meters' });
    for (let d = 6; d + 3 < total; d += 10) {
      const segment = lineString([along(road, d, { units: 'meters' }).geometry.coordinates, along(road, d + 3, { units: 'meters' }).geometry.coordinates]);
      const stripe = buffer(segment, 0.065, { units: 'meters', steps: 1 });
      if (stripe) { const f = clip(stripe); if (f) details.push({ ...f, properties: { type: 'marking', base: 0.028, top: 0.032, color: '#e5d49a', visualOnly: true } }); }
    }
  }
}
console.log('Recortando calçadas nos cruzamentos…');
const roadUnion = union(featureCollection(roadBuffers));
const sidewalkUnion = union(featureCollection(outerBuffers));
if (roadUnion && sidewalkUnion) {
  const sidewalk = difference(featureCollection([sidewalkUnion, roadUnion]));
  if (sidewalk) surfaces.unshift({ ...sidewalk, properties: { type: 'sidewalk', base: 0, top: 0.15, visualOnly: true } });
}
// Local planar offsets are used only for decorative facade elements, not surveyed features.
const sx = 102100, sy = 111320;
function roadDistance(p: Position) {
  let best = Infinity;
  for (const { a, b } of roadSegments) {
    const ax = (a[0] - p[0]) * sx, ay = (a[1] - p[1]) * sy, bx = (b[0] - p[0]) * sx, by = (b[1] - p[1]) * sy;
    if (Math.min(Math.abs(ax), Math.abs(bx)) > 35 && Math.min(Math.abs(ay), Math.abs(by)) > 35) continue;
    const dx = bx - ax, dy = by - ay, t = Math.max(0, Math.min(1, -(ax * dx + ay * dy) / (dx * dx + dy * dy || 1)));
    best = Math.min(best, Math.hypot(ax + t * dx, ay + t * dy));
  }
  return best;
}
const palette = ['#d9c8b1', '#c4cfc4', '#dbc5bb', '#c3cdd4', '#e0d6c0', '#babeb3'];
const sceneBuildings: Surface[] = [];
for (const building of buildings.features) {
  const adjusted = roadUnion ? difference(featureCollection([building, roadUnion])) : building;
  if (adjusted) sceneBuildings.push({ ...adjusted, id: building.id, properties: { ...building.properties, renderAdjustment: 'volume visual recortado pela largura ilustrativa das vias; a pegada original foi preservada em buildings.geojson' } });
}
let decorativeCount = 0;
for (let bi = 0; bi < sceneBuildings.length; bi++) {
  const building = sceneBuildings[bi]; const props = building.properties!;
  props.color = palette[bi % palette.length]; props.roofColor = ['#a28474', '#9b9e99', '#b09b88', '#8e9b99'][bi % 4];
  const polys = building.geometry.type === 'Polygon' ? [building.geometry.coordinates] : building.geometry.coordinates;
  let buildingDetails = 0;
  for (const rings of polys) {
    const ring = rings[0]; let signed = 0;
    for (let i = 1; i < ring.length; i++) signed += ring[i - 1][0] * ring[i][1] - ring[i][0] * ring[i - 1][1];
    let doorPlaced = false;
    for (let i = 1; i < ring.length && buildingDetails < 16; i++) {
      const a = ring[i - 1], b = ring[i];
      const dx = (b[0] - a[0]) * sx, dy = (b[1] - a[1]) * sy, size = Math.hypot(dx, dy);
      if (size < 3) continue;
      const mid = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
      if (roadDistance(mid) > 22) continue;
      const ux = dx / size, uy = dy / size, nx = (signed > 0 ? uy : -uy), ny = (signed > 0 ? -ux : ux);
      function panel(at: number, width: number, base: number, top: number, color: string, type: string) {
        const cx = a[0] + ux * at / sx, cy = a[1] + uy * at / sy;
        const coords: Position[] = [[-width / 2, 0.025], [width / 2, 0.025], [width / 2, 0.065], [-width / 2, 0.065]].map(([u, n]) => [cx + (ux * u + nx * n) / sx, cy + (uy * u + ny * n) / sy]);
        coords.push(coords[0]);
        const f = clip(polygon([coords]));
        if (f) { details.push({ ...f, properties: { type, base, top, color, visualOnly: true } }); decorativeCount++; buildingDetails++; }
      }
      const h = Number(props.height), floors = Math.min(4, Math.max(1, Math.floor(h / 3)));
      const columns = Math.min(7, Math.floor(size / 2.5));
      for (let floor = 0; floor < floors; floor++) for (let col = 0; col < columns; col++) {
        if (buildingDetails >= 16) break;
        const at = (col + 0.5) * size / columns;
        if (floor === 0 && !doorPlaced) { panel(at, 1.1, 0.15, Math.min(2.3, h - 0.2), '#59655f', 'door'); doorPlaced = true; }
        else panel(at, Math.min(1.15, size / columns * 0.6), floor * 3 + 1.05, Math.min(floor * 3 + 2.15, h - 0.2), (bi + col) % 5 ? '#657e83' : '#c4b88e', 'window');
      }
    }
  }
}
writeFileSync('public/data/streets.geojson', JSON.stringify(roads));
writeFileSync('public/data/buildings.geojson', JSON.stringify(buildings));
writeFileSync('public/data/scene-buildings.geojson', JSON.stringify(featureCollection(sceneBuildings)));
writeFileSync('public/data/urban-surfaces.geojson', JSON.stringify(featureCollection(surfaces)));
writeFileSync('public/data/urban-details.geojson', JSON.stringify(featureCollection(details)));
writeFileSync('public/data/scene-metadata.json', JSON.stringify({
  sourceSnapshot: '2026-12-04', buildings: sceneBuildings.length, streetSegments: roads.features.length,
  surfaces: surfaces.length, decorativeElements: details.length,
  osmWidths: roads.features.filter(f => f.properties?.widthSource?.startsWith('largura informada')).length,
  parameters: { sidewalkWidth: 1.4, curbHeight: 0.15, unknownBuildingHeight: 6, buildingHeights: 'Google Open Buildings 2.5D Temporal 2023, CC BY 4.0; estimativa por satélite' },
  limitations: 'Larguras sem cadastro, calçadas, meio-fio, janelas, portas e sinalização são ilustrativos. Volumes de exibição são recortados pelo corredor das vias. Pegadas originais preservadas em buildings.geojson. Terreno plano, sem fotos de fachadas.',
}, null, 2));
console.log(`${surfaces.length} superfícies em metros; ${details.length} detalhes visuais. Fachadas, calçadas e sinalização são ilustrativas.`);
