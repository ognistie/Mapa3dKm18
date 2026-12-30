import * as T from "three";
import type { Mundo } from "./mundo";
import { abre } from "./pacote";
import { comLuz } from "./sombreador";

/**
 * Chuva que escorre pelo relevo do bairro, em casas de 2 m, calculada na placa de vídeo.
 * A ideia vem do exemplo "Rain and flooding" do OpenStreet3D: a água só vai para o vizinho mais baixo. Aqui a velocidade segue a fórmula de Manning, os prédios barram e as bocas de lobo engolem.
 * É ilustrativa: não há galeria, córrego, infiltração nem dado oficial de alagamento no cálculo.
 */
export const CHUVAS = [{ nome: "Sem chuva", mm: 0 }, { nome: "Fraca", mm: 8 }, { nome: "Forte", mm: 40 }, { nome: "Temporal", mm: 95 }] as const;
const VOLTA = "in vec3 position; void main() { gl_Position = vec4(position.xy, 0., 1.); }", CAB = "precision highp float; precision highp int;\n";
/** Segundos simulados por passo; com 2 ou 3 passos por quadro, um minuto de jogo vale cerca de uma hora de chuva. */
const PASSO = 0.4, POR_QUADRO = [2, 3, 3], PREDIO = 900;
/**
 * Vazão entre duas casas vizinhas, a mesma vista dos dois lados: por isso nenhuma gota some nem aparece.
 * Lâmina rasa sobre piso áspero (fórmula de Manning), limitada ao que a casa mais alta tem e ao que nivela as duas.
 */
export function vazao(ha: number, za: number, hb: number, zb: number, passo: number, malha: number) {
  const d = ha + za - hb - zb, f = Math.max(ha + za, hb + zb) - Math.max(za, zb); if (f <= 0 || d === 0) return 0;
  return Math.sign(d) * Math.min((Math.cbrt(f * f) * Math.sqrt(Math.abs(d) / malha) / 0.03) * f * (passo / malha), (d > 0 ? ha : hb) * 0.2, Math.abs(d) * 0.2);
}

export class Agua {
  mm = 0; bueiros = true; acumulado = 0; perto = { fundo: 0, x: 0, z: 0, aqui: 0 }; pronto = false; private pedindo = false; W = 0; H = 0; p = 2; a!: T.WebGLRenderTarget; private b!: T.WebGLRenderTarget; private quad!: T.Mesh; private cena = new T.Scene(); private cam = new T.Camera(); private conta!: T.RawShaderMaterial; private folha!: T.Mesh<T.BufferGeometry, T.RawShaderMaterial>; private pingos!: T.LineSegments<T.BufferGeometry, T.RawShaderMaterial>; private lendo = 0; private vazio = true; private solo!: T.DataTexture;
  /** a placa não calcula em ponto flutuante: chove, mas a água não escorre */
  semPlaca = false;
  constructor(private m: Mundo) {}
  private async prepara() {
    if (this.pronto || this.pedindo) return; this.pedindo = true; const [W, H, p] = this.m.I.agua, d = await abre("agua.bin"), q = new Int16Array(d.buffer, 0, W * H), predio = d.subarray(W * H * 2), g = new Float32Array(W * H * 4), r = new Uint8Array(W * H), gl = this.m.gl; Object.assign(this, { W, H, p });
    for (let j = 0; j < H; j++) { let s = 0; for (let i = 0; i < W; i++) { const o = j * W + i; s = i ? s + q[o] : q[o]; g[o * 4 + 1] = predio[o] ? PREDIO + 99 : s / 100; } } const [ox, oz] = this.m.I.origem; for (const [x, z] of this.m.bueiros()) { const i = Math.floor((x - ox) / p), j = Math.floor((z - oz) / p); if (i > 0 && j > 0 && i < W && j < H) r[j * W + i] = 255; }
    const solo = (this.solo = new T.DataTexture(g, W, H, T.RGBAFormat, T.FloatType)), ralo = new T.DataTexture(r, W, H, T.RedFormat, T.UnsignedByteType); ralo.unpackAlignment = 1; for (const t of [solo, ralo]) { t.minFilter = t.magFilter = T.NearestFilter; t.needsUpdate = true; } if (!gl.extensions.has("EXT_color_buffer_float")) { this.semPlaca = true; return; }
    const alvo = () => new T.WebGLRenderTarget(W, H, { type: T.FloatType, format: T.RGBAFormat, minFilter: T.NearestFilter, magFilter: T.NearestFilter, depthBuffer: false }); this.a = alvo(); this.b = alvo(); const geo = new T.BufferGeometry(); geo.setAttribute("position", new T.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3));
    this.conta = new T.RawShaderMaterial({ glslVersion: T.GLSL3, uniforms: { uAgua: { value: solo }, uRalo: { value: ralo }, uChuva: { value: 0 }, uBueiro: { value: 0 } }, depthTest: false, depthWrite: false, vertexShader: CAB + VOLTA, fragmentShader: CAB + `uniform highp sampler2D uAgua; uniform sampler2D uRalo; uniform float uChuva, uBueiro; out vec4 cor;
      float vaza(vec2 a, vec2 b) { float d = a.x + a.y - b.x - b.y, f = max(a.x + a.y, b.x + b.y) - max(a.y, b.y); if (f <= 0.) return 0.; return sign(d) * min(min(pow(f, 1.6667) * sqrt(abs(d) * ${(1 / p).toFixed(4)}) * ${(PASSO / p / 0.03).toFixed(4)}, (d > 0. ? a.x : b.x) * .2), abs(d) * .2); }
      void main() { ivec2 c = ivec2(gl_FragCoord.xy), t = textureSize(uAgua, 0); vec2 g = texelFetch(uAgua, c, 0).xy; if (g.y > ${PREDIO}. || c.x < 2 || c.y < 2 || c.x > t.x - 3 || c.y > t.y - 3) { cor = vec4(0., g.y, 0., 0.); return; }
        vec2 l = texelFetch(uAgua, c + ivec2(1, 0), 0).xy, o = texelFetch(uAgua, c - ivec2(1, 0), 0).xy, s = texelFetch(uAgua, c + ivec2(0, 1), 0).xy, n = texelFetch(uAgua, c - ivec2(0, 1), 0).xy; float fl = vaza(g, l), fo = vaza(g, o), fs = vaza(g, s), fn = vaza(g, n), telhado = step(${PREDIO}., l.y) + step(${PREDIO}., o.y) + step(${PREDIO}., s.y) + step(${PREDIO}., n.y);
        float h = g.x - fl - fo - fs - fn + uChuva * (1. + telhado * .45); if (uBueiro > .5) h -= min(h, texelFetch(uRalo, c, 0).r * ${(0.0085 * PASSO).toFixed(5)}); h = max(0., h - ${((6 / 3.6e6) * PASSO).toExponential(3)}); cor = vec4(h, g.y, vec2(fl - fo, fs - fn) / max(h, .02)); }` });
    this.quad = new T.Mesh(geo, this.conta); this.quad.frustumCulled = false; this.cena.add(this.quad);
    // folha d'água: malha de vértices sobre os centros das casas, que acompanha a câmera
    const N = this.m.nivel === 0 ? 130 : 220, I = new Uint32Array(N * N * 6); let k = 0; for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const o = j * (N + 1) + i; I.set([o, o + N + 1, o + 1, o + 1, o + N + 1, o + N + 2], k); k += 6; } const fg = new T.BufferGeometry(); fg.setIndex(new T.BufferAttribute(I, 1)); fg.setAttribute("position", new T.BufferAttribute(new Uint8Array((N + 1) ** 2), 1));
    fg.boundingSphere = new T.Sphere(); this.folha = new T.Mesh(fg, comLuz({ uAgua: { value: solo }, uCanto: { value: new T.Vector4() }, uOrigem: { value: new T.Vector3(ox, oz, p) } }, `uniform mat4 viewMatrix, projectionMatrix; uniform highp sampler2D uAgua; uniform vec4 uCanto; uniform vec3 uOrigem; in float position; out vec3 vW; out vec3 vA;
      void main() { int n = ${N + 1}; ivec2 v = ivec2(gl_VertexID % n, gl_VertexID / n), t = textureSize(uAgua, 0), c = clamp(ivec2(uCanto.xy) + v * int(uCanto.z), ivec2(1), t - 2); vec4 a = texelFetch(uAgua, c, 0); bool pr = a.g > ${PREDIO}.; float y = a.g + a.r - .02, h = a.r;
        if (pr || a.r < .02) { float m = -99., w = 0.; for (int j = -1; j < 2; j++) for (int i = -1; i < 2; i++) { vec2 e = texelFetch(uAgua, c + ivec2(i, j), 0).rg; if (e.g < ${PREDIO}. && e.r > .02) { m = max(m, e.g + e.r - .02); w = max(w, e.r); } } if (m > -90.) { y = pr ? m : min(m, a.g - .05 + a.r); h = max(a.r, w * .6); } else y = pr ? -60. : a.g - .6; }
        vA = vec3(h, a.ba); vW = vec3(uOrigem.x + (float(c.x) + .5) * uOrigem.z, y + position * 0., uOrigem.y + (float(c.y) + .5) * uOrigem.z); gl_Position = projectionMatrix * viewMatrix * vec4(vW, 1.); }`,
      `in vec3 vW, vA; out vec4 cor; void main() { float h = vA.x; if (h < .012) discard; vec3 V = normalize(uOlho - vW); vec2 f = clamp(vA.yz * .5, -1., 1.), p = vW.xz * .23; vec3 a = texture(uMacro, p - f * uTempo * .06 + uTempo * .012).rgb, b = texture(uMacro, p * 2.7 + uTempo * .021).rgb; vec2 r = fract(vW.xz * 1.7 + a.xy) - .5; float g = sin(length(r) * 34. - uTempo * 11.) * exp(-length(r) * 6.) * uMolhado * .35;
        vec3 N = normalize(vec3((a.r - .5) * .34 + (b.g - .5) * .16 + r.x * g, 1., (a.g - .5) * .34 + (b.r - .5) * .16 + r.y * g)), R = reflect(-V, N); float F = .03 + .97 * pow(1. - max(dot(N, V), 0.), 5.), s = sombra(vW, 1.), al = smoothstep(.012, .16, h); vec3 barro = mix(vec3(.30, .22, .13), vec3(.13, .10, .07), smoothstep(.1, .9, h));
        vec3 o = barro * (uSolCor * max(uSol.y, 0.) * s * .7 + uAmbCeu + noite(vW, N)) * .8 * (1. - F) + ceuCor(vec3(R.x, abs(R.y), R.z)) * F + uSolCor * pow(max(dot(R, uSol), 0.), 380.) * s * 3.; cor = vec4(tela(nevoa(o, vW)), al * mix(.72, .97, F)); }`));
    this.folha.material.transparent = true; this.folha.material.depthWrite = false; this.folha.material.side = T.DoubleSide; this.folha.frustumCulled = false; this.folha.renderOrder = 7; this.folha.visible = false; this.m.cena.add(this.folha); this.m.vivos.push({ mesh: this.folha, mat: this.folha.material, fundo: null });
    const np = [1800, 4200, 7000][this.m.nivel], pg = new T.BufferGeometry(); pg.setAttribute("position", new T.BufferAttribute(new Uint8Array(np * 2), 1));
    pg.boundingSphere = new T.Sphere(); this.pingos = new T.LineSegments(pg, comLuz({ uForca: { value: 0 } }, `uniform mat4 viewMatrix, projectionMatrix; uniform float uTempo, uForca; uniform vec3 uOlho; in float position; out float vA; float r(float n) { return fract(sin(n * 91.17) * 43758.5); }
      void main() { float i = float(gl_VertexID / 2), L = 22.; vec3 p = vec3(r(i), r(i + .37), r(i + .71)) * L; p.y -= uTempo * (11. + r(i + .9) * 4.); p.x += uTempo * 1.1; p = mod(p - uOlho, L) - L * .5 + uOlho; if (gl_VertexID % 2 == 1) p += vec3(-.026, .30, 0.); vA = step(r(i + .13), uForca) * (.14 + .20 * r(i)) * smoothstep(.8, 2.4, length(p - uOlho)) * smoothstep(11., 7., length(p - uOlho)) + position * 0.; gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.); }`,
      "in float vA; out vec4 cor; void main() { if (vA < .01) discard; cor = vec4(mix(uAmbCeu * .8 + .15, vec3(.75, .8, .9), .4), vA); }")); this.pingos.material.transparent = true; this.pingos.material.depthWrite = false; this.pingos.frustumCulled = false; this.pingos.renderOrder = 9; this.pingos.visible = false; this.m.cena.add(this.pingos); this.m.vivos.push({ mesh: this.pingos as unknown as T.Mesh, mat: this.pingos.material, fundo: null });
    this.pronto = true;
  }
  chove(mm: number, bueiros: boolean) { this.mm = mm; this.bueiros = bueiros; if (mm > 0) this.vazio = false; this.m.aplicaChuva(Math.min(1, mm / 60)); if (mm > 0) void this.prepara(); }
  seca() { this.mm = 0; this.acumulado = 0; this.vazio = true; this.m.aplicaChuva(0); if (this.pronto) { this.conta.uniforms.uAgua.value = this.solo; this.folha.visible = false; } this.perto = { fundo: 0, x: 0, z: 0, aqui: 0 }; }
  passo(dt: number, x: number, z: number, coberto: boolean) {
    if (!this.pronto || this.vazio) { if (this.pronto) this.pingos.visible = false; return; } const gl = this.m.gl, n = Math.max(1, Math.round(POR_QUADRO[this.m.nivel] * Math.min(2, dt * 60))), cai = (this.mm / 3.6e6) * PASSO, f = this.conta.uniforms; this.acumulado += cai * n * 1000; f.uChuva.value = cai; f.uBueiro.value = this.bueiros ? 1 : 0;
    for (let i = 0; i < n; i++) { gl.setRenderTarget(this.b); gl.render(this.cena, this.cam); [this.a, this.b] = [this.b, this.a]; f.uAgua.value = this.a.texture; } gl.setRenderTarget(null);
    const [ox, oz] = this.m.I.origem, c = this.m.camera.position, N = this.m.nivel === 0 ? 130 : 220, alto = Math.max(0, c.y - this.m.terreno(x, z)), e = alto > 260 ? 4 : alto > 90 ? 2 : 1, u = this.folha.material.uniforms; u.uAgua.value = this.a.texture; u.uCanto.value.set(Math.round((x - ox) / this.p / e - N / 2) * e, Math.round((z - oz) / this.p / e - N / 2) * e, e, 0); this.folha.visible = true;
    this.pingos.visible = this.mm > 0 && !coberto && alto < 120; this.pingos.material.uniforms.uForca.value = Math.min(1, 0.15 + this.mm / 90); const t = performance.now(); if (t - this.lendo > 900) { this.lendo = t; void this.le(x, z); }
  }
  private async le(x: number, z: number) {
    const L = 96, [ox, oz] = this.m.I.origem, i0 = Math.max(0, Math.min(this.W - L, Math.round((x - ox) / this.p) - L / 2)), j0 = Math.max(0, Math.min(this.H - L, Math.round((z - oz) / this.p) - L / 2)), b = new Float32Array(L * L * 4);
    try { await this.m.gl.readRenderTargetPixelsAsync(this.a, i0, j0, L, L, b); } catch { return; } let m = 0, k = 0; for (let i = 0; i < L * L; i++) { const v = b[i * 4]; if (v > m) { m = v; k = i; } } const aqui = (Math.floor((z - oz) / this.p) - j0) * L + Math.floor((x - ox) / this.p) - i0;
    this.perto = { fundo: m, x: ox + (i0 + (k % L) + 0.5) * this.p, z: oz + (j0 + Math.floor(k / L) + 0.5) * this.p, aqui: aqui >= 0 && aqui < L * L ? b[aqui * 4] : 0 };
  }
  get ativa() { return !this.vazio; }
  fecha() { if (!this.pronto) return; this.a.dispose(); this.b.dispose(); this.folha.geometry.dispose(); this.pingos.geometry.dispose(); }
}
