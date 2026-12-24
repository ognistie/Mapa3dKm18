"""Desenha docs/recorte.svg: contorno do bairro, setores com cobertura, limite navegavel, ferrovia, lojas e bicicletas; atualiza a tabela de cobertura em docs/cobertura.md. Uso: python scripts/recorte.py"""
import json, os
from html import escape
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); L_ = lambda p: json.load(open(f"{R}/{p}", encoding="utf-8")); C, F, J = L_("public/data/catalogo.json"), L_("art/unreal/ferrovia.json"), L_("art/unreal/layout.json")
O, S, L, N = J["area"]; M = 40; K = .8; X = lambda x: round((x - O) * K + M, 1); Y = lambda y: round((N - y) * K + M, 1); W, H = (L - O) * K + 2 * M, (N - S) * K + 2 * M + 96
P = lambda l: "M" + "L".join(f"{X(x)} {Y(y)}" for x, y in l); aut = [r for r in C["ruas"] if "Autonomistas" in r["nome"]]; o = []
o.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="Segoe UI, sans-serif" font-size="14"><rect width="{W}" height="{H}" fill="#f6f3ea"/><clipPath id="c"><rect x="{M}" y="{M}" width="{(L-O)*K}" height="{(N-S)*K}"/></clipPath><g clip-path="url(#c)">')
o.append(f'<path d="{P(C["recorte"]["limite"])}Z" fill="#e6ecdf"/>')
for a, b, c, d in ((-165, 185, 330, 335), (-320, 475, 360, 140)): o.append(f'<rect x="{X(a)}" y="{Y(b)}" width="{c*K}" height="{d*K}" fill="#f3dfb2" stroke="#b9812a" stroke-width="1.2"/>')
o += [f'<path d="{P(l)}" fill="none" stroke="{"#b3452f" if r in aut else "#a3aaa2"}" stroke-width="{5 if r in aut else 2.4}" stroke-linejoin="round"/>' for r in C["ruas"] for l in r["linhas"]]
o += [f'<path d="{P(t)}" fill="none" stroke="#7d8b91" stroke-width="1.6" stroke-dasharray="5 3"/>' for t in F["trilhos"]] + [f'<path d="{P(F["predio"])}Z" fill="#48708c"/>']
o.append(f'<path d="{P(J["cerca"])}Z" fill="none" stroke="#1b2421" stroke-width="2"/>')
for q in J["setores"]: x, y = X(q["x0"]), Y(q["y0"] + 247.5); o.append(f'<rect x="{x}" y="{y}" width="{262.5*K}" height="{247.5*K}" fill="none" stroke="#1b242138"/><text x="{x+6}" y="{y+17}" fill="#1b2421" font-weight="600">{q["id"]}</text>')
o += [f'<rect x="{X(b["x"])-3}" y="{Y(b["y"])-3}" width="6" height="6" fill="#2f7a57"/>' for b in J["bicicletas"]] + [f'<circle cx="{X(q["at"][0])}" cy="{Y(q["at"][1])}" r="4.5" fill="#1b2421"/>' for q in C["locais"] if q.get("interior")] + ["</g>"]
y = (N - S) * K + 2 * M + 4
for i, t in enumerate(("● loja em que dá para entrar    ■ bicicletas    Linha preta: até onde dá para andar", "Bege: um objeto por lote, com letreiro legível de perto. Verde-claro: contorno do Km 18 (IBGE, simplificado); fachadas completas em malhas por setor.", "Vermelho: Avenida dos Autonomistas. Tracejado: ferrovia. Vias: OpenStreetMap (ODbL).")): o.append(f'<text x="{M}" y="{y+22*i}" fill="#1b2421">{escape(t)}</text>')
open(f"{R}/docs/recorte.svg", "w", encoding="utf-8").write("\n".join(o) + "\n</svg>\n")
def nivel(q): return "sem edificação mapeada" if not q["lotes"] else "contexto, fora do bairro" if not q["no_bairro"] else "núcleo" if q["detalhados"] > 25 else "setor completo" if q["no_bairro"] > .6 * q["lotes"] else "borda do bairro"
REF = L_("art/unreal/referencias.json")["unidades"]                       # fachadas desenhadas a partir de imagem consultada
def onde(u): q = u["lote"]["poligono"] if "lote" in u else [[float(v) for v in u["existente"][3:].split("_")]] if "existente" in u else [[k["x"], k["y"]] for k in J["locais"] if k["id"] in u["catalogo"]][:1]; return q and [sum(p[i] for p in q) / len(q) for i in (0, 1)]
def setor(p): return next((q["id"] for q in J["setores"] if p and q["x0"] <= p[0] < q["x0"] + 262.5 and q["y0"] <= p[1] < q["y0"] + 247.5), "")
n_ref = {}
for u in REF:
    if u.get("desenho"): k = setor(onde(u)); n_ref[k] = n_ref.get(k, 0) + 1
t = ["# Cobertura por setor", "", "Gerado por `scripts/recorte.py` a partir de `art/unreal/layout.json`. Colunas A a H vão de oeste para leste; linhas 1 a 6, de sul para norte; cada setor mede 262,5 × 247,5 m.", "", "- **Núcleo**: parte dos lotes tem malha própria, letreiros legíveis e lojas com interior.", "- **Setor completo**: ruas, calçadas, postes, fachadas com vãos, portões, telhados e nomes de comércio da base; as fachadas são aproximações, não levantamento lote a lote.", "- **Borda** e **contexto**: volumes simples fora do contorno do bairro.", "", "| Setor | Lotes | No bairro | Malha própria | Com nome de comércio | Fachada por referência | Nível |", "| --- | ---: | ---: | ---: | ---: | ---: | --- |"]
t += [f'| {q["id"]} | {q["lotes"]} | {q["no_bairro"]} | {q["detalhados"]} | {q["locais"]} | {n_ref.get(q["id"], 0)} | {nivel(q)} |' for q in J["setores"]]; s = lambda k: sum(q[k] for q in J["setores"]); t.append(f'| **Total** | {s("lotes")} | {s("no_bairro")} | {s("detalhados")} | {s("locais")} | {sum(n_ref.values())} | |')
t += ["", "## Unidades conferidas uma a uma", "", "Fonte: `art/unreal/referencias.json`. **Observada** quer dizer vista em imagem de rua, só para consulta: nada foi copiado. A data é a da imagem, e a loja pode ter mudado depois. Nenhuma linha prova que a loja está aberta hoje.", "", "| Unidade | Setor | Cadastro | Fachada | Imagem | Dúvida em aberto |", "| --- | --- | --- | --- | --- | --- |"]
t += [f'| {u["nome"]} | {setor(onde(u)) or "não colocada"} | {u["situacao"]["cadastral"]} | {u["situacao"]["visual"]}{"" if u.get("desenho") else ", desenho genérico" if u["catalogo"] else ""} | {", ".join(sorted({f["imagem"] for f in u["fontes"] if f.get("imagem")})) or "nenhuma"} | {"; ".join(u["conflitos"]) or "nenhuma"} |' for u in REF]
open(f"{R}/docs/cobertura.md", "w", encoding="utf-8", newline="\n").write("\n".join(t) + "\n"); print(W, H, t[-1])
