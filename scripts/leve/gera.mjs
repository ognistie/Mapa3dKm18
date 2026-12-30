// Transforma o bairro do Blender (art/unreal/glb + layout.json) no pacote do motor leve, em public/leve. Uso: npm run gera:leve
import { readFileSync, writeFileSync, mkdirSync, readdirSync, rmSync, existsSync } from 'node:fs';
import { gzipSync } from 'node:zlib';
import sharp from 'sharp';
import { grupos, Monte, Arquivo, MAT, ID, cor8, reduz, empacota } from './malha.mjs';
const GLB = 'art/unreal/glb/', SAI = 'public/leve/', J = JSON.parse(readFileSync('art/unreal/layout.json', 'utf8')), t0 = Date.now(), so = process.argv.slice(2);
const diz = (...a) => console.log(((Date.now() - t0) / 1000).toFixed(0) + 's', ...a), LADO = 100, [AX0, AY0, AX1, AY1] = J.area, X0 = AX0, Z0 = -AY1, NX = Math.ceil((AX1 - AX0) / LADO), NZ = Math.ceil((AY1 - AY0) / LADO);
if (!existsSync(GLB + 'vias_00.glb')) { console.error('Faltam os GLB do Blender. Rode antes: blender -b --python scripts/unreal/trecho.py'); process.exit(1); }
mkdirSync(SAI + 'c', { recursive: true }); mkdirSync(SAI + 'tex', { recursive: true });
const rel = J.relevo, RL = rel.z.length, RC = rel.z[0].length;
const terreno = (x, z) => { const u = Math.max(0, Math.min(RC - 1.001, (x - rel.x0) / rel.passo)), v = Math.max(0, Math.min(RL - 1.001, (-z - rel.y0) / rel.passo)), i = u | 0, j = v | 0, f = u - i, g = v - j; return (rel.z[j][i] * (1 - f) + rel.z[j][i + 1] * f) * (1 - g) + (rel.z[j + 1][i] * (1 - f) + rel.z[j + 1][i + 1] * f) * g; };
const celula = (x, z) => Math.max(0, Math.min(NX - 1, ((x - X0) / LADO) | 0)) + NX * Math.max(0, Math.min(NZ - 1, ((z - Z0) / LADO) | 0));

// ---------------------------------------------------------------- texturas
if (!so.includes('--sem-texturas')) {
  const T = 'art/unreal/texturas/T_', acha = (n) => [n + '.jpg', n + '.png'].map((q) => T + q).find(existsSync);
  await Promise.all(MAT.camadas.map(async (n) => {
    for (const [lado, pasta] of [[1024, 'a'], [512, 'm']]) {
      await sharp(acha(n + '_C')).resize(lado, lado).removeAlpha().webp({ quality: 82 }).toFile(`${SAI}tex/${n}_${pasta}.webp`);
      if (pasta === 'a') continue;
      const [nor, rug] = await Promise.all([acha(n + '_N'), acha(n + '_R')].map((f) => sharp(f).resize(512, 512).removeAlpha().toColourspace('srgb').raw().toBuffer())), o = Buffer.alloc(512 * 512 * 3);
      for (let i = 0; i < 512 * 512; i++) { o[i * 3] = nor[i * 3]; o[i * 3 + 1] = nor[i * 3 + 1]; o[i * 3 + 2] = rug[i * 3 + 1]; }
      await sharp(o, { raw: { width: 512, height: 512, channels: 3 } }).webp({ quality: 88, smartSubsample: true }).toFile(`${SAI}tex/${n}_n.webp`);
    }
  }));
  await sharp(T + 'Macro_M.png').resize(256, 256).removeAlpha().webp({ quality: 85 }).toFile(SAI + 'tex/Macro.webp'); diz('texturas', MAT.camadas.length);
}

// ---------------------------------------------------------------- malhas unidas por quadra
const Q = Array.from({ length: NX * NZ }, () => ({ o: new Monte(), fio: new Monte() })), casas = {}, conta = {};
function soma(alvo, g, escolhe) {
  const { P, N, C, cn, I, m } = g, k = C ? (C instanceof Uint16Array ? 1 / 65535 : C instanceof Uint8Array ? 1 / 255 : 1) : 0, mapa = new Map();
  for (let t = 0; t < I.length; t += 3) {
    const o = escolhe ? escolhe(I[t], I[t + 1], I[t + 2]) : alvo; let mp = mapa.get(o); if (!mp) mapa.set(o, (mp = new Map())); const v = [0, 0, 0];
    for (let c = 0; c < 3; c++) { const i = I[t + c]; let q = mp.get(i); if (q === undefined) { q = o.vert(P[i * 3], P[i * 3 + 1], P[i * 3 + 2], N[i * 3], N[i * 3 + 1], N[i * 3 + 2], C ? cor8(C[i * cn] * k) : 255, C ? cor8(C[i * cn + 1] * k) : 255, C ? cor8(C[i * cn + 2] * k) : 255, C && cn > 3 ? Math.round(C[i * cn + 3] * k * 255) : 255, m); mp.set(i, q); } v[c] = q; }
    o.tri(v[0], v[1], v[2]);
  }
}
for (const f of readdirSync(GLB).filter((f) => f.endsWith('.glb') && f !== 'kit.glb' && !f.includes('_mudou_')).sort())
  for (const g of grupos(GLB + f)) {
    const tipo = g.nome.split('_')[1], P = g.P; conta[tipo] = (conta[tipo] ?? 0) + g.I.length / 3;
    if (tipo === 'Casa' || tipo === 'Torre') { soma((casas[g.nome] ??= new Monte()), g); continue; }
    const fio = tipo === 'Fiacao'; soma(null, g, (a, b, c) => { const q = Q[celula((P[a * 3] + P[b * 3] + P[c * 3]) / 3, (P[a * 3 + 2] + P[b * 3 + 2] + P[c * 3 + 2]) / 3)]; return fio ? q.fio : q.o; });
  }
diz('malhas', Q.reduce((s, q) => s + q.o.nt + q.fio.nt, 0), 'triangulos', JSON.stringify(conta));

// ---------------------------------------------------------------- mobilia (kit) com tres niveis
const kit = {}; for (const g of grupos(GLB + 'kit.glb')) soma((kit[g.nome] ??= new Monte()), g);
const FRENTE = /Janela|Basculante|Porta|Portao|Loja|Vitrine|Cartazes|Numero|Interfone|Medidor|CaixaCorreio|GuardaCorpo|PlacaRua/;
/** Longe, janela e porta viram uma placa com a cor media e, se tiver, o vidro. */
function placa(o) {
  const P = o.P.a, c = [1e9, 1e9, 1e9, -1e9, -1e9, -1e9]; for (let i = 0; i < o.nv; i++) for (let k = 0; k < 3; k++) { c[k] = Math.min(c[k], P[i * 3 + k]); c[k + 3] = Math.max(c[k + 3], P[i * 3 + k]); }
  const soma3 = { v: [0, 0, 0, 0], f: [0, 0, 0, 0] }, peso = {}, vid = [ID.get('Vidro'), ID.get('VidroClaro'), ID.get('VidroLoja'), ID.get('Escuro')]; let vb = [1e9, 1e9, -1e9, -1e9];
  for (let t = 0; t < o.I.n; t += 3) {
    const [a, b, d] = o.I.a.subarray(t, t + 3), ar = Math.abs((P[b * 3] - P[a * 3]) * (P[d * 3 + 1] - P[a * 3 + 1]) - (P[d * 3] - P[a * 3]) * (P[b * 3 + 1] - P[a * 3 + 1])) / 2 * Math.max(0, o.N.a[a * 3 + 2]), m = o.M.a[a], e = vid.includes(m), s = soma3[e ? 'v' : 'f'];
    for (let k = 0; k < 3; k++) s[k] += o.C.a[a * 4 + k] * ar; s[3] += ar; if (e && ar > 1e-4) for (const i of [a, b, d]) vb = [Math.min(vb[0], P[i * 3]), Math.min(vb[1], P[i * 3 + 1]), Math.max(vb[2], P[i * 3]), Math.max(vb[3], P[i * 3 + 1])]; if (!e) peso[m] = (peso[m] ?? 0) + ar;
  }
  const n = new Monte(), z = c[5], quadro = (x0, y0, x1, y1, zz, cor, m) => { const q = [[x0, y0], [x1, y0], [x1, y1], [x0, y1]].map(([x, y]) => n.vert(x, y, zz, 0, 0, 1, ...cor, 255, m)); n.tri(q[0], q[1], q[2]); n.tri(q[0], q[2], q[3]); };
  const med = (s) => (s[3] > 0 ? [0, 1, 2].map((k) => Math.round(s[k] / s[3])) : [200, 200, 200]), mf = Number(Object.entries(peso).sort((a, b) => b[1] - a[1])[0]?.[0] ?? ID.get('Aluminio'));
  quadro(c[0], c[1], c[3], c[4], z - .01, med(soma3.f), mf); if (soma3.v[3] > .2 * (soma3.v[3] + soma3.f[3])) quadro(...vb, z, [255, 255, 255], ID.get('Vidro')); return n;
}
const arqKit = new Arquivo(), metaKit = {}, longeKit = {}; let tk = [0, 0, 0];
for (const [n, o] of Object.entries(kit).sort()) {
  const movel = /Movel/.test(n), veic = /Carro|Moto|Onibus|Bike/.test(n), I0 = reduz(o, veic ? .006 : .004), I1 = reduz(o, veic ? .035 : movel ? .03 : .02), L2 = FRENTE.test(n) ? placa(o) : reduz(o, veic ? .11 : movel ? .12 : .07); longeKit[n] = L2.nt ? L2 : I1.nt ? I1 : I0;
  let r = 0, h = 0, b = 1e9; for (let i = 0; i < o.nv; i++) { r = Math.max(r, Math.hypot(o.P.a[i * 3], o.P.a[i * 3 + 2])); h = Math.max(h, o.P.a[i * 3 + 1]); b = Math.min(b, o.P.a[i * 3 + 1]); }
  const niveis = [I0, I1.nt ? I1 : I0, longeKit[n]].map((q) => arqKit.poe(empacota(q)));
  metaKit[n.slice(3)] = { r: +r.toFixed(2), b: +b.toFixed(2), h: +h.toFixed(2), n: niveis }; niveis.forEach((q, i) => (tk[i] += q[1] / 3));
}
writeFileSync(SAI + 'kit.bin', gzipSync(arqKit.dados, { level: 9 })); diz('kit', Object.keys(metaKit).length, 'pecas', tk.join(' / '), 'triangulos', (arqKit.n / 1e6).toFixed(1), 'MB');

// ---------------------------------------------------------------- mesmas limpezas do mapa do Unreal: faixa livre, portas e acessos
const seg = (px, py, ax, ay, bx, by) => { const dx = bx - ax, dy = by - ay, t = Math.max(0, Math.min(1, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy || 1))); return [Math.hypot(ax + t * dx - px, ay + t * dy - py), ax + t * dx, ay + t * dy]; };
const B1 = [[-27.4, 30.7], [30, 36.4], [89.7, 42.4], [97.05, -29.3], [101.7, -76.9], [63.6, -81.4], [-12, -90.5], [-19.8, -28]], B2 = [[-39.3, 146.1], [-27.4, 30.7], [-19.8, -28], [-12, -90.5], [-77, -96.4], [-148, -103.4], [-234, -111.6], [-221, 10], [-204.7, 152.3], [-171.5, 149.9], [-121.2, 144.2], [-95.6, 141.8], [-74.1, 142.6]];
const linhas = [...[B1, B2].flatMap((B) => B.map((a, i) => [...a, ...B[(i + 1) % B.length], 3.1])), ...J.rotas.flatMap((r) => r.pontos.map((a, i) => [a[0], a[1], ...r.pontos[(i + 1) % r.pontos.length].slice(0, 2), 2.2]))], naFaixa = (x, y) => linhas.some((l) => Math.abs(l[0] - x) < 60 && Math.abs(l[1] - y) < 60 && seg(x, y, l[0], l[1], l[2], l[3])[0] < l[4]);
const portas = J.interiores.map((q) => q.entrada), inst = [], trecho = JSON.parse(readFileSync('art/unreal/trecho.json', 'utf8'));
for (const e of J.instancias) if (!(/Carro_/.test(e[0]) && naFaixa(e[1], e[2])) && !(/MesaBar|Cavalete/.test(e[0]) && portas.some((p) => Math.hypot(p[0] - e[1], p[1] - e[2]) < 2.1))) inst.push([...e, 0]);
for (const v of J.vasos) inst.push(['SM_Vaso', ...v, 0, 1, 1, 1, 1, 0]);
for (const q of J.interiores) for (const e of q.moveis) inst.push([e[0], e[1], e[2], e[3], e[4], e[5], 1, 1, 1, 1]);
const ruas = trecho.streets.flatMap((s) => s.line.slice(1).map((b, i) => [...s.line[i], ...b])), acessos = J.locais.map((q) => { let m = [1e9, q.x, q.y]; for (const r of ruas) if (Math.abs(r[0] - q.x) < 160 && Math.abs(r[1] - q.y) < 160) { const d = seg(q.x, q.y, ...r); if (d[0] < m[0]) m = d; } return [q.x, q.y, m[1], m[2]]; });
const arv = J.arvores.filter(([x, y]) => !acessos.some((a) => Math.abs(a[0] - x) < 60 && Math.abs(a[1] - y) < 60 && seg(x, y, ...a)[0] < 2.8)); diz('instancias', inst.length, 'arvores', arv.length, 'de', J.arvores.length);

// ---------------------------------------------------------------- altura do que esta por cima (1 m) e quanto de ceu cada ponto enxerga
const TW = NX * LADO, TH = NZ * LADO, topo = new Float32Array(TW * TH); for (let j = 0; j < TH; j++) for (let i = 0; i < TW; i++) topo[j * TW + i] = terreno(X0 + i + .5, Z0 + j + .5);
/** Amostra cada triangulo em linhas paralelas ao lado maior: faixa fina custa pouco. */
function pontos(o, passo, faz) {
  const P = o.P.a, I = o.I.a;
  for (let t = 0; t < o.I.n; t += 3) {
    let a = I[t] * 3, b = I[t + 1] * 3, c = I[t + 2] * 3; const d = (p, q) => (P[p] - P[q]) ** 2 + (P[p + 1] - P[q + 1]) ** 2 + (P[p + 2] - P[q + 2]) ** 2, ab = d(a, b), bc = d(b, c), ca = d(c, a), L2 = Math.max(ab, bc, ca); if (L2 === bc) [a, b, c] = [b, c, a]; else if (L2 === ca) [a, b, c] = [c, a, b];
    const L = Math.sqrt(L2) || 1e-6, ux = P[b] - P[a], uy = P[b + 1] - P[a + 1], uz = P[b + 2] - P[a + 2], vx = P[c] - P[a], vy = P[c + 1] - P[a + 1], vz = P[c + 2] - P[a + 2], h = Math.hypot(uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx) / L, nj = Math.max(1, Math.ceil(h / passo));
    for (let j = 0; j <= nj; j++) { const g = j / nj, r = 1 - g, ni = Math.max(1, Math.ceil((L * r) / passo)); for (let i = 0; i <= ni; i++) { const f = (r * i) / ni; faz(P[a] + ux * f + vx * g, P[a + 1] + uy * f + vy * g, P[a + 2] + uz * f + vz * g, t); } }
  }
}
for (const q of Q) pontos(q.o, .8, (x, y, z) => { const i = (x - X0) | 0, j = (z - Z0) | 0; if (i >= 0 && j >= 0 && i < TW && j < TH && y > topo[j * TW + i]) topo[j * TW + i] = y; });
const AZ = Array.from({ length: 10 }, (_, i) => [Math.cos(i * Math.PI / 5), Math.sin(i * Math.PI / 5)]), DS = [1, 2, 3.2, 5, 8, 13, 21];
const alto = (X, Z) => { const i = (X - X0) | 0, j = (Z - Z0) | 0; return i < 0 || j < 0 || i >= TW || j >= TH ? -99 : topo[j * TW + i]; };
function ceu(x, y, z, nx, ny, nz) {
  let ox = x + nx * .7, oz = z + nz * .7, beira = 1; const oy = y + .15, tapa = (X, Z) => alto(X, Z) > oy + 1.1;
  let coberto = tapa(ox, oz) && tapa(ox + .8, oz) + tapa(ox - .8, oz) + tapa(ox, oz + .8) + tapa(ox, oz - .8) > 2;   // um arco ou poste fino nao faz teto
  if (coberto && Math.abs(ny) < .5) for (const d of [1.4, 2.2, 3.2]) { const X = x + nx * d, Z = z + nz * d; if (!tapa(X, Z)) { beira = Math.atan2(alto(ox, oz) - oy, d) / 1.5708; ox = X; oz = Z; coberto = false; break; } }   // parede sob beiral ou marquise ainda ve o ceu adiante
  let s = 0, w = 0; for (const [ax, az] of AZ) { const p = Math.max(0, ny * .6 + .5 + .9 * (ax * nx + az * nz)); if (p <= 0) continue; let h = 0; for (const d of DS) h = Math.max(h, (alto(ox + ax * d, oz + az * d) - oy) / d); s += p / (1 + h * h); w += p; }
  const v = (w ? s / w : .4) * beira; return Math.round(255 * Math.max(.04, Math.min(1, coberto ? v * .3 : v)));
}
diz('alturas');

// ---------------------------------------------------------------- por onde se anda: voxels de 25 cm e busca a partir das ruas
const PA = .25, GW = TW / PA, GH = TH / PA, NG = GW * GH, vA = new Uint32Array(NG), vB = new Uint32Array(NG), F = .25, base = (i, j) => terreno(X0 + (i + .5) * PA, Z0 + (j + .5) * PA) - 3;
const linhaBase = new Float32Array(NG); for (let j = 0; j < GH; j += 1) for (let i = 0; i < GW; i++) linhaBase[j * GW + i] = base(i, j);
const marca = (x, y, z) => { const i = ((x - X0) / PA) | 0, j = ((z - Z0) / PA) | 0; if (i < 0 || j < 0 || i >= GW || j >= GH) return; const c = j * GW + i, k = Math.floor((y - linhaBase[c]) / F); if (k < 0 || k > 63) return; if (k < 32) vA[c] |= 1 << k; else vB[c] |= 1 << (k - 32); };
const gira = (e, P, i, r) => { const a = e[4] * Math.PI / 180, s = e[5], x = P[i] * s, z = P[i + 2] * s, c = Math.cos(a), n = Math.sin(a); r[0] = e[1] + x * c + z * n; r[1] = e[3] + P[i + 1] * s; r[2] = -e[2] - x * n + z * c; };
for (const q of Q) pontos(q.o, .17, marca); diz('voxels do cenario');
// ar de fora: inundacao por colunas de bits a partir do ceu; face virada so para vao fechado nunca aparece e sai do pacote
const eA = new Uint32Array(NG), eB = new Uint32Array(NG); for (let volta = 0, mudou = 1; mudou && volta < 40; volta++) {
  mudou = 0; for (let s = 0; s < NG; s++) {
    const c = volta & 1 ? NG - 1 - s : s, i = c % GW; let a = eA[c], b = eB[c]; const oa = ~vA[c], ob = ~vB[c], a0 = a, b0 = b; b |= 0x80000000 & ob; if (i) { a |= eA[c - 1]; b |= eB[c - 1]; } if (i < GW - 1) { a |= eA[c + 1]; b |= eB[c + 1]; } if (c >= GW) { a |= eA[c - GW]; b |= eB[c - GW]; } if (c < NG - GW) { a |= eA[c + GW]; b |= eB[c + GW]; }
    a &= oa; b &= ob; for (;;) { const x = a, y = b; b |= ((b << 1) | (b >>> 1) | (a >>> 31)) & ob; a |= ((a << 1) | (a >>> 1) | (b << 31)) & oa; if (a === x && b === y) break; } a >>>= 0; b >>>= 0; if (a !== a0 || b !== b0) { eA[c] = a; eB[c] = b; mudou++; }
  }
}
diz('ar de fora');
const ar = (x, y, z) => { const i = ((x - X0) / PA) | 0, j = ((z - Z0) / PA) | 0; if (i < 0 || j < 0 || i >= GW || j >= GH) return 1; const c = j * GW + i, k = Math.floor((y - linhaBase[c]) / F); return k > 62 || k < 0 ? k > 62 : k < 32 ? (eA[c] >>> k) & 1 : (eB[c] >>> (k - 32)) & 1; };
function aparece(o) {
  const P = o.P.a, N = o.N.a, I = o.I.a, v = new Uint8Array(o.nt);
  for (let t = 0; t < o.nt; t++) {
    const a = I[t * 3] * 3, b = I[t * 3 + 1] * 3, c = I[t * 3 + 2] * 3, x = N[a], y = N[a + 1], z = N[a + 2]; let s = 0;
    for (const [f, g, h] of [[.34, .33, .33], [.8, .1, .1], [.1, .8, .1], [.1, .1, .8], [.45, .45, .1], [.1, .45, .45], [.45, .1, .45]]) { const px = P[a] * f + P[b] * g + P[c] * h, py = P[a + 1] * f + P[b + 1] * g + P[c + 1] * h, pz = P[a + 2] * f + P[b + 2] * g + P[c + 2] * h; for (const d of [.13, .27, .42]) if ((s |= ar(px + x * d, py + y * d, pz + z * d))) break; if (s) break; if (y > -.5 && (s |= ar(px + x * .2, py + .3, pz + z * .2))) break; }
    v[t] = s;
  }
  return v;
}
const BATE = /Poste|Semaforo|Placa|Abrigo|Lixeira|Hidrante|Banco|Floreira|MesaBar|Carro|Moto|Portao|Vitrine|Porta|Loja|Paraciclo|Movel/, NAOBATE = /Painel|Pendente|Quadro|Calha|Trilho|Plafon|Campanula|Folha|PlacaRua/;
const simples = {}; for (const [n, o] of Object.entries(kit)) if (BATE.test(n) && !NAOBATE.test(n)) { const q = reduz(o, .03); simples[n] = q.nt ? q : o; }
for (const e of inst) { const o = simples[e[0]]; if (!o) continue; const r = [0, 0, 0], g = new Monte(); g.I = o.I; g.P.mais(o.P.n); for (let i = 0; i < o.P.n; i += 3) { gira(e, o.P.a, i, r); g.P.a.set(r, i); } pontos(g, .15, marca); }
for (const [x, y, z, k, h] of arv) if (k !== 'arbusto') for (let a = 0; a < 6.3; a += .7) for (let d = 0; d < 2; d += .2) { const r = Math.min(.24, .08 + h * .014); marca(x + Math.cos(a) * r, z + d, -y + Math.sin(a) * r); }
diz('voxels');
const cheio = (c, k) => (k < 0 || k > 63 ? 0 : k < 32 ? (vA[c] >>> k) & 1 : (vB[c] >>> (k - 32)) & 1), livre = (c, k) => { for (let i = 1; i < 7; i++) if (cheio(c, k + i)) return false; return true; };
const cerca = J.cerca, dentro = (x, y) => { let d = false; for (let i = 0, j = cerca.length - 1; i < cerca.length; j = i++) if (cerca[i][1] > y !== cerca[j][1] > y && x < ((cerca[j][0] - cerca[i][0]) * (y - cerca[i][1])) / (cerca[j][1] - cerca[i][1]) + cerca[i][0]) d = !d; return d; };
const nivel = new Uint8Array(NG).fill(255), fora = new Uint8Array(Math.ceil(GW / 8) * Math.ceil(GH / 8)); for (let j = 0; j < GH / 8; j++) for (let i = 0; i < GW / 8; i++) fora[j * Math.ceil(GW / 8) + i] = dentro(X0 + (i * 8 + 4) * PA, -(Z0 + (j * 8 + 4) * PA)) ? 0 : 1;
const fila = new Int32Array(NG); let fi = 0, ff = 0;
for (const p of [...J.rotas, ...J.calcadas].flatMap((r) => r.pontos)) { const i = ((p[0] - X0) / PA) | 0, j = ((-p[1] - Z0) / PA) | 0, c = j * GW + i, k = Math.floor((p[2] - linhaBase[c]) / F); for (const d of [0, -1, 1, -2, 2]) if (nivel[c] === 255 && cheio(c, k + d) && livre(c, k + d)) { nivel[c] = k + d; fila[ff++] = c; } }
while (fi < ff) {
  const c = fila[fi++], k = nivel[c], i = c % GW, j = (c / GW) | 0;
  for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
    const x = i + a, y = j + b; if (x < 0 || y < 0 || x >= GW || y >= GH || fora[(y >> 3) * Math.ceil(GW / 8) + (x >> 3)]) continue; const v = y * GW + x; if (nivel[v] !== 255) continue;
    const y0 = linhaBase[c] + k * F, k0 = Math.round((y0 - linhaBase[v]) / F); for (const d of [0, 1, -1, -2]) if (cheio(v, k0 + d) && livre(v, k0 + d)) { nivel[v] = k0 + d; fila[ff++] = v; break; }
  }
}
diz('anda em', (ff * PA * PA / 1e4).toFixed(1), 'ha');
const alt = new Float32Array(NG).fill(-999), chao = (x, y, z) => { const i = ((x - X0) / PA) | 0, j = ((z - Z0) / PA) | 0; if (i < 0 || j < 0 || i >= GW || j >= GH) return; const c = j * GW + i; if (nivel[c] === 255) return; const s = linhaBase[c] + (nivel[c] + .5) * F; if (Math.abs(y - s) < .3 && y > alt[c]) alt[c] = y; };
for (const q of Q) { const o = q.o; pontos({ P: o.P, I: o.I }, .17, (x, y, z, t) => { if (o.N.a[o.I.a[t] * 3 + 1] > .5) chao(x, y, z); }); }
for (let c = 0; c < NG; c++) if (nivel[c] !== 255 && alt[c] < -900) alt[c] = linhaBase[c] + (nivel[c] + .6) * F;
function grade(q) {
  const n = LADO / PA, cx = (q % NX) * n, cz = ((q / NX) | 0) * n, o = new Int16Array(n * n); let tem = 0, a = 0;
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const v = alt[(cz + j) * GW + cx + i], h = v < -900 ? -32000 : Math.round(v * 50); if (h > -32000) tem++; const d = h === -32000 ? -32000 : h - a; if (h !== -32000) a = h; o[j * n + i] = d; }
  if (!tem) return null;
  // volume ocupado em casas de 50 cm (16 andares a partir de 1 m abaixo do terreno): a camera usa para nao atravessar parede
  const m = n / 2, u = new Uint16Array(m * m); for (let j = 0; j < m; j++) for (let i = 0; i < m; i++) { let w = 0; for (const [a, b] of [[0, 0], [1, 0], [0, 1], [1, 1]]) { const c = (cz + j * 2 + b) * GW + cx + i * 2 + a; for (let k = 0; k < 16; k++) if (cheio(c, 8 + k * 2) || cheio(c, 9 + k * 2)) w |= 1 << k; } u[j * m + i] = w; }
  return gzipSync(Buffer.concat([Buffer.from(o.buffer), Buffer.from(u.buffer)]), { level: 9 });
}

// ---------------------------------------------------------------- grava quadras: perto, medio e longe
const PEQUENO = /Numero|Interfone|CaixaCorreio|Medidor|Cartazes|Basculante|Boca|Poco|Sacos|Vaso|Cavalete|Movel|_Transp|Antena|Hidrante|Lixeira|MesaBar|Floreira|ArCond/, porQ = Array.from({ length: NX * NZ }, () => []); for (const e of inst) porQ[celula(e[1], -e[2])].push(e);
for (const a of readdirSync(SAI + 'c')) rmSync(SAI + 'c/' + a);
/** Luz do ceu em cada vertice, lida um pouco para dentro dos triangulos: canto encostado em beiral nao escurece a parede inteira. */
const luzCeu = (o) => {
  const n = o.nv, v = new Uint8Array(n), P = o.P.a, N = o.N.a, I = o.I.a, D = new Float32Array(n * 3), q = new Uint16Array(n);
  for (let t = 0; t < o.I.n; t += 3) for (let e = 0; e < 3; e++) { const g = (P[I[t] * 3 + e] + P[I[t + 1] * 3 + e] + P[I[t + 2] * 3 + e]) / 3; for (let c = 0; c < 3; c++) { const i = I[t + c]; D[i * 3 + e] += g - P[i * 3 + e]; if (!e) q[i]++; } }
  for (let i = 0; i < n; i++) { const k = i * 3, m = q[i] || 1, x = D[k] / m, y = D[k + 1] / m, z = D[k + 2] / m, f = Math.min(.45, 1.1 / (Math.hypot(x, y, z) || 1)); v[i] = ceu(P[k] + x * f, P[k + 1] + y * f, P[k + 2] + z * f, N[k], N[k + 1], N[k + 2]); } return v;
}, cont = [0, 0];
const longe = new Arquivo(), nomes = Object.keys(metaKit), idk = new Map(nomes.map((n, i) => [n, i])), quadras = [], tq = [0, 0, 0], nInst = inst.length, R = new Float32Array(nInst * 5), RI = new Uint8Array(nInst * 8); const peso = { p: 0, m: 0 }; let k = 0;
for (let q = 0; q < Q.length; q++) {
  const { o, fio } = Q[q]; if (!o.nt) { quadras.push(null); continue; }
    const ve = aparece(o), a = new Arquivo(), m = new Arquivo(), L0 = reduz(o, .025, { ve }), med = reduz(o, .1, { ve }), L2 = reduz(o, 1, { ve, longe: true }), p0 = a.poe(empacota(L0, luzCeu(L0), .003)), pf = fio.nt ? a.poe(empacota(reduz(fio, .012), null, .004)) : null, G = grade(q); cont[0] += o.nt; cont[1] += ve.reduce((s, x) => s + x, 0);
  let vm = new Uint8Array(med.nv + 6e5); vm.set(luzCeu(med));
  const ini = k, r = [0, 0, 0];
  for (const e of porQ[q].sort((a, b) => (a[0] < b[0] ? -1 : 1))) {
    const s = e.at(-1) ? 60 : ceu(e[1], e[3] + .6, -e[2], 0, .6, 0); R.set([e[1], e[3], -e[2], e[4] * Math.PI / 180, e[5]], k * 5); const id = idk.get(e[0].slice(3)); RI.set([id & 255, id >> 8, e.at(-1), s, cor8(e[6]), cor8(e[7]), cor8(e[8]), e.length > 10 ? Math.max(0, Math.min(255, Math.round(e[9] * 2 + 128))) : 128], k * 8); k++;
    if (e.at(-1) || PEQUENO.test(e[0])) continue; const L = longeKit[e[0]], c = Math.cos(R[k * 5 - 2]), n = Math.sin(R[k * 5 - 2]), b0 = med.nv;
    for (let i = 0; i < L.nv; i++) { gira(e, L.P.a, i * 3, r); const nx = L.N.a[i * 3], nz = L.N.a[i * 3 + 2]; vm[med.nv] = s; med.vert(...r, nx * c + nz * n, L.N.a[i * 3 + 1], -nx * n + nz * c, L.C.a[i * 4] * Math.sqrt(e[6]), L.C.a[i * 4 + 1] * Math.sqrt(e[7]), L.C.a[i * 4 + 2] * Math.sqrt(e[8]), 255, L.M.a[i]); }
    for (let t = 0; t < L.I.n; t += 3) med.tri(b0 + L.I.a[t], b0 + L.I.a[t + 1], b0 + L.I.a[t + 2]);
  }
  const p1 = m.poe(empacota(med, vm, .012)), p2 = longe.poe(empacota(L2, luzCeu(L2), .04)); let ga = null; if (G) { ga = [a.n, G.length]; a.p.push(G); a.n += G.length; }
  for (const [n, x] of [['p', a], ['m', m]]) { const z = gzipSync(x.dados, { level: 9 }); writeFileSync(`${SAI}c/${q}${n}.bin`, z); peso[n] += z.length; }
  quadras.push({ p: p0, f: pf, m: p1, l: p2, g: ga, i: [ini, k] }); tq[0] += (p0?.[1] ?? 0) / 3 + (pf?.[1] ?? 0) / 3; tq[1] += (p1?.[1] ?? 0) / 3; tq[2] += (p2?.[1] ?? 0) / 3; Q[q] = null;
}
writeFileSync(SAI + 'longe.bin', gzipSync(longe.dados, { level: 9 })); diz('faces visiveis', cont[1], 'de', cont[0]); diz('quadras', quadras.filter(Boolean).length, 'triangulos', tq.map((v) => Math.round(v)).join(' / '), 'MB', (peso.p / 1e6).toFixed(1), (peso.m / 1e6).toFixed(1), 'longe', (longe.n / 1e6).toFixed(1));
// ---------------------------------------------------------------- casas do horizonte, plantas, agua e dados de jogo
/** Casa vista de muito longe: quatro paredes e um telhado de quatro aguas, com as cores e o material que mais aparecem na original. */
function caixote(o) {
  const P = o.P.a, C = o.C.a, M = o.M.a, I = o.I.v, lado = new Map(), topo = new Map(); let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9, z0 = 1e9, z1 = -1e9, beira = 0, ab = 0;
  for (let t = 0; t < I.length; t += 3) {
    const [a, b, c] = [I[t] * 3, I[t + 1] * 3, I[t + 2] * 3], u = [0, 1, 2].map((k) => P[b + k] - P[a + k]), v = [0, 1, 2].map((k) => P[c + k] - P[a + k]), n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]], A = Math.hypot(...n) / 2; if (A < 1e-6) continue; const cima = n[1] / A / 2 > .45, G = cima ? topo : Math.abs(n[1] / A / 2) < .45 ? lado : null; if (!G) continue;
    for (const q of [a, b, c]) { x0 = Math.min(x0, P[q]); x1 = Math.max(x1, P[q]); y0 = Math.min(y0, P[q + 1]); y1 = Math.max(y1, P[q + 1]); z0 = Math.min(z0, P[q + 2]); z1 = Math.max(z1, P[q + 2]); } if (!cima) { beira += Math.max(P[a + 1], P[b + 1], P[c + 1]) * A; ab += A; }
    const m = M[I[t]], g = G.get(m) ?? [0, 0, 0, 0]; for (let k = 0; k < 3; k++) g[k] += C[I[t] * 4 + k] * A; g[3] += A; G.set(m, g);
  }
  const r = new Monte(), cor = (G) => { const [m, g] = [...G].sort((a, b) => b[1][3] - a[1][3])[0]; return [m, g[0] / g[3], g[1] / g[3], g[2] / g[3]]; }, [mL, ...cL] = cor(lado), [mT, ...cT] = cor(topo), h = Math.min(y1, Math.max(y0 + (y1 - y0) * .55, beira / ab)), k = y1 - y0 > 14 ? 0 : 1, cx = (x0 + x1) / 2, cz = (z0 + z1) / 2, Q = [[x0, z0], [x0, z1], [x1, z1], [x1, z0]];
  for (let i = 0; i < 4; i++) {
    const [a, b] = [Q[i], Q[(i + 1) % 4]], nx = -(b[1] - a[1]), nz = b[0] - a[0], l = Math.hypot(nx, nz), n = [-nx / l * -1, 0, -nz / l * -1].map((v) => v), s = (a[0] + b[0]) / 2 - cx, w = (a[1] + b[1]) / 2 - cz, f = n[0] * s + n[2] * w < 0 ? -1 : 1, N = [n[0] * f, 0, n[2] * f], T = k ? h : y1, v = [[a[0], y0, a[1]], [b[0], y0, b[1]], [b[0], T, b[1]], [a[0], T, a[1]]].map((p) => r.vert(...p, ...N, ...cL, 255, mL)), ord = (p, q, u) => { r.tri(p, q, u); }; ord(v[0], v[1], v[2]); ord(v[0], v[2], v[3]);
    const m = Math.hypot(y1 - h, l / 2) || 1, R = [N[0] * (y1 - h) / m, l / 2 / m, N[2] * (y1 - h) / m], y = k ? y1 : y1, e = [[a[0], T, a[1]], [b[0], T, b[1]], [cx, y, cz]].map((p) => r.vert(...p, ...(k ? R : [0, 1, 0]), ...cT, 255, mT)); ord(e[0], e[1], e[2]);
  }
  return r;
}
const hz = new Arquivo(), horizonte = Object.entries(casas).sort().map(([n, o]) => { const c = caixote(o), m = reduz(o, .25); diz(`${n} ${m.nt} ${c.nt}`); return { n: n.slice(3), m: hz.poe(empacota(m, null, .02)), s: hz.poe(empacota(c, null, .02)) }; }); writeFileSync(SAI + 'horizonte.bin', gzipSync(hz.dados, { level: 9 }));
const bin = (L, C = Float32Array) => { const a = C.from(L.flat()); return Buffer.from(a.buffer, a.byteOffset, a.byteLength); };
const ESP = { rua: 0, lote: 1, mata: 2, arbusto: 3 }, plantas = [...arv.map(([x, y, z, t, h]) => [x, z, -y, h, ESP[t]]), ...J.trepadeiras.map(([x, y, z, s]) => [x, z - .25, -y, s, 4])];
const blocos = { inst: Buffer.from(R.buffer), instB: Buffer.from(RI.buffer), plantas: bin(plantas), casas: bin(J.casas), postes: bin(J.postes) }; let pos = 0; const mapaB = {}; for (const [n, b] of Object.entries(blocos)) { mapaB[n] = [pos, b.length]; pos += b.length; }
writeFileSync(SAI + 'mundo.bin', gzipSync(Buffer.concat(Object.values(blocos)), { level: 9 }));
// agua: 2 m por casa; chao andavel onde existe, terreno no resto, e predio como obstaculo
const PG = 2, AW = TW / PG, AH = TH / PG, ag = new Int16Array(AW * AH), pr = new Int16Array(AW * AH); { const n = PG / PA; for (let j = 0; j < AH; j++) for (let i = 0; i < AW; i++) { let s = 0, m = 1e9; for (let b = 0; b < n; b++) for (let a = 0; a < n; a++) { const h = alt[(j * n + b) * GW + i * n + a]; if (h > -900) { s++; m = Math.min(m, h); } } const t = terreno(X0 + (i + .5) * PG, Z0 + (j + .5) * PG); let tp = -99; for (let b = 0; b < PG; b++) for (let a = 0; a < PG; a++) tp = Math.max(tp, topo[(j * PG + b) * TW + i * PG + a]); ag[j * AW + i] = Math.round((s > n * n * .3 ? m : t) * 100); pr[j * AW + i] = s > n * n * .3 ? 0 : tp - t > 2 ? 1 : 0; } }
const agB = new Int16Array(ag.length); for (let i = 0; i < ag.length; i++) agB[i] = i % AW ? ag[i] - ag[i - 1] : ag[i]; writeFileSync(SAI + 'agua.bin', gzipSync(Buffer.concat([Buffer.from(agB.buffer), Buffer.from(Uint8Array.from(pr).buffer)]), { level: 9 }));
const veic = JSON.parse(readFileSync('art/unreal/veiculos.json', 'utf8')), volta = (B) => B.map((p) => [...p, +terreno(p[0], -p[1]).toFixed(2)]);
writeFileSync(SAI + 'indice.json', JSON.stringify({ versao: 1, origem: [X0, Z0], lado: LADO, nx: NX, nz: NZ, passo: PA, agua: [AW, AH, PG], area: J.area, cerca: J.cerca, kit: metaKit, quadras, horizonte, mundo: mapaB, relevo: { ...rel, z: rel.z }, locais: J.locais.map((q) => [q.id, q.x, q.y, q.z, q.cx, q.cy, q.cz]), interiores: J.interiores.map((q) => ({ id: q.id, nome: q.nome, chave: q.chave, centro: q.centro, meio: q.meio, yaw: q.yaw, alto: q.alto, entrada: q.entrada, cor: q.temperatura, luzes: q.luzes, pessoas: q.pessoas, pontos: q.pontos })), bicicletas: J.bicicletas, rotas: [{ nome: 'Horaria', carros: 6, pontos: volta(B1), curva: 1 }, { nome: 'Oeste', carros: 6, pontos: volta(B2), curva: 1 }, ...J.rotas], calcadas: J.calcadas, frota: veic.frota, carros: veic.carros, motos: Object.keys(veic.motos) }));
writeFileSync(SAI + 'LEIA.md', '# Pacote do motor leve\n\nGerado por `npm run gera:leve` a partir de `art/unreal/glb` e `art/unreal/layout.json`. Nao edite a mao.\n');
diz('pronto');
