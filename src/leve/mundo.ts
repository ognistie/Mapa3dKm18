import * as T from "three";
import { arvore, moita } from "./formas";
import { abre, geometria, Piso, poe, relevo, type Bloco, type Indice, type Quadra } from "./pacote";
import { ceu, planta, superficie, texturas, U, type Nivel, type Qualidade } from "./sombreador";

export type Nivel3 = Nivel;
/** Distâncias em metros. O nível muda alcance e luz, nunca o bairro: tudo continua no lugar em qualquer computador. */
export const NIVEIS: (Qualidade & { perto: number; medio: number; plantas: number; mapa: number; longe: number; pixels: [number, number]; aniso: boolean; cadaSombra: number })[] = [
  { detalhe: false, sombras: 1, perto: 34, medio: 230, plantas: 55, mapa: 1024, longe: 1024, pixels: [0.55, 1], aniso: false, cadaSombra: 0 },
  { detalhe: true, sombras: 1, perto: 58, medio: 380, plantas: 85, mapa: 2048, longe: 2048, pixels: [0.7, 1.25], aniso: true, cadaSombra: 2 },
  { detalhe: true, sombras: 2, perto: 85, medio: 560, plantas: 130, mapa: 3072, longe: 2048, pixels: [0.85, 2], aniso: true, cadaSombra: 1 },
];
/** Para navegador sem aceleração de vídeo ou placa muito antiga: sem sombra projetada, alcance curto e imagem menor. O bairro, as lojas e os comandos são os mesmos. */
export const ECONOMIA: (typeof NIVEIS)[number] = { detalhe: false, sombras: 0, perto: 14, medio: 70, plantas: 26, mapa: 16, longe: 16, pixels: [0.3, 0.5], aniso: false, cadaSombra: 0 };
interface Celula { q: Quadra; k: number; caixa: T.Box3; meio: T.Vector3; l?: T.Mesh; m?: T.Mesh; p?: T.Mesh; f?: T.Mesh; dados?: Uint8Array; pedindo: { p?: AbortController; m?: AbortController }; nivel: 0 | 1 | 2; d: number; vista: boolean; some: boolean; teste: { caixa: T.Mesh; q: WebGLQuery; espera: boolean; quando: number; de: T.Vector3 } | null }
interface Lote { mesh: T.Mesh<T.InstancedBufferGeometry, T.RawShaderMaterial>; a: Float32Array; b: Float32Array; aa: T.InstancedBufferAttribute; ab: T.InstancedBufferAttribute; n: number; cap: number; vidro: boolean }
const PEQUENO = /Numero|Interfone|CaixaCorreio|Medidor|Cartazes|Basculante|Boca|Poco|Sacos|Vaso|Cavalete|Antena|Hidrante|Lixeira|Floreira|ArCond/;

/** Lote de instâncias com capacidade fixa: mudar a lista só reescreve um trecho da memória da placa. */
export function lote(g: T.BufferGeometry, mat: T.RawShaderMaterial, cap: number, extras: [string, number][] = []): Lote & { mais: Record<string, T.InstancedBufferAttribute> } {
  const i = new T.InstancedBufferGeometry(); i.index = g.index; for (const [n, a] of Object.entries(g.attributes)) i.setAttribute(n, a);
  const a = new Float32Array(cap * 4), b = new Float32Array(cap * 4), aa = new T.InstancedBufferAttribute(a, 4), ab = new T.InstancedBufferAttribute(b, 4), mais: Record<string, T.InstancedBufferAttribute> = {};
  for (const x of [aa, ab]) x.setUsage(T.DynamicDrawUsage); i.setAttribute("iA", aa); i.setAttribute("iB", ab); for (const [n, t] of extras) i.setAttribute(n, (mais[n] = new T.InstancedBufferAttribute(new Float32Array(cap * t), t)));
  i.instanceCount = 0; const mesh = new T.Mesh(i, mat); mesh.frustumCulled = false; mesh.visible = false; return { mesh, a, b, aa, ab, n: 0, cap, vidro: false, mais };
}
export function envia(l: Lote) {
  l.mesh.geometry.instanceCount = l.n; l.mesh.visible = l.n > 0; if (!l.n) return;
  for (const x of [l.aa, l.ab]) { x.clearUpdateRanges(); x.addUpdateRange(0, l.n * 4); x.needsUpdate = true; }
}

export class Mundo {
  readonly gl: T.WebGLRenderer; readonly cena = new T.Scene(); readonly camera = new T.PerspectiveCamera(62, 1, 0.08, 6000); readonly piso: Piso; readonly terreno: (x: number, z: number) => number;
  private nevoa = 0.0008; nivel: Nivel; hora = 15.6; chuva = 0; medida = { fps: 0, p95: 0, pior: 0, triangulos: 0, desenhos: 0, escala: 1, quadras: 0 };
  /** objetos que se mexem: entram na sombra de perto e são atualizados fora daqui */
  readonly vivos: { mesh: T.Mesh; mat: T.Material; fundo: T.Material | null }[] = [];
  /** avisa quando o piso de uma quadra entra na memória */
  aoReceber: (k: number) => void = () => {};
  private cel: (Celula | null)[] = []; private kit!: Uint8Array; private nomes: string[]; private lotes = new Map<number, Lote | "vem">(); private inst!: Float32Array; private instB!: Uint8Array; private plantasPorQ: Float32Array[] = [];
  private mats!: Record<"cel" | "inst" | "vidro" | "celF" | "instF" | "planta" | "plantaF", T.RawShaderMaterial>; private verde: { rica: Lote[]; longe: Lote; moita: Lote } | null = null; private horiz: [Lote, Lote][] = []; private setores = new Map<string, { x: number; z: number; v: number[] }>(); private fundo: T.Mesh | null = null; private domo!: T.Mesh; private uInv!: T.Matrix4;
  private solA = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1); private solB = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1); private rtA!: T.WebGLRenderTarget; private rtB!: T.WebGLRenderTarget; private marcaB = { x: 1e9, z: 0, t: 0, sujo: true }; private marcaA = { x: 1e9, z: 0 };
  private cubo = new T.BoxGeometry(1, 1, 1); private transp = new T.MeshBasicMaterial({ colorWrite: false, depthWrite: false, side: T.DoubleSide });
  private lista = { x: 1e9, y: 0, z: 0, g: 0, sujo: true }; private frustum = new T.Frustum(); private m4 = new T.Matrix4(); private quadro = 0; private tempos: number[] = []; private escala = 1; private estavel = 0; private trancos = 0; private teto = 9; private ultimaTroca = 0; private carregando = 0; private limpa: (() => void)[] = [];

  constructor(readonly I: Indice, tela: HTMLElement, nivel: Nivel, readonly economia = false) {
    this.nivel = nivel; this.terreno = relevo(I); this.piso = new Piso(I, this.terreno); this.nomes = Object.keys(I.kit);
    this.gl = new T.WebGLRenderer({ antialias: !economia, powerPreference: "high-performance", stencil: false }); this.gl.outputColorSpace = T.LinearSRGBColorSpace; this.gl.info.autoReset = false; this.gl.sortObjects = true; this.gl.domElement.style.cssText = "width:100%;height:100%;display:block;touch-action:none";
    tela.append(this.gl.domElement); const ro = new ResizeObserver(() => this.tamanho()); ro.observe(tela); this.limpa.push(() => ro.disconnect()); this.escala = Math.min(devicePixelRatio, this.qualidade.pixels[1]);
  }
  private tamanho() { const p = this.gl.domElement.parentElement; if (!p?.clientWidth) return; this.gl.setPixelRatio(this.escala); this.gl.setSize(p.clientWidth, p.clientHeight, false); this.camera.aspect = p.clientWidth / p.clientHeight; this.camera.updateProjectionMatrix(); this.medida.escala = this.escala; }

  async carrega(x: number, z: number, avisa: (parte: number) => void) {
    const I = this.I, conta = [0, 5], passo = <V,>(p: Promise<V>) => p.then((v) => { avisa(++conta[0] / conta[1]); return v; });
    const [longe, kit, mundo, hz] = await Promise.all([passo(abre("longe.bin")), passo(abre("kit.bin")), passo(abre("mundo.bin")), passo(abre("horizonte.bin")), passo(texturas(this.gl, this.nivel))]); this.kit = kit;
    const corta = (n: keyof Indice["mundo"]) => mundo.slice(I.mundo[n][0], I.mundo[n][0] + I.mundo[n][1]); this.inst = new Float32Array(corta("inst").buffer); this.instB = corta("instB"); this.refazMateriais();
    const [ox, oz] = I.origem, L = I.lado, P = new Float32Array(corta("plantas").buffer), porQ: number[][] = I.quadras.map(() => []);
    this.cel = I.quadras.map((q, k) => { if (!q) return null; const a = ox + (k % I.nx) * L, b = oz + Math.floor(k / I.nx) * L, y = this.terreno(a + L / 2, b + L / 2); return { q, k, caixa: new T.Box3(new T.Vector3(a - 14, y - 22, b - 14), new T.Vector3(a + L + 14, y + 46, b + L + 14)), meio: new T.Vector3(a + L / 2, y, b + L / 2), pedindo: {}, nivel: 2, d: 0, vista: true, some: false, teste: null }; });
    for (let i = 0; i < P.length; i += 5) { const k = this.piso.quadra(P[i], P[i + 2]); porQ[k]?.push(P[i], P[i + 1], P[i + 2], P[i + 3], P[i + 4]); } this.plantasPorQ = porQ.map((v) => Float32Array.from(v));
    // bairro inteiro no nível distante: aparece de uma vez e nunca sai da memória
    await Promise.all(this.cel.map(async (c) => { if (!c?.q.l) return; const g = await geometria(longe, c.q.l); c.l = this.malha(g, c.q.l); this.caixa(c, g.boundingBox!); }));
    this.lampadas(new Float32Array(corta("postes").buffer)); this.chao(); await this.horizonte(hz, new Float32Array(corta("casas").buffer)); this.floresta();
    this.camera.position.set(x, this.terreno(x, z) + 2, z); await this.garante(x, z);
  }
  private malha(g: T.BufferGeometry, b: Bloco) { const m = new T.Mesh(g, this.mats.cel); poe(m, b); m.visible = false; this.cena.add(m); return m; }
  private refazMateriais() {
    const q = this.qualidade; this.mats = { cel: superficie(q), inst: superficie(q, { inst: true }), vidro: superficie(q, { inst: true, transp: true }), celF: superficie(q, { profundo: true }), instF: superficie(q, { inst: true, profundo: true }), planta: planta(q), plantaF: planta(q, true) };
    this.domo = ceu(q); this.uInv = (this.domo.material as T.RawShaderMaterial).uniforms.uInv.value; this.cena.add(this.domo);
    const alvo = (n: number) => { const rt = new T.WebGLRenderTarget(n, n, { depthBuffer: true, stencilBuffer: false, generateMipmaps: false }), d = new T.DepthTexture(n, n, T.UnsignedIntType); d.compareFunction = T.LessEqualCompare; d.minFilter = d.magFilter = T.LinearFilter; rt.depthTexture = d; return rt; };
    this.rtA = alvo(q.mapa); this.rtB = alvo(q.longe); U.uSomA.value = this.rtA.depthTexture; U.uSomB.value = this.rtB.depthTexture;
  }
  /** Luz dos postes e das vitrines gravada num mapa de chão: 847 postes acesos custam uma leitura de textura. */
  private lampadas(P: Float32Array) {
    const p = 2, [ox, oz] = this.I.origem, W = (this.I.nx * this.I.lado) / p, H = (this.I.nz * this.I.lado) / p, f = new Float32Array(W * H * 3), d = new Uint8Array(W * H * 4);
    const poe1 = (x: number, z: number, r: number, c: number[], k: number) => { const i0 = Math.floor((x - ox - r) / p), j0 = Math.floor((z - oz - r) / p), n = Math.ceil((2 * r) / p); for (let j = Math.max(0, j0); j < Math.min(H, j0 + n + 1); j++) for (let i = Math.max(0, i0); i < Math.min(W, i0 + n + 1); i++) { const e = ((ox + (i + 0.5) * p - x) ** 2 + (oz + (j + 0.5) * p - z) ** 2) / (r * r); if (e >= 1) continue; const v = k * (1 - e) ** 2 / (1 + e * 3), o = (j * W + i) * 3; f[o] += c[0] * v; f[o + 1] += c[1] * v; f[o + 2] += c[2] * v; } };
    for (let i = 0; i < P.length; i += 4) { const a = (P[i + 3] * Math.PI) / 180; poe1(P[i] + Math.cos(a) * 2.3, -(P[i + 1] + Math.sin(a) * 2.3), 19, [1, 0.8, 0.55], 0.62); } for (const l of this.I.locais) poe1(l[4], -l[5], 7, [0.9, 0.85, 0.75], 0.22);
    for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) { const o = j * W + i; for (let k = 0; k < 3; k++) d[o * 4 + k] = Math.min(255, Math.sqrt(f[o * 3 + k]) * 255); d[o * 4 + 3] = Math.max(0, Math.min(255, ((this.terreno(ox + (i + 0.5) * p, oz + (j + 0.5) * p) + 25) / 80) * 255)); }
    const t = new T.DataTexture(d, W, H); t.minFilter = t.magFilter = T.LinearFilter; t.needsUpdate = true; U.uLampada.value = t; U.uArea.value.set(ox, oz, W * p, H * p);
  }
  /** Colinas em volta e um forro sob as quadras, para nenhuma fresta mostrar o vazio. */
  private chao() {
    const [x0, y0, x1, y1] = this.I.area, N = 96, ext = 2600, cx = (x0 + x1) / 2, cz = -(y0 + y1) / 2, V = new Uint16Array((N + 1) ** 2 * 8), e = (ext * 2 + 2100) / 65535, ax = cx - (e * 65535) / 2, az = cz - (e * 65535) / 2, ay = -80, I: number[] = [], h: number[] = [];
    for (let j = 0; j <= N; j++) for (let i = 0; i <= N; i++) { const x = ax + (i / N) * e * 65535, z = az + (j / N) * e * 65535; h.push(this.alturaFora(x, z)); }
    const grama = 15; for (let j = 0; j <= N; j++) for (let i = 0; i <= N; i++) { const o = j * (N + 1) + i, y = h[o], q = o * 8; V[q] = Math.round((i / N) * 65535); V[q + 1] = Math.round((y - ay) / e); V[q + 2] = Math.round((j / N) * 65535); V[q + 4] = 127 | (127 << 8); V[q + 5] = 235 | (grama << 8); V[q + 6] = 178 | (188 << 8); V[q + 7] = 150 | (255 << 8); if (i && j) I.push(o - N - 2, o - 1, o, o - N - 2, o, o - N - 1); }
    const g = new T.BufferGeometry(), b = new T.InterleavedBuffer(V, 8); for (const [n, o] of [["pa", 0], ["pb", 4]] as const) { const a = new T.InterleavedBufferAttribute(b, 4, o); (a as unknown as { gpuType: number }).gpuType = T.IntType; g.setAttribute(n, a); } g.setIndex(I);
    this.fundo = this.malha(g, [0, 0, ax, ay, az, e, 0, 0, 0]); this.fundo.visible = true;
  }
  private alturaFora(x: number, z: number) {
    const [a0, a1, a2, a3] = this.I.area, y = -z, f = Math.hypot(Math.max(a0 - x, 0, x - a2), Math.max(a1 - y, 0, y - a3)), b = this.terreno(Math.max(a0, Math.min(a2, x)), -Math.max(a1, Math.min(a3, y))), k = Math.max(0, Math.min(1, f / 900));
    return b * (1 - k) + k * (18 + 16 * Math.sin(x / 410 + 1) * Math.cos(y / 530) + 9 * Math.sin(x / 173 + y / 211)) - (f > 0 ? 0.3 : 3.2);
  }
  private async horizonte(d: Uint8Array, casas: Float32Array) {
    const s = (n: number) => { const v = Math.sin(n * 127.1) * 43758.5; return v - Math.floor(v); };
    for (const [j, h] of this.I.horizonte.entries()) {
      const torre = h.n.startsWith("Torre"), num = Number(h.n.split("_").at(-1)), L: number[] = [];
      if (torre) for (let i = 0; i < 26; i++) { const a = s(i + j * 31) * 6.283, r = 0.75 + s(i * 3 + j) * 0.8, x = -350 + Math.cos(a) * 1500 * r, y = 200 + Math.sin(a) * 1250 * r; L.push(x, y, s(i + 9) * 90, 0.8 + s(i + 5) * 0.3); }
      else for (let i = 0; i < casas.length; i += 4) if (casas[i + 2] === num) L.push(casas[i], casas[i + 1], casas[i + 3], 1);
      const novo = async (b: Bloco) => { const l = lote(await geometria(d, b), this.mats.inst, L.length / 4); poe(l.mesh, b); l.mesh.renderOrder = 3; this.cena.add(l.mesh); this.vivos.push({ mesh: l.mesh, mat: l.mesh.material, fundo: null }); return l; }, k = this.horiz.push([await novo(h.m), await novo(h.s)]) - 1;
      for (let i = 0; i < L.length; i += 4) { const x = L[i], z = -L[i + 1], q = `${Math.floor(x / 260)},${Math.floor(z / 260)}`; let S = this.setores.get(q); if (!S) this.setores.set(q, (S = { x: (Math.floor(x / 260) + 0.5) * 260, z: (Math.floor(z / 260) + 0.5) * 260, v: [] })); S.v.push(k, x, this.alturaFora(x, z), z, (L[i + 2] * Math.PI) / 180, L[i + 3]); }
    }
  }
  /** Casas de fora do bairro: só os setores à vista, com quatro paredes e telhado a partir de certa distância. */
  private longeVista(fx: number, fz: number, cos: number, tudo: boolean) {
    const c = this.camera.position, perto = this.nivel === 0 ? 160 : 420, some = this.economia ? 700 : [1700, 3200, 6000][this.nivel]; for (const [a, b] of this.horiz) a.n = b.n = 0;
    for (const S of this.setores.values()) { const dx = S.x - c.x, dz = S.z - c.z, D = Math.hypot(dx, dz); if (D > some || (!tudo && D > 200 && dx * fx + dz * fz < D * cos - 190)) continue; const v = S.v; for (let i = 0; i < v.length; i += 6) { const l = this.horiz[v[i]][D < perto ? 0 : 1], o = l.n++ * 4; l.a[o] = v[i + 1]; l.a[o + 1] = v[i + 2]; l.a[o + 2] = v[i + 3]; l.a[o + 3] = v[i + 4]; l.b[o] = v[i + 5]; l.b[o + 1] = 0.8; l.b[o + 2] = 16777215; l.b[o + 3] = 0; } }
    for (const [a, b] of this.horiz) { envia(a); envia(b); }
  }
  private floresta() {
    const m = this.mats.planta, f = (g: T.BufferGeometry, cap: number) => { const l = lote(g, m, cap); this.cena.add(l.mesh); return l; };
    this.verde = { rica: [3, 17, 41].map((s) => f(arvore(s, true), 260)), longe: f(arvore(29, false), 5200), moita: f(moita(), 1400) };
  }

  /** Espera o entorno de um ponto ficar pronto (abertura e salto para um local). */
  async garante(x: number, z: number) {
    const L = this.cel.filter((c): c is Celula => !!c && Math.abs(c.meio.x - x) < 82 && Math.abs(c.meio.z - z) < 82); await Promise.all(L.map((c) => this.pede(c, "p"))); this.lista.sujo = true;
  }
  private async pede(c: Celula, t: "p" | "m"): Promise<void> {
    if (c[t] || c.pedindo[t]) { while (c.pedindo[t]) await new Promise((r) => setTimeout(r, 30)); return; }
    const ab = (c.pedindo[t] = new AbortController()); this.carregando++;
    try {
      const d = await abre(`c/${c.k}${t}.bin`, ab.signal), g = await geometria(d, c.q[t]), f = t === "p" && c.q.f ? await geometria(d, c.q.f) : null; if (ab.signal.aborted) { g.dispose(); f?.dispose(); return; }
      c[t] = this.malha(g, c.q[t]); if (f) c.f = this.malha(f, c.q.f!); if (t === "p" && c.q.g) this.piso.recebe(c.k, new Uint8Array(await new Response(new Blob([d.subarray(c.q.g[0], c.q.g[0] + c.q.g[1]) as BlobPart]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer())); if (t === "p") this.aoReceber(c.k); this.lista.sujo = this.marcaB.sujo = true; this.marcaA.x = 1e9;
    } catch (e) { if (!ab.signal.aborted) console.warn("quadra", c.k, e); } finally { delete c.pedindo[t]; this.carregando--; }
  }
  private larga(c: Celula, t: "p" | "m") { c.pedindo[t]?.abort(); const f = (m?: T.Mesh) => { if (m) { this.cena.remove(m); m.geometry.dispose(); } }; f(c[t]); c[t] = undefined; if (t === "p") { f(c.f); c.f = undefined; this.piso.solta(c.k); } }

  // ---------------------------------------------------------------- o que está atrás dos prédios não é desenhado
  /** Caixa invisível da quadra: a placa responde se algum ponto dela apareceria, e a quadra inteira só entra na conta se aparecer. */
  private caixa(c: Celula, b: T.Box3) {
    const gl = this.gl.getContext() as WebGL2RenderingContext, q = gl.createQuery(); if (!q) return; const t = b.getSize(new T.Vector3()), m = new T.Mesh(this.cubo, this.transp), o = { caixa: m, q, espera: false, quando: -99, de: new T.Vector3(1e9, 0, 0) }, alto = Math.max(t.y, 11);
    m.position.set((b.min.x + b.max.x) / 2, b.min.y + alto / 2, (b.min.z + b.max.z) / 2); m.scale.set(t.x + 2, alto + 2, t.z + 2); m.updateMatrixWorld(); m.matrixAutoUpdate = m.matrixWorldAutoUpdate = false; m.frustumCulled = false; m.renderOrder = 4; m.visible = false;
    m.onBeforeRender = () => gl.beginQuery(gl.ANY_SAMPLES_PASSED_CONSERVATIVE, q); m.onAfterRender = () => { gl.endQuery(gl.ANY_SAMPLES_PASSED_CONSERVATIVE); o.espera = true; }; this.cena.add(m); c.teste = o;
  }
  private oclusao(pede: boolean) {
    const gl = this.gl.getContext() as WebGL2RenderingContext, c0 = this.camera.position, liga = c0.y - this.terreno(c0.x, c0.z) < 45;
    for (const c of this.cel) { const t = c?.teste; if (!c || !t) continue; if (!pede) { t.caixa.visible = false; continue; }
      if (t.espera && gl.getQueryParameter(t.q, gl.QUERY_RESULT_AVAILABLE)) { t.espera = false; c.some = !gl.getQueryParameter(t.q, gl.QUERY_RESULT); } if (!liga || c.d < 22 || (!c.vista && t.de.distanceToSquared(c0) > 9)) { c.some = false; continue; } if (!c.vista || t.espera || this.quadro - t.quando < (c.some ? 2 : 7)) continue; t.quando = this.quadro; t.de.copy(c0); t.caixa.visible = true; }
  }
  /** Escolhe o nível de cada quadra e o que entra ou sai da memória. */
  private quadras() {
    const q = this.qualidade, c0 = this.camera.position, pede: [Celula, "p" | "m", number][] = []; this.m4.multiplyMatrices(this.camera.projectionMatrix, this.camera.matrixWorldInverse); this.frustum.setFromProjectionMatrix(this.m4); let n = 0;
    for (const c of this.cel) {
      if (!c) continue; const dx = Math.max(0, Math.abs(c0.x - c.meio.x) - 50), dz = Math.max(0, Math.abs(c0.z - c.meio.z) - 50), dy = Math.max(0, c0.y - c.meio.y - 25); c.d = Math.hypot(dx, dz, dy);
      if (c.d < q.perto + 26) { if (!c.p && !c.pedindo.p) pede.push([c, "p", c.d]); } else if (c.d > q.perto + 75 && (c.p || c.pedindo.p)) this.larga(c, "p");
      if (c.d < q.medio) { if (!c.m && !c.pedindo.m) pede.push([c, "m", 60 + c.d]); } else if (c.d > q.medio * 1.25 + 60 && (c.m || c.pedindo.m)) this.larga(c, "m");
      const antes = c.nivel; c.nivel = c.p && c.d < q.perto + (antes === 0 ? 8 : 0) ? 0 : c.m && c.d < q.medio * (antes === 1 ? 1.06 : 1) ? 1 : c.p && !c.m && c.d < q.medio ? 0 : 2; if (antes !== c.nivel) this.lista.sujo = true; c.vista = this.frustum.intersectsBox(c.caixa); for (const o of [c.p, c.m, c.l]) if (o) o.renderOrder = -40 + Math.min(39, Math.floor(c.d / 40)); if (c.vista && !c.some && c.nivel < 2) n++;
    }
    this.medida.quadras = n; pede.sort((a, b) => a[2] - b[2]); for (const [c, t] of pede.slice(0, Math.max(0, 5 - this.carregando))) void this.pede(c, t);
  }
  private mostra(perto: boolean) { for (const c of this.cel) { if (!c) continue; const v = perto ? c.vista || c.d < 60 : c.vista && !c.some; if (c.p) c.p.visible = v && c.nivel === 0; if (c.f) c.f.visible = v && c.nivel === 0; if (c.m) c.m.visible = v && c.nivel === 1; if (c.l) c.l.visible = v && c.nivel === 2; } }

  private doKit(id: number, nivel: number): Lote | null {
    const ch = id * 3 + nivel, x = this.lotes.get(ch); if (x) return x === "vem" ? null : x; this.lotes.set(ch, "vem"); const n = this.nomes[id], b = this.I.kit[n].n[nivel], vidro = n.endsWith("_Transp");
    void geometria(this.kit, b).then((g) => { const l = lote(g, vidro ? this.mats.vidro : this.mats.inst, [260, 800, 1800][nivel]); l.vidro = vidro; poe(l.mesh, b); if (vidro) l.mesh.renderOrder = 8; this.cena.add(l.mesh); this.lotes.set(ch, l); this.lista.sujo = true; }); return null;
  }
  /** Peça do kit para objetos que se mexem (carros, rodas, bicicletas). */
  async peca(nome: string, nivel: number, cap: number): Promise<Lote> {
    const b = this.I.kit[nome].n[nivel], vidro = nome.endsWith("_Transp"), l = lote(await geometria(this.kit, b), vidro ? this.mats.vidro : this.mats.inst, cap); poe(l.mesh, b); if (vidro) l.mesh.renderOrder = 8; this.cena.add(l.mesh); this.vivos.push({ mesh: l.mesh, mat: l.mesh.material, fundo: vidro ? null : this.mats.instF }); return l;
  }
  get qualidade() { return this.economia ? ECONOMIA : NIVEIS[this.nivel]; }
  /** Instância da mobília que pode ser retirada do lugar (carro que alguém levou, bicicleta montada). */
  carroPerto(x: number, z: number, raio: number): { i: number; nome: string; x: number; y: number; z: number; giro: number; cor: number } | null {
    let m = raio, r = null as ReturnType<Mundo["carroPerto"]>; const A = this.inst, B = this.instB;
    for (const c of this.cel) { if (!c || Math.abs(c.meio.x - x) > 60 || Math.abs(c.meio.z - z) > 60) continue; for (let i = c.q.i[0]; i < c.q.i[1]; i++) { const o = i * 5, d = Math.hypot(A[o] - x, A[o + 2] - z); if (d >= m || !A[o + 4]) continue; const e = i * 8, n = this.nomes[B[e] | (B[e + 1] << 8)]; if (!n.startsWith("Carro_")) continue; m = d; r = { i, nome: n.slice(6), x: A[o], y: A[o + 1], z: A[o + 2], giro: A[o + 3], cor: B[e + 4] + B[e + 5] * 256 + B[e + 6] * 65536 }; } }
    return r;
  }
  bueiros() { const id = this.nomes.indexOf("BocaDeLobo"), L: [number, number][] = []; for (let i = 0; i < this.inst.length / 5; i++) if ((this.instB[i * 8] | (this.instB[i * 8 + 1] << 8)) === id) L.push([this.inst[i * 5], this.inst[i * 5 + 2]]); return L; }
  retira(i: number) { this.inst[i * 5 + 4] = 0; this.lista.sujo = true; }
  /** Refaz a lista de mobília e plantas à vista. Só roda quando a câmera anda ou gira o bastante. */
  private instancias() {
    const c0 = this.camera.position, d = this.camera.getWorldDirection(new T.Vector3()), g = Math.atan2(d.x, d.z), L = this.lista, dif = Math.abs(((g - L.g + 9.42478) % 6.28318) - 3.14159); if (!L.sujo && Math.hypot(c0.x - L.x, c0.y - L.y, c0.z - L.z) < 3.5 && dif < 0.16) return; Object.assign(L, { x: c0.x, y: c0.y, z: c0.z, g, sujo: false });
    for (const l of this.lotes.values()) if (l !== "vem") l.n = 0; const V = this.verde!; for (const l of [...V.rica, V.longe, V.moita]) l.n = 0;
    const q = this.qualidade, h = Math.atan(Math.tan((this.camera.fov * Math.PI) / 360) * this.camera.aspect) + 0.2, cos = Math.cos(Math.min(1.5, h)), fx = d.x / Math.hypot(d.x, d.z || 1e-6), fz = d.z / Math.hypot(d.x, d.z || 1e-6), ver = Math.abs(d.y) > 0.6, A = this.inst, B = this.instB;
    const ordem = this.cel.filter((c): c is Celula => !!c && (c.vista || c.d < 60)).sort((a, b) => a.d - b.d);
    for (const c of ordem) {
      if (c.nivel === 0) for (let i = c.q.i[0]; i < c.q.i[1]; i++) {
        const o = i * 5, e = i * 8, dx = A[o] - c0.x, dy = A[o + 1] - c0.y, dz = A[o + 2] - c0.z, D = Math.hypot(dx, dy, dz), id = B[e] | (B[e + 1] << 8), k = this.I.kit[this.nomes[id]]; if (!k || !A[o + 4]) continue; if (B[e + 2] && D > 24) continue;
        if (D > 30 && !ver && (dx * fx + dz * fz) < Math.hypot(dx, dz) * cos - k.r - 2) continue; if (D > 18 + (k.r + k.h) * 34 && PEQUENO.test(this.nomes[id])) continue;
        const nv = D < 7 + k.r * 4.5 ? 0 : D < 24 + k.r * 14 ? 1 : 2, l = this.doKit(id, this.nivel === 0 && nv === 0 ? 1 : nv); if (!l || l.n >= l.cap) continue; const w = l.n++ * 4; l.a[w] = A[o]; l.a[w + 1] = A[o + 1]; l.a[w + 2] = A[o + 2]; l.a[w + 3] = A[o + 3]; l.b[w] = A[o + 4]; l.b[w + 1] = B[e + 3] / 255; l.b[w + 2] = B[e + 4] + B[e + 5] * 256 + B[e + 6] * 65536; l.b[w + 3] = ((B[e + 7] - 128) * Math.PI) / 360;
      }
      const P = this.plantasPorQ[c.k]; for (let i = 0; i < P.length; i += 5) {
        const x = P[i], z = P[i + 2], e = P[i + 4], D = Math.hypot(x - c0.x, z - c0.z, P[i + 1] - c0.y); if (D > 40 && !ver && ((x - c0.x) * fx + (z - c0.z) * fz) < Math.hypot(x - c0.x, z - c0.z) * cos - 7) continue; const r = Math.abs(Math.sin(x * 12.9 + z * 78.2) * 43758.5) % 1;
        const baixa = e > 2.5; if (baixa && D > q.plantas * 0.9) continue; const l = baixa ? V.moita : D < q.plantas ? V.rica[Math.floor(r * 2.99)] : V.longe; if (l.n >= l.cap) continue; const w = l.n++ * 4, t = e === 4 ? P[i + 3] * 1.6 : e === 3 ? 0.9 + r * 0.8 : Math.max(2.2, P[i + 3]) * (0.94 + r * 0.12); l.a[w] = x; l.a[w + 1] = P[i + 1] - 0.05; l.a[w + 2] = z; l.a[w + 3] = r * 6.283; l.b[w] = t; l.b[w + 1] = 0.9; l.b[w + 2] = (r * 7) % 1; l.b[w + 3] = 1;
      }
    }
    this.longeVista(fx, fz, cos, ver); for (const l of this.lotes.values()) if (l !== "vem") envia(l); for (const l of [...V.rica, V.longe, V.moita]) envia(l); this.marcaA.x = 1e9;
  }

  // ---------------------------------------------------------------- sol e sombras
  aplicaHora(h: number) {
    this.hora = h; const lat = -0.4105, dec = -0.16, H = ((h - 12) * Math.PI) / 12, u = Math.sin(lat) * Math.sin(dec) + Math.cos(lat) * Math.cos(dec) * Math.cos(H), e = -Math.cos(dec) * Math.sin(H), n = Math.sin(dec) * Math.cos(lat) - Math.cos(dec) * Math.sin(lat) * Math.cos(H), dia = T.MathUtils.smoothstep(u, -0.10, 0.10), ouro = 1 - T.MathUtils.smoothstep(u, 0.04, 0.55), nub = this.chuva, sol = u > -0.03;
    U.uSol.value.set(e, sol ? Math.max(u, 0.035) : 0.75, -n).normalize(); if (!sol) U.uSol.value.set(-0.45, 0.8, 0.35).normalize();
    const c = new T.Color(1, 0.955, 0.88).lerp(new T.Color(1, 0.50, 0.20), ouro ** 1.6), f = T.MathUtils.smoothstep(u, -0.03, 0.22); U.uSolCor.value.copy(sol ? c.multiplyScalar(3.15 * f * (1 - nub * 0.86)) : new T.Color(0.045, 0.062, 0.10).multiplyScalar(1 - nub * 0.7));
    const cinza = new T.Color(0.42, 0.45, 0.48); U.uZenite.value.set(0.105, 0.245, 0.56).lerp(new T.Color(0.13, 0.19, 0.38), ouro).lerp(cinza, nub * 0.85).multiplyScalar(0.012 + dia); U.uHorizonte.value.set(0.60, 0.72, 0.85).lerp(new T.Color(0.98, 0.60, 0.33), ouro * 0.85).lerp(cinza, nub * 0.8).multiplyScalar(0.018 + dia * 0.95); U.uHorizonte.value.add(new T.Color(0.075, 0.052, 0.034).multiplyScalar(1 - dia));
    U.uAmbCeu.value.set(0.50, 0.63, 0.86).lerp(new T.Color(0.56, 0.52, 0.60), ouro).lerp(new T.Color(0.60, 0.63, 0.66), nub).multiplyScalar(0.115 + dia * (1.35 - ouro * 0.52)); U.uAmbChao.value.set(0.46, 0.41, 0.35).lerp(new T.Color(0.46, 0.34, 0.26), ouro).lerp(new T.Color(0.34, 0.35, 0.36), nub).multiplyScalar(0.085 + dia * (1.24 - ouro * 0.40));
    U.uNoite.value = 1 - T.MathUtils.smoothstep(u, -0.06, 0.12); U.uExpo.value = 0.70 + 0.62 * U.uNoite.value + 0.34 * ouro * dia + nub * 0.14 * dia; U.uNuvem.value = Math.max(0.34, nub); U.uMolhado.value = Math.min(1, nub * 1.4); this.nevoa = 0.00078 + nub * 0.0021; this.marcaB.sujo = true; this.marcaA.x = 1e9;
  }
  aplicaChuva(v: number) { this.chuva = v; this.aplicaHora(this.hora); }
  private poeSol(cam: T.OrthographicCamera, x: number, y: number, z: number, meio: number, n: number, M: T.Matrix4) {
    const s = U.uSol.value; cam.left = cam.bottom = -meio; cam.right = cam.top = meio; cam.near = 1; cam.far = meio * 2 + 420; cam.updateProjectionMatrix(); cam.up.set(0, 1, 0); if (Math.abs(s.y) > 0.98) cam.up.set(1, 0, 0);
    cam.position.set(x, y, z).addScaledVector(s, meio + 210); cam.lookAt(x, y, z); cam.updateMatrixWorld(); const p = (2 * meio) / n, e = cam.matrixWorldInverse.elements, dx = e[12] - Math.round(e[12] / p) * p, dy = e[13] - Math.round(e[13] / p) * p, w = cam.matrixWorld.elements;
    cam.position.x += w[0] * dx + w[4] * dy; cam.position.y += w[1] * dx + w[5] * dy; cam.position.z += w[2] * dx + w[6] * dy; cam.updateMatrixWorld();   // passos inteiros de ponto: a borda da sombra não treme ao andar
    M.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse);
  }
  private sombras(foco: T.Vector3) {
    const q = this.qualidade, t = performance.now(), B = this.marcaB, A = this.marcaA, gl = this.gl; if (q.sombras === 0) { U.uSombra.value.x = U.uSombra.value.y = 0; return; } if (this.camera.position.y - foco.y > 320) U.uSombra.value.x = 0; else U.uSombra.value.x = 1; const troca: [T.Mesh, T.Material | T.Material[]][] = [], oculta: T.Object3D[] = [];
    const fora = (o: T.Object3D) => { if (o.visible) { o.visible = false; oculta.push(o); } }, fim = () => { for (const [m, x] of troca) m.material = x; for (const o of oculta) o.visible = true; troca.length = oculta.length = 0; }, com = (m: T.Mesh, x: T.Material) => { troca.push([m, m.material]); m.material = x; };
    if (Math.hypot(foco.x - B.x, foco.z - B.z) > 70 || (B.sujo && t - B.t > 700)) {
      Object.assign(B, { x: Math.round(foco.x / 20) * 20, z: Math.round(foco.z / 20) * 20, t, sujo: false }); this.poeSol(this.solB, B.x, this.terreno(B.x, B.z), B.z, 330, q.longe, U.uMatB.value); U.uSombra.value.y = 1; const vis: [T.Mesh, boolean][] = [];
      for (const c of this.cel) { if (!c) continue; const p = Math.abs(c.meio.x - B.x) < 420 && Math.abs(c.meio.z - B.z) < 420, u = c.m ?? c.l; for (const m of [c.p, c.f, c.m, c.l]) if (m) { vis.push([m, m.visible]); m.visible = p && m === u; com(m, this.mats.celF); } }
      for (const l of this.lotes.values()) if (l !== "vem") fora(l.mesh); for (const v of this.vivos) fora(v.mesh); fora(this.domo); if (this.fundo) fora(this.fundo); for (const l of [...this.verde!.rica, this.verde!.moita, this.verde!.longe]) com(l.mesh, this.mats.plantaF);
      gl.setRenderTarget(this.rtB); gl.clear(); gl.render(this.cena, this.solB); fim(); for (const [m, v] of vis) m.visible = v;
    }
    const anda = Math.hypot(foco.x - A.x, foco.z - A.z) > 2.5, vez = q.cadaSombra > 0 && this.quadro % q.cadaSombra === 0; if (U.uSombra.value.x && (anda || vez)) {
      const passo = 2; if (anda) { A.x = Math.round(foco.x / passo) * passo; A.z = Math.round(foco.z / passo) * passo; } this.poeSol(this.solA, A.x, Math.round(foco.y), A.z, 44, q.mapa, U.uMatA.value);
      for (const c of this.cel) { if (!c) continue; const p = Math.abs(c.meio.x - A.x) < 125 && Math.abs(c.meio.z - A.z) < 125; for (const m of [c.p, c.f, c.m, c.l]) if (m) { if (!p) fora(m); com(m, this.mats.celF); } }
      for (const [ch, l] of this.lotes) if (l !== "vem") { if (l.vidro || ch % 3 === 2) fora(l.mesh); else com(l.mesh, this.mats.instF); } for (const v of this.vivos) { if (!v.fundo || q.cadaSombra === 0) fora(v.mesh); else com(v.mesh, v.fundo); } fora(this.domo); if (this.fundo) fora(this.fundo); fora(this.verde!.longe.mesh); for (const l of [...this.verde!.rica, this.verde!.moita]) com(l.mesh, this.mats.plantaF);
      gl.setRenderTarget(this.rtA); gl.clear(); gl.render(this.cena, this.solA); fim();
    }
    gl.setRenderTarget(null);
  }

  /** Um quadro. `foco` é o ponto que interessa: o personagem na rua, o alvo na vista aérea. */
  desenha(foco: T.Vector3, dt: number) {
    this.quadro++; U.uTempo.value = (U.uTempo.value + dt) % 3600; this.camera.updateMatrixWorld(); U.uOlho.value.copy(this.camera.position); this.gl.info.reset(); U.uNevoa.value = this.nevoa / (1 + Math.max(0, this.camera.position.y - foco.y - 20) * 0.0042);   // do alto o ar é o mesmo, mas a cidade precisa continuar legível
    this.quadras(); this.instancias(); this.mostra(true); this.sombras(foco); this.oclusao(true); this.mostra(false); this.uInv.multiplyMatrices(this.camera.projectionMatrix, this.camera.matrixWorldInverse).invert(); this.gl.render(this.cena, this.camera); this.oclusao(false); this.medida.triangulos = this.gl.info.render.triangles; this.medida.desenhos = this.gl.info.render.calls;
  }
  /** Guarda o ritmo real e ajusta a resolução: nitidez sobra, sobe; quadro atrasa, desce. Nunca abaixo do mínimo do nível. */
  ritmo(ms: number) {
    const t = this.tempos; t.push(ms); const soma = t.reduce((a, b) => a + b, 0); if (t.length < 60 && !(t.length > 5 && soma > 1500)) return; const n = t.length, s = [...t].sort((a, b) => a - b), med = s[n >> 1], p95 = s[Math.floor(n * 0.95)]; Object.assign(this.medida, { fps: Math.round((n * 1000) / soma), p95, pior: s[n - 1] }); t.length = 0; if (this.carregando || document.hidden) return;
    const [min, max] = this.qualidade.pixels, topo = Math.min(max, devicePixelRatio, this.teto), agora = performance.now(); let e = this.escala;
    if (med > 19.5) { if (agora - this.ultimaTroca < 9000 && this.estavel < 0) this.teto = e * 0.93; e = Math.max(min, e * Math.max(0.72, Math.sqrt(16.4 / med))); this.estavel = this.trancos = 0; }
    // média boa, mas com trancos: abrir mão de um pouco de nitidez regulariza o ritmo
    else if (p95 > 24 && e > 0.84 * topo) { if (++this.trancos > 1) { e = Math.max(0.82 * topo, e * 0.93); this.estavel = this.trancos = 0; } }
    else if (++this.estavel > 5 && p95 < 18.5 && e < topo) { e = Math.min(topo, e * 1.08); this.estavel = -3; }
    if (Math.abs(e - this.escala) > 0.02) { this.escala = e; this.ultimaTroca = agora; this.tamanho(); }
  }
  fecha() {
    for (const f of this.limpa) f(); for (const c of this.cel) if (c) { c.pedindo.p?.abort(); c.pedindo.m?.abort(); } this.cena.traverse((o) => { if (o instanceof T.Mesh) o.geometry.dispose(); }); this.rtA?.dispose(); this.rtB?.dispose(); this.gl.dispose(); this.gl.forceContextLoss(); this.gl.domElement.remove();
  }
}
