"""Conferencia sem gravar nada: quantos lotes por nivel, desenho e tipo, triangulos e vizinhos repetidos. blender -b --python estat_lotes.py"""
import os, sys, math, collections as K; A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); os.environ["SO_LOTES"] = "1"
g = dict(__name__="__main__", __file__=A + "/trecho.py"); sys.argv = sys.argv[:1]
try: exec(compile(open(A + "/trecho.py", encoding="utf-8").read(), "trecho.py", "exec"), g)
except SystemExit: pass
tri = lambda m: sum(len(f) - 2 for f in m.f); L = [l for l in g["LOTES"] if "tipo" in l]; nivel = lambda l: 2 if l["hero"] else 1 if g["no_bairro"](l["c"], 45) else 0
print("letras", sum(tri(m) for m in g["LETRAS"].values())); H = g["HEROIS"]; d = [(tri(m), l) for l, m in H]
print("herois", len(H), "tris", sum(t for t, _ in d), "com desenho", sum(1 for _, l in d if l.get("desenho")), sum(t for t, l in d if l.get("desenho"))); print("setores", len(g["TILES"]), "tris", sum(tri(m) for m in g["TILES"].values()), {k: tri(m) // 1000 for k, m in sorted(g["TILES"].items())})
for n in (2, 1, 0): print("nivel", n, K.Counter(l["tipo"] for l in L if nivel(l) == n), "frente>=2,9", sum(1 for l in L if nivel(l) == n and l["fr"] and max(f[1] for f in l["fr"]) >= 2.9), "com nome", sum("local" in l for l in L if nivel(l) == n))
print("tipos com nome", K.Counter((l["local"].get("tipo"), nivel(l)) for l in L if "local" in l).most_common()); print("desenhos", K.Counter(l["desenho"] for l in L if l.get("desenho")).most_common())
print("mais pesados", [(t, l.get("desenho"), l["sid"]) for t, l in sorted(d, key=lambda x: -x[0])[:12]]); P = [l for l in L if l.get("desenho")]; C = {}
for l in P: C.setdefault((int(l["c"][0] // 30), int(l["c"][1] // 30)), []).append(l)
viz = [(a["sid"], b["sid"], a["desenho"]) for a in P for i in (-1, 0, 1) for j in (-1, 0, 1) for b in C.get((int(a["c"][0] // 30) + i, int(a["c"][1] // 30) + j), ()) if a["id"] < b["id"] and math.dist(a["c"], b["c"]) < 15 and a["desenho"] == b["desenho"]]
print("vizinhos (<15 m) com o mesmo desenho", len(viz), viz); s = K.Counter((int(l["c"][0] // 60), int(l["c"][1] // 60), l.get("assinatura", l["id"])) for l in P); print("assinatura repetida na mesma quadra", sum(v - 1 for v in s.values() if v > 1), "assinaturas distintas", len({l.get("assinatura", l["id"]) for l in P}), "de", len(P))
