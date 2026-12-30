/** Contrato entre o site e o jogo no Unreal (unreal/KM18/Scripts/05_controle.py). Texto simples separado por "|". */
export type Comando =
  | { t: "sel"; id: string | null }
  | { t: "ir"; id: string }
  | { t: "ver"; x: number; y: number }
  | { t: "modo"; aereo: boolean }
  | { t: "hora"; h: number }
  | { t: "q"; nivel: 0 | 1 | 2 }
  | { t: "zoom"; passo: number }
  | { t: "inter" }
  /** multiplicador do giro da câmera, 0,3 a 2,5 */
  | { t: "sens"; valor: number }
  /** reduz inclinação, abertura de campo e borrão */
  | { t: "calma"; ligada: boolean }
  /** som gerado no navegador, só na versão leve */
  | { t: "som"; ligado: boolean }
  /** aparência do personagem; o texto vem de visual.ts */
  | { t: "roupa"; texto: string }
  /** câmera de frente para o personagem, para escolher a roupa */
  | { t: "espelho"; ligado: boolean }
  | { t: "gira"; graus: number }
  /** limpa comandos presos ao perder o foco */
  | { t: "solta" }
  /** volta ao último ponto seguro da calçada */
  | { t: "volta" }
  /** chuva em mm por hora, só na versão leve; negativo seca tudo */
  | { t: "chuva"; mm: number; bueiros: boolean }
  /** sinal de vida; sem ele por 3,5 s o personagem para de obedecer */
  | { t: "vivo" };

/** Estados de BP_Pedestre, na ordem numérica usada pelo Unreal; o último só existe na versão leve. */
export const MOVIMENTOS = ["a pe", "montando", "pedalando", "desmontando", "sentado", "levantando", "dirigindo"] as const;

export interface Estado {
  /** metros a leste e ao norte do cruzamento Olavo Bilac × Minhoto */
  x: number;
  y: number;
  /** graus no sentido horário a partir do leste */
  giro: number;
  aereo: boolean;
  /** hora do dia, 0 a 24 */
  hora: number;
  nivel: number;
  /** id da loja em que o jogador está, ou "" */
  loja: string;
  /** texto da interação ao alcance, ou "" */
  acao: string;
  /** id do local ao alcance na calçada, ou "" */
  perto: string;
  /** km/h */
  velocidade: number;
  movimento: (typeof MOVIMENTOS)[number];
  /** simulação de chuva da versão leve: mm por hora, mm acumulados e a poça mais funda em volta (metros) */
  chuva?: { mm: number; acumulado: number; fundo: number; em: [number, number]; aqui: number; bueiros: boolean };
}
export type Mensagem =
  | { t: "estado"; estado: Estado }
  | { t: "sel"; id: string | null }
  | { t: "aviso"; titulo: string; corpo: string };

export function escreve(c: Comando): string {
  switch (c.t) {
    case "sel": return `sel|${c.id ?? ""}`;
    case "ir": return `ir|${c.id}`;
    case "ver": return `ver|${c.x.toFixed(1)}|${c.y.toFixed(1)}`;
    case "modo": return `modo|${c.aereo ? "aereo" : "rua"}`;
    case "hora": return `hora|${c.h.toFixed(3)}`;
    case "q": return `q|${c.nivel}`;
    case "zoom": return `zoom|${c.passo}`;
    case "inter": case "solta": case "volta": case "vivo": return c.t;
    case "sens": return `sens|${c.valor.toFixed(2)}`;
    case "roupa": return `roupa|${c.texto}`;
    case "espelho": return `espelho|${c.ligado ? 1 : 0}`;
    case "gira": return `gira|${c.graus}`;
    case "chuva": return `chuva|${c.mm}|${c.bueiros ? 1 : 0}`;
    case "calma": return `calma|${c.ligada ? 1 : 0}`;
    case "som": return `som|${c.ligado ? 1 : 0}`;
  }
}

/** Devolve null para mensagem desconhecida ou incompleta: o site ignora e mantém o último estado válido. */
export function le(texto: string): Mensagem | null {
  const p = texto.split("|");
  if (p[0] === "sel") return { t: "sel", id: p[1] || null };
  if (p[0] === "aviso" && p[1]) return { t: "aviso", titulo: p[1], corpo: p[2] ?? "" };
  if (p[0] !== "e" || p.length < 10) return null;
  const n = [p[1], p[2], p[3], p[5], p[6]].map(Number);
  if (p.slice(1, 7).some((v) => v === "") || n.some((v) => !Number.isFinite(v))) return null;
  return {
    t: "estado",
    estado: { x: n[0] / 100, y: n[1] / 100, giro: n[2], aereo: p[4] === "1", hora: n[3] / 60, nivel: n[4], loja: p[7], acao: p[8], perto: p[9], velocidade: (Number(p[10]) || 0) * 0.036, movimento: MOVIMENTOS[Number(p[11])] ?? "a pe" },
  };
}
