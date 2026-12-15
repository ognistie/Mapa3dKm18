import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { point, pointOnFeature, polygon, nearestPointOnLine } from '@turf/turf';
import type { Feature, Point } from 'geojson';
import { booleanWithin } from '@turf/turf';
import { BOUNDARY, inside } from '../src/neighborhood';
type Element = {
  type: string;
  id: number;
  lon?: number;
  lat?: number;
  nodes?: number[];
  timestamp?: string;
  version?: number;
  tags?: Record<string, string>;
};
const input = JSON.parse(readFileSync('.cache/osm-map.json', 'utf8')) as {
  elements: Element[];
};
const nodePositions = new Map(
  input.elements
    .filter((e) => e.type === 'node')
    .map((e) => [e.id, [e.lon!, e.lat!]]),
);
const streets = JSON.parse(readFileSync('public/data/streets.geojson', 'utf8'));
const parks: Feature[] = [];
const places: Feature<Point>[] = [];
for (const e of input.elements) {
  const tags = e.tags ?? {};
  if (
    tags.disused === 'yes' ||
    tags.abandoned === 'yes' ||
    tags.shop === 'vacant'
  )
    continue;
  let category = '';
  if (tags.highway === 'traffic_signals') category = 'semaforo';
  else if (
    tags.highway === 'bus_stop' ||
    (tags.public_transport === 'platform' && tags.bus === 'yes')
  )
    category = 'onibus';
  else if (
    tags.highway === 'stop' ||
    tags.highway === 'give_way' ||
    tags.traffic_sign
  )
    category = 'placa';
  else if (
    (tags.name || tags.brand) &&
    (tags.shop ||
      [
        'restaurant',
        'cafe',
        'fast_food',
        'pharmacy',
        'bank',
        'fuel',
        'bar',
        'pub',
        'ice_cream',
      ].includes(tags.amenity))
  )
    category = 'comercio';
  else if (tags.name && (tags.office || tags.craft)) category = 'servico';
  else if (
    tags.leisure === 'park' ||
    (tags.name &&
      (['school', 'place_of_worship', 'marketplace'].includes(tags.amenity) ||
        ['cathedral', 'church'].includes(tags.building)))
  )
    category = 'referencia';
  if (!category) continue;
  let p: Feature<Point> | null = null;
  if (e.type === 'node' && e.lon !== undefined && e.lat !== undefined)
    p = point([e.lon, e.lat]);
  else if (
    e.type === 'way' &&
    e.nodes &&
    e.nodes.length >= 4 &&
    e.nodes[0] === e.nodes.at(-1)
  ) {
    const coords = e.nodes.map((id) => nodePositions.get(id));
    if (coords.every(Boolean)) {
      const area = polygon([coords as number[][]], {
        osmId: e.id,
        name: tags.name ?? null,
        source: '© OpenStreetMap ODbL 1.0',
      });
      if (tags.leisure === 'park' && booleanWithin(area, BOUNDARY))
        parks.push(area);
      if (!tags.name && !tags.brand && category === 'referencia') continue;
      p = pointOnFeature(area) as Feature<Point>;
    }
  }
  if (!p || !inside(p.geometry.coordinates)) continue;
  let nearestStreet = '',
    best = Infinity;
  // A mapped sidewalk or alley can be closer to the platform than the carriageway.
  // Reference the nearby vehicular street, without calling it the official stop name.
  const vehicular = streets.features.filter(
    (road: any) =>
      !['footway', 'path', 'steps', 'pedestrian'].includes(
        road.properties.kind,
      ) && !/^viela|^beco|^passagem/i.test(road.properties.name),
  );
  for (const road of vehicular.length ? vehicular : streets.features) {
    const nearest = nearestPointOnLine(road, p, { units: 'meters' });
    if (nearest.properties.dist < best) {
      best = nearest.properties.dist;
      nearestStreet = road.properties.name;
    }
  }
  const name =
    e.id === 534541144
      ? 'Praça Cristo Redentor'
      : tags.name ||
        tags.brand ||
        (category === 'onibus'
          ? `Parada de ônibus · ${nearestStreet}`
          : category === 'semaforo'
            ? `Semáforo · ${nearestStreet}`
            : tags.highway === 'stop'
              ? `Placa PARE · ${nearestStreet}`
              : tags.highway === 'give_way'
                ? `Dê a preferência · ${nearestStreet}`
                : `Placa cadastrada · ${nearestStreet}`);
  const isStop = tags.highway === 'stop';
  p.id = `osm-${e.type}-${e.id}`;
  p.properties = {
    name,
    category,
    subtype:
      tags.highway ||
      tags.shop ||
      tags.amenity ||
      tags.office ||
      tags.craft ||
      tags.leisure ||
      tags.building ||
      'cadastrado',
    address:
      [tags['addr:street'], tags['addr:housenumber']]
        .filter(Boolean)
        .join(', ') || null,
    referenceStreet: nearestStreet,
    streetDistance: Math.round(best),
    operator: tags.operator || tags.brand || null,
    hours: tags.opening_hours || null,
    phone: tags['contact:phone'] || tags.phone || null,
    website: tags.website?.startsWith('https://') ? tags.website : null,
    shelter:
      tags.shelter === 'yes' ? true : tags.shelter === 'no' ? false : null,
    bench: tags.bench === 'yes' ? true : tags.bench === 'no' ? false : null,
    sign: isStop
      ? 'PARE'
      : tags.highway === 'give_way'
        ? 'PREFERÊNCIA'
        : tags.traffic_sign || null,
    geometryPrecision:
      e.type === 'node'
        ? 'ponto cadastrado no OSM; precisão em campo não aferida'
        : 'ponto representativo de área cadastrada; entrada exata não identificada',
    source: {
      name: 'OpenStreetMap',
      url: `https://www.openstreetmap.org/${e.type}/${e.id}`,
      accessedAt: '2026-12-04',
      updatedAt: e.timestamp || null,
      version: e.version || null,
      license: 'ODbL-1.0',
    },
    evidence:
      e.id === 534541144
        ? [
            {
              title: 'Prefeitura de Osasco · área de abrangência',
              url: 'https://osasco.sp.gov.br/wp-content/uploads/2025/04/ss-abrangencia-anexo-a-b-min.pdf#page=96',
              note: 'Grafia da praça conforme a Prefeitura. Polígono de referência do OSM.',
            },
          ]
        : e.id === 552129576
          ? [
              {
                title: 'Imprensa Oficial do Município',
                url: 'https://osasco.sp.gov.br/site/wp-content/uploads/2017/07/httposasco.sp_.gov_.brcompsec1atosEd1364.pdf#page=95',
                note: 'Praça Joaquim dos Santos Ribeiro, conhecida como Praça do Samba.',
              },
            ]
          : tags.name === 'Swift'
            ? [
                {
                  title:
                    'Registro de endereço — Imprensa Oficial de Osasco, 19/07/2023, p. 77',
                  url: 'https://osasco.sp.gov.br/site/wp-content/uploads/2023/07/iomo-2475.pdf#page=77',
                  note: 'Corrobora o endereço 324, mas não certifica a coordenada OSM nem o funcionamento atual.',
                },
              ]
            : [],
    limitations:
      category === 'comercio' || category === 'servico'
        ? 'Cadastro público sujeito a desatualização. Funcionamento e entrada exata não verificados.'
        : 'Localização de referência cadastral. Formato, dimensões e orientação do objeto 3D são ilustrativos. Sem operação ou horários em tempo real.',
  };
  places.push(p);
}
writeFileSync(
  'src/parks.json',
  JSON.stringify({ type: 'FeatureCollection', features: parks }),
);
const collection = { type: 'FeatureCollection', features: places };
writeFileSync('public/data/places.geojson', JSON.stringify(collection));
mkdirSync('tests/fixtures', { recursive: true });
const nodeIds = new Set(
  places
    .filter((p) => String(p.id).startsWith('osm-node-'))
    .map((p) => Number(String(p.id).split('-').at(-1))),
);
writeFileSync(
  'tests/fixtures/osm-source-nodes.json',
  JSON.stringify(
    {
      source: 'OpenStreetMap API snapshot 2026-12-04',
      license: 'ODbL-1.0',
      nodes: input.elements
        .filter((e) => e.type === 'node' && nodeIds.has(e.id))
        .map((e) => ({ id: e.id, coordinates: [e.lon, e.lat] })),
    },
    null,
    2,
  ),
);
const counts = Object.fromEntries(
  ['semaforo', 'placa', 'onibus', 'comercio', 'servico', 'referencia'].map(
    (category) => [
      category,
      places.filter((p) => p.properties?.category === category).length,
    ],
  ),
);
writeFileSync(
  'public/data/places-metadata.json',
  JSON.stringify(
    {
      accessedAt: '2026-12-04',
      counts,
      boundary: 'src/region.json',
      source: 'OpenStreetMap API snapshot .cache/osm-map.json',
      license: 'https://www.openstreetmap.org/copyright',
      googlePlacesImported: false,
      completeness:
        'Amostra de elementos cadastrados; não é inventário completo. Não houve deslocamento das coordenadas nem geocodificação presumida de endereços.',
    },
    null,
    2,
  ),
);
console.log(counts);
console.log(
  places
    .filter((p) => ['comercio', 'servico'].includes(p.properties!.category))
    .map((p) => ({
      name: p.properties!.name,
      address: p.properties!.address,
      position: p.geometry.coordinates,
    })),
);
