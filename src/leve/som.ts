/** Som do bairro gerado por código: nenhum arquivo para baixar e quase nada de processador. */
export interface Ouve { v: number; mov: string; fase: number; chao: boolean; dentro: boolean; aereo: boolean; mm: number; poca: number; noite: number; forca: number; carros: { peso: number; lado: number } }

/** Volume de cada camada, de 0 a 1. Separado do áudio para poder ser testado. */
export function volumes(o: Ouve) {
  const chuva = o.mm > 0 ? Math.min(1, Math.sqrt(o.mm / 90)) : 0, motor = o.mov === "dirigindo";
  return {
    rua: (o.aereo ? 0.35 : o.dentro ? 0.25 : 1) * (1 - 0.55 * o.noite), vento: o.aereo ? 1 : o.dentro || motor ? 0 : Math.min(1, Math.max(0, o.v - 2.5) / 7),
    chuva: chuva * (o.dentro || motor ? 0.55 : 1), abafa: o.dentro ? 700 : motor ? 1500 : 9000, motor: motor ? 0.45 + 0.55 * o.forca : 0, giro: motor ? rotacao(o.v) : 0, passam: o.aereo || o.dentro ? 0 : Math.min(1, o.carros.peso),
  };
}
/** Rotação do motor em hertz: sobe em cada marcha e cai na troca. */
export function rotacao(v: number) { const marchas = [0, 4.2, 8.4, 12.8, 99]; let k = 0; while (v >= marchas[k + 1]) k++; const a = marchas[k], b = k === 3 ? 18 : marchas[k + 1]; return (k ? 44 : 26) + 42 * Math.min(1, (v - a) / (b - a)); }

export class Som {
  private c: AudioContext | null = null; private geral!: GainNode; private g: Record<"rua" | "vento" | "chuva" | "motor" | "passam", GainNode> = {} as never; private filtro!: BiquadFilterNode; private osc: OscillatorNode[] = []; private lado!: StereoPannerNode; private branco!: AudioBuffer; private meia = 0; private quer = true; private mede!: AnalyserNode;
  /** O navegador só deixa tocar depois de um toque ou tecla. */
  acorda = () => { if (!this.quer) return; if (!this.c) this.monta(); if (this.c?.state === "suspended" && document.visibilityState === "visible") void this.c.resume(); };
  liga(sim: boolean) { this.quer = sim; if (!sim) void this.c?.suspend(); else if (this.c || navigator.userActivation?.hasBeenActive) this.acorda(); }
  /** Página escondida fica em silêncio. */
  visivel = () => { if (document.visibilityState === "hidden") void this.c?.suspend(); else if (this.c) this.acorda(); };
  private monta() {
    if (typeof AudioContext === "undefined") return; const c = (this.c = new AudioContext({ latencyHint: "playback" })), n = c.sampleRate * 3, ruido = (grave: boolean) => { const b = c.createBuffer(1, n, c.sampleRate), d = b.getChannelData(0); let s = 0; for (let i = 0; i < n; i++) { const w = Math.random() * 2 - 1; s = (s + 0.02 * w) / 1.02; d[i] = grave ? s * 3.2 : w; } for (let i = 0; i < 2000; i++) { const f = i / 2000; d[i] = d[i] * f + d[n - 2000 + i] * (1 - f); } return b; };
    const escuro = ruido(true); this.branco = ruido(false); this.geral = c.createGain(); this.geral.gain.value = 0.5; this.mede = c.createAnalyser(); const teto = c.createDynamicsCompressor(); this.geral.connect(teto).connect(this.mede).connect(c.destination);
    const camada = (nome: keyof Som["g"], b: AudioBuffer, tipo: BiquadFilterType, hz: number, q = 0.5) => { const s = c.createBufferSource(), f = c.createBiquadFilter(), g = c.createGain(); s.buffer = b; s.loop = true; s.loopEnd = (n - 2000) / c.sampleRate; f.type = tipo; f.frequency.value = hz; f.Q.value = q; g.gain.value = 0; s.connect(f).connect(g); s.start(0, Math.random() * 2); this.g[nome] = g; return f; };
    camada("rua", escuro, "lowpass", 260); this.g.rua.connect(this.geral); camada("vento", this.branco, "bandpass", 420, 0.7); this.g.vento.connect(this.geral); this.filtro = camada("chuva", this.branco, "lowpass", 9000); this.g.chuva.connect(this.geral); this.lado = c.createStereoPanner(); camada("passam", escuro, "bandpass", 320, 0.6); this.g.passam.connect(this.lado).connect(this.geral);
    const f = c.createBiquadFilter(), g = (this.g.motor = c.createGain()); f.type = "lowpass"; f.frequency.value = 420; g.gain.value = 0; for (const [t, k] of [["sawtooth", 1], ["triangle", 2.01], ["square", 0.5]] as const) { const o = c.createOscillator(); o.type = t; o.frequency.value = 26 * k; o.connect(f); o.start(); this.osc.push(o); } f.connect(g).connect(this.geral);
  }
  private estalo(hz: number, dura: number, forca: number) { const c = this.c!, s = c.createBufferSource(), f = c.createBiquadFilter(), g = c.createGain(), t = c.currentTime; s.buffer = this.branco; f.type = "bandpass"; f.frequency.value = hz * (0.88 + Math.random() * 0.24); f.Q.value = 0.9; g.gain.setValueAtTime(forca, t); g.gain.exponentialRampToValueAtTime(0.0008, t + dura); s.connect(f).connect(g).connect(this.geral); s.start(t, Math.random() * 2, dura + 0.02); }
  passo(o: Ouve) {
    const c = this.c; if (!c || c.state !== "running") return; const v = volumes(o), t = c.currentTime, vai = (p: AudioParam, x: number, k = 0.12) => p.setTargetAtTime(x, t, k);
    vai(this.g.rua.gain, v.rua * 0.24, 0.4); vai(this.g.vento.gain, v.vento * 0.09, 0.3); vai(this.g.chuva.gain, v.chuva * 0.36, 0.3); vai(this.filtro.frequency, v.abafa, 0.2); vai(this.g.passam.gain, v.passam * 0.9); vai(this.lado.pan, o.carros.lado); vai(this.g.motor.gain, v.motor * 0.11); if (v.giro) this.osc.forEach((x, i) => vai(x.frequency, v.giro * [1, 2.01, 0.5][i], 0.07));
    // um passo a cada meia volta da passada; na água o som é mais claro e comprido
    const meia = Math.floor(o.fase / Math.PI); if (meia !== this.meia) { this.meia = meia; if (o.mov === "a pe" && o.chao && o.v > 0.5 && !o.aereo) { if (o.poca > 0.015) this.estalo(1500, 0.2, 0.5); else this.estalo(o.dentro ? 620 : 380, o.v > 3 ? 0.08 : 0.06, o.v > 3 ? 1.5 : 0.9); } }
  }
  /** Força do que está saindo agora; serve para conferir que há som. */
  get nivel() { if (!this.c || this.c.state !== "running") return 0; const d = new Float32Array(this.mede.fftSize); this.mede.getFloatTimeDomainData(d); return Math.sqrt(d.reduce((s, x) => s + x * x, 0) / d.length); }
  fecha() { void this.c?.close(); this.c = null; }
}
