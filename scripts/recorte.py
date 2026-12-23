"""Desenha docs/recorte.svg: o recorte do catálogo, a área detalhada, a ferrovia e as lojas exploráveis. Uso: python scripts/recorte.py"""
import json, os
from html import escape
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); C = json.load(open(f"{R}/public/data/catalogo.json", encoding="utf-8")); F = json.load(open(f"{R}/art/unreal/ferrovia.json", encoding="utf-8"))
O, S, L, N = C["recorte"]["metros"]; M = 30; X = lambda x: round(x - O + M, 1); Y = lambda y: round(N - y + M, 1); W, H = L - O + 2 * M, N - S + 2 * M + 96
P = lambda l: "M" + "L".join(f"{X(x)} {Y(y)}" for x, y in l)
o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="Segoe UI, sans-serif" font-size="13"><rect width="{W}" height="{H}" fill="#f6f3ea"/><clipPath id="c"><rect x="{M}" y="{M}" width="{L-O}" height="{N-S}"/></clipPath><g clip-path="url(#c)">']
aut = [r for r in C["ruas"] if "Autonomistas" in r["nome"]]; topo = max(y for r in aut for l in r["linhas"] for _, y in l)
o.append(f'<path d="{P(sorted((p for r in aut for l in r["linhas"] for p in l)))}L{X(L)} {Y(N)}L{X(O)} {Y(N)}Z" fill="#dfe9ee"/>')
o.append(f'<rect x="{X(-165)}" y="{Y(185)}" width="330" height="335" fill="#f3dfb2" stroke="#b9812a" stroke-width="1.5"/>')
o += [f'<path d="{P(t)}" fill="none" stroke="#7d8b91" stroke-width="1.6" stroke-dasharray="5 3"/>' for t in F["trilhos"]] + [f'<path d="{P(F["predio"])}Z" fill="#48708c"/>']
o += [f'<path d="{P(l)}" fill="none" stroke="{"#b3452f" if r in aut else "#9aa39c"}" stroke-width="{7 if r in aut else 4}" stroke-linejoin="round"/>' for r in C["ruas"] for l in r["linhas"]]
o += [f'<circle cx="{X(q["at"][0])}" cy="{Y(q["at"][1])}" r="5" fill="#1b2421"/>' for q in C["locais"] if q.get("interior")]
o.append(f'</g><rect x="{M}" y="{M}" width="{L-O}" height="{N-S}" fill="none" stroke="#1b2421" stroke-width="1.5"/>')
T = lambda x, y, t, a='fill="#1b2421"': o.append(f'<text x="{x}" y="{y}" {a}>{escape(t)}</text>')
T(X(-140), Y(505), "Estação Comandante Sampaio", 'font-weight="600"'); T(X(-405), Y(440), "Norte da Autonomistas: ferrovia e estação"); T(X(60), Y(topo) - 14, "Av. dos Autonomistas", 'fill="#b3452f" font-weight="600"'); T(X(-158), Y(170), "Área detalhada, com as seis lojas", 'font-weight="600"')
y = N - S + 2 * M + 6; T(M, y + 6, "● lojas em que dá para entrar"); T(M, y + 28, "Bege: fachadas, calçadas e comércio detalhados. Fora dela, os volumes são mais simples."); T(M, y + 50, "Azul: lado direito da Autonomistas para quem vai do Centro de Osasco a Barueri."); T(M, y + 72, "Vias e ferrovia: OpenStreetMap. Norte para cima; 1 unidade = 1 metro.", 'fill="#5d6863"')
open(f"{R}/docs/recorte.svg", "w", encoding="utf-8").write("\n".join(o) + "\n</svg>\n"); print(W, H, [r["nome"] for r in aut])
