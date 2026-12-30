import * as T from "three";
import { MeshoptDecoder } from "three/examples/jsm/libs/meshopt_decoder.module.js";

/** [vértices, índices, x, y, z, escala, posição no arquivo, bytes dos vértices, bytes dos índices] */
export type Bloco = [number, number, number, number, number, number, number, number, number];
export interface Quadra { p: Bloco; f: Bloco | null; m: Bloco; l: Bloco | null; g: [number, number] | null; i: [number, number] }
export interface Ponto { tipo: "balcao" | "senta" | "info" | "objeto" | "porta"; x: number; y: number; z: number; yaw?: number; texto: string; titulo: string; corpo: string; malha?: string }
export interface Interior { id: string; nome: string; chave: string; centro: [number, number, number]; meio: [number, number]; yaw: number; alto?: number; entrada: [number, number, number]; cor: number; luzes: [number, number, number][]; pessoas: { x: number; y: number; z: number; yaw: number; papel: string }[]; pontos: Ponto[] }
export interface Rota { nome: string; carros?: number; pessoas?: number; pontos: [number, number, number][]; curva?: number }
export interface Indice {
  origem: [number, number]; lado: number; nx: number; nz: number; passo: number; agua: [number, number, number]; area: [number, number, number, number]; cerca: [number, number][];
  kit: Record<string, { r: number; b: number; h: number; n: [Bloco, Bloco, Bloco] }>; quadras: (Quadra | null)[]; horizonte: { n: string; m: Bloco; s: Bloco }[];
  mundo: Record<"inst" | "instB" | "plantas" | "casas" | "postes", [number, number]>; relevo: { x0: number; y0: number; passo: number; z: number[][] };
  locais: [string, number, number, number, number, number, number][]; interiores: Interior[]; bicicletas: { id: string; x: number; y: number; z: number; yaw: number; cor: number }[];
  rotas: Rota[]; calcadas: Rota[]; frota: Record<string, number>; carros: Record<string, { x: [number, number]; y: number; r: number; aro: number; comp: number; larg: number }>; motos: string[];
}
export const BASE = import.meta.env.BASE_URL + "leve/";

async function pega(nome: string, sinal?: AbortSignal): Promise<Response> {
  const r = await fetch(BASE + nome, { signal: sinal });
  if (!r.ok || !r.body) throw new Error(`${nome}: ${r.status}`);
  return r;
}
/** Os arquivos vão comprimidos e são abertos pelo próprio navegador, fora da linha principal. */
export async function abre(nome: string, sinal?: AbortSignal): Promise<Uint8Array> {
  const r = await pega(nome, sinal);
  return new Uint8Array(await new Response(r.body!.pipeThrough(new DecompressionStream("gzip"))).arrayBuffer());
}
export const indice = async (): Promise<Indice> => (await pega("indice.json")).json();

if (typeof Worker !== "undefined") MeshoptDecoder.useWorkers?.(Math.max(1, Math.min(4, (navigator.hardwareConcurrency || 4) - 2)));
/** Vértice de 16 bytes: posição em 16 bits, normal octaédrica, céu, material, cor e sujeira. O sombreador lê como inteiros. */
export async function geometria(dados: Uint8Array, b: Bloco): Promise<T.BufferGeometry> {
  await MeshoptDecoder.ready;
  const [nv, ni, , , , , pos, tv, ti] = b;
  const [V, I] = await Promise.all([MeshoptDecoder.decodeGltfBufferAsync(nv, 16, dados.subarray(pos, pos + tv), "ATTRIBUTES"), MeshoptDecoder.decodeGltfBufferAsync(ni, 4, dados.subarray(pos + tv, pos + tv + ti), "TRIANGLES")]);
  const g = new T.BufferGeometry(), dadosV = new T.InterleavedBuffer(new Uint16Array(V.buffer, V.byteOffset, nv * 8), 8);
  for (const [n, o] of [["pa", 0], ["pb", 4]] as const) { const a = new T.InterleavedBufferAttribute(dadosV, 4, o, false); (a as unknown as { gpuType: number }).gpuType = T.IntType; g.setAttribute(n, a); }
  const I32 = new Uint32Array(I.buffer, I.byteOffset, ni);
  g.setIndex(new T.BufferAttribute(nv < 65536 ? new Uint16Array(I32) : I32.slice(), 1));
  const c = b[5], m = [65535, 65535, 65535, 0, 0, 0], A = dadosV.array; for (let i = 0; i < A.length; i += 8) for (let k = 0; k < 3; k++) { const v = A[i + k]; if (v < m[k]) m[k] = v; if (v > m[k + 3]) m[k + 3] = v; }
  g.boundingBox = new T.Box3(new T.Vector3(b[2] + m[0] * c, b[3] + m[1] * c, b[4] + m[2] * c), new T.Vector3(b[2] + m[3] * c, b[3] + m[4] * c, b[4] + m[5] * c)); solta(g); return g;
}
/** Depois de ir para a placa de vídeo, a cópia da memória principal não serve para mais nada. */
function solta(g: T.BufferGeometry) {
  const fim = function (this: { array: unknown }) { this.array = null; };
  g.index!.onUpload(fim); (g.getAttribute("pa") as T.InterleavedBufferAttribute).data.onUpload(fim as never);
}
export const poe = (o: T.Object3D, b: Bloco) => { o.matrixAutoUpdate = false; o.matrix.makeScale(b[5], b[5], b[5]).setPosition(b[2], b[3], b[4]); o.matrixWorld.copy(o.matrix); o.matrixWorldAutoUpdate = false; o.frustumCulled = false; };

/** Altura do terreno (grade de 10 m), usada onde não há piso andável. */
export function relevo(I: Indice) {
  const { x0, y0, passo, z } = I.relevo, L = z.length, C = z[0].length;
  return (x: number, zz: number) => {
    const u = Math.max(0, Math.min(C - 1.001, (x - x0) / passo)), v = Math.max(0, Math.min(L - 1.001, (-zz - y0) / passo)), i = u | 0, j = v | 0, f = u - i, g = v - j;
    return (z[j][i] * (1 - f) + z[j][i + 1] * f) * (1 - g) + (z[j + 1][i] * (1 - f) + z[j + 1][i + 1] * f) * g;
  };
}

export const NADA = -32000;
/** Piso andável em casas de 25 cm, em unidades de 2 cm. Fora dele não se anda: é parede, muro, carro ou móvel. */
export class Piso {
  private q = new Map<number, Int16Array>();
  private v = new Map<number, Uint16Array>();
  readonly n: number;
  constructor(private I: Indice, private terreno: (x: number, z: number) => number) { this.n = I.lado / I.passo; }
  recebe(k: number, dados: Uint8Array) {
    const b = dados.slice(), a = new Int16Array(b.buffer, 0, this.n * this.n); let s = 0;
    for (let i = 0; i < a.length; i++) if (a[i] !== NADA) { s += a[i]; a[i] = s; }
    this.q.set(k, a); this.v.set(k, new Uint16Array(b.buffer, a.byteLength, (this.n / 2) ** 2));
  }
  solta(k: number) { this.q.delete(k); this.v.delete(k); }
  /** Há parede, carro ou teto neste ponto do espaço? Casas de 50 cm. */
  cheio(x: number, y: number, z: number) {
    const k = this.quadra(x, z), a = this.v.get(k); if (!a) return false; const m = this.n / 2, p = this.I.passo * 2, X = x - this.I.origem[0] - (k % this.I.nx) * this.I.lado, Z = z - this.I.origem[1] - Math.floor(k / this.I.nx) * this.I.lado, h = Math.floor((y - this.terreno(x, z) + 1) / 0.5);
    return h >= 0 && h < 16 && ((a[Math.min(m - 1, Math.floor(Z / p)) * m + Math.min(m - 1, Math.floor(X / p))] >> h) & 1) === 1;
  }
  /** Libera (ou ocupa) o retângulo de um carro que saiu do lugar (ou parou aqui). */
  retangulo(x: number, y: number, z: number, giro: number, comp: number, larg: number, livre: boolean) {
    const p = this.I.passo, c = Math.cos(giro), s = Math.sin(giro), R = Math.hypot(comp, larg) / 2 + p;
    for (let dz = -R; dz <= R; dz += p) for (let dx = -R; dx <= R; dx += p) {
      const u = dx * c - dz * s, w = dx * s + dz * c; if (Math.abs(u) > comp / 2 + p || Math.abs(w) > larg / 2 + p) continue; const X = x + dx, Z = z + dz, k = this.quadra(X, Z), a = this.q.get(k); if (!a) continue;
      const i = Math.floor((X - this.I.origem[0] - (k % this.I.nx) * this.I.lado) / p), j = Math.floor((Z - this.I.origem[1] - Math.floor(k / this.I.nx) * this.I.lado) / p), o = j * this.n + i; if (o < 0 || o >= a.length) continue;
      if (livre) { const chao = Math.round((y + this.terreno(X, Z) - this.terreno(x, z)) * 50), alto = a[o] - chao; if (a[o] === NADA || (alto > 17 && alto < 140)) a[o] = chao; // NADA, capô ou teto do próprio carro (35 cm a 2,8 m)
        const b = this.v.get(k)!, m = this.n / 2; b[(j >> 1) * m + (i >> 1)] &= 0b1111111111000011; } else a[o] = NADA;
    }
  }
  tem(x: number, z: number) { return this.q.has(this.quadra(x, z)); }
  quadra(x: number, z: number) { const { origem: [ox, oz], lado, nx, nz } = this.I, i = Math.floor((x - ox) / lado), j = Math.floor((z - oz) / lado); return i < 0 || j < 0 || i >= nx || j >= nz ? -1 : j * nx + i; }
  /** Altura em metros da casa que contém o ponto, ou null. */
  cru(x: number, z: number): number | null {
    const k = this.quadra(x, z), a = this.q.get(k); if (!a) return null;
    const { origem: [ox, oz], lado, passo, nx } = this.I, i = Math.floor((x - ox - (k % nx) * lado) / passo), j = Math.floor((z - oz - Math.floor(k / nx) * lado) / passo), v = a[Math.min(this.n - 1, j) * this.n + Math.min(this.n - 1, i)];
    return v === NADA ? null : v / 50;
  }
  /** Altura suavizada entre casas vizinhas, para a câmera não tremer nos degraus da grade. */
  altura(x: number, z: number, perto: number): number | null {
    const p = this.I.passo, c = this.cru(x, z); if (c === null) return null;
    const u = (x - this.I.origem[0]) / p - 0.5, v = (z - this.I.origem[1]) / p - 0.5, i = Math.floor(u), j = Math.floor(v); let s = 0, w = 0;
    for (let b = 0; b < 2; b++) for (let a = 0; a < 2; a++) { const h = this.cru(this.I.origem[0] + (i + a + 0.5) * p, this.I.origem[1] + (j + b + 0.5) * p); if (h === null || Math.abs(h - perto) > 0.45) continue; const q = (a ? u - i : 1 - u + i) * (b ? v - j : 1 - v + j); s += h * q; w += q; }
    return w > 0.05 ? s / w : c;
  }
}
