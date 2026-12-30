import * as T from "three";
import materiais from "./materiais.json";
import { BASE } from "./pacote";

export type Nivel = 0 | 1 | 2;
interface Def { n: string; t: keyof typeof materiais.tipos; c?: string; e?: number; b?: number; v?: number; r?: number; m?: number; cor?: number[]; dia?: number; noite?: number; ciclo?: number[]; queda?: boolean }
const LISTA = materiais.lista as Def[];
export const idMaterial = (n: string) => LISTA.findIndex((m) => m.n === n);

/** Valores comuns a todos os sombreadores: mudar aqui muda a cena inteira. */
export const U = {
  uTempo: { value: 0 }, uSol: { value: new T.Vector3(0.4, 0.8, 0.3) }, uSolCor: { value: new T.Color() }, uZenite: { value: new T.Color() }, uHorizonte: { value: new T.Color() }, uAmbCeu: { value: new T.Color() }, uAmbChao: { value: new T.Color() },
  uNoite: { value: 0 }, uExpo: { value: 1 }, uNevoa: { value: 0.0011 }, uMolhado: { value: 0 }, uNuvem: { value: 0.35 }, uOlho: { value: new T.Vector3() },
  uTexC: { value: null as T.Texture | null }, uTexN: { value: null as T.Texture | null }, uMacro: { value: null as T.Texture | null }, uMat: { value: null as T.Texture | null }, uLampada: { value: null as T.Texture | null }, uArea: { value: new T.Vector4() },
  uSomA: { value: null as T.Texture | null }, uSomB: { value: null as T.Texture | null }, uMatA: { value: new T.Matrix4() }, uMatB: { value: new T.Matrix4() }, uSombra: { value: new T.Vector2(0, 0) },
  uSala: { value: [new T.Vector4(0, 0, 0, 0), new T.Vector4(0, 0, 0, 0)] }, uSalaCor: { value: new T.Color(0, 0, 0) }, uSalaLuz: { value: Array.from({ length: 6 }, () => new T.Vector4(0, -99, 0, 0)) },
};
export type Comuns = typeof U;

const LUZ = /* glsl */ `
uniform float uTempo, uNoite, uExpo, uNevoa, uMolhado, uNuvem; uniform vec3 uSol, uSolCor, uZenite, uHorizonte, uAmbCeu, uAmbChao, uOlho, uSalaCor; uniform vec4 uArea, uSala[2], uSalaLuz[6]; uniform sampler2D uMacro, uLampada; uniform mat4 uMatA, uMatB; uniform vec2 uSombra; uniform highp sampler2DShadow uSomA, uSomB;
vec3 ceuCor(vec3 d) { float y = max(d.y, 0.), s = max(dot(d, uSol), 0.); vec3 c = mix(uHorizonte, uZenite, sqrt(y) * (1.08 - .08 * y)); float s2 = s * s, s6 = s2 * s2 * s2, s24 = s6 * s6; s24 *= s24; return c + uSolCor * (s6 * .035 + s24 * s24 * .10) * (1. - uNoite * .9); }
float sombra(vec3 w, float nl) {
#if SOMBRAS > 0
  vec3 q = w + uSol * .02; float r = 1., k = 1., m = 1.; vec4 a = uMatA * vec4(q, 1.); a.xyz = a.xyz * .5 + .5; vec2 f = abs(a.xy - .5);
  if (uSombra.x > .5 && a.z < 1.) { m = max(f.x, f.y);
    if (m < .49) {
  #if SOMBRAS > 1
    float t = 1. / float(textureSize(uSomA, 0).x);
    k = (texture(uSomA, a.xyz + vec3(-t, -t * .4, 0.)) + texture(uSomA, a.xyz + vec3(t * .4, -t, 0.)) + texture(uSomA, a.xyz + vec3(t, t * .4, 0.)) + texture(uSomA, a.xyz + vec3(-t * .4, t, 0.))) * .25;
  #else
    k = texture(uSomA, a.xyz);
  #endif
    } }
  if (m < .44) r = k; else { vec4 b = uMatB * vec4(q + uSol * .25, 1.); b.xyz = b.xyz * .5 + .5; f = abs(b.xy - .5); if (uSombra.y > .5 && max(f.x, f.y) < .495 && b.z < 1.) r = texture(uSomB, b.xyz); r = mix(k, r, smoothstep(.44, .49, m)); }
  return r;
#else
  return 1.;
#endif
}
vec3 noite(vec3 w, vec3 n) { if (uNoite < .02) return vec3(0.); vec4 l = texture(uLampada, (w.xz - uArea.xy) / uArea.zw); float h = w.y - (l.a * 80. - 25.), k = smoothstep(9., 3., h) * (.45 + .55 * max(n.y, 0.)); return l.rgb * l.rgb * k * uNoite * 2.4; }
vec3 sala(vec3 w, vec3 n, inout float ceu) {
  if (uSala[0].w < .5) return vec3(0.); vec2 d = w.xz - uSala[0].xz, e = vec2(d.x * uSala[1].x - d.y * uSala[1].y, d.x * uSala[1].y + d.y * uSala[1].x), h = uSala[1].zw + .12; if (abs(e.x) > h.x || abs(e.y) > h.y || w.y < uSala[0].y - .3 || w.y > uSala[0].y + uSala[0].w + .3) return vec3(0.);
  vec3 s = vec3(.42 + .10 * n.y); for (int i = 0; i < 6; i++) { if (uSalaLuz[i].w < .5) break; vec3 l = uSalaLuz[i].xyz - w; float q = dot(l, l); s += vec3(max(dot(n, l) / sqrt(q + .01), 0.) * 2.3 / (1.2 + q)); } ceu *= .5; return s * uSalaCor;
}
vec3 nevoa(vec3 c, vec3 w) { vec3 v = w - uOlho; float d = length(v), f = 1. - exp(-pow(d * uNevoa, 1.25) * exp(-max(min(uOlho.y, w.y) - 10., 0.) * .006)); return mix(c, ceuCor(vec3(v.x / d, max(v.y / d, .02), v.z / d)), clamp(f, 0., .96)); }
vec3 tela(vec3 c) { c *= uExpo; c = (c * (2.51 * c + .03)) / (c * (2.43 * c + .59) + .14); c = mix(vec3(dot(c, vec3(.3, .59, .11))), c, 1.07); c = pow(clamp(c, 0., 1.), vec3(1. / 2.2)); return c + (fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))) - .5) / 255.; }
`;
const CAB = `precision highp float; precision highp int; precision highp sampler2DArray; precision highp sampler2DShadow;\n`;

// O custo do quadro está nos vértices: aqui só passa o que cada um tem de próprio; o material é lido por ponto da tela.
const VERT = /* glsl */ `
uniform mat4 modelMatrix, viewMatrix, projectionMatrix; in uvec4 pa, pb;
#ifdef INST
in vec4 iA, iB;
#endif
#ifndef PROFUNDO
out vec3 vW; out vec3 vN; out vec4 vCor; out float vSuja; flat out int vMat;
#ifdef INST
out vec3 vL, vNL; flat out vec3 vGiro;
#endif
#endif
vec3 oct(uint h) { vec2 f = vec2(float(h & 255u), float(h >> 8)) / 127. - 1.; vec3 n = vec3(f.x, 1. - abs(f.x) - abs(f.y), f.y); float t = max(-n.y, 0.); n.x += n.x >= 0. ? -t : t; n.z += n.z >= 0. ? -t : t; return n; }
void main() {
  vec3 w = (modelMatrix * vec4(vec3(pa.xyz), 1.)).xyz;
#ifdef INST
  vec3 p = w; float cy = cos(iA.w), sy = sin(iA.w), cp = cos(iB.w), sp = sin(iB.w); p *= iB.x; vec3 q = vec3(p.x * cp - p.y * sp, p.x * sp + p.y * cp, p.z); w = vec3(q.x * cy + q.z * sy, q.y, -q.x * sy + q.z * cy) + iA.xyz;
#endif
  gl_Position = projectionMatrix * (viewMatrix * vec4(w, 1.));
#ifndef PROFUNDO
  vec3 n = oct(pb.x); vMat = int(pb.y >> 8); vCor = vec4(float(pb.z & 255u), float(pb.z >> 8), float(pb.w & 255u), float(pb.y & 255u)) / 255.; vCor.rgb *= vCor.rgb; vSuja = float(pb.w >> 8) / 255.; vW = w;
#ifdef INST
  vL = p; vNL = n; vGiro = vec3(cy, sy, fract(dot(iA.xz, vec2(.137, .371)))); vec3 k = vec3(mod(iB.z, 256.), mod(floor(iB.z / 256.), 256.), floor(iB.z / 65536.)) / 255.; vCor *= vec4(k * k, iB.y); n = vec3(n.x * cp - n.y * sp, n.x * sp + n.y * cp, n.z); n = vec3(n.x * cy + n.z * sy, n.y, -n.x * sy + n.z * cy);
#endif
  vN = n;
#endif
}`;

const FRAG = /* glsl */ `
uniform highp sampler2DArray uTexC, uTexN;
uniform highp sampler2D uMat; in vec3 vW; in vec3 vN; in vec4 vCor; in float vSuja; flat in int vMat; out vec4 cor; vec2 vUV; float vSorte;
#ifdef INST
in vec3 vL, vNL; flat in vec3 vGiro;
#endif
vec3 dentro(vec3 V, vec3 N, vec3 T3, out float aceso) {                 // sala por tras do vidro, calculada por paralaxe: da profundidade sem criar geometria
  vec3 B = cross(N, T3); float id = fract(sin(dot(floor(vec3(vW.xz / 3.1, vW.y / 2.85)), vec3(12.98, 78.23, 37.7)) + vSorte * 91.7) * 43758.5), id2 = fract(id * 37.13), id3 = fract(id * 113.7);
  vec3 d = vec3(-dot(V, T3), -dot(V, B), max(dot(V, N), .02)), S = vec3(3., 2.7, 2.2 + id * 2.5), p = vec3(fract(vUV.x / S.x + id2) * S.x, fract(-vUV.y / S.y) * S.y, 0.);
  vec3 t = vec3(((d.x > 0. ? S.x : 0.) - p.x) / (abs(d.x) < 1e-4 ? 1e-4 : d.x), ((d.y > 0. ? S.y : 0.) - p.y) / (abs(d.y) < 1e-4 ? 1e-4 : d.y), S.z / d.z); float m = min(t.x, min(t.y, t.z)), f = clamp(d.z * m / S.z, 0., 1.); vec3 h = p + d * m;
  vec3 c = mix(vec3(.55, .5, .43), vec3(.42, .5, .53), id3); if (m == t.y) c = d.y > 0. ? vec3(.62, .61, .58) : vec3(.25, .17, .11); if (m == t.z) c = mix(c * .85, mix(vec3(.2, .12, .07), vec3(.3, .32, .34), id2), step(h.y, 1.1 + id2 * .9) * step(fract(h.x * .7 + id), .62));
  float cort = step(id3, .45) * step(abs(fract(vUV.x * .66 + id) - .5), .3); vec3 pano = mix(vec3(.7, .67, .6), vec3(.5, .55, .58), id2) * (.8 + .2 * sin(vUV.x * 70.)); aceso = step(.52, fract(id * 7.77));
  vec3 luz = mix(vec3(1., .62, .28), vec3(.85, .92, 1.), step(.7, id2)), dia = mix(c * mix(.42, .05, sqrt(f)), pano * .34, cort), no = mix(c * (1.2 - f * .7), pano * .8, cort) * luz * aceso * .55; return mix(dia * (uAmbCeu * .9 + uSolCor * .03), no, uNoite);
}
void main() {
  vec4 ma = texelFetch(uMat, ivec2(0, vMat), 0), vP = texelFetch(uMat, ivec2(1, vMat), 0), mc = texelFetch(uMat, ivec2(2, vMat), 0); int tipo = int(ma.x + .5); vec3 N = normalize(vN), G = N, V = normalize(uOlho - vW), c = vCor.rgb * mc.rgb * ma.w; float ceu = vCor.a, r = vP.y, me = vP.z;
#ifdef INST
  vSorte = vGiro.z;
#else
  vSorte = 0.;
#endif
  if (tipo == 3) { vec4 md = texelFetch(uMat, ivec2(3, vMat), 0); float t = fract(uTempo / 60. + vSorte), on = step(md.y, t) * step(t, md.z); vec3 vEmi = vCor.rgb * mc.rgb * mix(mc.w, md.x, uNoite) * mix(.03, 1., on); float e = max(max(vEmi.r, vEmi.g), vEmi.b); cor = vec4(tela(nevoa(vEmi / max(uExpo, .2) * 1.3 + c * uAmbCeu * .3 * ceu, vW)), 1.); return; }
  vec3 vT;
#ifdef INST
  { vec3 g = normalize(vNL); bool plano = abs(g.y) > (vP.w > .5 ? .9995 : .9); vec3 t = plano ? vec3(1., 0., 0.) : normalize(vec3(g.z, 0., -g.x)); vUV = vec2(dot(vL, t), -dot(vL, plano ? vec3(0., 0., -1.) : cross(g, t))); vT = vec3(t.x * vGiro.x + t.z * vGiro.y, t.y, -t.x * vGiro.y + t.z * vGiro.x); }
#else
  { bool plano = abs(G.y) > (vP.w > .5 ? .9995 : .9); vT = plano ? vec3(1., 0., 0.) : normalize(vec3(G.z, 0., -G.x)); vUV = vec2(dot(vW, vT), -dot(vW, plano ? vec3(0., 0., -1.) : cross(G, vT))); }
#endif
  vec3 M = texture(uMacro, vec2(vW.x + vW.y * .37, vW.z + vW.y * .71) / 19.).rgb;
  if (tipo == 0) {
    vec3 q = vec3(vUV / ma.z, ma.y); vec3 x = texture(uTexC, q).rgb; c *= x * (1. - vP.x + 2. * vP.x * M.r);
    float d = clamp((1. - vSuja) * (.75 + .35 * M.b + .2 * M.g), 0., 1.); c = mix(c, c * vec3(.6, .56, .51), d);
#ifdef DETALHE
    vec3 k = texture(uTexN, q).rgb; vec2 e = k.xy * 2. - 1.; vec3 Bi = cross(G, vT); N = normalize(G + (vT * e.x + Bi * e.y) * .9); r = mix(k.z, .93, d * .6);
#else
    r = .85;
#endif
  }
  if (tipo == 4) { r = .3; }
  float mol = uMolhado * smoothstep(.35, .8, ceu) * clamp(G.y + .25, 0., 1.), poca = 0.; if (mol > .01) { poca = smoothstep(.60, .74, M.r + (M.b - .5) * .25) * smoothstep(.96, .995, G.y); c *= mix(1., .52, mol); r = mix(r, mix(r * .5, .05, poca), mol); N = normalize(mix(N, G, mol * poca)); }
  float nl = dot(N, uSol), s = nl > 0. && dot(G, uSol) > 0. ? sombra(vW + G * .035, nl) : 0.; s *= smoothstep(0., .22, ceu + .06); vec3 sl = sala(vW, N, ceu);
  float oc = mix(ceu, sqrt(ceu), .75 * smoothstep(.06, .3, ceu)); vec3 amb = (mix(uAmbChao, uAmbCeu, N.y * .5 + .5) + uAmbChao * (.12 + .42 * max(dot(N, -normalize(vec3(uSol.x, .001, uSol.z))), 0.))) * oc, luz = uSolCor * max(nl, 0.) * s + amb + noite(vW, N) + sl, o;
  vec3 R = reflect(-V, N); float nv = max(dot(N, V), 0.), F = mix(.04, .5, me); F += (1. - F) * pow(1. - nv, 5.) * (1. - r * .8);
  if (tipo == 2) { float ac; o = dentro(V, G, vT, ac) ; vec3 rc = ceuCor(vec3(R.x, abs(R.y), R.z)); float pr = smoothstep(.02, .26, R.y + (M.r - .5) * .16); rc = mix(uAmbChao * .55 + noite(vW, N) * .1, rc, pr) * smoothstep(.0, .6, ceu); o += rc * (.09 + .91 * pow(1. - nv, 4.)) * .9 + uSolCor * pow(max(dot(R, uSol), 0.), 700.) * s * 6.; }
  else {
    o = c * (1. - me * .6) * luz;
#ifdef DETALHE
    if (r < .62) { float g = 1. - r, h = max(dot(N, normalize(V + uSol)), 0.), a2 = max(r * r * r * r, .0004), dd = h * h * (a2 - 1.) + 1.; vec3 fc = mix(vec3(1.), c * 1.6, me); o += fc * uSolCor * max(nl, 0.) * s * min(a2 / (3.14 * dd * dd), 60.) * F * .8; float pr = smoothstep(-.06, .2 + r * .5, R.y); o += fc * mix(uAmbChao * .5, ceuCor(vec3(R.x, abs(R.y), R.z)), pr) * F * g * g * ceu * 1.6; }
#else
    if (tipo == 4 || poca * mol > .3) o += mix(uAmbChao * .5, ceuCor(vec3(R.x, abs(R.y), R.z)), smoothstep(-.06, .3, R.y)) * F * ceu;
#endif
  }
  // piso molhado à noite: o raio refletido sobe até a altura das luminárias e busca, no mapa de luzes, a que está lá
  if (mol * uNoite > .15 && G.y > .8 && tipo != 2) { vec3 n2 = normalize(G + (N - G) * mix(.5, .06, poca) + vec3(M.g - .5, 0., M.b - .5) * mix(.10, .015, poca)), r2 = reflect(-V, n2); float t = 7.4 / max(r2.y, .07); vec3 l = texture(uLampada, (vW.xz + r2.xz * min(t, 95.) - uArea.xy) / uArea.zw).rgb; l *= l; float f2 = .03 + .97 * pow(1. - max(dot(n2, V), 0.), 5.); o += l * l * (l + .25) * f2 * mix(1.1, 3.4, poca) * mol * uNoite * ceu; }
  float al = 1.;
#ifdef TRANSP
  al = clamp(.14 + .75 * F, 0., .85); o = ceuCor(vec3(R.x, abs(R.y), R.z)) * F * ceu * 1.4 + c * luz * .3;
#endif
  cor = vec4(tela(nevoa(o, vW)), al);
}`;

const FRAG_VAZIO = "out vec4 cor; void main() { cor = vec4(1.); }";
export interface Qualidade { detalhe: boolean; sombras: 0 | 1 | 2 }
export const defs = (q: Qualidade) => `#define SOMBRAS ${q.sombras}\n${q.detalhe ? "#define DETALHE\n" : ""}`;
export function superficie(q: Qualidade, o: { inst?: boolean; profundo?: boolean; transp?: boolean } = {}) {
  const d = CAB + defs(q) + (o.inst ? "#define INST\n" : "") + (o.profundo ? "#define PROFUNDO\n" : "") + (o.transp ? "#define TRANSP\n" : "");
  return new T.RawShaderMaterial({ glslVersion: T.GLSL3, uniforms: U, vertexShader: d + VERT, fragmentShader: d + (o.profundo ? FRAG_VAZIO : LUZ + FRAG), side: o.profundo || o.transp ? T.DoubleSide : T.FrontSide, transparent: !!o.transp, depthWrite: !o.transp, ...(o.profundo ? { polygonOffset: true, polygonOffsetFactor: 1.6, polygonOffsetUnits: 3 } : {}) });
}

// ---------------------------------------------------------------- céu: um triângulo que cobre a tela, com nuvens lidas de uma textura
export function ceu(q: Qualidade) {
  const g = new T.BufferGeometry(); g.setAttribute("position", new T.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3));
  const m = new T.Mesh(g, new T.RawShaderMaterial({ glslVersion: T.GLSL3, uniforms: { ...U, uInv: { value: new T.Matrix4() } }, depthTest: true, depthWrite: false, depthFunc: T.LessEqualDepth,
    vertexShader: CAB + "in vec3 position; uniform mat4 uInv; out vec3 vD; void main() { gl_Position = vec4(position.xy, 1., 1.); vec4 p = uInv * vec4(position.xy, 1., 1.); vD = p.xyz / p.w; }",
    fragmentShader: CAB + defs(q) + LUZ + /* glsl */ `uniform mat4 uInv; in vec3 vD; out vec4 cor;
    void main() { vec3 d = normalize(vD - uOlho); vec3 c = ceuCor(vec3(d.x, max(d.y, .0), d.z)); float s = max(dot(d, uSol), 0.); c += uSolCor * smoothstep(.99985, .99996, s) * 30. * (1. - uNoite);
      if (d.y > .02) { vec2 p = d.xz / (d.y + .12); float n = texture(uMacro, p * .21 + uTempo * .0011).r * .55 + texture(uMacro, p * .53 - uTempo * .0016).g * .3 + texture(uMacro, p * 1.37 + .3).b * .15, k = smoothstep(.62 - uNuvem * .42, .86 - uNuvem * .30, n) * smoothstep(.02, .22, d.y), b = texture(uMacro, p * .21 + uSol.xz * .02 + uTempo * .0011).r;
        vec3 nuvem = (uAmbCeu * 1.25 + uSolCor * (.20 + .5 * pow(s, 5.)) * clamp(1.25 - b * .9, 0., 1.)) * mix(1., .5, uMolhado); c = mix(c, nuvem, k * .88); }
      if (uNoite > .4 && d.y > 0.) { vec3 g = floor(d * 210.); float e = fract(sin(dot(g, vec3(12.9, 78.2, 37.7))) * 43758.5); c += vec3(.8, .85, 1.) * step(.9982, e) * (uNoite - .4) * .35 * (1. - uNuvem); }
      cor = vec4(tela(c), 1.); }` }));
  m.frustumCulled = false; m.renderOrder = 5; return m;
}

// ---------------------------------------------------------------- plantas: folhas em cartas com recorte, um desenho para todas
export function planta(q: Qualidade, profundo = false) {
  const d = CAB + defs(q) + (profundo ? "#define PROFUNDO\n" : "");
  return new T.RawShaderMaterial({ glslVersion: T.GLSL3, uniforms: { ...U, uFolha: FOLHA }, side: T.DoubleSide, alphaToCoverage: !profundo && q.sombras > 0,
    vertexShader: d + /* glsl */ `uniform mat4 viewMatrix, projectionMatrix; uniform float uTempo; in vec3 position, normal; in vec3 uv; in vec4 iA, iB; out vec3 vW, vN; out vec3 vUV; out vec3 vK;
    void main() { float c = cos(iA.w), s = sin(iA.w); vec3 p = position * iB.x; float t = uTempo * 1.3 + iA.x * .4 + iA.z * .3; p.xz += (vec2(sin(t), cos(t * .83)) * .035 + vec2(sin(t * 3.1 + position.y * 3. + position.x * 5.), 0.) * .012) * max(position.y - .25, 0.) * iB.x; vW = vec3(p.x * c + p.z * s, p.y, -p.x * s + p.z * c) + iA.xyz; vN = vec3(normal.x * c + normal.z * s, normal.y, -normal.x * s + normal.z * c); vUV = uv; vK = vec3(iB.y, iB.z, iB.w); gl_Position = projectionMatrix * viewMatrix * vec4(vW, 1.); }`,
    fragmentShader: d + LUZ + /* glsl */ `uniform sampler2D uFolha; in vec3 vW, vN; in vec3 vUV, vK; out vec4 cor;
    void main() { vec4 t = vUV.z > .5 ? vec4(.16, .115, .08, 1.) * (.7 + .6 * texture(uMacro, vUV.xy).r) : texture(uFolha, vUV.xy);
    #ifdef PROFUNDO
      if (t.a < .45) discard; cor = vec4(1.);
    #else
      float a = t.a; if (vUV.z < .5) { a = clamp((t.a - .42) / max(fwidth(t.a), .0001) + .5, 0., 1.); if (a < .1) discard; }
      vec3 N = normalize(vN), c = t.rgb; if (vUV.z < .5) c *= mix(vec3(.75, .95, .55), vec3(1.15, 1.05, .7), vK.y) * (.62 + .5 * smoothstep(-.4, .9, N.y));
      float nl = dot(N, uSol), s = sombra(vW + N * .12, 1.), oc = vK.x * mix(.45, 1., vK.z * .5 + smoothstep(-.6, .8, N.y) * .5); vec3 V = normalize(uOlho - vW); vec3 l = uSolCor * s * (max(nl * .72 + .28, 0.) * .85) + mix(uAmbChao, uAmbCeu, N.y * .5 + .5) * oc + noite(vW, N) * .7; if (vUV.z < .5) l += uSolCor * s * pow(max(dot(-V, uSol), 0.), 4.) * vec3(.5, .7, .12) * .7;
      cor = vec4(tela(nevoa(c * l, vW)), a);
    #endif
    }`, ...(profundo ? { polygonOffset: true, polygonOffsetFactor: 2, polygonOffsetUnits: 4 } : {}) });
}
export const FOLHA = { value: null as T.Texture | null };

// ---------------------------------------------------------------- gente: uma malha só; o andar é calculado na placa de vídeo, por instância
export function gente(q: Qualidade, profundo = false) {
  const d = CAB + defs(q) + (profundo ? "#define PROFUNDO\n" : "");
  return new T.RawShaderMaterial({ glslVersion: T.GLSL3, uniforms: U, side: T.DoubleSide,
    // osso: x = parte (0 tronco, 1 cabeça, 2/3 braço, 4/5 antebraço, 6/7 coxa, 8/9 canela, 10/11 pé), y = quanto segue a junta, z = peça de roupa, w = variante exigida
    vertexShader: d + /* glsl */ `uniform mat4 viewMatrix, projectionMatrix; in vec3 position, normal; in vec4 osso; in vec4 iA, iB, iC, iD, iE; out vec3 vW, vN, vC, vC2; out float vCeu; out vec3 vE;
    vec3 cor3(float v) { vec3 k = vec3(mod(v, 256.), mod(floor(v / 256.), 256.), floor(v / 65536.)) / 255.; return k * k; }
    void gira(inout vec3 p, inout vec3 n, float y, float z, float a) { float c = cos(a), s = sin(a); vec2 d = p.yz - vec2(y, z); p.yz = vec2(d.x * c - d.y * s, d.x * s + d.y * c) + vec2(y, z); n.yz = vec2(n.y * c - n.z * s, n.y * s + n.z * c); }
    void main() {
      vec3 p = position, n = normal; int o = int(osso.x + .5); float k = osso.y, fase = iB.x, amp = iB.y, cor = iB.z, pose = iB.w, L = (o == 2 || o == 4 || o == 6 || o == 8 || o == 10) ? 1. : -1., f = fase + (L > 0. ? 0. : 3.14159), s = sin(f), pi = 3.14159;
      float coxa = s * mix(.42, .85, cor) * amp, joelho = (max(sin(f + 1.9), 0.) * mix(.75, 1.75, cor) + .06) * amp, braco = -s * mix(.38, .8, cor) * amp, cot = mix(.18, 1.45, cor * amp) + max(-s, 0.) * .25 * amp, pe = (max(-s, 0.) * .35 - max(s, 0.) * .15) * amp;
      if (pose > .5 && pose < 1.5) { coxa = 1.05 + sin(f) * .42; joelho = 1.35 - sin(f + .5) * .42; braco = 1.12; cot = .32; pe = .1; }            // pedalando
      if (pose > 1.5 && pose < 2.5) { coxa = 1.45; joelho = 1.5; braco = .35; cot = .75; pe = 0.; }                                                 // sentado
      if (pose > 2.5) { coxa = L > 0. ? .75 : .15; joelho = L > 0. ? 1.1 : .5; braco = L > 0. ? -.5 : .5; cot = .7; pe = -.35; }                       // no ar
      if (o == 10 || o == 11) gira(p, n, .09, -.03, pe * k);
      if (o >= 8) gira(p, n, .49, .015, joelho * (o >= 10 ? 1. : k)); if (o >= 6) gira(p, n, .92, 0., -coxa * (o >= 8 ? 1. : k));
      if (o == 4 || o == 5) gira(p, n, 1.12, -.01, -cot * k); if (o >= 2 && o <= 5) gira(p, n, 1.41, -.01, -braco * (o >= 4 ? 1. : k));
      float tr = (pose > .5 && pose < 1.5 ? .52 : mix(.03, .20, cor) * amp); if (o == 1) gira(p, n, 1.50, 0., -tr * .85); if (o < 6) gira(p, n, .95, 0., tr);
      p.y += (abs(cos(fase)) - .5) * mix(.03, .075, cor) * amp; if (pose > 1.5 && pose < 2.5) p.y -= .43; p.xz *= o == 1 || osso.z > 3.5 ? 1. : iE.y; 
      float mostra = osso.w < .5 ? 1. : step(.5, mod(floor(iE.x / exp2(osso.w - 1.)), 2.)); p = mix(vec3(0., 1., 0.), p, mostra) * iE.z;
      float c = cos(iA.w), se = sin(iA.w); vW = vec3(p.x * c + p.z * se, p.y, -p.x * se + p.z * c) + iA.xyz; vN = vec3(n.x * c + n.z * se, n.y, -n.x * se + n.z * c); int z = int(osso.z + .5);
      vC = z == 0 ? cor3(iC.x) : z == 1 ? cor3(iC.y) : z == 2 ? cor3(iC.z) : z == 3 ? cor3(iC.w) : z == 4 ? cor3(iD.x) : z == 5 ? cor3(iD.y) : z == 6 ? cor3(iD.z) : vec3(.02); vE = vec3(position.xy, z == 1 ? floor(iE.x / 524288.) : 0.); vC2 = cor3(iD.w); vCeu = iE.w; gl_Position = projectionMatrix * viewMatrix * vec4(vW, 1.);
    }`,
    fragmentShader: d + LUZ + /* glsl */ `in vec3 vW, vN, vC, vC2, vE; in float vCeu; out vec4 cor; void main() {
    #ifdef PROFUNDO
      cor = vec4(1.);
    #else
      vec3 c = vC, N = normalize(vN), V = normalize(uOlho - vW); if (vE.z > .5) { float a = smoothstep(.42, .58, abs(fract(vE.y * 11.) - .5) * 2.), b = smoothstep(.42, .58, abs(fract(vE.x * 11.) - .5) * 2.); c = mix(c, vC2, vE.z < 1.5 ? a : (a + b) * .5); } if (dot(N, V) < -.2) N = -N; float ceu = vCeu, nl = dot(N, uSol), s = sombra(vW + N * .05, nl); vec3 sl = sala(vW, N, ceu), l = uSolCor * max(nl * .9 + .1, 0.) * s * smoothstep(0., .22, vCeu + .06) + mix(uAmbChao, uAmbCeu, N.y * .5 + .5) * ceu + noite(vW, N) + sl; cor = vec4(tela(nevoa(c * l + (uAmbCeu * ceu + sl * .4) * pow(1. - max(dot(N, V), 0.), 4.) * .10, vW)), 1.);
    #endif
    }` });
}

/** Material avulso que usa a mesma luz, névoa e tons da cena. */
export const comLuz = (uniforms: Record<string, T.IUniform>, vert: string, frag: string) => new T.RawShaderMaterial({ glslVersion: T.GLSL3, uniforms: { ...U, ...uniforms }, vertexShader: CAB + vert, fragmentShader: CAB + "#define SOMBRAS 1\n" + LUZ + frag });

/** Sombra de contato sob carros e pessoas: barata e evita que pareçam flutuar. */
export function mancha() {
  return new T.RawShaderMaterial({ glslVersion: T.GLSL3, uniforms: U, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -6,
    vertexShader: CAB + "uniform mat4 viewMatrix, projectionMatrix; in vec3 position; in vec4 iA, iB; out vec2 vP; out float vF; void main() { float c = cos(iA.w), s = sin(iA.w); vec2 q = position.xz * iB.xy; vec3 w = vec3(q.x * c + q.y * s, .025 + position.x * iB.x * iB.w, -q.x * s + q.y * c) + iA.xyz; vP = position.xz; vF = iB.z; gl_Position = projectionMatrix * viewMatrix * vec4(w, 1.); }",
    fragmentShader: CAB + "in vec2 vP; in float vF; out vec4 cor; void main() { vec2 a = abs(vP) * 2.; float d = length(max(a - .45, 0.) / .55); cor = vec4(0., 0., 0., (1. - smoothstep(0., 1., d)) * vF); }" });
}

// ---------------------------------------------------------------- texturas
const imagem = async (n: string) => { const r = await fetch(`${BASE}tex/${n}.webp`); if (!r.ok) throw new Error(`textura ${n}`); return createImageBitmap(await r.blob(), { colorSpaceConversion: "none", premultiplyAlpha: "none" }); };
export async function texturas(gl: T.WebGLRenderer, nivel: Nivel) {
  const ctx = gl.getContext() as WebGL2RenderingContext, aniso = Math.min([1, 4, 8][nivel], gl.capabilities.getMaxAnisotropy());
  const pilha = async (lado: number, sufixo: string, srgb: boolean) => {
    const imgs = await Promise.all(materiais.camadas.map((c) => imagem(`${c}_${sufixo}`))), tex = ctx.createTexture()!, alvo = ctx.TEXTURE_2D_ARRAY;
    // escreve direto na placa: evita segurar 100 MB de pixels na memória do navegador
    ctx.bindTexture(alvo, tex); ctx.texStorage3D(alvo, Math.log2(lado) + 1, srgb ? ctx.SRGB8_ALPHA8 : ctx.RGBA8, lado, lado, imgs.length); ctx.pixelStorei(ctx.UNPACK_FLIP_Y_WEBGL, false); ctx.pixelStorei(ctx.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); ctx.pixelStorei(ctx.UNPACK_COLORSPACE_CONVERSION_WEBGL, ctx.NONE); ctx.pixelStorei(ctx.UNPACK_ALIGNMENT, 4);
    imgs.forEach((m, i) => { ctx.texSubImage3D(alvo, 0, 0, 0, i, lado, lado, 1, ctx.RGBA, ctx.UNSIGNED_BYTE, m); m.close(); }); ctx.generateMipmap(alvo);
    ctx.texParameteri(alvo, ctx.TEXTURE_MIN_FILTER, ctx.LINEAR_MIPMAP_LINEAR); ctx.texParameteri(alvo, ctx.TEXTURE_MAG_FILTER, ctx.LINEAR); ctx.texParameteri(alvo, ctx.TEXTURE_WRAP_S, ctx.REPEAT); ctx.texParameteri(alvo, ctx.TEXTURE_WRAP_T, ctx.REPEAT); const e = gl.extensions.get("EXT_texture_filter_anisotropic"); if (e) ctx.texParameterf(alvo, e.TEXTURE_MAX_ANISOTROPY_EXT, aniso);
    const x = new T.DataArrayTexture(null, lado, lado, imgs.length), p = gl.properties.get(x) as Record<string, unknown>; p.__webglTexture = tex; p.__webglInit = true; gl.state.reset(); return x;
  };
  const [c, n, macro] = await Promise.all([pilha(nivel === 2 ? 1024 : 512, nivel === 2 ? "a" : "m", true), nivel === 0 ? null : pilha(512, "n", false), imagem("Macro")]);
  U.uTexC.value = c; U.uTexN.value = n; const m = new T.Texture(macro); m.wrapS = m.wrapT = T.RepeatWrapping; m.generateMipmaps = true; m.minFilter = T.LinearMipmapLinearFilter; m.flipY = false; m.needsUpdate = true; U.uMacro.value = m;
  const d = new Float32Array(LISTA.length * 16); LISTA.forEach((q, i) => d.set([materiais.tipos[q.t], q.c ? materiais.camadas.indexOf(q.c) : 0, q.e ?? 1, q.b ?? 1, q.v ?? 0.08, q.r ?? 0.8, q.m ?? 0, q.queda ? 1 : 0, ...(q.cor ?? [1, 1, 1]), q.dia ?? 0, q.noite ?? 0, q.ciclo?.[0] ?? 0, q.ciclo?.[1] ?? 1, 0], i * 16));
  const mt = new T.DataTexture(d, 4, LISTA.length, T.RGBAFormat, T.FloatType); mt.minFilter = mt.magFilter = T.NearestFilter; mt.needsUpdate = true; U.uMat.value = mt; FOLHA.value = folha();
}
/** Ramo com folhas, desenhado aqui mesmo: nenhuma imagem de terceiros. */
function folha() {
  const L = 256, c = document.createElement("canvas"); c.width = c.height = L; const x = c.getContext("2d")!; let s = 7; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
  x.fillStyle = "rgba(52,74,30,0)"; x.fillRect(0, 0, L, L);
  for (let i = 0; i < 190; i++) { const a = r() * 6.283, d = Math.sqrt(r()) * L * 0.43, q = L / 2 + Math.cos(a) * d, w = L / 2 + Math.sin(a) * d, t = 11 + r() * 13, k = 0.55 + r() * 0.75; x.save(); x.translate(q, w); x.rotate(a + (r() - 0.5) * 2.4); x.fillStyle = `rgb(${(58 * k) | 0},${(88 * k) | 0},${(32 * k) | 0})`; x.beginPath(); x.moveTo(-t, 0); x.quadraticCurveTo(0, -t * 0.55, t, 0); x.quadraticCurveTo(0, t * 0.55, -t, 0); x.fill(); x.strokeStyle = `rgba(150,170,90,.25)`; x.lineWidth = 1; x.beginPath(); x.moveTo(-t, 0); x.lineTo(t, 0); x.stroke(); x.restore(); }
  const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.generateMipmaps = true; t.minFilter = T.LinearMipmapLinearFilter; t.anisotropy = 2; return t;
}
