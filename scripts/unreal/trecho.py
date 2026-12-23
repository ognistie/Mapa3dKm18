"""Monta o trecho Olavo Bilac / Azevedo Minhoto / Gasparino Lunardi / Hildebrando de Lima e o entorno.
blender -b --factory-startup --python scripts/unreal/trecho.py
Fontes: art/unreal/trecho.json (pegadas, eixos e relevo) e satelite.json (alturas, copas, maos, lombadas e faixas). Divisao de lotes, fachadas, cores e recuos sao aproximacao visual."""
import sys, os, math, json, random, time, glob, hashlib, pickle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
from malha import Malha, exporta
import lojas
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../art/unreal"); T = json.load(open(ROOT + "/trecho.json", encoding="utf-8")); T0 = time.time(); SAT = json.load(open(ROOT + "/satelite.json", encoding="utf-8")); FER = json.load(open(ROOT + "/ferrovia.json", encoding="utf-8")); CATALOGO = json.load(open(ROOT + "/../../public/data/catalogo.json", encoding="utf-8"))
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
HX, HY0, HY1 = 165, -150, 185                     # retangulo de detalhe
S = 2.6                                          # calcada
L_ = lambda v: v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4
def hx(h): return tuple(L_(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4))
# ---------------------------------------------------------------- relevo
Hh = np.array(T["relief"]["heights"])
for _ in range(5): p = np.pad(Hh, 1, mode="edge"); Hh = (p[1:-1, 1:-1] * 4 + (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:]) * 2 + p[:-2, :-2] + p[2:, 2:] + p[:-2, 2:] + p[2:, :-2]) / 16
def grade(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); u = np.clip((x + 700) / 10, 0, Hh.shape[1] - 1.001); v = np.clip((y + 700) / 10, 0, Hh.shape[0] - 1.001); i, j = u.astype(int), v.astype(int); a, b = u - i, v - j
    a, b = a * a * (3 - 2 * a) * .5 + a * .5, b * b * (3 - 2 * b) * .5 + b * .5
    return (Hh[j, i] * (1 - a) + Hh[j, i + 1] * a) * (1 - b) + (Hh[j + 1, i] * (1 - a) + Hh[j + 1, i + 1] * a) * b
G = lambda x, y: float(grade(x, y))
# ---------------------------------------------------------------- eixos e distancia
SEG = []
for s in T["streets"]:
    if s["kind"] in ("footway", "path", "steps", "pedestrian"): continue
    half = {"service": 2.3, "secondary": 6.4, "primary": 7.5, "tertiary": 5.0}.get(s["kind"], 4.4); dy = 0
    if s["name"] == "Avenida Hildebrando de Lima": dy = -2.4       # eixo OSM deslocado em relacao as pegadas
    for a, b in zip(s["line"], s["line"][1:]):
        if math.dist(a, b) > .01: SEG.append((a[0], a[1] + dy, b[0], b[1] + dy, half, s["name"], s["kind"], SAT["vias"].get(str(s["osmId"]), {}).get("maoUnica", False)))
A = np.array([q[:5] for q in SEG]); DIR = A[:, 2:4] - A[:, :2]; LEN = np.hypot(*DIR.T); DIR = DIR / LEN[:, None]
CROSS = np.abs(DIR[:, None, 0] * DIR[None, :, 1] - DIR[:, None, 1] * DIR[None, :, 0]) > .5
def sdf(P, full=False):
    """Distancia assinada ate a guia (negativo = pista), com esquinas arredondadas em raio de 5 m."""
    P = np.asarray(P, float).reshape(-1, 2); out = np.empty(len(P)); idx = np.empty(len(P), int); sec = np.empty(len(P))
    for k in range(0, len(P), 6000):
        q = P[k:k + 6000]; rx = q[:, None, 0] - A[None, :, 0]; ry = q[:, None, 1] - A[None, :, 1]; t = np.clip(rx * DIR[:, 0] + ry * DIR[:, 1], 0, LEN)
        d = np.hypot(rx - t * DIR[:, 0], ry - t * DIR[:, 1]) - A[:, 4]; i = d.argmin(1); a = d[np.arange(len(q)), i]; b = np.where(CROSS[i], d, 1e9).min(1); R = 5.
        r = R - np.hypot(np.maximum(R - a, 0), np.maximum(R - b, 0)); out[k:k + 6000] = np.where((a < R) & (b < R) & (a > 0) & (b > 0), r, np.minimum(a, b)); idx[k:k + 6000] = i; sec[k:k + 6000] = b
    return (out, idx, sec) if full else out
D = lambda x, y: float(sdf([(x, y)])[0])
def grad(x, y, e=.25): d = sdf([(x + e, y), (x - e, y), (x, y + e), (x, y - e)]); g = np.array([d[0] - d[1], d[2] - d[3]]); n = np.hypot(*g); return g / n if n > 1e-6 else np.array([1., 0.])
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
def faces_rua(q, lim=17):
    out = []
    for i, (a, b) in enumerate(zip(q, q[1:] + q[:1])):
        l = math.dist(a, b)
        if l < 2.2: continue
        m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); n = ((b[1] - a[1]) / l, -(b[0] - a[0]) / l); d, e = sdf([m, (m[0] + n[0], m[1] + n[1])])
        if d < lim and d - e > .72: out.append((i, l, d, n))
    return out
# ---------------------------------------------------------------- parcelamento
R = random.Random(1818); LOTES = []
MARCOS = {"Minimercado Extra": (-80, -15), "Drogasil": (2.8, -63.4)}
def parcela(q, nivel, hero):
    ar = area(q)
    if ar < 22: return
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
    if area(q) > 20 and max(abs(m[0]), abs(m[1])) < 640 and not any(dentro(m, b["ring"]) or math.dist(m, b["center"]) < 9 for b in T["buildings"]): T["buildings"].append(dict(id=c["id"], ring=q, center=m, area=area(q)))
LARGO = (-179., 453., -140., 481.)                                       # frente da estacao: o cadastro tem um telhado de cobertura aqui; fica livre para a chegada a pe
T["buildings"] = [b for b in T["buildings"] if not any(LARGO[0] < x < LARGO[2] and LARGO[1] < y < LARGO[3] for x, y in (*b["ring"], b["center"]))]
for b in T["buildings"]:
    q = limpa(b["ring"]); cx, cy = b["center"]; hero = abs(cx) < HX and HY0 < cy < HY1
    d, _, _ = sdf(q, True); q = [tuple(leva(p, S + .05)) if k < S + .05 else p for p, k in zip(q, d)]; q = limpa(q)
    if len(q) < 3 or area(q) < 16 or area(q) < .35 * b["area"]: continue
    m = next((k for k, c in MARCOS.items() if dentro(c, q) and b["area"] > 500 and k == "Minimercado Extra"), None)
    if m: LOTES.append(dict(q=q, fundo=False, hero=True, marco=m)); continue
    parcela(q, 0, hero)
for i, l in enumerate(LOTES):
    q = l["q"]; l["c"] = (sum(p[0] for p in q) / len(q), sum(p[1] for p in q) / len(q)); l["a"] = area(q); l["id"] = i; l["r"] = random.Random(i * 7919 + 5); l["bb"] = (min(p[0] for p in q), min(p[1] for p in q), max(p[0] for p in q), max(p[1] for p in q)); l["fr"] = faces_rua(q)
GR = {}
for l in LOTES:
    for gx in range(int(l["bb"][0] // 20), int(l["bb"][2] // 20) + 1):
        for gy in range(int(l["bb"][1] // 20), int(l["bb"][3] // 20) + 1): GR.setdefault((gx, gy), []).append(l)
def dono(p, ex=None):
    for l in GR.get((int(p[0] // 20), int(p[1] // 20)), ()):
        if l is not ex and l["bb"][0] <= p[0] <= l["bb"][2] and l["bb"][1] <= p[1] <= l["bb"][3] and dentro(p, l["q"]): return l
print(f"{time.time()-T0:.0f}s lotes", len(LOTES), "detalhados", sum(l["hero"] for l in LOTES))
# ---------------------------------------------------------------- catalogo -> lote mais proximo com testada
LOC = [p for p in T["places"] if p["category"] in ("comercio", "servico")]; usados = {}
for p in LOC:
    best = None
    for l in LOTES:
        if not l["hero"] or not l["fr"] or l["id"] in usados or l["a"] < 30: continue
        i, ln, d, n = max(l["fr"], key=lambda f: f[1]); a, b = l["q"][i], l["q"][(i + 1) % len(l["q"])]; m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); k = math.dist(m, p["at"]) + (0 if l.get("marco") != p["name"] else -200) + (200 if l.get("marco") and l["marco"] != p["name"] else 0)
        if best is None or k < best[0]: best = (k, l, m, n)
    if best and best[0] < 32: usados[best[1]["id"]] = p; best[1]["local"] = p; p["fachada"] = [best[2][0] + best[3][0] * .3, best[2][1] + best[3][1] * .3]; p["associacao"] = f"lote mais proximo, {max(0, best[0]):.0f} m; aproximada"
for l in LOTES:
    if "local" in l and l["local"]["name"] in lojas.TIPOS:
        l["explora"] = lojas.TIPOS[l["local"]["name"]]; l["sala"] = lojas.sala(l, dentro)
        if not l["sala"]: del l["sala"], l["explora"]
# ---------------------------------------------------------------- construcao
INST = []; RAMPAS = []; OBST = []; INTERIORES = []; CHAO_BAIXO = []; TREPA = []; VASOS = []
def inst(n, x, y, z, yaw=0, s=1., c=(1, 1, 1)): INST.append([n, round(x, 3), round(y, 3), round(z, 3), round(math.degrees(yaw), 2), round(s, 3), *[round(k, 3) for k in c]])
_AL = SAT["altura"]; _AD = np.array(_AL["dm"], float).reshape(_AL["n"], _AL["n"]) / 10
def altura_sat(q):
    """Mediana da altura estimada por satelite dentro do lote; None sem evidencia suficiente."""
    ij = lambda v: int(round((v + 690) / 2)); X, Y = [p[0] for p in q], [p[1] for p in q]
    v = [_AD[j, i] for j in range(max(0, ij(min(Y))), min(_AL["n"], ij(max(Y)) + 1)) for i in range(max(0, ij(min(X))), min(_AL["n"], ij(max(X)) + 1)) if _AD[j, i] > 0 and dentro((i * 2 - 690, j * 2 - 690), q)]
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
def fachada(l, W, H, pisos, tipo, est, det):
    """Composicao da frente. Retorna altura do terreo."""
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
                if i == esc: W.vao(u, .02, .95, 2.35, "SM_Portao_Lambril_095", ferro); continue
                w = lw if passo > 3.1 else 2.4; mod = (r.choice(["SM_Vitrine_Porta_300x280", "SM_Vitrine_300x280", "SM_Vitrine_Branca_300x280", "SM_PortaRolo_Meia_300x280"]) if aberto else "SM_PortaRolo_300x280") if w > 2.9 else ("SM_Vitrine_240x280" if aberto else "SM_PortaRolo_240x280")
                if i == n - 1 and aberto and w > 2.9: mod = est["entrada"]
                if tipo == "mercado": mod = est["entrada"] if i % 3 == 1 else "SM_Vitrine_300x280"
                W.vao(u, .02, w, 2.8, mod, est["rolo"] if "Rolo" in mod else (1, 1, 1))
                if det > 1 and not aberto and r.random() < .3: inst("SM_Toldo_300", *W.P(u, 2.9, .02), W.yaw, 1, forte)
            if "local" in l or r.random() < .55:
                u0, u1 = .25, L - .25; W.caixa(u0, u1, terreo - .62, terreo + .18, 0, .2, "Letreiro", forte); W.caixa(u0 - .02, u1 + .02, terreo + .18, terreo + .22, 0, .23, "Aluminio", (.2, .2, .2))
                if det > 1 and L > 4 and r.random() < .4: inst("SM_PlacaLateral", *W.P(r.choice((.3, L - .3)), terreo + .95, .03), W.yaw, 1, forte)
                if "local" in l and det > 1:
                    nome = l["local"]["name"].replace("Unidade KM18", "KM 18").replace("Legiao", "Legião"); claro = sum(forte) < 1.1; W.m.text(nome.upper() if r.random() < .5 else nome, (u1 - u0) * .86, .42, W.P(L / 2, terreo - .22, .2), W.yaw, "LuzLetreiro", (.95, .94, .9) if claro else (.04, .05, .07), .025)
    elif tipo == "galpao":
        n = max(1, round(L / 6)); passo = L / n
        for i in range(n):
            u = passo * (i + .5)
            if i % 2 == 0 and passo > 3.4: W.vao(u, .02, 3.0, 2.8, "SM_PortaRolo_300x280", est["rolo"])
            elif i == 1: W.vao(u, .02, .9, 2.15, "SM_Porta_Ferro_90x215", ferro)
            for k in range(max(1, int(passo / 2.4))):
                uu = passo * i + passo * (k + .5) / max(1, int(passo / 2.4))
                if H > 4.9: W.vao(uu, H - 1.75, 2.0, 1.2, "SM_Janela_Alum_200x120" if det else None)
            if det: W.caixa(passo * i, passo * i + .3, -.3, H, 0, .14, "Pintura", base, .3)
    else:
        z = .05; modos = L > 4.6; u = .9 if r.random() < .5 else L - .9
        if L > 2.2: W.vao(u, z, .9, 2.15, "SM_Porta_Madeira_90x215" if r.random() < .6 else "SM_Porta_Ferro_90x215", (1, 1, 1) if r.random() < .6 else ferro)
        u0, u1 = (1.7, L - .4) if u < L / 2 else (.4, L - 1.7); n = int((u1 - u0) / 2.6)
        for i in range(n): W.vao(u0 + (u1 - u0) * (i + .5) / n, 1.0, 1.5, 1.2, jan % "150x120")
    zp = terreo
    for k, hp in enumerate(pisos[1:]):                                # pavimentos superiores
        n = max(1, int((L - .4) / (2.9 if tipo != "predio" else 3.1))); passo = L / n; balc = est["balcao"] and tipo != "galpao" and L > 3.6
        for i in range(n):
            u = passo * (i + .5)
            if passo < 1.9: continue
            if balc and (i % 2 == 0 or tipo == "predio"): W.vao(u, zp + .14, 1.6, 2.15, "SM_PortaBalcao_160x215")
            else: W.vao(u, zp + 1.0, 2.0 if passo > 3.1 and r.random() < .4 else 1.5, 1.2, jan % ("150x120" if passo <= 3.1 else "150x120"))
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
    tipo = "mercado" if marco else "comercio" if loc or (l["fr"] and l["a"] > 32 and r.random() < pc) else "galpao" if l["a"] > 420 or (l["fundo"] and l["a"] > 260) else "predio" if l["a"] > 130 and r.random() < .13 else "casa"
    np_ = 1 if tipo in ("galpao", "mercado") else r.choice((4, 4, 5)) if tipo == "predio" else r.choices((1, 2, 3), (.34, .54, .12))[0]
    if l["a"] < 45: np_ = min(np_, 2) if l["fr"] else 1
    if l["fundo"] and tipo == "casa": np_ = min(np_, 2)
    hs = altura_sat(q); l["hs"] = hs
    if hs and tipo not in ("galpao", "mercado"):                         # numero de pavimentos pela altura estimada
        np_ = max(1, min(18, round((hs - (.9 if tipo == "comercio" else .3)) / 2.9)))
        if np_ > 3 and tipo == "casa": tipo = "predio"
        elif np_ < 3 and tipo == "predio": tipo = "casa"
    pisos = [min(9.5, max(4.2, hs - .8)) if hs else r.uniform(5.2, 6.6)] if tipo == "galpao" else [min(7., max(4.4, hs - .8))] if hs and tipo == "mercado" else [r.uniform(5.2, 6.6)] if tipo == "galpao" else [5.0] if tipo == "mercado" else [3.7 if tipo == "comercio" else 2.95] + [2.85] * (np_ - 1); H = sum(pisos); forte = r.choice(FORTE); ferro = r.choice(FERRO)
    est = dict(cor=r.choice(CORES), base=r.choice(BASE), forte=forte, ferro=ferro, friso=r.choice(CORES[:4]), balcao=r.random() < (.8 if tipo == "predio" else .36), muretado=r.random() < .4, vidro=r.random() < .35, jan=r.choice(["SM_Janela_Alum_%s"] * 3 + ["SM_Janela_Preta_%s", "SM_Janela_Veneziana_%s", "SM_Janela_Veneziana_%s", "SM_Janela_Grade_%s"]), entrada=r.choice(["SM_Vitrine_Porta_300x280", "SM_Vitrine_Branca_300x280"]), rolo=r.choice([hx("9AA0A3"), hx("C9CCCB"), forte, hx("6E7F86")]), telha=tuple(k * r.uniform(.8, 1.12) for k in (1, 1, 1)))
    if tipo == "mercado": est.update(cor=hx("F0EDE6"), forte=hx("B5282A"))
    if r.random() < .12 and tipo in ("comercio", "casa"): est["cor"] = r.choice(FORTE)
    if "sala" in l: est["forte"] = hx(lojas.COR[l["explora"]][0]); est["cor"] = hx("EFEBE1") if l["explora"] != "bar" else hx("C9A15A")
    fr = {f[0]: f for f in l["fr"]}; zs = [G(*((np.array(q[i]) + q[(i + 1) % len(q)]) / 2)) for i in fr] or [G(*l["c"])]; z0 = max(zs) + (.17 if l["fr"] else .1); zmin = min(G(*p) for p in q) - z0 - .6; 
    if "sala" in l:                                                  # piso da sala acima do terreno na faixa da entrada; o fundo e escavado no solo
        s_ = l["sala"]; a, b = np.array(q[s_["face"]]), np.array(q[(s_["face"] + 1) % len(q)]); t = (b - a) / np.hypot(*(b - a)); nf = np.array((t[1], -t[0])); z0 = max(G(*(a + t * u - nf * v)) for u in np.linspace(s_["u0"], s_["u1"], 9) for v in (-.6, 0, .9)) + .13; zmin = min(G(*p) for p in q) - z0 - .6; CHAO_BAIXO.append((a, t, nf, s_["u0"] + .1, s_["u1"] - .1, .9, s_["p"] + .2, z0 - .12))
    l["z0"] = z0; l["H"] = H; l["tipo"] = tipo; l["est"] = est; l["pisos"] = np_
    mat = r.choices(("Pintura", "Pastilha", "Azulejo"), (.86, .07, .07))[0] if tipo in ("comercio", "predio") else "Pintura"; lat = r.choices(("Pintura", "Reboco", "Tijolo"), (.55, .27, .18))[0] if tipo != "mercado" else "Pintura"
    ceram = tipo == "casa" and l["a"] / max(1, retangulo(q)[0]) > .84 and r.random() < .72; plat = 0 if ceram else r.uniform(.5, 1.0) if tipo != "galpao" else 1.1
    for i, (a, b) in enumerate(zip(q, q[1:] + q[:1])):
        if math.dist(a, b) < .12: continue
        W = Parede(m, a, b, z0); mid = W.P(W.l / 2, 0, .45); viz = dono(mid[:2], l) is not None
        if i in fr and not viz:
            l["_face"] = i; W.forte = est["forte"]; fachada(l, W, H, pisos, tipo, est, det); W.muro(zmin, H + plat, mat, est["cor"])
            if "sala" in l and l["sala"]["face"] == i:
                lojas.casca(m, l, W, Parede); d_ = lojas.mobilia(l, W, G); INTERIORES.append(d_); u = lojas.vaos(l["sala"])[lojas.porta(l["sala"])]; dg = z0 + .03 - (G(*W.P(u, 0, .5)[:2]) + .14); print("sala", d_["nome"], l["sala"], "degrau", round(dg, 2), len(d_["moveis"]), "moveis")
                k = 1
                while dg - .17 * k > .02: W.caixa(u - 1.7, u + 1.7, -1.0, .03 - .17 * k, 0, .34 * k + .3, "Concreto", dirt=.2); k += 1   # degraus ate a calcada
                for e in (-1, 1): x = W.P(u + e * 1.85, 0, .35); VASOS.append([round(x[0], 3), round(x[1], 3), round(G(*x[:2]) + .14, 3)]); OBST.append((*x[:2], .4))
            if det:
                if tipo != "mercado" and r.random() < .75: h = r.choice((.45, .9, 1.15)); W.caixa(0, W.l, zmin, h, 0, .025, r.choice(("Azulejo", "Pintura", "Pintura", "Granito")), est["base"], .45, furos=True)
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
    if ceram: l["topo"] = telhado(m, l, q, z0 + H, est, r, det); m.poly(q, z0 + H - .05, "Reboco"); return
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
        if gap > 4.5 and ps[0][1] > 2 and r.random() < .6:              # carro na garagem
            c = a2 + (b2 - a2) * ps[0][0] / W + -np.array(n) * 2.7; g = G(*c);
            if not dono(c): inst(r.choice(("SM_Carro_Hatch", "SM_Carro_Sedan", "SM_Carro_SUV")), *c, g + .15, math.atan2(-n[1], -n[0]), 1, r.choice(CARROS))
CARROS = [hx(h) for h in "F2F2F0 F2F2F0 1B1C1E 1B1C1E 9DA1A4 9DA1A4 5A5F63 7A1518 1D3557 C8C9C7 3A4B3F B9A98B".split()]
TILES = {}; HEROIS = []
for l in LOTES:
    d = max(abs(l["c"][0]) - HX, HY0 - l["c"][1], l["c"][1] - HY1, 0); det = 2 if l["hero"] and d <= 0 else 1 if d < 170 else 0
    if det == 2: m = Malha(); HEROIS.append((l, m))
    else: m = TILES.setdefault((int(l["c"][0] // 170), int(l["c"][1] // 170)), Malha())
    n0 = len(INST); predio(l, m, det)
    if det: frente(l, m)
    if det == 0:                                                    # ao longe, vidro direto no vao em vez de modulo
        for e in INST[n0:]:
            if "Janela" in e[0] or "Balcao" in e[0] or "Vitrine" in e[0]:
                w, h = [int(k) / 100 for k in e[0].rsplit("_", 1)[1].split("x")]; y = math.radians(e[4]); W = Parede(m, (e[1] - math.cos(y) * w / 2, e[2] - math.sin(y) * w / 2), (e[1] + math.cos(y) * w / 2, e[2] + math.sin(y) * w / 2), e[3]); W.q(0, w, 0, h, "Vidro", (1, 1, 1), 0., -.08)
        INST[n0:] = [e for e in INST[n0:] if "Janela" not in e[0] and "Balcao" not in e[0] and "Vitrine" not in e[0] and "Guarda" not in e[0] and "Basc" not in e[0]]
print(f"{time.time()-T0:.0f}s edificios ok, instancias", len(INST))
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
MK = Malha(); AM, BRc = hx("D9A520"), hx("E6E4DC"); Zr = lambda x, y, d=.012: G(x, y) + d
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
    if s[6] == "service" or max(abs(s[0]), abs(s[2])) > 320 or max(abs(s[1]), abs(s[3])) > 330: continue
    L = math.dist(s[:2], s[2:4]); t = ((s[2] - s[0]) / L, (s[3] - s[1]) / L); n = (-t[1], t[0]); u = 0
    while u < L - .3:
        e = min(L, u + 2); pts = [(s[0] + t[0] * k, s[1] + t[1] * k) for k in (u, e)]; sec = sdf(pts, True)[2]
        if sec.min() > 4.9:
            if s[7]: int(u / 2) % 3 == 0 and fita(*pts, .1, "Faixa", BRc)  # mao unica: divisao branca entre faixas
            elif s[6] == "secondary": [fita((pts[0][0] + n[0] * o, pts[0][1] + n[1] * o), (pts[1][0] + n[0] * o, pts[1][1] + n[1] * o), .12, "Faixa", AM) for o in (-.12, .12)]; int(u / 2) % 3 == 0 and [fita((pts[0][0] + n[0] * o, pts[0][1] + n[1] * o), (pts[1][0] + n[0] * o, pts[1][1] + n[1] * o), .1, "Faixa", BRc) for o in (-3.2, 3.2)]
            elif int(u / 2) % 3 == 0: fita(*pts, .12, "Faixa", AM)
        u += 2
# lombadas e faixas de pedestres cadastradas no OpenStreetMap; malha amarela observada no cruzamento Minhoto x Bilac
def na_via(p):
    k = int(sdf([p], True)[1][0]); s = SEG[k]; t = DIR[k]; u = np.clip((p[0] - s[0]) * t[0] + (p[1] - s[1]) * t[1], 0, LEN[k]); return np.array([s[0] + t[0] * u, s[1] + t[1] * u]), t, np.array([-t[1], t[0]]), s
heroi = lambda p, k=0: abs(p[0]) < HX - k and HY0 + k < p[1] < HY1 - k
nl = nf = 0
for p in SAT["nos"]["lombadas"]:
    if not heroi(p, 4) or D(*p) > 0: continue
    c, t, n, s = na_via(p); w = s[4] - .25; nl += 1; perfil = [(-.75, .006), (-.5, .05), (-.25, .075), (0, .082), (.25, .075), (.5, .05), (.75, .006)]; m = 12
    for j in range(m):
        a, b = -w + 2 * w * j / m, -w + 2 * w * (j + 1) / m
        for (u0, z0), (u1, z1) in zip(perfil, perfil[1:]): q = [c + t * u0 + n * a, c + t * u1 + n * a, c + t * u1 + n * b, c + t * u0 + n * b]; MK.face([(*v, G(*v) + z) for v, z in zip(q, (z0, z1, z1, z0))], "Faixa" if j % 2 else "Asfalto", AM if j % 2 else (1, 1, 1))
for p in SAT["nos"]["faixas"]:
    if not heroi(p, 4) or D(*p) > 0 or any(math.dist(p, c[0]) < 15 for c in CRUZ): continue
    c, t, n, s = na_via(p); k = -s[4] + .55; nf += 1
    while k < s[4] - .4: fita(c + n * k - t * 1.5, c + n * k + t * 1.5, .4, "Faixa", BRc); k += .82
    for e in (1, -1): RAMPAS.append((*leva(c + n * e * s[4], .1), 1.5)); OBST.append((*(c + n * e * s[4]), 3.2))
for p, a, b in CRUZ:
    if math.dist(p, (-27, 31)) > 8: continue
    t = np.array([a[2] - a[0], a[3] - a[1]]) / math.dist(a[:2], a[2:4]); n = np.array([-t[1], t[0]]); h = 4.2; P0 = np.array(p); pt2 = lambda u, v: P0 + t * u + n * v
    for u, v in (((-h, -h), (h, -h)), ((h, -h), (h, h)), ((h, h), (-h, h)), ((-h, h), (-h, -h))): fita(pt2(*u), pt2(*v), .14, "Faixa", AM, .013)
    for k in np.arange(-2 * h + 1.4, 2 * h - .1, 1.4): lo, hi = max(-h, k - h), min(h, k + h); fita(pt2(lo, k - lo), pt2(hi, k - hi), .1, "Faixa", AM, .014); fita(pt2(lo, lo - k), pt2(hi, hi - k), .1, "Faixa", AM, .015)
print("lombadas", nl, "faixas isoladas", nf)
# remendos de asfalto e pocos de visita
for s in SEG:
    if s[6] == "service" or max(abs(s[0]), abs(s[2])) > 230 or max(abs(s[1]), abs(s[3])) > 260: continue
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
    for x, y, r in RAMPAS: k = np.hypot(P[:, 0] - x, P[:, 1] - y); f = np.maximum(f, np.clip((r + .5 - k) / .5, 0, 1))
    return .15 - .125 * f * np.clip(1.25 - d / 1.3, 0, 1)
def solo(nome, x0, y0, x1, y1, h, furo=None):
    nx, ny = int(round((x1 - x0) / h)) + 1, int(round((y1 - y0) / h)) + 1; X, Y = np.meshgrid(x0 + np.arange(nx) * h, y0 + np.arange(ny) * h); P = np.stack([X.ravel(), Y.ravel()], 1); d = sdf(P); m = Malha(); NIV = [-.38, 0, .16, S]; MT = ["Asfalto", "Concreto", "Guia", "Calcada", "Quintal"]; col = np.zeros((5, 3)); g = grade(P[:, 0], P[:, 1])
    tris = {k: [] for k in range(5)}; guia = []; cont = []; idx = np.arange(nx * ny).reshape(ny, nx); a, b, c, e = idx[:-1, :-1].ravel(), idx[:-1, 1:].ravel(), idx[1:, 1:].ravel(), idx[1:, :-1].ravel()
    if furo: cx, cy = P[a, 0] + h / 2, P[a, 1] + h / 2; k = ~((cx > furo[0]) & (cx < furo[2]) & (cy > furo[1]) & (cy < furo[3])); a, b, c, e = a[k], b[k], c[k], e[k]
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
        n = len(Q); i0 = len(m.v); m.v.extend(map(tuple, np.column_stack([Q, z]))); m.f.extend((i0 + i, i0 + i + 1, i0 + i + 2) for i in range(0, n, 3)); sl = m.slot(MT[k]); m.m.extend([sl] * (n // 3) if k < 4 else np.where(dd.reshape(-1, 3).mean(1) < S + 14, m.slot("Concreto"), sl).tolist()); m.sm.extend([True] * (n // 3)); m.uv.extend(map(tuple, Q)); m.c.extend([(1, 1, 1, 1)] * n)
    if guia:
        E = np.array(guia).reshape(-1, 2); za = grade(E[:, 0], E[:, 1]); zb = za + rampa(E, np.zeros(len(E)))
        for i in range(0, len(E), 2): p, q = E[i], E[i + 1]; m.face([(*q, za[i + 1] - .02), (*p, za[i] - .02), (*p, zb[i]), (*q, zb[i + 1])], "Guia", dirt=.3)
    print(f"{time.time()-T0:.0f}s solo", nome, len(m.f)); return m, cont
def solo_guardado(*a):
    """O chao depende so de ruas, relevo, rampas e pisos de loja; reaproveita o resultado quando nada disso (nem este codigo) mudou."""
    fonte = open(__file__, encoding="utf-8").read(); chave = hashlib.sha1(repr((a, SEG, Hh.tolist(), RAMPAS, CHAO_BAIXO, fonte[fonte.index("def grade("):fonte.index("def area(")], fonte[fonte.index("def rampa("):fonte.index("def solo_guardado(")])).encode()).hexdigest()[:16]; arq = os.path.join(ROOT, "../../.cache", f"solo-{a[0]}.pkl")
    if os.path.exists(arq):
        k, r = pickle.load(open(arq, "rb"))
        if k == chave: print("solo", a[0], "reaproveitado"); return r
    r = solo(*a); os.makedirs(os.path.dirname(arq), exist_ok=True); pickle.dump((chave, r), open(arq, "wb"), 4); return r
SOLO, CONT = solo_guardado("trecho", -HX, HY0, HX, HY1, 1.0); ENT, _ = solo_guardado("entorno", -HX - 480, HY0 - 480, HX + 480, HY1 + 480, 5.0, (-HX, HY0, HX, HY1))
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
QUADRAS = [amostra(c, .5) for c in cadeia_seg(CONT)]; print("contornos", [len(q) // 2 for q in QUADRAS])
# ---------------------------------------------------------------- terrenos sem construcao: muro cego na divisa
VAZIO = Malha(); VERDE = []
livre = lambda p, r: all((p[0] - o[0]) ** 2 + (p[1] - o[1]) ** 2 > (r + o[2]) ** 2 for o in OBST)
for Q in QUADRAS:
    run = []
    for p, t in Q + [((9e3, 9e3), (1, 0))]:
        g = grad(*p) if abs(p[0]) < 1e3 else (0, 0); ocup = abs(p[0]) > HX - 1 or not HY0 + 1 < p[1] < HY1 - 1 or any(dono((p[0] + g[0] * k, p[1] + g[1] * k)) for k in (.4, 1.5, 3, 5, 7, 9.5, 12, 14.5))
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
CAB = Malha(); PONTO = next(p for p in T["places"] if p["category"] == "onibus" and abs(p["at"][0]) < 150); pt = leva(PONTO["at"], 1.35); g = grad(*pt); y = math.atan2(-g[1], -g[0]) + math.pi / 2; ab = next((q["abrigo"] for q in SAT["nos"]["pontos"] if math.dist(q["p"], PONTO["at"]) < 12), None); ab == "yes" and inst("SM_AbrigoOnibus", *pt, G(*pt) + .15, y); OBST.append((*pt, 4.5)); e = leva(pt + np.array([-g[1], g[0]]) * (3.4 if ab == "yes" else 0), .45); inst("SM_Placa_Onibus", *e, G(*e) + .15, y); PONTO["fachada"] = [float(pt[0]), float(pt[1])]
POSTES = {}; ARV = []; na_garagem = lambda p, r: any(math.dist(p, x[:2]) < r + x[2] for x in RAMPAS)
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
        if abs(p[0]) > HX - 2 or not HY0 + 2 < p[1] < HY1 - 2: continue
        d, k, sec = sdf([p], True); s = SEG[int(k[0])]; n = (-(s[3] - s[1]), s[2] - s[0]); lado = (p[0] - s[0]) * n[0] + (p[1] - s[1]) * n[1] > 0; x = leva(p, .5)
        if s[6] != "service" and lado == (s[5] in ("Avenida Olavo Bilac", "Rua Gasparino Lunardi")) and sec[0] > 6 and i - ult > 62 and livre(x, .4) and not na_garagem(x, .5):
            ult = i; y = math.atan2(-grad(*x)[1], -grad(*x)[0]); inst("SM_Poste_Concreto", *x, G(*x) + .15, y); R.random() < .3 and inst("SM_Transformador", *x, G(*x) + .15, y + math.pi / 2); OBST.append((*x, 1.0)); u = (p[0] - s[0]) * (s[2] - s[0]) + (p[1] - s[1]) * (s[3] - s[1]); POSTES.setdefault((s[5], lado), []).append((x, y))
for (nome, lado), ps in POSTES.items():
    ks = np.array([p[0] for p in ps]); ax = np.argmax(ks.max(0) - ks.min(0)); ps.sort(key=lambda p: p[0][ax])
    for (a, ya), (b, yb) in zip(ps, ps[1:]):
        if math.dist(a, b) > 60: continue
        da, db = np.array([math.cos(ya), math.sin(ya)]), np.array([math.cos(yb), math.sin(yb)])
        def cabo(oa, z, fl, r, dz=0.): P = [(*(a + da * oa + (b + db * oa - a - da * oa) * f), G(*a) * (1 - f) + G(*b) * f + .15 + z + dz * f - 4 * fl * f * (1 - f)) for f in np.linspace(0, 1, 13)]; CAB.tube(P, r, "Plastico", (.012, .012, .013), 5, False)
        for o in (-.95, -.35, .95): cabo(o, 10.18, .55, .007)
        for z in (7.12, 7.38, 7.62, 7.88): cabo(.22, z, .5, .008)
        for j in range(7): cabo(.12 + .025 * math.sin(j * 2.1), 5.75 + .07 * math.cos(j * 1.7), R.uniform(.55, 1.05), R.choice((.009, .012, .017, .024)), R.uniform(-.1, .1))
    for x, y in ps:                                                   # ramais ate as fachadas
        for l in LOTES:
            if l["hero"] and l["fr"] and 6 < math.dist(l["c"], x) < 24 and R.random() < .45:
                i = l["fr"][0][0]; a, b = l["q"][i], l["q"][(i + 1) % len(l["q"])]; f = R.uniform(.2, .8); e = (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, l["z0"] + min(l["H"], 6) - .2); s = (*x, G(*x) + 7.4); CAB.tube([(s[0] + (e[0] - s[0]) * k, s[1] + (e[1] - s[1]) * k, s[2] + (e[2] - s[2]) * k - 1.6 * k * (1 - k)) for k in np.linspace(0, 1, 9)], .008, "Plastico", (.012, .012, .013), 5, False)
for Q in QUADRAS:
    for i in range(0, len(Q), 2):
        p, t = Q[i]
        if abs(p[0]) > HX - 3 or not HY0 + 3 < p[1] < HY1 - 3: continue
        x = leva(p, .5); g = grad(*x); y = math.atan2(-g[1], -g[0]) + math.pi / 2; z = G(*x) + .15; k = R.random()
        if not livre(x, .7) or na_garagem(x, .3): continue
        o = "SM_Lixeira" if k < .010 else "SM_SacosLixo" if k < .035 else "SM_Hidrante" if k < .038 else "SM_Vaso" if k < .040 else "SM_Banco" if k < .043 else "SM_Floreira" if k < .052 else None
        if k > .985: b = leva(p, 0); inst("SM_BocaDeLobo", *b, G(*b), y); OBST.append((*b, 1.2)); continue
        if o: inst(o, *x, z, y + (math.pi if o == "SM_Banco" else 0)); OBST.append((*x, .8))
    u = R.uniform(2, 8)                                               # veiculos estacionados, mao direita
    for i, (p, t) in enumerate(Q):
        if i * .5 < u: continue
        x = leva(p, -1.15); d, k, sec = sdf([x], True); s = SEG[int(k[0])]; g = grad(*x)
        if abs(p[0]) > HX - 4 or not HY0 + 4 < p[1] < HY1 - 4 or s[6] == "service" or sec[0] < 8 or na_garagem(leva(p, .1), 2.2) or math.dist(x, pt) < 14 or abs(d[0] + 1.15) > .2: u = i * .5 + 1; continue
        ang = math.atan2(-g[0], g[1]); nz = (G(*(x + np.array([math.cos(ang), math.sin(ang)]) * 1.2)) - G(*(x - np.array([math.cos(ang), math.sin(ang)]) * 1.2))) / 2.4
        if R.random() < .12: [inst("SM_Moto", *(x + np.array([-g[1], g[0]]) * j * .95), G(*x) + .005, ang + 1.2, 1, R.choice(CARROS)) for j in range(R.choice((1, 2, 3)))]; u = i * .5 + 5; continue
        inst(R.choices(("SM_Carro_Hatch", "SM_Carro_Sedan", "SM_Carro_SUV", "SM_Carro_Furgao"), (.45, .25, .22, .08))[0], *x, G(*x) + .005, ang, 1, R.choice(CARROS)); INST[-1].append(round(math.degrees(math.atan(nz)), 2)); u = i * .5 + R.choice((5.6, 5.9, 6.4, 8, 12, 18, 26))
nv = 0
for l in LOTES:                                                       # recuo comercial fundo vira estacionamento de frente
    if not (l["hero"] and "local" in l and l["tipo"] in ("comercio", "mercado")): continue
    for i, ln, d, n in l["fr"]:
        if not 7.2 < d < 17 or ln < 6: continue
        a, b = l["q"][i], l["q"][(i + 1) % len(l["q"])]; W = Parede(None, a, b, 0); s_ = l.get("sala"); ud = lojas.vaos(s_)[lojas.porta(s_)] if s_ and s_["face"] == i else -99; fundo = min(6.2, d - S - .1); rv = random.Random(l["id"]); k = .4
        while k + 2.4 < ln:
            c = W.P(k + 1.2, 0, 1.5 + (fundo - 1.5) / 2); ok = abs(k + 1.2 - ud) > 2.4 and not dono(c[:2]) and D(*W.P(k + 1.2, 0, fundo)[:2]) > S - .2 and livre(c[:2], 1.0)
            if ok:
                for e in (0, 2.4): fita(W.P(k + e, 0, 1.6)[:2], W.P(k + e, 0, fundo)[:2], .1, "Faixa", BRc, .165)
                if rv.random() < .5 and fundo > 5.4: x = W.P(k + 1.2, 0, 3.75); inst(rv.choice(("SM_Carro_Hatch", "SM_Carro_Sedan", "SM_Carro_SUV")), *x[:2], G(*x[:2]) + .15, W.yaw + rv.choice((1, -1)) * math.pi / 2, 1, rv.choice(CARROS)); nv += 1
            k += 2.4
print("vagas ocupadas em recuo", nv)
for l in LOTES:                                                       # cavalete na porta de comercio identificado
    if l["hero"] and "local" in l and l["id"] % 3 != 1:
        i, ln, d, n = max(l["fr"], key=lambda f: f[1]); a, b = np.array(l["q"][i]), np.array(l["q"][(i + 1) % len(l["q"])]); x = a + (b - a) * .82 + np.array(n) * .7
        if D(*x) > .9 and livre(x, .5) and not dono(x): inst("SM_Cavalete", *x, G(*x) + .15, math.atan2(-n[0], n[1]) + math.pi + .15); OBST.append((*x, .5))
for l in LOTES:                                                       # mesas de bar no recuo
    if l["hero"] and "local" in l and any(k in l["local"]["name"].lower() for k in ("beer", "pub", "cerveja", "pastel", "sushi", "hamburg")):
        i, ln, d, n = max(l["fr"], key=lambda f: f[1]); a, b = l["q"][i], l["q"][(i + 1) % len(l["q"])]
        for f in np.arange(1.5, ln - 1, 2.4):
            x = np.array(a) + (np.array(b) - a) * f / ln + np.array(n) * .5                 # encostada na fachada: sobra passagem na calcada
            R.random()
            if D(*x) > 1.0 and livre(x, .6): inst("SM_MesaBar", *x, G(*x) + .15, math.atan2(b[1] - a[1], b[0] - a[0]))
for _ in range(1500):                                                 # arbustos de quintal, ilustrativos
    p = (R.uniform(-HX - 330, HX + 330), R.uniform(HY0 - 330, HY1 + 330)); perto = abs(p[0]) < HX and HY0 < p[1] < HY1
    if R.random() < (.55 if perto else .8) and D(*p) > S + 1.6 and not any(dono((p[0] + a, p[1] + b)) for a in (-1.6, 0, 1.6) for b in (-1.6, 0, 1.6)) and all(math.dist(p, q[:2]) > 4.5 for q in ARV[-260:]): ARV.append((*p, "arbusto", 1.5))
print(f"{time.time()-T0:.0f}s instancias", len(INST), "arvores", len(ARV))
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
    P = [p for p in passos(t, 6.) if abs(p[0]) < 640 and abs(p[1]) < 690]
    if len(P) < 2: continue
    faixa3(VIA, P, -1.9, 1.9, -1.2, 0, "Terra", (.72, .70, .68)); [faixa3(VIA, P, s - .035, s + .035, .02, .2, "Galvanizado", (.55, .42, .34)) for s in (-.8, .8)]
    for a, b in zip(P, P[1:]):
        l = math.dist(a, b); y = math.atan2(b[1] - a[1], b[0] - a[0]); k = Malha(); k.box(-.12, -1.3, -.04, .12, 1.3, .06, "Concreto", (.8, .78, .74), skip="b"); [VIA.add(k, (a[0] + (b[0] - a[0]) * u / l, a[1] + (b[1] - a[1]) * u / l, zt(*a) * (1 - u / l) + zt(*b) * u / l), y) for u in np.arange(.3, l, .75)]
    VIA.tube([(*p, zt(*p) + 5.6) for p in P], .009, "Plastico", (.02, .02, .02), 5, False)
def poste_via(x, y): z = zt(x, y); VIA.cyl(x, y, z - 1, z + 7.2, .11, "Galvanizado", (.6, .6, .6), 8); VIA.box(x - .05, y - 5.5, z + 6.4, x + .05, y + 5.5, z + 6.55, "Galvanizado", (.6, .6, .6))
_eixo = passos(sorted([p for t in _tr for p in t if -640 < p[0] < 640 and 440 < p[1] < 600], key=lambda p: p[0])[::3], 48.); [poste_via(p[0], p[1] + 5.6) for p in _eixo if not -362 < p[0] < -110]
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
for a, b in zip(Rg, Rg[1:] + Rg[:1]):                                 # saguao elevado sobre as plataformas
    W = Parede(EST, a, b, 0); sul = max(a[1], b[1]) < 484; zb_ = min(G(*a), G(*b)) - .5 if sul else z1
    n = max(1, int(W.l / 3.2)); p_ = W.l / n
    for i in range(n):
        u = p_ * (i + .5)
        if W.l > 3: W.v.append((u - p_ * .38, u + p_ * .38, z1 + 1.1, z2 - 1.2)); W.q(u - p_ * .38, u + p_ * .38, z1 + 1.1, z2 - 1.2, "Vidro", (1, 1, 1), 0., -.3)
        if sul and W.l > 12 and i % 2: W.v.append((u - 1.1, u + 1.1, zb_ + 3.2, z1 - .8)); W.q(u - 1.1, u + 1.1, zb_ + 3.2, z1 - .8, "Vidro", (1, 1, 1), 0., -.3)
    if sul and abs(b[1] - a[1]) < 6 and W.l > 15: zg = G(*W.P(W.l / 2, 0)[:2]) + .1; W.v.append((W.l / 2 - 4, W.l / 2 + 4, zg, zg + 3.0)); W.q(W.l / 2 - 4, W.l / 2 + 4, zg, zg + 3.0, "Escuro", (1, 1, 1), 0., -1.4); W.caixa(W.l / 2 - 5.2, W.l / 2 + 5.2, zg + 3.2, zg + 3.5, 0, 3.2, "Concreto", CONCR, .2); W.caixa(W.l / 2 - 5., W.l / 2 + 5., zg + 3.62, zg + 4.5, 0, .16, "Letreiro", hx("7C8388")); EST.text("Estação Comandante Sampaio", 9., .5, W.P(W.l / 2, zg + 4.06, .16), W.yaw, "LuzLetreiro", (.96, .96, .94), .02); [W.caixa(W.l / 2 + k - .06, W.l / 2 + k + .06, zg, zg + 1.1, -.9, -.2, "Galvanizado") for k in (-3, -2, -1, 0, 1, 2, 3)]; ACESSO = W.P(W.l / 2, 0, 4.5)
    W.muro(zb_, z2, "Concreto", CONCR, .5, .3); W.caixa(-.1, W.l + .1, z2, z2 + .5, -.3, .25, "Concreto", CONCR, .3); W.caixa(0, W.l, z1 - .1, z1 + .25, 0, .12, "Concreto", CONCR, .3)
for x in np.arange(LARGO[0], LARGO[2] - .1, 3.):                      # piso do largo, acompanhando o terreno
    for y in np.arange(LARGO[1], LARGO[3] - .1, 3.):
        q = [(x, y), (x + 3, y), (x + 3, y + 3), (x, y + 3)]
        if not dentro((x + 1.5, y + 1.5), Rg): EST.face([(*p, G(*p) + .26) for p in q], "Calcada", (1, 1, 1))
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
# ---------------------------------------------------------------- saida
cols = {n: bpy.data.collections.new(n) for n in ("Lotes", "Entorno", "Vias", "Horizonte")}; [bpy.context.scene.collection.children.link(c) for c in cols.values()]; obs = {k: [] for k in cols}; tri = 0
for l, m in HEROIS:
    if not m.f: continue
    o = m.objeto(f"SM_Lote_{l['id']:04d}", cols["Lotes"], False); o["tipo"] = l["tipo"]; o["local"] = l.get("local", {}).get("name", ""); obs["Lotes"].append(o)
for (a, b), m in TILES.items(): obs["Entorno"].append(m.objeto(f"SM_Entorno_{a+9}_{b+9}", cols["Entorno"], False))
for n, m in (("SM_Solo_Trecho", SOLO), ("SM_Solo_Entorno", ENT), ("SM_Sinalizacao", MK), ("SM_Fiacao", CAB), ("SM_MurosDivisa", VAZIO), ("SM_Ferrovia", VIA), ("SM_Estacao", EST)): obs["Vias"].append(m.objeto(n, cols["Vias"], n.startswith("SM_Solo")))
for i, m in enumerate(GEN): obs["Horizonte"].append(m.objeto(f"SM_Casa_Horizonte_{i}", cols["Horizonte"], False))
for i, m in enumerate(TOR): obs["Horizonte"].append(m.objeto(f"SM_Torre_Horizonte_{i}", cols["Horizonte"], False))
for v in glob.glob(ROOT + "/glb/*.glb"): "kit" in v or os.remove(v)
LJ = {f"SM_Lote_{l['id']:04d}" for l, _ in HEROIS if l.get("explora")}; exporta([o for o in obs["Lotes"] if o.name in LJ], f"{ROOT}/glb/lotes_lojas.glb"); obs["Lotes"] = [o for o in obs["Lotes"] if o.name not in LJ]
for k, o in obs.items():                                              # partes de ate 60 malhas para importar com pouca memoria
    for i in range(0, len(o), 60 if k == "Lotes" else 12): exporta(o[i:i + (60 if k == "Lotes" else 12)], f"{ROOT}/glb/{k.lower()}_{i // (60 if k == 'Lotes' else 12):02d}.glb")
for i, o in enumerate(obs["Horizonte"]): o.location = (i * 30, -900, 0)
TRILHO = [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for t in FER["trilhos"] for a, b in zip(t, t[1:]) for n in [max(1, int(math.dist(a, b) // 10))] for i in range(n + 1)]; TRILHO = [p for p in TRILHO if abs(p[0]) < 700]
CASAS = []                                                           # semeadura do horizonte
for gx in range(-1500, 1501, 13):
    for gy in range(-1500, 1501, 17):
        if gx % 91 < 13 or gy % 119 < 17: continue
        x, y = gx + R.uniform(-1, 1), gy + R.uniform(-2, 2); rr = math.hypot(x, y)
        if rr > 1500 or R.random() < .12 or (rr > 900 and R.random() < .3): continue
        if abs(x) < 640 and abs(y) < 660 and (D(x, y) < S + 7 or any(dono((x + a, y + b)) for a in (-7, 0, 7) for b in (-8, 0, 8))): continue
        if LARGO[0] - 10 < x < LARGO[2] + 10 and LARGO[1] - 12 < y < LARGO[3] + 10 or any(dentro((x + a, y + b), Rg) for a in (-7, 0, 7) for b in (-8, 0, 8)) or any(math.hypot(x - p[0], y - p[1]) < 13 for p in TRILHO): continue
        CASAS.append([round(x, 1), round(y, 1), R.randrange(10), R.choice((0, 180, 90))])
FACH = {p["id"]: p for p in T["places"] if "fachada" in p}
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
json.dump(dict(unidade="m, X leste, Y norte", instancias=INST, arvores=[[round(a[0], 2), round(a[1], 2), round(G(*a[:2]) + (.13 if a[2] == "rua" else .1), 2), a[2], a[3]] for a in ARV], casas=CASAS, locais=marcos, interiores=INTERIORES, trepadeiras=TREPA, vasos=VASOS, postes=[[round(float(x[0]), 2), round(float(x[1]), 2), round(G(*x), 2), round(math.degrees(y), 1)] for ps in POSTES.values() for x, y in ps], relevo=dict(x0=-700, passo=10, z=np.round(Hh, 2).tolist()), lotes=[dict(id=l["id"], tipo=l["tipo"], pisos=l["pisos"], area=round(l["a"]), altura_satelite=round(l["hs"], 1) if l.get("hs") else None, local=l.get("local", {}).get("name")) for l, _ in HEROIS]), open(ROOT + "/layout.json", "w", encoding="utf-8"), ensure_ascii=False)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(ROOT + "/KM18_Trecho.blend"), compress=True)
print(f"{time.time()-T0:.0f}s FIM lotes", len(HEROIS), "tris", sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for v in obs.values() for o in v), "inst", len(INST), "arv", len(ARV), "casas", len(CASAS), "cruz", len(CRUZ), "locais associados", len(usados))
