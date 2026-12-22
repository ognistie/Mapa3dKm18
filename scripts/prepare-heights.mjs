// Altura estimada por satelite (Google Open Buildings 2.5D Temporal, 2023, CC BY 4.0) para as edificacoes do bairro.
//   npm i --no-save geotiff && node scripts/prepare-heights.mjs && npm run prepare:scene
// A mediana dos pixels dentro da pegada substitui os 6 m ilustrativos; sem evidencia suficiente, o valor antigo permanece.
import { fromUrl } from 'geotiff';
import fs from 'node:fs';
const URL_ = 'https://storage.googleapis.com/open-buildings-temporal-data/v1/geotiffs/94cec_2023_06_30/tile_0DKXrxHo1gQ.tif', rad = Math.PI / 180;
const utm23s = ([lon, lat]) => {
  const a = 6378137, f = 1 / 298.257223563, e = f * (2 - f), k = 0.9996, p = lat * rad, N = a / Math.sqrt(1 - e * Math.sin(p) ** 2), t = Math.tan(p) ** 2, ep = e / (1 - e), C = ep * Math.cos(p) ** 2, A = (lon + 45) * rad * Math.cos(p);
  const M = a * ((1 - e / 4 - (3 * e * e) / 64 - (5 * e ** 3) / 256) * p - ((3 * e) / 8 + (3 * e * e) / 32 + (45 * e ** 3) / 1024) * Math.sin(2 * p) + ((15 * e * e) / 256 + (45 * e ** 3) / 1024) * Math.sin(4 * p) - ((35 * e ** 3) / 3072) * Math.sin(6 * p));
  return [k * N * (A + ((1 - t + C) * A ** 3) / 6) + 5e5, k * (M + N * Math.tan(p) * ((A * A) / 2 + ((5 - t + 9 * C + 4 * C * C) * A ** 4) / 24)) + 1e7];
};
const arquivos = ['buildings', 'infill'].map((n) => `public/data/${n}.geojson`), dados = arquivos.map((a) => JSON.parse(fs.readFileSync(a, 'utf8')));
const poligonos = (g) => (g.type === 'Polygon' ? [g.coordinates] : g.coordinates).map((p) => p[0].map(utm23s));
const tudo = dados.flatMap((d) => d.features.flatMap((f) => poligonos(f.geometry).flat()));
const im = await (await fromUrl(URL_, { blockSize: 1 << 19, cacheSize: 200 })).getImage(), [ox, oy] = im.getOrigin(), q = im.getResolution()[0];
let [x0, y0, x1, y1] = [Infinity, Infinity, -Infinity, -Infinity]; for (const [x, y] of tudo) { x0 = Math.min(x0, x); y0 = Math.min(y0, y); x1 = Math.max(x1, x); y1 = Math.max(y1, y); }
const w = [Math.floor((x0 - ox) / q), Math.floor((oy - y1) / q), Math.ceil((x1 - ox) / q), Math.ceil((oy - y0) / q)];
if (w[0] < 0 || w[1] < 0 || w[2] > im.getWidth() || w[3] > im.getHeight()) throw new Error('Bairro fora do bloco de alturas');
const [, alt, pres] = await im.readRasters({ window: w }), W = w[2] - w[0];
const dentro = (x, y, r) => { let c = false; for (let i = 0, j = r.length - 1; i < r.length; j = i++) if (r[i][1] > y !== r[j][1] > y && x < ((r[j][0] - r[i][0]) * (y - r[i][1])) / (r[j][1] - r[i][1]) + r[i][0]) c = !c; return c; };
dados.forEach((d, n) => {
  let feitos = 0; const hs = [];
  for (const f of d.features) {
    if (!/ilustrativa|satélite/.test(f.properties.heightSource)) continue;          // preserva alturas informadas pela fonte
    const v = [];
    for (const r of poligonos(f.geometry)) {
      const X = r.map((p) => p[0]), Y = r.map((p) => p[1]);
      for (let j = Math.floor((oy - Math.max(...Y)) / q); j < (oy - Math.min(...Y)) / q; j++) for (let i = Math.floor((Math.min(...X) - ox) / q); i < (Math.max(...X) - ox) / q; i++) { const k = (j - w[1]) * W + i - w[0]; if (pres[k] > 0.3 && dentro(ox + (i + 0.5) * q, oy - (j + 0.5) * q, r)) v.push(alt[k]); }
    }
    if (v.length < 20) continue;
    v.sort((a, b) => a - b); f.properties.height = Math.min(120, Math.max(2.8, +v[v.length >> 1].toFixed(1))); hs.push(f.properties.height); feitos++;
    f.properties.heightSource = 'estimada por satélite, Google Open Buildings 2023; não medida em campo';
  }
  fs.writeFileSync(arquivos[n], JSON.stringify(d)); hs.sort((a, b) => a - b);
  console.log(arquivos[n], `${feitos}/${d.features.length}`, { p10: hs[(hs.length * 0.1) | 0], mediana: hs[hs.length >> 1], p90: hs[(hs.length * 0.9) | 0], max: hs.at(-1) });
});
