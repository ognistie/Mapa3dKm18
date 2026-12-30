// Leitura dos GLB do Blender e formato compacto do motor leve: 16 bytes por vertice, um unico desenho por quadra.
import { openSync, readSync, closeSync, readFileSync } from 'node:fs';
import { MeshoptSimplifier as S, MeshoptEncoder as E } from 'meshoptimizer';
await Promise.all([S.ready, E.ready]); S.useExperimentalFeatures = true;
export const MAT = JSON.parse(readFileSync('src/leve/materiais.json', 'utf8'));
export const ID = new Map(MAT.lista.map((m, i) => [m.n, i]));
const TIPO = { 5121: Uint8Array, 5123: Uint16Array, 5125: Uint32Array, 5126: Float32Array }, N = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4 };

/** Percorre os grupos (malha, material) de um GLB sem segurar o arquivo inteiro como objetos. */
export function* grupos(arquivo) {
  const f = openSync(arquivo, 'r'), cab = Buffer.alloc(20); readSync(f, cab, 0, 20, 0);
  const n = cab.readUInt32LE(12), txt = Buffer.alloc(n); readSync(f, txt, 0, n, 20); const j = JSON.parse(txt.toString('utf8')), base = 28 + n;
  const le = (i) => { const a = j.accessors[i], b = j.bufferViews[a.bufferView], C = TIPO[a.componentType], q = a.count * N[a.type], u = new ArrayBuffer(q * C.BYTES_PER_ELEMENT); if (b.byteStride && b.byteStride !== N[a.type] * C.BYTES_PER_ELEMENT) throw Error('intercalado'); readSync(f, new Uint8Array(u), 0, u.byteLength, base + (b.byteOffset ?? 0) + (a.byteOffset ?? 0)); return new C(u); };
  try {
    for (const no of j.nodes) {
      if (no.mesh === undefined) continue; if (no.translation || no.rotation || no.scale) throw Error('no com transformacao: ' + no.name);
      for (const p of j.meshes[no.mesh].primitives) {
        const mat = j.materials[p.material]?.name.replace(/\.\d+$/, ''), m = ID.get(mat); if (m === undefined) throw Error('material sem definicao: ' + mat);
        const c = p.attributes.COLOR_0; yield { nome: no.name, m, P: le(p.attributes.POSITION), N: le(p.attributes.NORMAL), C: c === undefined ? null : le(c), cn: c === undefined ? 0 : N[j.accessors[c].type], I: le(p.indices) };
      }
    }
  } finally { closeSync(f); }
}

/** Lista que cresce sem criar milhoes de objetos. */
export class Cresce {
  constructor(C, n = 1024) { this.a = new C(n); this.n = 0; }
  mais(q) { if (this.n + q > this.a.length) { const b = new this.a.constructor(Math.max(this.a.length * 2, this.n + q)); b.set(this.a.subarray(0, this.n)); this.a = b; } const i = this.n; this.n += q; return i; }
  get v() { return this.a.subarray(0, this.n); }
}
export class Monte {
  constructor() { this.P = new Cresce(Float32Array); this.N = new Cresce(Float32Array); this.C = new Cresce(Uint8Array); this.M = new Cresce(Uint8Array); this.I = new Cresce(Uint32Array); }
  get nv() { return this.M.n; } get nt() { return this.I.n / 3; }
  vert(x, y, z, nx, ny, nz, r, g, b, a, m) {
    let i = this.P.mais(3); this.P.a[i] = x; this.P.a[i + 1] = y; this.P.a[i + 2] = z; i = this.N.mais(3); this.N.a[i] = nx; this.N.a[i + 1] = ny; this.N.a[i + 2] = nz;
    i = this.C.mais(4); this.C.a[i] = r; this.C.a[i + 1] = g; this.C.a[i + 2] = b; this.C.a[i + 3] = a; i = this.M.mais(1); this.M.a[i] = m; return i;
  }
  tri(a, b, c) { const i = this.I.mais(3); this.I.a[i] = a; this.I.a[i + 1] = b; this.I.a[i + 2] = c; }
}
export const cor8 = (v) => Math.round(Math.sqrt(Math.max(0, Math.min(1, v))) * 255);      // raiz: guarda os tons escuros
export function oct(x, y, z) { const s = Math.abs(x) + Math.abs(y) + Math.abs(z) || 1; let u = x / s, v = z / s; if (y < 0) { const a = u; u = (1 - Math.abs(v)) * (a >= 0 ? 1 : -1); v = (1 - Math.abs(a)) * (v >= 0 ? 1 : -1); } return [Math.round((u * .5 + .5) * 254), Math.round((v * .5 + .5) * 254)]; }

const CHAO = new Set(['Asfalto', 'Calcada', 'Guia', 'Quintal', 'Grama', 'Terra', 'Concreto'].map((n) => ID.get(n)));
const SOME = new Set(['Guia', 'Faixa', 'Letreiro', 'Aluminio', 'Plastico', 'LuzLetreiro', 'Placa', 'Borracha', 'Granito', 'Escuro', 'LuzQuente', 'LuzFria', 'Vidrado'].map((n) => ID.get(n)));   // miudeza que nao aparece a mais de 400 m
/** Reduz pela distancia maxima em metros. Solda por posicao dentro de cada (material, cor), simplifica a forma e refaz as normais: caixa continua caixa, curva continua curva. */
export function reduz(o, erro, { trava = false, ve = null, longe = false } = {}) {
  const P = o.P.a, N = o.N.a, C = o.C.a, M = o.M.a, I = o.I.a, G = new Map(), r = new Monte(), b = [1e9, 1e9, 1e9]; for (let i = 0; i < o.nv * 3; i++) if (P[i] < b[i % 3]) b[i % 3] = P[i];
  const d = longe ? 5 : 2; for (let t = 0; t < o.I.n; t += 3) { if (ve && !ve[t / 3]) continue; if (longe && SOME.has(M[I[t]])) continue; const v = I[t], k = M[v] * 16777216 + (CHAO.has(M[v]) && N[v * 3 + 1] > .5 ? 0xffffff : (C[v * 4] >> d) * 4096 + (C[v * 4 + 1] >> d) * 64 + (C[v * 4 + 2] >> d)); let g = G.get(k); if (!g) G.set(k, (g = [])); g.push(t); }
  for (const L of G.values()) {
    const m = new Map(), src = [], prox = [], J = new Uint32Array(L.length * 3); let n = 0;
    for (let i = 0; i < J.length; i++) { const v = I[L[(i / 3) | 0] + (i % 3)], k = (Math.round((P[v * 3] - b[0]) * 400) * 131072 + Math.round((P[v * 3 + 1] - b[1]) * 400)) * 262144 + Math.round((P[v * 3 + 2] - b[2]) * 400), q = m.get(k); if (q === undefined) { m.set(k, n); src.push([v]); J[i] = n++; } else { const S = src[q]; if (S.length < 10 && !S.includes(v)) S.push(v); J[i] = q; } }
    const pos = new Float32Array(n * 3); for (let i = 0; i < n; i++) { const v = src[i][0]; pos[i * 3] = P[v * 3]; pos[i * 3 + 1] = P[v * 3 + 1]; pos[i * 3 + 2] = P[v * 3 + 2]; }
    const K = S.simplify(J, pos, 3, 0, erro, trava ? ['ErrorAbsolute', 'Prune', 'LockBorder'] : ['ErrorAbsolute', 'Prune'])[0], feito = new Map();
    for (let t = 0; t < K.length; t += 3) {
      const [a, b, c] = [K[t], K[t + 1], K[t + 2]], ux = pos[b * 3] - pos[a * 3], uy = pos[b * 3 + 1] - pos[a * 3 + 1], uz = pos[b * 3 + 2] - pos[a * 3 + 2], vx = pos[c * 3] - pos[a * 3], vy = pos[c * 3 + 1] - pos[a * 3 + 1], vz = pos[c * 3 + 2] - pos[a * 3 + 2];
      let nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx; const l = Math.hypot(nx, ny, nz); if (l < 1e-9) continue; nx /= l; ny /= l; nz /= l; const q = [0, 0, 0];
      for (let k = 0; k < 3; k++) {
        const w = [a, b, c][k]; let md = -2, mv = src[w][0], al = 0; for (const v of src[w]) { const d = N[v * 3] * nx + N[v * 3 + 1] * ny + N[v * 3 + 2] * nz; if (d > md) { md = d; mv = v; } al += C[v * 4 + 3]; }
        const liso = md > .82, x = liso ? N[mv * 3] : nx, y = liso ? N[mv * 3 + 1] : ny, z = liso ? N[mv * 3 + 2] : nz, h = w * 262144 + (Math.round(x * 31 + 31) * 4096 + Math.round(y * 31 + 31) * 64 + Math.round(z * 31 + 31)); let e = feito.get(h);
        if (e === undefined) { e = r.vert(pos[w * 3], pos[w * 3 + 1], pos[w * 3 + 2], x, y, z, C[mv * 4], C[mv * 4 + 1], C[mv * 4 + 2], al / src[w].length, M[mv]); feito.set(h, e); } q[k] = e;
      }
      r.tri(q[0], q[1], q[2]);
    }
  }
  return r;
}

/** Luz do ceu em 32 degraus, para o gzip render. O teto vem antes do corte: 255 + 4 estoura o byte e viraria preto. */
export const arredonda = (v) => Math.min(255, v + 4) & 0xf8;
/** Empacota em 16 bytes por vertice (posicao 16 bits na caixa, normal octaedrica, ceu, material, cor e sujeira) e comprime. */
export function empacota(o, ceu, passo = .0015) {
  const I = o.I.v; if (!I.length) return null;
  const usado = new Int32Array(o.nv).fill(-1), P = o.P.a, NN = o.N.a, C = o.C.a, M = o.M.a; const b = [1e9, 1e9, 1e9, -1e9, -1e9, -1e9]; for (const i of I) for (let k = 0; k < 3; k++) { const v = P[i * 3 + k]; if (v < b[k]) b[k] = v; if (v > b[k + 3]) b[k + 3] = v; }
  const e = Math.max(b[3] - b[0], b[4] - b[1], b[5] - b[2], 65535 * passo) / 65535, chave = new Map(), buf = new Uint8Array(I.length * 16), u16 = new Uint16Array(buf.buffer), J = new Uint32Array(I.length); let nv = 0, nj = 0;
  const T = [0, 0, 0];
  for (let t = 0; t < I.length; t += 3) {
    for (let k = 0; k < 3; k++) {
      const i = I[t + k]; let v = usado[i];
      if (v < 0) {
        const x = Math.round((P[i * 3] - b[0]) / e), y = Math.round((P[i * 3 + 1] - b[1]) / e), z = Math.round((P[i * 3 + 2] - b[2]) / e), [nu, nw] = oct(NN[i * 3], NN[i * 3 + 1], NN[i * 3 + 2]), s = ceu ? arredonda(ceu[i]) : 255, r = C[i * 4] & 0xfe, g = C[i * 4 + 1] & 0xfe, bb = C[i * 4 + 2] & 0xfe, a = C[i * 4 + 3] > 251 ? 255 : C[i * 4 + 3] & 0xf8;
        const q = `${x},${y},${z},${nu},${nw},${s},${M[i]},${r},${g},${bb},${a}`; v = chave.get(q);
        if (v === undefined) { v = nv++; chave.set(q, v); const h = v * 8, l = v * 16; u16[h] = x; u16[h + 1] = y; u16[h + 2] = z; u16[h + 3] = 0; buf[l + 8] = nu; buf[l + 9] = nw; buf[l + 10] = s; buf[l + 11] = M[i]; buf[l + 12] = r; buf[l + 13] = g; buf[l + 14] = bb; buf[l + 15] = a; }
        usado[i] = v;
      }
      T[k] = v;
    }
    if (T[0] !== T[1] && T[1] !== T[2] && T[0] !== T[2]) { J[nj++] = T[0]; J[nj++] = T[1]; J[nj++] = T[2]; }
  }
  if (!nj) return null;
  const K = J.slice(0, nj), [mapa, n] = E.reorderMesh(K, true, true), V = new Uint8Array(n * 16);
  for (let i = 0; i < nv; i++) if (mapa[i] !== 0xffffffff) V.set(buf.subarray(i * 16, i * 16 + 16), mapa[i] * 16);
  return { nv: n, ni: nj, o: [b[0], b[1], b[2]], e, V: E.encodeVertexBuffer(V, n, 16), I: E.encodeIndexBuffer(new Uint8Array(K.buffer), nj, 4) };
}
/** Junta blocos num arquivo e devolve a posicao de cada um. */
export class Arquivo {
  constructor() { this.p = []; this.n = 0; }
  poe(q) { if (!q) return null; const r = [q.nv, q.ni, ...q.o.map((v) => +v.toFixed(3)), +q.e.toPrecision(8), this.n, q.V.length, q.I.length]; this.p.push(q.V, q.I); this.n += q.V.length + q.I.length; return r; }
  get dados() { return Buffer.concat(this.p.map((u) => Buffer.from(u.buffer, u.byteOffset, u.byteLength))); }
}
