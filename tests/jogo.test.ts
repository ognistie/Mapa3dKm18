import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { busca, ruaMaisProxima, type Catalogo } from "../src/jogo/catalogo";
import { escreve, le } from "../src/jogo/ponte";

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
  it("acha comércio, rua e transporte sem depender de acento", () => {
    const nomes = (t: string, g: string | null = null) => busca(c, t, g, [0, 0]).map((a) => (a.t === "rua" ? a.rua.nome : a.local.nome));
    expect(nomes("legiao")[0]).toBe("Legião Rock'n Beer");
    expect(nomes("olavo bilac")).toContain("Avenida Olavo Bilac");
    expect(nomes("estacao")[0]).toBe("Estação Comandante Sampaio");
    expect(nomes("", "Transporte")).toHaveLength(2);
    expect(nomes("xyzxyz")).toEqual([]);
  });
  it("reconhece a rua em que o jogador está", () => {
    expect(ruaMaisProxima(c.ruas, -60, 27)?.nome).toBe("Avenida Olavo Bilac");
  });
});
