// Extrai o bairro inteiro (limite do IBGE mais uma faixa de contexto) para metros locais (X leste, Y norte, Z cima).
// Uso: node scripts/unreal/extract.mjs  ->  art/unreal/trecho.json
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
// Retangulo com o bairro e ~100 m de contexto: oeste, sul, leste, norte. O nucleo antigo vem primeiro nas listas para os lotes ja prontos manterem o numero.
export const AREA = [-1400, -540, 690, 940];
const naArea = (p, f = 0) => p[0] > AREA[0] - f && p[0] < AREA[2] + f && p[1] > AREA[1] - f && p[1] < AREA[3] + f;
const nucleo = (p, r) => Math.max(Math.abs(p[0]), Math.abs(p[1])) <= r;
const antigosPrimeiro = (l, teste) => [...l.filter(teste), ...l.filter((q) => !teste(q))];
const z0 = grade(0, 0), STEP = 10, X0 = -1500, Y0 = -700, NX = 231, NY = 181;
const heights = Array.from({ length: NY }, (_, j) => Array.from({ length: NX }, (_, i) => +(grade(X0 + i * STEP, Y0 + j * STEP) - z0).toFixed(3)));
const area = (q) => { let a = 0; for (let i = 0; i < q.length; i++) { const n = q[(i + 1) % q.length]; a += q[i][0] * n[1] - n[0] * q[i][1]; } return a / 2; };
const inside = (p, q) => { let r = false; for (let i = 0, j = q.length - 1; i < q.length; j = i++) if (q[i][1] > p[1] !== q[j][1] > p[1] && p[0] < ((q[j][0] - q[i][0]) * (p[1] - q[i][1])) / (q[j][1] - q[i][1]) + q[i][0]) r = !r; return r; };
const buildings = [];
for (const file of ['buildings', 'infill', 'plan']) for (const f of read(`public/data/${file}.geojson`)) {
  const polys = f.geometry.type === 'MultiPolygon' ? f.geometry.coordinates : [f.geometry.coordinates];
  polys.forEach((poly, k) => {
    let q = poly[0].slice(0, -1).map(xy);
    const c = [q.reduce((a, p) => a + p[0], 0) / q.length, q.reduce((a, p) => a + p[1], 0) / q.length];
    if (!naArea(c)) return;
    if (area(q) < 0) q.reverse();
    if (area(q) < 14 || buildings.some((b) => inside(c, b.ring))) return;
    buildings.push({ id: f.id ?? f.properties.id ?? `${file}-${buildings.length}-${k}`, file, source: f.properties.source, ring: q, center: c, area: +area(q).toFixed(1) });
  });
}
const edificios = antigosPrimeiro(buildings, (b) => nucleo(b.center, 640));
const cadastradas = read('public/data/streets.geojson').map((f) => ({ name: f.properties.name, kind: f.properties.kind, width: f.properties.width, sidewalk: f.properties.sidewalkWidth, osmId: f.properties.osmId, line: f.geometry.coordinates.map(xy) }))
  .filter((s) => s.line.some((p) => naArea(p, 40)));
// Fotografia do OpenStreetMap do retangulo inteiro: completa as vias fora do contorno do IBGE e traz faixas e sentido.
const osm = JSON.parse(fs.readFileSync('art/unreal/osm-bairro.json')), porId = new Map(osm.vias.map((v) => [v.id, v])), tem = new Set(cadastradas.map((s) => s.osmId));
const LARG = { primary: 9.9, primary_link: 5, secondary: 9, secondary_link: 5, tertiary: 9, tertiary_link: 5, residential: 7.5, unclassified: 7, service: 4.6 };
const extras = osm.vias.filter((v) => LARG[v.tipo] && !tem.has(v.id) && !v.tunel).map((v) => ({ name: v.nome ?? 'Via sem nome cadastrado', kind: v.tipo, width: LARG[v.tipo], sidewalk: 2, osmId: v.id, line: v.linha, contexto: true })).filter((s) => s.line.some((p) => naArea(p)));
// O cadastro do site vem cortado no contorno do IBGE. Onde o corte tirou mais de 5 m, vale a linha inteira do OpenStreetMap, uma vez por via.
const comp = (l) => l.slice(1).reduce((t, p, i) => t + Math.hypot(p[0] - l[i][0], p[1] - l[i][1]), 0), soma = new Map(), vistas = new Set();
for (const s of cadastradas) soma.set(s.osmId, (soma.get(s.osmId) ?? 0) + comp(s.line));
const pontas = [];
for (const s of cadastradas) {
  const o = porId.get(s.osmId);
  if (!o || comp(o.linha) - soma.get(s.osmId) < 5 || vistas.has(s.osmId)) continue;
  vistas.add(s.osmId);
  // So os pedacos que faltam entram, no fim da lista: o que ja estava no nucleo continua igual, na mesma ordem.
  const pecas = cadastradas.filter((q) => q.osmId === s.osmId).map((q) => q.line), perto = (p) => pecas.some((l) => l.slice(1).some((b, i) => { const a = l[i], v = [b[0] - a[0], b[1] - a[1]], t = Math.max(0, Math.min(1, ((p[0] - a[0]) * v[0] + (p[1] - a[1]) * v[1]) / (v[0] ** 2 + v[1] ** 2 || 1))); return Math.hypot(a[0] + v[0] * t - p[0], a[1] + v[1] * t - p[1]) < 1.5; }));
  const quer = pecas.flatMap((l) => [l[0], l.at(-1)]); let at = [];
  const fecha = () => { if (at.length > 1 && comp(at) > 3) pontas.push({ ...s, line: at, contexto: true, ponta: true }); at = []; };
  for (let i = 1; i < o.linha.length; i++) {
    const a = o.linha[i - 1], b = o.linha[i], m = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2], ca = perto(a), cb = perto(b);
    if (perto(m) && ca && cb) { fecha(); continue; }
    // o corte do contorno cai no meio de um segmento: comeca (ou termina) na ponta cadastrada, para as vias se ligarem
    const ponta = (p, q) => quer.filter((e) => Math.abs((q[0] - p[0]) * (e[1] - p[1]) - (q[1] - p[1]) * (e[0] - p[0])) / (Math.hypot(q[0] - p[0], q[1] - p[1]) || 1) < 1.5 && Math.hypot(e[0] - p[0], e[1] - p[1]) < Math.hypot(q[0] - p[0], q[1] - p[1])).sort((e, f) => Math.hypot(f[0] - p[0], f[1] - p[1]) - Math.hypot(e[0] - p[0], e[1] - p[1]))[0] ?? p;
    if (ca && !cb) { fecha(); at = [ponta(a, b), b]; } else if (!ca && cb) { at.push(...(at.length ? [] : [a]), ponta(b, a)); fecha(); } else at.push(...(at.length ? [b] : [a, b]));
  }
  fecha();
}
const streets = [...antigosPrimeiro(cadastradas, (s) => s.line.some((p) => nucleo(p, 680))), ...extras, ...pontas].map((s) => ({ ...s, faixas: porId.get(s.osmId)?.faixas ?? null }));
const seen = new Set();
const places = [...read('src/business.json'), ...read('public/data/places.geojson')].flatMap((f) => {
  const p = f.properties, at = xy(f.geometry.coordinates);
  if (!nucleo(at, 200)) return [];
  const key = p.name.toLowerCase().normalize('NFD').replace(/[^a-z0-9]/g, '') + Math.round(at[0] / 30) + Math.round(at[1] / 30);
  if (seen.has(key)) return []; seen.add(key);
  const s = typeof p.source === 'object' ? p.source : { name: p.source };
  return [{ id: f.id ?? p.id, name: p.name, category: p.category, subtype: p.subtype ?? null, address: p.address ?? null, street: p.referenceStreet ?? null, at,
    lon: f.geometry.coordinates[0], lat: f.geometry.coordinates[1], entrance: null, entranceStatus: 'não verificada em campo',
    source: s.name, sourceUrl: s.url ?? null, license: s.license ?? null, sourceUpdatedAt: s.updatedAt ?? null, accessedAt: s.accessedAt ?? null }];
});
const lines = JSON.parse(fs.readFileSync('src/transit.json'));
const transit = (Array.isArray(lines) ? lines : Object.values(lines)).filter((l) => l.path?.some((p) => { const q = xy(p); return Math.hypot(q[0] + 83.4, q[1] - 32.8) < 45; })).map((l) => l.line);
fs.mkdirSync('art/unreal', { recursive: true });
fs.writeFileSync('art/unreal/trecho.json', JSON.stringify({ origin, units: 'm; X leste, Y norte, Z cima', z0: +z0.toFixed(3), area: AREA, limite: JSON.parse(fs.readFileSync('src/region.json')).geometry.coordinates[0].slice(0, -1).map(xy), relief: { x0: X0, y0: Y0, step: STEP, heights }, streets, buildings: edificios, places }));
// O catalogo que o site e o jogo mostram vem de scripts/catalogo.py; aqui os locais so orientam as fachadas.
console.log({ z0, ruas: streets.length, edificios: buildings.length, trecho: buildings.filter((b) => nucleo(b.center, 150)).length, vindasDoOsm: extras.length, locais: places.length, linhas: [...new Set(transit)], cotas: [heights.flat().reduce((a, b) => Math.min(a, b)), heights.flat().reduce((a, b) => Math.max(a, b))] });
