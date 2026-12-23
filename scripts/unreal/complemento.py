"""Completa as pegadas que faltam no cadastro com telhados detectados pelo Google Open Buildings 2.5D (grade de 2 m em satelite.json).
Saida: art/unreal/complemento.json. Contorno aproximado (+-2 m), marcado com file="altura". Uso: python scripts/unreal/complemento.py"""
import json, math, os, sys, collections
import numpy as np
sys.stdout.reconfigure(encoding="utf-8")
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../art/unreal"); T = json.load(open(R + "/trecho.json", encoding="utf-8")); A = json.load(open(R + "/satelite.json", encoding="utf-8"))["altura"]; F = json.load(open(R + "/ferrovia.json", encoding="utf-8"))
nx, ny, x0, y0, q = A["nx"], A["ny"], A["x0"], A["y0"], A["passo"]; H = np.array(A["dm"], float).reshape(ny, nx) / 10; X = x0 + np.arange(nx) * q; Y = y0 + np.arange(ny) * q
def cobre(M, anel, folga):
    P = np.array(anel, float); i0, i1 = np.searchsorted(X, [P[:, 0].min() - folga, P[:, 0].max() + folga]); j0, j1 = np.searchsorted(Y, [P[:, 1].min() - folga, P[:, 1].max() + folga])
    if i0 >= i1 or j0 >= j1: return
    gx, gy = np.meshgrid(X[i0:i1], Y[j0:j1]); r = np.zeros(gx.shape, bool); d = np.full(gx.shape, 1e9)
    for a, b in zip(P, np.roll(P, -1, 0)):
        if a[1] != b[1]: r ^= ((a[1] > gy) != (b[1] > gy)) & (gx < (b[0] - a[0]) * (gy - a[1]) / (b[1] - a[1]) + a[0])
        v = b - a; t = np.clip(((gx - a[0]) * v[0] + (gy - a[1]) * v[1]) / max(v @ v, 1e-9), 0, 1); d = np.minimum(d, np.hypot(gx - a[0] - t * v[0], gy - a[1] - t * v[1]))
    M[j0:j1, i0:i1] |= r | (d < folga)
def linha(M, L, meia):
    for a, b in zip(L, L[1:]):
        i0, i1 = np.searchsorted(X, [min(a[0], b[0]) - meia, max(a[0], b[0]) + meia]); j0, j1 = np.searchsorted(Y, [min(a[1], b[1]) - meia, max(a[1], b[1]) + meia])
        if i0 >= i1 or j0 >= j1: continue
        gx, gy = np.meshgrid(X[i0:i1], Y[j0:j1]); v = np.subtract(b, a); t = np.clip(((gx - a[0]) * v[0] + (gy - a[1]) * v[1]) / max(v @ v, 1e-9), 0, 1); M[j0:j1, i0:i1] |= np.hypot(gx - a[0] - t * v[0], gy - a[1] - t * v[1]) < meia
P = np.zeros((ny, nx), bool); V = np.zeros((ny, nx), bool)
for b in T["buildings"]: cobre(P, b["ring"], 1.6)
for c in F["construcoes"]: cobre(P, c["anel"], 1.6)
cobre(V, F["predio"], 4.)
for s in T["streets"]:
    if s["kind"] != "service": linha(V, s["line"], 7.4 if s["kind"] in ("primary", "secondary") else 6.2)
for t in F["trilhos"]: linha(V, t, 5.)
tem = H > 2.2; print(f"telhado detectado {tem.sum()*4/1e4:.1f} ha; sem contorno {(tem & ~P & ~V).sum()*4/1e4:.1f} ha")
L = tem & ~P & ~V; viz = sum(np.roll(np.roll(L, a, 0), b, 1).astype(int) for a in (-1, 0, 1) for b in (-1, 0, 1)); L &= viz >= 5
N = np.zeros((ny, nx), int); k = 0; out = []
def simplifica(C, tol):
    if len(C) < 3: return C
    a, b = np.array(C[0], float), np.array(C[-1], float); v = b - a; l = np.hypot(*v) or 1; D = [abs(v[0] * (p[1] - a[1]) - v[1] * (p[0] - a[0])) / l if l > 1 else math.dist(p, a) for p in C]; i = int(np.argmax(D))
    return simplifica(C[:i + 1], tol)[:-1] + simplifica(C[i:], tol) if D[i] > tol else [C[0], C[-1]]
for j in range(1, ny - 1):
    for i in range(1, nx - 1):
        if not L[j, i] or N[j, i]: continue
        k += 1; F_ = collections.deque([(j, i)]); N[j, i] = k; cel = []
        while F_:
            a, b = F_.popleft(); cel.append((a, b))
            for c, d in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                if 0 < c < ny - 1 and 0 < d < nx - 1 and L[c, d] and not N[c, d] and abs(H[c, d] - H[a, b]) < 6: N[c, d] = k; F_.append((c, d))
        if len(cel) < 10: continue
        S = set(cel); prox = {}                                          # contorno externo, anti-horario
        for a, b in cel:
            for (da, db), u, w in (((-1, 0), (0, 0), (0, 1)), ((0, 1), (0, 1), (1, 1)), ((1, 0), (1, 1), (1, 0)), ((0, -1), (1, 0), (0, 0))):
                if (a + da, b + db) not in S: prox.setdefault((a + u[0], b + u[1]), []).append((a + w[0], b + w[1]))
        ini = min(prox); c = [ini]; p = prox[ini].pop()
        while p != ini and prox.get(p): c.append(p); p = prox[p].pop()
        c = [(float(x0 + b * q - q / 2), float(y0 + a * q - q / 2)) for a, b in c]; m = max(range(len(c)), key=lambda i: math.dist(c[0], c[i])); s = simplifica(c[:m + 1], 2.1)[:-1] + simplifica(c[m:] + [c[0]], 2.1)[:-1]
        ar = sum(u[0] * v[1] - v[0] * u[1] for u, v in zip(s, s[1:] + s[:1])) / 2
        if len(s) >= 3 and ar > 38: out.append(dict(id=f"altura-{round(sum(p[0] for p in s)/len(s))}_{round(sum(p[1] for p in s)/len(s))}", file="altura", source="Google Open Buildings 2.5D Temporal, 2023", ring=[[round(v, 2) for v in p] for p in s], center=[round(sum(p[0] for p in s) / len(s), 2), round(sum(p[1] for p in s) / len(s), 2)], area=round(ar, 1)))
json.dump(out, open(R + "/complemento.json", "w", encoding="utf-8"), separators=(",", ":")); print("contornos novos", len(out), f"{sum(o['area'] for o in out)/1e4:.1f} ha", "no nucleo antigo", sum(abs(o['center'][0]) < 165 and -150 < o['center'][1] < 185 for o in out)); print([o["center"] for o in out if -300 < o["center"][0] < -60 and 340 < o["center"][1] < 470])
