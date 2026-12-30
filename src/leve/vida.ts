import * as T from "three";
import { descreve, sorteia } from "../jogo/visual";
import { bits, pessoa, type PECA } from "./formas";
import { envia, lote, type Mundo } from "./mundo";
import type { Rota } from "./pacote";
import { gente, mancha } from "./sombreador";

const casa = (s: number) => () => { s = (s * 1664525 + 1013904223) % 4294967296; return s / 4294967296; };
/** "R=0.1 G=0.2 B=0.3" em um número de três bytes, com raiz para guardar os tons escuros. */
const junta = (t: string) => { const v = t.match(/[\d.]+/g)?.map(Number) ?? [1, 1, 1]; return v.slice(0, 3).reduce((s, x, i) => s + Math.round(Math.sqrt(Math.min(1, x)) * 255) * 256 ** i, 0); };
export interface Traje { cores: number[]; pecas: number; largura: number; altura: number }
/** Lê o mesmo texto que o Unreal recebe (src/jogo/visual.ts) e escolhe as peças da malha única. */
export function traja(texto: string): Traje {
  const c = texto.split(";"), P: (keyof typeof PECA)[] = [], [corpo, , cabelo, , cima, , , estampa, baixo, , pes] = c, cabeca = c[13], chapeu = cabeca === "bone" || cabeca === "capacete";
  if (cabelo === "topete" || cabelo === "crespo") P.push(chapeu ? "cabeloCurto" : "cabeloCheio"); else if (cabelo !== "raspado") P.push("cabeloCurto"); if (cabelo === "rabo" || cabelo === "trancas") P.push("rabo"); if (cabelo === "longo" || cabelo === "trancas") P.push("longo"); if (cabelo === "coque" && !chapeu) P.push("coque");
  if (["camisa", "manga_longa", "moletom", "jaqueta"].includes(cima)) P.push("mangaLonga"); else if (cima !== "regata") P.push("mangaCurta"); if (cima === "vestido" || baixo === "saia") P.push("saia"); else P.push(baixo === "bermuda" || baixo === "short" ? "curta" : "calca");
  if (cabeca !== "-" && cabeca) P.push(cabeca as "bone"); if (c[15] === "oculos") P.push("oculos"); if (c[16] === "mochila") P.push("mochila"); if (c[18] === "1") P.push("barba"); if (pes === "bota") P.push("canoAlto"); if (corpo[1] === "2") P.push("barriga");
  return { cores: [junta(c[1]), junta(c[5]), junta(cima === "vestido" ? c[5] : c[9]), junta(c[11]), junta(c[3]), junta(c[14]), junta(c[17]), junta(c[6])], pecas: bits(...P) + Number(estampa) * 2 ** 19, largura: corpo[1] === "2" ? 1.12 : corpo[0] === "H" ? 1.02 : 0.93, altura: corpo[0] === "H" ? 1.03 : 0.95 };
}

/** Caminho fechado percorrido por distância. */
export class Trilha {
  readonly P: [number, number, number][]; readonly S: number[] = [0]; readonly total: number;
  constructor(r: Rota) {
    const B = r.pontos, n = B.length, L: [number, number, number][] = [];
    if (r.curva) for (let i = 0; i < n; i++) {                       // circuito dado pelo eixo: vai para a faixa da direita e arredonda a esquina
      const a = B[(i + n - 1) % n], b = B[i], c = B[(i + 1) % n], u = Math.hypot(b[0] - a[0], b[1] - a[1]), v = Math.hypot(c[0] - b[0], c[1] - b[1]), d1 = [(b[0] - a[0]) / u, (b[1] - a[1]) / u], d2 = [(c[0] - b[0]) / v, (c[1] - b[1]) / v], o = 1.35, reta = Math.abs(d1[0] * d2[1] - d1[1] * d2[0]) < 0.05, q = Math.min(6, u / 2.2, v / 2.2);
      const cruza = reta ? [b[0] + d1[1] * o, b[1] - d1[0] * o] : cruzamento(b, d1, d2, o); for (let t = 0; t <= 6; t++) { const f = t / 6, p0 = [cruza[0] - d1[0] * q, cruza[1] - d1[1] * q], p2 = [cruza[0] + d2[0] * q, cruza[1] + d2[1] * q]; L.push([(1 - f) ** 2 * p0[0] + 2 * f * (1 - f) * cruza[0] + f * f * p2[0], (1 - f) ** 2 * p0[1] + 2 * f * (1 - f) * cruza[1] + f * f * p2[1], b[2]]); }
    } else L.push(...B);
    this.P = L; for (let i = 0; i < L.length; i++) { const a = L[i], b = L[(i + 1) % L.length]; this.S.push(this.S[i] + Math.hypot(b[0] - a[0], b[1] - a[1])); } this.total = this.S[L.length];
  }
  em(s: number, r: T.Vector3) {
    s = ((s % this.total) + this.total) % this.total; let a = 0, b = this.P.length; while (b - a > 1) { const m = (a + b) >> 1; if (this.S[m] <= s) a = m; else b = m; }
    const p = this.P[a], q = this.P[(a + 1) % this.P.length], f = (s - this.S[a]) / (this.S[a + 1] - this.S[a] || 1); return r.set(p[0] + (q[0] - p[0]) * f, p[2] + (q[2] - p[2]) * f, -(p[1] + (q[1] - p[1]) * f));
  }
}
function cruzamento(b: number[], d1: number[], d2: number[], o: number) { const p = [b[0] + d1[1] * o, b[1] - d1[0] * o], q = [b[0] + d2[1] * o, b[1] - d2[0] * o], k = d1[0] * d2[1] - d1[1] * d2[0], t = ((q[0] - p[0]) * d2[1] - (q[1] - p[1]) * d2[0]) / k; return [p[0] + d1[0] * t, p[1] + d1[1] * t]; }

const CORES = [[0.75, 0.75, 0.73], [0.05, 0.05, 0.055], [0.42, 0.43, 0.44], [0.2, 0.205, 0.215], [0.75, 0.75, 0.73], [0.32, 0.03, 0.03], [0.04, 0.09, 0.2], [0.05, 0.05, 0.055], [0.38, 0.33, 0.26], [0.1, 0.16, 0.11], [0.42, 0.43, 0.44], [0.22, 0.07, 0.03]].map((c) => c.reduce((s, x, i) => s + Math.round(Math.sqrt(x) * 255) * 256 ** i, 0));
interface Veiculo { t: Trilha; s: number; v: number; max: number; nome: string; moto: boolean; cor: number; x: number; y: number; z: number; g: number; roda: number; parado: number; traje?: Traje; comp: number; pitch: number }
interface Andante { t: Trilha | null; s: number; v: number; max: number; lado: number; traje: Traje; x: number; y: number; z: number; g: number; fase: number; dentro: boolean }
export interface Corpo { x: number; y: number; z: number; giro: number; fase: number; amp: number; corre: number; pose: number; traje: Traje; ceu: number }
type LoteGente = ReturnType<typeof lote>;

export class Vida {
  private carros: Veiculo[] = []; private gente: Andante[] = []; private pecas = new Map<string, Awaited<ReturnType<Mundo["peca"]>> | "vem">(); private corpo: LoteGente; private chao: LoteGente; private a = new T.Vector3(); private b = new T.Vector3();
  /** carros andando perto da câmera: quanto se ouve e de que lado, de -1 a 1 */
  barulho = { peso: 0, lado: 0 };
  constructor(private m: Mundo) {
    const I = m.I, r = casa(18), frota = Object.entries(I.frota).flatMap(([n, k]) => Array<string>(k).fill(n)), T1 = I.rotas.map((q) => new Trilha(q));
    I.rotas.forEach((q, z) => { const n = q.carros ?? 6; for (let i = 0; i < n; i++) { const moto = (i + z) % 4 === 3, nome = moto ? I.motos[Math.floor(r() * I.motos.length)] : frota[Math.floor(r() * frota.length)]; this.carros.push({ t: T1[z], s: (T1[z].total * (i + 0.3)) / n, v: 5, max: (q.nome === "Autonomistas" ? 10.5 : 7.4) + r() * 1.6, nome, moto, cor: CORES[Math.floor(r() * CORES.length)], x: 0, y: 0, z: 0, g: 0, roda: 0, parado: 0, pitch: 0, comp: moto ? 2 : (I.carros[nome]?.comp ?? 4.2), traje: moto ? traja(descreve({ ...sorteia(r), cabeca: "capacete", cima: "jaqueta", baixo: "jeans" })) : undefined }); } });
    for (const q of I.calcadas) { const t = new Trilha(q), n = q.pessoas ?? 4; if (t.total < 200) continue; for (let i = 0; i < n; i++) this.gente.push(this.nova(r, t, (t.total * (i + r() * 0.7)) / n)); }
    for (const q of I.interiores) for (const p of q.pessoas) this.gente.push({ ...this.nova(r, null, 0), x: p.x, y: p.z, z: -p.y, g: Math.PI / 2 + (p.yaw * Math.PI) / 180, dentro: true });
    this.corpo = lote(pessoa(), gente(m.qualidade), 110, [["iC", 4], ["iD", 4], ["iE", 4]]); m.cena.add(this.corpo.mesh); m.vivos.push({ mesh: this.corpo.mesh, mat: this.corpo.mesh.material, fundo: gente(m.qualidade, true) });
    const g = new T.BufferGeometry(); g.setAttribute("position", new T.Float32BufferAttribute([-0.5, 0, -0.5, -0.5, 0, 0.5, 0.5, 0, 0.5, 0.5, 0, -0.5], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); this.chao = lote(g, mancha(), 220); this.chao.mesh.renderOrder = 6; m.cena.add(this.chao.mesh); m.vivos.push({ mesh: this.chao.mesh, mat: this.chao.mesh.material, fundo: null });
  }
  private nova(r: () => number, t: Trilha | null, s: number): Andante { return { t, s, v: 0, max: 1.05 + r() * 0.45, lado: (r() - 0.5) * 0.9, traje: traja(descreve(sorteia(r))), x: 0, y: 0, z: 0, g: 0, fase: r() * 6, dentro: false }; }
  private pega(nome: string, nv: number, cap: number) { const k = nome + nv, l = this.pecas.get(k); if (l) return l === "vem" ? null : l; this.pecas.set(k, "vem"); void this.m.peca(nome, nv, cap).then((x) => this.pecas.set(k, x)); return null; }
  /** Desenha uma peça do kit neste quadro. */
  poe(nome: string, nv: number, x: number, y: number, z: number, giro: number, pitch = 0, cor = 16777215, esc = 1, ceu = 0.85, cap = 24) { const l = this.pega(nome, nv, cap); if (!l || l.n >= l.cap) return; const w = l.n++ * 4; l.a[w] = x; l.a[w + 1] = y; l.a[w + 2] = z; l.a[w + 3] = giro; l.b[w] = esc; l.b[w + 1] = ceu; l.b[w + 2] = cor; l.b[w + 3] = pitch; }
  marca(x: number, y: number, z: number, giro: number, cx: number, cz: number, forca: number, pitch = 0) { const l = this.chao; if (l.n >= l.cap) return; const w = l.n++ * 4; l.a[w] = x; l.a[w + 1] = y; l.a[w + 2] = z; l.a[w + 3] = giro; l.b[w] = cx; l.b[w + 1] = cz; l.b[w + 2] = forca; l.b[w + 3] = Math.tan(pitch); }
  corpoEm(c: Corpo) { const l = this.corpo; if (l.n >= l.cap) return; const i = l.n++, w = i * 4, { cores: k, pecas, largura, altura } = c.traje; l.a.set([c.x, c.y, c.z, c.giro], w); l.b.set([c.fase, c.amp, c.corre, c.pose], w); (l.mais.iC.array as Float32Array).set([k[0], k[1], k[2], k[3]], w); (l.mais.iD.array as Float32Array).set([k[4], k[5], k[6], k[7]], w); (l.mais.iE.array as Float32Array).set([pecas, largura, altura, c.ceu], w); this.marca(c.x, c.y, c.z, 0, 0.75, 0.75, c.pose === 1 ? 0 : 0.42 * c.ceu); }
  /** `g` é o rumo em que o carro anda. O modelo nasce com a frente em -X, por isso é desenhado virado. */
  carro(nome: string, dono: boolean, x: number, y: number, z: number, g: number, pitch: number, cor: number, roda: number, D: number, esterco = 0) {
    const d = this.m.I.carros[nome], c = Math.cos(g), s = Math.sin(g), nv = D < 13 ? 0 : D < 70 ? 1 : 2; if (nv === 2 || !d) { this.poe("Carro_" + nome, nv, x, y, z, g + Math.PI, -pitch, cor); return; } this.poe((dono ? "CarroM_" : "Carro_") + nome, nv, x, y, z, g + Math.PI, -pitch, cor); this.marca(x, y, z, g, d.comp * 1.08, 2.15, 0.62, pitch); if (!dono) return;
    for (const [i, eixo] of d.x.entries()) for (const L of [1, -1]) { const fx = -eixo, dz = -L * d.y, dy = d.r + Math.sin(pitch) * fx; this.poe(`Roda_Carro_${d.aro}_${L > 0 ? "E" : "D"}`, 1, x + fx * c + dz * s, y + dy, z - fx * s + dz * c, g + (i === 0 ? esterco : 0), -roda, 16777215, d.r / 0.33, 0.7, 90); }
  }

  /** Avança o trânsito e quem anda na calçada. `eu` é quem joga: ninguém passa por cima. */
  passo(dt: number, eu: { x: number; z: number; raio: number }, olho: T.Vector3) {
    for (const l of this.pecas.values()) if (l !== "vem") l.n = 0; this.corpo.n = this.chao.n = 0; const C = this.carros, G = this.gente, { a, b } = this, direita = this.m.camera.matrixWorld.elements; let soma = 0, lados = 0;
    for (const c of C) {
      const fx = Math.cos(c.g), fz = -Math.sin(c.g); let alvo = c.max; const curva = this.curva(c); alvo = Math.min(alvo, curva);
      const olha = (x: number, z: number, larg: number, folga: number, cruza: boolean) => { const dx = x - c.x, dz = z - c.z; if (Math.abs(dx) > 26 || Math.abs(dz) > 26) return; const f = dx * fx + dz * fz, l = Math.abs(dx * -fz + dz * fx); if (f > 0.4 && f < 4 + c.v * 2.1 + folga && l < larg && !(cruza && c.parado > 5)) alvo = Math.min(alvo, Math.max(0, (f - folga) * 0.9)); };
      for (const o of C) if (o !== c) olha(o.x, o.z, 1.7, (c.comp + o.comp) / 2 + 1.3, Math.cos(o.g - c.g) < 0.7); olha(eu.x, eu.z, 1.45 + eu.raio * 0.4, c.comp / 2 + 1.6 + eu.raio, false); for (const p of G) if (!p.dentro) olha(p.x, p.z, 1.25, c.comp / 2 + 1.5, true);
      c.v += Math.max(-7 * dt, Math.min(2.4 * dt, alvo - c.v)); if (c.v < 0.15 && alvo < 0.2) { c.v = 0; c.parado += dt; if (c.parado > 9) c.parado = 0; } else if (c.v > 2) c.parado = 0; c.s += c.v * dt; c.t.em(c.s + 1.2, a); c.t.em(c.s - 1.2, b); const g = Math.atan2(-(a.z - b.z), a.x - b.x); c.g = g; c.x = (a.x + b.x) / 2; c.z = (a.z + b.z) / 2;
      const D = Math.hypot(c.x - olho.x, c.z - olho.z, c.y - olho.y), barulho = (c.v / 11) * Math.min(1, (6 / (D + 2)) ** 1.5); if (barulho > 0.004) { soma += barulho; lados += (barulho * ((c.x - olho.x) * direita[0] + (c.z - olho.z) * direita[2])) / (D || 1); } a.y = this.m.terreno(a.x, a.z); b.y = this.m.terreno(b.x, b.z); // a rota tem pontos espaçados; a rua sobe e desce entre eles
      if (D < 130) { const ha = this.m.piso.cru(a.x, a.z), hb = this.m.piso.cru(b.x, b.z); if (ha !== null && Math.abs(ha - a.y) < 0.35) a.y = ha; if (hb !== null && Math.abs(hb - b.y) < 0.35) b.y = hb; } const y = (a.y + b.y) / 2, p = Math.atan2(a.y - b.y, 2.4), k = Math.min(1, dt * 9); c.y = Math.abs(y - c.y) > 2 ? y : c.y + (y - c.y) * k; c.pitch += (p - c.pitch) * k; const d = this.m.I.carros[c.nome], raio = c.moto ? 0.3 : (d?.r ?? 0.32); c.roda = (c.roda + (c.v * dt) / raio) % 6.2832; if (D > 520) continue;
      if (!c.moto) this.carro(c.nome, true, c.x, c.y, c.z, g, c.pitch, c.cor, c.roda, D); else { const nv = D < 12 ? 0 : D < 60 ? 1 : 2, u = Math.cos(g), w = Math.sin(g); this.poe("MotoM_" + c.nome, nv, c.x, c.y, c.z, g + Math.PI, -c.pitch, c.cor); for (const f of [-0.64, 0.64]) this.poe("Roda_Moto_0", nv ? 1 : 0, c.x + f * u, c.y + 0.3 + Math.sin(c.pitch) * f, c.z - f * w, g, -c.roda, 16777215, 1, 0.8, 40); this.marca(c.x, c.y, c.z, g, 2, 0.8, 0.5, c.pitch); if (D < 180) this.corpoEm({ x: c.x - u * 0.24, y: c.y + 0.02, z: c.z + w * 0.24, giro: g + Math.PI / 2, fase: 1.1, amp: 0, corre: 0, pose: 1, traje: c.traje!, ceu: 0.9 }); }
    }
    this.barulho.peso = soma; this.barulho.lado = soma ? Math.max(-1, Math.min(1, lados / soma)) * 0.8 : 0;
    for (const p of G) {
      const D = Math.hypot(p.x - olho.x, p.z - olho.z); if (p.t) {
        const perto = Math.hypot(p.x - eu.x, p.z - eu.z); let alvo = p.max; if (perto < 0.75 + eu.raio) alvo = 0.2; for (const c of C) if (Math.hypot(c.x - p.x, c.z - p.z) < 3.2 && c.v > 1) alvo = 0; p.v += (alvo - p.v) * Math.min(1, dt * 5); p.s += p.v * dt; p.t.em(p.s + 0.5, a); p.t.em(p.s - 0.5, b); const alvoG = Math.atan2(a.x - b.x, a.z - b.z); let dg = ((alvoG - p.g + 9.42478) % 6.28318) - 3.14159; if (D > 400) dg = alvoG - p.g; p.g += dg * Math.min(1, dt * 6); const x = (a.x + b.x) / 2 + Math.cos(p.g) * p.lado, z = (a.z + b.z) / 2 - Math.sin(p.g) * p.lado, h = D < 130 ? this.m.piso.cru(x, z) : null; p.x = x; p.z = z; const y = h !== null && Math.abs(h - a.y) < 1 ? h : (a.y + b.y) / 2; p.y = Math.abs(y - p.y) > 1.5 ? y : p.y + (y - p.y) * Math.min(1, dt * 9);
      } else if (D > 30) continue; else p.v = 0; p.fase = (p.fase + (p.v * dt * 6.2832) / 1.42) % 6.2832; if (D < 240) this.corpoEm({ x: p.x, y: p.y, z: p.z, giro: p.g, fase: p.t ? p.fase : Math.sin(p.fase) * 0.1, amp: Math.min(1, p.v / 1.05), corre: 0, pose: 0, traje: p.traje, ceu: p.dentro ? 0.3 : 0.92 });
    }
  }
  private curva(c: Veiculo) { const { a, b } = this; c.t.em(c.s + 5, a); c.t.em(c.s, b); const x = a.x - b.x, z = a.z - b.z; c.t.em(c.s + 11, b); const u = b.x - a.x, w = b.z - a.z, s = Math.abs(x * w - z * u) / (Math.hypot(x, z) * Math.hypot(u, w) || 1); return 2.6 + 11 * (1 - Math.min(1, s * 1.35)); }
  envia() { for (const l of this.pecas.values()) if (l !== "vem") envia(l); envia(this.chao); envia(this.corpo); const l = this.corpo; for (const x of Object.values(l.mais)) { x.clearUpdateRanges(); x.addUpdateRange(0, l.n * 4); x.needsUpdate = true; } }
  get contagem() { return { veiculos: this.carros.length, pessoas: this.gente.length }; }
}
