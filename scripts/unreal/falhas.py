"""Varredura de falhas do bairro inteiro, sem gravar nada no cenario. Gera docs/falhas.json e um resumo na tela.
blender -b --factory-startup --python scripts/unreal/falhas.py [-- rotulo]
Reexecuta o gerador ate os edificios prontos e confere cada lote, vao, peca e trecho de calcada."""
import os, sys, math, json, collections
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); os.environ["SO_LOTES"] = "1"
rot = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "atual"
g = dict(__name__="__main__", __file__=os.path.join(AQUI, "trecho.py")); _arg = sys.argv; sys.argv = sys.argv[:1]
PAREDES = []                                                          # toda fachada de rua montada, com os vaos que recebeu
fonte = open(os.path.join(AQUI, "trecho.py"), encoding="utf-8").read().replace("def telhado(m, l, q,", "_fachada0 = fachada\ndef fachada(l, W, H, pisos, tipo, est, det):\n    n0 = len(INST); _fachada0(l, W, H, pisos, tipo, est, det); PAREDES_.append((l, W, tipo, H, pisos, INST[n0:], det))\ndef telhado(m, l, q,", 1)
g["PAREDES_"] = PAREDES
try: exec(compile(fonte, "trecho.py", "exec"), g)
except SystemExit: pass
sys.argv = _arg; LOTES, INST, G, S, sdf, setor, dono, no_bairro = (g[k] for k in ("LOTES", "INST", "G", "S", "sdf", "setor", "dono", "no_bairro")); F = []
def falha(tipo, x, y, lote=None, **k): F.append(dict(tipo=tipo, x=round(float(x), 1), y=round(float(y), 1), setor=setor(x, y), lote=lote, **k))
def larg(n):
    try: return int(n.rsplit("_", 1)[1].split("x")[0]) / 100
    except (ValueError, IndexError): return None
for l, W, tipo, H, pisos, pecas, det in PAREDES:
    if not det or not no_bairro(l["c"]): continue
    x, y = W.P(W.l / 2, 0)[:2]; portas = [v for v in W.v if v[2] < .3 and v[3] - v[2] > 1.9]
    if W.l >= 2 and not W.v and not getattr(W, "cega", False): falha("fachada sem porta nem janela", x, y, l["sid"], largura=round(W.l, 1))
    for i, a in enumerate(W.v):
        if a[0] < -.02 or a[1] > W.l + .02: falha("vao maior que a parede", x, y, l["sid"], sobra=round(max(-a[0], a[1] - W.l), 2))
        if a[3] > H + .9: falha("vao acima do telhado", x, y, l["sid"])
        if any(min(a[1], b[1]) - max(a[0], b[0]) > .05 and min(a[3], b[3]) - max(a[2], b[2]) > .05 for b in W.v[:i]): falha("vaos sobrepostos", x, y, l["sid"])
    for v in portas:                                                  # soleira contra a calcada em frente
        p = W.P((v[0] + v[1]) / 2, v[2], .6); d = float(sdf([p[:2]])[0])
        if d < S + .8:
            k = p[2] - (G(*p[:2]) + .15)
            if k > .45 and not (l.get("degraus") and k < 1.35): falha("porta alta demais para a calcada", *p[:2], l["sid"], degrau=round(k, 2))
            elif k < -.12: falha("porta enterrada", *p[:2], l["sid"], degrau=round(k, 2))
SEMP = {l["id"] for l, W, *_ in PAREDES if any(v[2] < .3 and v[3] - v[2] > 1.9 for v in W.v)}
for l in LOTES:
    if not no_bairro(l["c"]) or l.get("marco"): continue
    x, y = l["c"]
    if l["fr"] and l["id"] not in SEMP: falha("construcao de rua sem nenhuma porta", x, y, l["sid"], area=round(l["a"]))
    bb = g["retangulo"](l["q"]); w = min(bb[3] - bb[2], bb[5] - bb[4])
    if w < 2.2: falha("construcao estreita demais", x, y, l["sid"], largura=round(w, 2))
    d = sdf(g["borda"](l["q"]))                                       # o contorno inteiro: olhar so os cantos deixava passar casa no meio da rua
    if float(min(d)) < S - .15: falha("construcao sobre a calcada", x, y, l["sid"], invade=round(S - float(min(d)), 2))
    for o in {id(k): k for p in l["q"] for k in g["GR"].get((int(p[0] // 20), int(p[1] // 20)), ())}.values():
        if o["id"] < l["id"]:
            a = l["bb"]; b = o["bb"]
            if a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]:
                n = sum(g["dentro"]((l["c"][0] + (p[0] - l["c"][0]) * .9, l["c"][1] + (p[1] - l["c"][1]) * .9), o["q"]) for p in l["q"])
                if n: falha("construcoes sobrepostas", x, y, l["sid"], outra=o["sid"])
# repeticao: vizinhos de testada com a mesma aparencia
def ass(l): e = l["est"]; return (l["tipo"], l["pisos"], tuple(round(k, 2) for k in e["cor"]), e["jan"], e["balcao"], e["muretado"], tuple(l.get("assinatura", ())))
Q = collections.defaultdict(list)
for l in LOTES:
    if l["fr"] and no_bairro(l["c"]) and "est" in l: Q[(int(l["c"][0] // 60), int(l["c"][1] // 60))].append(l)
for v in Q.values():
    c = collections.Counter(ass(l) for l in v)
    for k, n in c.items():
        if n > 1: l = next(l for l in v if ass(l) == k); falha("aparencia repetida na quadra", *l["c"], l["sid"], vezes=n)
# calcada: pecas do cenario final que fecham a passagem
lay = os.path.join(AQUI, "../../art/unreal/layout.json"); RAIO = dict(SM_Carro=.95, SM_Moto=.45, SM_Poste=.2, SM_Banca=1.1, SM_Lixeira=.3, SM_Orelhao=.4, SM_Placa=.06, SM_Banco=.4, SM_Paraciclo=.5)
for e in json.load(open(lay, encoding="utf-8"))["instancias"]:
    if not e[0].startswith(("SM_Carro", "SM_Moto")) or not no_bairro(e[1:3]): continue
    m = 1.95 if "Carro" in e[0] else .8; a = math.radians(e[4]); P = [(e[1] + math.cos(a) * k, e[2] + math.sin(a) * k) for k in (-m, 0, m)]; d = [float(k) for k in sdf(P)]
    if any(.35 < k < S - .3 for k in d): falha("veiculo sobre a calcada", *e[1:3], peca=e[0])
    if any(dono(p) and dono(p).get("desenho") not in g["COM_CARRO"] for p in P): falha("veiculo dentro de construcao", *e[1:3], peca=e[0])
C = collections.Counter(f["tipo"] for f in F); arq = os.path.join(AQUI, "../../docs/falhas.json"); R = json.load(open(arq, encoding="utf-8")) if os.path.exists(arq) else {}
por = collections.Counter(f["setor"] for f in F); R[rot] = dict(total=len(F), por_tipo=dict(C.most_common()), por_setor=dict(sorted(por.items())), exemplos={t: [f for f in F if f["tipo"] == t][:12] for t in C})
json.dump(R, open(arq, "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1); json.dump(F, open(os.path.join(AQUI, f"../../.cache/km18/falhas-{rot}.json"), "w", encoding="utf-8"), ensure_ascii=False)
print("FALHAS", len(F)); [print(f"{n:6d}  {t}") for t, n in C.most_common()]
