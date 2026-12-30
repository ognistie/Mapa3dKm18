"""Lista todos os lotes que o gerador monta, sem gravar cenario: .cache/km18/lotes.json. blender -b --factory-startup --python scripts/unreal/lista_lotes.py"""
import os, sys, json; A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); os.environ["SO_LOTES"] = "1"
g = dict(__name__="__main__", __file__=A + "/trecho.py"); sys.argv = sys.argv[:1]
try: exec(compile(open(A + "/trecho.py", encoding="utf-8").read(), "trecho.py", "exec"), g)
except SystemExit: pass
S = []
for l in g["LOTES"]:
    k = l.get("local") or {}; S.append(dict(sid=l["sid"], q=[[round(float(v), 2) for v in p[:2]] for p in l["q"]], c=[round(float(v), 1) for v in l["c"][:2]], tipo=l.get("tipo"), pisos=l.get("pisos"), desenho=l.get("desenho"), malha=bool(l.get("hero")), marco=bool(l.get("marco")), rua=bool(l.get("fr")), bairro=bool(g["no_bairro"](l["c"])), planta=bool(l.get("planta")), detalhe=2 if l.get("hero") else 1 if g["no_bairro"](l["c"], 45) else 0, interior=l.get("explora") if "sala" in l else None, local=k.get("id"), associacao=k.get("associacao"), ref=(l.get("ref") or {}).get("id")))
os.makedirs(A + "/../../.cache/km18", exist_ok=True); json.dump(S, open(A + "/../../.cache/km18/lotes.json", "w", encoding="utf-8"), ensure_ascii=False); print("LOTES", len(S), "no bairro", sum(s["bairro"] for s in S))
