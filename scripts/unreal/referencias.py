"""Unidades com fachada propria, desenhadas a partir de observacao. Cadastro e fontes: art/unreal/referencias.json (escrito a mao).
Nada aqui copia foto, textura ou malha: so volumes, cores e materiais descritos no cadastro. Eixos: os da Obra (u na frente, z acima do piso, d para fora)."""
import json, math, os, random
import numpy as np
from desenhos import Obra, andares, hx, BR, PT, CZ, UM, PI
ARQ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../art/unreal/referencias.json")
UNID = [u for u in json.load(open(ARQ, encoding="utf-8"))["unidades"] if u.get("desenho")]; LARANJA, VERM = hx("E8641B"), hx("B3201C")
# ---------------------------------------------------------------- terrenos
def _curva(q, canto, raio, n):
    """troca um canto por um arco; devolve o contorno e quantas faces curtas entraram"""
    P = [np.array(p, float) for p in q]; c, a, b = P[canto], P[canto - 1], P[(canto + 1) % len(P)]; p0, p1 = c + (a - c) * raio / math.dist(a, c), c + (b - c) * raio / math.dist(b, c)
    return [*map(tuple, P[:canto]), *[tuple((1 - t) ** 2 * p0 + 2 * t * (1 - t) * c + t * t * p1) for t in np.linspace(0, 1, n + 1)], *map(tuple, P[canto + 1:])]
def aplica(LOTES, sid):
    """Tira do parcelamento o que a unidade ocupa e poe o terreno dela. Os numeros de lote dos vizinhos nao mudam."""
    por = {}; [por.setdefault(sid(l), l) for l in LOTES]; fora = {s for u in UNID for s in (*u.get("tira", ()), *u.get("lote", {}).get("ocupa", ()))}; falta = sorted((fora | {u["existente"] for u in UNID if "existente" in u}) - set(por))
    if falta: print("REFERENCIAS sem lote correspondente", falta, "vizinhos", [k for k in por if any(k[:4] == f[:4] and math.dist([float(v) for v in k[3:].split("_")], [float(v) for v in f[3:].split("_")]) < 12 for f in falta)])
    LOTES[:] = [l for l in LOTES if sid(l) not in fora]; k = 0
    for u in UNID:
        L = u.get("lote")
        if L is None: por[u["existente"]]["ref"] = u; por[u["existente"]]["hero"] = True; continue
        q, cv = [tuple(p) for p in L["poligono"]], L.get("curva"); u["canto"] = []
        if cv: q = _curva(q, cv["canto"], cv["raio"], cv["n"]); u["canto"] = list(range(cv["canto"], cv["canto"] + cv["n"]))
        LOTES.append(dict(q=q, fundo=False, hero=True, id=80000 + k, ref={**u, **L})); k += 1
    print("referencias: unidades", len(UNID), "terrenos refeitos", k, "lotes substituidos", len(fora))
def frentes(l, faces):
    """Faces de rua: as do cadastro quando houver, com a esquina curva; a principal vem primeiro no criterio de escolha."""
    u, q = l["ref"], l["q"]; todas = {f[0]: f for f in faces(q, 60, 0.)}; cv = u.get("curva"); d = len(u.get("canto", ())); real = lambda i: i if not cv or i < cv["canto"] else i + d
    F = [real(i) for i in u["frentes"]] if "frentes" in u else [f[0] for f in faces(q)]; F = sorted(set(F) | set(u.get("canto", ()))); l["fr"] = [todas[i] for i in F if i in todas]
    longas = [f for f in l["fr"] if f[0] not in u.get("canto", ())]; p = u.get("frente"); alvo = real(p) if p is not None and p >= 0 else max(longas, key=lambda f: f[1])[0]; l["_prin"] = alvo if any(f[0] == alvo for f in longas) else max(longas, key=lambda f: f[1])[0]
def estilo(l, est):
    u = l["ref"]; est.update({k: hx(u[k]) for k in ("cor", "forte", "base") if k in u})
# ---------------------------------------------------------------- ferramentas
def livres(o, larg=3.3, a=.3, b=None):
    """centros de vao fora da sala em que se entra"""
    b = o.L - .3 if b is None else b; s = o.s_; T = [(a, b)] if not s or s[0] > b or s[1] < a else [(a, s[0] - .1), (s[1] + .1, b)]
    return [p + (q - p) * (i + .5) / n for p, q in T for n in [int((q - p) / larg)] for i in range(n)]
def testeira(o, z0, z1, cor, d=.32, a=0., b=None, frisos=()):
    """caixa de letreiro continua com topo, fundo e frisos; frisos: (cota relativa, altura, cor)"""
    b = o.L if b is None else b; o.C(a, b, z0, z1, 0, d, "Letreiro", cor); [o.C(a, b, z0 + z, z0 + z + h, d, d + .025, "Letreiro", c) for z, h, c in frisos]; o.C(a, b, z0 - .06, z0, 0, d - .04, "Aluminio", (.35,) * 3)
def nervuras(o, a, b, z0, z1, cor, passo=.36, d=.09, mat="Letreiro"):
    o.painel(a, b, z0, z1, mat, cor, .035); esc = tuple(k * .72 for k in cor)
    for x in np.arange(a + passo * .3, b - .05, passo): o.C(x, x + passo * .42, z0, z1, .035, d, mat, cor if int(x / passo) % 2 else esc)
def grade(o, a, b, z0, z1, cor=PT, passo=.13, d=.10):
    [o.C(a, b, z, z + .05, .02, d, "MetalPintado", cor) for z in np.linspace(z0, z1 - .05, 4)]; [o.C(x, x + .03, z0, z1, .03, d + .02, "MetalPintado", cor) for x in np.arange(a, b, passo)]
def espelhado(o, a, b, z0, z1, nx, nz, cor=(.55, .72, .80), faixa=None):
    """pele de vidro: um pano com perfis finos por fora"""
    o.W.v.append((a, b, z0, z1)); o.W.q(a, b, z0, z1, "Vidro", cor, 0., -.03); [o.C(x - .025, x + .025, z0, z1, -.05, .04, "Aluminio", (.10, .11, .12)) for x in np.linspace(a, b, nx + 1)]; [o.C(a, b, z - .025, z + .025, -.05, .05, "Aluminio", (.10, .11, .12)) for z in np.linspace(z0, z1, nz + 1)]
    if faixa: o.C(a, b, *faixa[:2], .05, .12, "Letreiro", faixa[2])
def grafite(o, u, z, larg, alt, tons, d=.03, n=7, sem=0):
    """formas soltas pintadas: circulos, gotas e traços; desenho proprio, ilustrativo"""
    r = random.Random(sem)
    for i in range(n):
        c = tons[i % len(tons)]; x, y = u + (r.random() - .5) * larg * .8, z + (r.random() - .5) * alt * .7; R = alt * r.uniform(.12, .3); o.disco(x, y, R, d, d + .004 + .002 * i, "Placa", c, 22); o.disco(x, y, R * .62, d, d + .006 + .002 * i, "Placa", tons[(i + 2) % len(tons)], 18)
    for i in range(3): x = u - larg * .4 + larg * .3 * i; P = [(x + .5 * t, z + alt * .3 * math.sin(t * 5 + i), d + .025) for t in np.linspace(0, 1.6, 9)]; o.tubo(P, .03, "Placa", tons[(i + 1) % len(tons)], 5)
def figura(o, u, z, h, pose, cor=BR, d=.03):
    """silhueta esportiva simples: cabeca e membros em traço grosso"""
    f = lambda P, r: o.tubo([(u + x * h, z + y * h, d + .03) for x, y in P], r * h, "Placa", cor, 6); o.disco(u + pose[0][0] * h, z + pose[0][1] * h, .085 * h, d, d + .05, "Placa", cor, 16); [f(P, .038) for P in pose[1:]]
CORRE = [(.10, .92), [(.06, .80), (0, .46)], [(0, .46), (.22, .34), (.16, .06)], [(0, .46), (-.16, .26), (-.38, .30)], [(.05, .76), (.24, .62), (.36, .74)], [(.05, .76), (-.16, .66), (-.22, .50)]]
PESO = [(0, .80), [(0, .68), (0, .36)], [(0, .36), (.16, .20), (.14, 0)], [(0, .36), (-.16, .20), (-.14, 0)], [(0, .66), (.18, .76), (.20, .98)], [(0, .66), (-.18, .76), (-.20, .98)], [(-.42, .98), (.42, .98)]]
SALTO = [(.02, .90), [(0, .78), (-.03, .46)], [(-.03, .46), (.30, .50), (.52, .58)], [(-.03, .46), (-.28, .32), (-.50, .36)], [(0, .75), (.24, .90)], [(0, .75), (-.24, .92)]]
def manequins(o, U, d, ini=0):
    for i, u in enumerate(U): o.poe("Movel_Manequim" + "ABCD"[(i + ini) % 4], u, o.nivel(u), -d, .25 * math.sin(i * 2.1), 1.)
def portas_rolo(o, U, cor, w=3.0): [o.rolo(u, w, cor) for u in U]
# ---------------------------------------------------------------- unidades
def joli(o, papel):
    L, A, T = o.L, hx("F0B11E"), o.H; am = hx("D99A12")
    nervuras(o, 0, L, 4.05, T + .55, A, .42)
    if papel != "frente": o.painel(0, L, -1.2, 1.1, "Pintura", LARANJA, .04); return
    o.painel(0, L, -.6, .95, "Pintura", LARANJA, .05); n = 10; p = L / n
    for i in range(n + 1): u = min(L - .28, max(.28, p * i)); (not o.s_ or not o.s_[0] - .1 < u < o.s_[1] + .1) and o.C(u - .28, u + .28, -.6, 4.1, 0, .34, "Pintura", LARANJA, .15)
    for i in range(n):                                                 # faixa de vidro: mostruario raso em modulos alternados
        u = p * (i + .5)
        if o.s_ and o.s_[0] - 2.4 < u < o.s_[1] + 2.4: continue
        o.janela(u, 1.0, p - .75, 2.75, PT, 4, 2); q = [("Movel_Tintas", "Movel_Ferramentas", "Movel_Sacaria")[(i + j) % 3] for j in range(3)]
        for j, b in enumerate(q): c = [hx("E8641B"), hx("2F6DA3"), BR][j]; o.C(u - p * .3 + j * p * .3 - .55, u - p * .3 + j * p * .3 + .55, 1.35, 2.5, -.10, -.095, "Placa", c); o.texto(("TINTAS", "PISOS", "FERRAMENTAS")[(i + j) % 3], u - p * .3 + j * p * .3, 1.95, .95, .2, -.09, PT if j == 2 else BR, "Placa", .002)
    o.C(0, L, 3.92, 4.1, 0, .42, "Aluminio", (.16, .16, .17)); s = o.s_ or (L / 2 - 6, L / 2 + 6); c, h = (s[0] + s[1]) / 2, 5.0; v = 5.6; pr = 3.0         # portico em forma de casa
    for e in (-1, 1): o.C(c + e * v - .35, c + e * v + .35, -.4, h, pr - .7, pr, "Pintura", LARANJA, .1); o.C(c + e * v - .3, c + e * v + .3, h - .5, h, 0, pr, "Pintura", LARANJA)
    o.prisma([(c - v - .7, h - .1), (c + v + .7, h - .1), (c, h + 3.1)], pr - .35, pr - .1, "Letreiro", hx("F6F1E6"))
    for e in (-1, 1): o.prisma([(c + e * (v + 1.1), h - .35), (c + e * (v + 1.1), h + .05), (c, h + 3.55), (c, h + 3.1)], .02, pr + .25, "Pintura", hx("33373A"))
    o.disco(c, h + .1, 7.4, pr - .05, pr + .3, "Letreiro", LARANJA, 40, 6.75, .12, PI - .12); o.texto("JOLI", c, h + 1.35, 4.6, 1.15, pr - .1, hx("C94A10"), "Letreiro", .12); o.texto("materiais para construção", c, h + .45, 6.6, .42, pr - .1, hx("33373A"), "Letreiro", .03)
    [o.C(c + e * 2.6 - .5, c + e * 2.6 + .5, h - .16, h - .1, pr * .5 - .2, pr * .5 + .2, "LuzQuente") for e in (-1, 0, 1)]
def b2_outlet(o, papel):
    L, az = o.L, o.est["forte"]; o.painel(0, L, -1, o.H + .7, "Pintura", o.est["cor"], .03); testeira(o, o.T + .15, o.T + 2.05, az, .22, .35, L - .35, [(.06, .05, BR), (1.79, .05, BR)]); o.texto("B2 OUTLET", L / 2, o.T + 1.25, L * .72, .85, .24, BR, None, .07); o.texto("moda e tamanhos grandes", L / 2, o.T + .5, L * .6, .24, .24, hx("F3D34A"), None, .02)
    bg = hx("D9C7A0"); w = (L - .5) / 2
    for i in range(2): a = .2 + (w + .1) * i; o.toldo(a, a + w, 3.55, 1.25, bg, None, .5); o.m.text("B2 OUTLET", w * .55, .2, o.W.P(a + w / 2, 2.93, 1.262), o.W.yaw, "Placa", az, .004)
    for u in livres(o): o.rolo(u, 3.0, az)
    manequins(o, [u for u in np.arange(.6, L - .3, 1.05) if not o.porta_ or abs(u - o.porta_) > 1.7], .62)
def b2_saldao(o, papel):
    L, c = o.L, o.est["cor"]; k = hx("E7BC3A"); o.painel(0, L, o.T - .5, o.H + .8, "Letreiro", c, .16, False); [o.C(0, L, z, z + .07, .16, .2, "Letreiro", q) for z, q in ((o.T - .3, k), (o.T - .15, BR), (o.H + .45, k), (o.H + .6, BR))]; o.texto("SALDÃO", L / 2, o.T + 1.25, L * .66, 1.05, .16, BR, None, .08)
    V = o.vagas(3.25)
    for i, u in enumerate(V): o.abre(u, 3.0, 2.95, parede=(.86, .87, .88), piso="Porcelanato"); o.itens(u, [("Movel_Arara", -.6, 1.7, 0, 1.05), ("Movel_MesaCamisas", .75, 1.1, 0, 1.), ("Movel_Arara", .3, o.f - .3, 0, 1.05)]); o.C(u - 1.6, u + 1.6, o.k + 2.95, o.k + 3.25, 0, .3, "Aluminio", (.62, .64, .66))
    manequins(o, [V[0] - 1.35, V[0] + .1, V[-1] + 1.3], .5, 1); [o.poe("Movel_MesaCamisas", u, o.nivel(u), -.75, 0, .95) for u in V[1:2]]
def diferencial(o, papel):
    L, v, mg = o.L, o.est["cor"], hx("A3196E"); o.painel(0, L, o.T - .55, o.H + .75, "Letreiro", v, .12, False); [o.C(0, L, z, z + .06, .12, .15, "Letreiro", BR) for z in np.arange(o.T + 1.45, o.H + .6, .42)]
    testeira(o, o.T - .35, o.T + 1.05, o.est["forte"], .3, .5, L - .5); o.texto("DIFERENCIAL SALAS", L / 2, o.T + .36, L * .78, .66, .3, BR, None, .05); [o.C(u - .24, u + .24, -.8, o.T - .55, 0, .26, "Pintura", mg, .1) for u in ((.26, L - .26) if o.s_ else (.26, L / 2, L - .26))]
    for i, u in enumerate(livres(o)): o.vitrine(u, [("Movel_Sofa", 0, 1.6, 0, 1.05)])
    [o.luminaria(u, 3.0) for u in (.26, L - .26)]
def atacado(o, papel):
    L = o.L; o.est["cor"] = hx("8C8F91"); t = [hx("E4572E"), hx("F2C230"), hx("2E86AB"), hx("7B2D8B"), BR]
    for i, u in enumerate(o.vagas(3.4)): o.rolo(u, 3.0, (.42, .44, .45)); grafite(o, u, o.k + 1.45, 2.8, 2.3, t, .035, 9, 11 + i)
    testeira(o, o.T - .6, o.T + .35, hx("5E6366"), .2); o.texto("ATACADO E VAREJO", L / 2, o.T - .12, L * .8, .5, .2, BR); [o.W.vao(u, o.T + .9, 1.5, 1.2, "SM_Janela_Grade_150x120") for u in (L * .28, L * .72)]
def drogaria_cmte(o, papel):
    L, T = o.L, o.T; v, az = o.est["forte"], hx("1D4E9E"); esc = hx("4A4C50"); cz = o.est["cor"]
    testeira(o, T - .95, T + .1, v, .42, 0, L, [(.10, .09, BR), (.24, .09, az), (.80, .07, BR)]); z = T
    for i, hp in enumerate(o.pisos[1:]):                                # janela em fita e peitoril escuro com figuras
        a, b = (0, L) if papel == "canto" else (.12, L - .12); o.W.v.append((a, b, z + 1.25, z + 2.6)); o.W.q(a, b, z + 1.25, z + 2.6, "Vidro", (.75, .82, .85), 0., -.08); o.C(a, b, z + 1.2, z + 1.26, -.08, .06, "Aluminio", PT); o.C(a, b, z + 2.6, z + 2.66, -.08, .06, "Aluminio", PT)
        [o.C(x - .025, x + .025, z + 1.25, z + 2.6, -.08, .02, "Aluminio", PT) for x in np.linspace(a, b, max(1, round((b - a) / 1.3)) + 1)]; o.C(0, L, z + .15, z + 1.18, 0, .06, "Letreiro", esc if i % 2 == 0 else cz)
        if papel != "canto" and i % 2 == 0: [figura(o, u, z + .2, .92, (CORRE, PESO, SALTO)[(j + i) % 3], BR, .06) for j, u in enumerate(np.linspace(1.1, L - 1.1, max(2, int(L / 2.6))))]
        z += hp
    o.C(0, L, o.H - .02, o.H + .5, 0, .14, "Pintura", cz, .15)
    if papel == "frente":
        o.texto("DROGARIA COMANDANTE SAMPAIO", L / 2, T - .4, L * .92, .42, .445, BR, None, .04)
        for u in livres(o): o.vitrine(u, [("Movel_Prateleira", 0, o.f - .3, 0, 1.)])
        o.C(L - .9, L - .2, .9, 1.9, 0, .03, "Placa", BR); o.texto("FARMÁCIA", L - .55, 1.55, .6, .13, .032, v, "Placa", .002); o.texto("POPULAR", L - .55, 1.3, .6, .13, .032, az, "Placa", .002)
    elif papel == "lado":
        for i, u in enumerate(o.vagas(3.3)): o.vitrine(u, [("Movel_Prateleira", 0, o.f - .3, 0, 1.)]) if i < 2 else o.rolo(u, 3., (.62, .64, .66))
        o.toldo(.3, L * .62, T - 1.0, 1.15, az, None, .4); o.texto("DROGARIA", L * .3, T - .4, L * .4, .45, .445, BR)
    else: o.painel(0, L, -.8, T - .95, "Porcelanato", (.82, .82, .8), .02)
def the_pet(o, papel):
    L, c = o.L, o.est["forte"]; o.painel(0, L, -.8, o.H + .4, "Pintura", o.est["cor"], .02); testeira(o, o.T - .85, o.T + .75, c, .45, 0, L, [(.04, .05, BR)]); o.texto("THE PET", L * .5, o.T - .05, min(L * .6, 5.), .8, .47, BR, None, .07); V = livres(o)
    for i, u in enumerate(V): o.vitrine(u, [("Movel_Racao", 0, o.f - .3, 0, 1.)]) if i < 3 else o.janela(u, .9, 2.4, 1.9, PT, 3, 1)
    for u in np.arange(.5, L - .4, 1.15):
        if not o.porta_ or abs(u - o.porta_) > 1.6: o.vaso(u, .38, .42 + .1 * (int(u * 7) % 3), hx("B65A3C"))
    if papel == "frente":                                               # pegada na testeira
        u, z = L * .5 - min(L * .3, 2.5) - .75, o.T - .1; o.disco(u, z - .1, .22, .45, .5, "LuzLetreiro", BR, 20); [o.disco(u + x, z + y, .085, .45, .5, "LuzLetreiro", BR, 12) for x, y in ((-.25, .14), (-.09, .27), (.09, .27), (.25, .14))]
def cerealista(o, papel):
    L, v, T = o.L, o.est["forte"], o.T; o.painel(0, L, -.8, o.H + .5, "Letreiro", o.est["cor"], .03); testeira(o, T - .75, T + .35, v, .34)
    if papel == "canto": o.W.v.append((0, L, .35, 2.95)); o.W.q(0, L, .35, 2.95, "Vidro", (.8, .9, .85), 0., -.06); o.W.v.append((0, L, T + .5, o.H - .2)); o.W.q(0, L, T + .5, o.H - .2, "Vidro", (.62, .74, .76), 0., -.05); o.C(0, .035, .15, o.H - .2, -.06, .05, "Aluminio", PT); return
    o.janela(L / 2, T + .55, L - .6, 1.95, PT, max(2, round(L / 1.6)), 1, vidro="Vidro"); o.texto("NUTRI MAIS VIDA", L / 2, T - .15, min(L * .8, 7), .5, .345, hx("2B3A1A"), None, .04)
    V = o.vagas(3.3)
    for i, u in enumerate(V):
        if papel == "frente" and i < len(V) - 1: o.vitrine(u, [("Movel_Prateleira", -.8, o.f - .3, 0, 1.05), ("Movel_Prateleira", .6, o.f - .3, 0, 1.05), ("Movel_Sacaria", 0, 1.1, 0, .85)], i == 0)
        else:                                                          # painel escuro de suplementos
            o.C(u - 1.55, u + 1.55, .35, 2.95, 0, .05, "Letreiro", hx("15171A")); [o.C(u - 1.15 + j * .62, u - .75 + j * .62, .75, 1.55 + .12 * (j % 2), .05, .055, "Placa", (hx("D8452E"), hx("E7E2D6"), hx("2E86AB"), hx("E9B62F"))[j]) for j in range(4)]; o.texto("SUPLEMENTOS", u, 2.4, 2.6, .32, .05, v, None, .02)
def sobrado_vermelho(o, papel):
    L, v, T = o.L, o.est["forte"], o.T; o.painel(0, L, -.8, T - .1, "Pintura", v, .05); testeira(o, T - .7, T + .15, v, .3); o.texto(o.nome.upper(), L * .5, T - .28, min(L * .5, 4.5), .46, .3, BR, None, .04)
    for i, u in enumerate(o.vagas(3.5)):                                # portas brancas estampadas
        o.rolo(u, 3.0, (.86, .85, .83)); [o.disco(u - 1.1 + .44 * (j % 6), o.k + .55 + .75 * (j // 6), .11, .02, .035, "Placa", v, 14) for j in range(18)]
    andares(o, "moldura", BR); o.C(0, L, o.H - .1, o.H + .06, 0, .3, "Concreto", UM, .3)
def roxo(o, papel):
    c = o.est["cor"]; o.painel(0, o.L, -.9, o.H + .5, "Pintura", c, .03); [o.C(0, o.L, z, z + .09, .03, .07, "Pintura", BR) for z in np.arange(o.H - .55, o.H + .35, .24)]; n = max(1, int(o.L / 4))
    for u in [u for u in (o.L * (i + .5) / n for i in range(n)) if o.L <= 6 or u - .95 > 1.6]: o.janela(u, 1.15, 1.9, 1.25, BR, 3, 1); grade(o, u - .95, u + .95, 1.15, 2.4, BR, .15, .08)
    o.L > 6 and o.porta(.9, cor=c)
def senzala(o, papel):
    L, T, vd = o.L, o.T, o.est["forte"]; az, ma = hx("8CC3DE"), hx("6B4024"); o.painel(0, L, -.8, T - .15, "Azulejo", hx("EFEBE0"), .05); o.C(0, L, T - .15, T + .55, 0, .55, "Concreto", (.72, .72, .70), .3); o.painel(0, L, T + .55, o.H, "Pintura", az, .03)
    if papel == "canto": return
    n = max(2, int(L / 2.6))
    for i in range(n):                                                  # venezianas marrons e ondas do mural
        u = L * (i + .5) / n; o.W.vao(u, T + .95, 1.5, 1.2, "SM_Janela_Veneziana_150x120", (.42, .26, .16)); r = .32 + .1 * (i % 3); o.disco(u + L / n * .5, T + 1.3 + .4 * (i % 2), r, .03, .036, "Pintura", (BR, hx("5AA5CB"), hx("F3D98B"))[i % 3], 24)
    for j in range(3): q = [(L * t / 24, T + .75 + .16 * j + .12 * math.sin(t * .7 + j)) for t in range(25)]; o.tubo([(a, b, .045) for a, b in q], .035, "Pintura", (hx("4E97BF"), BR, hx("5AA5CB"))[j], 5)
    for u in livres(o): o.janela(u, max(.2, o.k + .2), 2.3, 2.3, vd, 4, 1, BR)
    if o.s_: [o.C(k, k + .12, .05, 3.0, 0, .10, "Pintura", BR) for k in (o.s_[0] - .06, o.s_[1] - .06)]; o.C(o.s_[0], o.s_[1], 2.92, 3.08, 0, .12, "Pintura", vd)
    [o.prisma([(u, T - .85), (u + .1, T - .85), (u + .1, T - .15), (u, T - .15)], .0, .5, "Pintura", hx("E3B02C")) for u in np.arange(.5, L - .3, 1.9) if not o.porta_ or abs(u - o.porta_) > 1.7]; papel == "frente" and o.texto("NOVA SENZALA", L / 2, T + .2, min(6., L * .6), .42, .55, ma, "Pintura", .05)
def suplementos(o, papel):
    L, T = o.L, o.T; o.painel(0, L, -.8, T - .5, "Tijolo", (.52, .36, .27), .08); [o.C(u - .3, u + .3, -.8, T - .4, 0, .3, "Tijolo", (.45, .31, .23), .2) for u in (.3, L - .3)]; o.vitrine(L / 2, [("Movel_Prateleira", -.8, o.f - .3, 0, 1.), ("Movel_Prateleira", .6, o.f - .3, 0, 1.), ("Movel_Balcao", .2, 1.6, 0, .8)], True)
    testeira(o, T - .45, T + .55, PT, .3); o.texto("SUPLEMENTOS", L / 2, T + .05, L * .8, .48, .3, BR, None, .04); o.toldo(.35, L - .35, T - .5, 1.0, hx("1F7A44"), None, .38); andares(o, "basculante")
def ripado4887(o, papel):
    L, T = o.L, o.T; o.painel(0, L, -.8, T, "Pintura", hx("55595C"), .03)
    for u in o.vagas(2.8): o.rolo(u, 2.4, (.20, .21, .22))
    o.C(0, L, T - .55, T - .1, 0, .2, "Letreiro", hx("3A3D40")); [o.C(0, L, z, z + .13, .04, .16, "Madeira", hx("D8C49C")) for z in np.arange(T, o.H + .7, .2)]; o.texto(o.nome.split(" Osasco")[0].upper() if o.nome else "", L / 2, T - .32, L * .62, .28, .2, BR, None, .02)
def faixa(o, papel):
    """fileira cinza de dois ou tres pavimentos: concreto aparente, grades e uma placa pequena por loja"""
    L, T = o.L, o.T; r = random.Random(o.nome); o.est["cor"] = hx(r.choice(("A5A7A6", "9A9C9B", "ADABA6"))); v = o.r; c = {"Dallas": "D7262B", "Guru": "17181A", "Ceará": "E0A21C", "Sp Osas": "1D5FA8"}; cor = hx(next((k for p, k in c.items() if o.nome.startswith(p)), "2D6E55")); cl = sum(cor) > .9
    for i, u in enumerate(o.vagas(3.25)):
        o.abre(u, 3.0, 2.75, parede=(.78, .78, .76), piso="Porcelanato"); b = {"Guru": ("Movel_Ferramentas", "Movel_Balcao"), "Sp Osas": ("Movel_Ferramentas", "Movel_Balcao"), "Dallas": ("Movel_Quadro", "Movel_Balcao"), "Ceará": ("Movel_Geladeira", "Movel_Balcao")}; q = next((k for p, k in b.items() if o.nome.startswith(p)), ("Movel_Quadro", "Movel_Balcao")); o.itens(u, [(q[0], -.7, o.f - .3, 0, 1.), (q[1], .4, 1.6, 0, .9)])
        o.C(u - 1.6, u + 1.6, o.k + 2.75, o.k + 3.05, 0, .28, "Aluminio", (.5, .51, .52))
    o.nome.startswith("Guru") and [o.inst(m, *o.W.P(L * (j + .5) / 4, o.nivel(L * (j + .5) / 4), .95)[:3], o.W.yaw + PI / 2 + .5, 1, k) for j, (m, k) in enumerate((("SM_Moto_Street_Parada", hx("B3201C")), ("SM_Moto_Cub_Parada", hx("1D3557")), ("SM_Moto_Entrega_Parada", PT), ("SM_Moto_Street_Parada", hx("5A5F63"))))]
    testeira(o, T - .62, T + .22, cor, .2, .25, L - .25); o.texto(o.nome.upper(), L / 2, T - .2, L * .82, .4, .2, PT if cl else BR, None, .03); z = T
    for hp in o.pisos[1:]:
        n = max(1, int(L / 2.7)); [o.W.vao(L * (i + .5) / n, z + 1.0, 1.5, 1.2, "SM_Janela_Grade_150x120") for i in range(n)]; o.C(0, L, z - .06, z + .1, 0, .07, "Concreto", (.8,) * 3, .4); z += hp
    P = lambda a, b: [(a + .28 * t, b + .16 * math.sin(t * 9 + a), .012) for t in np.linspace(0, 1.3, 9)]; [o.tubo(P(r.uniform(.3, L - 1.), T + r.uniform(.5, .8)), .012, "Placa", PT, 4) for _ in range(3)]
def _conjunto(o, papel, fundo, letras, tl, frisos, itens, painel=BR):
    """uma das tres lojas do mesmo predio espelhado"""
    L, T = o.L, o.T; am = hx("E9C21C"); espelhado(o, 0, L, T + .35, o.H + .5, max(2, round(L / 1.55)), 6, faixa=(o.H - .55, o.H - .35, am))
    o.painel(0, L, -.8, T - 1.0, "Porcelanato", painel, .03); testeira(o, T - 1.02, T + .3, fundo, .75, 0, L, frisos); o.C(0, L, T + .3, T + .36, 0, .8, "Aluminio", (.3,) * 3)
    if letras: o.texto(letras, L / 2, T - .36, min(L * .72, 6.4 if len(letras) < 8 else 9), .72 if len(letras) < 8 else .5, .775, tl, None, .06)
    for u in livres(o): o.vitrine(u, itens) if papel == "frente" else o.janela(u, .9, 2.5, 2.0, PT, 3, 1)
def conjunto_oxxo(o, papel): am = hx("F2B81B"); _conjunto(o, papel, o.est["forte"], "OXXO", BR, [(.06, .13, am), (1.12, .13, am)], [("Movel_Geladeira", -.6, o.f - .4, 0, 1.), ("Movel_Geladeira", .3, o.f - .4, 0, 1.)])
def conjunto_swift(o, papel): v = o.est["forte"]; _conjunto(o, papel, hx("F5BE23"), "SWIFT", v, [(.05, .1, v), (1.17, .1, v)], [("Movel_Freezer", 0, 1.3, 0, 1.)])
def conjunto_dsp(o, papel): a = o.est["forte"]; _conjunto(o, papel, hx("DCE6EC"), "DROGARIA SÃO PAULO", a, [(.0, .22, a), (1.24, .08, hx("8E9BA3"))], [("Movel_Prateleira", 0, o.f - .3, 0, 1.)], (.86, .88, .9))
def extra(o, papel):
    L, v = o.L, o.est["forte"]; o.painel(0, L, -1.2, o.H + .9, "Pintura", v, .03); o.C(0, L, o.H + .55, o.H + .95, 0, .18, "Pintura", tuple(k * .6 for k in v))
    if papel != "frente": n = max(1, int(L / 5)); [o.janela(L * (i + .5) / n, 2.4, 2.6, .8, PT, 4, 1) for i in range(n)]; return
    s = o.s_ or (0, 0); a, b = s[1] + .4, L - .5; ma = hx("6E4A33"); o.C(a, b, .1, o.H - .3, .03, .12, "Madeira", ma)                   # painel marrom com mural de frutas e folhas
    for i, (f, z, r_, c) in enumerate(((.15, 1.4, .62, "E4572E"), (.34, 2.6, .5, "F2C230"), (.52, 1.6, .75, "7FB23A"), (.72, 2.9, .52, "F08A24"), (.86, 1.5, .55, "C2324B"))): u = a + (b - a) * f; o.disco(u, z, r_, .12, .135, "Pintura", hx(c), 26); o.disco(u - r_ * .3, z + r_ * .3, r_ * .22, .135, .14, "Pintura", BR, 12); o.prisma([(u, z + r_), (u + .28, z + r_ + .28), (u + .05, z + r_ + .36)], .12, .14, "Pintura", hx("2E7D46"))
    c = (s[0] + s[1]) / 2; testeira(o, 3.15, 4.15, BR, .3, c - 3.1, c + 3.1); o.texto("minimercado extra", c, 3.65, 5.4, .5, .3, v, "Letreiro", .04); o.marquise(4.4, 1.6, hx("4A4C50"), .16, max(.1, s[0]), s[1], False)
    for i in range(6): u = max(.6, s[0] - .55); o.poe("Movel_Cesta", u, o.nivel(u), -.8 - .28 * i, 0, 1.)
def legiao(o, papel):
    L, T, H = o.L, o.T, o.H; v = o.est["forte"]; o.painel(0, L, -1, H + .3, "Pintura", o.est["cor"], .03)
    q = [o.W.P(0, H + .55, -.6), o.W.P(L, H + .55, -.6), o.W.P(L, H + .05, .75), o.W.P(0, H + .05, .75)]; o.m.face(q[::-1], "Fibro", v); o.m.face(q, "Fibro", v); [o.C(x, x + .1, H + .02, H + .14, .55, .78, "MetalPintado", v) for x in np.arange(0, L, .28)]
    testeira(o, H - .95, H - .1, PT, .3); u0 = L * .5; o.texto("LEGIÃO ROCK'N BEER", L * .32 if papel == "frente" else L * .5, H - .52, L * .46, .4, .3, hx("E9DFC9"), None, .04)
    if papel == "frente": u = L * .72; o.disco(u, H - .5, .98, .3, .42, "Letreiro", v, 34); o.disco(u, H - .5, .86, .42, .44, "Letreiro", PT, 34, .80); o.texto("LEGIÃO", u, H - .32, 1.25, .3, .42, BR, None, .03); o.texto("ROCK'N BEER", u, H - .72, 1.2, .18, .42, BR, None, .02)
    if o.s_: a, b = o.s_; [grade(o, *t, .0, H - 1.0) for t in ((.1, a - .1), (b + .1, L - .1)) if t[1] - t[0] > .3]; [grade(o, u - 1.5, u + 1.5, 2.86, H - 1.0) for u in np.arange(a + 1.6, b - 1.4, 3.2)]
    else: [o.janela(L * (i + .5) / max(1, int(L / 3)), .9, 2.2, H - 2.2, PT, 2, 1) for i in range(max(1, int(L / 3)))]; grade(o, .1, L - .1, 0., H - 1.0)
def padaria99(o, papel):
    L, T, c = o.L, o.T, o.est["forte"]; o.painel(0, L, -.8, T - .4, "Azulejo", hx("F3EFE6"), .03); testeira(o, T - .5, T + .5, c, .42); o.texto("PADARIA", L * .5, T, min(4.4, L * .55), .66, .42, BR, None, .06); V = o.vagas(3.3)
    for i, u in enumerate(V): o.abre(u, 3.0, 2.85, parede=(.92, .86, .74)); o.itens(u, [("Movel_Balcao", 0, 1.5, 0, 1.15), ("Movel_Prateleira", -.7, o.f - .25, 0, 1.05), ("Movel_Prateleira", .6, o.f - .25, 0, 1.05)] if i % 2 == 0 else [("Movel_MesaRest", 0, 1.3, 0, 1.)]); o.toldo(u - 1.62, u + 1.62, T - .52, 1.1, PT, None, .42)
    n = max(1, int(L / 2.8)); [o.W.vao(L * (i + .5) / n, T + 1.05, 1.5, 1.2, "SM_Janela_Grade_150x120") for i in range(n)]; o.C(0, L, o.H + .4, o.H + .55, 0, .12, "Pintura", c)
def ferragens160(o, papel):
    L, T = o.L, o.T; t = [hx("E4572E"), hx("F2C230"), hx("2E86AB"), hx("3BA55D"), hx("C2324B"), BR]; o.painel(0, L, -.8, o.H + .5, "Pastilha", hx("8A6148"), .04); o.C(0, L, T - .35, T - .05, 0, 1.15, "Concreto", (.32, .32, .33), .35)
    for i, u in enumerate(livres(o, 2.3)): o.rolo(u, 2.4, (.5, .5, .5)); grafite(o, u, o.k + 1.45, 2.1, 2.2, t, .035, 10, 40 + i)
    if o.s_:
        for u, sg in ((o.s_[0] - .35, -1), (o.s_[1] + .35, 1)): 0 < u < L and grafite(o, u, 1.6, .5, 1.6, t, .05, 4, 50 + sg)
    o.texto("FERRAGENS KM 18", L / 2, T + .35, L * .5, .34, .05, hx("E9DFC9"), "Pintura", .04); n = max(1, int(L / 3)); [o.janela(L * (i + .5) / n, T + 1.05, 1.6, 1.2, PT, 3, 1) for i in range(n)]
def oggi(o, papel):
    L, T, mg = o.L, o.T, o.est["forte"]; o.painel(0, L, -.8, o.H + .5, "Pintura", o.est["cor"], .02)
    if papel != "frente": [o.janela(L * f, z, 1.4, 1.2, BR, 2, 1) for f in (.3, .7) for z in (1.2, T + 1.)]; return
    u = L * .62; testeira(o, T - .95, T + .1, mg, .5, u - 2.6, u + 2.6); o.texto("oggi", u - 1.35, T - .42, 1.7, .72, .5, BR, None, .05); o.texto("SORVETES", u + 1.0, T - .42, 2.1, .4, .5, BR, None, .04); o.abre(u, 4.8, 2.75, parede=(.93, .52, .74), chao=(1, 1, 1)); o.itens(u, [("Movel_Freezer", -1.4, 1.5, 0, 1.), ("Movel_Balcao", .9, 1.7, 0, .95), ("Movel_MesaRest", 1.2, .8, 0, .8)])
    o.vao_portao(1.75, BR); o.C(L * .5 - 1.1, L * .5 + 1.1, T + .25, o.H + .35, 0, .22, "Letreiro", PT); o.texto("FA", L * .5, T + 2.2, 1.2, .7, .22, hx("B7E11E"), None, .05); o.texto("ODONTOLOGIA", L * .5, T + 1.45, 1.9, .28, .22, BR, None, .03); [o.W.vao(L * .5 + e * 2.7, T + 1.1, 1.5, 1.2, "SM_Janela_Alum_150x120") for e in (-1, 1)]; L - .25 > u + 3.0 and o.porta((u + 2.55 + L) / 2, cor=CZ); q = u - 1.9; o.C(q - .3, q + .3, o.nivel(q), o.nivel(q) + 1.7, .7, .82, "Letreiro", mg)
def petclinica(o, papel):
    L, v = o.L, o.est["forte"]; testeira(o, o.T - 1.0, o.T + .3, BR, .2, .5, L - .5, [(.02, .08, v)]); u = 1.6; [o.C(*q, .2, .24, "LuzLetreiro", v) for q in ((u - .42, u + .42, o.T - .5, o.T - .22), (u - .14, u + .14, o.T - .78, o.T + .06))]; o.texto("KM 18 PET SHOP", L * .58, o.T - .22, L * .58, .42, .2, v, "Letreiro", .03); o.texto("clínica veterinária", L * .58, o.T - .66, L * .45, .26, .2, v, "Letreiro", .02)
    for i, u in enumerate(o.vagas(3.4)): o.vitrine(u, [("Movel_Racao", 0, o.f - .35, 0, 1.)] if i else [("Movel_Balcao", 0, 1.6, 0, .9)], i == 0)
def autopecas508(o, papel):
    L, v = o.L, o.est["forte"]
    if papel != "frente": return
    pr = 2.2; o.C(-.05, L + .05, 3.2, 5.0, 0, pr, "Letreiro", PT); [o.C(a, b, 3.2, 5.0, pr, pr + .03, "Letreiro", v) for a, b in ((-.05, L * .27), (L * .73, L + .05))]; o.texto("AUTOPEÇAS", L / 2, 4.3, L * .42, .62, pr, BR, None, .05); o.texto("e acessórios", L / 2, 3.7, L * .34, .3, pr, v, None, .02); [o.C(a, b, -.8, 3.2, 0, pr, "Pintura", c) for a, b, c in ((-.05, .25, PT), (L - .25, L + .05, v))]
    for i, u in enumerate(o.vagas(3.4, .4, L - .4)): o.abre(u, 3.1, 2.9, parede=(.5, .51, .52), chao=(.6,) * 3); o.itens(u, [("Movel_Ferramentas", -.6, o.f - .1, 0, 1.1), ("Movel_Ferramentas", .7, o.f - .1, 0, 1.1), ("Movel_Balcao", 0, 1.3, 0, 1.)])
    z = o.T; [(o.janela(L * .5, z + 3.2 * k + 1., L * .62, 1.35, BR, 5, 1)) for k in range(len(o.pisos) - 1)]; [o.tubo([(L * .12 + e, 5.0, .2), (L * .12 + e, o.H + 1.6, .2)], .035, "Galvanizado", CZ, 6) for e in (0, .9)]; [o.tubo([(L * .12, h, .2), (L * .12 + .9, h, .2)], .022, "Galvanizado", CZ, 5) for h in np.arange(5.4, o.H + 1.5, .55)]
def drogasil(o, papel):
    L, v, T = o.L, o.est["forte"], o.T; c = L * .74; o.painel(0, L, -.8, o.H + .5, "Letreiro", hx("BFBFBC"), .02)
    if papel != "frente": o.W.cega = True; o.painel(0, L * .5, -.8, o.H - .8, "Letreiro", v, .06); return      # parede lateral cega na imagem de referencia
    o.C(0, c, -.8, .35, 0, .1, "Letreiro", v); o.painel(0, c, .35, o.H - .75, "Letreiro", v, .1); o.texto("DROGASIL", c * .36, o.H - 1.45, 5.2, .72, .12, BR, None, .06); o.texto("24h", c * .86, o.H - 1.45, 1.5, .6, .12, BR, None, .05); o.vitrine(2.1, [("Movel_Prateleira", 0, o.f - .3, 0, 1.)]); o.vitrine(5.4, [("Movel_Balcao", 0, 1.8, 0, .9)], True); o.vitrine(8.7, [("Movel_Prateleira", 0, o.f - .3, 0, 1.)])
    o.C(10.7, c - .4, .5, 2.9, .1, .14, "Placa", BR); o.disco(c - 1.3, 1.6, .7, .14, .15, "Placa", hx("E9A9A0"), 24); [o.texto(t, c + 2.4, z, 2.2, .3, .03, v, "Placa", .01) for t, z in (("seja", 1.55), ("bem-vindo", 1.15))]
def amarela275(o, papel):
    L, a = o.L, o.est["cor"]; o.painel(0, L, -.8, o.H + .4, "Pintura", a, .05); o.C(.5, L - .5, 3.5, 4.5, .05, .16, "Letreiro", PT); [o.C(.6, L - .6, z, z + .03, .16, .18, "LuzLetreiro", hx("E2B84A")) for z in (3.6, 4.37)]; o.disco(L / 2, 4.0, .27, .16, .18, "LuzLetreiro", hx("E2B84A"), 26, .2); o.vitrine(L / 2, [("Movel_Arara", -.7, 1.5, 0, 1.), ("Movel_Manequim", .9, 1.0, 0, 1.)], True); [o.vaso(u, .35, .6, PT) for u in (.6, L - .6)]
def fachada(l, W, H, pisos, est, inst, G, dentro, obst):
    """Chamada por trecho.py em cada face de rua de um lote do cadastro."""
    o = Obra(W, l, H, pisos, est, inst, G, dentro, obst); u = l["ref"]; i = l["_face"]; papel = "canto" if i in u.get("canto", ()) else "frente" if i == l["_prin"] else "lado"; o.funda = o.f; o.nome = u.get("rotulo") or (l["local"]["name"] if "local" in l else ""); o.porta_ = o.s_ = None
    if o.sala: import lojas; s = l["sala"]; o.s_ = (s["u0"], s["u1"]); o.porta_ = lojas.vaos(s)[lojas.porta(s)]; o.sala = False
    globals()[u["desenho"]](o, papel); o.reveste(); l["reto"] = not u.get("telha"); l["desenho"] = u["desenho"]
# ---------------------------------------------------------------- chao, vagas e vegetacao em volta das unidades
def palmeira(m, x, y, z, h, sem=0):
    r = random.Random(sem); P = [(x + .12 * math.sin(t * 2), y + .08 * t, z + h * t) for t in np.linspace(0, 1, 9)]; m.tube(P, .17, "Madeira", (.62, .54, .45), 9, True, .11); t0 = P[-1]
    for i in range(20):
        a = i * 2 * PI / 20 * 2.02 + r.uniform(-.12, .12); q = r.uniform(.05, 1.15); L = r.uniform(2.0, 2.7); c, s = math.cos(a), math.sin(a); E = [(t0[0] + c * L * t, t0[1] + s * L * t, t0[2] + L * (q * t - (.55 + q * .75) * t * t)) for t in np.linspace(0, 1, 7)]
        for j, (p, k) in enumerate(zip(E, E[1:])):
            w0, w1 = [.30 * math.sin(PI * min(1, (f + .35) / 6.9)) for f in (j, j + 1)]
            for e in (-1, 1): f = [p, k, (k[0] - s * w1 * e, k[1] + c * w1 * e, k[2] - w1 * .55), (p[0] - s * w0 * e, p[1] + c * w0 * e, p[2] - w0 * .55)]; t = (.045 + .02 * (i % 3), .115 + .02 * (j % 2), .025 + .008 * (i % 2)); m.face(f, "Lona", t); m.face(f[::-1], "Lona", t)
def malha_chao(m, P, u0, u1, v0, v1, z, mat, cor=UM, passo=2.2):
    nu, nv = max(1, round(abs(u1 - u0) / passo)), max(1, round(abs(v1 - v0) / passo))
    for i in range(nu):
        for j in range(nv):
            a, b, c, d = u0 + (u1 - u0) * i / nu, u0 + (u1 - u0) * (i + 1) / nu, v0 + (v1 - v0) * j / nv, v0 + (v1 - v0) * (j + 1) / nv; q = [P(a, c, z), P(a, d, z), P(b, d, z), P(b, c, z)]; k = (q[1][0] - q[0][0]) * (q[2][1] - q[0][1]) - (q[1][1] - q[0][1]) * (q[2][0] - q[0][0]); m.face(q if k > 0 else q[::-1], mat, cor)
def prepara(LOTES, x):
    """Antes do solo: rebaixa a guia na entrada dos patios e guarda os acessos livres de lixeira, poste e vaso."""
    for l in LOTES:
        p = l.get("ref", {}).get("patio")
        if not p: continue
        a, b = l["q"][p["face"]], l["q"][(p["face"] + 1) % len(l["q"])]; W = x["Parede"](None, a, b, 0)
        for u in ([p["saida"]] if "saida" in p else []) + [k for v in [*p.get("vagas", ()), *(f[2:] for f in p.get("filas", ()))] for k in ([(v[0] + v[1]) / 2] if v[1] - v[0] < 9 else np.arange(v[0] + 2.5, v[1], 6.2))]:
            c = W.P(u, 0, 4.); g = x["leva"](c[:2], .1); x["RAMPAS"].append((*g, 2.6)); x["OBST"].append((*x["leva"](c[:2], .6), 2.2))
def patios(LOTES, x):
    """Piso, vagas pintadas, carros, jardineiras, palmeiras e a calcada em mosaico. Devolve a malha dos patios."""
    m = x["Malha"](); G, D, dono, estaciona = x["G"], x["D"], x["dono"], x["estaciona"]; S = x["S"]; BRc, AZ = (.80, .79, .75), hx("1E5AA8"); n = 0; Parede = x["Parede"]
    for l in LOTES:
        p = l.get("ref", {}).get("patio")
        if not p: continue
        a, b = l["q"][p["face"]], l["q"][(p["face"] + 1) % len(l["q"])]; W = Parede(None, a, b, 0); P = lambda u, v, z=.17: (lambda q: (q[0], q[1], G(q[0], q[1]) + z))(W.P(u, 0, v)); rv = random.Random(l["id"]); lim = lambda u, v: min(v, next((k for k in np.arange(1., v + .1, .25) if D(*P(u, k)[:2]) < S + .1), v))
        F = min(lim(u, p["ate"]) for u in (.5, W.l / 2, W.l - .5)); malha_chao(m, P, 0, W.l, .05, F, .165, "Asfalto" if p["piso"] == "Asfalto" else "Concreto", (1.05,) * 3 if p["piso"] == "Asfalto" else (.92, .91, .88))
        lin = lambda u0, u1, v0, v1, c=BRc: malha_chao(m, P, u0, u1, v0, v1, .175, "Faixa", c, 2.4); pcd = {round(q[0], 1): q[1] for q in p.get("pcd", ())}
        def vaga(u, v0, v1, w, k, em_u=True):
            nonlocal n
            c = P(u + w / 2, (v0 + v1) / 2) if em_u else P((v0 + v1) / 2, u + w / 2)
            if k: malha_chao(m, P, *((u + .15, u + w - .15, v0 + .3, v1 - .2) if em_u else (v0 + .3, v1 - .2, u + .15, u + w - .15)), .178, "Faixa", AZ, 2.4); m.text("PCD", 1.3, .6, (*c[:2], c[2] + .02), W.yaw + (0 if em_u else PI / 2), "Faixa", BRc, flat=True)
            elif rv.random() < p["ocupa"]: n += bool(estaciona(c[:2], W.yaw + rv.choice((1, -1)) * PI / 2 if em_u else W.yaw + rv.choice((0, PI)), .165, x["POPULAR"]))
        for a_, b_ in p.get("vagas", ()):
            k = int((b_ - a_) / 2.5); w = (b_ - a_) / k; v0, v1 = max(1.3, F - 5.2), F - .1; q = next((j for z, j in pcd.items() if a_ - .1 <= z <= b_), 0); i0 = next((round((z - a_) / w) for z in pcd if a_ - .1 <= z <= b_), 0)
            for i in range(k + 1): lin(a_ + w * i - .05, a_ + w * i + .05, v0, v1)
            for i in range(k): vaga(a_ + w * i, v0, v1, w, i0 <= i < i0 + q)
        for v0, v1, a_, b_ in p.get("filas", ()):                     # fileiras paralelas a fachada, no meio do patio
            k = int((b_ - a_) / 2.5); w = (b_ - a_) / k; q = next(iter(pcd.values()), 0) if v0 < 8 else 0
            for i in range(k + 1): lin(a_ + w * i - .05, a_ + w * i + .05, v0, v1)
            for i in range(k): vaga(a_ + w * i, v0, v1, w, i < q)
        def mureta(u0, u1, v, h, cor, verde):
            K = Parede(m, P(u0, v)[:2], P(u1, v)[:2], 0); g0 = min(G(*K.P(t, 0)[:2]) for t in (0, K.l / 2, K.l)); g1 = max(G(*K.P(t, 0)[:2]) for t in (0, K.l / 2, K.l)); K.caixa(0, K.l, g0 - .1, g1 + .15 + h, -.25, .25, "Pintura" if cor else "Concreto", cor or (.9, .9, .88), .3)
            if verde: [bucha(m, *K.P(t, g1 + .2 + h, .06 * math.sin(t * 5))[:3], .26 + .06 * math.sin(t * 7), int(t * 10)) for t in np.arange(.3, K.l, .8)]
        if "jardineira" in p: mureta(*p["jardineira"], F - .1 + .05, .42, None, True)
        if "muro" in p: mureta(-1.2, -.9, F, 1.1, hx(p["muro"]), False); K = Parede(m, P(-.6, F)[:2], P(-.6, .2)[:2], 0); g0 = G(*K.P(K.l / 2, 0)[:2]); K.caixa(0, K.l, g0 - .8, g0 + 1.35, -.08, .08, "Pintura", hx(p["muro"]), .3)
        if "saida" in p: c = P(p["saida"], F - 2.2); m.text("SAÍDA", 2.2, .9, (*c[:2], c[2] + .012), W.yaw, "Faixa", BRc, flat=True)
        for i, (u, v) in enumerate(p.get("palmeiras", ())): c = P(u, min(v, F - .8), .1); palmeira(m, *c, 5.6 + .8 * (i % 2), l["id"] + i); m.lathe([(0, 0), (.95, 0), (.95, .28), (.8, .28), (.8, .2), (0, .22)], "Concreto", (.85, .85, .82), 18, (c[0], c[1], c[2] + .05)); [bucha(m, c[0] + .5 * math.cos(k * 1.05), c[1] + .5 * math.sin(k * 1.05), c[2] + .4, .24, k) for k in range(0, 6, 2)]
        for u in p.get("abrigo", ()): c = x["leva"](P(u, F)[:2], 1.5); g = x["grad"](*c); x["inst"]("SM_AbrigoOnibus", *c, G(*c) + .15, math.atan2(-g[1], -g[0]) + PI / 2); x["OBST"].append((*c, 2.6))
    print("patios de referencia: faces", len(m.f), "carros", n); return m
def mosaico(m, x, a, b, ate=5.2, lado=.42):
    """Calcada em ladrilho paulista: preto, branco e as quatro diagonais, na faixa livre entre a guia e a fachada."""
    P0, P1 = np.array(a, float), np.array(b, float); L = math.dist(a, b); t = (P1 - P0) / L; n = np.array((t[1], -t[0])); G, D, dono = x["G"], x["D"], x["dono"]; PRT, BRN = (.055, .055, .06), (.78, .77, .73); k = 0
    I, J = int(L / lado), int(ate / lado) + 1; pts = [(i, j, P0 + t * lado * (i + .5) + n * lado * (j + .5)) for i in range(I) for j in range(-2, J)]; d = x["sdf"](np.array([p for *_, p in pts]))
    for (i, j, c), dd in zip(pts, d):
        if not .32 < dd < ate or dono(c): continue
        q = [c + t * lado * .49 * e + n * lado * .49 * f for e, f in ((-1, 1), (-1, -1), (1, -1), (1, 1))]; q = [(p[0], p[1], G(*p) + .158) for p in q]; q = q if (q[1][0] - q[0][0]) * (q[2][1] - q[0][1]) > (q[1][1] - q[0][1]) * (q[2][0] - q[0][0]) else q[::-1]; h = (i % 4 + 2 * (j % 4)) % 6; k += 1
        if h in (0, 3): m.face(q, "Placa", PRT if h else BRN, dirt=.25)
        else: r = h % 4; z = q[r:] + q[:r]; m.face(z[:3], "Placa", PRT, dirt=.25); m.face([z[0], z[2], z[3]], "Placa", BRN, dirt=.25)
    print("calcada em mosaico: pecas", k)
def canteiro(m, x, SEG, nome="Avenida dos Autonomistas"):
    """Canteiro central: mureta de pedra baixa, grama e arbustos onde a base mostra duas pistas com ilha no meio."""
    D, G, sdf, grad = x["D"], x["G"], x["sdf"], x["grad"]; feitos = []; r = random.Random(5); n = 0
    for s in SEG:
        if s[5] != nome or s[6] != "primary": continue
        L = math.dist(s[:2], s[2:4]); t = np.array([(s[2] - s[0]) / L, (s[3] - s[1]) / L]) if L else None
        if L < 3 or not x["perto"](s[:2]): continue
        for e in (1, -1):
            nn = np.array([-t[1], t[0]]) * e; U = np.arange(.6, L, 1.2); V = np.arange(s[4] - .2, s[4] + 7.5, .25); Q = np.array([[s[0] + t[0] * u + nn[0] * v, s[1] + t[1] * u + nn[1] * v] for u in U for v in V]); d = sdf(Q).reshape(len(U), len(V)); ant = None
            for i, u in enumerate(U):
                dentro = np.nonzero(d[i] > .12)[0]; larg = 0
                if len(dentro) and dentro[0] * .25 < 1.6:
                    f = dentro[0]; g = f
                    while g + 1 < len(V) and d[i][g + 1] > .12: g += 1
                    larg = V[g] - V[f] if g + 1 < len(V) else 0
                c = np.array(s[:2]) + t * u + nn * (V[f] + larg / 2) if 1.1 < larg < 6.5 else None
                if c is None or any(math.dist(c, q) < 1.0 for q in feitos): ant = None; continue
                w = min(1.5, larg / 2 - .3); atual = (c, w)
                if ant is not None and x["livre"](c, .2):
                    (c0, w0), (c1, w1) = ant, atual; N = lambda c, k, z: (c[0] + nn[0] * k, c[1] + nn[1] * k, G(*c) + z); topo = [N(c0, -w0, .34), N(c1, -w1, .34), N(c1, w1, .34), N(c0, w0, .34)]; up = (topo[1][0] - topo[0][0]) * (topo[2][1] - topo[0][1]) > (topo[1][1] - topo[0][1]) * (topo[2][0] - topo[0][0]); m.face(topo if up else topo[::-1], "Grama", UM); n += 1
                    for k in (-1, 1):
                        A, B = N(c0, w0 * k, 0)[:2], N(c1, w1 * k, 0)[:2]; K = x["Parede"](m, A, B, 0); g_ = G(*c0); K.caixa(0, K.l, g_ - .1, g_ + .47, -.11, .11, "Concreto", (.62 + .1 * (i % 3), .58 + .08 * (i % 3), .52 + .06 * (i % 2)), .3)
                    if i % 3 == 0: bucha(m, c1[0] + r.uniform(-.3, .3), c1[1], G(*c1) + .45, r.uniform(.28, .5), i)
                feitos.append(tuple(c)) if ant is None or i % 2 == 0 else None; ant = atual
    print("canteiro central: trechos", n)
FOLHAS = []
def bucha(m, x, y, z, r, sem=0):
    """arbusto pequeno: so a posicao; a folhagem entra no Unreal com as trepadeiras (03_mapa.py desce 25 cm)"""
    FOLHAS.append([round(x, 2), round(y, 2), round(z - r * .6 + .25, 2), round(r * .85, 2)])
