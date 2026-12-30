"""Monta o bairro Km 18 inteiro por setores (A1 a H6). Detalhe maximo no nucleo comercial e na frente da estacao; o resto do bairro recebe ruas, fachadas e mobiliario completos em malhas por setor.
blender -b --factory-startup --python scripts/unreal/trecho.py
Fontes: art/unreal/trecho.json (pegadas, eixos e relevo) e satelite.json (alturas, copas, maos, lombadas e faixas). Divisao de lotes, fachadas, cores e recuos sao aproximacao visual."""
import sys, os, math, json, random, time, glob, hashlib, pickle, gc
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import re, bpy, numpy as np
from malha import Malha, exporta
import lojas, desenhos, referencias, planta
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../art/unreal"); T = json.load(open(ROOT + "/trecho.json", encoding="utf-8")); T0 = time.time(); SAT = json.load(open(ROOT + "/satelite.json", encoding="utf-8")); FER = json.load(open(ROOT + "/ferrovia.json", encoding="utf-8")); CATALOGO = json.load(open(ROOT + "/../../public/data/catalogo.json", encoding="utf-8"))
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
HX, HY0, HY1 = 165, -150, 185                     # nucleo comercial: um objeto por lote
AX0, AY0, AX1, AY1 = T["area"]; AX1, AY1 = AX0 + 8 * 262.5, AY0 + 6 * 247.5; LIMITE = [tuple(p) for p in T["limite"]]
FRENTE = (-320., 335., 40., 475.)                 # frente da Estacao Comandante Sampaio na Avenida dos Autonomistas, com o mesmo detalhe do nucleo
setor = lambda x, y: "ABCDEFGH"[min(7, max(0, int((x - AX0) // 262.5)))] + str(min(6, max(1, 1 + int((y - AY0) // 247.5))))      # identificador estavel: coluna oeste-leste, linha sul-norte
nucleo = lambda x, y, k=0: abs(x) < HX - k and HY0 + k < y < HY1 - k
frente_est = lambda x, y, k=0: FRENTE[0] + k < x < FRENTE[2] - k and FRENTE[1] + k < y < FRENTE[3] - k
OSM = json.load(open(ROOT + "/osm-bairro.json", encoding="utf-8")); ESTAC = next([tuple(q) for q in a["anel"]] for a in OSM["areas"] if a["id"] == 464231221)[::-1]   # estacionamento diante da estacao
_aj = ROOT + "/ajustes.json"; AJ = json.load(open(_aj, encoding="utf-8")) if os.path.exists(_aj) else dict(lotes={}, remover=[], incluir=[])    # feito a mao; o gerador so le
CATALOGO_ = json.load(open(ROOT + "/../../public/data/catalogo.json", encoding="utf-8"))
S = 2.6                                          # calcada
L_ = lambda v: v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4
def hx(h): return tuple(L_(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4))
# ---------------------------------------------------------------- relevo
Hh = np.array(T["relief"]["heights"])
for _ in range(5): p = np.pad(Hh, 1, mode="edge"); Hh = (p[1:-1, 1:-1] * 4 + (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:]) * 2 + p[:-2, :-2] + p[2:, 2:] + p[:-2, 2:] + p[2:, :-2]) / 16
def grade(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); u = np.clip((x - T["relief"]["x0"]) / 10, 0, Hh.shape[1] - 1.001); v = np.clip((y - T["relief"]["y0"]) / 10, 0, Hh.shape[0] - 1.001); i, j = u.astype(int), v.astype(int); a, b = u - i, v - j
    a, b = a * a * (3 - 2 * a) * .5 + a * .5, b * b * (3 - 2 * b) * .5 + b * .5
    return (Hh[j, i] * (1 - a) + Hh[j, i + 1] * a) * (1 - b) + (Hh[j + 1, i] * (1 - a) + Hh[j + 1, i + 1] * a) * b
G = lambda x, y: float(grade(x, y))
# ---------------------------------------------------------------- eixos e distancia
SEG = []
for s in T["streets"]:
    if s["kind"] in ("footway", "path", "steps", "pedestrian"): continue
    if s["kind"] == "service" and s.get("contexto") and any(-230 < p[0] < -130 and 398 < p[1] < 470 for p in s["line"]): continue   # vias internas do estacionamento: o patio e desenhado a parte
    half = {"service": 2.3, "secondary": 6.4, "primary": 7.5, "tertiary": 5.0}.get(s["kind"], 4.4); dy = 0
    if s["kind"].startswith("primary") or s["kind"].endswith("_link"): half = max(2.7, (s.get("faixas") or (3 if s["kind"] == "primary" else 1)) * 1.68 + .15)   # largura pelo numero de faixas do OpenStreetMap; sobra o canteiro central
    if s["name"] == "Avenida Hildebrando de Lima": dy = -2.4       # eixo OSM deslocado em relacao as pegadas
    for a, b in zip(s["line"], s["line"][1:]):
        if math.dist(a, b) > .01: SEG.append((a[0], a[1] + dy, b[0], b[1] + dy, half, s["name"], s["kind"], SAT["vias"].get(str(s["osmId"]), {}).get("maoUnica", False), bool(s.get("ponta"))))
CEL = 40.; PERTO = {}; N_FIXO = next((i for i, q in enumerate(SEG) if q[8]), len(SEG))
def usa_vias(n):
    """Eixos considerados por sdf(): o parcelamento usa so os primeiros N_FIXO, para completar uma via la fora nao redividir os lotes prontos."""
    global A, DIR, LEN, CROSS
    A = np.array([q[:5] for q in SEG[:n]]); DIR = A[:, 2:4] - A[:, :2]; LEN = np.hypot(*DIR.T); DIR = DIR / LEN[:, None]; CROSS = np.abs(DIR[:, None, 0] * DIR[None, :, 1] - DIR[:, None, 1] * DIR[None, :, 0]) > .5; PERTO.clear()
usa_vias(N_FIXO)
def candidatos(gx, gy):
    """Eixos que podem ser os mais proximos para pontos da celula (raio de 60 m); sem nenhum, todos."""
    k = (gx, gy)
    if k not in PERTO:
        c = np.array(((gx + .5) * CEL, (gy + .5) * CEL)); r = c - A[:, :2]; u = np.clip((r * DIR).sum(1), 0, LEN); q = np.hypot(*(r - DIR * u[:, None]).T) - A[:, 4]; i = np.nonzero(q < 28.3 + max(32., q.min() + 28.3))[0]; PERTO[k] = (i, A[i], DIR[i], LEN[i], CROSS[np.ix_(i, i)])
    return PERTO[k]
def sdf(P, full=False):
    """Distancia assinada ate a guia (negativo = pista), com esquinas arredondadas em raio de 5 m."""
    P = np.asarray(P, float).reshape(-1, 2); out = np.empty(len(P)); idx = np.empty(len(P), int); sec = np.empty(len(P)); cel = np.floor(P / CEL).astype(int)
    if len(P) < 9: grupos = {}; [grupos.setdefault((a, b), []).append(i) for i, (a, b) in enumerate(cel.tolist())]; grupos = grupos.items()
    else: h = cel[:, 0] * 100003 + cel[:, 1]; o = np.argsort(h, kind="stable"); m = np.nonzero(np.diff(h[o]))[0] + 1; grupos = [(tuple(cel[g[0]]), g) for g in np.split(o, m)]
    for (gx, gy), g in grupos:
        g = np.asarray(g); ii, A_, D_, L_n, C_ = candidatos(gx, gy)
        for k in range(0, len(g), 4000):
            gg = g[k:k + 4000]; q = P[gg]; rx = q[:, None, 0] - A_[None, :, 0]; ry = q[:, None, 1] - A_[None, :, 1]; t = np.clip(rx * D_[:, 0] + ry * D_[:, 1], 0, L_n)
            d = np.hypot(rx - t * D_[:, 0], ry - t * D_[:, 1]) - A_[:, 4]; i = d.argmin(1); a = d[np.arange(len(q)), i]; b = np.where(C_[i], d, 1e9).min(1); R = 5.
            r = R - np.hypot(np.maximum(R - a, 0), np.maximum(R - b, 0)); out[gg] = np.where((a < R) & (b < R) & (a > 0) & (b > 0), r, np.minimum(a, b)); idx[gg] = ii[i]; sec[gg] = b
    return (out, idx, sec) if full else out
D = lambda x, y: float(sdf([(x, y)])[0])
def grad(x, y, e=.25): d = sdf([(x + e, y), (x - e, y), (x, y + e), (x, y - e)]); g = np.array([d[0] - d[1], d[2] - d[3]]); n = np.hypot(*g); return g / n if n > 1e-6 else np.array([1., 0.])
def levaN(P, alvo):
    """leva() para muitos pontos de uma vez."""
    P = np.array(P, float).reshape(-1, 2); e = .25
    for _ in range(4):
        n = len(P); d = sdf(np.concatenate([P, P + (e, 0), P - (e, 0), P + (0, e), P - (0, e)])).reshape(5, n); g = np.stack([d[1] - d[2], d[3] - d[4]], 1); h = np.hypot(*g.T); g = np.where(h[:, None] > 1e-6, g / np.maximum(h, 1e-6)[:, None], (1., 0.)); P = P + g * (alvo - d[0])[:, None]
    return P
def leva(p, alvo):
    p = np.array(p, float)
    for _ in range(4): p = p + grad(*p) * (alvo - D(*p))
    return p
# ---------------------------------------------------------------- poligonos
def area(q): return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(q, q[1:] + q[:1])) / 2
def dentro(p, q):
    r = False
    for (ax, ay), (bx, by) in zip(q, q[1:] + q[:1]):
        if (ay > p[1]) != (by > p[1]) and p[0] < (bx - ax) * (p[1] - ay) / (by - ay) + ax: r = not r
    return r
def limpa(q, tol=.35):
    q = [tuple(p) for p in q]; ch = True
    while ch and len(q) > 3:
        ch = False
        for i in range(len(q)):
            a, b, c = q[i - 1], q[i], q[(i + 1) % len(q)]; l = math.dist(a, c)
            if math.dist(a, b) < .25 or l < .05 or abs((c[0] - a[0]) * (b[1] - a[1]) - (c[1] - a[1]) * (b[0] - a[0])) / l < tol * .4: q.pop(i); ch = True; break
    return q
def corta(q, p, n):
    s = [(v[0] - p[0]) * n[0] + (v[1] - p[1]) * n[1] for v in q]; s = [1e-5 if abs(k) < 1e-5 else k for k in s]
    if min(s) > 0: return [q], []
    if max(s) < 0: return [], [q]
    R = []
    for i, v in enumerate(q):
        j = (i + 1) % len(q); R.append([v, s[i] > 0, False])
        if (s[i] > 0) != (s[j] > 0): t = s[i] / (s[i] - s[j]); R.append([(v[0] + (q[j][0] - v[0]) * t, v[1] + (q[j][1] - v[1]) * t), None, True])
    X = sorted((i for i, r in enumerate(R) if r[2]), key=lambda i: R[i][0][0] * -n[1] + R[i][0][1] * n[0]); par = {}
    for a, b in zip(X[::2], X[1::2]): par[a] = b; par[b] = a
    res = ([], [])
    for lado in (True, False):
        vis = set()
        for st in range(len(R)):
            if R[st][2] or R[st][1] != lado or st in vis: continue
            ring = []; i = st; n_ = 0
            while n_ < 4 * len(R):
                n_ += 1
                if R[i][2]: ring.append(R[i][0]); i = par[i]; ring.append(R[i][0]); i = (i + 1) % len(R)
                else: vis.add(i); ring.append(R[i][0]); i = (i + 1) % len(R)
                if i == st: break
            ring = limpa(ring, .1)
            if len(ring) > 2 and area(ring) > 4: res[0 if lado else 1].append(ring)
    return res
def recuo(q, d):
    out = []
    for i in range(len(q)):
        a, b, c = np.array(q[i - 1]), np.array(q[i]), np.array(q[(i + 1) % len(q)]); u, v = b - a, c - b; u /= np.hypot(*u) + 1e-9; v /= np.hypot(*v) + 1e-9; n = np.array([-u[1] - v[1], u[0] + v[0]]); k = 1 + u @ v
        out.append(tuple(b + n * d / max(k, .35)))
    return out if area(out) > .3 * area(q) else None
def retangulo(q):
    best = None
    for a, b in zip(q, q[1:] + q[:1]):
        l = math.dist(a, b)
        if l < 1: continue
        t = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); U = [p[0] * t[0] + p[1] * t[1] for p in q]; V = [-p[0] * t[1] + p[1] * t[0] for p in q]; ar = (max(U) - min(U)) * (max(V) - min(V))
        if best is None or ar < best[0]: best = (ar, t, min(U), max(U), min(V), max(V))
    return best
def faces_rua(q, lim=17, minimo=2.2):
    out = []
    for i, (a, b) in enumerate(zip(q, q[1:] + q[:1])):
        l = math.dist(a, b)
        if l < max(minimo, .01): continue
        m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); n = ((b[1] - a[1]) / l, -(b[0] - a[0]) / l); d, e = sdf([m, (m[0] + n[0], m[1] + n[1])])
        if d < lim and (d - e > .72 or not minimo): out.append((i, l, d, n))
    return out
# ---------------------------------------------------------------- parcelamento
R = random.Random(1818); LOTES = []
ANCORAS = {q["id"] for q in CATALOGO_["locais"] if q.get("interior")}                # lojas exploraveis escolhem o lote primeiro
MARCOS = {"Minimercado Extra": (-80, -15), "Drogasil": (2.8, -63.4)}
def parcela(q, nivel, hero):
    ar = area(q)
    if ar < 22: return
    if hero and nivel and not nucleo(*(c := (sum(p[0] for p in q) / len(q), sum(p[1] for p in q) / len(q)))) and not frente_est(*c): hero = False
    fr = faces_rua(q)
    if not fr or nivel > 5:
        if ar > 700 and nivel < 9:
            _, t, u0, u1, v0, v1 = retangulo(q); n = t if u1 - u0 > v1 - v0 else (-t[1], t[0]); m = (u0 + u1) / 2 if u1 - u0 > v1 - v0 else (v0 + v1) / 2
            for k in sum(corta(q, (n[0] * m, n[1] * m), n), []): parcela(k, nivel + 1, hero)
        else: LOTES.append(dict(q=q, fundo=True, hero=hero))
        return
    if ar < 330: LOTES.append(dict(q=q, fundo=False, hero=hero)); return
    i, l, _, n = max(fr, key=lambda f: f[1]); a, b = q[i], q[(i + 1) % len(q)]; t = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); prof = max((a[0] - p[0]) * n[0] + (a[1] - p[1]) * n[1] for p in q)
    if prof > 23: k = R.uniform(13, 18); fora, res = corta(q, (a[0] - n[0] * k, a[1] - n[1] * k), n)
    else: fora, res = [q], []
    if l < 8 and prof <= 23: LOTES.append(dict(q=q, fundo=False, hero=hero)); return
    for f in fora:
        U = [(p[0] - a[0]) * t[0] + (p[1] - a[1]) * t[1] for p in f]; u, u1 = min(U), max(U)
        while f and u1 - u > 13:
            u += R.choice((6.2, 7, 8, 8.6, 10, 12));
            dir_, esq = corta(f, (a[0] + t[0] * u, a[1] + t[1] * u), t)
            for k in esq: LOTES.append(dict(q=k, fundo=not faces_rua(k), hero=hero))
            if len(dir_) != 1: [LOTES.append(dict(q=k, fundo=not faces_rua(k), hero=hero)) for k in dir_]; f = None; break
            f = dir_[0]
        if f: LOTES.append(dict(q=f, fundo=not faces_rua(f), hero=hero))
    for k in res: parcela(k, nivel + 1, hero)
for c in FER["construcoes"]:                                           # norte da Autonomistas, OpenStreetMap; no fim da lista para nao mudar os lotes anteriores
    q = [tuple(p) for p in c["anel"]]; q = q if area(q) > 0 else q[::-1]; m = (sum(p[0] for p in q) / len(q), sum(p[1] for p in q) / len(q))
    if area(q) > 20 and AX0 < m[0] < AX1 and AY0 < m[1] < AY1 and not any(dentro(m, b["ring"]) or math.dist(m, b["center"]) < 9 for b in T["buildings"]): T["buildings"].append(dict(id=c["id"], ring=q, center=m, area=area(q)))
for c in json.load(open(ROOT + "/complemento.json", encoding="utf-8")):     # telhados detectados por satelite sem contorno no cadastro
    if not nucleo(*c["center"], -20): T["buildings"].append(c)
LARGO = (-215., 453., -140., 481.)                                       # frente da estacao: fica livre para a chegada a pe
T["buildings"] = [b for b in T["buildings"] if not any(LARGO[0] < x < LARGO[2] and LARGO[1] < y < LARGO[3] for x, y in (*b["ring"], b["center"])) and not dentro(b["center"], ESTAC)]
for b in T["buildings"]:
    q = limpa(b["ring"]); cx, cy = b["center"]; hero = nucleo(cx, cy) or frente_est(cx, cy) or any(frente_est(*p) for p in q) and b["area"] > 900
    d, _, _ = sdf(q, True); q = [tuple(leva(p, S + .05)) if k < S + .05 else p for p, k in zip(q, d)]; q = limpa(q)
    if len(q) < 3 or area(q) < 16 or area(q) < .35 * b["area"]: continue
    m = next((k for k, c in MARCOS.items() if dentro(c, q) and b["area"] > 500 and k == "Minimercado Extra"), None)
    if m: LOTES.append(dict(q=q, fundo=False, hero=True, marco=m)); continue
    parcela(q, 0, hero)
for i, l in enumerate(LOTES): l["id"] = i                               # numero antes de qualquer retirada
usa_vias(len(SEG))
def borda(q, passo=.7):
    """pontos ao longo do contorno, nao so os cantos"""
    return [(a[0] + (b[0] - a[0]) * k / m, a[1] + (b[1] - a[1]) * k / m) for a, b in zip(q, q[1:] + q[:1]) for m in [max(1, int(math.dist(a, b) / passo))] for k in range(m)]
def livra(q):
    """corta na guia o lote que atravessa a rua (cantos fora dela, meio no asfalto) e fica com a parte maior"""
    for _ in range(8):
        P = borda(q); d = sdf(P); i = int(np.argmin(d))
        if float(d[i]) > S - .12: return q
        p = np.array(P[i]); g0 = grad(*p); melhor = []
        for g in (g0, -g0):
            x = p.copy()
            for _k in range(90):
                if D(*x) >= S + .05: break
                x = x + g * .2
            else: continue
            for r in corta(q, tuple(x), tuple(g))[0]:
                if len(r) > 2 and (not melhor or area(r) > area(melhor)): melhor = r
        q = limpa(melhor) if melhor else []
        if len(q) < 3 or area(q) < 16: return []
    return q
def arruma_lotes():
    """Depois do parcelamento: nenhum lote invade a calcada nem outro lote, e sobra estreita demais vira vao entre predios."""
    fora = est = cort = 0; grade_ = {}; bbq = lambda q: (min(p[0] for p in q), min(p[1] for p in q), max(p[0] for p in q), max(p[1] for p in q)); novo = []
    enc = lambda q, f=.9: [((c := (sum(p[0] for p in q) / len(q), sum(p[1] for p in q) / len(q)))[0] + (p[0] - c[0]) * f, c[1] + (p[1] - c[1]) * f) for p in q]
    def cruza(q):
        o = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]); E = list(zip(q, q[1:] + q[:1]))
        return any(o(a, b, c) * o(a, b, d) < 0 and o(c, d, a) * o(c, d, b) < 0 for i, (a, b) in enumerate(E) for c, d in E[i + 2:])
    def casco(P):
        P = sorted(set(P)); h = []
        for S_ in (P, P[::-1]):
            k = []
            for p in S_:
                while len(k) > 1 and (k[-1][0] - k[-2][0]) * (p[1] - k[-2][1]) - (k[-1][1] - k[-2][1]) * (p[0] - k[-2][0]) <= 0: k.pop()
                k.append(p)
            h += k[:-1]
        return h
    for l in LOTES:
        q = l["q"]; a0 = area(q)
        if cruza(q): q = limpa(casco(q))                              # contorno dobrado sobre si mesmo
        for _ in range(3):
            d = sdf(q)
            if float(min(d)) >= S + .02: break
            q = limpa([tuple(leva(p, S + .06)) if k < S + .05 else p for p, k in zip(q, d)])
            if len(q) < 3: break
        if len(q) > 2 and not l.get("marco"): q = livra(q)
        if len(q) < 3 or area(q) < max(16, .30 * a0) or float(min(sdf(q))) < S - .04: fora += 1; continue
        for tent in range(7):
            b = bbq(q); viz = {id(o): o for gx in range(int(b[0] // 20), int(b[2] // 20) + 1) for gy in range(int(b[1] // 20), int(b[3] // 20) + 1) for o in grade_.get((gx, gy), ())}.values(); e = enc(q)
            o = next((o for o in viz if o["_b"][0] < b[2] and b[0] < o["_b"][2] and o["_b"][1] < b[3] and b[1] < o["_b"][3] and (any(dentro(p, o["q"]) for p in e) or any(dentro(p, q) for p in enc(o["q"])))), None)
            if not o: break
            if tent == 6: q = []; break
            melhor = None
            for a, c in zip(o["q"], o["q"][1:] + o["q"][:1]):
                k = math.dist(a, c)
                if k < .4: continue
                for r in corta(q, a, ((c[1] - a[1]) / k, -(c[0] - a[0]) / k))[0]: melhor = r if melhor is None or area(r) > area(melhor) else melhor
            q = melhor or []; cort += 1
            if len(q) < 3 or area(q) < 22: q = []; break
        if not q or float(min(sdf(q))) < S - .04 and not l.get("marco"): fora += 1; continue
        r = retangulo(q)
        if min(r[3] - r[2], r[5] - r[4]) < 2.25: est += 1; continue
        l["q"] = q; l["_b"] = bbq(q); novo.append(l); [grade_.setdefault((gx, gy), []).append(l) for gx in range(int(l["_b"][0] // 20), int(l["_b"][2] // 20) + 1) for gy in range(int(l["_b"][1] // 20), int(l["_b"][3] // 20) + 1)]
    print("lotes arrumados: recortados", cort, "retirados por sobreposicao ou calcada", fora, "estreitos", est); LOTES[:] = novo
if N_FIXO < len(SEG):                                                  # lotes tocados pelas pontas de via: recuam da pista e podem ganhar frente
    _cx = [q[:4] for q in SEG[N_FIXO:]]; _n = 0; _novo = []
    for l in LOTES:
        q = l["q"]; m = (sum(p[0] for p in q) / len(q), sum(p[1] for p in q) / len(q))
        if any(min(a, c) - 45 < m[0] < max(a, c) + 45 and min(b, d) - 45 < m[1] < max(b, d) + 45 for a, b, c, d in _cx):
            d = sdf(q)
            if float(min(d)) < S + .05 - .01: a0 = area(q); q = limpa([tuple(leva(p, S + .05)) if k < S + .05 else p for p, k in zip(q, d)]); _n += 1; q = q if len(q) > 2 and area(q) > max(16, .35 * a0) else None
            q = livra(q) if q else q
            if not q: continue
            l["q"] = q; l["fundo"] = not faces_rua(q)
        _novo.append(l)
    print("lotes junto das pontas de via: recuados", _n, "retirados", len(LOTES) - len(_novo)); LOTES[:] = _novo
arruma_lotes()
if not os.environ.get("SEM_PLANTA"): planta.aplica(LOTES, referencias.UNID, ANCORAS, CATALOGO_, dict(dentro=dentro, area=area, setor=setor, nucleo=nucleo, frente_est=frente_est, faces_rua=faces_rua)); arruma_lotes()
_sid = lambda l: (lambda c: f"{setor(*c)}-{round(c[0])}_{round(c[1])}")((sum(p[0] for p in l["q"]) / len(l["q"]), sum(p[1] for p in l["q"]) / len(l["q"]))); referencias.aplica(LOTES, _sid)
for l in LOTES:
    i = l["id"]; q = l["q"]; l["c"] = (sum(p[0] for p in q) / len(q), sum(p[1] for p in q) / len(q)); l["a"] = area(q); l["r"] = random.Random(i * 7919 + 5); l["bb"] = (min(p[0] for p in q), min(p[1] for p in q), max(p[0] for p in q), max(p[1] for p in q)); l["fr"] = faces_rua(q)
GR = {}
for l in LOTES:
    for gx in range(int(l["bb"][0] // 20), int(l["bb"][2] // 20) + 1):
        for gy in range(int(l["bb"][1] // 20), int(l["bb"][3] // 20) + 1): GR.setdefault((gx, gy), []).append(l)
def dono(p, ex=None):
    for l in GR.get((int(p[0] // 20), int(p[1] // 20)), ()):
        if l is not ex and l["bb"][0] <= p[0] <= l["bb"][2] and l["bb"][1] <= p[1] <= l["bb"][3] and dentro(p, l["q"]): return l
for l in LOTES:                                                       # face virada para outra construcao nao e frente de rua
    l["fr"] = [f for f in l["fr"] if dono(tuple((np.array(l["q"][f[0]]) + l["q"][(f[0] + 1) % len(l["q"])]) / 2 + np.array(f[3]) * .45), l) is None]; l["_prin"] = max(l["fr"], key=lambda f: f[1])[0] if l["fr"] else None
    if "ref" in l: referencias.frentes(l, faces_rua)
print(f"{time.time()-T0:.0f}s lotes", len(LOTES), "detalhados", sum(l["hero"] for l in LOTES))
# ---------------------------------------------------------------- catalogo -> lote mais proximo com testada
LOC = [p for p in T["places"] if p["category"] in ("comercio", "servico")]; usados = {}; _tem = {p["id"] for p in LOC}; _nm = {p["name"].lower()[:16] for p in LOC}
RUA_ = ("Banco", "Farm", "Loja", "Artigos", "Roupas", "Restaurante", "Lanch", "Bar", "Padaria", "Posto", "Mercad", "Autope", "Servi", "Venda", "Beleza", "Casa", "Academia", "Curso", "Escola", "Dentista", "Gráfica", "Super", "Alimentos", "Papel", "Móveis", "Eletr", "Açougue", "Assist", "Lavand", "Hotel", "Igreja", "Clínica", "Cafet", "Conven", "Presentes", "Sucos", "Atacado", "Esporte")
FRENTE_REAL = {"Drogaria Comandante Sampaio": (-160., 364.)}          # endereco na avenida e relato de quem conhece o local; a coordenada da base cai no fundo do lote
LOC += sorted((dict(id=p["id"], name=p["nome"], at=FRENTE_REAL.get(p["nome"], p["at"]), num=(re.findall(r",? (\d{2,5})\b", p.get("endereco") or "") or [None])[0], category="comercio", tipo=p["tipo"], cat=True) for p in CATALOGO_["locais"] if p["grupo"] != "Transporte" and p["id"] not in _tem and not _tem & set(p.get("outrosIds", [])) and p["nome"].lower()[:16] not in _nm and p["tipo"].startswith(RUA_) and (p["id"] in ANCORAS or not nucleo(*p["at"]))), key=lambda p: (p["id"] not in ANCORAS, p["id"]))
for l in LOTES:                                                       # unidades do cadastro de referencia: endereco conferido vence a proximidade
    for i in l.get("ref", {}).get("catalogo", ()):
        c_ = next(p for p in CATALOGO_["locais"] if i in (p["id"], *p.get("outrosIds", []))); p = next((p for p in LOC if p["id"] in (c_["id"], *c_.get("outrosIds", []))), None)
        if p is None: p = dict(id=c_["id"], name=c_["nome"], at=c_["at"], category="comercio", tipo=c_["tipo"], cat=True); LOC.append(p)
        a, b = l["q"][l["_prin"]], l["q"][(l["_prin"] + 1) % len(l["q"])]; n = next(f[3] for f in l["fr"] if f[0] == l["_prin"]); usados[l["id"]] = p; l["local"] = p; p.update(num=(re.findall(r"\d{2,5}", l["ref"]["endereco"]) or [None])[-1], fachada=[(a[0] + b[0]) / 2 + n[0] * .3, (a[1] + b[1]) / 2 + n[1] * .3], associacao=f"unidade conferida, {l['ref']['id']}")
for p in LOC:
    if p.get("associacao", "").startswith("unidade conferida"): continue
    best = None
    for l in LOTES if not p.get("cat") else {id(l): l for a in (-1, 0, 1) for b in (-1, 0, 1) for l in GR.get((int(p["at"][0] // 20) + a, int(p["at"][1] // 20) + b), ())}.values():
        if not (l["hero"] or p.get("cat")) or not l["fr"] or l["id"] in usados or "ref" in l or l["a"] < 30: continue
        i, ln, d, n = max(l["fr"], key=lambda f: f[1]); a, b = l["q"][i], l["q"][(i + 1) % len(l["q"])]; m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); k = math.dist(m, p["at"]) + (0 if l.get("marco") != p["name"] else -200) + (200 if l.get("marco") and l["marco"] != p["name"] else 0)
        if best is None or k < best[0]: best = (k, l, m, n)
    if best and best[0] < (32 if not p.get("cat") else 24): usados[best[1]["id"]] = p; best[1]["local"] = p; p["fachada"] = [best[2][0] + best[3][0] * .3, best[2][1] + best[3][1] * .3]; p["associacao"] = f"lote mais proximo, {max(0, best[0]):.0f} m; aproximada"
_CT = {i: p for p in CATALOGO_["locais"] for i in (p["id"], *p.get("outrosIds", []))}
for p in LOC: p["tipo"] = p.get("tipo") or _CT.get(p["id"], {}).get("tipo")      # o levantamento antigo nao trazia o ramo
for l in LOTES:
    if "local" in l and (l.get("ref", {}).get("explora") or l["local"]["name"] in lojas.TIPOS):
        l["explora"] = l.get("ref", {}).get("explora") or lojas.TIPOS[l["local"]["name"]]; k = sum(q.get("explora") == l["explora"] for q in LOTES); l["chave"] = l["explora"] + (str(k) if k > 1 else ""); l["sala"] = lojas.sala(l, dentro)
        if not l["sala"]: print("REFERENCIAS loja sem espaco para o interior", l["local"]["name"], l["c"]); del l["sala"], l["explora"]
# ---------------------------------------------------------------- construcao
class Perto(list):
    """Lista de (x, y, raio) com consulta por celula de 8 m."""
    def __init__(s): super().__init__(); s.g = {}
    def append(s, o): super().append(o); s.g.setdefault((int(o[0] // 8), int(o[1] // 8)), []).append(o)
    def toca(s, p, r): a, b = int(p[0] // 8), int(p[1] // 8); return any((p[0] - o[0]) ** 2 + (p[1] - o[1]) ** 2 < (r + o[2]) ** 2 for i in (-1, 0, 1) for j in (-1, 0, 1) for o in s.g.get((a + i, b + j), ()))
INST = []; RAMPAS = Perto(); OBST = Perto(); INTERIORES = []; CHAO_BAIXO = []; TREPA = []; VASOS = []
def inst(n, x, y, z, yaw=0, s=1., c=(1, 1, 1)): INST.append([n, round(x, 3), round(y, 3), round(z, 3), round(math.degrees(yaw), 2), round(s, 3), *[round(k, 3) for k in c]])
_AL = SAT["altura"]; _AD = np.array(_AL["dm"], float).reshape(_AL["ny"], _AL["nx"]) / 10
def altura_sat(q):
    """Mediana da altura estimada por satelite dentro do lote; None sem evidencia suficiente."""
    xs, ys = [p[0] for p in q], [p[1] for p in q]; i0, i1 = (int(round((k - _AL["x0"]) / 2)) for k in (min(xs), max(xs))); j0, j1 = (int(round((k - _AL["y0"]) / 2)) for k in (min(ys), max(ys)))
    v = [_AD[j, i] for j in range(max(0, j0), min(_AL["ny"], j1 + 1)) for i in range(max(0, i0), min(_AL["nx"], i1 + 1)) if _AD[j, i] > 0 and dentro((_AL["x0"] + 2 * i, _AL["y0"] + 2 * j), q)]
    return float(np.median(v)) if len(v) >= 3 else None
CORES = [hx(h) for h in "E8DFCB F1EDE4 D9C7A3 E3C9A8 CFD5D3 B9C7C9 DDB892 C98F6B E9D8A6 D8DCCB C2B8A3 EFE3D0 B8A68F D7A98C A9B7A8 F3F0EA E5D3C3 9FB3BD".split()]
FORTE = [hx(h) for h in "B5382A 1F4E79 E0A526 2F6B4F 6B2737 D9622B 27313A F2F0EA 3C7A89 8C2F39".split()]
BASE = [hx(h) for h in "7B6A58 5F6468 8A4B36 A39A8A 4A4F52 6E5A48".split()]; FERRO = [hx(h) for h in "F2F2EE 2B2E31 6A4A35 8C9094 F2F2EE 3B4A3F".split()]
class Parede:
    """Plano de fachada com vaos reais; u ao longo da aresta, z vertical, d para fora."""
    def __init__(s, m, a, b, z0): s.m = m; s.a = a; s.l = math.dist(a, b); s.t = ((b[0] - a[0]) / s.l, (b[1] - a[1]) / s.l); s.n = (s.t[1], -s.t[0]); s.z = z0; s.yaw = math.atan2(s.t[1], s.t[0]); s.v = []; s.abertos = []
    def P(s, u, z, d=0): return (s.a[0] + s.t[0] * u + s.n[0] * d, s.a[1] + s.t[1] * u + s.n[1] * d, s.z + z)
    def vao(s, u, z, w, h, mod=None, c=(1, 1, 1)):
        s.v.append((u - w / 2, u + w / 2, z, z + h))
        if mod: p = s.P(u, z, 0); inst(mod, *p, s.yaw, 1, c)
    def muro(s, zb, zt, mat, tint, sujo=.55, prof=.17):
        U = sorted({0, s.l, *[k for v in s.v for k in v[:2]]}); Z = sorted({zb, zt, *[k for k in (.45, zt - .35) if zb < k < zt], *[min(zt, max(zb, k)) for v in s.v for k in v[2:]]}); su = lambda z: sujo if z < .2 else (sujo * .45 if z > zt - .1 else 0.)
        for z0, z1 in zip(Z, Z[1:]):
            if z1 - z0 < 1e-4: continue
            run = None
            for u0, u1 in zip(U, U[1:]):
                cu, cz = (u0 + u1) / 2, (z0 + z1) / 2; furo = any(v[0] < cu < v[1] and v[2] < cz < v[3] for v in s.v)
                if furo:
                    if run is not None: s.q(run, u0, z0, z1, mat, tint, su); run = None
                elif run is None: run = u0
            if run is not None: s.q(run, s.l, z0, z1, mat, tint, su)
        for x0, x1, z0, z1 in s.v:
            for q in ([(x0, z0, 0), (x0, z0, -prof), (x0, z1, -prof), (x0, z1, 0)], [(x1, z0, -prof), (x1, z0, 0), (x1, z1, 0), (x1, z1, -prof)], [(x0, z1, 0), (x0, z1, -prof), (x1, z1, -prof), (x1, z1, 0)], [(x0, z0, -prof), (x0, z0, 0), (x1, z0, 0), (x1, z0, -prof)], [(x0, z0, -prof), (x1, z0, -prof), (x1, z1, -prof), (x0, z1, -prof)]):
                if prof == 0 or ((x0, x1, z0, z1) in s.abertos and q[0][2] == q[1][2] == q[2][2] == -prof): continue
                s.m.face([s.P(u, z, d) for u, z, d in q], mat if q[2][2] != -prof or q[1][2] != -prof or q[0][2] != -prof else "Escuro", tint)
    def q(s, u0, u1, z0, z1, mat, tint, su, d=0): s.m.face([s.P(u0, z0, d), s.P(u1, z0, d), s.P(u1, z1, d), s.P(u0, z1, d)], mat, tint, dirt=[su(z0), su(z0), su(z1), su(z1)] if callable(su) else su)
    def caixa(s, u0, u1, z0, z1, d0, d1, mat, tint=(1, 1, 1), dirt=0., furos=False):
        if furos:                                                    # interrompe frisos e barrados nos vaos
            cut = sorted((v[0], v[1]) for v in s.v if v[2] < z1 - .01 and v[3] > z0 + .01); x = u0
            for a, b in cut:
                if a > x: s.caixa(x, min(a, u1), z0, z1, d0, d1, mat, tint, dirt)
                x = max(x, b)
            if x < u1 - .02: s.caixa(x, u1, z0, z1, d0, d1, mat, tint, dirt)
            return
        P = s.P
        if u1 - u0 < .01: return
        for q in ([(u0, z0, d1), (u1, z0, d1), (u1, z1, d1), (u0, z1, d1)], [(u0, z1, d1), (u1, z1, d1), (u1, z1, d0), (u0, z1, d0)], [(u0, z0, d0), (u1, z0, d0), (u1, z0, d1), (u0, z0, d1)], [(u0, z0, d0), (u0, z0, d1), (u0, z1, d1), (u0, z1, d0)], [(u1, z0, d1), (u1, z0, d0), (u1, z1, d0), (u1, z1, d1)]): s.m.face([P(*k) for k in q], mat, tint, dirt=dirt)
COM_CARRO = {"veiculos", "motos", "oficina", "funilaria", "lavarapido", "eletrica", "estacionamento", "borracharia", "autovidros", "posto"}; VISTOS = {}; LETRAS = {}; PILOTO = lambda l: l["id"] < 90000 and (l["hero"] or no_bairro(l["c"], 45)) and not os.environ.get("SEM_DESENHO")      # desenho proprio em todo o bairro; so o que fica alem do contorno do IBGE segue generico
def fachada(l, W, H, pisos, tipo, est, det):
    """Composicao da frente. Retorna altura do terreo."""
    if "ref" in l:
        if "sala" in l and l["_face"] == l["sala"]["face"]: lojas.frente(l, W, inst)
        return referencias.fachada(l, W, H, pisos, est, inst, G, dentro, OBST)
    if PILOTO(l):                                                     # desenho proprio, um por tipo de comercio e por modelo de casa
        if l["_face"] == (l["sala"]["face"] if "sala" in l else l["_prin"]) or "sala" in l and W.l > 5:
            if "sala" in l and l["_face"] == l["sala"]["face"]:
                lojas.frente(l, W, inst); s_ = l["sala"]
                for a, b in ((0, s_["u0"]), (s_["u1"], W.l)):
                    for i in range(int((b - a - .3) / 3.3)): W.vao(a + (b - a) * (i + .5) / int((b - a - .3) / 3.3), .02, 3.0, 2.8, "SM_PortaRolo_300x280", est["rolo"])
            if desenhos.fachada(l, W, H, pisos, tipo, est, inst, G, dentro, OBST): return
        else: return desenhos.lado(l, W, H, pisos, tipo, est, inst, G, dentro, OBST)
    cz = lambda u: max(-3.2, min(.28, G(*W.P(u, 0, .6)[:2]) + .17 - W.z))     # soleira na altura da calcada em frente
    r = l["r"]; L = W.l; cor, base, ferro, forte = est["cor"], est["base"], est["ferro"], est["forte"]; jan = est["jan"]; terreo = pisos[0]; loja = tipo in ("comercio", "mercado")
    if loja:
        n = max(1, int((L - .5) / 3.35)); lw = 3.0 if L >= 3.5 else 2.4; expl = "sala" in l and l["sala"]["face"] == l["_face"]
        if expl:                                                      # loja em que se entra: vaos reais, com sobra fechada por porta de rolo
            lojas.frente(l, W, inst); s_ = l["sala"]
            for a, b in ((0, s_["u0"]), (s_["u1"], L)):
                for i in range(int((b - a - .3) / 3.3)): W.vao(a + (b - a) * (i + .5) / int((b - a - .3) / 3.3), .02, 3.0, 2.8, "SM_PortaRolo_300x280", est["rolo"])
        if L >= 2.9:
            passo = (L - .3) / n; esc = r.randrange(n) if n > 2 and len(pisos) > 1 else -1; aberto = "local" in l or r.random() < .45
            for i in range(0 if expl else n):
                u = .15 + passo * (i + .5)
                if i == esc: W.vao(u, cz(u), .95, 2.35, "SM_Portao_Lambril_095", ferro); continue
                w = lw if passo > 3.1 else 2.4; mod = (r.choice(["SM_Vitrine_Porta_300x280", "SM_Vitrine_300x280", "SM_Vitrine_Branca_300x280", "SM_PortaRolo_Meia_300x280"]) if aberto else "SM_PortaRolo_300x280") if w > 2.9 else ("SM_Vitrine_240x280" if aberto else "SM_PortaRolo_240x280")
                if i == n - 1 and aberto and w > 2.9: mod = est["entrada"]
                if tipo == "mercado": mod = est["entrada"] if i % 3 == 1 else "SM_Vitrine_300x280"
                W.vao(u, cz(u), w, 2.8, mod, est["rolo"] if "Rolo" in mod else (1, 1, 1))
                if det > 1 and not aberto and r.random() < .3: inst("SM_Toldo_300", *W.P(u, 2.9, .02), W.yaw, 1, forte)
            if "local" in l or r.random() < .55:
                u0, u1 = .25, L - .25; W.caixa(u0, u1, terreo - .62, terreo + .18, 0, .2, "Letreiro", forte); W.caixa(u0 - .02, u1 + .02, terreo + .18, terreo + .22, 0, .23, "Aluminio", (.2, .2, .2))
                if det > 1 and L > 4 and r.random() < .4: inst("SM_PlacaLateral", *W.P(r.choice((.3, L - .3)), terreo + .95, .03), W.yaw, 1, forte)
                if "local" in l and det:
                    nome = l["local"]["name"].replace("Unidade KM18", "KM 18").replace("Legiao", "Legião"); claro = sum(forte) < 1.1; W.m.text(nome.upper() if r.random() < .5 else nome, (u1 - u0) * .86, .42, W.P(L / 2, terreo - .22, .2), W.yaw, "LuzLetreiro", (.95, .94, .9) if claro else (.04, .05, .07), .025)
                    num = l["local"].get("num")                       # numero do endereco publicado na fonte; lote sem fonte fica sem numero
                    if num: [inst(f"SM_Numero_{c}", *W.P(L - .32 - .125 * (len(num) - 1 - i), 2.62 if n else 2.2, .035), W.yaw) for i, c in enumerate(num)]
    elif tipo == "galpao":
        n = max(1, round(L / 6)); passo = L / n
        for i in range(n):
            u = passo * (i + .5)
            if i % 2 == 0 and passo > 3.4: W.vao(u, cz(u), 3.0, 2.8, "SM_PortaRolo_300x280", est["rolo"])
            elif i == 1: W.vao(u, cz(u), .9, 2.15, "SM_Porta_Ferro_90x215", ferro)
            for k in range(max(1, int(passo / 2.4))):
                uu = passo * i + passo * (k + .5) / max(1, int(passo / 2.4))
                if H > 4.9: W.vao(uu, H - 1.75, 2.0, 1.2, "SM_Janela_Alum_200x120" if det else None)
            if det: W.caixa(passo * i, passo * i + .3, -.3, H, 0, .14, "Pintura", base, .3)
    else:
        u = .9 if r.random() < .5 else L - .9; z = cz(u)
        if L > 2.2: W.vao(u, z, .9, 2.15, "SM_Porta_Madeira_90x215" if r.random() < .6 else "SM_Porta_Ferro_90x215", (1, 1, 1) if r.random() < .6 else ferro)
        u0, u1 = (1.7, L - .4) if u < L / 2 else (.4, L - 1.7); n = int((u1 - u0) / 2.6)
        for i in range(n): W.vao(u0 + (u1 - u0) * (i + .5) / n, 1.0, 1.5, 1.2, jan % "150x120")
    if l["_face"] == l.get("_prin") and not any(v[2] < .3 and v[3] - v[2] > 1.9 for v in W.v): W.vao(L / 2, cz(L / 2), .9, 2.15, "SM_Porta_Ferro_90x215", ferro)      # toda construcao de rua tem por onde entrar
    zp = terreo
    for k, hp in enumerate(pisos[1:]):                                # pavimentos superiores
        n = max(1, int((L - .4) / (2.9 if tipo != "predio" else 3.1))); passo = L / n; balc = est["balcao"] and tipo != "galpao" and L > 3.6
        for i in range(n):
            u = passo * (i + .5)
            if passo < 1.9: continue
            if balc and (i % 2 == 0 or tipo == "predio"): W.vao(u, zp + .14, 1.6, 2.15, "SM_PortaBalcao_160x215")
            else: W.vao(u, zp + 1.0, 2.0 if passo > 3.1 and r.random() < .4 else 1.5, 1.2, jan % ("150x120" if passo <= 3.1 else "150x120")); a_, b_ = W.v[-1][:2]; det and W.caixa(a_ - .1, b_ + .1, zp + .93, zp + 1.0, 0, .09, "Granito" if est["muretado"] else "Concreto", (1, 1, 1), .35); det and est["vidro"] and W.caixa(a_ - .12, b_ + .12, zp + 2.24, zp + 2.34, 0, .16, "Pintura", est["friso"], .15)
            if det > 1 and r.random() < (.35 if loja else .2) and passo > 2.7: inst("SM_ArCondicionado", *W.P(u + passo * .5 - .45, zp + .35, .02), W.yaw)
        if balc:
            a, b, pr = .15, L - .15, .95; W.caixa(a, b, zp - .02, zp + .12, 0, pr, "Concreto", (1, 1, 1), .3); W.caixa(a, b, zp - .06, zp - .02, 0, pr - .04, "Pintura", cor)
            if est["muretado"]: W.caixa(a, b, zp + .12, zp + 1.1, pr - .12, pr, "Pintura", cor, .25); W.caixa(a, a + .12, zp + .12, zp + 1.1, 0, pr, "Pintura", cor); W.caixa(b - .12, b, zp + .12, zp + 1.1, 0, pr, "Pintura", cor); W.caixa(a - .02, b + .02, zp + 1.1, zp + 1.15, pr - .15, pr + .03, "Granito"); W.m.face([W.P(b, zp + .12, pr - .12), W.P(a, zp + .12, pr - .12), W.P(a, zp + 1.1, pr - .12), W.P(b, zp + 1.1, pr - .12)], "Pintura", cor)
            else:
                g = "SM_GuardaCorpo_Vidro_100" if est["vidro"] else "SM_GuardaCorpo_Ferro_100"; n = max(1, round(b - a))
                for i in range(n): inst(g, *W.P(a + (b - a) * (i + .5) / n, zp + .12, pr - .05), W.yaw, 1, ferro)
                for u in (a + .04, b - .04): inst(g, *W.P(u, zp + .12, pr * .5), W.yaw + math.pi / 2, .92, ferro)
        elif det: W.caixa(0, L, zp - .08, zp + .06, 0, .06, "Pintura", est["friso"], .2)
        zp += hp
def telhado(m, l, q, z, est, r, det):
    """Telhado ceramico de duas ou quatro aguas sobre o retangulo envolvente."""
    _, t, u0, u1, v0, v1 = retangulo(q); n = (-t[1], t[0])
    if u1 - u0 < v1 - v0: t, n, u0, u1, v0, v1 = n, (-n[1], n[0]), v0, v1, -u1, -u0
    b = .42; w = (v1 - v0) / 2 + b; vm = (v0 + v1) / 2; k = math.tan(math.radians(19)); zb = z - b * k + .04; zc = zb + w * k; U0, U1 = u0 - b, u1 + b; q4 = r.random() < .45 and u1 - u0 > 2 * w
    P = lambda u, v, zz: (t[0] * u + n[0] * v, t[1] * u + n[1] * v, zz); R0, R1 = (U0 + w, U1 - w) if q4 else (U0, U1); sl = math.hypot(w, w * k); e = .07
    for s in (1, -1):
        A, B, C, E = (U0, vm - s * w), (U1, vm - s * w), (R1, vm), (R0, vm); f = [P(*A, zb), P(*B, zb), P(*C, zc), P(*E, zc)]; uv = [(U0, 0), (U1, 0), (R1, sl), (R0, sl)]
        if s < 0: f, uv = f[::-1], uv[::-1]
        m.face(f, "Telha", est["telha"], uv=[(a, c) for a, c in uv]); m.face([(x, y, zz - e) for x, y, zz in f[::-1]], "Madeira", (.6, .55, .5))
        g = [P(*A, zb - e), P(*B, zb - e), P(*B, zb), P(*A, zb)]; m.face(g if s > 0 else g[::-1], "Telha", (.6, .6, .6));
        if det: c0, c1 = P(A[0], A[1] - s * .07, zb - .08), P(B[0], B[1] - s * .07, zb - .08); m.tube([c0, c1], .065, "MetalPintado", (.75, .75, .74), 8)
    for s, ue, ur in ((-1, U0, R0), (1, U1, R1)):
        if q4: f = [P(ue, vm + s * -w, zb), P(ue, vm + s * w, zb), P(ur, vm, zc)]; m.face(f if s > 0 else f, "Telha", est["telha"], uv=[(vm - w, 0), (vm + w, 0), (vm, sl)])
        else:
            ui = u0 if s < 0 else u1; f = [P(ui, vm - s * (w - b), z - .02), P(ui, vm + s * (w - b), z - .02), P(ui, vm, zc - .05)]; m.face(f, "Pintura", est["cor"], dirt=.2)
            for ss in (1, -1): g = [P(ue, vm - ss * w, zb - e), P(ue, vm, zc - e), P(ue, vm, zc), P(ue, vm - ss * w, zb)]; m.face(g, "Madeira", (.7, .65, .6)); m.face(g[::-1], "Madeira", (.7, .65, .6))
    if det:
        m.tube([P(R0, vm, zc + .02), P(R1, vm, zc + .02)], .10, "Telha", est["telha"], 8)
        if q4: [m.tube([P(ue, vm + s * w, zb + .02), P(ur, vm, zc + .02)], .09, "Telha", est["telha"], 6) for ue, ur in ((U0, R0), (U1, R1)) for s in (1, -1)]
    return zc
def predio(l, m, det):
    r, q = l["r"], l["q"]; loc = l.get("local"); av = SEG[int(sdf([l["c"]], True)[1][0])][5] if l["fr"] else None; marco = l.get("marco")
    pc = {"Avenida Hildebrando de Lima": .6, "Avenida Olavo Bilac": .5, "Rua Professor José de Azevedo Minhoto": .55, "Avenida dos Autonomistas": .75}.get(av, .14)
    tipo = "mercado" if marco else "comercio" if "ref" in l else "comercio" if loc or (l["fr"] and l["a"] > 32 and r.random() < pc) else "galpao" if l["a"] > 420 or (l["fundo"] and l["a"] > 260) else "predio" if l["a"] > 130 and r.random() < .13 else "casa"
    np_ = 1 if tipo in ("galpao", "mercado") else r.choice((4, 4, 5)) if tipo == "predio" else r.choices((1, 2, 3), (.34, .54, .12))[0]
    if l["a"] < 45: np_ = min(np_, 2) if l["fr"] else 1
    if l["fundo"] and tipo == "casa": np_ = min(np_, 2)
    hs = altura_sat(q); l["hs"] = hs
    if hs and tipo not in ("galpao", "mercado"):                         # numero de pavimentos pela altura estimada
        np_ = max(1, min(18, round((hs - (.9 if tipo == "comercio" else .3)) / 2.9)))
        if np_ > 3 and tipo == "casa": tipo = "predio"
        elif np_ < 3 and tipo == "predio": tipo = "casa"
    pisos = [min(9.5, max(4.2, hs - .8)) if hs else r.uniform(5.2, 6.6)] if tipo == "galpao" else [min(7., max(4.4, hs - .8))] if hs and tipo == "mercado" else [r.uniform(5.2, 6.6)] if tipo == "galpao" else [5.0] if tipo == "mercado" else [3.7 if tipo == "comercio" else 2.95] + [2.85] * (np_ - 1); pisos = l["ref"].get("pisos", pisos) if "ref" in l else pisos; np_ = len(pisos); l["andar"] = pisos[0]; H = sum(pisos); forte = r.choice(FORTE); ferro = r.choice(FERRO)
    est = dict(cor=r.choice(CORES), base=r.choice(BASE), forte=forte, ferro=ferro, friso=r.choice(CORES[:4]), balcao=r.random() < (.8 if tipo == "predio" else .36), muretado=r.random() < .4, vidro=r.random() < .35, jan=r.choice(["SM_Janela_Alum_%s"] * 3 + ["SM_Janela_Preta_%s", "SM_Janela_Veneziana_%s", "SM_Janela_Veneziana_%s", "SM_Janela_Grade_%s"]), entrada=r.choice(["SM_Vitrine_Porta_300x280", "SM_Vitrine_Branca_300x280"]), rolo=r.choice([hx("9AA0A3"), hx("C9CCCB"), forte, hx("6E7F86")]), telha=tuple(k * r.uniform(.8, 1.12) for k in (1, 1, 1)))
    if tipo == "mercado": est.update(cor=hx("F0EDE6"), forte=hx("B5282A"))
    aj = AJ["lotes"].get(l.get("sid"), {}); est.update({k: hx(v) if isinstance(v, str) and len(v) == 6 else v for k, v in aj.items() if k in est})
    if "ref" in l: r.random(); referencias.estilo(l, est)
    elif r.random() < .12 and tipo in ("comercio", "casa"): est["cor"] = r.choice(FORTE)
    k_ = (int(l["c"][0] // 60), int(l["c"][1] // 60)); sg = lambda: (tipo, np_, tuple(round(k, 2) for k in est["cor"]), est["jan"], est["balcao"], est["muretado"]); rs = random.Random(l["id"] + 77)
    for _ in range(12):                                              # na mesma quadra, nenhuma combinacao se repete
        if sg() not in VISTOS.setdefault(k_, set()) or "ref" in l: break
        est["cor"] = rs.choice(CORES); est["jan"] = rs.choice(["SM_Janela_Alum_%s", "SM_Janela_Preta_%s", "SM_Janela_Veneziana_%s", "SM_Janela_Grade_%s"])
    VISTOS[k_].add(sg())
    if "sala" in l and "ref" not in l: est["forte"] = hx(lojas.COR[l["explora"]][0]); est["cor"] = hx("EFEBE1") if l["explora"] != "bar" else hx("C9A15A")
    fr = {f[0]: f for f in l["fr"]}; zs = [G(*(np.array(q[i]) * (1 - k) + np.array(q[(i + 1) % len(q)]) * k + np.array(fr[i][3]) * .6)) for i in fr for k in (.08, .3, .5, .7, .92)] or [G(*l["c"])]; z0 = max(zs) + (.17 if l["fr"] else .1); zmin = min(G(*p) for p in q) - z0 - .6; 
    if "sala" in l:                                                  # piso da sala acima do terreno na faixa da entrada; o fundo e escavado no solo
        s_ = l["sala"]; a, b = np.array(q[s_["face"]]), np.array(q[(s_["face"] + 1) % len(q)]); t = (b - a) / np.hypot(*(b - a)); nf = np.array((t[1], -t[0])); z0 = max(G(*(a + t * u - nf * v)) for u in np.linspace(s_["u0"], s_["u1"], 9) for v in (-.6, 0, .9)) + .13; zmin = min(G(*p) for p in q) - z0 - .6; CHAO_BAIXO.append((a, t, nf, s_["u0"] + .1, s_["u1"] - .1, .9, s_["p"] + .2, z0 - .12))
    l["z0"] = z0; l["H"] = H; l["tipo"] = tipo; l["est"] = est; l["pisos"] = np_
    mat = r.choices(("Pintura", "Pastilha", "Azulejo"), (.86, .07, .07))[0] if tipo in ("comercio", "predio") else "Pintura"; mat = "Pintura" if PILOTO(l) else mat; lat = r.choices(("Pintura", "Reboco", "Tijolo"), (.55, .27, .18))[0] if tipo != "mercado" else "Pintura"
    ceram = l["ref"].get("telha", False) if "ref" in l else tipo == "casa" and l["a"] / max(1, retangulo(q)[0]) > .84 and r.random() < .72; plat = 0 if ceram else r.uniform(.5, 1.0) if tipo != "galpao" else 1.1
    for i, (a, b) in enumerate(zip(q, q[1:] + q[:1])):
        if math.dist(a, b) < .12: continue
        W = Parede(m, a, b, z0); mid = W.P(W.l / 2, 0, .45); viz = dono(mid[:2], l) is not None
        if i in fr and not viz:
            l["_face"] = i; W.forte = est["forte"]; W.letras = LETRAS.setdefault(setor(*l["c"]), Malha()) if l["id"] < 90000 else None; fachada(l, W, H, pisos, tipo, est, det); W.muro(zmin, H + plat, mat, est["cor"])
            if "sala" in l and l["sala"]["face"] == i:
                lojas.casca(m, l, W, Parede); d_ = lojas.mobilia(l, W, G); INTERIORES.append(d_); u = lojas.vaos(l["sala"])[lojas.porta(l["sala"])]; dg = z0 + .03 - (G(*W.P(u, 0, .5)[:2]) + .14); print("sala", d_["nome"], l["sala"], "degrau", round(dg, 2), len(d_["moveis"]), "moveis")
                k = 1
                while dg - .17 * k > .02: W.caixa(u - 1.7, u + 1.7, -1.0, .03 - .17 * k, 0, .34 * k + .3, "Concreto", dirt=.2); k += 1   # degraus ate a calcada
                for e in (-1, 1): x = W.P(u + e * 1.85, 0, .35); VASOS.append([round(x[0], 3), round(x[1], 3), round(G(*x[:2]) + .14, 3)]); OBST.append((*x[:2], .4))
            if det:
                if tipo != "mercado" and r.random() < .75 and not l.get("desenho"): h = r.choice((.45, .9, 1.15)); W.caixa(0, W.l, zmin, h, 0, .025, r.choice(("Azulejo", "Pintura", "Pintura", "Granito")), est["base"], .45, furos=True)
                if plat: W.caixa(-.03, W.l + .03, H + plat, H + plat + .07, -.2, .06, "Concreto", (1, 1, 1), .35); r.random() < .5 and W.caixa(0, W.l, H - .1, H + .05, 0, .09, "Pintura", est["friso"], .2)
                if W.l > 3 and r.random() < .7: u = r.choice((.1, W.l - .1)); x = W.P(u, zmin, .06); W.m.tube([x, W.P(u, H + plat * .3, .06)], .045, "Plastico", hx("D8D6CE") if r.random() < .7 else est["cor"], 8)
                if det > 1 and W.l > 3.5 and tipo != "mercado":
                    u = r.uniform(.4, W.l - .4)
                    if not any(v[0] - .4 < u < v[1] + .4 and v[2] < 2.2 for v in W.v): inst("SM_MedidorLuz", *W.P(u, .95, .0), W.yaw)
        else:
            if det and not viz and W.l > 2.4 and tipo != "mercado":
                z = 0
                for k, hp in enumerate(pisos):
                    for j in range(int(W.l / 4.2)):
                        if r.random() < .55: g = r.random() < .5; W.vao(W.l * (j + .5) / int(W.l / 4.2), z + (1.6 if g else 1.0), .6 if g else 1.2, .6 if g else 1.2, "SM_Basculante_60x60" if g else est["jan"] % "120x120")
                    z += hp
                if r.random() < .5: u = r.uniform(.3, W.l - .3); m.tube([W.P(u, zmin, .05), W.P(u, H, .05)], .04, "Plastico", hx("C9C6BC"), 6)
            W.muro(zmin, H + plat, mat if lat == "Pintura" else lat, est["cor"] if lat == "Pintura" else (1, 1, 1))
            if plat and det: W.caixa(0, W.l, H + plat, H + plat + .05, -.17, .03, "Concreto", (1, 1, 1), .4)
    if ceram and not l.get("reto"): l["topo"] = telhado(m, l, q, z0 + H, est, r, det); m.poly(q, z0 + H - .05, "Reboco"); return
    ri = recuo(q, .15); zr = z0 + H + (.05 if plat < .7 else .25); l["topo"] = z0 + H + plat
    if ri and det:
        for a, b in zip(ri, ri[1:] + ri[:1]): m.face([(*b, zr - .1), (*a, zr - .1), (*a, z0 + H + plat), (*b, z0 + H + plat)], "Reboco", dirt=.4)
        for a, b, c, d in zip(q, q[1:] + q[:1], ri[1:] + ri[:1], ri): m.face([(*a, z0 + H + plat), (*b, z0 + H + plat), (*c, z0 + H + plat), (*d, z0 + H + plat)], "Concreto", dirt=.4)
    rq = ri or q; fib = tipo in ("galpao", "mercado") or r.random() < .55
    if fib:
        _, t, u0, u1, v0, v1 = retangulo(rq); n = (-t[1], t[0])
        if u1 - u0 < v1 - v0: n, v0, v1 = t, u0, u1
        ang = math.atan2(n[1], n[0]) - math.pi / 2; k = .10; sgn = (v0 + v1) / 2; f0 = len(m.f); i0 = len(m.v); inc = min(plat * .8, (v1 - v0) * .5 * k); m.poly(rq, lambda p: zr + inc * (1 - abs((p[0] * n[0] + p[1] * n[1]) - sgn) / max(.1, (v1 - v0) / 2)) * 0 + .02, "Fibro", tuple(x * r.uniform(.75, 1.1) for x in (1, 1, 1)), dirt=.25)
        c_, s_ = math.cos(-ang), math.sin(-ang)
        for i in range(i0, len(m.v)): x, y = m.uv[i]; m.uv[i] = (x * c_ - y * s_, x * s_ + y * c_)
        if det and tipo in ("galpao", "mercado"):                      # lanternins / cumeeiras quebram o plano
            _, t, u0, u1, v0, v1 = retangulo(rq); n = (-t[1], t[0])
            for i in range(1, int((u1 - u0) / 7) + 1):
                u = u0 + (u1 - u0) * i / (int((u1 - u0) / 7) + 1); a, b = [(t[0] * u + n[0] * v, t[1] * u + n[1] * v) for v in (v0 + .8, v1 - .8)]
                if dentro(a, rq) and dentro(b, rq): W = Parede(m, a, b, zr); W.caixa(0, W.l, .0, .32, -.45, .45, "Fibro", (.9, .9, .9), .2)
    else: m.poly(rq, zr, "Concreto", (.85, .84, .82), dirt=.5)
    if det and tipo != "mercado":
        _, t, u0, u1, v0, v1 = retangulo(rq); um, vm = (u0 + u1) / 2, (v0 + v1) / 2; pt = lambda fu, fv: (t[0] * (um + fu * (u1 - u0)) - t[1] * (vm + fv * (v1 - v0)), t[1] * (um + fu * (u1 - u0)) + t[0] * (vm + fv * (v1 - v0))); yaw = math.atan2(t[1], t[0])
        fu, fv = r.uniform(-.28, .28), r.uniform(-.28, .28); p = pt(fu, fv)
        if tipo in ("casa", "comercio") and r.random() < .3 and u1 - u0 > 5 and v1 - v0 > 5:       # puxadinho na laje
            cs = [pt(*k) for k in ((-.42, -.38), (.10, -.38), (.10, .38), (-.42, .38))]; am = r.choice(("Tijolo", "Tijolo", "Reboco"))
            if all(dentro(c, rq) for c in cs):
                for a, b in zip(cs, cs[1:] + cs[:1]):
                    W = Parede(m, a, b, zr)
                    if W.l > 2.2: W.vao(W.l / 2, .9, 1.2, 1.2, est["jan"] % "120x120")
                    W.muro(0, 2.55, am, (1, 1, 1), .3)
                o = recuo(cs, -.35) or cs; m.poly(o, zr + 2.62, "Fibro", dirt=.3); m.poly(o, zr + 2.56, "Fibro", (.5, .5, .5), up=False); [m.face([(*a, zr + 2.56), (*b, zr + 2.56), (*b, zr + 2.62), (*a, zr + 2.62)], "Fibro", (.7, .7, .7)) for a, b in zip(o, o[1:] + o[:1])]; p = pt(.3, .1)
        if dentro(p, rq): inst(r.choice(("SM_CaixaDagua_Azul", "SM_CaixaDagua_Azul", "SM_CaixaDagua_Cinza", "SM_TorreCaixa")), *p, zr + .08, yaw)
        p = pt(r.uniform(-.4, .4), r.uniform(-.4, .4))
        if r.random() < .55 and dentro(p, rq): inst(r.choice(("SM_Parabolica", "SM_Parabolica", "SM_AntenaTV")), *p, zr, r.uniform(-.5, .9))
VEIC = json.load(open(ROOT + "/veiculos.json")); ESTAC_ = []; RV = random.Random(2026)
POPULAR = VEIC["frota"]; RUA = dict(POPULAR, Furgao=2, Van=1)
def estaciona(x, yaw, dz, pesos, dentro_=None, cabe=0., rua=False, custo=None):
    """Escolhe modelo e cor diferentes dos vizinhos e so estaciona se couber: fora de construcao e fora da calcada."""
    x = np.array(x, float)[:2]; perto = [e for e in ESTAC_ if math.dist(e[0], x) < 13]; ops = {k: v for k, v in pesos.items() if k not in {e[1] for e in perto}} or pesos
    for _ in range(4):
        mod = RV.choices(list(ops), list(ops.values()))[0]; co, la = VEIC["carros"][mod]["comp"], VEIC["carros"][mod]["larg"]; c = x if dentro_ is None else x - dentro_ * (co / 2 + .45); t = np.array((math.cos(yaw), math.sin(yaw))); n = np.array((-t[1], t[0])); P = [tuple(c + t * a * co / 2 + n * b * la / 2) for a in (-1, -.5, 0, .5, 1) for b in (-1, 0, 1)]
        if cabe and co + .7 > cabe: continue
        if any(dono(p) for p in P) or (rua and float(max(sdf(P))) > .30) or (dentro_ is not None and float(min(sdf(P))) < S): continue
        if any(math.dist(e[0], c) < 1.5 + (co + e[3]) / 2 * abs(float(np.dot(np.subtract(e[0], c) / (math.dist(e[0], c) or 1), t))) for e in perto): continue
        cor = RV.choice([k for k in CARROS if k not in {e[2] for e in perto}] or CARROS); inst("SM_Carro_" + mod, *c, G(*c) + dz, yaw, 1, cor); ESTAC_.append((tuple(c), mod, cor, co)); return True
    return False
MOTOS_P = [f"SM_Moto_{k}_Parada" for k in ("Street", "Entrega", "Naked", "Trail", "Scooter", "Cub")]
def frente(l, m):
    """Muro, portoes e recuo frontal entre a edificacao e a calcada."""
    r = l["r"]; tipo = l["tipo"]; est = l["est"]
    for i, ln, d, n in l["fr"]:
        a, b = l["q"][i], l["q"][(i + 1) % len(l["q"])]; gap = d - S
        if gap < 1.2 or ln < 3.2 or tipo in ("comercio", "mercado", "galpao"):
            if tipo in ("galpao",) and ln > 4: RAMPAS.append((*leva(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), .1), 2.2))
            continue
        a2, b2 = leva(a, S + .1), leva(b, S + .1)
        if math.dist(a2, b2) < 3 or math.dist(a2, a) > 16 or dono(((a2 + b2) / 2)): continue
        nseg = max(1, int(math.dist(a2, b2) / 9)); h = r.choice((2.1, 2.35, 2.6)); baixo = r.random() < .25; cor = est["cor"] if r.random() < .6 else r.choice(CORES); mt = r.choices(("Pintura", "Reboco", "Tijolo"), (.75, .17, .08))[0]; estilo = r.choice(("Lambril", "Ripado", "Grade", "Lambril")); fc = est["ferro"]
        def bloco(P0, P1, portoes):
            W = Parede(m, tuple(P0), tuple(P1), G(*((np.array(P0) + P1) / 2)) + .15); hh = 1.0 if baixo and not portoes else h; zb = -1.1
            if l["hero"] and l["id"] % 3 == 0 and gap > 2.5:
                for u in np.arange(.4, W.l, .8):
                    if not any(abs(u - k[0]) < k[1] / 2 + .3 for k in portoes): x = W.P(u, hh - .25, -.5); TREPA.append([round(k, 2) for k in x] + [round(.35 + .25 * ((l["id"] * 7 + int(u * 10)) % 10) / 10, 2)])
            for u, w, mod in portoes: W.v.append((u - w / 2, u + w / 2, .02, 9)); inst(mod, *W.P(u, .02, -.02), W.yaw, 1, fc)
            x = 0
            for u, w, _ in sorted(portoes) + [(W.l + .5, 1, 0)]:
                e = min(W.l, u - w / 2)
                if e - x > .05:
                    for z0, z1 in ((zb, .4), (.4, hh)): W.caixa(x, e, z0, z1, -.15, 0, mt, cor if mt == "Pintura" else (1, 1, 1), .45 if z0 < 0 else .05); W.m.face([W.P(e, z0, -.15), W.P(x, z0, -.15), W.P(x, z1, -.15), W.P(e, z1, -.15)], mt, cor if mt == "Pintura" else (1, 1, 1))
                    W.caixa(x - .03, e + .03, hh, hh + .05, -.18, .03, "Concreto", (1, 1, 1), .4)
                    if hh < 1.2:
                        W.caixa(x, e, hh + 1.25, hh + 1.29, -.095, -.055, "MetalPintado", fc); k = x + .06
                        while k < e: W.m.tube([W.P(k, hh + .05, -.075), W.P(k, hh + 1.38, -.075)], .009, "MetalPintado", fc, 5, False); k += .125
                    elif est["vidro"]:                                # cerca eletrica
                        for k in range(int((e - x) / 2.2) + 2): uu = min(e - .05, x + .05 + k * 2.2); W.m.tube([W.P(uu, hh, -.07), W.P(uu, hh + .62, -.07)], .012, "Galvanizado", n=5)
                        for k in range(5): W.m.tube([W.P(x, hh + .14 + k * .11, -.055), W.P(e, hh + .14 + k * .11, -.055)], .0035, "Galvanizado", n=4, caps=False)
                x = u + w / 2
            for u, w, _ in portoes: W.caixa(u - w / 2 - .02, u + w / 2 + .02, 2.38, max(h, 2.42) + .12, -.15, .0, mt, cor if mt == "Pintura" else (1, 1, 1), .1) if h > 2.3 else None
            return W
        W = math.dist(a2, b2); ps = []
        if W > 4.4 and gap > 3.6: u = 1.9 if r.random() < .5 else W - 1.9; ps.append((u, 3.0, f"SM_Portao_{estilo}_300")); v = W - .85 if u < W / 2 else .85; ps.append((v, .95, f"SM_Portao_{estilo}_095")) if W > 5.6 else None
        else: ps.append((W / 2, .95, f"SM_Portao_{estilo}_095"))
        bloco(a2, b2, ps)
        for u, w, _ in ps:
            c = a2 + (b2 - a2) * u / W; OBST.append((*c, w * .7 + .6))
            if w > 2: RAMPAS.append((*leva(c, .1), 1.9))
        if gap > 1.6: bloco(a, a2, []); bloco(b2, b, [])
        WC = Parede(m, tuple(a2), tuple(b2), G(*((a2 + b2) / 2)) + .15); uc = min(ps, key=lambda k: k[1]); uc = uc[0] + (uc[1] / 2 + .28) * (1 if uc[0] < W / 2 else -1)
        if .2 < uc < W - .2 and not baixo and not any(abs(uc - k[0]) < k[1] / 2 + .15 for k in ps): inst("SM_CaixaCorreio", *WC.P(uc, 1.12, .0), WC.yaw, 1, est["ferro"]); inst("SM_Interfone", *WC.P(uc + (.24 if uc < W / 2 else -.24), 1.38, .0), WC.yaw) if .4 < uc < W - .4 else None
        if gap > 4.5 and ps[0][1] > 2 and r.random() < .6:              # carro na garagem
            c = a2 + (b2 - a2) * ps[0][0] / W + -np.array(n) * 2.7; g = G(*c);
            r.choice((1, 2, 3)); r.choice(CARROS); estaciona(a2 + (b2 - a2) * ps[0][0] / W, math.atan2(-n[1], -n[0]), .15, POPULAR, dentro_=np.array(n), cabe=gap)
CARROS = [hx(h) for h in "F2F2F0 F2F2F0 1B1C1E 1B1C1E 9DA1A4 9DA1A4 5A5F63 7A1518 1D3557 C8C9C7 3A4B3F B9A98B".split()]
def _dlim(p):
    d = 1e9
    for a, b in zip(LIMITE, LIMITE[1:] + LIMITE[:1]): v = (b[0] - a[0], b[1] - a[1]); k = max(0, min(1, ((p[0] - a[0]) * v[0] + (p[1] - a[1]) * v[1]) / (v[0] ** 2 + v[1] ** 2 or 1))); d = min(d, math.hypot(p[0] - a[0] - k * v[0], p[1] - a[1] - k * v[1]))
    return d
_NB = {}
def no_bairro(p, folga=0):
    """Dentro do contorno do IBGE, com folga; consulta em celulas de 10 m."""
    k = (int(p[0] // 10), int(p[1] // 10))
    if k not in _NB: c = (k[0] * 10 + 5, k[1] * 10 + 5); _NB[k] = _dlim(c) * (1 if dentro(c, LIMITE) else -1)
    return _NB[k] > -folga
TILES = {}; HEROIS = []
for l in LOTES: l["sid"] = f"{setor(*l['c'])}-{round(l['c'][0])}_{round(l['c'][1])}"      # nome estavel do lote: setor e centro em metros
_sem = set(AJ["lotes"]) - {l["sid"] for l in LOTES}; print("ajustes de lote", len(AJ["lotes"]), "sem lote correspondente", sorted(_sem))
for l in LOTES:
    if os.environ.get("SO_AREA") and not any(k[0] < l["c"][0] < k[2] and k[1] < l["c"][1] < k[3] for k in ([float(v) for v in a_.split(",")] for a_ in os.environ["SO_AREA"].split(";"))): continue
    if AJ["lotes"].get(l["sid"], {}).get("pular") or os.environ.get("SO_FRENTE") and not frente_est(*l["c"]): continue
    det = 2 if l["hero"] else 1 if no_bairro(l["c"], 45) else 0
    if det == 2: m = Malha(); HEROIS.append((l, m))
    else: m = TILES.setdefault(setor(*l["c"]), Malha())
    n0 = len(INST); predio(l, m, det)
    if det: frente(l, m)
    if det == 2 or len(m.v) > 30000: m.compacta()
    if det == 0:                                                    # ao longe, vidro direto no vao em vez de modulo
        for e in INST[n0:]:
            if "Janela" in e[0] or "Balcao" in e[0] or "Vitrine" in e[0]:
                w, h = [int(k) / 100 for k in e[0].rsplit("_", 1)[1].split("x")]; y = math.radians(e[4]); W = Parede(m, (e[1] - math.cos(y) * w / 2, e[2] - math.sin(y) * w / 2), (e[1] + math.cos(y) * w / 2, e[2] + math.sin(y) * w / 2), e[3]); W.q(0, w, 0, h, "Vidro", (1, 1, 1), 0., -.08)
        INST[n0:] = [e for e in INST[n0:] if "Janela" not in e[0] and "Balcao" not in e[0] and "Vitrine" not in e[0] and "Guarda" not in e[0] and "Basc" not in e[0]]
[m.compacta() for m in (*TILES.values(), *LETRAS.values())]; print(f"{time.time()-T0:.0f}s edificios ok, instancias", len(INST))
CTX = dict(Parede=Parede, Malha=Malha, G=G, D=D, dono=dono, estaciona=estaciona, S=S, leva=leva, grad=grad, sdf=sdf, inst=inst, RAMPAS=RAMPAS, OBST=OBST, POPULAR=POPULAR, livre=lambda p, r: not OBST.toca(p, r), perto=lambda p: frente_est(*p) or no_bairro(p, 60)); referencias.prepara(LOTES, CTX)
if os.environ.get("SO_LOTES"): sys.exit(0)                           # conferencia rapida: para antes do solo e nao grava nada
# ---------------------------------------------------------------- semaforos, travessias e placas
CRUZ = []                                                          # cruzamentos principais
nomes = ["Avenida Olavo Bilac", "Rua Professor José de Azevedo Minhoto", "Rua Gasparino Lunardi", "Avenida Hildebrando de Lima", "Rua José Peres", "Rua Maria Gilly Sebiboni", "Avenida Vitório Tafarello"]
for i, a in enumerate(SEG):
    for b in SEG[i + 1:]:
        if a[5] == b[5] or a[5] not in nomes or b[5] not in nomes: continue
        x1, y1, x2, y2 = a[:4]; x3, y3, x4, y4 = b[:4]; dn = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
        if abs(dn) < 1e-6: continue
        t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / dn; u = ((x1 - x3) * (y1 - y2) - (y1 - y3) * (x1 - x2)) / dn; ta, tb = 3 / math.dist(a[:2], a[2:4]), 3 / math.dist(b[:2], b[2:4])
        if -ta <= t <= 1 + ta and -tb <= u <= 1 + tb:
            p = (x1 + t * (x2 - x1), y1 + t * (y2 - y1))
            if abs(p[0]) < HX and HY0 < p[1] < HY1 and all(math.dist(p, c[0]) > 9 for c in CRUZ): CRUZ.append((p, a, b))
MARCAS = {}
def MKS(x, y): return MARCAS.setdefault(setor(x, y), Malha())
MK = MARCAS.setdefault("Nucleo", Malha()); AM, BRc = hx("D9A520"), hx("E6E4DC"); Zr = lambda x, y, d=.012: G(x, y) + d
def fita(p0, p1, w, mat, tint, dz=.012, passo=1.):
    L = math.dist(p0, p1); n = max(1, int(L / passo)); t = ((p1[0] - p0[0]) / L, (p1[1] - p0[1]) / L); k = (-t[1] * w / 2, t[0] * w / 2); pts = [(p0[0] + t[0] * L * i / n, p0[1] + t[1] * L * i / n) for i in range(n + 1)]
    for a, b in zip(pts, pts[1:]): q = [(a[0] - k[0], a[1] - k[1]), (b[0] - k[0], b[1] - k[1]), (b[0] + k[0], b[1] + k[1]), (a[0] + k[0], a[1] + k[1])]; MK.face([(*p, Zr(*p, dz)) for p in q], mat, tint)
for p, a, b in CRUZ:
    sem = math.dist(p, (-12, -90)) < 14
    for s in (a, b):
        mu = s[7]; o = b if s is a else a; t = np.array([s[2] - s[0], s[3] - s[1]]); t /= np.hypot(*t); n = np.array([-t[1], t[0]])
        for sg in (1, -1):
            c = np.array(p) + t * sg * (o[4] + 3.3)
            if D(*(c + t * sg * 6)) > -1.5 or D(*c) > -s[4] * .6 or not any(math.dist(c + t * sg * 4, (q[0] + (q[2] - q[0]) * f, q[1] + (q[3] - q[1]) * f)) < 5 for q in SEG if q[5] == s[5] for f in np.linspace(0, 1, 12)): continue
            k = -s[4] + .55
            while k < s[4] - .4: fita(c + n * k - t * 1.5, c + n * k + t * 1.5, .4, "Faixa", BRc); k += .82
            for e in (1, -1): RAMPAS.append((*leva(c + n * e * s[4], .1), 1.5)); OBST.append((*(c + n * e * s[4]), 3.2))
            if mu and sg == 1: continue                                 # mao unica: sem aproximacao pelo lado de saida
            m1 = -n * sg                                             # mao direita: aproximacao pelo lado esquerdo do vetor de saida
            r0 = c + t * sg * 2.6; fita(r0 + m1 * (.3 - s[4] if mu else .15), r0 + m1 * (s[4] - .3), .35, "Faixa", BRc)
            if s[6] != "secondary" and not sem and (o[6] == "secondary" or s[5] < o[5]):
                e = c + t * sg * 4.2 + m1 * (0 if mu else s[4] * .5); MK.text("PARE", 2.2, 1.6, (*e, Zr(*e, .014)), math.atan2(-t[1] * sg, -t[0] * sg) - math.pi / 2, "Faixa", BRc, flat=True); e = leva(c + t * sg * 2.4 + m1 * s[4], .45); inst("SM_Placa_Pare", *e, G(*e) + .15, math.atan2(t[1] * sg, t[0] * sg) + math.pi / 2); OBST.append((*e, 1.2))
            if sem: e = leva(c + t * sg * 2.2 + m1 * s[4], .5); inst("SM_Semaforo", *e, G(*e) + .15, math.atan2(t[1] * sg, t[0] * sg) + math.pi / 2, 1); OBST.append((*e, 1.5))
    e = leva(np.array(p) + 8 * (np.array([a[2] - a[0], a[3] - a[1]]) / math.dist(a[:2], a[2:4]) + np.array([b[2] - b[0], b[3] - b[1]]) / math.dist(b[:2], b[2:4])), .6)
    for k, s in enumerate((a, b)):
        y = math.atan2(s[3] - s[1], s[2] - s[0]); z = G(*e) + .15; inst("SM_PlacaRua", *e, z - k * .27, y); OBST.append((*e, 1))
        for v in (0, math.pi): pm = Malha(); MK.text(s[5].replace("Professor", "Prof.").replace("Avenida", "Av."), .82, .10, (e[0] - 0 + math.sin(y + v) * (.044 if v == 0 else -.026), e[1] - math.cos(y + v) * (.044 if v == 0 else -.026), z + 2.93 - k * .27), y + v, "Placa", (.95, .95, .95), .002)
# eixo das vias: dupla amarela nas avenidas, tracejada nas ruas; interrompe nos cruzamentos
for s in SEG:
    if s[6] == "service" or not (no_bairro(s[:2], 40) or no_bairro(s[2:4], 40)): continue
    L = math.dist(s[:2], s[2:4]); t = ((s[2] - s[0]) / L, (s[3] - s[1]) / L); n = (-t[1], t[0]); u = 0; MK = MKS(s[0], s[1])
    while u < L - .3:
        e = min(L, u + 2); pts = [(s[0] + t[0] * k, s[1] + t[1] * k) for k in (u, e)]; sec = sdf(pts, True)[2]
        if sec.min() > 4.9:
            if s[6] == "primary": k = max(1, round((s[4] - .15) / 1.68)); [fita(*[(p[0] + n[0] * o, p[1] + n[1] * o) for p in pts], .1, "Faixa", BRc) for o in ((i / k * 2 - 1) * s[4] for i in range(1, k)) if int(u / 2) % 3 == 0]; [fita(*[(p[0] + n[0] * o, p[1] + n[1] * o) for p in pts], .12, "Faixa", BRc) for o in (.35 - s[4], s[4] - .35)]
            elif s[7]: int(u / 2) % 3 == 0 and fita(*pts, .1, "Faixa", BRc)  # mao unica: divisao branca entre faixas
            elif s[6] == "secondary": [fita((pts[0][0] + n[0] * o, pts[0][1] + n[1] * o), (pts[1][0] + n[0] * o, pts[1][1] + n[1] * o), .12, "Faixa", AM) for o in (-.12, .12)]; int(u / 2) % 3 == 0 and [fita((pts[0][0] + n[0] * o, pts[0][1] + n[1] * o), (pts[1][0] + n[0] * o, pts[1][1] + n[1] * o), .1, "Faixa", BRc) for o in (-3.2, 3.2)]
            elif int(u / 2) % 3 == 0: fita(*pts, .12, "Faixa", AM)
        u += 2
# lombadas e faixas de pedestres cadastradas no OpenStreetMap; malha amarela observada no cruzamento Minhoto x Bilac
def na_via(p):
    k = int(sdf([p], True)[1][0]); s = SEG[k]; t = DIR[k]; u = np.clip((p[0] - s[0]) * t[0] + (p[1] - s[1]) * t[1], 0, LEN[k]); return np.array([s[0] + t[0] * u, s[1] + t[1] * u]), t, np.array([-t[1], t[0]]), s
heroi = lambda p, k=0: AX0 + 6 < p[0] < AX1 - 6 and AY0 + 6 < p[1] < AY1 - 6 and no_bairro(p, 25 - k)
nl = nf = 0; _fx = []
for p in SAT["nos"]["lombadas"]:
    if not heroi(p, 4) or D(*p) > 0: continue
    MK = MKS(*p); c, t, n, s = na_via(p); w = s[4] - .25; nl += 1; perfil = [(-.75, .006), (-.5, .05), (-.25, .075), (0, .082), (.25, .075), (.5, .05), (.75, .006)]; m = 12
    for j in range(m):
        a, b = -w + 2 * w * j / m, -w + 2 * w * (j + 1) / m
        for (u0, z0), (u1, z1) in zip(perfil, perfil[1:]): q = [c + t * u0 + n * a, c + t * u1 + n * a, c + t * u1 + n * b, c + t * u0 + n * b]; MK.face([(*v, G(*v) + z) for v, z in zip(q, (z0, z1, z1, z0))], "Faixa" if j % 2 else "Asfalto", AM if j % 2 else (1, 1, 1))
for p in SAT["nos"]["faixas"]:
    if not heroi(p, 4) or D(*p) > 0 or any(math.dist(p, c[0]) < 15 for c in CRUZ): continue
    if any(math.dist(p, q) < 4 for q in _fx): continue
    _fx.append(p); MK = MKS(*p); c, t, n, s = na_via(p); k = -s[4] + .55; nf += 1
    while k < s[4] - .4: fita(c + n * k - t * 1.5, c + n * k + t * 1.5, .4, "Faixa", BRc); k += .82
    for e in (1, -1): RAMPAS.append((*leva(c + n * e * s[4], .1), 1.5)); OBST.append((*(c + n * e * s[4]), 3.2))
MK = MARCAS["Nucleo"]
for p, a, b in CRUZ:
    if math.dist(p, (-27, 31)) > 8: continue
    t = np.array([a[2] - a[0], a[3] - a[1]]) / math.dist(a[:2], a[2:4]); n = np.array([-t[1], t[0]]); h = 4.2; P0 = np.array(p); pt2 = lambda u, v: P0 + t * u + n * v
    for u, v in (((-h, -h), (h, -h)), ((h, -h), (h, h)), ((h, h), (-h, h)), ((-h, h), (-h, -h))): fita(pt2(*u), pt2(*v), .14, "Faixa", AM, .013)
    for k in np.arange(-2 * h + 1.4, 2 * h - .1, 1.4): lo, hi = max(-h, k - h), min(h, k + h); fita(pt2(lo, k - lo), pt2(hi, k - hi), .1, "Faixa", AM, .014); fita(pt2(lo, lo - k), pt2(hi, hi - k), .1, "Faixa", AM, .015)
print("lombadas", nl, "faixas isoladas", nf)
# remendos de asfalto e pocos de visita
for s in SEG:
    if s[6] == "service" or not (no_bairro(s[:2], 20) or no_bairro(s[2:4], 20)): continue
    MK = MKS(s[0], s[1])
    L = math.dist(s[:2], s[2:4]); t = ((s[2] - s[0]) / L, (s[3] - s[1]) / L); n = (-t[1], t[0])
    for _ in range(int(L / 11 + R.random())):
        u, v = R.uniform(0, L), R.uniform(-.75, .75) * s[4]; c = (s[0] + t[0] * u + n[0] * v, s[1] + t[1] * u + n[1] * v)
        if R.random() < .3: inst("SM_PocoVisita", *c, G(*c), R.random() * 3); continue
        w, h = R.uniform(.5, 1.6), R.uniform(.8, 5); ring = []
        for k in range(16): a = k * math.pi / 8; x, y = (max(-1, min(1, 1.35 * f)) for f in (math.cos(a), math.sin(a))); x, y = x * h / 2 * R.uniform(.93, 1.05), y * w / 2 * R.uniform(.9, 1.08); ring.append((c[0] + t[0] * x + n[0] * y, c[1] + t[1] * x + n[1] * y))
        MK.poly(ring, lambda p: Zr(*p, .006), "Asfalto", (R.uniform(.45, .8),) * 3)
# ---------------------------------------------------------------- solo por isolinhas da distancia
def rampa(P, d):
    f = np.zeros(len(P))
    if not len(P): return np.zeros(0)
    (xa, ya), (xb, yb) = P.min(0) - 3, P.max(0) + 3
    for x, y, r in (q for q in RAMPAS if xa < q[0] < xb and ya < q[1] < yb): k = np.hypot(P[:, 0] - x, P[:, 1] - y); f = np.maximum(f, np.clip((r + .5 - k) / .5, 0, 1))
    return .15 - .125 * f * np.clip(1.25 - d / 1.3, 0, 1)
GRAMA_POL = [[tuple(p) for p in a["anel"]] for a in OSM["areas"] if a.get("anel") and a["tipo"] in ("park", "pitch", "wood", "greenfield", "military")]
def verde(C, dist):
    """Gramado: parques e matas do OpenStreetMap, faixa da ferrovia e terreno a mais de 38 m de qualquer rua."""
    r = dist > 38
    for q in GRAMA_POL:
        A_ = np.array(q); (xa, ya), (xb, yb) = A_.min(0), A_.max(0); k = (C[:, 0] > xa) & (C[:, 0] < xb) & (C[:, 1] > ya) & (C[:, 1] < yb)
        if not k.any(): continue
        x, y = C[k].T; d = np.zeros(len(x), bool)
        for (ax, ay), (bx, by) in zip(q, q[1:] + q[:1]):
            if ay != by: d ^= ((ay > y) != (by > y)) & (x < (bx - ax) * (y - ay) / (by - ay) + ax)
        r[np.nonzero(k)[0][d]] = True
    for t_ in FER["trilhos"]:
        L_ = np.array(t_); xs, ys = L_[np.argsort(L_[:, 0])].T; r |= (np.abs(C[:, 1] - np.interp(C[:, 0], xs, ys)) < 11) & (C[:, 0] > xs[0]) & (C[:, 0] < xs[-1])
    return r
def solo(nome, x0, y0, x1, y1, h, furo=None):
    nx, ny = int(round((x1 - x0) / h)) + 1, int(round((y1 - y0) / h)) + 1; X, Y = np.meshgrid(x0 + np.arange(nx) * h, y0 + np.arange(ny) * h); P = np.stack([X.ravel(), Y.ravel()], 1); d = sdf(P); m = Malha(); NIV = [-.38, 0, .16, S]; MT = ["Asfalto", "Concreto", "Guia", "Calcada", "Quintal"]; col = np.zeros((5, 3)); g = grade(P[:, 0], P[:, 1])
    tris = {k: [] for k in range(5)}; guia = []; cont = []; idx = np.arange(nx * ny).reshape(ny, nx); a, b, c, e = idx[:-1, :-1].ravel(), idx[:-1, 1:].ravel(), idx[1:, 1:].ravel(), idx[1:, :-1].ravel()
    for f_ in furo or (): cx, cy = P[a, 0] + h / 2, P[a, 1] + h / 2; k = ~((cx > f_[0]) & (cx < f_[2]) & (cy > f_[1]) & (cy < f_[3])); a, b, c, e = a[k], b[k], c[k], e[k]
    TR = np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, e], 1)]); cls = np.searchsorted(NIV, d[TR]); un = (cls == cls[:, :1]).all(1)
    for k in range(5): tris[k].append(P[TR[un & (cls[:, 0] == k)]])
    par = [[] for _ in range(5)]
    for t in TR[~un]:
        pol = [(P[i][0], P[i][1], d[i]) for i in t]
        for k, nv in enumerate(NIV + [None]):
            if nv is None: baixo, pol2 = pol, []
            else:
                baixo, pol2 = [], []
                for (px, py, pd), (qx, qy, qd) in zip(pol, pol[1:] + pol[:1]):
                    (baixo if pd <= nv else pol2).append((px, py, pd))
                    if (pd <= nv) != (qd <= nv): f = (nv - pd) / (qd - pd); z = (px + (qx - px) * f, py + (qy - py) * f, nv); baixo.append(z); pol2.append(z)
                if nv in (0, S) and len(baixo) > 1:
                    z = [i for i, p in enumerate(baixo) if p[2] == nv]
                    if len(z) == 2: i, j = z; (guia if nv == 0 else cont).append((baixo[i][:2], baixo[j][:2]) if j == i + 1 else (baixo[j][:2], baixo[i][:2]))
            for i in range(1, len(baixo) - 1): par[k].append([baixo[0][:2], baixo[i][:2], baixo[i + 1][:2]])
            pol = pol2
            if len(pol) < 3: break
    for k in range(5):
        Q = np.concatenate([tris[k][0].reshape(-1, 3, 2), np.array(par[k]).reshape(-1, 3, 2)]).reshape(-1, 2)
        if not len(Q): continue
        z = grade(Q[:, 0], Q[:, 1])
        if k >= 2: dd = sdf(Q); z = z + rampa(Q, dd) - (.02 if k == 4 else 0)
        elif k == 1: z = z + .004
        for a_, t_, n_, ua, ub, va, vb, zm in CHAO_BAIXO: du = (Q[:, 0] - a_[0]) * t_[0] + (Q[:, 1] - a_[1]) * t_[1]; dv = -((Q[:, 0] - a_[0]) * n_[0] + (Q[:, 1] - a_[1]) * n_[1]); z = np.where((du > ua) & (du < ub) & (dv > va) & (dv < vb), np.minimum(z, zm), z)
        n = len(Q); i0 = len(m.v); _, u_, iv = np.unique(np.round(Q * 500).astype(np.int64) @ np.array([1 << 24, 1]), return_index=True, return_inverse=True); iv = iv.ravel(); Qt = Q; Q, z = Q[u_], z[u_]; m.v.extend(map(tuple, np.column_stack([Q, z]))); m.f.extend(map(tuple, (iv.reshape(-1, 3) + i0).tolist())); sl = m.slot(MT[k]); m.m.extend([sl] * (n // 3) if k < 4 else np.where(verde(Qt.reshape(-1, 3, 2).mean(1), dd.reshape(-1, 3).mean(1)), m.slot("Grama"), np.where(dd.reshape(-1, 3).mean(1) < S + 14, m.slot("Concreto"), sl)).tolist()); m.sm.extend([True] * (n // 3)); m.uv.extend(map(tuple, Q)); m.c.extend([(1, 1, 1, 1)] * len(Q))
    if guia:
        E = np.array(guia).reshape(-1, 2); za = grade(E[:, 0], E[:, 1]); zb = za + rampa(E, np.zeros(len(E)))
        for i in range(0, len(E), 2): p, q = E[i], E[i + 1]; m.face([(*q, za[i + 1] - .02), (*p, za[i] - .02), (*p, zb[i]), (*q, zb[i + 1])], "Guia", dirt=.3)
    print(f"{time.time()-T0:.0f}s solo", nome, len(m.f)); return m, cont
def solo_guardado(*a):
    """O chao depende so de ruas, relevo, rampas e pisos de loja; reaproveita o resultado quando nada disso (nem este codigo) mudou."""
    fonte = open(__file__, encoding="utf-8").read(); chave = hashlib.sha1(repr((a, SEG, Hh.tolist(), [q for q in RAMPAS if a[1] - 4 < q[0] < a[3] + 4 and a[2] - 4 < q[1] < a[4] + 4], CHAO_BAIXO, len(GRAMA_POL), fonte[fonte.index("def grade("):fonte.index("def area(")], fonte[fonte.index("def rampa("):fonte.index("def solo_guardado(")])).encode()).hexdigest()[:16]; arq = os.path.join(ROOT, "../../.cache", f"solo-{a[0]}.pkl")
    if os.path.exists(arq):
        k, r = pickle.load(open(arq, "rb"))
        if k == chave: print("solo", a[0], "reaproveitado"); r[0].compacta(); return r
    r = solo(*a); os.makedirs(os.path.dirname(arq), exist_ok=True); pickle.dump((chave, r), open(arq, "wb"), 4); r[0].compacta(); return r
SOLOS = {}; CONT = []; _R = [(-HX, HY0, HX, HY1), FRENTE]
SOLOS["Trecho"], c_ = solo_guardado("trecho", *_R[0], 1.0); CONT += c_; SOLOS["Frente"], c_ = solo_guardado("frente", *FRENTE, 1.0); CONT += c_
for i in range(8):
    for j in range(6): x_, y_ = AX0 + i * 262.5, AY0 + j * 247.5; k = "ABCDEFGH"[i] + str(j + 1); SOLOS[k], c_ = solo_guardado(k, x_, y_, x_ + 262.5, y_ + 247.5, 2.5, _R); CONT += c_
def cadeia_seg(seg):
    nx = {(round(a[0], 2), round(a[1], 2)): (round(b[0], 2), round(b[1], 2)) for a, b in seg}; ent = set(nx.values()); vis = set(); ch = []
    for k in [k for k in nx if k not in ent] + list(nx):
        if k in vis: continue
        c = [k]; vis.add(k)
        while c[-1] in nx and nx[c[-1]] not in vis: vis.add(nx[c[-1]]); c.append(nx[c[-1]])
        if len(c) > 4: ch.append(c)
    return ch
def amostra(c, passo):
    out = []; acc = 0; nxt = passo / 2
    for a, b in zip(c, c[1:]):
        l = math.dist(a, b)
        while l > 0 and nxt <= acc + l: f = (nxt - acc) / l; out.append(((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f), ((b[0] - a[0]) / l, (b[1] - a[1]) / l))); nxt += passo
        acc += l
    return out
def gradN(P): e = .25; P = np.asarray(P, float); d = sdf(np.concatenate([P + (e, 0), P - (e, 0), P + (0, e), P - (0, e)])).reshape(4, len(P)); g = np.stack([d[0] - d[1], d[2] - d[3]], 1); h = np.hypot(*g.T); return np.where(h[:, None] > 1e-6, g / np.maximum(h, 1e-6)[:, None], (1., 0.))
def recorta(Q):
    """So o que fica no bairro; quebra a quadra onde ela sai do limite."""
    out = []; run = []
    for q in Q:
        if heroi(q[0], 1): run.append(q)
        elif run: out.append(run); run = []
    return [r for r in out + [run] if len(r) > 6]
QUADRAS = [r for c in cadeia_seg(CONT) for r in recorta(amostra(c, .5))]; print(f"{time.time()-T0:.0f}s contornos", len(QUADRAS), "metros de calcada", sum(map(len, QUADRAS)) // 2)
_PQ = [np.array([p for p, _ in Q]) for Q in QUADRAS]; _GQ = [gradN(P) for P in _PQ]; _X05 = [levaN(P, .5) for P in _PQ]; _G05 = [gradN(P) for P in _X05]; _XC = [levaN(P, -1.15) for P in _PQ]; _GC = [gradN(P) for P in _XC]; _SQ = [sdf(P, True) for P in _PQ]; _SC = [sdf(P, True) for P in _XC]
VERDES = [[tuple(p) for p in a["anel"]] for a in OSM["areas"] if a.get("anel") and a["tipo"] in ("park", "pitch", "wood", "greenfield", "sports_centre")] + [ESTAC]
aberto_ = lambda p: any(dentro(p, v) for v in VERDES)
print(f"{time.time()-T0:.0f}s calcadas prontas")
TRILHO_G = {}
for t_ in FER["trilhos"]:
    for a, b in zip(t_, t_[1:]):
        n = max(1, int(math.dist(a, b) // 6))
        for i in range(n + 1):
            q = (a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n)
            for u in (-1, 0, 1):
                for v in (-1, 0, 1): TRILHO_G.setdefault((int(q[0] // 30) + u, int(q[1] // 30) + v), []).append(q)
# ---------------------------------------------------------------- terrenos sem construcao: muro cego na divisa
VAZIOS = {}; VERDE = []
livre = lambda p, r: not OBST.toca(p, r)
for iq, Q in enumerate(QUADRAS):
    run = []; VAZIO = VAZIOS.setdefault("Nucleo" if nucleo(*Q[0][0]) else setor(*Q[0][0]), Malha())
    for ip, (p, t) in enumerate(Q + [((9e3, 9e3), (1, 0))]):
        g = _GQ[iq][ip] if ip < len(Q) else (0, 0); ocup = ip == len(Q) or aberto_((p[0] + g[0] * 3, p[1] + g[1] * 3)) or any(math.hypot(p[0] + g[0] * 6 - q[0], p[1] + g[1] * 6 - q[1]) < 9 for q in TRILHO_G.get((int(p[0] // 30), int(p[1] // 30)), ())) or any(dono((p[0] + g[0] * k, p[1] + g[1] * k)) for k in (.4, 1.5, 3, 5, 7, 9.5, 12, 14.5))
        if ocup:
            if len(run) > 8:
                a = 0
                while a < len(run) - 6:
                    b = min(len(run) - 1, a + R.choice((14, 18, 24))); pa, pb = run[a], run[b]; W = Parede(VAZIO, pb, pa, G(*pa) + .15) if False else None
                    A2, B2 = np.array(pa), np.array(pb)
                    if math.dist(A2, B2) > 2:
                        W = Parede(VAZIO, tuple(A2), tuple(B2), G(*((A2 + B2) / 2)) + .15);
                        if D(*W.P(W.l / 2, 0, .5)[:2]) > D(*W.P(W.l / 2, 0, -.5)[:2]): W = Parede(VAZIO, tuple(B2), tuple(A2), W.z)
                        mt = R.choice(("Pintura", "Reboco", "Tijolo", "Pintura")); c = R.choice(CORES) if mt == "Pintura" else (1, 1, 1); h = R.choice((2.2, 2.5, 2.7)); W.muro(-1, h, mt, c); rv = random.Random(int(A2[0] * 31 + A2[1] * 17))
                        if mt == "Pintura" and rv.random() < .7: W.caixa(0, W.l, -1, rv.choice((.7, .95, 1.2)), 0, .012, "Pintura", rv.choice(FORTE + BASE), .5)
                        for u in np.arange(2.2, W.l - 1.6, 3.4):
                            if rv.random() < .5: inst("SM_Cartazes", *W.P(u, 0, .014), W.yaw)
                        for u in np.arange(.5, W.l, .85):
                            if rv.random() < .72: x = W.P(u, h - .15, -.35); TREPA.append([round(k, 2) for k in x] + [round(rv.uniform(.30, .62), 2)])
                        W.v = W.v; W.caixa(0, W.l, h, h + .05, -.18, .03, "Concreto", (1, 1, 1), .4); VAZIO.face([W.P(W.l, -1, -.15), W.P(0, -1, -.15), W.P(0, h, -.15), W.P(W.l, h, -.15)], mt, c)
                        if R.random() < .6: gg = grad(*((A2 + B2) / 2)); VERDE.append(tuple((A2 + B2) / 2 + gg * R.uniform(3, 5)))
                    a = b
            run = []
        else: run.append(p)
# ---------------------------------------------------------------- mobiliario, postes, vegetacao e veiculos ao longo das quadras
CABOS = {}; CAB = CABOS.setdefault("Nucleo", Malha()); PONTO = next(p for p in T["places"] if p["category"] == "onibus" and abs(p["at"][0]) < 150); pt = leva(PONTO["at"], 1.35); g = grad(*pt); y = math.atan2(-g[1], -g[0]) + math.pi / 2; ab = next((q["abrigo"] for q in SAT["nos"]["pontos"] if math.dist(q["p"], PONTO["at"]) < 12), None); ab == "yes" and inst("SM_AbrigoOnibus", *pt, G(*pt) + .15, y); OBST.append((*pt, 4.5)); e = leva(pt + np.array([-g[1], g[0]]) * (3.4 if ab == "yes" else 0), .45); inst("SM_Placa_Onibus", *e, G(*e) + .15, y); PONTO["fachada"] = [float(pt[0]), float(pt[1])]
HERO_L = [l for l in LOTES if l["hero"]]; POSTES = {}; ARV = []; na_garagem = lambda p, r: RAMPAS.toca(p, r)
for x, y, h in SAT["arvores"]:                                        # copas detectadas por satelite; tronco fora da pista e das edificacoes
    d = D(x, y); k = "lote"
    if d < S + .6:
        if d < -3.2: continue
        x, y = leva((x, y), .72); k = "rua"
        if heroi((x, y)) and (not livre((x, y), .7) or na_garagem((x, y), .9)): continue
        OBST.append((x, y, .7))
    if dono((x, y)): continue
    ARV.append((x, y, k, h))
for qi, Q in enumerate(QUADRAS):
    ult = -99; ua = 0
    for i, (p, t) in enumerate(Q):
        d, k, sec = (v[i:i + 1] for v in _SQ[qi]); s = SEG[int(k[0])]; n = (-(s[3] - s[1]), s[2] - s[0]); lado = (p[0] - s[0]) * n[0] + (p[1] - s[1]) * n[1] > 0; x = _X05[qi][i]
        if s[6] != "service" and lado == (s[5] in ("Avenida Olavo Bilac", "Rua Gasparino Lunardi")) and sec[0] > 6 and i - ult > 62 and livre(x, .4) and not na_garagem(x, .5):
            ult = i; y = math.atan2(-_G05[qi][i][1], -_G05[qi][i][0]); inst("SM_Poste_Concreto", *x, G(*x) + .15, y); R.random() < .3 and inst("SM_Transformador", *x, G(*x) + .15, y + math.pi / 2); OBST.append((*x, 1.0)); u = (p[0] - s[0]) * (s[2] - s[0]) + (p[1] - s[1]) * (s[3] - s[1]); POSTES.setdefault((s[5], lado), []).append((x, y))
for (nome, lado), ps in POSTES.items():
    ks = np.array([p[0] for p in ps]); ax = np.argmax(ks.max(0) - ks.min(0)); ps.sort(key=lambda p: p[0][ax])
    for (a, ya), (b, yb) in zip(ps, ps[1:]):
        if math.dist(a, b) > 60: continue
        da, db = np.array([math.cos(ya), math.sin(ya)]), np.array([math.cos(yb), math.sin(yb)])
        def cabo(oa, z, fl, r, dz=0.): P = [(*(a + da * oa + (b + db * oa - a - da * oa) * f), G(*a) * (1 - f) + G(*b) * f + .15 + z + dz * f - 4 * fl * f * (1 - f)) for f in np.linspace(0, 1, 13)]; CAB.tube(P, r, "Plastico", (.012, .012, .013), 5, False)
        CAB = CABOS.setdefault("Nucleo" if nucleo(*a) else setor(*a), Malha()); perto_ = nucleo(*a) or frente_est(*a)
        if not perto_:                                                # fora do nucleo, a mesma rede com menos fios e segmentos
            def cabo(oa, z, fl, r, dz=0.): P = [(*(a + da * oa + (b + db * oa - a - da * oa) * f), G(*a) * (1 - f) + G(*b) * f + .15 + z + dz * f - 4 * fl * f * (1 - f)) for f in np.linspace(0, 1, 8)]; CAB.tube(P, r, "Plastico", (.012, .012, .013), 3, False)
            [cabo(o, 10.18, .55, .009) for o in (-.95, -.35, .95)]; [cabo(.22, z, .5, .012) for z in (7.12, 7.62)]; [cabo(.12, 5.75 + .07 * j, .6 + .2 * j, .022) for j in range(3)]; continue
        for o in (-.95, -.35, .95): cabo(o, 10.18, .55, .007)
        for z in (7.12, 7.38, 7.62, 7.88): cabo(.22, z, .5, .008)
        for j in range(7): cabo(.12 + .025 * math.sin(j * 2.1), 5.75 + .07 * math.cos(j * 1.7), R.uniform(.55, 1.05), R.choice((.009, .012, .017, .024)), R.uniform(-.1, .1))
    CAB = CABOS["Nucleo"]
    for x, y in ps:                                                   # ramais ate as fachadas
        for l in HERO_L:
            if l["fr"] and 6 < math.dist(l["c"], x) < 24 and R.random() < .45:
                i = l["fr"][0][0]; a, b = l["q"][i], l["q"][(i + 1) % len(l["q"])]; f = R.uniform(.2, .8); e = (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, l["z0"] + min(l["H"], 6) - .2); s = (*x, G(*x) + 7.4); CAB.tube([(s[0] + (e[0] - s[0]) * k, s[1] + (e[1] - s[1]) * k, s[2] + (e[2] - s[2]) * k - 1.6 * k * (1 - k)) for k in np.linspace(0, 1, 9)], .008, "Plastico", (.012, .012, .013), 5, False)
for iq, Q in enumerate(QUADRAS):
    for i in range(0, len(Q), 2):
        p, t = Q[i]; x = _X05[iq][i]; g = _G05[iq][i]; y = math.atan2(-g[1], -g[0]) + math.pi / 2; z = G(*x) + .15; k = R.random()
        if not livre(x, .7) or na_garagem(x, .3): continue
        o = "SM_Lixeira" if k < .010 else "SM_SacosLixo" if k < .035 else "SM_Hidrante" if k < .038 else "SM_Vaso" if k < .040 else "SM_Banco" if k < .043 else "SM_Floreira" if k < .052 else None
        if k > .985: b = leva(p, 0); inst("SM_BocaDeLobo", *b, G(*b), y); OBST.append((*b, 1.2)); continue
        if o: inst(o, *x, z, y + (math.pi if o == "SM_Banco" else 0)); OBST.append((*x, .8))
    u = R.uniform(2, 8)                                               # veiculos estacionados, mao direita
    for i, (p, t) in enumerate(Q):
        if i * .5 < u: continue
        x = _XC[iq][i]; d, k, sec = (v[i:i + 1] for v in _SC[iq]); s = SEG[int(k[0])]; g = _GC[iq][i]
        if s[6] in ("service", "primary", "primary_link", "secondary_link") or sec[0] < 8 or na_garagem(leva(p, .1), 2.2) or math.dist(x, pt) < 14 or abs(d[0] + 1.15) > .2: u = i * .5 + 1; continue
        ang = math.atan2(-g[0], g[1]); nz = (G(*(x + np.array([math.cos(ang), math.sin(ang)]) * 1.2)) - G(*(x - np.array([math.cos(ang), math.sin(ang)]) * 1.2))) / 2.4
        if R.random() < .12: [(lambda p_: dono(p_) or inst(MOTOS_P[(i // 7 + j * 5) % 6], *p_, G(*p_) + .005, ang + 1.2, 1, CARROS[(i + j * 5) % 12]))(x + np.array([-g[1], g[0]]) * j * .95) for j in range(R.choice((1, 2, 3)))]; u = i * .5 + 5; continue
        R.random(); R.choice(CARROS); ok_ = estaciona(x, ang, .005, RUA, rua=True); ok_ and INST[-1].append(round(math.degrees(math.atan(nz)), 2)); u = i * .5 + R.choice((5.6, 5.9, 6.4, 8, 12, 18, 26) if nucleo(*p) else (6.2, 8, 13, 19, 27, 38))
nv = 0
for l in LOTES:                                                       # recuo comercial fundo vira estacionamento de frente
    if not ("local" in l and l["tipo"] in ("comercio", "mercado")): continue
    for i, ln, d, n in l["fr"]:
        if not 7.2 < d < 17 or ln < 6 or "patio" in l.get("ref", {}): continue
        a, b = l["q"][i], l["q"][(i + 1) % len(l["q"])]; W = Parede(None, a, b, 0); s_ = l.get("sala"); ud = lojas.vaos(s_)[lojas.porta(s_)] if s_ and s_["face"] == i else -99; fundo = min(6.2, d - S - .1); rv = random.Random(l["id"]); k = .4
        while k + 2.4 < ln:
            c = W.P(k + 1.2, 0, 1.5 + (fundo - 1.5) / 2); ok = abs(k + 1.2 - ud) > 2.4 and not dono(c[:2]) and D(*W.P(k + 1.2, 0, fundo)[:2]) > S - .2 and livre(c[:2], 1.0)
            if ok:
                for e in (0, 2.4): fita(W.P(k + e, 0, 1.6)[:2], W.P(k + e, 0, fundo)[:2], .1, "Faixa", BRc, .165)
                if rv.random() < .5 and fundo > 5.4: x = W.P(k + 1.2, 0, 3.75); nv += estaciona(x[:2], W.yaw + rv.choice((1, -1)) * math.pi / 2, .15, POPULAR)
            k += 2.4
print("vagas ocupadas em recuo", nv); PATIOS = referencias.patios(LOTES, CTX); CANTEIRO = Malha(); referencias.canteiro(CANTEIRO, CTX, SEG); MOSAICO = Malha(); _dr = next(l for l in LOTES if l.get("ref", {}).get("id") == "P06"); _q = max(_dr["q"], key=lambda p: p[1]); referencias.mosaico(MOSAICO, CTX, (_q[0] + 14.5, _q[1] - 3.6), _q); referencias.mosaico(MOSAICO, CTX, _q, (-215.5, 371.8)); TREPA += referencias.FOLHAS; print("arbustos de canteiro e patio", len(referencias.FOLHAS), "trepadeiras", len(TREPA))
for l in LOTES:                                                       # cavalete na porta de comercio identificado
    if "local" in l and l["id"] % 3 != 1 and "patio" not in l.get("ref", {}):
        i, ln, d, n = max(l["fr"], key=lambda f: f[1]); a, b = np.array(l["q"][i]), np.array(l["q"][(i + 1) % len(l["q"])]); x = a + (b - a) * .82 + np.array(n) * .7
        if D(*x) > .9 and livre(x, .5) and not dono(x): inst("SM_Cavalete", *x, G(*x) + .15, math.atan2(-n[0], n[1]) + math.pi + .15); OBST.append((*x, .5))
for l in LOTES:                                                       # mesas de bar no recuo
    if "local" in l and any(k in l["local"]["name"].lower() for k in ("beer", "pub", "cerveja", "pastel", "sushi", "hamburg")):
        i, ln, d, n = max(l["fr"], key=lambda f: f[1]); a, b = l["q"][i], l["q"][(i + 1) % len(l["q"])]
        for f in np.arange(1.5, ln - 1, 2.4):
            x = np.array(a) + (np.array(b) - a) * f / ln + np.array(n) * .5                 # encostada na fachada: sobra passagem na calcada
            R.random()
            if D(*x) > 1.0 and livre(x, .6): inst("SM_MesaBar", *x, G(*x) + .15, math.atan2(b[1] - a[1], b[0] - a[0]))
for _ in range(5200):                                                 # arbustos de quintal, ilustrativos
    p = (R.uniform(AX0, AX1), R.uniform(AY0, AY1)); perto = nucleo(*p)
    if no_bairro(p, 30) and R.random() < (.55 if perto else .8) and D(*p) > S + 1.6 and not any(dono((p[0] + a, p[1] + b)) for a in (-1.6, 0, 1.6) for b in (-1.6, 0, 1.6)) and all(math.dist(p, q[:2]) > 4.5 for q in ARV[-260:]): ARV.append((*p, "arbusto", 1.5))
print(f"{time.time()-T0:.0f}s instancias", len(INST), "arvores", len(ARV))
MATA = [[tuple(p) for p in a["anel"]] for a in OSM["areas"] if a.get("anel") and a["tipo"] == "wood"]; FER_MATA = []
for q in MATA:                                                        # mata mapeada no OSM que o detector de copas perdeu; especie e porte ilustrativos
    xs, ys = zip(*q)
    for gx in np.arange(max(min(xs), AX0 - 90), min(max(xs), AX1 + 90), 12.):
        for gy in np.arange(max(min(ys), AY0 - 90), min(max(ys), AY1 + 90), 12.):
            x = (gx + R.uniform(-4, 4), gy + R.uniform(-4, 4))
            if dentro(x, q) and D(*x) > 4 and not dono(x): FER_MATA.append((*x, "mata", R.uniform(7, 13)))
print("mata", len(FER_MATA))
# ---------------------------------------------------------------- ferrovia e Estacao Comandante Sampaio (implantacao OSM; alturas, cobertura e fachada aproximadas)
VIA = Malha(); EST = Malha(); _tr = [[tuple(p) for p in t] for t in FER["trilhos"]]
def passos(L, d):
    out = [L[0]]; r_ = d
    for a, b in zip(L, L[1:]):
        l = math.dist(a, b); k = r_
        while k < l: out.append((a[0] + (b[0] - a[0]) * k / l, a[1] + (b[1] - a[1]) * k / l)); k += d
        r_ = k - l
    return out + [L[-1]]
def zt(x, y): return max(float(np.mean([G(x + k, y) for k in (-40, -20, 0, 20, 40)])), G(x, y)) + .32    # greide suave do leito
def faixa3(m, P, w0, w1, z0, z1, mat, c=(1, 1, 1), dirt=0.):
    """Prisma ao longo de uma linha: topo e laterais entre os afastamentos w0 e w1."""
    N = []
    for i, p in enumerate(P): a, b = P[max(0, i - 1)], P[min(len(P) - 1, i + 1)]; l = math.dist(a, b) or 1; N.append((-(b[1] - a[1]) / l, (b[0] - a[0]) / l))
    f = lambda i, w, z: (P[i][0] + N[i][0] * w, P[i][1] + N[i][1] * w, zt(*P[i]) + z)
    for i in range(len(P) - 1):
        m.face([f(i, w0, z1), f(i + 1, w0, z1), f(i + 1, w1, z1), f(i, w1, z1)], mat, c, dirt=dirt); m.face([f(i, w0, z0), f(i + 1, w0, z0), f(i + 1, w0, z1), f(i, w0, z1)], mat, c, dirt=dirt); m.face([f(i + 1, w1, z0), f(i, w1, z0), f(i, w1, z1), f(i + 1, w1, z1)], mat, c, dirt=dirt)
for t in _tr:
    P = [p for p in passos(t, 6.) if AX0 - 60 < p[0] < AX1 + 60 and p[1] < AY1 + 60]
    if len(P) < 2: continue
    faixa3(VIA, P, -1.9, 1.9, -1.2, 0, "Terra", (.72, .70, .68)); [faixa3(VIA, P, s - .035, s + .035, .02, .2, "Galvanizado", (.55, .42, .34)) for s in (-.8, .8)]
    for a, b in zip(P, P[1:]):
        l = math.dist(a, b); y = math.atan2(b[1] - a[1], b[0] - a[0]); k = Malha(); k.box(-.12, -1.3, -.04, .12, 1.3, .06, "Concreto", (.8, .78, .74), skip="b"); [VIA.add(k, (a[0] + (b[0] - a[0]) * u / l, a[1] + (b[1] - a[1]) * u / l, zt(*a) * (1 - u / l) + zt(*b) * u / l), y) for u in np.arange(.3, l, .75)]
    VIA.tube([(*p, zt(*p) + 5.6) for p in P], .009, "Plastico", (.02, .02, .02), 5, False)
def poste_via(x, y): z = zt(x, y); VIA.cyl(x, y, z - 1, z + 7.2, .11, "Galvanizado", (.6, .6, .6), 8); VIA.box(x - .05, y - 5.5, z + 6.4, x + .05, y + 5.5, z + 6.55, "Galvanizado", (.6, .6, .6))
_eixo = passos(sorted([p for t in _tr for p in t if AX0 < p[0] < AX1 and 440 < p[1] < 900], key=lambda p: p[0])[::3], 48.); [poste_via(p[0], p[1] + 5.6) for p in _eixo if not -362 < p[0] < -110]
PLAT = {p["id"]: [tuple(q) for q in p["linha"]] for p in FER["plataformas"]}; ilhas = [(PLAT[464231208], PLAT[464231209]), (PLAT[464231216], PLAT[464231217])]
def em(L, x): L = sorted(L); return float(np.interp(x, [p[0] for p in L], [p[1] for p in L]))
Xp = np.arange(-354., -115.9, 7.); zp = max(zt(x, 505) for x in Xp) + 1.05
for s_, n_ in ilhas:
    for a, b in zip(Xp, Xp[1:]):
        q = [(a, em(s_, a) + .35), (b, em(s_, b) + .35), (b, em(n_, b) - .35), (a, em(n_, a) - .35)]; EST.face([(*p, zp) for p in q], "Calcada", (1.05, 1.05, 1.05))
        for i, j in ((0, 1), (2, 3)): EST.face([(*q[i], zp - 1.8), (*q[j], zp - 1.8), (*q[j], zp), (*q[i], zp)], "Concreto", dirt=.4)
        for i, j, e in ((0, 1, 1), (3, 2, -1)): p0, p1 = q[i], q[j]; w = [(p0[0], p0[1] + e * .55), (p1[0], p1[1] + e * .55), (p1[0], p1[1] + e * .95), (p0[0], p0[1] + e * .95)]; EST.face([(*p, zp + .006) for p in (w if e > 0 else w[::-1])], "Faixa", AM)
        if -320 < a < -130: c = (a, (em(s_, a) + em(n_, a)) / 2); EST.cyl(*c, zp, zp + 3.7, .14, "MetalPintado", (.10, .12, .13), 12); [EST.face(f, "Fibro", (1.1, 1.1, 1.1)) for f in ([(a, em(s_, a) - .1, zp + 4.1), (b, em(s_, b) - .1, zp + 4.1), (b, (em(s_, b) + em(n_, b)) / 2, zp + 3.75), (a, c[1], zp + 3.75)], [(a, c[1], zp + 3.75), (b, (em(s_, b) + em(n_, b)) / 2, zp + 3.75), (b, em(n_, b) + .1, zp + 4.1), (a, em(n_, a) + .1, zp + 4.1)])]; [EST.face(f[::-1], "MetalPintado", (.75, .76, .76)) for f in ([(a, em(s_, a) - .1, zp + 4.04), (b, em(s_, b) - .1, zp + 4.04), (b, em(n_, b) + .1, zp + 4.04), (a, em(n_, a) + .1, zp + 4.04)],)]; EST.box(c[0] - .8, c[1] - .22, zp, c[0] + .8, c[1] + .22, zp + .45, "Concreto", b=.02)
    for x in (-120., -350.):
        for e in (0, math.pi): c = (x, (em(s_, x) + em(n_, x)) / 2); EST.box(c[0] - 1.6, c[1] - .04, zp + 2.3, c[0] + 1.6, c[1] + .04, zp + 2.9, "Placa", (.05, .06, .07)) if not e else None; EST.text("COMANDANTE SAMPAIO", 2.9, .26, (c[0], c[1] - (.045 if not e else -.045), zp + 2.6), e, "LuzLetreiro", (.92, .92, .9), .004)
Rg = [tuple(p) for p in FER["predio"][:-1]]; Rg = Rg if area(Rg) > 0 else Rg[::-1]; z1, z2 = zp + 4.6, zp + 9.2; CONCR = (.93, .91, .87)
def saguao(W, zg):
    """Saguao terreo ilustrativo atras da entrada: piso, paredes, forro iluminado, bilheteria e linha de catracas."""
    c, f, h = W.l / 2, 7.5, 3.0; P = W.P; F = lambda q, mat, cor=(1, 1, 1): EST.face([P(*k) for k in q], mat, cor); az = (.86, .87, .86)
    F([(c - 7, zg, 0), (c + 7, zg, 0), (c + 7, zg, -f), (c - 7, zg, -f)], "Porcelanato"); F([(c - 7, zg + h, -f), (c + 7, zg + h, -f), (c + 7, zg + h, 0), (c - 7, zg + h, 0)], "Pintura", az)
    F([(c - 7, zg, -f), (c + 7, zg, -f), (c + 7, zg + h, -f), (c - 7, zg + h, -f)], "Azulejo", (.80, .84, .86)); F([(c - 7, zg, 0), (c - 7, zg, -f), (c - 7, zg + h, -f), (c - 7, zg + h, 0)], "Pintura", az); F([(c + 7, zg, -f), (c + 7, zg, 0), (c + 7, zg + h, 0), (c + 7, zg + h, -f)], "Pintura", az)
    for u in (-5, -2.5, 0, 2.5, 5):
        for d in (-1.6, -4.2, -6.4): F([(c + u - .6, zg + h - .02, d - .15), (c + u + .6, zg + h - .02, d - .15), (c + u + .6, zg + h - .02, d + .15), (c + u - .6, zg + h - .02, d + .15)], "LuzFria")
    for i in range(6): u = c - 3.1 + i * 1.05; W.caixa(u - .12, u + .12, zg, zg + 1.02, -5.6, -4.4, "Galvanizado", (.75, .77, .78)); W.caixa(u - .13, u + .13, zg + 1.02, zg + 1.06, -5.62, -4.38, "Plastico", (.03, .03, .035)); i < 5 and [W.caixa(u + .12, u + .55, zg + k, zg + k + .03, -5.02, -4.98, "Galvanizado") for k in (.55, .80)]
    W.caixa(c + 2.5, c + 7, zg, zg + 1.0, -4.95, -4.75, "Pintura", (.35, .37, .39)); W.caixa(c + 2.5, c + 7, zg + 1.0, zg + 2.2, -4.87, -4.83, "Vidro"); W.caixa(c - 7, c - 3.3, zg, zg + 1.1, -5.05, -4.95, "Galvanizado")
    W.caixa(c - 5, c + 5, zg + 2.35, zg + 2.75, -4.7, -4.62, "Letreiro", (.05, .06, .07)); EST.text("Plataformas", 2.2, .22, P(c - 1.6, zg + 2.55, -4.6), W.yaw, "LuzLetreiro", (.92, .92, .9), .004); EST.text("Bilheteria", 2.2, .2, P(c + 3.6, zg + 2.55, -4.6), W.yaw, "LuzLetreiro", (.92, .92, .9), .004)
    for u in (c - 4.15, c - .05, c + 4.05): W.caixa(u - .1, u + .1, zg, zg + h, -.35, -.15, "Concreto", CONCR)
    for e in (-1, 1): x = W.P(c + e * 6.2, 0, 1.2); inst("SM_Lixeira", *x[:2], G(*x[:2]) + .27, W.yaw); x = W.P(c + e * 7.6, 0, 1.1); inst("SM_Banco", *x[:2], G(*x[:2]) + .27, W.yaw)
for a, b in zip(Rg, Rg[1:] + Rg[:1]):                                 # saguao elevado sobre as plataformas
    W = Parede(EST, a, b, 0); sul = max(a[1], b[1]) < 484; zb_ = min(G(*a), G(*b)) - .5 if sul else z1
    n = max(1, int(W.l / 3.2)); p_ = W.l / n
    for i in range(n):
        u = p_ * (i + .5)
        if W.l > 3: W.v.append((u - p_ * .38, u + p_ * .38, z1 + 1.1, z2 - 1.2)); W.q(u - p_ * .38, u + p_ * .38, z1 + 1.1, z2 - 1.2, "Vidro", (1, 1, 1), 0., -.3)
        if sul and W.l > 12 and i % 2: W.v.append((u - 1.1, u + 1.1, zb_ + 3.2, z1 - .8)); W.q(u - 1.1, u + 1.1, zb_ + 3.2, z1 - .8, "Vidro", (1, 1, 1), 0., -.3)
    if sul and max(a[1], b[1]) < 470 and W.l > 15: zg = G(*W.P(W.l / 2, 0)[:2]) + .27; saguao(W, zg); W.v.append((W.l / 2 - 4, W.l / 2 + 4, zg, zg + 3.0));  W.caixa(W.l / 2 - 5.2, W.l / 2 + 5.2, zg + 3.2, zg + 3.5, 0, 3.2, "Concreto", CONCR, .2); W.caixa(W.l / 2 - 5., W.l / 2 + 5., zg + 3.62, zg + 4.5, 0, .16, "Letreiro", hx("7C8388")); EST.text("Estação Comandante Sampaio", 9., .5, W.P(W.l / 2, zg + 4.06, .16), W.yaw, "LuzLetreiro", (.96, .96, .94), .02); ACESSO = W.P(W.l / 2, 0, 3.)
    W.muro(zb_, z2, "Concreto", CONCR, .5, .3); W.caixa(-.1, W.l + .1, z2, z2 + .5, -.3, .25, "Concreto", CONCR, .3); W.caixa(0, W.l, z1 - .1, z1 + .25, 0, .12, "Concreto", CONCR, .3)
for x in np.arange(LARGO[0], LARGO[2] - .1, 3.):                      # piso do largo, acompanhando o terreno
    for y in np.arange(LARGO[1], LARGO[3] - .1, 3.):
        q = [(x, y), (x + 3, y), (x + 3, y + 3), (x, y + 3)]
        if not dentro((x + 1.5, y + 1.5), Rg): EST.face([(*p, G(*p) + .26) for p in q], "Calcada", (1, 1, 1))
# estacionamento diante da entrada (contorno OSM 464231221): duas pistas, tres faixas de vagas, passeio arborizado e gradil na avenida; posicao de vagas aproximada
PT = Malha(); _e = np.array((51., -6.)) / math.hypot(51, 6); _n = np.array((6., 51.)) / math.hypot(51, 6); E_ = lambda u, v: tuple(np.array((-221., 403.)) + _e * u + _n * v); ang_e = math.atan2(_e[1], _e[0]); zq = lambda x, y, k=.24: G(x, y) + k
def chao(u0, v0, u1, v1, mat, k, cor=(1, 1, 1), passo=3.):
    nu, nv = max(1, round((u1 - u0) / passo)), max(1, round((v1 - v0) / passo))
    for i in range(nu):
        for j in range(nv): a, b, c, d = u0 + (u1 - u0) * i / nu, u0 + (u1 - u0) * (i + 1) / nu, v0 + (v1 - v0) * j / nv, v0 + (v1 - v0) * (j + 1) / nv; PT.face([(*E_(*q), zq(*E_(*q), k)) for q in ((a, c), (b, c), (b, d), (a, d))], mat, cor)
chao(0, -1, 37.5, 55, "Asfalto", .24, (1.1, 1.1, 1.1)); chao(37.5, -1, 43.5, 55, "Grama", .27); chao(43.5, -7, 49.5, 57, "Calcada", .29); chao(46.2, -6, 46.55, 56, "Faixa", .30, AM); chao(5.5, -9, 13.5, -1, "Asfalto", .20)
for u0, u1 in ((.8, 5.8), (13.2, 18.2), (18.2, 23.2), (31.5, 36.5)):
    for i in range(17):
        v = 7 + i * 2.6; chao(u0, v - .05, u1, v + .05, "Faixa", .252, BRc, 2.5)
        if i < 16 and R.random() < .62 and not (u0 < 1 and i < 1): x = E_((u0 + u1) / 2 + R.uniform(-.2, .2), v + 1.3); R.random(); y_ = ang_e + R.choice((0, math.pi)); R.choice(CARROS); estaciona(x, y_, .24, POPULAR)
for v in range(4, 54, 8): ARV.append((*E_(40.5, v), "rua", R.uniform(5, 7.5)))
for v in (8, 30, 50):
    for u in (24.6, 6.3): x = E_(u, v); inst("SM_Poste_Concreto", *x, zq(*x) - .02, ang_e); POSTES.setdefault("estacao", []).append((np.array(x), ang_e))
for v in (16, 34): x = E_(43.1, v); inst("SM_Banco", *x, zq(*x, .28), ang_e + math.pi / 2)
def gradil(P0, P1):
    W = Parede(PT, P0, P1, 0); n = max(1, int(W.l / 2.4)); g0 = lambda u: G(*W.P(u, 0)[:2])
    for i in range(n):
        a, b = W.l * i / n, W.l * (i + 1) / n; za, zb = g0(a), g0(b); m_ = min(za, zb); W.caixa(a, b, m_ - .3, max(za, zb) + .55, -.1, .1, "Concreto", (.92, .92, .9), .4); PT.tube([W.P(a, za + .55, 0), W.P(a, za + 2.1, 0)], .035, "MetalPintado", (.12, .16, .17), 6)
        for k in (.7, 2.0): PT.tube([W.P(a, za + k, 0), W.P(b, zb + k, 0)], .018, "MetalPintado", (.12, .16, .17), 5, False)
        for k in range(1, 16): f = k / 16; u = a + (b - a) * f; z = za + (zb - za) * f; PT.tube([W.P(u, z + .55, 0), W.P(u, z + 2.05, 0)], .009, "MetalPintado", (.12, .16, .17), 4, False)
[gradil(E_(*a), E_(*b)) for a, b in (((0, -1), (5.4, -1)), ((13.6, -1), (43.4, -1)), ((49.6, -1), (52, -1)), ((0, 55), (0, -1)))]
x = E_(3, 2.6); k = Malha(); k.box(-1.1, -1.1, 0, 1.1, 1.1, 2.5, "Pintura", (.84, .84, .82), .03); k.box(-1.12, -.8, 1.05, 1.12, .8, 2.05, "Vidro"); k.box(-1.4, -1.4, 2.5, 1.4, 1.4, 2.64, "Concreto", CONCR); PT.add(k, (*x, zq(*x) - .05), ang_e)       # guarita
x = E_(13.2, .2); PT.box(x[0] - .18, x[1] - .18, G(*x), x[0] + .18, x[1] + .18, zq(*x) + 1.05, "MetalPintado", (.80, .55, .03), .02); PT.tube([(*x, zq(*x) + .95), (*E_(9.6, .2), zq(*x) + 3.6)], .035, "MetalPintado", (.85, .1, .06), 6)     # cancela aberta
x = E_(41.6, -4.4); k = Malha(); k.box(-.75, -.12, 0, .75, .12, 5.2, "MetalPintado", (.09, .10, .11), .02); k.box(-.76, -.13, 3.9, .76, .13, 4.0, "LuzLetreiro", (.75, .08, .06))
for e in (0, math.pi): sg = -1 if not e else 1; k.text("TREM", 1.1, .4, (0, sg * .135, 4.6), e, "LuzLetreiro", (.95, .94, .92), .004); k.text("Estação", 1.1, .2, (0, sg * .135, 3.45), e, "LuzLetreiro", (.95, .94, .92), .004); k.text("Comandante", 1.25, .2, (0, sg * .135, 3.12), e, "LuzLetreiro", (.95, .94, .92), .004); k.text("Sampaio", 1.1, .2, (0, sg * .135, 2.8), e, "LuzLetreiro", (.95, .94, .92), .004)
PT.add(k, (*x, zq(*x)), ang_e)
for q in FER_MATA: ARV.append(q)
# ---------------------------------------------------------------- bicicletas: paraciclos em pontos de interesse; cada bicicleta tem id fixo
ANC = [("estacao", E_(45, 53)), ("autonomistas", (-186, 372)), ("bilac-minhoto", (-20, 20)), ("mercado", (-60, 12)), ("salao", (66, -62)), ("the-pet", (-222, -102)), ("ferragens", (18, 282)), ("senzala", (41, 380)), ("praca-samba", (-358, 238)), ("praca-saraiva", (-546, 144)), ("praca-redentor", (-975, 268)), ("hildebrando", (-445, -114)), ("autonomistas-oeste", (-845, 540)), ("minhoto-norte", (-37, 140))]; BICIS = []
for nome, at in ANC:
    if nome == "estacao": pts = [(np.array(E_(44.4, v)), ang_e + math.pi / 2, .29) for v in (50, 47.6, 45.2)]
    else:
        c = leva(at, .8); pts = []; tg = (lambda g: np.array([-g[1], g[0]]))(grad(*c))
        for k in sorted(range(-60, 61), key=abs):
            x = leva(c + tg * k * .5, .8); g = grad(*x)
            if all(math.dist(x, q[0]) > 2.3 for q in pts) and livre(x, 1.05) and not na_garagem(x, 1.2) and not dono(x) and abs(D(*x) - .8) < .1: pts.append((x, math.atan2(g[0], -g[1]), .15))
            if len(pts) == 2: break
    for i, (x, y, z) in enumerate(pts): inst("SM_Paraciclo", *x, G(*x) + z, y); OBST.append((*x, 1.1)); b = np.array(x) + np.array((-math.sin(y), math.cos(y))) * .30; BICIS.append(dict(id=f"{nome}-{i + 1}", x=round(float(b[0]), 3), y=round(float(b[1]), 3), z=round(G(*b) + z, 3), yaw=round(math.degrees(y), 1), cor=i % 4))
print("bicicletas", len(BICIS), "estacionamento", len(PT.f))
EST.poly(Rg, z2 + .1, "Concreto", (.8, .8, .78), dirt=.4); EST.poly(Rg, z1, "Concreto", (.8, .8, .78), up=False)
for x in np.arange(-240, -145, 12.):
    for s_, n_ in ilhas: EST.box(x - .35, (em(s_, x) + em(n_, x)) / 2 - .35, zp - 1, x + .35, (em(s_, x) + em(n_, x)) / 2 + .35, z1, "Concreto", CONCR, .03)
print(f"{time.time()-T0:.0f}s ferrovia", len(VIA.f), "estacao", len(EST.f), "acesso", [round(k, 1) for k in ACESSO])
# ---------------------------------------------------------------- casas genericas para o horizonte (ilustrativas)
GEN = []
for i in range(10):
    w, h = R.uniform(7, 12), R.uniform(9, 16); l = dict(q=[(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], fr=[(0, w, 5, (0, -1)), (2, w, 5, (0, 1))], fundo=False, hero=False, id=90000 + i, a=w * h, c=(0, 0), r=random.Random(500 + i)); m = Malha(); n0 = len(INST); g_, s_, d_ = G, sdf, dono; G = lambda x, y: 0.; dono = lambda p, ex=None: None; predio(l, m, 0); G, dono = g_, d_
    for e in INST[n0:]:
        if "x" in e[0].rsplit("_", 1)[1]: W_, H_ = [int(k) / 100 for k in e[0].rsplit("_", 1)[1].split("x")]; y = math.radians(e[4]); W = Parede(m, (e[1] - math.cos(y) * W_ / 2, e[2] - math.sin(y) * W_ / 2), (e[1] + math.cos(y) * W_ / 2, e[2] + math.sin(y) * W_ / 2), e[3]); W.q(0, W_, 0, H_, "Vidro", (1, 1, 1), 0., -.08)
    del INST[n0:]; GEN.append(m)
TOR = []
for i in range(4):                                                    # edificios altos do horizonte
    m = Malha(); w, h, z = R.uniform(14, 20), R.uniform(16, 26), R.choice((36, 48, 60, 72)); c = R.choice(CORES); q = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
    for a, b in zip(q, q[1:] + q[:1]):
        W = Parede(m, a, b, 0); W.muro(-4, z, "Pintura", c); n = int(W.l / 3.2)
        for f in range(1, int(z / 3)):
            for j in range(n): W.q(W.l * (j + .5) / n - .8, W.l * (j + .5) / n + .8, f * 3 + .9, f * 3 + 2.3, "Vidro", (1, 1, 1), 0., .02)
            if i % 2: W.caixa(W.l * .1, W.l * .9, f * 3, f * 3 + .9, 0, .5, "Pintura", tuple(k * .85 for k in c))
    m.poly(q, z, "Concreto"); m.box(-3, -3, z, 3, 3, z + 4, "Pintura", c); TOR.append(m)
# ---------------------------------------------------------------- terreno alem do retangulo (ilustrativo): quadras e ruas na mesma malha das casas do horizonte
TERR = Malha(); _mata = [[tuple(p) for p in a["anel"]] for a in OSM["areas"] if a.get("anel") and a["tipo"] in ("wood", "military", "greenfield")]; _tr = [p for t in FER["trilhos"] for p in t]
def alem(x, y):                                                       # mesma formula de altf() em unreal/KM18/Scripts/03_mapa.py
    k = max(0, min(1, math.hypot(max(AX0 - x, 0, x - AX1), max(AY0 - y, 0, y - AY1)) / 900)); return G(max(AX0, min(AX1, x)), max(AY0, min(AY1, y))) * (1 - k) + k * (18 + 16 * math.sin(x / 410 + 1) * math.cos(y / 530) + 9 * math.sin(x / 173 + y / 211)) - .35
_rt = random.Random(77); _zt = {}
def _pt(x, y):
    if (x, y) not in _zt: _zt[x, y] = (x, y, alem(x, y))
    return _zt[x, y]
for gx in range(int(AX0) - 1105, int(AX1) + 1105, 13):
    for gy in range(int(AY0) - 1105, int(AY1) + 1105, 17):
        x, y = gx + 6.5, gy + 8.5
        if AX0 + 14 < x < AX1 - 14 and AY0 + 18 < y < AY1 - 18: continue
        fora = max(AX0 - x, x - AX1, AY0 - y, y - AY1); c = [_pt(gx - 6, gy - 8), _pt(gx + 7, gy - 8), _pt(gx + 7, gy + 9), _pt(gx - 6, gy + 9)]
        if fora > 650 or any(dentro((x, y), b) for b in _mata): TERR.face(c, "Grama", (1, 1, 1))
        elif gx % 91 < 13 or gy % 119 < 17: TERR.face(c, "Asfalto", (1.15, 1.15, 1.15))
        else: k = _rt.uniform(.62, .95); TERR.face(c, "Concreto", (k, k * .96, k * .9)) if _rt.random() < .82 else TERR.face(c, "Grama", (.9, .9, .9))
# ---------------------------------------------------------------- saida
cols = {n: bpy.data.collections.new(n) for n in ("Lotes", "Entorno", "Vias", "Horizonte")}; [bpy.context.scene.collection.children.link(c) for c in cols.values()]; obs = {k: [] for k in cols}; tri = 0
TUDO = bool(os.environ.get("BAIRRO")); TRIS = 0; [os.remove(v) for v in glob.glob(ROOT + "/glb/*.glb") if "kit" not in v]      # BAIRRO=1 guarda tambem o .blend com tudo, para previas; gasta bem mais memoria
def mem():
    """memoria reservada por este processo, em MB"""
    import ctypes; b = (ctypes.c_size_t * 10)(); ctypes.windll.psapi.GetProcessMemoryInfo(ctypes.c_void_p(-1), ctypes.byref(b), 80); return b[7] // 2 ** 20
def saida(k, L, fica):
    """Vira objeto, exporta em partes pequenas e descarta o que nao vai para o .blend: o bairro inteiro nunca esta na memoria de uma vez. L: (nome, malha, junta vertices, propriedades)"""
    global TRIS
    n = {"Lotes": 60, "Entorno": 2, "Vias": 8}.get(k, 6); L = [q for q in L if q[1].f or q[1].z]; lj = [q for q in L if q[0] in LJ]; L = [q for q in L if q[0] not in LJ]
    for arq, parte in [*([("lotes_lojas", lj)] if lj else []), *((f"{k.lower()}_{i // n:02d}", L[i:i + n]) for i in range(0, len(L), n))]:
        O = []
        for nome, m, junta, prop in parte: o = m.fim(nome, cols[k], junta); O.append(o); [o.__setitem__(a, b) for a, b in prop.items()]; TRIS += len(o.data.loops) - 2 * len(o.data.polygons)
        exporta(O, f"{ROOT}/glb/{arq}.glb"); print(f"{time.time()-T0:.0f}s exportado", arq, mem(), "MB"); obs[k] += [o for o in O if TUDO or fica(o.name)]; [bpy.data.meshes.remove(o.data) for o in O if not (TUDO or fica(o.name))]; del O; gc.collect()
SET = {a + b for a in "ABCDEFGH" for b in "123456"}; LJ = {f"SM_Lote_{l['id']:04d}" for l, _ in HEROIS if l.get("explora")}
print(f"{time.time()-T0:.0f}s malhas prontas", mem(), "MB"); [m.compacta() for d in (SOLOS, MARCAS, CABOS, VAZIOS) for m in d.values()]; [m.compacta() for m in (*GEN, *TOR, VIA, EST, PT, PATIOS, CANTEIRO, MOSAICO, TERR)]; bpy.context.preferences.edit.use_global_undo = False; gc.collect(); print("compactadas", mem(), "MB")
saida("Lotes", [(f"SM_Lote_{l['id']:04d}", m, False, dict(tipo=l["tipo"], local=l.get("local", {}).get("name", ""))) for l, m in HEROIS], lambda n: True)
saida("Entorno", [(f"SM_Entorno_{k}", m, False, {}) for k, m in sorted(TILES.items())], lambda n: False)
saida("Vias", [(f"SM_Letras_{k}", m, False, {}) for k, m in sorted(LETRAS.items())] + [(n, m, n in ("SM_Solo_Trecho", "SM_Solo_Frente", "SM_Solo_Horizonte"), {}) for n, m in [(f"SM_Solo_{k}", m) for k, m in SOLOS.items()] + [(f"SM_Sinalizacao_{k}", m) for k, m in MARCAS.items()] + [(f"SM_Fiacao_{k}", m) for k, m in CABOS.items()] + [(f"SM_MurosDivisa_{k}", m) for k, m in VAZIOS.items()] + [("SM_Ferrovia", VIA), ("SM_Estacao", EST), ("SM_EstacaoPatio", PT), ("SM_PatiosReferencia", PATIOS), ("SM_CanteiroAutonomistas", CANTEIRO), ("SM_CalcadaMosaico", MOSAICO), ("SM_Solo_Horizonte", TERR)]], lambda n: n.split("_")[-1] not in SET)
saida("Horizonte", [(f"SM_Casa_Horizonte_{i}", m, False, {}) for i, m in enumerate(GEN)] + [(f"SM_Torre_Horizonte_{i}", m, False, {}) for i, m in enumerate(TOR)], lambda n: False)
for i, o in enumerate(obs["Horizonte"]): o.location = (i * 30, -900, 0)
TRILHO = [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for t in FER["trilhos"] for a, b in zip(t, t[1:]) for n in [max(1, int(math.dist(a, b) // 10))] for i in range(n + 1)]; TRILHO = [p for p in TRILHO if AX0 - 640 < p[0] < AX1 + 640]
CASAS = []; BOSQUE = [[tuple(p) for p in a["anel"]] for a in OSM["areas"] if a.get("anel") and a["tipo"] in ("wood", "military", "greenfield")]      # horizonte alem do retangulo; dentro dele so entram telhados detectados
for gx in range(int(AX0) - 640, int(AX1) + 640, 13):
    for gy in range(int(AY0) - 640, int(AY1) + 640, 17):
        if gx % 91 < 13 or gy % 119 < 17: continue
        x, y = gx + R.uniform(-1, 1), gy + R.uniform(-2, 2); fora = max(AX0 - x, x - AX1, AY0 - y, y - AY1)
        if fora < 8 or R.random() < .12 or (fora > 300 and R.random() < .3): continue
        if any(math.hypot(x - p[0], y - p[1]) < 13 for p in TRILHO) or any(dentro((x, y), b) for b in BOSQUE): continue
        CASAS.append([round(x, 1), round(y, 1), R.randrange(10), R.choice((0, 180, 90))])
# ---------------------------------------------------------------- circulacao simulada: circuitos pelas ruas, respeitando a mao do OpenStreetMap
import heapq
def cerca():
    """Limite navegavel: uniao do contorno do IBGE (margem de 45 m) com a frente da estacao, tirada de uma grade de 15 m e simplificada."""
    h = 15.; den = lambda i, j: (lambda p: (no_bairro(p, 45) or -420 < p[0] < 220 and -200 < p[1] < 486) and AX0 + 20 < p[0] < AX1 - 20 and AY0 + 20 < p[1] < AY1 - 20)((AX0 + (i + .5) * h, AY0 + (j + .5) * h)); nx, ny = int((AX1 - AX0) / h), int((AY1 - AY0) / h); C_ = {(i, j) for i in range(nx) for j in range(ny) if den(i, j)}; prox = {}
    for i, j in C_:
        for (a, b), u, w in (((0, -1), (0, 0), (1, 0)), ((1, 0), (1, 0), (1, 1)), ((0, 1), (1, 1), (0, 1)), ((-1, 0), (0, 1), (0, 0))):
            if (i + a, j + b) not in C_: prox[(i + u[0], j + u[1])] = (i + w[0], j + w[1])
    voltas = []
    while prox:
        ini = next(iter(prox)); c = [ini]; p = prox.pop(ini)
        while p != ini and p in prox: c.append(p); p = prox.pop(p)
        voltas.append(c)
    c = max(voltas, key=len)
    def simp(L, tol):
        if len(L) < 3: return L
        a, b = np.array(L[0], float), np.array(L[-1], float); v = b - a; l = np.hypot(*v); d = [abs(v[0] * (p[1] - a[1]) - v[1] * (p[0] - a[0])) / l if l > .5 else math.dist(p, a) for p in L]; i = int(np.argmax(d)); return simp(L[:i + 1], tol)[:-1] + simp(L[i:], tol) if d[i] > tol else [L[0], L[-1]]
    m = max(range(len(c)), key=lambda i: math.dist(c[0], c[i])); s_ = simp(c[:m + 1], 1.1)[:-1] + simp(c[m:] + [c[0]], 1.1)[:-1]; print("limite", len(s_), "lados", len(C_) * h * h / 1e4, "ha"); return [[AX0 + i * h, AY0 + j * h] for i, j in s_]
CERCA = cerca()
NO = lambda p: (round(p[0], 1), round(p[1], 1)); GRAFO = {}
for st in T["streets"]:
    if st["kind"] in ("footway", "path", "steps", "pedestrian", "service"): continue
    mao = SAT["vias"].get(str(st["osmId"]), {}).get("maoUnica", False); L_ = [tuple(p) for p in st["line"]]
    for a, b in zip(L_, L_[1:]):
        w = math.dist(a, b); GRAFO.setdefault(NO(a), []).append((NO(b), w, bool(mao), st["kind"]))
        if not mao: GRAFO.setdefault(NO(b), []).append((NO(a), w, False, st["kind"]))
def caminho(a, b, evita=()):
    F_ = [(0, a, None)]; veio = {}
    while F_:
        d, u, w = heapq.heappop(F_)
        if u in veio: continue
        veio[u] = w
        if u == b: break
        for v, k, mao, _ in GRAFO.get(u, ()):
            if v not in veio and v != w: heapq.heappush(F_, (d + k * (6 if (u, v) in evita or (v, u) in evita else 1), v, u))
    if b not in veio: return None
    P = [b]
    while veio[P[-1]]: P.append(veio[P[-1]])
    return P[::-1]
def circuito(nome, pontos, carros):
    """Fecha um circuito passando perto dos pontos dados, na ordem; None quando a mao das ruas nao permite."""
    nos = [min(GRAFO, key=lambda k: math.dist(k, p)) for p in pontos]; P = []; usa = set()
    for a, b in zip(nos, nos[1:] + nos[:1]):
        c = caminho(a, b, usa)
        if not c: print("rota", nome, "sem caminho", a, b); return None
        P += c[:-1]; usa |= set(zip(c, c[1:]))
    M = {(u, v): m for u in GRAFO for v, _, m, _ in GRAFO[u]}; meia = {}
    for q in SEG: meia[(NO(q[:2]), NO(q[2:4]))] = q[4]
    desl = [0. if M.get((a, b)) else 1.35 for a, b in zip(P, P[1:] + P[:1])]; Q = []                # mao dupla: anda pela direita do eixo
    for i, p in enumerate(P):
        a, b = P[i - 1], P[(i + 1) % len(P)]; d1, d2 = np.subtract(p, a), np.subtract(b, p); d1 = d1 / (np.hypot(*d1) or 1); d2 = d2 / (np.hypot(*d2) or 1); n = np.array((d1[1] + d2[1], -d1[0] - d2[0])); l = np.hypot(*n)
        if l < .5: continue                                            # retorno: some o bico
        n = n / l; k = (desl[i - 1] + desl[i]) / 2 / max(.6, float(n @ (d1[1], -d1[0]))); Q.append((p[0] + n[0] * k, p[1] + n[1] * k))
    R_ = []                                                            # curva em quina vira arco curto; pontos muito juntos saem
    for i, p in enumerate(Q):
        a, b = Q[i - 1], Q[(i + 1) % len(Q)]; da, db = math.dist(a, p), math.dist(p, b)
        if da < .5: continue
        ang = abs((math.atan2(b[1] - p[1], b[0] - p[0]) - math.atan2(p[1] - a[1], p[0] - a[0]) + math.pi) % (2 * math.pi) - math.pi)
        if ang < .35: R_.append(p); continue
        c = min(6., da * .45, db * .45); u, v = [(p[z] + (a[z] - p[z]) * c / da) for z in (0, 1)], [(p[z] + (b[z] - p[z]) * c / db) for z in (0, 1)]; R_ += [tuple(u), tuple(.5 * p[z] + .25 * (u[z] + v[z]) for z in (0, 1)), tuple(v)]
    F_ = []
    for a, b in zip(R_, R_[1:] + R_[:1]):
        n = max(1, int(math.dist(a, b) // 16)); F_ += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]
    F_ = [p for p, q in zip(F_, F_[1:] + F_[:1]) if math.dist(p, q) > 1.2]; ext = sum(math.dist(a, b) for a, b in zip(F_, F_[1:] + F_[:1])); print("rota", nome, len(F_), "pontos", round(ext), "m"); return dict(nome=nome, carros=carros, pontos=[[round(p[0], 2), round(p[1], 2), round(G(*p) + .02, 2)] for p in F_])
_ln = [s_ for s_ in SEG if s_[6] == "primary"]; ROTAS = [r_ for r_ in (circuito("Autonomistas", [(-160, 374), (384, 506), (361, 515), (-156.6, 385.2), (-900, 595)], 24), circuito("Sampaio", [(-90, 262), (-420, 330), (-560, 220), (-300, 150)], 7), circuito("Hildebrando", [(-300, -120), (-640, -130), (-600, 60), (-330, 20)], 7), circuito("Leste", [(150, -60), (330, -80), (300, 90), (120, 60)], 6), circuito("Quitauna", [(-1050, 250), (-820, 60), (-700, 250), (-900, 420)], 7)) if r_]
PASSEIOS = []
for nome, at, n in (("autonomistas-sul", (-200, 366), 8), ("autonomistas-norte", (-260, 402), 5), ("autonomistas-leste", (-60, 366), 6), ("sampaio", (-90, 255), 6), ("redentor", (-975, 268), 4), ("hildebrando-oeste", (-445, -110), 5), ("imaculada", (-560, 215), 5)):
    k = min(range(len(QUADRAS)), key=lambda i: float(np.min(np.hypot(*(_PQ[i] - at).T)))); P = levaN(_PQ[k][::8], 1.45); j = int(np.argmin(np.hypot(*(P - at).T))); fecha = math.dist(QUADRAS[k][0][0], QUADRAS[k][-1][0]) < 3 and len(P) * 4 < 900
    if not fecha: P = P[max(0, j - 55):j + 55]; P = np.concatenate([P, levaN(P[::-1], 1.9)[1:-1]])          # quadra longa: vai e volta no trecho
    PASSEIOS.append(dict(nome=nome, pessoas=n, pontos=[[round(float(x), 2), round(float(y), 2), round(G(x, y) + .17, 2)] for x, y in P]))
print("passeios", [(p["nome"], len(p["pontos"])) for p in PASSEIOS])
FACH = {p["id"]: p for p in (*T["places"], *LOC) if "fachada" in p}
def marco(p):
    """Posicao do rotulo na fachada associada (ou na coordenada da fonte) e ponto de chegada na calcada."""
    f = next((FACH[i] for i in (p["id"], *p.get("outrosIds", [])) if i in FACH), None); at = f["fachada"] if f else p["at"]; lj = next((x for x in INTERIORES if f and x["id"] == f["id"]), None)
    if p["nome"].startswith("Estação"): at = ACESSO[:2]; c = np.array(ACESSO[:2]) + (0, -9)
    elif lj: at = lj["entrada"][:2]; y = math.radians(lj["yaw"]); c = np.array(at) + np.array((math.sin(y), -math.cos(y))) * 2.2
    else:
        c = leva(at, 1.3) if D(*at) > 1.3 else np.array(at)
        for _ in range(8):
            if not dono(c) and livre(c, .35): break
            g = grad(*c); c = leva(c + np.array([-g[1], g[0]]) * .9, 1.3)
    return dict(id=p["id"], x=round(float(at[0]), 2), y=round(float(at[1]), 2), z=round(G(*at), 2), cx=round(float(c[0]), 2), cy=round(float(c[1]), 2), cz=round(G(*c) + .15, 2), associacao=f.get("associacao", "fachada do levantamento anterior") if f else "coordenada da fonte")
marcos = [marco(p) for p in CATALOGO["locais"]]; [x.update(id=next(p["id"] for p in CATALOGO["locais"] if x["id"] in (p["id"], *p.get("outrosIds", [])))) for x in INTERIORES]
def mal_parado(e):
    """veiculo dentro de construcao que nao seja salao, oficina ou posto, ou atravessado na calcada"""
    if not e[0].startswith(("SM_Carro", "SM_Moto")) or not no_bairro(e[1:3]): return False
    m = 1.95 if "Carro" in e[0] else .8; a = math.radians(e[4]); P = [(e[1] + math.cos(a) * k, e[2] + math.sin(a) * k) for k in (-m, 0, m)]; return any(dono(p) and dono(p).get("desenho") not in COM_CARRO for p in P) or any(.35 < float(k) < S - .3 for k in sdf(P))
_n = len(INST); INST = [e for e in INST if not mal_parado(e)]; print("veiculos mal parados retirados", _n - len(INST))
INST = [e for e in INST if not any(math.dist(e[1:3], (x, y)) < r_ and filtro in e[0] for x, y, r_, filtro in AJ["remover"])] + [[*e] for e in AJ["incluir"]]
json.dump(dict(unidade="m, X leste, Y norte", instancias=INST, arvores=[[round(a[0], 2), round(a[1], 2), round(G(*a[:2]) + (.13 if a[2] == "rua" else .1), 2), a[2], a[3]] for a in ARV], casas=CASAS, locais=marcos, interiores=INTERIORES, bicicletas=BICIS, trepadeiras=TREPA, vasos=VASOS, postes=[[round(float(x[0]), 2), round(float(x[1]), 2), round(G(*x), 2), round(math.degrees(y), 1)] for ps in POSTES.values() for x, y in ps], setores=[dict(id=k, x0=AX0 + "ABCDEFGH".index(k[0]) * 262.5, y0=AY0 + (int(k[1]) - 1) * 247.5, lotes=sum(setor(*l["c"]) == k for l in LOTES), detalhados=sum(setor(*l["c"]) == k and l["hero"] for l in LOTES), no_bairro=sum(setor(*l["c"]) == k and no_bairro(l["c"]) for l in LOTES), locais=sum(setor(*l["c"]) == k and "local" in l for l in LOTES)) for k in (a + b for a in "ABCDEFGH" for b in "123456")], area=[AX0, AY0, AX1, AY1], relevo=dict(x0=T["relief"]["x0"], y0=T["relief"]["y0"], passo=10, z=np.round(Hh, 2).tolist()), cerca=CERCA, rotas=ROTAS, calcadas=PASSEIOS, lotes=[dict(id=l["id"], sid=l["sid"], tipo=l["tipo"], pisos=l["pisos"], area=round(l["a"]), altura_satelite=round(l["hs"], 1) if l.get("hs") else None, local=l.get("local", {}).get("name")) for l, _ in HEROIS]), open(ROOT + "/layout.json", "w", encoding="utf-8"), ensure_ascii=False)
json.dump([[round(b["x"], 1), round(b["y"], 1)] for b in BICIS if b["id"].endswith("-1")], open(ROOT + "/../../public/data/bicicletas.json", "w", encoding="utf-8"))      # pontos no mapa do site
if TUDO: bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(ROOT + "/../../.cache/km18/KM18_Bairro.blend"), compress=True, copy=True)
if TUDO: [bpy.data.meshes.remove(o.data) for k in obs for o in obs[k] if k in ("Entorno", "Horizonte") or k == "Vias" and o.name.split("_")[-1] in SET]
import shutil
_b, _h = ROOT + "/KM18_Trecho.blend", ROOT + "/../../.cache/km18/trecho.sha1"; _sha = lambda: hashlib.sha1(open(_b, "rb").read()).hexdigest()
if os.path.exists(_b) and (not os.path.exists(_h) or open(_h).read() != _sha()): _d = ROOT + f"/../../.cache/km18/manual/KM18_Trecho-{time.strftime('%Y%m%d-%H%M%S')}.blend"; os.makedirs(os.path.dirname(_d), exist_ok=True); shutil.copy2(_b, _d); print("blend editado fora do gerador; copia em", os.path.abspath(_d))
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(_b), compress=True); open(_h, "w").write(_sha())
print(f"{time.time()-T0:.0f}s FIM lotes", len(HEROIS), "tris", TRIS, "inst", len(INST), "arv", len(ARV), "casas", len(CASAS), "cruz", len(CRUZ), "locais associados", len(usados))
