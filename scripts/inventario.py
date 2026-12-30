"""Inventario do bairro: uma linha por unidade, com o que foi pesquisado, modelado, integrado e validado, e a comparacao com a planta por setor.
Uso: python scripts/inventario.py (numpy, opencv, pillow). Antes: blender -b --factory-startup --python scripts/unreal/lista_lotes.py
Gera docs/inventario.csv, docs/inventario.md e docs/imagens/inventario.png. Estado no jogo: art/unreal/estado-unreal.json, atualizado a mao depois de importar e visitar."""
import csv, collections, hashlib, json, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); ler = lambda f: json.load(open(f"{R}/{f}", encoding="utf-8")); lotes = [l for l in ler(".cache/km18/lotes.json") if l["bairro"]]; C = ler("public/data/catalogo.json"); REF = {u["id"]: u for u in ler("art/unreal/referencias.json")["unidades"]}
EST = ler("art/unreal/estado-unreal.json"); LAY = open(f"{R}/art/unreal/layout.json", "rb").read().replace(b"\r\n", b"\n"); importado = EST["layout"] == hashlib.sha256(LAY).hexdigest(); LOC = {i: l for l in C["locais"] for i in (l["id"], *l.get("outrosIds", []))}
SEG = [(np.array(a), np.array(b), r["nome"]) for r in C["ruas"] for l in r["linhas"] for a, b in zip(l, l[1:]) if a != b]; A, B = np.array([s[0] for s in SEG], float), np.array([s[1] for s in SEG], float)
def rua(p): d = B - A; t = np.clip(((np.array(p) - A) * d).sum(1) / (d * d).sum(1), 0, 1); k = np.hypot(*(A + d * t[:, None] - p).T); i = int(k.argmin()); return SEG[i][2] if k[i] < 45 else ""
linhas = []; usados = set()
for l in lotes:
    u, c = REF.get(l["ref"]), LOC.get(l["local"]); [usados.add(LOC[i]["id"]) for i in ([l["local"]] if c else []) + (u or {}).get("catalogo", []) if i in LOC]; vista = u and u["situacao"]["visual"] in ("observada", "parcial")
    pend = "" if vista else "fachada sem imagem de referencia" if c or u else "uso e fachada nao pesquisados"
    if not l["planta"] and not u and not l["marco"]: pend += "; contorno so de satelite"
    linhas.append(dict(unidade=l["sid"], setor=l["sid"][:2], x=l["c"][0], y=l["c"][1], rua=rua(l["c"]) if l["rua"] else "", acesso="rua" if l["rua"] else "fundos", estabelecimento=c["nome"] if c else u["nome"] if u else "", endereco=(c or {}).get("endereco") or (u or {}).get("endereco") or "",
        contorno="conferido" if u or l["marco"] else "planta" if l["planta"] else "satelite", pesquisada="vista em imagem de rua" if vista else "base publica" if c or u else "so contorno", imagem=max((f.get("imagem") or "" for f in u["fontes"]), default="") if u else "",
        modelada="desenho proprio" if u and u.get("desenho") else "modelo do kit, provisorio" if l["detalhe"] else "volume simples", interior="ilustrativo" if l["interior"] else "", integrada="sim" if importado else "gerada, falta importar", validada=EST["validadas"].get(l["sid"], ""), pendencia=pend))
linhas.sort(key=lambda q: (q["setor"], q["rua"], q["unidade"]))
with open(f"{R}/docs/inventario.csv", "w", encoding="utf-8-sig", newline="") as f: w = csv.DictWriter(f, linhas[0], delimiter=";", lineterminator="\n"); w.writeheader(); w.writerows(linhas)
# comparacao com a planta, em celulas de 50 cm
K = 2; X0, Y0, X1, Y1 = -1330, -370, 590, 860; px = lambda q: np.round((np.array(q) - (X0, Y1)) * (K, -K) * 16).astype(np.int32)
def pinta(qs): m = np.zeros(((Y1 - Y0) * K, (X1 - X0) * K), np.uint8); [cv2.fillPoly(m, [px(q)], 1, cv2.LINE_8, 4) for q in qs]; return m
PL = ler("art/unreal/planta-lotes.json")["lotes"]; mp, mj = pinta(PL), pinta(l["q"] for l in lotes); AX0, AY0 = ler("art/unreal/layout.json")["area"][:2]; S = collections.defaultdict(list); [S[q["setor"]].append(q) for q in linhas]
def recorte(m, s): x, y = AX0 + 262.5 * "ABCDEFGH".index(s[0]), AY0 + 247.5 * (int(s[1]) - 1); a, b = np.clip([(x - X0) * K, (x + 262.5 - X0) * K], 0, m.shape[1]).astype(int); c, d = np.clip([(Y1 - y - 247.5) * K, (Y1 - y) * K], 0, m.shape[0]).astype(int); return m[c:d, a:b]
n = lambda L, k, v: sum(q[k] == v for q in L); pc = lambda a, b: f"{round(100 * a / b)}%" if b else "-"
def linha(nome, L, a, b): return f'| {nome} | {len(L)} | {pc(sum(q["contorno"] != "satelite" for q in L), len(L))} | {pc(int((a & b).sum()), int(a.sum()))} | {sum(q["estabelecimento"] != "" for q in L)} | {n(L, "pesquisada", "vista em imagem de rua")} | {n(L, "modelada", "desenho proprio")} | {n(L, "integrada", "sim")} | {sum(q["validada"] != "" for q in L)} |'
fora = [l for l in C["locais"] if l["grupo"] != "Transporte" and l["id"] not in usados]
t = ["# Inventário do bairro", "", "Gerado por `scripts/inventario.py`. A lista completa, com uma linha por unidade, está em `docs/inventario.csv`.", "",
     "- **Contorno pela planta**: a divisão do lote veio da planta fornecida (`km18.pdf`). Data e autoria da folha não foram confirmadas, e as medidas são estimativas. O restante vem de satélite.", "- **Área da planta coberta**: parte da área construída na planta que tem construção no jogo.", "- **Vista em imagem de rua**: fachada conferida só por consulta. Nenhuma imagem foi copiada.", "- **Integrada**: já está no mapa do Unreal. **Validada**: alguém visitou a unidade dentro do jogo e registrou.",
     "- As demais fachadas usam modelos do kit e são **provisórias**: não representam a construção real.", "", "| Setor | Unidades | Contorno pela planta ou conferido | Área da planta coberta | Com estabelecimento | Vistas em imagem de rua | Desenho próprio | Integradas | Validadas |", "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
t += [linha(s, S[s], recorte(mp, s), recorte(mj, s)) for s in sorted(S)] + [linha("**Total**", linhas, mp, mj), "", "![Mapa do inventário](imagens/inventario.png)", "", "## Estabelecimentos sem lote", "", f"{len(fora)} registros das bases públicas não têm lote no jogo: a coordenada não permite escolher uma construção com segurança, ou o ramo não tem loja de rua. Continuam na busca, na posição da fonte.", ""]
g = collections.Counter(l["grupo"] for l in fora); t += ["| Grupo | Sem lote |", "| --- | ---: |"] + [f"| {k} | {v} |" for k, v in g.most_common()]
open(f"{R}/docs/inventario.md", "w", encoding="utf-8", newline="\n").write("\n".join(t) + "\n")
E_ = 1; im = Image.new("RGB", ((X1 - X0) * E_, (Y1 - Y0) * E_ + 90), "#f6f3ea"); D = ImageDraw.Draw(im); COR = {"vista em imagem de rua": "#b3452f", "base publica": "#d99a2b", "so contorno": "#9fb7a3"}; por = {q["unidade"]: q for q in linhas}
for l in lotes: q = por[l["sid"]]; D.polygon([((x - X0) * E_, (Y1 - y) * E_) for x, y in l["q"]], fill=COR[q["pesquisada"]] if q["contorno"] != "satelite" or q["pesquisada"] != "so contorno" else "#cfd3cf", outline="#5c645e")
F = ImageFont.truetype("segoeui.ttf", 20); x = 30
for c, s in (("#b3452f", "Vista em imagem de rua"), ("#d99a2b", "Estabelecimento nas bases públicas"), ("#9fb7a3", "Contorno da planta, sem pesquisa"), ("#cfd3cf", "Contorno só de satélite")): D.rectangle((x, im.height - 42, x + 22, im.height - 20), fill=c, outline="#5c645e"); D.text((x + 32, im.height - 46), s, "#1b2421", F); x += 60 + int(D.textlength(s, F))
im.quantize(32).save(f"{R}/docs/imagens/inventario.png", optimize=True); print(t[t.index("## Estabelecimentos sem lote") - 4], "sem lote", len(fora), "importado", importado)
