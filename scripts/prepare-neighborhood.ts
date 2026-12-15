import { readFileSync, writeFileSync, createReadStream } from 'node:fs';
import { createGunzip } from 'node:zlib';
import { createInterface } from 'node:readline';
import { along, bbox, booleanPointInPolygon, featureCollection, intersect, length, lineSplit, lineString, point, polygon, booleanIntersects } from '@turf/turf';
import type { Feature, Polygon, MultiPolygon, LineString, Position } from 'geojson';

const boundary = JSON.parse(readFileSync('.cache/boundary.geojson', 'utf8')).features[0] as Feature<Polygon>;
boundary.properties = { ...boundary.properties, sourceUrl: 'https://www.teraserv.com.br/ferramentas/coordenadas-de-bairros/sp/osasco/km-18', retrievedAt: '2026-12-04', limitation: 'Contorno simplificado atribuído ao IBGE/Censo 2022 via Teraserv. Não verificado contra a malha original ou alterações municipais posteriores.' };
writeFileSync('src/region.json', JSON.stringify(boundary));
const extent = bbox(boundary);
const buildings: Feature<Polygon | MultiPolygon>[] = [];
const roads: Feature<LineString>[] = [];
const intersectsBounds = (f: Feature<Polygon | MultiPolygon>) => { const b = bbox(f); return b[0] <= extent[2] && b[2] >= extent[0] && b[1] <= extent[3] && b[3] >= extent[1]; };
const lines = createInterface({ input: createReadStream('.cache/buildings-ms.csv.gz').pipe(createGunzip()), crlfDelay: Infinity });
let index = 0;
for await (const row of lines) {
  const f = JSON.parse(row) as Feature<Polygon | MultiPolygon>;
  if (!intersectsBounds(f)) continue;
  const clipped = intersect(featureCollection([f, boundary]));
  if (!clipped) continue;
  const supplied = Number(f.properties?.height);
  buildings.push({ ...clipped, id: `ms-${index++}`, properties: { name: 'Edificação detectada', height: supplied > 0 ? Math.min(supplied, 150) : 6, heightSource: supplied > 0 ? 'estimativa da base Microsoft' : 'altura ilustrativa de 6 m; não medida', source: 'Microsoft Global ML Building Footprints', sourceUrl: 'https://github.com/microsoft/GlobalMLBuildingFootprints', license: 'CDLA-Permissive-2.0' } });
}
type Element = { type: string; id: number; lat?: number; lon?: number; nodes?: number[]; tags?: Record<string, string> };
const osm = JSON.parse(readFileSync('.cache/osm-map.json', 'utf8')) as { elements: Element[] };
const nodes = new Map(osm.elements.filter(e => e.type === 'node').map(e => [e.id, [e.lon!, e.lat!]]));
const allowed = new Set(['residential', 'living_street', 'tertiary', 'secondary', 'primary', 'service', 'pedestrian', 'footway', 'path', 'unclassified', 'steps']);
for (const e of osm.elements) {
  if (e.type !== 'way' || !e.nodes) continue;
  const coords = e.nodes.map(n => nodes.get(n)).filter((p): p is number[] => Boolean(p));
  if (coords.length !== e.nodes.length || coords.length < 2) continue;
  const tags = e.tags ?? {};
  if (tags.building && coords.length >= 4 && e.nodes[0] === e.nodes.at(-1)) {
    const f = polygon([coords]);
    if (!intersectsBounds(f) || buildings.some(b => booleanIntersects(b, f))) continue;
    const clipped = intersect(featureCollection([f, boundary]));
    if (clipped) {
      const supplied = Number.parseFloat(tags.height || '') || Number(tags['building:levels']) * 3;
      buildings.push({ ...clipped, id: `osm-${e.id}`, properties: { name: tags.name || 'Edificação OSM', height: supplied > 0 ? Math.min(supplied, 150) : 6, heightSource: supplied > 0 ? 'altura informada ou derivada de pavimentos OSM; não medida em campo' : 'altura ilustrativa de 6 m; não medida', source: 'OpenStreetMap', sourceUrl: `https://www.openstreetmap.org/way/${e.id}`, license: 'ODbL-1.0' } });
    }
  }
  if (!allowed.has(tags.highway) || ['private', 'no'].includes(tags.access || '') || tags.area === 'yes') continue;
  const original = lineString(coords);
  const split = lineSplit(original, boundary);
  const pieces = split.features.length ? split.features : [original];
  let part = 0;
  for (const segment of pieces) {
    if (!booleanPointInPolygon(along(segment, length(segment) / 2), boundary)) continue;
    // LineSplit preserves existing vertices, including OSM junctions.
    roads.push({ ...segment, id: `osm-${e.id}-${part++}`, properties: { name: tags.name || 'Via sem nome cadastrado', kind: tags.highway, osmId: e.id, source: 'OpenStreetMap', license: 'ODbL-1.0' } });
  }
}
// Geometry is clipped, not just filtered by center point.
writeFileSync('public/data/buildings.geojson', JSON.stringify(featureCollection(buildings)));
writeFileSync('public/data/streets.geojson', JSON.stringify(featureCollection(roads)));
writeFileSync('public/data/neighborhood-metadata.json', JSON.stringify({ retrievedAt: '2026-12-04', boundary: boundary.properties, buildings: buildings.length, streets: roads.length, microsoftIndex: 'https://bfppub.blob.core.windows.net/%24web/2026-11-12/dataset-links.csv', quadkey: '210311121', sources: ['https://api.openstreetmap.org/api/0.6/map.json?bbox=-46.8067,-23.5342,-46.7882,-23.5227', 'https://github.com/microsoft/GlobalMLBuildingFootprints'], licenses: ['https://cdla.dev/permissive-2-0/', 'https://www.openstreetmap.org/copyright'], notes: 'Maquete aproximada: telhados detectados automaticamente, alturas em grande parte ilustrativas, terreno plano. Não usar como levantamento cadastral, navegação real ou modelo de inundação.' }, null, 2));
console.log(`${buildings.length} edificações e ${roads.length} trechos recortados ao KM 18.`);
