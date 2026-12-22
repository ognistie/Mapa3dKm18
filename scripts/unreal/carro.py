"""Automoveis por superficie continua: curvas monotonas ao longo do comprimento, vidros e farois recortados na propria carroceria."""
import math, bisect
from malha import Malha
def pchip(P):
    """Interpolacao cubica monotona: suaviza sem criar ondulacao entre os pontos de controle."""
    X = [p[0] for p in P]; Y = [p[1] for p in P]; n = len(P); h = [b - a for a, b in zip(X, X[1:])]; d = [(b - a) / k for a, b, k in zip(Y, Y[1:], h)]
    m = [d[0]] + [0 if d[i - 1] * d[i] <= 0 else 3 * (h[i - 1] + h[i]) / ((2 * h[i] + h[i - 1]) / d[i - 1] + (h[i] + 2 * h[i - 1]) / d[i]) for i in range(1, n - 1)] + [d[-1]]
    def f(x):
        i = min(n - 2, max(0, bisect.bisect_right(X, x) - 1)); t = max(0, min(1, (x - X[i]) / h[i]))
        return (2 * t**3 - 3 * t * t + 1) * Y[i] + (t**3 - 2 * t * t + t) * h[i] * m[i] + (3 * t * t - 2 * t**3) * Y[i + 1] + (t**3 - t * t) * h[i] * m[i + 1]
    return f
def carro(L, W, base, cintura, topo, larg, vidro, colunas, eixo, rr, tomba=.17):
    """Curvas em (x 0..1, valor). vidro: (inicio e fim do para-brisa, inicio e fim do vidro traseiro ou None). colunas: divisoes laterais."""
    m = Malha(); w = W / 2; P = "PinturaAuto"; PR = ("Plastico", (.018, .018, .019)); fb, fc, ft, fl = map(pchip, (base, cintura, topo, larg)); rodas = [(e - .5) * L for e in eixo]; ra = rr + .05; c0, c1, t0, t1 = vidro
    lat0, lat1 = c0 + (c1 - c0) * .30, colunas[-1][1]
    fixos = {0, .006, .014, .028, .075, .925, .972, .986, .994, 1, c0, c1, lat0, *[k for c in colunas for k in c], *([t0, t1] if t0 else [])}
    xs = sorted(fixos | {i / 64 for i in range(65)} | {.5 + (r + ra * math.cos(a * math.pi / 18)) / L for r in rodas for a in range(19)}); k = [xs[0]]
    for x in xs[1:]:
        if x - k[-1] > .0022: k.append(x)
        elif x in fixos: k[-1] = x
    xs = [x for x in k if 0 <= x <= 1]
    def sec(x):
        X = (x - .5) * L; zb, zc, zt, a = fb(x), fc(x), ft(x), w * fl(x); zt = max(zt, zc + .012); g = zt - zc; alto = min(1, g / .42); yb = a * .945; yt = yb - tomba * alto - .035; curva = min(.035, g * .3); hh = zc - zb
        p = [(0, zb), (a * .80, zb), (a * .955, zb + .05), (a * .992, zb + hh * .30), (a, zb + hh * .56), (a * .988, zb + hh * .76), (a * .972, zc - .022), (yb, zc), (yb - (yb - yt) * .06, zc + g * .05), (yb - (yb - yt) * .84, zc + g * .82), (yt + .012, zt - curva * 1.35), (yt - .05, zt - curva * .55), (yt * .55, zt - curva * .12), (0, zt)]
        out = []
        for i, (y, z) in enumerate(p):
            for r in rodas:
                d = abs(X - r)
                if 0 < i < 7 and d < ra: z = max(z, min(zc - .03, rr + math.sqrt(ra * ra - d * d)))
            q = (y / w) ** 2; e0, e1 = max(0, 1 - x / .20), max(0, 1 - (1 - x) / .14); out.append((X + .17 * q * e0 ** 2 - .11 * q * e1 ** 2, y, z))   # frente e traseira arqueadas em planta
        return out
    S = [sec(x) for x in xs]; N = len(S[0]); FA, LA, V = "Farol", "Lanterna", "VidroAuto"; UM = (1, 1, 1)
    def mat(xa, xb, i):
        c = (xa + xb) / 2
        if i < 2: return PR
        if i == 8 and lat0 < c < lat1: return (V, UM) if any(a <= c <= b for a, b in colunas) else PR
        if i >= 10 and (c0 < c < c1 or (t0 and t0 < c < t1)): return V, UM
        if i in (5, 6) and .006 < c < .075: return FA, UM
        if i in ((4, 5) if t0 else (3, 4, 5)) and c > .972: return LA, UM
        if i == 2 and (c < .075 or c > .925): return PR
        return P, UM
    for xa, xb, A, B in zip(xs, xs[1:], S, S[1:]):
        for i in range(N - 1):
            q = [A[i], B[i], B[i + 1], A[i + 1]]; q = [p for j, p in enumerate(q) if math.dist(p, q[j - 1]) > 1e-4]
            if len(q) < 3: continue
            mt, c = mat(xa, xb, i); dn = [(x, -y, z) for x, y, z in q]; m.face(dn, mt, c, smooth=True); m.face(q[::-1], mt, c, smooth=True)
    for A, frente in ((S[0], True), (S[-1], False)):                     # para-choques curvos
        for i in range(1, N - 1):
            a, b = A[i], A[i + 1]; n = 8; arco = .17 if frente else -.11
            pt = lambda p, u: (p[0] - arco * (p[1] / w) ** 2 * (1 - u * u), p[1] * u, p[2]); mt, c = PR if i in (1, 2) or (frente and i in (4, 5)) else (P, UM)
            for j in range(n):
                u, v = -1 + 2 * j / n, -1 + 2 * (j + 1) / n; q = [pt(a, u), pt(a, v), pt(b, v), pt(b, u)]; q = [p for t, p in enumerate(q) if math.dist(p, q[t - 1]) > 1e-4]
                if len(q) > 2: m.face(q[::-1] if frente else q, mt, c, smooth=True)
    def em(x, i, s, f=0., d=.0):                                         # ponto sobre a lateral, entre as linhas i e i+1
        A = sec(x); a, b = A[i], A[i + 1]; return (a[0] + (b[0] - a[0]) * f, s * (a[1] + (b[1] - a[1]) * f + d), a[2] + (b[2] - a[2]) * f)
    for s in (1, -1):
        for r in rodas:                                                  # moldura do arco, caixa de roda e roda
            arc = [(r + ra * math.cos(a * math.pi / 18), rr + ra * math.sin(a * math.pi / 18)) for a in range(-1, 20)]
            m.tube([(X, s * (w * fl(X / L + .5) - .012), z) for X, z in arc], .016, *PR, 6, False)
            for (xa, za), (xb, zb_) in zip(arc, arc[1:]): q = [(xa, s * w * .5, za), (xb, s * w * .5, zb_), (xb, s * w * .965, zb_), (xa, s * w * .965, za)]; m.face(q, "Plastico", (.008,) * 3); m.face(q[::-1], "Plastico", (.008,) * 3)
            m.box(r - ra, s * w * .48, .14, r + ra, s * w * .5, rr + ra, "Plastico", (.008,) * 3); y0 = w * .955 * s
            def gira(prof, mt, c, n=32):
                for (r0, ya), (r1, yb) in zip(prof, prof[1:]):
                    for i in range(n):
                        a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; q = [(r + u * math.cos(t), y0 + s * y, rr + u * math.sin(t)) for u, y, t in ((r0, ya, a), (r0, ya, b), (r1, yb, b), (r1, yb, a))]; q = [p for j, p in enumerate(q) if math.dist(p, q[j - 1]) > 1e-5]; m.face(q[::-1] if s > 0 else q, mt, c, smooth=True)
            ar = rr * .66; gira([(rr * .85, -.20), (rr * .985, -.18), (rr, -.15), (rr, -.04), (rr * .975, -.012), (rr * .86, .004), (ar + .012, .0), (ar, -.012)], "Borracha", (.016,) * 3); gira([(ar, -.012), (ar * .965, -.004), (ar * .93, -.014), (ar * .90, -.12), (.0, -.13)], "Galvanizado", (.55,) * 3); gira([(rr * .42, -.105), (rr * .42, -.095), (.04, -.095)], "Galvanizado", (.32,) * 3, 24); gira([(.05, -.05), (.045, -.018), (0, -.012)], "Plastico", (.05,) * 3, 14)
            for i in range(10):                                          # raios duplos
                a = (i // 2) * 2 * math.pi / 5 + (.17 if i % 2 else -.17) + .3; ca, sa = math.cos(a), math.sin(a); F = lambda u, v, y: (r + u * ca - v * sa, y0 + s * y, rr + u * sa + v * ca); q = [F(.035, -.012, -.02), F(ar * .94, -.014, -.016), F(ar * .94, .014, -.016), F(.035, .012, -.02)]; m.face(q[::-1] if s > 0 else q, "Galvanizado", (.85,) * 3)
                for u, v in ((q[0], q[1]), (q[2], q[3])): d = [u, v, (v[0], v[1] - s * .05, v[2]), (u[0], u[1] - s * .05, u[2])]; m.face(d, "Galvanizado", (.5,) * 3); m.face(d[::-1], "Galvanizado", (.5,) * 3)
        cortes = [colunas[0][0] - .012, (colunas[0][1] + colunas[1][0]) / 2, min(colunas[1][1] + .006, eixo[1] - .02)]
        for c in cortes:                                                 # vaos das portas, 7 mm
            for i in range(2, 7):
                a, b = em(c, i, s, 0, .0015), em(c, i, s, 1, .0015); q = [(a[0] - .0035, *a[1:]), (a[0] + .0035, *a[1:]), (b[0] + .0035, *b[1:]), (b[0] - .0035, *b[1:])]; m.face(q if s < 0 else q[::-1], *PR)
        for c in cortes[1:]: p = em(c - .030, 5, s, .75); m.box(p[0] - .085, p[1] - s * .01, p[2] - .012, p[0] + .085, p[1] + s * .022, p[2] + .014, P, UM, .008)
        p = em(lat0 + .035, 7, s, .5); m.box(p[0] - .055, p[1], p[2] - .005, p[0] + .035, p[1] + s * .07, p[2] + .03, *PR, .008); m.box(p[0] - .07, p[1] + s * .055, p[2] + .0, p[0] + .045, p[1] + s * .215, p[2] + .135, P, UM, .032); m.box(p[0] + .042, p[1] + s * .075, p[2] + .02, p[0] + .049, p[1] + s * .20, p[2] + .115, "Aluminio", (.5,) * 3)
        m.tube([em(lat0 + (lat1 - lat0) * j / 16, 7, s, .5, .004) for j in range(17)], .006, *PR, 5, False)
        for a, b in ((eixo[0] * L + ra + .02, eixo[1] * L - ra - .02),): m.box(a - L / 2, s * w * .93, fb(.5) + .0, b - L / 2, s * w * .985, fb(.5) + .07, *PR, .012)
        X = -L / 2 + .035; m.cyl(X, s * w * .62, fb(0) + .04, fb(0) + .10, .035, "Farol", n=12)
    for xf, lado in ((-L / 2, -1), (L / 2, 1)): z = fb(.0 if lado < 0 else 1.) + (.10 if lado < 0 else .24); m.box(xf + (-.022 if lado < 0 else -.012), -.2, z, xf + (.02 if lado < 0 else .016), .2, z + .13, "Placa", (.82, .83, .83), .004)
    m.box(c0 * L - L / 2 - .02, -w * .62, ft(c0) - .03, c0 * L - L / 2 + .05, w * .62, ft(c0) + .008, *PR, .005)
    for y in (-.28, .22):
        A = [(c0 + (c1 - c0) * f) for f in (.04, .30)]; m.tube([((x - .5) * L, y + .30 * j, ft(x) + .014) for j, x in enumerate(A)], .007, *PR, 5)
    m.box((c1 + .06) * L - L / 2, -.012, ft(c1 + .06) - .005, (c1 + .06) * L - L / 2 + .09, .012, ft(c1 + .06) + .04, *PR, .008)
    return m
MODELOS = {
 "SM_Carro_Hatch": lambda: carro(3.95, 1.72, [(0, .25), (.05, .19), (.5, .18), (.94, .20), (1, .29)], [(0, .60), (.02, .66), (.08, .73), (.25, .86), (.5, .90), (.85, .96), (.97, .96), (1, .92)], [(0, .63), (.02, .72), (.08, .81), (.25, .96), (.29, 1.0), (.43, 1.41), (.55, 1.475), (.72, 1.46), (.86, 1.385), (.955, 1.05), (.985, .99), (1, .94)], [(0, .84), (.05, .93), (.16, .99), (.3, 1), (.75, 1), (.92, .965), (1, .90)], (.27, .43, .875, .95), [(.335, .555), (.575, .755), (.785, .855)], (.19, .81), .31),
 "SM_Carro_Sedan": lambda: carro(4.38, 1.74, [(0, .25), (.05, .19), (.5, .18), (.94, .21), (1, .31)], [(0, .60), (.02, .66), (.08, .73), (.25, .85), (.5, .89), (.8, .95), (.97, .95), (1, .90)], [(0, .63), (.02, .72), (.08, .80), (.24, .94), (.27, .97), (.40, 1.39), (.51, 1.46), (.64, 1.44), (.71, 1.375), (.835, 1.05), (.90, 1.03), (.975, 1.02), (1, .93)], [(0, .84), (.05, .93), (.16, .99), (.3, 1), (.75, 1), (.92, .96), (1, .88)], (.255, .40, .71, .82), [(.315, .505), (.522, .685), (.705, .765)], (.185, .80), .315),
 "SM_Carro_SUV": lambda: carro(4.28, 1.80, [(0, .33), (.05, .26), (.5, .24), (.94, .27), (1, .37)], [(0, .72), (.02, .79), (.08, .87), (.25, .99), (.5, 1.02), (.85, 1.08), (.97, 1.07), (1, 1.02)], [(0, .75), (.02, .87), (.07, .98), (.24, 1.09), (.27, 1.12), (.40, 1.56), (.52, 1.65), (.74, 1.635), (.885, 1.55), (.965, 1.18), (.985, 1.11), (1, 1.05)], [(0, .86), (.05, .945), (.16, .995), (.3, 1), (.75, 1), (.92, .97), (1, .91)], (.255, .40, .895, .96), [(.315, .525), (.543, .72), (.745, .865)], (.19, .80), .35),
 "SM_Carro_Furgao": lambda: carro(4.45, 1.76, [(0, .28), (.05, .22), (.5, .21), (.94, .23), (1, .31)], [(0, .68), (.02, .75), (.08, .84), (.22, .98), (.5, 1.02), (.97, 1.02), (1, 1.0)], [(0, .71), (.02, .82), (.07, .92), (.19, 1.06), (.22, 1.10), (.34, 1.60), (.43, 1.79), (.55, 1.87), (.93, 1.87), (.975, 1.84), (1, 1.76)], [(0, .84), (.05, .94), (.15, .995), (.3, 1), (.9, 1), (1, .965)], (.205, .35, None, None), [(.265, .43), (.449, .449001)], (.19, .81), .32, .09),
}
