"""Divisao de lotes tirada da planta do bairro (art/unreal/planta-lotes.json, feita por scripts/planta_lotes.py). Substitui a divisao sorteada; onde a planta nao tem contorno, fica o lote antigo."""
import json, math, os
ARQ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../art/unreal/planta-lotes.json")
def aplica(LOTES, UNID, ancoras, catalogo, g):
    dentro, area = g["dentro"], g["area"]; cen = lambda q: (sum(p[0] for p in q) / len(q), sum(p[1] for p in q) / len(q)); sid = lambda q: (lambda c: f"{g['setor'](*c)}-{round(c[0])}_{round(c[1])}")(cen(q)); caixa = lambda q: (min(p[0] for p in q), min(p[1] for p in q), max(p[0] for p in q), max(p[1] for p in q))
    # unidades conferidas, marcos e lojas com interior: o terreno ja foi visto numa imagem de rua e nao muda
    fixo = {s for u in UNID for s in (*u.get("tira", ()), *u.get("lote", {}).get("ocupa", ()), *([u["existente"]] if "existente" in u else ()))}; cel = lambda b: [(x, y) for x in range(int(b[0] // 25), int(b[2] // 25) + 1) for y in range(int(b[1] // 25), int(b[3] // 25) + 1)]
    ref = {i for u in UNID for i in u.get("catalogo", ())}
    for p in catalogo["locais"]:                                       # loja com interior fora do cadastro: guarda o lote cuja testada esta mais perto, para a sala continuar cabendo
        if p["id"] not in ancoras or ref & {p["id"], *p.get("outrosIds", [])}: continue
        def longe(l): f = [k for k in g["faces_rua"](l["q"])]; i = max(f, key=lambda k: k[1])[0]; a, b = l["q"][i], l["q"][(i + 1) % len(l["q"])]; return math.dist(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), p["at"])
        L = [l for l in LOTES if math.dist(cen(l["q"]), p["at"]) < 40 and not l.get("marco") and area(l["q"]) > 30 and g["faces_rua"](l["q"])]
        if L: l = min(L, key=longe); fixo.add(sid(l["q"])); print("planta: lote guardado para", p["nome"], sid(l["q"]))
    fica = [l for l in LOTES if l.get("marco") or sid(l["q"]) in fixo]; GF, GP = {}, {}; poli = [u["lote"]["poligono"] for u in UNID if "lote" in u]
    for q in [l["q"] for l in fica] + [[tuple(p) for p in q] for q in poli]: b = caixa(q); [GF.setdefault(c, []).append(q) for c in cel(b)]
    def amostra(q, n=6): b = caixa(q); P = [(b[0] + (b[2] - b[0]) * (i + .5) / n, b[1] + (b[3] - b[1]) * (j + .5) / n) for i in range(n) for j in range(n)]; P = [p for p in P if dentro(p, q)]; return P or [cen(q)]
    em = lambda p, G_: any(dentro(p, q) for q in G_.get((int(p[0] // 25), int(p[1] // 25)), ())); novos = []
    for k, q in enumerate(json.load(open(ARQ, encoding="utf-8"))["lotes"]):
        q = [tuple(p) for p in q]; P = amostra(q)
        if sum(em(p, GF) for p in P) > .25 * len(P): continue
        c = cen(q); novos.append(dict(q=q, fundo=not g["faces_rua"](q), hero=g["nucleo"](*c) or g["frente_est"](*c), id=20000 + k, planta=True)); [GP.setdefault(t, []).append(q) for t in cel(caixa(q))]
    resto = []; ids = {id(l) for l in fica}
    for l in LOTES:
        if id(l) in ids: continue
        P = amostra(l["q"])
        if sum(em(p, GP) for p in P) <= .5 * len(P): resto.append(l)
    print("planta: lotes", len(novos), "mantidos por conferencia", len(fica), "mantidos por falta de contorno", len(resto), "substituidos", len(LOTES) - len(fica) - len(resto)); LOTES[:] = fica + novos + resto
