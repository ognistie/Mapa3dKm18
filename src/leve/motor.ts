import * as T from "three";
import type { Comando, Estado } from "../jogo/ponte";
import { Agua } from "./agua";
import { Mundo, type Nivel3 } from "./mundo";
import { indice, type Interior, type Ponto } from "./pacote";
import { U } from "./sombreador";
import { Som } from "./som";
import { traja, Vida, type Traje } from "./vida";

export interface Rotulo { id: string; nome: string; destaque: boolean }
export interface Ouvinte { estado(e: Estado): void; sel(id: string | null): void; aviso(titulo: string, corpo: string): void; progresso(parte: number): void; caiu(motivo: string): void; pesado(): void }
/** Onde estava quem joga: serve para trocar de qualidade sem voltar ao início. */
export interface Lugar { x: number; z: number; cy: number; hora: number; aereo: boolean; mm: number }
interface Carro { nome: string; cor: number; x: number; y: number; z: number; g: number; v: number; roda: number; esterco: number; pitch: number }
interface Bici { x: number; y: number; z: number; g: number; cor: number; roda: number; fase: number }

const PI2 = Math.PI * 2, volta = (a: number) => ((((a + Math.PI) % PI2) + PI2) % PI2) - Math.PI, rad = Math.PI / 180, tende = (a: number, b: number, k: number) => a + (b - a) * Math.min(1, k);
const TINTA = [[0.42, 0.03, 0.025], [0.02, 0.1, 0.24], [0.03, 0.16, 0.11], [0.62, 0.6, 0.55]].map((c) => c.reduce((s, v, i) => s + Math.round(Math.sqrt(v) * 255) * 256 ** i, 0));
const MORTAS = new Set(["KeyW", "KeyA", "KeyS", "KeyD", "ArrowUp", "ArrowDown", "ArrowLeft", "ArrowRight", "Space"]);
export const DEGRAU = 0.42;

/** Dentro do contorno (IBGE afastado 45 m mais a frente da estação)? */
export function dentroDe(P: [number, number][], x: number, y: number) { let d = false; for (let i = 0, j = P.length - 1; i < P.length; j = i++) if (P[i][1] > y !== P[j][1] > y && x < ((P[j][0] - P[i][0]) * (y - P[i][1])) / (P[j][1] - P[i][1]) + P[i][0]) d = !d; return d; }

export class Motor {
  readonly m: Mundo; readonly vida: Vida; readonly agua: Agua; readonly som = new Som(); private vivo = true; private quadro = 0; private antes = 0; private teclas = new Set<string>(); private solta: (() => void)[] = [];
  // quem joga
  private p = new T.Vector3(); private g = Math.PI; private v = 0; private vy = 0; private noChao = true; private fase = 0; private traje!: Traje; private mov: Estado["movimento"] = "a pe"; private seguro = [new T.Vector3(), new T.Vector3()]; private tSeguro = 0; private foraAvisado = 0;
  private bicis: Bici[]; private bici: Bici | null = null; private carros: Carro[] = []; private vagas: Carro[] = []; private carro: Carro | null = null; private cadeira: Ponto | null = null; private naMao: Ponto | null = null; private abertas = new Map<Ponto, number>(); private portas: { p: Ponto; a: number }[] = [];
  // câmera
  private cy = Math.PI; private cp = -0.16; private dist = 3.4; private braco = 3.4; private toque = 0; private espelho = false; private sens = 1; private calma = false; private aereo = false; private alvo = new T.Vector3(); private destino = new T.Vector3(); private altura = 190; private alturaAlvo = 190; private ay = Math.PI; private ap = -0.85; private olha = new T.Vector3(); private vista = 0;
  private loja: Interior | null = null; private acao: { texto: string; faz(): void } | null = null; private perto = ""; private sel: string | null = null; private salaAtual: Interior | null = null; private relogio = 0;
  private caixa = document.createElement("div"); private placas: { el: HTMLButtonElement; id: string; x: number; y: number; z: number; w: number }[] = []; private nomes = new Map<string, Rotulo>(); private dedos = new Map<number, { x0: number; y0: number; x: number; y: number; anda: boolean }>(); private pinca = 0; private pesado = 0;

  static async cria(tela: HTMLElement, nivel: Nivel3, onde: Lugar | null, o: Ouvinte, economia = false) { const I = await indice(); const m = new Motor(new Mundo(I, tela, nivel, economia), tela, o); await m.abre(onde); return m; }
  private constructor(m: Mundo, private tela: HTMLElement, private o: Ouvinte) {
    this.m = m; this.vida = new Vida(m); this.agua = new Agua(m); this.bicis = m.I.bicicletas.map((b) => ({ x: b.x, y: b.z, z: -b.y, g: b.yaw * rad, cor: TINTA[b.cor], roda: 0, fase: 0 })); for (const q of m.I.interiores) for (const p of q.pontos) if (p.tipo === "porta") this.portas.push({ p, a: 0 });
    this.caixa.className = "leve-placas"; tela.append(this.caixa);
    // a quadra volta do pacote como era: a vaga do carro levado fica livre de novo, e o carro parado em outro lugar volta a barrar
    m.aoReceber = () => { for (const v of this.vagas) this.ocupa(v, true); for (const c of this.carros) if (c !== this.carro) this.ocupa(c, false); };
  }
  private async abre(onde: Lugar | null) {
    const x = onde?.x ?? -42.5, z = onde?.z ?? -24.3; this.p.set(x, 0, z); if (onde) { this.cy = onde.cy; this.aereo = onde.aereo; } else this.cy = Math.PI / 2 + 5 * rad; this.g = this.cy; await this.m.carrega(x, z, this.o.progresso); this.m.aplicaHora(onde?.hora ?? 15.6); this.larga(x, z); if (this.aereo) this.alvo.copy(this.p); this.destino.copy(this.alvo); if (onde?.mm) this.agua.chove(onde.mm, true);
    if (!this.traje) this.traje = traja("H1;R=0.35 G=0.2 B=0.13;curto;R=0.02 G=0.015 B=0.01;camiseta;R=0.05 G=0.12 B=0.2;R=0.6 G=0.6 B=0.6;0;jeans;R=0.05 G=0.07 B=0.13;tenis;R=0.6 G=0.6 B=0.6;R=0.1 G=0.1 B=0.1;-;R=0.1 G=0.1 B=0.1;-;-;R=0.1 G=0.1 B=0.1;0");
    this.liga(); const c = this.m.gl.domElement, cai = (e: Event) => { e.preventDefault(); if (this.vivo) this.o.caiu("A placa de vídeo interrompeu o desenho."); }; c.addEventListener("webglcontextlost", cai); this.solta.push(() => c.removeEventListener("webglcontextlost", cai)); requestAnimationFrame(this.passo);
  }
  poeNomes(L: Rotulo[]) { for (const l of L) this.nomes.set(l.id, l); }
  get lugar(): Lugar { return { x: this.p.x, z: this.p.z, cy: this.cy, hora: this.m.hora, aereo: this.aereo, mm: this.agua.mm }; }

  // ---------------------------------------------------------------- entrada
  private liga() {
    const L = <K extends string>(a: EventTarget, n: K, f: (e: never) => void, op?: AddEventListenerOptions) => { a.addEventListener(n, f as EventListener, op); this.solta.push(() => a.removeEventListener(n, f as EventListener, op)); }, c = this.tela;
    L(document, "keydown", (e: KeyboardEvent) => { if (e.ctrlKey || e.metaKey || e.altKey) return; if (MORTAS.has(e.code)) e.preventDefault(); if (e.repeat) return; this.teclas.add(e.code); if (e.code === "KeyE") this.interage(); else if (e.code === "KeyV") this.manda({ t: "modo", aereo: !this.aereo }); else if (e.code === "KeyR") this.manda({ t: "volta" }); else if (e.code === "Space") this.pula(); });
    for (const n of ["keydown", "pointerdown"]) L(document, n, this.som.acorda, { passive: true }); L(document, "visibilitychange", this.som.visivel); L(document, "keyup", (e: KeyboardEvent) => this.teclas.delete(e.code)); L(window, "blur", () => { this.teclas.clear(); this.dedos.clear(); });
    L(c, "pointerdown", (e: PointerEvent) => { if ((e.target as HTMLElement).closest(".leve-placa")) return; c.setPointerCapture(e.pointerId); this.dedos.set(e.pointerId, { x0: e.clientX, y0: e.clientY, x: e.clientX, y: e.clientY, anda: e.pointerType === "touch" && !this.aereo && e.clientX < c.clientWidth * 0.42 }); c.focus({ preventScroll: true }); });
    L(c, "pointermove", (e: PointerEvent) => {
      const d = this.dedos.get(e.pointerId); if (!d) return; const dx = e.clientX - d.x, dy = e.clientY - d.y; d.x = e.clientX; d.y = e.clientY; if (d.anda) return; const L2 = [...this.dedos.values()].filter((q) => !q.anda);
      if (L2.length === 2) { const D = Math.hypot(L2[0].x - L2[1].x, L2[0].y - L2[1].y); if (this.pinca) this.zoom(Math.log(this.pinca / D) * 6); this.pinca = D; return; } this.pinca = 0; const k = 0.0036 * this.sens; this.toque = performance.now();
      if (this.aereo && (e.buttons & 2 || e.shiftKey)) { const s = this.altura * 0.0016, a = Math.sin(this.ay), b = Math.cos(this.ay); this.destino.x += (dx * b + dy * a) * s; this.destino.z += (-dx * a + dy * b) * s; } else if (this.aereo) { this.ay -= dx * k; this.ap = Math.max(-1.5, Math.min(-0.16, this.ap - dy * k)); } else { this.cy -= dx * k; this.cp = Math.max(-1.25, Math.min(0.7, this.cp - dy * k)); }
    }); for (const n of ["pointerup", "pointercancel"]) L(c, n, (e: PointerEvent) => { this.dedos.delete(e.pointerId); this.pinca = 0; }); L(c, "contextmenu", (e: Event) => e.preventDefault()); L(c, "wheel", (e: WheelEvent) => { e.preventDefault(); this.zoom(Math.sign(e.deltaY) * Math.min(1.5, Math.abs(e.deltaY) / 90)); }, { passive: false });
  }
  private zoom(p: number) { if (this.aereo) this.alturaAlvo = Math.max(22, Math.min(1100, this.alturaAlvo * 1.16 ** p)); else this.dist = Math.max(1.3, Math.min(8, this.dist + p * 0.45)); }
  private eixo() {
    const t = this.teclas, x = (t.has("KeyD") || t.has("ArrowRight") ? 1 : 0) - (t.has("KeyA") || t.has("ArrowLeft") ? 1 : 0), y = (t.has("KeyW") || t.has("ArrowUp") ? 1 : 0) - (t.has("KeyS") || t.has("ArrowDown") ? 1 : 0); for (const d of this.dedos.values()) if (d.anda) { const a = (d.x - d.x0) / 55, b = (d.y0 - d.y) / 55, m = Math.hypot(a, b); return m < 0.15 ? { x: 0, y: 0, forte: false } : { x: a / Math.max(1, m), y: b / Math.max(1, m), forte: m > 1.7 }; }
    const m = Math.hypot(x, y) || 1; return { x: x / m, y: y / m, forte: t.has("ShiftLeft") || t.has("ShiftRight") };
  }

  manda = (c: Comando) => {
    switch (c.t) {
      case "sel": this.sel = c.id; if (c.id && this.aereo) this.foca(c.id); break;
      case "ir": { const l = this.m.I.locais.find((q) => q[0] === c.id); if (l) { this.sel = c.id; void this.pula_para(l[4], -l[5], Math.atan2(l[1] - l[4], -(l[2] - l[5]))); } break; }
      case "ver": this.aereo = true; this.destino.set(c.x, 0, -c.y); this.alturaAlvo = 130; break;
      case "modo": if (c.aereo !== this.aereo) { this.aereo = c.aereo; this.vista = 1; if (c.aereo) { this.alvo.copy(this.p); this.destino.copy(this.p); this.altura = 14; this.alturaAlvo = 190; this.ay = this.cy; if (this.sel) this.foca(this.sel); } } break;
      case "hora": this.m.aplicaHora(c.h); break; case "zoom": this.zoom(c.passo); break; case "inter": this.interage(); break; case "sens": this.sens = c.valor; break; case "calma": this.calma = c.ligada; break; case "som": this.som.liga(c.ligado); break; case "roupa": this.traje = traja(c.texto); break;
      case "espelho": if (c.ligado !== this.espelho) { this.espelho = c.ligado; if (!this.aereo) { this.cy = c.ligado ? this.g + Math.PI + 0.35 : this.g; this.cp = -0.1; } } break;
      case "gira": this.cy += c.graus * rad; break; case "solta": this.teclas.clear(); this.dedos.clear(); break; case "volta": this.desce(); this.p.copy(this.seguro[1]); this.larga(this.p.x, this.p.z); break; case "chuva": if (c.mm < 0) this.agua.seca(); else this.agua.chove(c.mm, c.bueiros); break; default:
    }
  };
  private foca(id: string) { const l = this.m.I.locais.find((q) => q[0] === id); if (l) { this.destino.set(l[1], 0, -l[2]); this.alturaAlvo = Math.min(this.alturaAlvo, 95); } }
  private desce() { this.bici = this.carro = null; this.cadeira = null; this.mov = "a pe"; this.v = this.vy = 0; }
  private async pula_para(x: number, z: number, g: number) { this.desce(); this.naMao = null; this.aereo = false; this.p.set(x, this.m.terreno(x, z), z); this.m.camera.position.set(x, this.p.y + 2, z); await this.m.garante(x, z); if (!this.vivo) return; this.larga(x, z); this.g = this.cy = g; this.cp = -0.1; this.braco = 2.6; }
  /** Bicicleta presa entre outras: sai para o lado livre mais próximo que tenha quatro metros à frente. */
  private tiraDoParaciclo() {
    const p = this.p, P = this.m.piso, livre = (x: number, z: number, g: number) => { let y = p.y; for (let s = 0; s <= 4; s += 0.25) { const X = x + Math.sin(g) * s, Z = z + Math.cos(g) * s; if (this.bloqueio(X, y, Z, 0.32)) return false; y = P.cru(X, Z) ?? y; } return true; };
    for (let r = 0; r <= 3; r += 0.25) for (const giro of [0, 0.4, -0.4, 0.9, -0.9, 1.57, -1.57, 2.3, -2.3, Math.PI]) for (let a = 0, n = r ? 12 : 1; a < n; a++) { const x = p.x + Math.sin((a / n) * PI2) * r, z = p.z + Math.cos((a / n) * PI2) * r, g = this.g + giro; if (livre(x, z, g)) { p.set(x, P.cru(x, z) ?? p.y, z); this.g = volta(g); return; } }
  }
  /** Põe a pessoa na casa livre mais próxima do ponto; em cima de mesa ou balcão, só se não houver chão perto. */
  private larga(x: number, z: number) {
    const P = this.m.piso; let chao = this.m.terreno(x, z); for (const q of this.m.I.interiores) if (Math.hypot(q.centro[0] - x, -q.centro[1] - z) < Math.min(...q.meio)) chao = q.entrada[2];
    for (const sobe of [0.3, 99]) for (let r = 0; r < 14; r += 0.25) for (let a = 0, n = Math.max(1, Math.ceil(r * 14)); a < n; a++) { const X = x + Math.cos((a / n) * PI2) * r, Z = z + Math.sin((a / n) * PI2) * r, h = P.cru(X, Z); if (h !== null && h - chao < sobe && this.bloqueio(X, h, Z, 0.24) === 0) { this.p.set(X, h, Z); this.seguro[0].copy(this.p); this.seguro[1].copy(this.p); this.vy = 0; this.noChao = true; return; } } this.p.set(x, this.m.terreno(x, z), z);
  }

  // ---------------------------------------------------------------- piso e colisão
  /** Quantos pontos do contorno batem em algo. Zero é livre; preso só pode melhorar. */
  private bloqueio(x: number, y: number, z: number, r: number) { let n = 0; const P = this.m.piso; for (let i = 0; i < 9; i++) { const a = i * 0.7854, h = i === 8 ? P.cru(x, z) : P.cru(x + Math.cos(a) * r, z + Math.sin(a) * r); if (h === null || h - y > DEGRAU || (this.noChao && y - h > 1.4)) n += i === 8 ? 4 : 1; } return n; }
  private anda(dx: number, dz: number, r: number) {
    const p = this.p, L = Math.hypot(dx, dz); if (L < 1e-5) return 0; const n = Math.ceil(L / 0.12), cerca = this.m.I.cerca; let feito = 0; dx /= n; dz /= n;
    for (let k = 0; k < n; k++) { const b0 = this.bloqueio(p.x, p.y, p.z, r), a = Math.atan2(dz, dx), s = L / n; let foi = false;
      for (const [t, f] of [[0, 1], [0.45, 0.9], [-0.45, 0.9], [0.95, 0.6], [-0.95, 0.6], [1.35, 0.3], [-1.35, 0.3]]) { const x = p.x + Math.cos(a + t) * s * f, z = p.z + Math.sin(a + t) * s * f, b = this.bloqueio(x, p.y, z, r); if (b && b >= b0) continue; if (!dentroDe(cerca, x, -z) && dentroDe(cerca, p.x, -p.z)) { const g = performance.now(); if (g - this.foraAvisado > 12000) { this.foraAvisado = g; this.o.aviso("Limite do bairro", "Daqui em diante o KM 18 não foi modelado."); } continue; } p.x = x; p.z = z; feito += s * f; foi = true; break; }
      if (!foi) break; const h = this.m.piso.altura(p.x, p.z, p.y); if (h !== null && this.noChao && p.y - h < 0.5) p.y += Math.max(-s * 1.6, Math.min(s * 2.2, h - p.y)); }
    return feito;
  }
  private pula() { if (this.aereo || this.mov !== "a pe" || !this.noChao) return; this.vy = 4.3; this.noChao = false; }
  private ocupa(c: Carro, livre: boolean) { const d = this.m.I.carros[c.nome]; this.m.piso.retangulo(c.x, c.y, c.z, c.g, d.comp, d.larg - 0.25, livre); }

  private aPe(dt: number) {
    const e = this.eixo(), P = this.m.piso, p = this.p, lento = this.agua.perto.aqui > 0.12 ? Math.max(0.45, 1 - this.agua.perto.aqui * 1.1) : 1, quer = (e.x || e.y) && !this.espelho ? (e.forte ? 5.4 : 2.1) * lento : 0; this.v = tende(this.v, quer, dt * (quer > this.v ? 9 : 13)); if (this.v < 0.03) this.v = 0;
    if (quer) { const a = this.cy + Math.atan2(-e.x, e.y), d = volta(a - this.g); this.g += d * Math.min(1, dt * 12); } if (this.v) { const f = this.anda(Math.sin(this.g) * this.v * dt, Math.cos(this.g) * this.v * dt, 0.24); if (f < this.v * dt * 0.25) this.v *= 0.5; }
    const h = P.altura(p.x, p.z, p.y) ?? P.cru(p.x, p.z); if (!this.noChao) { this.vy -= 12.5 * dt; p.y += this.vy * dt; if (h !== null && p.y <= h && this.vy < 0) { p.y = h; this.vy = 0; this.noChao = true; } else if (h === null && this.vy < -9) this.larga(p.x, p.z); } else if (h !== null) { if (p.y - h > 0.5) this.noChao = false; else p.y = tende(p.y, h, dt * 16); }
    this.fase = (this.fase + (this.v * dt * PI2) / (this.v > 3 ? 2.35 : 1.42)) % PI2; this.tSeguro += dt; if (this.tSeguro > 2.5 && this.noChao && !this.loja && this.bloqueio(p.x, p.y, p.z, 0.4) === 0) { this.tSeguro = 0; this.seguro[1].copy(this.seguro[0]); this.seguro[0].copy(p); }
  }
  private pedala(dt: number) {
    const b = this.bici!, e = this.eixo(), freia = this.teclas.has("Space") || e.y < 0, max = e.forte ? 9 : 5.6; this.v = freia ? Math.max(0, this.v - 8 * dt) : e.y > 0 ? tende(this.v, max, dt * 0.9) : Math.max(0, this.v - 0.7 * dt); const vira = (-e.x * 1.9 * dt) / (1 + this.v * 0.16); if (this.v > 0.2) this.g += vira * Math.min(1, this.v / 1.5);
    if (this.v) { const f = this.anda(Math.sin(this.g) * this.v * dt, Math.cos(this.g) * this.v * dt, 0.32); if (f < this.v * dt * 0.4) this.v *= 0.35; } const h = this.m.piso.altura(this.p.x, this.p.z, this.p.y); if (h !== null) this.p.y = tende(this.p.y, h, dt * 14); b.x = this.p.x; b.y = this.p.y; b.z = this.p.z; b.g = this.g - Math.PI / 2; b.roda = (b.roda + (this.v * dt) / 0.33) % PI2; if (!freia && e.y > 0) b.fase = (b.fase + this.v * dt * 1.25) % PI2; this.fase = b.fase;
  }
  private bate(c: Carro, x: number, z: number, g: number) { const d = this.m.I.carros[c.nome], P = this.m.piso, u = Math.cos(g), w = Math.sin(g), a = d.comp / 2 - 0.1, b = d.larg / 2 - 0.28; let n = 0; for (const [i, j] of [[-1, -1], [-1, 0], [-1, 1], [-0.5, 1], [-0.5, -1], [0, 1], [0, -1], [0.5, 1], [0.5, -1], [1, -1], [1, 0], [1, 1]]) { const X = x + i * a * u + j * b * w, Z = z - i * a * w + j * b * u, h = P.cru(X, Z); if (h === null || Math.abs(h - c.y - Math.sin(c.pitch) * i * a) > 0.42) n++; } return n; }
  private dirige(dt: number) {
    const c = this.carro!, e = this.eixo(), d = this.m.I.carros[c.nome], xf = -d.x[0], xt = -d.x[1], freio = this.teclas.has("Space"), P = this.m.piso; const quer = e.y > 0 ? (e.forte ? 16 : 11) : e.y < 0 ? (c.v > 0.5 ? 0 : -3.6) : 0; const k = freio ? 11 : e.y < 0 && c.v > 0.5 ? 9 : e.y ? 3.6 : 1.5; c.v += Math.max(-k * dt, Math.min(k * dt, (freio ? 0 : quer) - c.v)); c.esterco = tende(c.esterco, (-e.x * 0.56) / (1 + Math.abs(c.v) * 0.075), dt * 5);
    const n = Math.max(1, Math.ceil((Math.abs(c.v) * dt) / 0.15)), s = (c.v * dt) / n; for (let i = 0; i < n; i++) { const g = c.g + (s * Math.tan(c.esterco)) / (xf - xt), x = c.x + Math.cos(g) * s, z = c.z - Math.sin(g) * s, a = this.bate(c, x, z, g); if ((a && a >= this.bate(c, c.x, c.z, c.g)) || !dentroDe(this.m.I.cerca, x, -z)) { c.v *= -0.12; break; } c.x = x; c.z = z; c.g = g; }
    const u = Math.cos(c.g), w = Math.sin(c.g), hf = P.altura(c.x + xf * u, c.z - xf * w, c.y), ht = P.altura(c.x + xt * u, c.z - xt * w, c.y); if (hf !== null && ht !== null) { c.y = tende(c.y, (hf + ht) / 2, dt * 12); c.pitch = tende(c.pitch, Math.atan2(hf - ht, xf - xt), dt * 10); } c.roda = (c.roda + (c.v * dt) / d.r) % PI2; this.p.set(c.x, c.y, c.z); this.v = Math.abs(c.v); this.g = c.g + Math.PI / 2;
  }

  // ---------------------------------------------------------------- interação
  private interage() { if (!this.aereo) { this.acao?.faz(); this.procura(); } }
  private procura() {
    const { p, m } = this, I = m.I; this.acao = null; this.perto = ""; this.loja = null; for (const q of I.interiores) { const dx = p.x - q.centro[0], dy = -p.z - q.centro[1], a = q.yaw * rad, u = dx * Math.cos(a) + dy * Math.sin(a), w = -dx * Math.sin(a) + dy * Math.cos(a); if (Math.abs(u) < q.meio[0] && Math.abs(w) < q.meio[1] && Math.abs(p.y - q.entrada[2]) < 1.5) this.loja = q; } if (this.aereo) return;
    if (this.carro) { if (Math.abs(this.carro.v) < 1.2) this.acao = { texto: "Sair do carro", faz: () => { const c = this.carro!; c.v = 0; this.ocupa(c, false); this.desce(); const s = Math.sin(c.g), u = Math.cos(c.g); this.larga(c.x - s * 1.5, c.z - u * 1.5); } }; return; }
    if (this.bici) { if (this.v < 2) this.acao = { texto: "Descer da bicicleta", faz: () => { const b = this.bici!; this.desce(); this.larga(b.x + Math.cos(this.g) * 0.7, b.z - Math.sin(this.g) * 0.7); } }; return; } if (this.cadeira) { this.acao = { texto: "Levantar", faz: () => { const c = this.cadeira!; this.desce(); this.larga(c.x + Math.sin(this.g) * 0.5, -c.y + Math.cos(this.g) * 0.5); } }; return; }
    if (this.naMao) { this.acao = { texto: "Devolver", faz: () => { this.naMao = null; } }; return; } const fx = Math.sin(this.cy), fz = Math.cos(this.cy); let melhor = 2.1;
    for (const q of I.interiores) { if (Math.hypot(q.centro[0] - p.x, -q.centro[1] - p.z) > 22) continue; for (const e of q.pontos) { const dx = e.x - p.x, dz = -e.y - p.z, D = Math.hypot(dx, dz), f = (dx * fx + dz * fz) / (D || 1), v = D - 0.6 * f; if (v >= melhor || f < 0.15 || Math.abs(e.z - p.y) > 2) continue; melhor = v; const porta = this.portas.find((o) => o.p === e); this.acao = { texto: porta && this.abertas.get(e) ? "Fechar geladeira" : e.texto, faz: () => { if (e.tipo === "porta") this.abertas.set(e, this.abertas.get(e) ? 0 : 1); else if (e.tipo === "balcao") this.o.sel(q.id); else if (e.tipo === "senta") { this.cadeira = e; this.mov = "sentado"; this.v = 0; this.g = this.cy = Math.PI / 2 + (e.yaw ?? 0) * rad; this.cp = -0.12; } else { if (e.tipo === "objeto") this.naMao = e; this.o.aviso(e.titulo, e.corpo); } } }; } }
    if (this.acao || this.loja) return; for (const b of this.bicis) { const D = Math.hypot(b.x - p.x, b.z - p.z); if (D < 1.75 && Math.abs(b.y - p.y) < 1.2) { this.acao = { texto: "Pedalar", faz: () => { this.bici = b; this.mov = "pedalando"; this.p.set(b.x, b.y, b.z); this.g = b.g + Math.PI / 2; this.v = 0; this.tiraDoParaciclo(); this.cy = this.g; } }; return; } }
    const meu = this.carros.find((c) => Math.hypot(c.x - p.x, c.z - p.z) < 2.7), vaga = meu ? null : m.carroPerto(p.x, p.z, 2.7); if (meu || (vaga && I.carros[vaga.nome] && Math.abs(vaga.y - p.y) < 0.6)) this.acao = { texto: "Dirigir", faz: () => { const c: Carro = meu ?? { nome: vaga!.nome, cor: vaga!.cor, x: vaga!.x, y: vaga!.y, z: vaga!.z, g: volta(vaga!.giro + Math.PI), v: 0, roda: 0, esterco: 0, pitch: 0 }; if (vaga) { m.retira(vaga.i); this.carros.push(c); this.vagas.push({ ...c }); } this.ocupa(c, true); this.carro = c; this.mov = "dirigindo"; this.cy = c.g + Math.PI / 2; this.cp = -0.2; } };
    let D0 = 6.5; for (const l of I.locais) { const D = Math.hypot(l[4] - p.x, -l[5] - p.z); if (D < D0) { D0 = D; this.perto = l[0]; } } if (!this.acao && this.perto && this.perto !== this.sel) { const id = this.perto; this.acao = { texto: "", faz: () => { this.sel = id; this.o.sel(id); } }; }
  }

  // ---------------------------------------------------------------- câmera
  private camera(dt: number) {
    const c = this.m.camera, d = this.olha;
    if (this.aereo) {
      const e = this.eixo(), s = this.altura * (e.forte ? 1.7 : 0.75) * dt, a = Math.sin(this.ay), b = Math.cos(this.ay); this.destino.x += (a * e.y - b * e.x) * s; this.destino.z += (b * e.y + a * e.x) * s; const [x0, y0, x1, y1] = this.m.I.area; this.destino.x = Math.max(x0, Math.min(x1, this.destino.x)); this.destino.z = Math.max(-y1, Math.min(-y0, this.destino.z)); const k = this.calma ? 1 : dt * 5; this.alvo.x = tende(this.alvo.x, this.destino.x, k); this.alvo.z = tende(this.alvo.z, this.destino.z, k); this.alvo.y = tende(this.alvo.y, this.m.terreno(this.alvo.x, this.alvo.z), dt * 4); this.altura = tende(this.altura, this.alturaAlvo, dt * 4);
      d.set(Math.sin(this.ay) * Math.cos(this.ap), Math.sin(this.ap), Math.cos(this.ay) * Math.cos(this.ap)); c.position.copy(this.alvo).addScaledVector(d, -this.altura); c.position.y = Math.max(c.position.y, this.m.terreno(c.position.x, c.position.z) + 9); c.near = Math.max(0.5, this.altura * 0.02); c.fov = 50;
    } else {
      const carro = !!this.carro, sobre = carro || !!this.bici, P = this.m.piso; if (sobre && this.v > 0.8 && performance.now() - this.toque > 1300) { const alvo = this.g + (this.carro && this.carro.v < -0.3 ? Math.PI : 0); this.cy += volta(alvo - this.cy) * Math.min(1, dt * 2.2); this.cp = tende(this.cp, -0.17, dt * 1.5); }
      const alto = carro ? 1.75 : this.cadeira ? 1.15 : 1.56, quer = this.espelho ? 2.5 : carro ? this.dist + 3 : this.bici ? this.dist + 0.8 : this.loja ? Math.min(this.dist, 2.6) : this.dist; d.set(Math.sin(this.cy) * Math.cos(this.cp), Math.sin(this.cp), Math.cos(this.cy) * Math.cos(this.cp)); const lado = this.espelho ? (c.aspect < 1 ? 0 : 0.55) : carro ? 0 : 0.34, px = this.p.x - Math.cos(this.cy) * lado, pz = this.p.z + Math.sin(this.cy) * lado, py = this.p.y + alto; let L = quer;
      for (let s = carro ? 2.6 : 0.55; s < quer + 0.25; s += 0.14) { const x = px - d.x * s, y = py - d.y * s, z = pz - d.z * s, h = P.cru(x, z) ?? this.m.terreno(x, z); if (P.cheio(x, y, z) || y < h + 0.16) { L = Math.max(0.45, s - 0.3); break; } } this.braco = L < this.braco ? tende(this.braco, L, dt * 22) : tende(this.braco, L, dt * 3.2); c.position.set(px - d.x * this.braco, py - d.y * this.braco, pz - d.z * this.braco); c.near = 0.1; const f = 62 + (this.calma ? 0 : Math.min(9, Math.max(0, this.v - 3) * 1.1)); c.fov = tende(c.fov, f, dt * 4);
    }
    // tela em pé: o painel do personagem ocupa a metade de baixo, então a pessoa sobe para a metade de cima
    if (this.espelho && c.aspect < 1 && !this.aereo) { const W = this.tela.clientWidth, H = this.tela.clientHeight; c.setViewOffset(W, H, 0, H * 0.2, W, H); } else if (c.view?.enabled) c.clearViewOffset();
    c.up.set(0, 1, 0); c.lookAt(c.position.x + d.x, c.position.y + d.y, c.position.z + d.z); c.updateProjectionMatrix(); this.vista = Math.max(0, this.vista - dt);
  }
  private sala() {
    let m = 45, r: Interior | null = this.loja; if (!r) for (const q of this.m.I.interiores) { const D = Math.hypot(q.centro[0] - this.p.x, -q.centro[1] - this.p.z); if (D < m) { m = D; r = q; } } if (r === this.salaAtual) return; this.salaAtual = r; if (!r) { U.uSala.value[0].w = 0; return; } const a = r.yaw * rad; U.uSala.value[0].set(r.centro[0], r.entrada[2], -r.centro[1], r.alto ?? 3); U.uSala.value[1].set(Math.cos(a), Math.sin(a), r.meio[0], r.meio[1]);
    const q = (r.cor - 2700) / 3800; U.uSalaCor.value.setRGB(1, 0.8 + q * 0.17, 0.58 + q * 0.4); for (let i = 0; i < 6; i++) { const l = r.luzes[i]; U.uSalaLuz.value[i].set(l?.[0] ?? 0, l?.[2] ?? -99, l ? -l[1] : 0, l ? 1 : 0); }
  }

  // ---------------------------------------------------------------- nomes dos lugares
  private escolhePlacas() {
    const c = this.m.camera, lim = this.aereo ? Math.max(90, Math.min(520, this.altura * 1.7)) : 34, d = c.getWorldDirection(new T.Vector3()), L: { id: string; x: number; y: number; z: number; o: number }[] = []; if (!this.loja && !this.espelho) for (const q of this.m.I.locais) { const x = q[4], z = -q[5], y = q[6] + (this.aereo ? 9 : 3.5), X = x - c.position.x, Y = y - c.position.y, Z = z - c.position.z, D = Math.hypot(X, Y, Z), n = this.nomes.get(q[0]); if (!n || (D > lim && q[0] !== this.sel) || X * d.x + Y * d.y + Z * d.z < D * 0.35) continue; L.push({ id: q[0], x, y, z, o: (q[0] === this.sel ? -1e4 : 0) + (n.destaque ? -lim * 0.5 : 0) + D }); }
    L.sort((a, b) => a.o - b.o); const ocup: number[][] = [], v = new T.Vector3(), W = this.tela.clientWidth, H = this.tela.clientHeight, fica: typeof L = []; for (const l of L) { v.set(l.x, l.y, l.z).project(c); const x = (v.x * 0.5 + 0.5) * W, y = (0.5 - v.y * 0.5) * H, w = 22 + this.nomes.get(l.id)!.nome.length * 7; if (v.z > 1 || x < -w || x > W + w || y < 60 || y > H || ocup.some((o) => Math.abs(o[0] - x) < (o[2] + w) / 2 + 4 && Math.abs(o[1] - y) < 30)) continue; ocup.push([x, y, w]); fica.push(l); if (fica.length > (this.aereo ? 34 : 16)) break; }
    const quer = new Map(fica.map((l) => [l.id, l])); this.placas = this.placas.filter((p) => { if (quer.has(p.id)) { quer.delete(p.id); return true; } p.el.remove(); return false; }); for (const l of quer.values()) { const el = document.createElement("button"), n = this.nomes.get(l.id)!; el.className = "leve-placa"; el.tabIndex = -1; el.textContent = n.nome; el.onclick = () => { this.sel = l.id; this.o.sel(l.id); }; this.caixa.append(el); this.placas.push({ el, id: l.id, x: l.x, y: l.y, z: l.z, w: 0 }); } for (const p of this.placas) p.el.dataset.sel = String(p.id === this.sel);
  }
  private movePlacas() { const c = this.m.camera, v = new T.Vector3(), W = this.tela.clientWidth, H = this.tela.clientHeight; for (const p of this.placas) { v.set(p.x, p.y, p.z).project(c); const fora = v.z > 1; p.el.style.transform = `translate(${((v.x * 0.5 + 0.5) * W).toFixed(1)}px,${((0.5 - v.y * 0.5) * H).toFixed(1)}px) translate(-50%,-50%)`; p.el.style.opacity = fora ? "0" : "1"; } }

  // ---------------------------------------------------------------- quadro
  private bicicleta(b: Bici, D: number) {
    const e = b === this.bici ? this.eixo().x * -0.35 : 0, u = Math.cos(b.g), w = Math.sin(b.g), nv = D < 8 ? 0 : D < 30 ? 1 : 2, em = (n: string, x: number, y: number, l = 0, g = 0, pt = 0, cor = 16777215, cap = 40) => this.vida.poe("Bike_" + n, nv, b.x + x * u + l * w, b.y + y, b.z - x * w + l * u, b.g + g, pt, cor, 1, 0.9, cap); em("Quadro", 0, 0, 0, 0, 0, b.cor); if (D > 70) { em("Roda", -0.455, 0.335, 0, 0, 0, 16777215, 80); em("Roda", 0.61, 0.335, 0, 0, 0, 16777215, 80); return; } em("Garfo", 0.44, 0.75, 0, e, 0, b.cor); em("Roda", -0.455, 0.335, 0, 0, -b.roda, 16777215, 80); em("Roda", 0.44 + 0.17 * Math.cos(e), 0.335, -0.17 * Math.sin(e), e, -b.roda, 16777215, 80); em("Pedivela", 0, 0.285, 0, 0, -b.fase); const c = Math.cos(b.fase) * 0.17, s = Math.sin(b.fase) * 0.17; em("Pedal", c, 0.285 - s, -0.072); em("Pedal", -c, 0.285 + s, 0.072); this.vida.marca(b.x, b.y, b.z, b.g, 1.6, 0.35, 0.4);
  }
  private passo = (t: number) => {
    if (!this.vivo) return; requestAnimationFrame(this.passo); const ms = this.antes ? t - this.antes : 16.7; this.antes = t; const dt = Math.min(0.1, ms / 1000), { m, p } = this; this.quadro++;
    if (!this.aereo && m.piso.tem(p.x, p.z)) { if (this.carro) this.dirige(dt); else if (this.bici) this.pedala(dt); else if (this.cadeira) { p.set(this.cadeira.x, tende(p.y, this.cadeira.z, dt * 8), -this.cadeira.y); this.v = 0; } else this.aPe(dt); } this.camera(dt); const olho = m.camera.position;
    this.vida.passo(dt, { x: p.x, z: p.z, raio: this.carro ? 1.6 : 0.3 }, olho); if (!this.carro && (this.aereo || this.braco > 0.75)) { const pose = this.bici ? 1 : this.cadeira ? 2 : this.noChao ? 0 : 3, u = this.bici ? 0.2 : 0; this.vida.corpoEm({ x: p.x - Math.sin(this.g) * u, y: p.y + (this.bici ? 0.05 : 0), z: p.z - Math.cos(this.g) * u, giro: this.g, fase: this.v || this.bici ? this.fase : Math.sin(t / 900) * 0.12, amp: Math.min(1, this.v / 1.3), corre: T.MathUtils.smoothstep(this.v, 2.4, 4.8), pose, traje: this.traje, ceu: this.loja ? 0.35 : 0.95 }); }
    for (const b of this.bicis) { const D = Math.hypot(b.x - olho.x, b.z - olho.z); if (D < 150) this.bicicleta(b, D); } for (const c of this.carros) { const D = Math.hypot(c.x - olho.x, c.z - olho.z); if (D < 400) this.vida.carro(c.nome, true, c.x, c.y, c.z, c.g, c.pitch, c.cor, c.roda, D, c.esterco); }
    for (const o of this.portas) { if (Math.hypot(o.p.x - p.x, -o.p.y - p.z) > 24) continue; o.a = tende(o.a, this.abertas.get(o.p) ? 1.35 : 0, dt * 6); this.vida.poe("Movel_GeladeiraPorta_Transp", 0, o.p.x, o.p.z, -o.p.y, (o.p.yaw ?? 0) * rad + o.a, 0, 16777215, 1, 0.4, 60); }
    for (const q of m.I.interiores) { if (Math.hypot(q.centro[0] - p.x, -q.centro[1] - p.z) > 26) continue; for (const e of q.pontos) if (e.malha) { const n = e.malha.slice(3); if (e === this.naMao) { const d = this.olha; this.vida.poe(n, 0, olho.x + d.x * 0.85, olho.y + d.y * 0.85 - 0.12, olho.z + d.z * 0.85, t / 1400, 0, 16777215, 1, 0.5, 6); } else this.vida.poe(n, 0, e.x, e.z, -e.y, (e.yaw ?? 0) * rad, 0, 16777215, 1, 0.4, 6); } } this.vida.envia();
    this.sala(); if (this.agua.ativa) { let teto = false; for (let y = 2.4; y < 7 && !teto; y += 0.5) teto = m.piso.cheio(olho.x, olho.y + y - 1.6, olho.z); const a = this.aereo ? this.alvo : p; this.agua.passo(dt, a.x, a.z, teto || !!this.loja); } m.desenha(this.aereo ? this.alvo : p, dt); m.ritmo(ms); if (this.quadro % 4 === 0) this.ouve(); if (this.quadro % 8 === 0) this.escolhePlacas(); this.movePlacas();
    if (t - this.relogio > 110) { const foi = Math.min(1500, t - this.relogio); this.relogio = t; if (!this.aereo || this.quadro % 30 === 0) this.procura(); if (this.aereo) { this.acao = null; this.perto = ""; } this.emite(); const q = m.medida; if (q.fps && q.fps < (m.nivel ? 26 : 18) && q.escala <= m.qualidade.pixels[0] * Math.min(1, devicePixelRatio) + 0.02 && !m.economia && document.visibilityState === "visible") { if ((this.pesado += foi) > 6500) { this.pesado = -1e9; this.o.pesado(); } } else if (this.pesado > 0) this.pesado = Math.max(0, this.pesado - foi); }
  };
  private ouve() { const a = this.agua; this.som.passo({ v: this.carro ? Math.abs(this.carro.v) : this.v, mov: this.mov, fase: this.fase, chao: this.noChao, dentro: !!this.loja && !this.aereo, aereo: this.aereo, mm: a.ativa ? a.mm : 0, poca: a.ativa ? a.perto.aqui : 0, noite: U.uNoite.value as number, forca: this.eixo().y ? 1 : 0, carros: this.vida.barulho }); }
  private emite() {
    const a = this.aereo ? this.alvo : this.p, y = this.aereo ? this.ay : this.cy, w = this.agua; this.o.estado({ x: a.x, y: -a.z, giro: volta(Math.atan2(Math.cos(y), Math.sin(y))) / rad, aereo: this.aereo, hora: this.m.hora, nivel: this.m.nivel, loja: this.loja?.id ?? "", acao: this.acao?.texto ?? "", perto: this.perto, velocidade: this.v * 3.6, movimento: this.mov, chuva: w.ativa ? { mm: w.mm, acumulado: w.acumulado, fundo: w.perto.fundo, em: [w.perto.x, -w.perto.z], aqui: w.perto.aqui, bueiros: w.bueiros } : undefined });
  }
  fecha() { this.vivo = false; for (const f of this.solta) f(); this.agua.fecha(); this.som.fecha(); this.caixa.remove(); this.m.fecha(); }
}
