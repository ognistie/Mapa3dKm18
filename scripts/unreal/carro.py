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
def roda(m, r, y0, s, rr, aro=0):
    """Pneu, aro e raios no eixo (r, y0, rr); s = lado de fora. aro: 0 raios duplos, 1 cinco raios largos, 2 calota lisa com furos."""
    def gira(prof, mt, c, n=32):
        for (r0, ya), (r1, yb) in zip(prof, prof[1:]):
            for i in range(n):
                a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; q = [(r + u * math.cos(t), y0 + s * y, rr + u * math.sin(t)) for u, y, t in ((r0, ya, a), (r0, ya, b), (r1, yb, b), (r1, yb, a))]; q = [p for j, p in enumerate(q) if math.dist(p, q[j - 1]) > 1e-5]; m.face(q[::-1] if s > 0 else q, mt, c, smooth=True)
    ar = rr * .66; gira([(rr * .85, -.20), (rr * .985, -.18), (rr, -.15), (rr, -.04), (rr * .975, -.012), (rr * .86, .004), (ar + .012, .0), (ar, -.012)], "Borracha", (.016,) * 3); gira([(ar, -.012), (ar * .965, -.004), (ar * .93, -.014), (ar * .90, -.12), (.0, -.13)], "Galvanizado", (.55,) * 3); gira([(rr * .42, -.105), (rr * .42, -.095), (.04, -.095)], "Galvanizado", (.32,) * 3, 24); gira([(.05, -.05), (.045, -.018), (0, -.012)], "Plastico", (.05,) * 3, 14)
    if aro == 2:
        gira([(ar * .93, -.016), (ar * .80, .004), (ar * .35, .012), (0, .014)], "Aluminio", (.62, .63, .65))
        for i in range(8): t = i * math.pi / 4; q = [(r + u * math.cos(t + d), y0 + s * .010, rr + u * math.sin(t + d)) for u, d in ((ar * .62, -.10), (ar * .82, -.12), (ar * .82, .12), (ar * .62, .10))]; m.face(q[::-1] if s > 0 else q, "Plastico", (.03,) * 3)
        return
    if aro == 1:
        for i in range(5):
            t = i * 2 * math.pi / 5 + .3; ca, sa = math.cos(t), math.sin(t); F = lambda u, v, y: (r + u * ca - v * sa, y0 + s * y, rr + u * sa + v * ca); q = [F(.03, -.035, -.022), F(ar * .94, -.045, -.012), F(ar * .94, .045, -.012), F(.03, .035, -.022)]; m.face(q[::-1] if s > 0 else q, "Galvanizado", (.30, .30, .32))
            for u, v in ((q[0], q[1]), (q[2], q[3])): d = [u, v, (v[0], v[1] - s * .05, v[2]), (u[0], u[1] - s * .05, u[2])]; m.face(d, "Galvanizado", (.2,) * 3); m.face(d[::-1], "Galvanizado", (.2,) * 3)
        return
    for i in range(10):                                          # raios duplos
        a = (i // 2) * 2 * math.pi / 5 + (.17 if i % 2 else -.17) + .3; ca, sa = math.cos(a), math.sin(a); F = lambda u, v, y: (r + u * ca - v * sa, y0 + s * y, rr + u * sa + v * ca); q = [F(.035, -.012, -.02), F(ar * .94, -.014, -.016), F(ar * .94, .014, -.016), F(.035, .012, -.02)]; m.face(q[::-1] if s > 0 else q, "Galvanizado", (.85,) * 3)
        for u, v in ((q[0], q[1]), (q[2], q[3])): d = [u, v, (v[0], v[1] - s * .05, v[2]), (u[0], u[1] - s * .05, u[2])]; m.face(d, "Galvanizado", (.5,) * 3); m.face(d[::-1], "Galvanizado", (.5,) * 3)
def frente_traseira(m, L, w, sec, fl, cara, cacamba):
    """Grade, farois, neblina e lanternas acompanhando a curva do para-choque. Desenho generico, sem emblema."""
    F, T = sec(0), sec(1); PR = ("Plastico", (.018, .018, .019)); a = w * fl(0); b = w * fl(1); CR = ("Aluminio", (.62,) * 3)
    def chapa(y0, y1, z0, z1, mt, c, d, tras=False, inc=0., n=5):
        X = lambda y, d=d: L / 2 - .11 * (y / w) ** 2 + d if tras else -L / 2 + .17 * (y / w) ** 2 - d; Y = [y0 + (y1 - y0) * i / n for i in range(n + 1)]; k = lambda y: inc * (abs(y) - min(abs(y0), abs(y1)))
        for p, q in zip(Y, Y[1:]):
            f = [(X(p), p, z0 + k(p)), (X(q), q, z0 + k(q)), (X(q), q, z1 + k(q)), (X(p), p, z1 + k(p))]; m.face(f if tras else f[::-1], mt, c)
            for z in (z0, z1): g = [(X(p), p, z + k(p)), (X(q), q, z + k(q)), (X(q, d - .03), q, z + k(q)), (X(p, d - .03), p, z + k(p))]; m.face(g if (z == z1) == tras else g[::-1], mt, c)
        for y in (y0, y1): g = [(X(y), y, z0 + k(y)), (X(y), y, z1 + k(y)), (X(y, d - .03), y, z1 + k(y)), (X(y, d - .03), y, z0 + k(y))]; m.face(g, mt, c); m.face(g[::-1], mt, c)
    z4, z6, z2 = F[4][2], F[6][2], F[2][2]; h = z6 - z4; antiga = cara == "antiga"
    if antiga:
        [chapa(-.50 * a, .50 * a, z4 + h * (.16 + .2 * i), z4 + h * (.23 + .2 * i), "Plastico", (.07,) * 3, .010) for i in range(4)]; chapa(-.88 * a, .88 * a, z2 - .02, z2 + .055, *PR, .022)
        for e in (-1, 1): u = sorted((e * .53 * a, e * .84 * a)); chapa(*u, z4 + h * .06, z4 + h * .94, *CR, .006, n=3); u = sorted((e * .55 * a, e * .82 * a)); chapa(*u, z4 + h * .13, z4 + h * .87, "Farol", (1, 1, 1), .012, n=3); u = sorted((e * .85 * a, e * .95 * a)); chapa(*u, z4 + h * .10, z4 + h * .90, "Plastico", (.75, .22, .02), .008, n=2)
    else:
        alta = cara == "alta"; chapa(-.50 * a, .50 * a, z4 + h * .46, z4 + h * .58, *(CR if alta else ("Aluminio", (.35,) * 3)), .012); [chapa(-.48 * a, .48 * a, z4 + h * q, z4 + h * (q + .06), "Plastico", (.05,) * 3, .007) for q in ((.12, .28, .72, .86) if alta else (.18, .78))]
        for e in (-1, 1):
            u = sorted((e * .53 * a, e * .93 * a)); chapa(*u, z4 + h * .10, z4 + h * .92, "Plastico", (.03,) * 3, .005, inc=.10); u = sorted((e * .56 * a, e * .91 * a)); chapa(*u, z4 + h * .24, z4 + h * .82, "Farol", (1, 1, 1), .011, inc=.10); u = sorted((e * .56 * a, e * .74 * a)); chapa(*u, z4 + h * .88, z4 + h * .96, *CR, .011, inc=.10, n=3)
            u = sorted((e * .60 * a, e * .84 * a)); chapa(*u, z2 - .015, z2 + .075, "Plastico", (.03,) * 3, .006, n=3); u = sorted((e * .68 * a, e * .77 * a)); chapa(*u, z2 + .005, z2 + .055, "Farol", (1, 1, 1), .012, n=2)
        [chapa(-.46 * a, .46 * a, z2 - .01 + .035 * i, z2 + .004 + .035 * i, "Plastico", (.06,) * 3, .008) for i in range(3)]
    t4, t6 = T[4][2], T[6][2]; ht = t6 - t4                                 # lanternas viradas para tras, com re branca
    for e in (-1, 1):
        dentro = .82 if cacamba else .66; u = sorted((e * dentro * b, e * .965 * b)); chapa(*u, t4 - ht * .10, t6 + .01, "Lanterna", (1, 1, 1), .010, True, n=3); u = sorted((e * (dentro + .03) * b, e * (.93 if antiga else .86) * b)); chapa(*u, t4 + ht * .30, t4 + ht * .52, "Plastico", (.80, .80, .78), .015, True, n=2)
        if antiga: u = sorted((e * (dentro + .03) * b, e * .93 * b)); chapa(*u, t4 + ht * .60, t4 + ht * .84, "Plastico", (.75, .24, .03), .015, True, n=2)
    chapa(-.52 * b, .52 * b, T[3][2] + .03, T[3][2] + .045, *PR, .004, True); chapa(-.13, .13, t4 + ht * .55, t4 + ht * .72, *PR, .014, True, n=2)
PELES = [(.45, .27, .17), (.62, .42, .30), (.20, .11, .07), (.33, .19, .12)]; CAMISAS = [(.10, .16, .30), (.55, .54, .50), (.30, .05, .05), (.06, .20, .14), (.09, .09, .10), (.50, .36, .10)]
def cabine(m, L, w, sec, fc, c0, col, sem):
    """Interior escuro e motorista generico, vistos pela janela abaixada do lado esquerdo (-Y)."""
    X = lambda x: (x - .5) * L; zc = fc((col[0] + col[1]) / 2); ES = ("Plastico", (.030, .030, .033)); pele, cam = PELES[sem % 4], CAMISAS[sem % 6]; ca, cb = c0 + .015, col[1] + .05; xa, y0, y1 = X(ca + .05), -w * .90, w * .74; An = []
    for i in range(9):                                                   # casca interna: a lataria encolhida, aberta so na janela do motorista
        x = ca + (cb - ca) * i / 8; A = sec(x); sill, tv, tt, t0 = A[7], A[9], A[11], A[13]; Y = X(x); An.append([(Y, -sill[1] * .95, sill[2] - .015), (Y, -sill[1] * .95, zc - .5), (Y, sill[1] * .95, zc - .5), (Y, sill[1] * .95, sill[2]), (Y, tv[1] * .95, tv[2] - .02), (Y, tt[1] * .9, tt[2] - .04), (Y, 0, t0[2] - .045), (Y, -tt[1] * .9, tt[2] - .04), (Y, -tv[1] * .985, tv[2] - .008)])
    TOM = [ES, ES, ES, ("Plastico", (.13, .16, .18)), ("Plastico", (.15, .15, .145)), *[("Plastico", (.17, .17, .165))] * 3]
    for P0, P1 in zip(An, An[1:]):
        for i, t in enumerate(TOM): f = [P0[i], P1[i], P1[i + 1], P0[i + 1]]; m.face(f, *t); m.face(f[::-1], *t)
    [(m.face(f, *ES), m.face(f[::-1], *ES)) for f in (An[0], An[-1])]
    xs = min(X(col[1]) - .30, X(cb) - .36); ys = -w * .42; ps = zc - .53; m.box(xa, y0 + .06, zc - .22, xs - .60, y1, zc - .03, *ES, .03)
    for y in (ys, -ys * .8): m.box(xs - .30, y - .23, ps, xs + .18, y + .23, ps + .17, "Lona", (.06, .06, .065), .05); m.tube([(xs + .16, y, ps + .10), (xs + .30, y, ps + .72)], .22, "Lona", (.06, .06, .065), 12, True, .20); m.box(xs + .25, y - .12, ps + .74, xs + .36, y + .12, ps + .95, "Lona", (.06, .06, .065), .04)
    tz = ps + .17; m.tube([(xs + .02, ys, tz), (xs + .07, ys, tz + .24), (xs + .10, ys, tz + .46)], .165, "Lona", cam, 14, True, .175); m.tube([(xs + .10, ys, tz + .44), (xs + .09, ys, tz + .60)], .055, "Plastico", pele, 10)
    m.lathe([(0, -.125), (.052, -.112), (.077, -.05), (.084, .01), (.074, .07), (.044, .11), (0, .122)], "Plastico", pele, 16, (xs + .055, ys, tz + .67)); m.lathe([(.090, -.01), (.091, .035), (.078, .088), (.046, .124), (0, .134)], "Lona", ((.02, .015, .012), (.10, .06, .035), (.015,) * 3, (.20, .20, .20))[sem % 4], 16, (xs + .068, ys, tz + .672))
    V = (xs - .42, ys, tz + .22)
    for e in (-1, 1): m.tube([(xs + .07, ys + e * .19, tz + .38), (xs - .12, ys + e * .24, tz + .17), (V[0] + .02, ys + e * .15, V[2] + .06)], .048, "Lona", cam, 9, True, .036); m.lathe([(0, -.045), (.036, -.02), (.038, .02), (0, .045)], "Plastico", pele, 9, (V[0] + .01, ys + e * .15, V[2] + .07))
    m.tube([(V[0] - .06 * math.cos(t), ys + .18 * math.sin(t), V[2] + .17 * math.cos(t)) for t in (k * math.pi / 9 for k in range(19))], .014, *ES, 7); m.box(V[0] - .03, ys - .16, V[2] - .02, V[0] + .01, ys + .16, V[2] + .03, *ES, .01)
def carro(L, W, base, cintura, topo, larg, vidro, colunas, eixo, rr, tomba=.17, aro=0, extra="", rodas_=True, cara="moderna", motorista=0):
    """Curvas em (x 0..1, valor). vidro: (inicio e fim do para-brisa, inicio e fim do vidro traseiro ou None). colunas: divisoes laterais."""
    m = Malha(); m.info = dict(x=[round((e - .5) * L, 3) for e in eixo], y=round(W / 2 * .955, 3), r=rr, aro=aro); w = W / 2; P = "PinturaAuto"; PR = ("Plastico", (.018, .018, .019)); fb, fc, ft, fl = map(pchip, (base, cintura, topo, larg)); rodas = [(e - .5) * L for e in eixo]; ra = rr + .05; c0, c1, t0, t1 = vidro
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
            mt, c = mat(xa, xb, i); dn = [(x, -y, z) for x, y, z in q]; aberto = motorista and i == 8 and colunas[0][0] <= (xa + xb) / 2 <= colunas[0][1]      # vidro do motorista abaixado
            if not aberto: m.face(dn, mt, c, smooth=True)
            m.face(q[::-1], mt, c, smooth=True)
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
            if rodas_: roda(m, r, y0, s, rr, aro)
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
    frente_traseira(m, L, w, sec, fl, cara, "cacamba" in extra)
    if motorista: cabine(m, L, w, sec, fc, c0, colunas[0], motorista)
    if "rack" in extra: [m.tube([((x - .5) * L, y * w * .62, ft(x) + (.05 if 0 < q < 4 else .0)) for q, x in enumerate(np_(c1 + .05, (t0 or .97) - .03, 5))], .013, "Aluminio", (.35,) * 3, 6) for y in (-1, 1)]
    if "escada" in extra:
        for y in (-.32, .32): m.tube([((c1 + .06 - .5) * L, y, ft(c1 + .06) + .10), ((.95 - .5) * L, y, ft(.9) + .10)], .022, "Aluminio", (.8,) * 3, 6)
        for x in np_(c1 + .08, .93, 9): m.tube([((x - .5) * L, -.32, ft(.8) + .10), ((x - .5) * L, .32, ft(.8) + .10)], .014, "Aluminio", (.8,) * 3, 5)
    if "estepe" in extra: roda(m, 0, 0, 1, .33, 1) if False else m.lathe([(0, 0), (.24, 0), (.33, .03), (.33, .17), (.24, .20), (0, .20)], "Borracha", (.03,) * 3, 24, (0, 0, 0)) if False else [m.tube([(L / 2 + .02, 0, fc(1) - .18), (L / 2 + .20, 0, fc(1) - .18)], .32, "Borracha", (.02,) * 3, 26), m.tube([(L / 2 + .19, 0, fc(1) - .18), (L / 2 + .215, 0, fc(1) - .18)], .21, P, UM, 24)]
    if "aerofolio" in extra: x = (.965 - .5) * L; m.box(x - .05, -w * .66, ft(.93) - .03, x + .17, w * .66, ft(.93) + .0, P, UM, .012)
    if "cacamba" in extra:                                               # borda, tampa e santantonio da picape
        xa, xb = (t1 or c1) + .02, .985; z = ft((xa + xb) / 2)
        for y in (-1, 1): m.box((xa - .5) * L, y * w * .84 - .035, z - .01, (xb - .5) * L, y * w * .84 + .035, z + .035, *PR, .01); m.tube([((xa - .5) * L + .02, y * w * .72, z), ((xa - .5) * L + .02, y * w * .70, z + .40), ((xa - .5) * L + .02, y * w * .5, z + .47), ((xa - .5) * L + .02, 0, z + .47)], .032, "Plastico", (.03,) * 3, 8)
        m.box((xa - .5) * L + .06, -w * .78, z - .005, (xb - .5) * L - .04, w * .78, z + .022, "Lona", (.03, .03, .035), .008)
    if "faixa" in extra:                                                 # friso lateral de borracha
        for s in (1, -1): m.tube([em(x, 4, s, .2, .004) for x in np_(eixo[0] + .11, eixo[1] - .11, 9)], .016, *PR, 6)
    return m
np_ = lambda a, b, n: [a + (b - a) * i / (n - 1) for i in range(n)]
MODELOS = {
 "SM_Carro_Hatch": lambda **k: carro(3.95, 1.72, [(0, .25), (.05, .19), (.5, .18), (.94, .20), (1, .29)], [(0, .60), (.02, .66), (.08, .73), (.25, .86), (.5, .90), (.85, .96), (.97, .96), (1, .92)], [(0, .63), (.02, .72), (.08, .81), (.25, .96), (.29, 1.0), (.43, 1.41), (.55, 1.475), (.72, 1.46), (.86, 1.385), (.955, 1.05), (.985, .99), (1, .94)], [(0, .84), (.05, .93), (.16, .99), (.3, 1), (.75, 1), (.92, .965), (1, .90)], (.27, .43, .875, .95), [(.335, .555), (.575, .755), (.785, .855)], (.19, .81), .31, **k),
 "SM_Carro_Sedan": lambda **k: carro(4.38, 1.74, [(0, .25), (.05, .19), (.5, .18), (.94, .21), (1, .31)], [(0, .60), (.02, .66), (.08, .73), (.25, .85), (.5, .89), (.8, .95), (.97, .95), (1, .90)], [(0, .63), (.02, .72), (.08, .80), (.24, .94), (.27, .97), (.40, 1.39), (.51, 1.46), (.64, 1.44), (.71, 1.375), (.835, 1.05), (.90, 1.03), (.975, 1.02), (1, .93)], [(0, .84), (.05, .93), (.16, .99), (.3, 1), (.75, 1), (.92, .96), (1, .88)], (.255, .40, .71, .82), [(.315, .505), (.522, .685), (.705, .765)], (.185, .80), .315, **k),
 "SM_Carro_SUV": lambda **k: carro(4.28, 1.80, [(0, .33), (.05, .26), (.5, .24), (.94, .27), (1, .37)], [(0, .72), (.02, .79), (.08, .87), (.25, .99), (.5, 1.02), (.85, 1.08), (.97, 1.07), (1, 1.02)], [(0, .75), (.02, .87), (.07, .98), (.24, 1.09), (.27, 1.12), (.40, 1.56), (.52, 1.65), (.74, 1.635), (.885, 1.55), (.965, 1.18), (.985, 1.11), (1, 1.05)], [(0, .86), (.05, .945), (.16, .995), (.3, 1), (.75, 1), (.92, .97), (1, .91)], (.255, .40, .895, .96), [(.315, .525), (.543, .72), (.745, .865)], (.19, .80), .35, **{**dict(aro=1), **k}),
 "SM_Carro_Furgao": lambda **k: carro(4.45, 1.76, [(0, .28), (.05, .22), (.5, .21), (.94, .23), (1, .31)], [(0, .68), (.02, .75), (.08, .84), (.22, .98), (.5, 1.02), (.97, 1.02), (1, 1.0)], [(0, .71), (.02, .82), (.07, .92), (.19, 1.06), (.22, 1.10), (.34, 1.60), (.43, 1.79), (.55, 1.87), (.93, 1.87), (.975, 1.84), (1, 1.76)], [(0, .84), (.05, .94), (.15, .995), (.3, 1), (.9, 1), (1, .965)], (.205, .35, None, None), [(.265, .43), (.449, .449001)], (.19, .81), .32, **{**dict(tomba=.09, aro=2, extra='escada'), **k}),
 "SM_Carro_Compacto": lambda **k: carro(3.6, 1.66, [(0, .27), (.05, .21), (.5, .19), (.94, .22), (1, .31)], [(0, .62), (.02, .69), (.08, .78), (.24, .92), (.5, .95), (.85, .99), (.97, .99), (1, .95)], [(0, .65), (.02, .76), (.08, .87), (.21, 1.01), (.25, 1.05), (.40, 1.46), (.54, 1.53), (.76, 1.52), (.90, 1.44), (.965, 1.10), (.985, 1.02), (1, .97)], [(0, .86), (.05, .95), (.16, .99), (.3, 1), (.75, 1), (.92, .965), (1, .90)], (.225, .40, .91, .96), [(.30, .545), (.565, .765), (.79, .875)], (.185, .825), 0.295, **{**{'aro': 2}, **k}),
 "SM_Carro_HatchAntigo": lambda **k: carro(3.78, 1.62, [(0, .27), (.04, .23), (.5, .21), (.95, .23), (1, .30)], [(0, .66), (.015, .74), (.06, .80), (.26, .87), (.5, .90), (.85, .92), (.975, .92), (1, .90)], [(0, .69), (.015, .80), (.05, .86), (.26, .945), (.29, .97), (.395, 1.33), (.47, 1.39), (.80, 1.385), (.865, 1.34), (.965, .99), (.985, .95), (1, .92)], [(0, .93), (.04, .97), (.16, .99), (.3, 1), (.75, 1), (.94, .985), (1, .955)], (.28, .40, .87, .955), [(.335, .56), (.58, .76), (.785, .845)], (.185, .815), 0.285, **{**{'tomba': 0.12, 'aro': 2, 'extra': 'faixa'}, **k}),
 "SM_Carro_SedanAntigo": lambda **k: carro(4.18, 1.66, [(0, .28), (.04, .24), (.5, .21), (.95, .24), (1, .31)], [(0, .66), (.015, .74), (.06, .80), (.24, .87), (.5, .90), (.8, .92), (.975, .92), (1, .90)], [(0, .69), (.015, .80), (.05, .86), (.24, .94), (.27, .965), (.365, 1.33), (.44, 1.39), (.64, 1.385), (.69, 1.33), (.79, 1.01), (.82, .995), (.985, .975), (1, .92)], [(0, .93), (.04, .97), (.16, .99), (.3, 1), (.75, 1), (.94, .985), (1, .955)], (.26, .37, .695, .785), [(.31, .505), (.522, .675), (.69, .735)], (.18, .79), 0.29, **{**{'tomba': 0.12, 'aro': 2, 'extra': 'faixa'}, **k}),
 "SM_Carro_Perua": lambda **k: carro(4.4, 1.74, [(0, .27), (.05, .21), (.5, .19), (.94, .22), (1, .31)], [(0, .60), (.02, .66), (.08, .73), (.25, .86), (.5, .90), (.85, .95), (.97, .95), (1, .91)], [(0, .63), (.02, .72), (.08, .81), (.24, .95), (.27, .98), (.40, 1.40), (.50, 1.47), (.80, 1.46), (.90, 1.41), (.965, 1.05), (.985, .99), (1, .94)], [(0, .86), (.05, .95), (.16, .99), (.3, 1), (.75, 1), (.92, .965), (1, .90)], (.255, .40, .905, .957), [(.315, .505), (.525, .69), (.71, .875)], (.185, .785), 0.31, **{**{'extra': 'rack'}, **k}),
 "SM_Carro_Picape": lambda **k: carro(4.48, 1.72, [(0, .29), (.05, .24), (.5, .23), (.94, .27), (1, .36)], [(0, .66), (.02, .73), (.08, .80), (.23, .93), (.5, .97), (.9, .99), (1, .97)], [(0, .69), (.02, .79), (.08, .88), (.22, 1.02), (.25, 1.05), (.365, 1.46), (.44, 1.53), (.545, 1.51), (.57, 1.44), (.60, 1.06), (.62, 1.03), (.98, 1.03), (1, 1.0)], [(0, .86), (.05, .95), (.16, .99), (.3, 1), (.75, 1), (.92, .965), (1, .90)], (.235, .365, .572, .598), [(.29, .455), (.47, .52), (.525, .535)], (.175, .785), 0.315, **{**{'extra': 'cacamba'}, **k}),
 "SM_Carro_PicapeDupla": lambda **k: carro(5.22, 1.86, [(0, .40), (.05, .34), (.5, .33), (.94, .38), (1, .47)], [(0, .84), (.02, .92), (.08, 1.0), (.22, 1.11), (.5, 1.14), (.9, 1.16), (1, 1.14)], [(0, .88), (.02, .99), (.07, 1.09), (.21, 1.20), (.235, 1.23), (.33, 1.68), (.41, 1.77), (.585, 1.75), (.62, 1.66), (.65, 1.25), (.67, 1.21), (.98, 1.21), (1, 1.17)], [(0, .90), (.05, .96), (.16, .995), (.3, 1), (.75, 1), (.94, .985), (1, .95)], (.22, .33, .623, .648), [(.27, .43), (.445, .575), (.582, .60)], (.175, .785), 0.385, **{**{'aro': 1, 'extra': 'cacamba'}, **k}),
 "SM_Carro_Minivan": lambda **k: carro(4.28, 1.74, [(0, .27), (.05, .21), (.5, .19), (.94, .22), (1, .31)], [(0, .64), (.02, .72), (.08, .82), (.2, .94), (.5, .98), (.85, 1.0), (.97, 1.0), (1, .96)], [(0, .67), (.02, .79), (.07, .90), (.16, 1.03), (.20, 1.09), (.36, 1.57), (.48, 1.67), (.80, 1.66), (.91, 1.58), (.97, 1.12), (.985, 1.04), (1, .99)], [(0, .86), (.05, .95), (.16, .99), (.3, 1), (.75, 1), (.92, .965), (1, .90)], (.175, .36, .915, .965), [(.27, .49), (.51, .71), (.73, .875)], (.17, .80), 0.31, **{**{'extra': 'rack'}, **k}),
 "SM_Carro_Crossover": lambda **k: carro(4.25, 1.8, [(0, .33), (.05, .27), (.5, .25), (.94, .29), (1, .40)], [(0, .72), (.02, .79), (.08, .86), (.25, .98), (.5, 1.02), (.85, 1.10), (.97, 1.10), (1, 1.04)], [(0, .75), (.02, .86), (.07, .96), (.24, 1.07), (.27, 1.10), (.42, 1.53), (.53, 1.59), (.66, 1.57), (.78, 1.48), (.93, 1.18), (.975, 1.15), (1, 1.08)], [(0, .86), (.05, .95), (.16, .99), (.3, 1), (.75, 1), (.92, .965), (1, .90)], (.255, .42, .80, .925), [(.32, .53), (.548, .71), (.73, .795)], (.19, .80), 0.355, **{**{'aro': 1, 'extra': 'aerofolio'}, **k}),
 "SM_Carro_Van": lambda **k: carro(4.95, 1.92, [(0, .32), (.05, .26), (.5, .25), (.94, .27), (1, .35)], [(0, .80), (.02, .92), (.07, 1.05), (.17, 1.18), (.5, 1.22), (.97, 1.22), (1, 1.2)], [(0, .84), (.02, 1.0), (.06, 1.14), (.12, 1.26), (.15, 1.33), (.26, 1.93), (.36, 2.17), (.5, 2.24), (.94, 2.24), (.98, 2.20), (1, 2.10)], [(0, .88), (.05, .955), (.15, .995), (.3, 1), (.92, 1), (1, .98)], (.135, .27, None, None), [(.205, .37), (.39, .56), (.58, .75)], (.17, .80), 0.34, **{**{'tomba': 0.1, 'aro': 2}, **k}),
 "SM_Carro_SUVGrande": lambda **k: carro(4.72, 1.9, [(0, .38), (.05, .31), (.5, .29), (.94, .32), (1, .42)], [(0, .80), (.02, .88), (.08, .97), (.24, 1.08), (.5, 1.11), (.85, 1.14), (.97, 1.14), (1, 1.10)], [(0, .84), (.02, .97), (.06, 1.07), (.23, 1.17), (.26, 1.20), (.365, 1.66), (.46, 1.77), (.82, 1.765), (.92, 1.69), (.975, 1.22), (.987, 1.18), (1, 1.13)], [(0, .91), (.05, .965), (.16, .995), (.3, 1), (.75, 1), (.94, .985), (1, .95)], (.245, .365, .925, .97), [(.30, .49), (.507, .70), (.72, .885)], (.18, .80), 0.375, **{**{'aro': 1, 'extra': 'rack estepe'}, **k}),
 "SM_Carro_HatchQuadrado": lambda **k: carro(3.69, 1.55, [(0, .28), (.04, .24), (.5, .22), (.95, .24), (1, .32)], [(0, .66), (.015, .74), (.05, .80), (.24, .88), (.5, .90), (.85, .91), (.975, .91), (1, .90)], [(0, .69), (.015, .80), (.05, .87), (.23, .95), (.26, .98), (.355, 1.36), (.42, 1.43), (.86, 1.42), (.90, 1.38), (.985, .97), (1, .92)], [(0, .94), (.04, .975), (.16, .995), (.3, 1), (.75, 1), (.94, .99), (1, .965)], (.25, .36, .905, .968), [(.30, .545), (.565, .79), (.81, .865)], (.175, .825), .275, **{**dict(tomba=.09, aro=2, extra="faixa", cara="antiga"), **k}),
 "SM_Carro_HatchRedondo": lambda **k: carro(3.79, 1.62, [(0, .26), (.05, .20), (.5, .19), (.94, .21), (1, .30)], [(0, .59), (.02, .67), (.08, .75), (.25, .86), (.5, .89), (.85, .93), (.97, .93), (1, .90)], [(0, .62), (.02, .73), (.07, .82), (.25, .95), (.285, .985), (.41, 1.36), (.52, 1.42), (.72, 1.41), (.85, 1.34), (.945, 1.06), (.985, .97), (1, .92)], [(0, .80), (.05, .91), (.16, .985), (.3, 1), (.75, 1), (.92, .955), (1, .86)], (.27, .41, .865, .942), [(.325, .56), (.58, .77), (.795, .845)], (.19, .82), .285, **{**dict(aro=2), **k}),
 "SM_Carro_HatchAlto": lambda **k: carro(4.02, 1.72, [(0, .28), (.05, .22), (.5, .20), (.94, .23), (1, .32)], [(0, .66), (.02, .73), (.08, .82), (.25, .94), (.5, .97), (.85, 1.01), (.97, 1.01), (1, .96)], [(0, .69), (.02, .80), (.07, .90), (.24, 1.03), (.275, 1.07), (.40, 1.47), (.52, 1.54), (.76, 1.53), (.885, 1.45), (.955, 1.12), (.985, 1.04), (1, .98)], [(0, .87), (.05, .95), (.16, .99), (.3, 1), (.75, 1), (.92, .97), (1, .91)], (.26, .40, .895, .952), [(.32, .54), (.56, .755), (.775, .86)], (.185, .82), .315, **{**dict(cara="alta"), **k}),
 "SM_Carro_SedanCompacto": lambda **k: carro(4.16, 1.66, [(0, .26), (.05, .20), (.5, .19), (.94, .22), (1, .32)], [(0, .60), (.02, .67), (.08, .75), (.25, .86), (.5, .90), (.8, .95), (.97, .96), (1, .91)], [(0, .63), (.02, .73), (.07, .82), (.24, .95), (.275, .985), (.39, 1.37), (.49, 1.44), (.66, 1.43), (.73, 1.37), (.845, 1.10), (.88, 1.075), (.98, 1.06), (1, .95)], [(0, .83), (.05, .93), (.16, .99), (.3, 1), (.75, 1), (.92, .965), (1, .89)], (.26, .39, .73, .836), [(.31, .51), (.527, .69), (.71, .775)], (.185, .795), .295, **{**dict(aro=2), **k}),
}
CARA = dict(HatchAntigo="antiga", SedanAntigo="antiga", SUV="alta", SUVGrande="alta", PicapeDupla="alta", Crossover="alta", Van="alta")          # as demais usam a frente moderna
MODELOS = {n: (lambda f=f, c=CARA.get(n.replace("SM_Carro_", "")), **k: f(**({"cara": c} if c else {}), **k)) for n, f in MODELOS.items()}
FROTA = dict(HatchRedondo=5, Hatch=5, HatchQuadrado=4, HatchAntigo=4, SedanCompacto=4, HatchAlto=3, Compacto=3, Sedan=3, SedanAntigo=3, Picape=4, Crossover=2, SUV=2, Perua=1, Minivan=1, PicapeDupla=1, SUVGrande=1)      # peso de cada silhueta na rua
