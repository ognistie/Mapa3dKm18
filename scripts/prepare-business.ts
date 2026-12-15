import { readFileSync, writeFileSync } from 'node:fs';
import { inside } from '../src/neighborhood';
import { local, dist, projection } from '../src/walk-world';
import { placesSchema } from '../src/places';
import type { FeatureCollection, LineString } from 'geojson';
const read = (path: string) => JSON.parse(readFileSync(path, 'utf8'));
const osm = placesSchema.parse(read('public/data/places.geojson')).features;
const streets: FeatureCollection<LineString> = read(
  'public/data/streets.geojson',
);
const links = streets.features
  .filter((f) => Number(f.properties?.width) >= 4)
  .flatMap((f) => {
    const p = f.geometry.coordinates.map(local);
    return p
      .slice(1)
      .map((b, i) => ({ a: p[i], b, name: f.properties!.name as string }));
  });
const clean = (s: string) =>
  s
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .toLowerCase()
    .replace(/[^a-z0-9]/g, '');
type Row = {
  id: string;
  title: string;
  basic_category: string;
  confidence: number;
  lon: number;
  lat: number;
  operating_status: string | null;
  addresses: { freeform: string; locality: string }[] | null;
  sources: { dataset: string; license: string; update_time: string }[];
};
const rows: Row[] = read('.cache/exact.json');
const features = [];
const disputed = ['Buffet and Party Space', 'Casa dos Rolamentos Osasco'];
const checks: Record<string, string> = {
  'Johnny.C': 'https://linktr.ee/barjohnny.c',
  'Ranchão do Pescador':
    'https://www.aeaosasco.org.br/ranchao-do-pescador-bar-e-restaurante/',
};
const used = osm.map((f) => ({
  p: local(f.geometry.coordinates),
  key: clean(f.properties.name),
}));
for (const n of rows.sort(
  (a, b) => b.confidence - a.confidence || a.id.localeCompare(b.id),
)) {
  const category = n.basic_category,
    address = n.addresses?.[0],
    point = [n.lon, n.lat];
  if (
    !n.title ||
    disputed.includes(n.title) ||
    /carapicuíba|quita[uú]na/i.test(n.title) ||
    n.title.length > 65 ||
    n.confidence < 0.9 ||
    !inside(point) ||
    !category ||
    !address?.freeform ||
    clean(address.locality || '') !== 'osasco'
  )
    continue;
  if (n.operating_status && n.operating_status !== 'open') continue;
  if (
    !n.sources.length ||
    n.sources.some((s) => s.license !== 'CDLA-Permissive-2.0')
  )
    continue;
  if (
    !/store|restaurant|eatery|bar$|gym|fitness|shopping|auto_dealer|automotive_service|animal_or_pet|laundry|brewery|food_truck|party_service|casual_eatery|personal_or_beauty_service|dental_clinic/.test(
      category,
    )
  )
    continue;
  const p = local(point),
    key = clean(n.title);
  if (
    used.some(
      (v) =>
        dist(v.p, p) < 95 &&
        (key.includes(v.key) || v.key.includes(key) || dist(v.p, p) < 2),
    )
  )
    continue;
  let best = Infinity,
    name = '';
  const street = clean(address.freeform.split(',')[0]).replace(
    /^(avenida|rua|av|r)/,
    '',
  );
  if (street.length < 4) continue;
  for (const l of links) {
    const normalized = clean(l.name).replace(/^(avenida|rua|av|r)/, '');
    if (!normalized||!street.includes(normalized) && !normalized.includes(street)) continue;
    const d = dist(p, projection(p, l.a, l.b));
    if (d < best) {
      best = d;
      name = l.name;
    }
  }
  if (best > 45) continue;
  used.push({ p, key });
  features.push({
    type: 'Feature',
    id: 'overture-' + n.id,
    geometry: { type: 'Point', coordinates: point },
    properties: {
      name: n.title,
      category: /service|laundry|clinic/.test(category) ? 'servico' : 'comercio',
      subtype: category,
      address: address.freeform,
      referenceStreet: name,
      streetDistance: Math.round(best),
      operator: null,
      website: null,
      shelter: null,
      bench: null,
      sign: null,
      geometryPrecision:
        'Ponto Overture · porta e atividade atual sem confirmação',
      source: {
        name: 'Overture Maps',
        url: 'https://explore.overturemaps.org/?id=' + n.id,
        accessedAt: '2026-12-14',
        updatedAt: n.sources[0].update_time || null,
        version: null,
        license: 'CDLA-Permissive-2.0',
      },
      evidence: [
        ...(checks[n.title]
          ? [
              {
                title: 'Conferir endereço publicado',
                url: checks[n.title],
                note: 'Corrobora o endereço. Porta sem validação.',
              },
            ]
          : []),
        {
          title: 'Overture Places · ' + n.sources[0].dataset,
          url: 'https://docs.overturemaps.org/guides/places/',
          note: 'Versão 2026-11-18.0. Endereço compatível com via a até 45 m.',
        },
      ],
      limitations:
        'Cadastro sem validação em campo. Eventual vitrine 3D é ilustrativa.',
    },
  });
}
const collection = placesSchema.parse({ type: 'FeatureCollection', features });
writeFileSync('src/business.json', JSON.stringify(collection));
console.log(
  features.length,
  features.map((f) => f.properties.name).join(' | '),
);
