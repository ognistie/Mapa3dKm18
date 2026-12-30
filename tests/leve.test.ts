import { existsSync, readFileSync, statSync } from "node:fs";
import { gunzipSync } from "node:zlib";
import { rotacao, volumes, type Ouve } from "../src/leve/som";
import { Vector3 } from "three";
import { describe, expect, it } from "vitest";
import { dentroDe, DEGRAU } from "../src/leve/motor";
import { NADA, Piso, relevo, type Bloco, type Indice } from "../src/leve/pacote";
import { nivelInicial } from "../src/leve/useLeve";
import { traja, Trilha } from "../src/leve/vida";
import { descreve, sorteia } from "../src/jogo/visual";
import { vazao } from "../src/leve/agua";
// @ts-expect-error módulo do gerador, sem tipos
import { arredonda } from "../scripts/leve/malha.mjs";

const DIR = "public/leve/", I = JSON.parse(readFileSync(DIR + "indice.json", "utf8")) as Indice, abre = (n: string) => new Uint8Array(gunzipSync(readFileSync(DIR + n)));
const cabe = (b: Bloco | null, tam: number) => !b || (b[0] > 0 && b[1] > 0 && b[1] % 3 === 0 && b[5] > 0 && b[6] >= 0 && b[6] + b[7] + b[8] <= tam);
/** Piso do bairro inteiro na memória, como o jogo carrega aos poucos. */
const piso = new Piso(I, relevo(I)); I.quadras.forEach((q, k) => { if (q?.g) { const d = abre(`c/${k}p.bin`); piso.recebe(k, new Uint8Array(gunzipSync(d.subarray(q.g[0], q.g[0] + q.g[1])))); } });

describe("pacote da versão leve", () => {
  it("tem todas as quadras citadas e nenhum bloco fora do arquivo", () => {
    const longe = abre("longe.bin").length, kit = abre("kit.bin").length, hz = abre("horizonte.bin").length; let n = 0;
    I.quadras.forEach((q, k) => { if (!q) return; n++; const p = abre(`c/${k}p.bin`).length, m = abre(`c/${k}m.bin`).length; expect(cabe(q.p, p) && cabe(q.f, p) && cabe(q.m, m) && cabe(q.l, longe), `quadra ${k}`).toBe(true); });
    expect(n).toBeGreaterThan(280); for (const [nome, o] of Object.entries(I.kit)) expect(o.n.every((b) => cabe(b, kit)), nome).toBe(true); for (const h of I.horizonte) expect(cabe(h.m, hz) && cabe(h.s, hz), h.n).toBe(true);
  });
  it("aponta só para mobília que existe, sem sobrar nem faltar instância", () => {
    const m = abre("mundo.bin"), [a, t] = I.mundo.instB, nomes = Object.keys(I.kit).length, B = m.subarray(a, a + t); let maior = 0; for (let i = 0; i < B.length; i += 8) maior = Math.max(maior, B[i] | (B[i + 1] << 8));
    expect(maior).toBeLessThan(nomes); expect(I.mundo.inst[1] / 20).toBe(B.length / 8); const F = I.quadras.flatMap((q) => (q ? [q.i] : [])).sort((x, y) => x[0] - y[0]); let fim = 0; for (const [x, y] of F) { expect(x).toBe(fim); fim = y; } expect(fim).toBe(B.length / 8);
  });
  it("abre com menos de 25 MB e cabe em 100 MB no total", () => {
    const tam = (n: string) => statSync(DIR + n).size / 1e6, [ox, oz] = I.origem, k0 = piso.quadra(-42.5, -24.3); let abertura = ["indice.json", "kit.bin", "longe.bin", "mundo.bin", "horizonte.bin"].reduce((s, n) => s + tam(n), 0), tudo = abertura; expect(k0).toBeGreaterThan(0);
    for (const [k, q] of I.quadras.entries()) if (q) { const x = ox + ((k % I.nx) + 0.5) * I.lado, z = oz + (Math.floor(k / I.nx) + 0.5) * I.lado; tudo += tam(`c/${k}p.bin`) + tam(`c/${k}m.bin`); if (Math.abs(x + 42.5) < 82 && Math.abs(z + 24.3) < 82) abertura += tam(`c/${k}p.bin`); } expect(abertura).toBeLessThan(25); expect(tudo).toBeLessThan(100);
  });
});

describe("piso andável da versão leve", () => {
  /** Casas alcançáveis a pé a partir do ponto inicial, com o mesmo degrau do jogo. */
  const W = I.nx * I.lado / I.passo, H = I.nz * I.lado / I.passo, [ox, oz] = I.origem, visto = new Uint8Array(W * H), em = (i: number, j: number) => piso.cru(ox + (i + 0.5) * I.passo, oz + (j + 0.5) * I.passo), casa = (x: number, z: number) => [Math.floor((x - ox) / I.passo), Math.floor((z - oz) / I.passo)];
  const [i0, j0] = casa(-42.5, -24.3), fila = [j0 * W + i0]; visto[fila[0]] = 1; const alt = new Float32Array(W * H); alt[fila[0]] = em(i0, j0) ?? NaN;
  for (let q = 0; q < fila.length; q++) { const c = fila[q], i = c % W, j = (c / W) | 0; for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const x = i + a, y = j + b, o = y * W + x; if (x < 0 || y < 0 || x >= W || y >= H || visto[o]) continue; const h = em(x, y); if (h === null || Math.abs(h - alt[c]) > DEGRAU) continue; visto[o] = 1; alt[o] = h; fila.push(o); } }
  const chega = (x: number, z: number, r: number) => { const [i, j] = casa(x, z), n = Math.ceil(r / I.passo); for (let b = -n; b <= n; b++) for (let a = -n; a <= n; a++) if (visto[(j + b) * W + i + a]) return true; return false; };
  it("começa em lugar livre", () => { expect(Number.isFinite(alt[fila[0]])).toBe(true); expect(NADA).toBeLessThan(-30000); });
  it("leva da calçada inicial até dentro de todas as lojas", () => { for (const q of I.interiores) { expect(chega(q.entrada[0], -q.entrada[1], 0.6), q.nome + " (porta)").toBe(true); expect(chega(q.centro[0], -q.centro[1], 1.5), q.nome + " (salão)").toBe(true); } });
  it("alcança a frente de quase todos os locais e as bicicletas", () => { const L = I.locais.filter((l) => dentroDe(I.cerca, l[4], l[5])), ok = L.filter((l) => chega(l[4], -l[5], 1.5)).length; expect(ok / L.length).toBeGreaterThan(0.97); expect(I.bicicletas.filter((b) => chega(b.x, -b.y, 1.5)).length).toBe(I.bicicletas.length); });
});

describe("regras da versão leve", () => {
  it("escolhe a qualidade pela placa", () => {
    expect(nivelInicial("ANGLE (Intel, Intel(R) UHD Graphics Direct3D11)", 8, false)).toBe(0); expect(nivelInicial("ANGLE (Google, Vulkan (SwiftShader Device))", 16, false)).toBe(0); expect(nivelInicial("ANGLE (NVIDIA GeForce RTX 3050)", 16, false)).toBe(2); expect(nivelInicial("ANGLE (Intel, Iris(R) Xe Graphics)", 8, false)).toBe(1); expect(nivelInicial("Adreno (TM) 640", 8, true)).toBe(0);
  });
  it("percorre rotas fechadas sem salto", () => { for (const r of [...I.rotas, ...I.calcadas]) { const t = new Trilha(r), a = { x: 0, y: 0, z: 0, set(x: number, y: number, z: number) { this.x = x; this.y = y; this.z = z; return this; } }; let px = NaN, pz = NaN; for (let s = 0; s < t.total + 2; s += 0.5) { t.em(s, a as never); if (!Number.isNaN(px)) expect(Math.hypot(a.x - px, a.z - pz), `${r.nome} ${s}`).toBeLessThan(0.51); px = a.x; pz = a.z; } } });
  it("veste qualquer combinação de roupa sem número inválido", () => { let s = 7; const r = () => (s = (s * 16807) % 2147483647) / 2147483647; for (let i = 0; i < 200; i++) { const t = traja(descreve(sorteia(r))); expect(t.cores.every((c) => Number.isFinite(c) && c >= 0 && c < 16777216)).toBe(true); expect(Number.isInteger(t.pecas) && t.pecas < 2 ** 22).toBe(true); } });
  it("guarda as texturas usadas pelos materiais", () => { for (const n of ["Macro.webp"]) expect(existsSync(DIR + "tex/" + n)).toBe(true); });
});

describe("carros da versão leve", () => {
  it("o trânsito anda sobre o asfalto, sem afundar nem flutuar", () => {
    const v = new Vector3(), ter = relevo(I); let n = 0, fora = 0;
    for (const r of I.rotas) { const t = new Trilha(r); for (let s = 0; s < t.total; s += 2) { t.em(s, v); const h = piso.cru(v.x, v.z); if (h === null) continue; n++; if (Math.abs(ter(v.x, v.z) - h) > 0.35) fora++; } }
    expect(n).toBeGreaterThan(5000); expect(fora / n).toBeLessThan(0.01);
  });
  it("tirar o carro da vaga libera o chão debaixo dele, também onde o piso guardava o teto do carro", () => {
    const x = -63.7, z = -352.8, g = (95.66 * Math.PI) / 180, chao = relevo(I)(x, z), P = new Piso(I, relevo(I)), k = P.quadra(x, z), q = I.quadras[k]!, d = abre(`c/${k}p.bin`); P.recebe(k, new Uint8Array(gunzipSync(d.subarray(q.g![0], q.g![0] + q.g![1]))));
    const livres = () => { let n = 0, t = 0; for (let u = -1.6; u <= 1.6; u += 0.2) for (let w = -0.7; w <= 0.7; w += 0.2) { const h = P.cru(x + Math.cos(g) * u + Math.sin(g) * w, z - Math.sin(g) * u + Math.cos(g) * w); t++; if (h !== null && Math.abs(h - chao) < 0.35) n++; } return n / t; };
    expect(livres()).toBeLessThan(0.1); P.retangulo(x, chao, z, g, 3.73, 1.64, true); expect(livres()).toBe(1); P.retangulo(x, chao, z, g, 3.73, 1.64, false); expect(P.cru(x, z)).toBeNull();
  });
});

describe("som da versão leve", () => {
  const base: Ouve = { v: 0, mov: "a pe", fase: 0, chao: true, dentro: false, aereo: false, mm: 0, poca: 0, noite: 0, forca: 0, carros: { peso: 0, lado: 0 } };
  it("a chuva cresce com a intensidade e fica abafada dentro da loja", () => {
    expect(volumes(base).chuva).toBe(0); expect(volumes({ ...base, mm: 60 }).chuva).toBeGreaterThan(volumes({ ...base, mm: 10 }).chuva);
    const rua = volumes({ ...base, mm: 60 }), loja = volumes({ ...base, mm: 60, dentro: true }); expect(loja.chuva).toBeLessThan(rua.chuva); expect(loja.abafa).toBeLessThan(rua.abafa); expect(loja.passam).toBe(0);
  });
  it("só há motor dirigindo, e a rotação cai na troca de marcha", () => {
    expect(volumes({ ...base, v: 8 }).motor).toBe(0); expect(volumes({ ...base, mov: "dirigindo", v: 8 }).motor).toBeGreaterThan(0.4);
    expect(rotacao(4.1)).toBeGreaterThan(rotacao(4.3)); expect(rotacao(8)).toBeGreaterThan(rotacao(5)); expect(rotacao(0)).toBe(26);
  });
});

describe("luz e água da versão leve", () => {
  it("ponto aberto ao céu continua claro depois de compactado", () => {
    let antes = -1; for (let v = 0; v < 256; v++) { const n = arredonda(v); expect(n).toBeGreaterThanOrEqual(antes); expect(Math.abs(n - v)).toBeLessThan(8); antes = n; }
  });
  it("água desce, não cria nem some volume e para quando nivela", () => {
    expect(vazao(0.3, 5, 0, 4, 0.4, 2)).toBeGreaterThan(0); expect(vazao(0.3, 5, 0, 4, 0.4, 2)).toBeCloseTo(-vazao(0, 4, 0.3, 5, 0.4, 2), 12); expect(vazao(0.2, 4, 0.2, 4, 0.4, 2)).toBe(0); expect(vazao(0, 5, 0.3, 4, 0.4, 2)).toBe(0);
    const z = [1, 0.6, 0.2, 0.05, 0.4, 0.9], h = [0.2, 0.2, 0, 0, 0, 0.1], total = 0.5; for (let t = 0; t < 20000; t++) { const f = z.slice(1).map((_, i) => vazao(h[i], z[i], h[i + 1], z[i + 1], 0.4, 2)); f.forEach((v, i) => { h[i] -= v; h[i + 1] += v; }); }
    expect(h.reduce((a, b) => a + b, 0)).toBeCloseTo(total, 9); expect(Math.min(...h)).toBeGreaterThanOrEqual(0); expect(h[0]).toBeLessThan(0.02); expect(h[2] + z[2]).toBeCloseTo(h[3] + z[3], 1);
  });
});
