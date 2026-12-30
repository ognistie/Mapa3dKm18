import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { ficouLiso } from "../src/jogo/abertura";
import { busca, ruaMaisProxima, type Catalogo } from "../src/jogo/catalogo";
import { escreve, le } from "../src/jogo/ponte";
import { lePreferencias } from "../src/jogo/preferencias";
import { BAIXOS, CIMAS, descreve, leVisual, PADRAO, SAPATOS, sorteia } from "../src/jogo/visual";

const c: Catalogo = JSON.parse(readFileSync("public/data/catalogo.json", "utf8"));
const layout = JSON.parse(readFileSync("art/unreal/layout.json", "utf8"));

describe("ponte entre o site e o Unreal", () => {
  it("escreve comandos no formato lido por 05_controle.py", () => {
    expect(escreve({ t: "ir", id: "osm-node-1" })).toBe("ir|osm-node-1");
    expect(escreve({ t: "sel", id: null })).toBe("sel|");
    expect(escreve({ t: "modo", aereo: true })).toBe("modo|aereo");
    expect(escreve({ t: "ver", x: -83.44, y: 2 })).toBe("ver|-83.4|2.0");
  });
  it("lê o estado e ignora mensagens incompletas", () => {
    const m = le("e|-4250|2430|176|0|936|1|loja-1|Abrir geladeira||120");
    expect(m).toMatchObject({ t: "estado", estado: { x: -42.5, y: 24.3, aereo: false, hora: 15.6, loja: "loja-1", acao: "Abrir geladeira", perto: "" } });
    for (const ruim of ["", "e|1|2", "e|a|2|3|0|5|1||||0", "outra|1", "e||2|3|0|5|1||||0"]) expect(le(ruim)).toBeNull();
    expect(le("sel|")).toEqual({ t: "sel", id: null });
  });
  it("lê a bicicleta em km/h e aceita mensagens da versão anterior", () => {
    expect(le("e|0|0|0|0|936|1||Descer da bicicleta||430|2")).toMatchObject({ estado: { movimento: "pedalando", velocidade: expect.closeTo(15.48, 5) } });
    expect(le("e|0|0|0|0|936|1|loja-1|Levantar||0|4")).toMatchObject({ estado: { movimento: "sentado", acao: "Levantar" } });
    expect(le("e|0|0|0|0|936|1||||210")).toMatchObject({ estado: { movimento: "a pe" } });
    expect(escreve({ t: "sens", valor: 1.25 })).toBe("sens|1.25");
    expect(escreve({ t: "calma", ligada: true })).toBe("calma|1"); expect(escreve({ t: "som", ligado: false })).toBe("som|0");
  });
  it("descarta preferências inválidas", () => {
    expect(lePreferencias('{"sensibilidade":9,"calma":"sim"}')).toEqual({ sensibilidade: 1, calma: false, ajudaVista: false, som: true });
    expect(lePreferencias("{quebrado")).toMatchObject({ sensibilidade: 1 });
    expect(lePreferencias('{"sensibilidade":0.6,"calma":true}')).toMatchObject({ sensibilidade: 0.6, calma: true, som: true });
  });
});

describe("abertura do jogo", () => {
  const corre = (de: number, n: number, passo = 17) => Array.from({ length: n }, (_, i) => de + i * passo);
  it("espera o vídeo passar quase um segundo sem trancos", () => {
    expect(ficouLiso([])).toBeNull();
    expect(ficouLiso(corre(0, 30))).toBeNull();
    expect(ficouLiso(corre(0, 60))).toBe(901);
    // um tranco de 350 ms recomeça a contagem
    const q = [...corre(0, 40), ...corre(39 * 17 + 350, 60)];
    expect(ficouLiso(q)).toBe(39 * 17 + 350 + 901);
  });
});

describe("catálogo do recorte", () => {
  it("tem ids únicos, posição no recorte e fonte em todos os registros", () => {
    expect(new Set(c.locais.map((l) => l.id)).size).toBe(c.locais.length);
    const [o, s, l, n] = c.recorte.metros;
    for (const q of c.locais) {
      expect(q.fontes.length, q.nome).toBeGreaterThan(0);
      expect(q.at[0] > o && q.at[0] < l && q.at[1] > s && q.at[1] < n, q.nome).toBe(true);
      if (q.horario) expect(q.horario.fonte, q.nome).toBeTruthy();
      if (q.site) expect(q.site).toMatch(/^https?:\/\//);
    }
  });
  it("usa os mesmos ids do cenário gerado para o Unreal", () => {
    const ids = (l: { id: string }[]) => l.map((x) => x.id).sort();
    expect(ids(layout.locais)).toEqual(ids(c.locais));
    expect(ids(layout.interiores)).toEqual(ids(c.locais.filter((l) => l.interior)));
  });
  it("cadastro de referências separa o que foi visto do que foi criado", () => {
    const r = JSON.parse(readFileSync("art/unreal/referencias.json", "utf8")).unidades as { id: string; catalogo: string[]; situacao: Record<string, string>; fontes: { nome: string; imagem?: string; consulta?: string }[]; observado: string[]; ilustrativo: string[]; conflitos: string[]; desenho?: string }[];
    const todos = new Set(c.locais.flatMap((l) => [l.id, ...((l as { outrosIds?: string[] }).outrosIds ?? [])]));
    expect(new Set(r.map((u) => u.id)).size).toBe(r.length);
    for (const u of r) {
      for (const id of u.catalogo) expect(todos.has(id), `${u.id} ${id}`).toBe(true);
      expect(Object.keys(u.situacao).sort()).toEqual(["cadastral", "operacional", "visual"]);
      if (u.situacao.visual === "observada") {
        expect(u.observado.length, u.id).toBeGreaterThan(0);
        expect(u.fontes.some((f) => /^\d{4}-\d\d$/.test(f.imagem ?? "")), u.id).toBe(true);
      }
      if (/não (confirmada|consultada)/.test(u.situacao.visual)) expect(u.conflitos.length, u.id).toBeGreaterThan(0);
      expect(u.situacao.operacional).not.toBe("aberto");
    }
  });
  it("a B2 é loja de roupas e continua encontrada pelo nome da base", () => {
    const b2 = busca(c, "surf shop", null, [0, 0])[0];
    expect(b2.t === "local" && [b2.local.nome, b2.local.tipo, b2.local.interior]).toEqual(["B2 Outlet", "Roupas", "roupas"]);
  });
  it("cobre o bairro em setores estáveis, com limite, bicicletas e circuitos", () => {
    expect(layout.setores).toHaveLength(48);
    expect(new Set(layout.lotes.map((l: { sid: string }) => l.sid)).size).toBe(layout.lotes.length);
    expect(new Set(layout.bicicletas.map((b: { id: string }) => b.id)).size).toBe(layout.bicicletas.length);
    expect(layout.bicicletas.length).toBeGreaterThan(15);
    expect(layout.cerca.length).toBeGreaterThan(8);
    expect(layout.rotas.length).toBeGreaterThan(2);
  });
  it("acha comércio, rua e transporte sem depender de acento", () => {
    const nomes = (t: string, g: string | null = null) => busca(c, t, g, [0, 0]).map((a) => (a.t === "rua" ? a.rua.nome : a.local.nome));
    expect(nomes("legiao")[0]).toBe("Legião Rock'n Beer");
    expect(nomes("olavo bilac")).toContain("Avenida Olavo Bilac");
    expect(nomes("estacao")[0]).toBe("Estação Comandante Sampaio");
    expect(nomes("", "Transporte")).toHaveLength(2);
    expect(nomes("xyzxyz")).toEqual([]);
  });
  it("diz o que falta no transporte em vez de inventar horário", () => {
    const t = c.locais.filter((l) => l.grupo === "Transporte");
    for (const l of t) {
      expect(l.horario).toBeNull();
      const vazios = l.transporte!.filter((i) => i.valor === null);
      expect(vazios.length).toBeGreaterThan(0);
      expect(vazios.every((i) => i.motivo)).toBe(true);
      expect(l.transporte!.some((i) => /\d{1,2}[h:]\d{2}/.test(i.valor ?? ""))).toBe(false);
    }
  });
  it("reconhece a rua em que o jogador está", () => {
    expect(ruaMaisProxima(c.ruas, -60, 27)?.nome).toBe("Avenida Olavo Bilac");
  });
});

describe("personagem", () => {
  it("guarda e recupera a aparência, trocando só o que veio inválido", () => {
    const v = { ...PADRAO, cima: "jaqueta" as const, cimaCor: 9, oculos: true };
    expect(leVisual(JSON.stringify(v))).toEqual(v);
    expect(leVisual('{"cima":"armadura","pele":99,"baixo":"saia"}')).toEqual({ ...PADRAO, baixo: "saia" });
    for (const t of [null, "{", "null", "3"]) expect(leVisual(t)).toEqual(PADRAO);
  });
  it("descreve 19 campos na ordem lida pelo Unreal, sem separadores da ponte", () => {
    const t = descreve({ ...PADRAO, corpo: "H1", barba: true, mochila: true });
    const p = t.split(";");
    expect(p).toHaveLength(19);
    expect([p[0], p[4], p[8], p[10], p[16], p[18]]).toEqual(["H1", "camiseta", "jeans", "tenis", "mochila", "1"]);
    expect(p[1]).toMatch(/^R=[\d.]+ G=[\d.]+ B=[\d.]+$/);
    expect(t).not.toContain("|");
    expect(descreve({ ...PADRAO, cima: "vestido" }).split(";")[8]).toBe("-");
  });
  it("só sorteia peças que existem no guarda-roupa do jogo", () => {
    const py = readFileSync("unreal/KM18/Scripts/pessoas_guarda.py", "utf8");
    for (const k of [...Object.keys(CIMAS), ...Object.keys(BAIXOS), ...Object.keys(SAPATOS)]) expect(py).toContain(`"${k}"`);
    for (let i = 0; i < 300; i++) { const v = sorteia(); expect(leVisual(JSON.stringify(v))).toEqual(v); }
  });
});
