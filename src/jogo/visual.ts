/** Aparência do personagem. Os nomes das peças são os mesmos de unreal/KM18/Scripts/pessoas_guarda.py. */
export const CORPOS = { M1: "Mulher, magra", M2: "Mulher, encorpada", H1: "Homem, magro", H2: "Homem, encorpado" } as const;
export const CABELOS = { curto: "Curto", topete: "Topete", crespo: "Crespo", longo: "Longo", rabo: "Rabo de cavalo", coque: "Coque", trancas: "Tranças", raspado: "Raspado" } as const;
export const CIMAS = { camiseta: "Camiseta", regata: "Regata", polo: "Polo", camisa: "Camisa", manga_longa: "Manga longa", futebol: "De futebol", cropped: "Cropped", moletom: "Moletom", jaqueta: "Jaqueta", vestido: "Vestido" } as const;
export const BAIXOS = { jeans: "Jeans", social: "Calça social", jogger: "Jogger", legging: "Legging", bermuda: "Bermuda", short: "Short", saia: "Saia" } as const;
export const SAPATOS = { tenis: "Tênis", corrida: "De corrida", bota: "Bota", sapatilha: "Sapatilha", chinelo: "Chinelo" } as const;
export const CABECAS = { nada: "Nada", bone: "Boné", capacete: "Capacete", fone: "Fone" } as const;
export const ESTAMPAS = ["Lisa", "Listras", "Xadrez"] as const;
export const PELES = ["#cfa891", "#bd947d", "#a9826a", "#8d6a53", "#70513f", "#523a2f"];
export const PELOS: [string, string][] = [["#1a1716", "Preto"], ["#2f221a", "Castanho-escuro"], ["#4e3622", "Castanho"], ["#957245", "Loiro"], ["#868482", "Grisalho"], ["#7c3525", "Ruivo"]];
export const CORES: [string, string][] = [["#e6e2d8", "Branco"], ["#8b8f8e", "Cinza"], ["#26282b", "Preto"], ["#22324a", "Azul-marinho"], ["#3f6b93", "Azul"], ["#1f5a50", "Verde"], ["#6b7a3a", "Oliva"], ["#d8a531", "Amarelo"], ["#c5622b", "Laranja"], ["#a42a2a", "Vermelho"], ["#c77f8f", "Rosa"], ["#5d3f68", "Roxo"], ["#7a5a40", "Marrom"], ["#c3ab86", "Areia"]];

export interface Visual {
  corpo: keyof typeof CORPOS; pele: number; cabelo: keyof typeof CABELOS; pelo: number; barba: boolean;
  cima: keyof typeof CIMAS; cimaCor: number; cimaCor2: number; estampa: number;
  baixo: keyof typeof BAIXOS; baixoCor: number;
  pes: keyof typeof SAPATOS; pesCor: number;
  cabeca: keyof typeof CABECAS; cabecaCor: number; oculos: boolean; mochila: boolean; mochilaCor: number;
}
export const PADRAO: Visual = { corpo: "M1", pele: 3, cabelo: "rabo", pelo: 0, barba: false, cima: "camiseta", cimaCor: 5, cimaCor2: 0, estampa: 0, baixo: "jeans", baixoCor: 4, pes: "tenis", pesCor: 0, cabeca: "nada", cabecaCor: 2, oculos: false, mochila: false, mochilaCor: 3 };

const NOMES = { corpo: CORPOS, cabelo: CABELOS, cima: CIMAS, baixo: BAIXOS, pes: SAPATOS, cabeca: CABECAS };
const LISTAS = { pele: PELES, pelo: PELOS, cimaCor: CORES, cimaCor2: CORES, estampa: ESTAMPAS, baixoCor: CORES, pesCor: CORES, cabecaCor: CORES, mochilaCor: CORES };
export const homem = (v: Visual) => v.corpo[0] === "H";

/** Lê o que foi guardado no navegador; campo inválido volta ao padrão, sem perder os outros. */
export function leVisual(texto: string | null): Visual {
  const v = { ...PADRAO } as Record<string, unknown>;
  try {
    const p = (JSON.parse(texto ?? "{}") ?? {}) as Record<string, unknown>;
    for (const [k, o] of Object.entries(NOMES)) if (typeof p[k] === "string" && Object.hasOwn(o, p[k])) v[k] = p[k];
    for (const [k, l] of Object.entries(LISTAS)) if (Number.isInteger(p[k]) && (p[k] as number) >= 0 && (p[k] as number) < l.length) v[k] = p[k];
    for (const k of ["barba", "oculos", "mochila"]) if (typeof p[k] === "boolean") v[k] = p[k];
  } catch { /* texto corrompido: fica o padrão */ }
  return v as unknown as Visual;
}

/** "#rrggbb" em sRGB para o texto de cor linear que o Unreal lê. */
export function linear(hex: string): string {
  const c = [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16) / 255).map((s) => (s <= 0.04045 ? s / 12.92 : ((s + 0.055) / 1.055) ** 2.4));
  return `R=${c[0].toFixed(4)} G=${c[1].toFixed(4)} B=${c[2].toFixed(4)}`;
}
/** Ordem dos campos igual à de VESTE em pessoas_guarda.py. */
export function descreve(v: Visual): string {
  const cor = (i: number) => linear(CORES[i][0]);
  return [v.corpo, linear(PELES[v.pele]), v.cabelo, linear(PELOS[v.pelo][0]), v.cima, cor(v.cimaCor), cor(v.cimaCor2), v.estampa, v.cima === "vestido" ? "-" : v.baixo, cor(v.baixoCor), v.pes, cor(v.pesCor), cor(v.pesCor === 0 ? 1 : 0), v.cabeca === "nada" ? "-" : v.cabeca, cor(v.cabecaCor), v.oculos ? "oculos" : "-", v.mochila ? "mochila" : "-", cor(v.mochilaCor), v.barba && homem(v) ? 1 : 0].join(";");
}
export function sorteia(r: () => number = Math.random): Visual {
  const n = (k: number) => Math.floor(r() * k), um = <K extends string>(o: Record<K, unknown>) => { const l = Object.keys(o) as K[]; return l[n(l.length)]; };
  const corpo = um(CORPOS), h = corpo[0] === "H", cimaCor = n(CORES.length);
  const semVestido = Object.keys(CIMAS).filter((k) => !h || (k !== "vestido" && k !== "cropped")) as Visual["cima"][];
  const baixos = Object.keys(BAIXOS).filter((k) => !h || (k !== "saia" && k !== "legging")) as Visual["baixo"][];
  const sapatos = Object.keys(SAPATOS).filter((k) => !h || k !== "sapatilha") as Visual["pes"][];
  return { corpo, pele: n(PELES.length), cabelo: um(CABELOS), pelo: n(PELOS.length), barba: h && r() < 0.45, cima: semVestido[n(semVestido.length)], cimaCor, cimaCor2: (cimaCor + 1 + n(CORES.length - 1)) % CORES.length, estampa: r() < 0.6 ? 0 : 1 + n(2), baixo: baixos[n(baixos.length)], baixoCor: n(CORES.length), pes: sapatos[n(sapatos.length)], pesCor: n(CORES.length), cabeca: r() < 0.6 ? "nada" : um(CABECAS), cabecaCor: n(CORES.length), oculos: r() < 0.25, mochila: r() < 0.25, mochilaCor: n(CORES.length) };
}
const CHAVE = "km18.personagem";
export const carregaVisual = () => leVisual(localStorage.getItem(CHAVE));
export const guardaVisual = (v: Visual) => localStorage.setItem(CHAVE, JSON.stringify(v));
