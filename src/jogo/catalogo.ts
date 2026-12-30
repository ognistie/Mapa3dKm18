export interface Fonte { nome: string; url: string; data: string | null; licenca: string | null }
export interface Local {
  id: string;
  nome: string;
  grupo: string;
  tipo: string;
  endereco: string | null;
  at: [number, number];
  telefone: string | null;
  site: string | null;
  redes: string[];
  horario: { texto: string; fonte: string } | null;
  estado: "confirmado" | "provavel" | "a-verificar" | "divergente";
  /** última prova de que o lugar funcionava */
  evidencia?: { data: string | null; tipo: string } | null;
  nota?: string;
  interior?: string;
  /** nomes que outras bases usam para o mesmo lugar */
  outrosNomes?: string[];
  /** fachada conferida em imagem de rua: o que foi visto e o que foi criado para o jogo */
  referencia?: { unidade: string; visual: string; vista: string | null; observado: string[]; ilustrativo: string[]; conflitos: string[] };
  /** dados oficiais do transporte; valor nulo aparece como indisponível, com o motivo */
  transporte?: { item: string; valor: string | null; motivo?: string }[];
  fontes: Fonte[];
}
export interface Rua { nome: string; at: [number, number]; linhas: [number, number][][] }
export interface Catalogo {
  consulta: string;
  aviso: string;
  recorte: { metros: [number, number, number, number]; limite: [number, number][] };
  ruas: Rua[];
  locais: Local[];
}
export type Achado = { t: "local"; local: Local } | { t: "rua"; rua: Rua };

export const ESTADO: Record<Local["estado"], string> = {
  confirmado: "Confirmado",
  provavel: "Provável",
  "a-verificar": "A verificar",
  divergente: "Fontes divergem",
};
export const simples = (s: string) => s.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();

/** Busca por nome, tipo, grupo e endereço. Começo do nome vale mais; no empate, o mais perto vem antes. */
export function busca(c: Catalogo, termo: string, grupo: string | null, perto: [number, number], limite = 40): Achado[] {
  const p = simples(termo).split(/\s+/).filter(Boolean);
  const dist = (a: [number, number]) => Math.hypot(a[0] - perto[0], a[1] - perto[1]);
  const nota = (nome: string, resto: string) => {
    const n = simples(nome), r = simples(resto);
    if (!p.every((w) => n.includes(w) || r.includes(w))) return null;
    return p.length === 0 ? 2 : n.startsWith(p[0]) ? (resto.includes("Transporte") ? -1 : 0) : p.every((w) => n.includes(w)) ? 1 : 2;
  };
  const L: { a: Achado; n: number; d: number }[] = [];
  if (!grupo || grupo === "Ruas")
    for (const rua of c.ruas) {
      const n = nota(rua.nome, "rua avenida");
      if (n !== null && (p.length || grupo)) L.push({ a: { t: "rua", rua }, n, d: dist(rua.at) });
    }
  if (grupo !== "Ruas")
    for (const local of c.locais) {
      if (grupo && local.grupo !== grupo) continue;
      const n = nota(local.nome, `${local.tipo} ${local.outrosNomes?.join(" ") ?? ""} ${local.grupo} ${local.endereco ?? ""}`);
      if (n !== null) L.push({ a: { t: "local", local }, n, d: dist(local.at) });
    }
  return L.sort((x, y) => x.n - y.n || x.d - y.d).slice(0, limite).map((x) => x.a);
}

export function ruaMaisProxima(ruas: Rua[], x: number, y: number): { nome: string; metros: number } | null {
  let melhor: { nome: string; metros: number } | null = null;
  for (const r of ruas)
    for (const l of r.linhas)
      for (let i = 1; i < l.length; i++) {
        const [ax, ay] = l[i - 1], [bx, by] = l[i], dx = bx - ax, dy = by - ay;
        const t = Math.max(0, Math.min(1, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy || 1)));
        const m = Math.hypot(ax + t * dx - x, ay + t * dy - y);
        if (!melhor || m < melhor.metros) melhor = { nome: r.nome, metros: m };
      }
  return melhor;
}
export const data = (d: string | null) => (d ? d.slice(0, 10).split("-").reverse().join("/") : "sem data");
