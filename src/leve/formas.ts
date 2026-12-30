import * as T from "three";

/** Junta vértices e índices sem criar um objeto por peça. */
class Malha {
  p: number[] = []; n: number[] = []; u: number[] = []; o: number[] = []; i: number[] = [];
  vert(p: number[], n: number[], u: number[], o?: number[]) { this.p.push(...p); this.n.push(...n); this.u.push(...u); if (o) this.o.push(...o); return this.p.length / 3 - 1; }
  geometria() {
    const g = new T.InstancedBufferGeometry(); g.setAttribute("position", new T.Float32BufferAttribute(this.p, 3)); g.setAttribute("normal", new T.Float32BufferAttribute(this.n, 3)); if (this.u.length) g.setAttribute("uv", new T.Float32BufferAttribute(this.u, 3)); if (this.o.length) g.setAttribute("osso", new T.Float32BufferAttribute(this.o, 4)); g.setIndex(this.i); return g;
  }
}
const sorte = (s: number) => () => (s = (s * 16807) % 2147483647) / 2147483647;

/** Árvore de 1 m de altura, para escalar pela altura medida. `rico` tem galhos e muitas folhas; sem ele, poucas cartas grandes. */
export function arvore(semente: number, rico: boolean) {
  const m = new Malha(), r = sorte(semente), lados = rico ? 7 : 4;
  const galho = (a: T.Vector3, b: T.Vector3, ra: number, rb: number) => {
    const d = b.clone().sub(a).normalize(), x = new T.Vector3(1, 0, 0.3).cross(d).normalize(), y = d.clone().cross(x), base = m.p.length / 3;
    for (let k = 0; k < 2; k++) for (let i = 0; i <= lados; i++) { const g = (i / lados) * 6.2832, n = x.clone().multiplyScalar(Math.cos(g)).addScaledVector(y, Math.sin(g)), q = (k ? b : a).clone().addScaledVector(n, k ? rb : ra); m.vert(q.toArray(), n.toArray(), [i / lados * 0.4, q.y * 2, 1]); }
    for (let i = 0; i < lados; i++) m.i.push(base + i, base + i + 1, base + lados + 1 + i, base + i + 1, base + lados + 2 + i, base + lados + 1 + i);
  };
  const topo = new T.Vector3((r() - 0.5) * 0.05, 0.42, (r() - 0.5) * 0.05), centro = new T.Vector3(0, 0.66, 0), pontas: T.Vector3[] = []; galho(new T.Vector3(0, -0.03, 0), topo, 0.026, 0.017);
  const ng = rico ? 7 : 3; for (let i = 0; i < ng; i++) { const a = (i / ng) * 6.283 + r(), h = 0.6 + r() * 0.24, d = 0.12 + r() * 0.16, q = new T.Vector3(Math.cos(a) * d, h, Math.sin(a) * d); galho(topo.clone().lerp(new T.Vector3(0, 0.36, 0), r() * 0.6), q, 0.011, 0.004); pontas.push(q); }
  const nf = rico ? 62 : 15, t0 = rico ? 0.105 : 0.21;
  for (let i = 0; i < nf; i++) {
    const a = r() * 6.283, y = r() * 2 - 1, q = Math.cbrt(0.25 + 0.75 * r()), s = Math.sqrt(1 - y * y), pt = i < pontas.length * 2 && rico ? pontas[i % pontas.length].clone() : new T.Vector3(Math.cos(a) * s * 0.30 * q, 0.68 + y * 0.27 * q, Math.sin(a) * s * 0.30 * q);
    const fora = pt.clone().sub(centro).multiply(new T.Vector3(1, 1.1, 1)).normalize(), t = t0 * (0.75 + r() * 0.6), e = new T.Euler(r() * 3.14, r() * 6.28, r() * 6.28), x = new T.Vector3(1, 0, 0).applyEuler(e).multiplyScalar(t), z = new T.Vector3(0, 1, 0).applyEuler(e).multiplyScalar(t), b = m.p.length / 3;
    for (const [u, v] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { const c = pt.clone().addScaledVector(x, u).addScaledVector(z, v), n = c.clone().sub(centro).normalize().lerp(fora, 0.5).normalize(); m.vert(c.toArray(), n.toArray(), [(u + 1) / 2, (v + 1) / 2, 0]); }
    m.i.push(b, b + 1, b + 2, b, b + 2, b + 3);
  }
  return m.geometria();
}
export function moita() {
  const m = new Malha(), r = sorte(91);
  for (let i = 0; i < 11; i++) {
    const a = r() * 6.283, d = Math.sqrt(r()) * 0.34, c = new T.Vector3(Math.cos(a) * d, 0.24 + r() * 0.4, Math.sin(a) * d), e = new T.Euler((r() - 0.5) * 1.7, r() * 6.28, (r() - 0.5) * 0.8), t = 0.28 + r() * 0.14, x = new T.Vector3(1, 0, 0).applyEuler(e).multiplyScalar(t), z = new T.Vector3(0, 1, 0).applyEuler(e).multiplyScalar(t), b = m.p.length / 3;
    for (const [u, v] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { const q = c.clone().addScaledVector(x, u).addScaledVector(z, v), n = q.clone().sub(new T.Vector3(0, 0.1, 0)).normalize(); m.vert(q.toArray(), n.toArray(), [(u + 1) / 2, (v + 1) / 2, 0]); }
    m.i.push(b, b + 1, b + 2, b, b + 2, b + 3);
  }
  return m.geometria();
}

/** Bits das peças opcionais, na ordem usada por `osso.w`. */
export const PECA = { cabeloCurto: 1, cabeloCheio: 2, rabo: 3, longo: 4, coque: 5, mangaCurta: 6, mangaLonga: 7, calca: 8, curta: 9, saia: 10, barriga: 11, bone: 12, capacete: 13, mochila: 14, oculos: 15, barba: 16, canoAlto: 17, fone: 18, regata: 19 } as const;
export const bits = (...p: (keyof typeof PECA)[]) => p.reduce((s, k) => s + 2 ** (PECA[k] - 1), 0);

/**
 * Pessoa de 1,72 m feita de tubos fechados, com frente em +Z. Cada anel sabe a parte do corpo e quanto segue a junta, e o sombreador calcula o passo.
 * Zonas de cor: 0 pele, 1 parte de cima, 2 parte de baixo, 3 calçado, 4 cabelo, 5 acessório da cabeça, 6 mochila, 7 preto.
 */
export function pessoa() {
  const m = new Malha();
  type Anel = [y: number, cx: number, cz: number, rx: number, rz: number, osso: number, peso: number];
  const tubo = (A: Anel[], zona: number, peca = 0, L = 10, tampa = true) => {
    const b = m.p.length / 3;
    A.forEach(([y, cx, cz, rx, rz, o, k], j) => {
      const a = A[Math.max(0, j - 1)], c = A[Math.min(A.length - 1, j + 1)], dy = c[0] - a[0], dr = (c[3] + c[4] - a[3] - a[4]) / 2;
      for (let i = 0; i <= L; i++) { const g = (i / L) * 6.28318, x = Math.sin(g), z = Math.cos(g), n = new T.Vector3(x / Math.max(rx, 0.01), -dr / (Math.abs(dy) < 1e-4 ? 1e-4 : Math.abs(dy)) / Math.max((rx + rz) / 2, 0.01) * Math.sign(dy || 1), z / Math.max(rz, 0.01)).normalize(); m.vert([cx + x * rx, y, cz + z * rz], n.toArray(), [], [o, k, zona, peca]); }
      if (j) for (let i = 0; i < L; i++) { const p = b + (j - 1) * (L + 1) + i, q = p + L + 1; m.i.push(p, q, p + 1, p + 1, q, q + 1); }
    });
    if (tampa) for (const j of [0, A.length - 1]) { const [y, cx, cz, , , o, k] = A[j], s = Math.sign(A[j][0] - A[j ? j - 1 : 1][0]) || 1, c = m.vert([cx, y + s * 0.004, cz], [0, s, 0], [], [o, k, zona, peca]); for (let i = 0; i < L; i++) m.i.push(c, b + j * (L + 1) + i, b + j * (L + 1) + i + 1); }
  };
  // tronco e quadril
  tubo([[1.45, 0, -0.005, 0.075, 0.06, 0, 1], [1.425, 0, -0.008, 0.155, 0.085, 0, 1], [1.38, 0, -0.005, 0.188, 0.105, 0, 1], [1.28, 0, 0.004, 0.182, 0.118, 0, 1], [1.16, 0, 0.004, 0.160, 0.108, 0, 1], [1.05, 0, 0.004, 0.155, 0.104, 0, 1], [0.93, 0, 0, 0.170, 0.112, 0, 1]], 1, 0, 14);
  tubo([[1.0, 0, 0, 0.158, 0.104, 0, 1], [0.93, 0, -0.004, 0.168, 0.112, 0, 1], [0.86, 0, -0.006, 0.166, 0.110, 0, 1], [0.81, 0, -0.004, 0.13, 0.09, 0, 1]], 2, 0, 14);
  // pescoço e cabeça
  tubo([[1.42, 0, -0.012, 0.056, 0.055, 0, 1], [1.53, 0, 0.004, 0.050, 0.052, 1, 1]], 0, 0, 10, false);
  tubo([[1.505, 0, 0.034, 0.030, 0.034, 1, 1], [1.52, 0, 0.028, 0.050, 0.058, 1, 1], [1.555, 0, 0.018, 0.064, 0.080, 1, 1], [1.60, 0, 0.010, 0.072, 0.092, 1, 1], [1.645, 0, 0.004, 0.074, 0.096, 1, 1], [1.685, 0, -0.002, 0.066, 0.086, 1, 1], [1.712, 0, -0.006, 0.042, 0.056, 1, 1], [1.722, 0, -0.008, 0.012, 0.016, 1, 1]], 0, 0, 14);
  tubo([[1.612, 0, 0.102, 0.010, 0.006, 1, 1], [1.588, 0, 0.110, 0.013, 0.016, 1, 1], [1.576, 0, 0.102, 0.014, 0.008, 1, 1]], 0, 0, 6);                             // nariz
  for (const s of [-1, 1]) { tubo([[1.625, s * 0.027, 0.0965, 0.010, 0.004, 1, 1], [1.614, s * 0.027, 0.098, 0.011, 0.004, 1, 1]], 7, 0, 6); tubo([[1.638, s * 0.028, 0.095, 0.015, 0.005, 1, 1], [1.633, s * 0.028, 0.0965, 0.016, 0.005, 1, 1]], 4, 0, 5); tubo([[1.63, s * 0.075, 0, 0.008, 0.016, 1, 1], [1.60, s * 0.077, 0.002, 0.009, 0.018, 1, 1], [1.575, s * 0.071, 0.006, 0.006, 0.010, 1, 1]], 0, 0, 6); }
  tubo([[1.553, 0, 0.097, 0.020, 0.004, 1, 1], [1.547, 0, 0.097, 0.018, 0.004, 1, 1]], 7, 0, 6);
  // cabelos
  const calota = (g: number, y0: number, peca: number) => tubo([[1.725 + g, 0, -0.012, 0.018, 0.022, 1, 1], [1.714 + g, 0, -0.012, 0.048 + g, 0.062 + g, 1, 1], [1.688 + g * 0.6, 0, -0.012, 0.071 + g, 0.090 + g, 1, 1], [1.655, 0, -0.018, 0.079 + g, 0.092 + g, 1, 1], [y0 + 0.02, 0, -0.030, 0.079 + g, 0.080 + g, 1, 1], [y0, 0, -0.038, 0.068 + g, 0.066 + g, 1, 1]], 4, peca, 14);
  calota(0.004, 1.585, PECA.cabeloCurto); calota(0.028, 1.57, PECA.cabeloCheio);
  tubo([[1.67, 0, -0.10, 0.022, 0.022, 1, 1], [1.65, 0, -0.135, 0.030, 0.030, 1, 1], [1.56, 0, -0.140, 0.032, 0.030, 1, 1], [1.45, 0, -0.125, 0.018, 0.018, 1, 1], [1.40, 0, -0.118, 0.005, 0.005, 1, 1]], 4, PECA.rabo, 8);
  tubo([[1.64, 0, -0.030, 0.086, 0.082, 1, 1], [1.55, 0, -0.050, 0.090, 0.062, 1, 1], [1.46, 0, -0.072, 0.098, 0.044, 1, 1], [1.36, 0, -0.092, 0.088, 0.030, 0, 1]], 4, PECA.longo, 12);
  tubo([[1.76, 0, -0.055, 0.012, 0.012, 1, 1], [1.745, 0, -0.058, 0.036, 0.036, 1, 1], [1.715, 0, -0.062, 0.040, 0.040, 1, 1], [1.69, 0, -0.062, 0.022, 0.022, 1, 1]], 4, PECA.coque, 9);
  tubo([[1.565, 0, 0.030, 0.066, 0.078, 1, 1], [1.53, 0, 0.034, 0.054, 0.066, 1, 1], [1.50, 0, 0.038, 0.032, 0.040, 1, 1]], 4, PECA.barba, 12);
  // boné, capacete, fone, óculos e mochila
  tubo([[1.745, 0, -0.010, 0.020, 0.026, 1, 1], [1.735, 0, -0.010, 0.058, 0.076, 1, 1], [1.70, 0, -0.010, 0.081, 0.102, 1, 1], [1.65, 0, -0.008, 0.084, 0.106, 1, 1]], 5, PECA.bone, 14); tubo([[1.664, 0, 0.125, 0.064, 0.062, 1, 1], [1.655, 0, 0.128, 0.068, 0.066, 1, 1]], 5, PECA.bone, 12);
  tubo([[1.775, 0, -0.010, 0.030, 0.040, 1, 1], [1.755, 0, -0.010, 0.085, 0.108, 1, 1], [1.70, 0, -0.010, 0.112, 0.140, 1, 1], [1.62, 0, -0.018, 0.115, 0.136, 1, 1], [1.56, 0, -0.030, 0.105, 0.115, 1, 1]], 5, PECA.capacete, 14);
  for (const s of [-1, 1]) { tubo([[1.64, s * 0.090, 0, 0.016, 0.030, 1, 1], [1.57, s * 0.090, 0, 0.016, 0.030, 1, 1]], 5, PECA.fone, 8); tubo([[1.637, s * 0.030, 0.103, 0.024, 0.005, 1, 1], [1.602, s * 0.030, 0.104, 0.022, 0.005, 1, 1]], 7, PECA.oculos, 8); tubo([[1.40, s * 0.095, 0.09, 0.018, 0.012, 0, 1], [1.12, s * 0.105, 0.10, 0.018, 0.012, 0, 1]], 6, PECA.mochila, 6); }
  tubo([[1.747, 0, 0, 0.094, 0.014, 1, 1], [1.738, 0, 0, 0.094, 0.014, 1, 1]], 5, PECA.fone, 10);
  tubo([[1.43, 0, -0.165, 0.080, 0.040, 0, 1], [1.40, 0, -0.180, 0.135, 0.068, 0, 1], [1.20, 0, -0.195, 0.148, 0.084, 0, 1], [1.02, 0, -0.185, 0.140, 0.072, 0, 1], [0.99, 0, -0.175, 0.100, 0.040, 0, 1]], 6, PECA.mochila, 12);
  tubo([[1.22, 0, 0.01, 0.17, 0.12, 0, 1], [1.08, 0, 0.034, 0.178, 0.146, 0, 1], [0.94, 0, 0.012, 0.172, 0.126, 0, 1]], 1, PECA.barriga, 14);
  for (const s of [1, -1]) {
    const b = s > 0 ? 2 : 3, ab = s > 0 ? 4 : 5, cx = s > 0 ? 6 : 7, cn = s > 0 ? 8 : 9, pe = s > 0 ? 10 : 11, x = s * 0.205;
    // braço, antebraço e mão
    const bra = (g: number, y1: number): Anel[] => { const A: Anel[] = [[1.425, s * 0.165, -0.008, 0.030 + g, 0.036 + g, b, 0.15], [1.40, s * 0.188, -0.008, 0.050 + g, 0.052 + g, b, 0.75], [1.33, x, -0.008, 0.049 + g, 0.051 + g, b, 1], [1.22, x, -0.008, 0.043 + g, 0.045 + g, b, 1], [1.15, x, -0.01, 0.039 + g, 0.041 + g, b, 1], [1.12, x, -0.01, 0.038 + g, 0.040 + g, ab, 0.5], [1.09, x, -0.01, 0.038 + g, 0.039 + g, ab, 1], [1.0, x, -0.006, 0.034 + g, 0.036 + g, ab, 1], [0.885, x, 0, 0.026 + g, 0.029 + g, ab, 1]]; return A.filter((q) => q[0] >= y1); };
    tubo(bra(0, 0), 0); tubo(bra(0.009, 1.2), 1, PECA.mangaCurta); tubo(bra(0.010, 0), 1, PECA.mangaLonga);
    tubo([[0.89, x, 0, 0.024, 0.028, ab, 1], [0.86, x, 0.004, 0.022, 0.040, ab, 1], [0.82, x, 0.008, 0.020, 0.042, ab, 1], [0.775, x, 0.012, 0.016, 0.034, ab, 1], [0.745, x, 0.014, 0.009, 0.018, ab, 1]], 0, 0, 8); tubo([[0.865, x - s * 0.01, 0.036, 0.010, 0.012, ab, 1], [0.815, x - s * 0.014, 0.052, 0.009, 0.010, ab, 1]], 0, 0, 5);
    // coxa, canela e pé
    const q = s * 0.088, per = (g: number, y1: number, larga = 0): Anel[] => { const A: Anel[] = [[0.95, s * 0.075, -0.004, 0.080 + g, 0.092 + g, cx, 0.1], [0.88, s * 0.082, -0.004, 0.086 + g, 0.096 + g, cx, 0.7], [0.80, q, -0.002, 0.082 + g, 0.090 + g, cx, 1], [0.66, q, 0.004, 0.069 + g, 0.076 + g, cx, 1], [0.54, q, 0.008, 0.057 + g, 0.062 + g, cx, 1], [0.49, q, 0.008, 0.054 + g + larga * 0.2, 0.058 + g + larga * 0.2, cn, 0.5], [0.44, q, 0.004, 0.054 + g + larga * 0.4, 0.058 + g + larga * 0.4, cn, 1], [0.33, q, -0.012, 0.052 + g + larga * 0.6, 0.060 + g + larga * 0.6, cn, 1], [0.18, q, -0.014, 0.038 + g + larga, 0.044 + g + larga, cn, 1], [0.085, q, -0.012, 0.034 + g + larga * 1.2, 0.040 + g + larga * 1.2, cn, 1]]; return A.filter((k) => k[0] >= y1); };
    tubo(per(0, 0), 0); tubo(per(0.008, 0, 0.012), 2, PECA.calca); tubo(per(0.012, 0.5), 2, PECA.curta); tubo(per(0.014, 0.17).filter((k) => k[0] < 0.34), 3, PECA.canoAlto);
    tubo([[0.115, q, -0.012, 0.040, 0.050, pe, 0.6], [0.085, q, 0.006, 0.045, 0.080, pe, 1], [0.055, q, 0.040, 0.049, 0.125, pe, 1], [0.028, q, 0.046, 0.051, 0.138, pe, 1]], 3, 0, 12); tubo([[0.030, q, 0.046, 0.053, 0.141, pe, 1], [0.002, q, 0.046, 0.052, 0.140, pe, 1]], 0, 0, 12);
  }
  // saia: acompanha metade do passo
  { const L = 18, b = m.p.length / 3, H = [[1.0, 0.160, 0.108], [0.86, 0.186, 0.130], [0.70, 0.212, 0.160], [0.55, 0.232, 0.186]]; H.forEach(([y, rx, rz], j) => { for (let i = 0; i <= L; i++) { const g = (i / L) * 6.28318, x = Math.sin(g), z = Math.cos(g); m.vert([x * rx, y, z * rz], new T.Vector3(x, 0.22, z).normalize().toArray(), [], [x > 0 ? 6 : 7, j * 0.16 * Math.min(1, Math.abs(x) * 1.6), 2, PECA.saia]); } if (j) for (let i = 0; i < L; i++) { const p = b + (j - 1) * (L + 1) + i, k = p + L + 1; m.i.push(p, k, p + 1, p + 1, k, k + 1); } }); }
  return m.geometria();
}
