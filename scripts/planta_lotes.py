"""Transforma os tracos da planta (public/data/plan-lines.geojson) na divisao de lotes do jogo: art/unreal/planta-lotes.json.
Uso: python scripts/planta_lotes.py (numpy, opencv). Antes: blender ... scripts/unreal/lista_lotes.py com SEM_PLANTA=1, que grava os contornos de satelite usados para alinhar e separar construcao de quintal.
As linhas da planta sao abertas. A regiao entre elas e achada numa grade de 20 cm; regioes pequenas juntam-se a vizinha com que tem mais divisa sem muro. Data e autoria da folha nao confirmadas."""
import json, os, collections
import numpy as np, cv2
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); ler = lambda f: json.load(open(f"{R}/{f}", encoding="utf-8")); K = 5; X0, Y0, X1, Y1 = -1330, -370, 590, 860; W, H = (X1 - X0) * K, (Y1 - Y0) * K; O, E = np.array([-46.793872877353195, -23.530233920229968]), np.array([102110, 110753])
L = {f["properties"]["kind"]: [(np.array(l) - O) * E for l in f["geometry"]["coordinates"]] for f in ler("public/data/plan-lines.geojson")["features"]}
px = lambda p: np.round((np.asarray(p, float) - (X0, Y1)) * (K, -K) * 16).astype(np.int32); lotes = [l for l in ler(".cache/km18/lotes-antes.json") if l["bairro"]]
def tracos(ls, esp, desl=None):
    m = np.zeros((H, W), np.uint8); cv2.polylines(m, [px(l + (0 if desl is None else desl(l))) for l in ls], False, 255, esp, cv2.LINE_8, 4); return m
# alinhamento local: desloca a folha ate os contornos do satelite, por janela de 200 m, e suaviza
alvo = np.zeros((H, W), np.uint8); cv2.polylines(alvo, [px(l["q"]) for l in lotes], True, 255, 1, cv2.LINE_8, 4); dist = np.minimum(cv2.distanceTransform(255 - alvo, cv2.DIST_L2, 5) / K, 3)
P = np.concatenate([a + (b - a) * np.arange(max(1, int(np.hypot(*(b - a)) / 2)))[:, None] / max(1, int(np.hypot(*(b - a)) / 2)) for l in L["edificações"] for a, b in zip(l, l[1:])]); NX, NY = 10, 7; D = np.zeros((NY, NX, 2)); peso = np.zeros((NY, NX))
def custo(p, d): x = ((p[:, 0] + d[0] - X0) * K).astype(int).clip(0, W - 1); y = ((Y1 - p[:, 1] - d[1]) * K).astype(int).clip(0, H - 1); return float(dist[y, x].mean())
for j in range(NY):
    for i in range(NX):
        c = (X0 + 192 * (i + .5), Y0 + 176 * (j + .5)); p = P[(abs(P[:, 0] - c[0]) < 130) & (abs(P[:, 1] - c[1]) < 120)]
        if len(p) < 400: continue
        g = [(custo(p, (a, b)) + .012 * np.hypot(a, b), a, b) for a in np.arange(-5, 5.1, .5) for b in np.arange(-5, 5.1, .5)]; D[j, i] = min(g)[1:]; peso[j, i] = len(p)
s, w = cv2.GaussianBlur(D * peso[..., None], (3, 3), .8), cv2.GaussianBlur(peso, (3, 3), .8); D = s / np.maximum(w, 1)[..., None]
def desl(l): m = l.mean(0); u, v = np.clip((m[0] - X0) / 192 - .5, 0, NX - 1.001), np.clip((m[1] - Y0) / 176 - .5, 0, NY - 1.001); i, j = int(u), int(v); a, b = u - i, v - j; return (D[j, i] * (1 - a) + D[j, i + 1] * a) * (1 - b) + (D[j + 1, i] * (1 - a) + D[j + 1, i + 1] * a) * b
print("deslocamento medio (m)", D[peso > 0].mean(0).round(2), "maior", np.hypot(*D[peso > 0].T).max().round(2))
barra, muro = tracos(L["edificações"] + L["muros"], 2, desl), tracos(L["muros"], 5, desl); n, lab = cv2.connectedComponents(255 - barra, connectivity=4, ltype=cv2.CV_32S)
_, perto = cv2.distanceTransformWithLabels((barra > 0).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); tab = np.zeros(perto.max() + 1, np.int32); z = barra == 0; tab[perto[z]] = lab[z]; lab = tab[perto]; ar = np.bincount(lab.ravel(), minlength=n) / K ** 2
cheio = np.zeros((H, W), np.uint8); [cv2.fillPoly(cheio, [px(l["q"])], 1, cv2.LINE_8, 4) for l in lotes]; con = np.bincount(lab.ravel(), cheio.ravel(), n) / np.maximum(ar * K * K, 1)
bom = (ar < 1500) & (con > .5); bom[0] = False; print("regioes", n, "construidas", int(bom.sum()), "area", int(ar[bom].sum()), "de", int(cheio.sum() / K ** 2))
viz = collections.defaultdict(collections.Counter)
for a, b, m in ((lab[:, :-1], lab[:, 1:], muro[:, 1:]), (lab[:-1], lab[1:], muro[1:])):
    k = (a != b) & bom[a] & bom[b]; u = np.stack([np.minimum(a[k], b[k]), np.maximum(a[k], b[k])], 1); q, i = np.unique(u, axis=0, return_inverse=True); v = np.bincount(i.ravel(), np.where(m[k] > 0, .15, 1.))
    for (x, y), t in zip(q.tolist(), v): viz[x][y] += t; viz[y][x] += t
pai = list(range(n))
def raiz(x):
    while pai[x] != x: pai[x] = pai[pai[x]]; x = pai[x]
    return x
for lim in (6, 14, 30, 48):                                              # do menor para o maior: comodo e puxadinho entram na casa a que pertencem
    for x in sorted(np.nonzero(bom)[0].tolist(), key=lambda t: ar[t]):
        r = raiz(x)
        if ar[r] >= lim: continue
        c = collections.Counter()
        for y, t in viz[r].items():
            y = raiz(y)
            if y != r: c[y] += t / (1 + max(0, ar[y] + ar[r] - 260) / 60)
        if c and c.most_common(1)[0][1] > 4: y = c.most_common(1)[0][0]; pai[r] = y; ar[y] += ar[r]; viz[y].update(viz[r])
lab = np.array([raiz(x) if bom[x] else 0 for x in range(n)], np.int32)[lab]; S = []; ok = np.zeros((H, W), np.uint8)
ys, xs = np.nonzero(lab); o = np.argsort(lab[ys, xs], kind="stable"); ys, xs = ys[o], xs[o]; ids, ini = np.unique(lab[ys, xs], return_index=True); fim = np.append(ini[1:], len(ys))
for t, a, b in zip(ids.tolist(), ini, fim):
    y, x = ys[a:b], xs[a:b]; y0, x0 = y.min() - 2, x.min() - 2; m = np.zeros((y.max() - y0 + 3, x.max() - x0 + 3), np.uint8); m[y - y0, x - x0] = 1; m &= cv2.dilate(cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11))), np.ones((7, 7), np.uint8))   # tira pontas finas e devolve os cantos
    cs = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0]
    if not cs: continue
    c = max(cs, key=cv2.contourArea); A = cv2.contourArea(c) / K ** 2
    if A < 24: continue
    ret = cv2.minAreaRect(c); cheia = A / max(1, ret[1][0] * ret[1][1] / K ** 2)
    if min(ret[1]) / K < 2.4: continue
    if cheia > .90: q = cv2.boxPoints(ret)
    else:
        e = .5
        while len(q := cv2.approxPolyDP(c, e * K, True)[:, 0]) > 8 and e < 2.5: e += .2
    if len(q) < 3: continue
    q = np.asarray(q, float) + (x0 + .5, y0 + .5); q = np.stack([X0 + q[:, 0] / K, Y1 - q[:, 1] / K], 1); q = q if (q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1]).sum() > 0 else q[::-1]; S.append(q.round(2).tolist()); cv2.fillPoly(ok, [px(q)], 1, cv2.LINE_8, 4)
a = [abs(sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(l, l[1:] + l[:1]))) / 2 for l in S]; print("lotes da planta", len(S), "area mediana", round(float(np.median(a)), 1), "quadrilateros", sum(len(q) == 4 for q in S), "cobre", round(float((ok & cheio).sum() / cheio.sum()), 3), "da area construida")
json.dump(dict(fonte="km18.pdf, folha fornecida pelo usuario; data e autoria nao confirmadas", metodo="regioes entre os tracos de edificacao e muro; alinhamento local aos contornos de satelite; medidas estimadas", deslocamento=dict(passo=[192, 176], origem=[X0, Y0], metros=D.round(2).tolist()), lotes=S), open(f"{R}/art/unreal/planta-lotes.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
