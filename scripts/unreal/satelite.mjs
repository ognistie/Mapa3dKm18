// Evidencias abertas para o trecho: altura das edificacoes, copas e atributos viarios. Rodar depois de extract.mjs:
//   npm i --no-save geotiff && node scripts/unreal/satelite.mjs
// Fontes: Google Open Buildings 2.5D Temporal (CC BY 4.0, 2023), Meta/WRI Canopy Height v1 (CC BY 4.0), OpenStreetMap (ODbL).
// Estimativas por satelite, nao levantamento: servem a proporcao visual, nao a cadastro.
import { fromUrl } from 'geotiff';
import fs from 'node:fs';
const T = JSON.parse(fs.readFileSync('art/unreal/trecho.json')), O = T.origin, RAIO = 690, rad = Math.PI / 180;
const lonLat = (x, y) => [O.lon + x / (111320 * Math.cos(O.lat * rad)), O.lat + y / 110574];
const xy = (lon, lat) => [+((lon - O.lon) * 111320 * Math.cos(O.lat * rad)).toFixed(2), +((lat - O.lat) * 110574).toFixed(2)];
const utm23s = ([lon, lat]) => {
  const a = 6378137, f = 1 / 298.257223563, e = f * (2 - f), k = 0.9996, p = lat * rad, N = a / Math.sqrt(1 - e * Math.sin(p) ** 2), t = Math.tan(p) ** 2, ep = e / (1 - e), C = ep * Math.cos(p) ** 2, A = (lon + 45) * rad * Math.cos(p);
  const M = a * ((1 - e / 4 - (3 * e * e) / 64 - (5 * e ** 3) / 256) * p - ((3 * e) / 8 + (3 * e * e) / 32 + (45 * e ** 3) / 1024) * Math.sin(2 * p) + ((15 * e * e) / 256 + (45 * e ** 3) / 1024) * Math.sin(4 * p) - ((35 * e ** 3) / 3072) * Math.sin(6 * p));
  return [k * N * (A + ((1 - t + C) * A ** 3) / 6) + 5e5, k * (M + N * Math.tan(p) * ((A * A) / 2 + ((5 - t + 9 * C + 4 * C * C) * A ** 4) / 24)) + 1e7];
};
const mercator = ([lon, lat]) => [lon * rad * 6378137, 6378137 * Math.log(Math.tan(Math.PI / 4 + (lat * rad) / 2))];
async function recorte(url, proj, blockSize) {
  const im = await (await fromUrl(url, { blockSize, cacheSize: 200 })).getImage(), [ox, oy] = im.getOrigin(), q = im.getResolution()[0];
  const c = [[-RAIO, -RAIO], [RAIO, -RAIO], [RAIO, RAIO], [-RAIO, RAIO]].map((p) => proj(lonLat(...p))), X = c.map((p) => p[0]), Y = c.map((p) => p[1]);
  const w = [Math.floor((Math.min(...X) - ox) / q), Math.floor((oy - Math.max(...Y)) / q), Math.ceil((Math.max(...X) - ox) / q), Math.ceil((oy - Math.min(...Y)) / q)];
  if (w[0] < 0 || w[1] < 0 || w[2] > im.getWidth() || w[3] > im.getHeight()) throw new Error('Recorte fora do bloco: ' + url);
  const b = await im.readRasters({ window: w }), W = w[2] - w[0], H = w[3] - w[1];
  return (x, y, k = 0) => { const p = proj(lonLat(x, y)), i = Math.floor((p[0] - ox) / q) - w[0], j = Math.floor((oy - p[1]) / q) - w[1]; return i < 0 || j < 0 || i >= W || j >= H ? 0 : b[k][j * W + i]; };
}
const GOB = 'https://storage.googleapis.com/open-buildings-temporal-data/v1/geotiffs/94cec_2023_06_30/tile_0DKXrxHo1gQ.tif';
const CHM = 'https://dataforgood-fb-data.s3.amazonaws.com/forests/v1/alsgedi_global_v6_float/chm/210311121.tif';
const b = [...lonLat(-420, -360), ...lonLat(420, 400)].map((v) => v.toFixed(5));
const [alt, copa, osm] = await Promise.all([recorte(GOB, utm23s, 1 << 18), recorte(CHM, mercator, 1 << 22), fetch(`https://api.openstreetmap.org/api/0.6/map.json?bbox=${b}`).then((r) => { if (!r.ok) throw new Error('OSM ' + r.status); return r.json(); })]);
const dentro = (p, q) => { let r = false; for (let i = 0, j = q.length - 1; i < q.length; j = i++) if (q[i][1] > p[1] !== q[j][1] > p[1] && p[0] < ((q[j][0] - q[i][0]) * (p[1] - q[i][1])) / (q[j][1] - q[i][1]) + q[i][0]) r = !r; return r; };
// altura: grade de 2 m por edificacao, preservada para cada lote poder amostrar a sua parte
const alturas = [], PASSO = 2, n = Math.floor((2 * RAIO) / PASSO) + 1;
for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const x = -RAIO + i * PASSO, y = -RAIO + j * PASSO; alturas.push(alt(x, y, 2) > 0.3 ? Math.round(alt(x, y, 1) * 10) : 0); }
// arvores: maximos locais de copa com pelo menos 3 m; distancia minima cresce com a altura
const cand = [];
for (let y = -RAIO; y <= RAIO; y += 1.1) for (let x = -RAIO; x <= RAIO; x += 1.1) {
  const h = copa(x, y); if (h < 3) continue;
  let max = true, area = 0; for (let dy = -3; dy <= 3; dy++) for (let dx = -3; dx <= 3; dx++) { const k = copa(x + dx * 1.1, y + dy * 1.1); if (k > h) max = false; if (k >= 3) area++; }
  if (max && area >= 8) cand.push([+x.toFixed(1), +y.toFixed(1), h]);
}
cand.sort((p, q) => q[2] - p[2]); const arvores = [], G = new Map(), cel = (x, y) => Math.floor(x / 8) + ',' + Math.floor(y / 8);
for (const c of cand) { let ok = true; for (let i = -1; i < 2; i++) for (let j = -1; j < 2; j++) for (const o of G.get(cel(c[0] + i * 8, c[1] + j * 8)) ?? []) if (Math.hypot(o[0] - c[0], o[1] - c[1]) < 2.6 + 0.28 * c[2]) ok = false; if (!ok) continue; arvores.push(c); const k = cel(c[0], c[1]); G.set(k, [...(G.get(k) ?? []), c]); }
const nos = { faixas: [], lombadas: [], pare: [], semaforos: [], pontos: [] }, vias = {};
for (const e of osm.elements) {
  const t = e.tags ?? {};
  if (e.type === 'way' && t.highway) vias[e.id] = { nome: t.name ?? null, maoUnica: t.oneway === 'yes', faixas: t.lanes ? +t.lanes : null };
  if (e.type !== 'node') continue;
  const p = xy(e.lon, e.lat), k = t.highway === 'crossing' ? 'faixas' : t.traffic_calming === 'hump' ? 'lombadas' : t.highway === 'stop' ? 'pare' : t.highway === 'traffic_signals' ? 'semaforos' : t.highway === 'bus_stop' ? 'pontos' : null;
  if (k) nos[k].push(k === 'pontos' ? { p, abrigo: t.shelter ?? null, banco: t.bench ?? null } : p);
}
const med = []; for (const e of T.buildings) { const v = []; const X = e.ring.map((p) => p[0]), Y = e.ring.map((p) => p[1]); for (let y = Math.min(...Y); y < Math.max(...Y); y += 1.5) for (let x = Math.min(...X); x < Math.max(...X); x += 1.5) if (dentro([x, y], e.ring) && alt(x, y, 2) > 0.3) v.push(alt(x, y, 1)); if (v.length > 4) med.push(v.sort((a, c) => a - c)[v.length >> 1]); }
med.sort((a, c) => a - c);
fs.writeFileSync('art/unreal/satelite.json', JSON.stringify({ consulta: new Date().toISOString().slice(0, 10), fontes: [{ nome: 'Google Open Buildings 2.5D Temporal, 2023', licenca: 'CC BY 4.0', url: GOB }, { nome: 'Meta/WRI High Resolution Canopy Height v1', licenca: 'CC BY 4.0', url: CHM }, { nome: 'OpenStreetMap contributors', licenca: 'ODbL 1.0', url: 'https://www.openstreetmap.org/copyright' }], limite: 'Alturas e copas estimadas por modelo a partir de satelite; sem verificacao em campo.', altura: { x0: -RAIO, y0: -RAIO, passo: PASSO, n, dm: alturas }, arvores, vias, nos }));
console.log({ edificios: T.buildings.length, comAltura: med.length, p10: med[(med.length * 0.1) | 0], mediana: med[med.length >> 1], p90: med[(med.length * 0.9) | 0], max: med.at(-1), arvores: arvores.length, noTrecho: arvores.filter((a) => Math.abs(a[0]) < 165 && a[1] > -150 && a[1] < 185).length, nos: Object.fromEntries(Object.entries(nos).map(([k, v]) => [k, v.length])) });
