"""Desenhos de fachada feitos um a um: cada tipo de comercio e cada modelo de casa tem o seu. Chamado por trecho.py.
Eixos da fachada: u ao longo da frente, z a partir do piso do lote, d para fora. Nada aqui usa marca real: so o nome do lugar, formas e cores ilustrativas."""
import math, random, re
import numpy as np
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
L_ = lambda v: v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4
hx = lambda h: tuple(L_(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4))
BR, PT, CZ, UM = hx("F2F0EA"), hx("1C1D1F"), hx("8E9396"), (1, 1, 1); PI = math.pi
class Obra:
    def __init__(s, W, l, H, pisos, est, inst, G, dentro, obst):
        s.W, s.l, s.H, s.pisos, s.est, s.inst, s.G, s.obst = W, l, H, pisos, est, inst, G, obst; s.L = W.l; s.T = pisos[0]; s.r = random.Random(l["id"] * 31 + 7); s.C = W.caixa; s.m = W.m; s.tarde = []
        n_ = [s.nivel(s.L * f) for f in (.15, .5, .85)]; s.ingreme = max(n_) - min(n_) > .3; s.k = max(-4., min(.3, max(n_) - .03)); s.nome = l["local"]["name"].replace("Unidade KM18", "KM 18") if "local" in l else ""; s.num = l["local"].get("num") if "local" in l else None; s.f = 2.6
        s.ml = getattr(W, "letras", None) or W.m; s.leve = not l.get("hero"); s.sala = "sala" in l and l["sala"]["face"] == l.get("_face"); s.C = s._caixa if s.sala else W.caixa      # leve: bairro fora do nucleo, menos segmentos no que e miudo
        while s.f > .9 and not all(dentro(W.P(u, 0, -s.f - .25)[:2], l["q"]) for u in np.linspace(.3, s.L - .3, 7)): s.f -= .2
    def soleira(s, u):
        """em rua inclinada cada vao abre na altura da calcada em frente dele"""
        if s.ingreme and not s.sala: s.k = max(-4., min(.3, s.nivel(u) - .03))
        return s.k
    def nivel(s, u): return s.G(*s.W.P(u, 0, .6)[:2]) + .17 - s.W.z                      # altura da calcada em frente, relativa ao piso do lote
    def _passagem(s, a, b, z0, z1): return any(v[0] < b and v[1] > a and v[2] < z1 - .02 and v[3] > z0 + .02 for v in s.W.v)
    def _caixa(s, a, b, z0, z1, d0, d1, mat, cor=UM, dirt=0., furos=False):
        """na loja em que se entra, nada fica na frente da porta"""
        if d1 > 0 and z0 < 2.4 and s._passagem(a, b, z0, z1) and not furos: return
        s.W.caixa(a, b, z0, z1, d0, d1, mat, cor, dirt, furos)
    # ---- formas
    def prisma(s, P, d0, d1, mat, cor=UM, lados=True):
        """Recorte (u, z) extrudado de d0 ate d1; pontos em qualquer sentido."""
        a = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(P, P[1:] + P[:1])); P = P if a > 0 else P[::-1]; V = [Vector((*p, 0)) for p in P]
        for t in tessellate_polygon([V]):
            q = [P[i] for i in t]; ar = (q[1][0] - q[0][0]) * (q[2][1] - q[0][1]) - (q[2][0] - q[0][0]) * (q[1][1] - q[0][1]); q = q if ar > 0 else q[::-1]
            if abs(ar) > 1e-7: s.m.face([s.W.P(u, z, d1) for u, z in q], mat, cor)
        if lados: [s.m.face([s.W.P(*a, d1), s.W.P(*a, d0), s.W.P(*b, d0), s.W.P(*b, d1)], mat, cor) for a, b in zip(P, P[1:] + P[:1])]
    def disco(s, u, z, r, d0, d1, mat, cor=UM, n=28, r1=0., a0=0., a1=2 * PI):
        n = max(5, round(n * .55)) if s.leve else n
        if s.sala and z < 2.4 and s._passagem(u - r, u + r, z - r, z + r): return
        A = [a0 + (a1 - a0) * i / n for i in range(n + 1)]; p = lambda R, a: (u + R * math.cos(a), z + R * math.sin(a))
        for a, b in zip(A, A[1:]):
            q = [p(r1, a), p(r, a), p(r, b), p(r1, b)] if r1 else [(u, z), p(r, a), p(r, b)]; s.m.face([s.W.P(*k, d1) for k in q], mat, cor); s.m.face([s.W.P(*p(r, a), d1), s.W.P(*p(r, a), d0), s.W.P(*p(r, b), d0), s.W.P(*p(r, b), d1)], mat, cor)
            if r1: s.m.face([s.W.P(*p(r1, b), d1), s.W.P(*p(r1, b), d0), s.W.P(*p(r1, a), d0), s.W.P(*p(r1, a), d1)], mat, cor)
    def tubo(s, P, r, mat, cor=UM, n=8):
        if s.sala and min(p[1] for p in P) < 2.2 and s._passagem(min(p[0] for p in P), max(p[0] for p in P) + .01, min(p[1] for p in P), 2.4): return
        n = min(n, 4 if r < .03 else 6) if s.leve else n; s.m.tube([s.W.P(*p) for p in P], r, mat, cor, n)
    def bola(s, u, z, d, r, mat, cor, n=12): k = 4 if s.leve else 8; n = max(5, n // 2) if s.leve else n; s.m.lathe([(r * math.sin(PI * i / k), -r * math.cos(PI * i / k)) for i in range(k + 1)], mat, cor, n, s.W.P(u, z, d))
    def poe(s, mod, u, z, v, giro=0., e=1., cor=UM): mod = {"Movel_Gondola": "Movel_Gondola_Mercearia", "Movel_FreezerTampa": "Movel_Freezer"}.get(mod, mod); s.inst("SM_" + mod, *s.W.P(u, z, -v), s.W.yaw + giro, e, cor)
    def texto(s, t, u, z, larg, alt, d, cor, mat=None, esp=.03): mat = mat or ("LuzLetreiro" if .3 * cor[0] + .6 * cor[1] + .1 * cor[2] > .3 else "Letreiro"); s.ml.text(t, larg, alt, s.W.P(u, z, d), s.W.yaw, mat, cor, esp)
    # ---- letreiros
    def letreiro(s, modo, cor, letra, z=None, alt=.8, a=.2, b=None, d=.22):
        """caixa: painel iluminado; bloco: letras soltas na parede; ripa: painel ripado; lona: faixa simples; moldura: painel com filete."""
        z = s.T - .5 if z is None else z; b = s.L - .2 if b is None else b; c, w = (a + b) / 2, b - a; z1 = z + alt
        lum = lambda q: .3 * q[0] + .6 * q[1] + .1 * q[2]
        if modo in ("caixa", "moldura", "lona") and cor and lum(cor) > .55 and lum(letra) > .12: q = .10 / lum(letra); letra = tuple(k * q for k in letra)      # nome claro em placa clara nao se le: mesma cor, mais escura
        if modo == "caixa": s.C(a, b, z, z1, 0, d, "Letreiro", cor); s.C(a - .03, b + .03, z1, z1 + .05, 0, d + .04, "Aluminio", (.25,) * 3); s.C(a - .03, b + .03, z - .05, z, 0, d + .04, "Aluminio", (.25,) * 3)
        elif modo == "ripa":
            s.C(a, b, z, z1, 0, .05, "Madeira", (.5, .42, .36)); n = int(w / .11); [s.C(a + w * i / n, a + w * i / n + .06, z, z1, .05, d - .06, "Madeira", (.9, .78, .66)) for i in range(n)]; d -= .06
        elif modo == "moldura": s.C(a, b, z, z1, 0, d - .05, "Letreiro", cor); [s.C(a + .06, b - .06, k, k + .035, d - .05, d, "LuzLetreiro", letra) for k in (z + .06, z1 - .095)]; [s.C(k, k + .035, z + .06, z1 - .06, d - .05, d, "LuzLetreiro", letra) for k in (a + .06, b - .095)]; d -= .05
        elif modo == "lona": s.C(a, b, z, z1, .02, .07, "Lona", cor); [s.tubo([(k, z + j, .07), (k + (.12 if k > c else -.12), z + j, .02)], .008, "Plastico", PT, 5) for k in (a + .05, b - .05) for j in (.08, alt - .08)]; d = .07
        else: d = .02
        if s.nome: s.texto(s.nome.upper() if len(s.nome) < 22 else s.nome, c, z + alt / 2, w * .84, alt * (.62 if modo != "bloco" else .74), d, letra, esp=.03 if modo != "bloco" else .09)
        if modo == "caixa" and s.r.random() < .6: [s.tubo([(k, z1 + .05, .1), (k, z1 + .28, .5), (k, z1 + .2, .66)], .012, "Plastico", PT, 5) for k in np.linspace(a + .6, b - .6, max(2, int(w / 2)))]
    def bandeira(s, u, z, cor, w=.75, h=.75, forma="placa"):
        """placa perpendicular a parede, vista por quem vem pela calcada"""
        s.tubo([(u, z + h * .5, 0), (u, z + h * .5, .14)], .025, "Galvanizado", CZ, 6); c = lambda d, e: s.W.P(u + e, 0, d)[:2]; from_ = lambda a, b, d, e: s.W.P(u + e, a, d)
        for e in (-.05, .05):
            F = lambda P: [from_(z + q, 0, .14 + p, e) for p, q in P]
            def f(P, mt, k): q = F(P); s.m.face(q if e < 0 else q[::-1], mt, k)
            if forma == "cruz": t = w / 3; [f(P, "LuzLetreiro", cor) for P in ([(t, 0), (0 + 2 * t, 0), (2 * t, h), (t, h)], [(0, t), (t, t), (t, 2 * t), (0, 2 * t)], [(2 * t, t), (w, t), (w, 2 * t), (2 * t, 2 * t)])]
            else: f([(0, 0), (w, 0), (w, h), (0, h)], "Letreiro", cor)
        if forma != "cruz": s.C(u - .05, u + .05, z - .02, z, .14, .14 + w, "Aluminio", (.2,) * 3); s.C(u - .05, u + .05, z + h, z + h + .02, .14, .14 + w, "Aluminio", (.2,) * 3)
    def numero(s, u=None, z=2.35):
        if s.num: u = s.L - .35 if u is None else u; [s.inst(f"SM_Numero_{c}", *s.W.P(u - .125 * (len(s.num) - 1 - i), z + s.k, .035), s.W.yaw) for i, c in enumerate(s.num)]
    # ---- aberturas
    def abre(s, u, w, h, prof=None, piso="Porcelanato", parede=(.86, .85, .82), chao=UM, teto="LuzFria"):
        """Vao real com um ambiente raso atras: piso, tres paredes, forro com luz."""
        if s.sala: return
        p = prof or s.f; k = s.soleira(u); W = s.W; W.vao(u, k + .02, w, h); W.abertos.append(W.v[-1]); a, b, z0, z1 = u - w / 2 - .12, u + w / 2 + .12, k + .03, k + h + .14; F = lambda P, mt, c: s.m.face([W.P(*q) for q in P], mt, c)
        F([(a, z0, 0), (b, z0, 0), (b, z0, -p), (a, z0, -p)], piso, chao); F([(a, z0, -p), (b, z0, -p), (b, z1, -p), (a, z1, -p)], "PinturaInterna", parede); F([(a, z0, -.17), (a, z0, -p), (a, z1, -p), (a, z1, -.17)], "PinturaInterna", parede); F([(b, z0, -p), (b, z0, -.17), (b, z1, -.17), (b, z1, -p)], "PinturaInterna", parede)
        F([(a, z1, -p), (b, z1, -p), (b, z1, -.17), (a, z1, -.17)], "Forro", UM); F([(u + w / 2 + .12, z0, -.17), (u + w / 2, z0, -.17), (u + w / 2, z1, -.17), (u + w / 2 + .12, z1, -.17)], "PinturaInterna", parede); F([(u - w / 2, z0, -.17), (a, z0, -.17), (a, z1, -.17), (u - w / 2, z1, -.17)], "PinturaInterna", parede)
        if teto: n = max(1, round(w / 1.8)); [F([(u - w / 2 + w * (i + .5) / n - .3, z1 - .012, -p * .5 - .3), (u - w / 2 + w * (i + .5) / n + .3, z1 - .012, -p * .5 - .3), (u - w / 2 + w * (i + .5) / n + .3, z1 - .012, -p * .5 + .3), (u - w / 2 + w * (i + .5) / n - .3, z1 - .012, -p * .5 + .3)], "LuzPainel", (1, .97, .9)) for i in range(n)]
        s.C(u - w / 2, u + w / 2, k - .35, k + .025, -.05, .10, "Granito", (.5, .5, .5), .2)
    def vitrine(s, u, itens=(), porta=False, piso="Porcelanato", parede=(.86, .85, .82), chao=UM, **q):
        """3,00 x 2,80 com vidro de verdade; itens: (modulo, u, fundo, giro, escala[, cor])"""
        if s.sala: return
        w = min(3.0, s.L - .3); s.abre(u, w, 2.8, piso=piso, parede=parede, chao=chao, **q); t = "Entrada" if porta else "Fixa"; [s.inst(f"SM_Loja_{t}_{n}", *s.W.P(u, s.k + .02), s.W.yaw) for n in ("300x280", "Vidro_Transp")]; s.itens(u, itens)
    def itens(s, u, itens):
        if s.sala: return
        for mod, du, v, g, e, *c in itens: s.poe(mod, u + du, s.k + .03, min(v, s.f - .15), g, e, c[0] if c else UM)
    def vagas(s, larg=3.2, a=.2, b=None):
        """centros das aberturas de 3 m que cabem entre a e b"""
        b = s.L - .2 if b is None else b; n = max(0, int((b - a) / larg)); return [a + (b - a) * (i + .5) / n for i in range(n)]
    def vao_portao(s, u, cor): s.soleira(u); s.W.vao(u, s.k + .02, 3.0, 2.35, "SM_Portao_Grade_300", cor)
    def porta(s, u, mod="SM_Porta_Ferro_90x215", cor=UM, z=None):
        if s.sala: return
        w, h = [int(x) / 100 for x in mod.rsplit("_", 1)[1].split("x")] if "x" in mod.rsplit("_", 1)[1] else (.95, 2.35); k = s.nivel(u) if z is None or s.ingreme and z < 1.5 else z; s.W.vao(u, k + .02, w, h, mod, cor)
    def rolo(s, u, w=3.0, cor=(.6, .62, .63)): s.soleira(u); s.sala or s.W.vao(u, s.k + .02, w, 2.8, f"SM_PortaRolo_{int(w * 100)}x280", cor)
    def janela(s, u, z, w, h, cor=BR, nx=2, nz=1, mold=None, vidro="Vidro"):
        if w < .3 or s.sala and z < 2.4: return
        W = s.W; W.v.append((u - w / 2, u + w / 2, z, z + h)); W.q(u - w / 2, u + w / 2, z, z + h, vidro, UM, 0., -.11); a, b = u - w / 2, u + w / 2; t = .045
        for x0, x1, z0, z1 in [(a, a + t, z, z + h), (b - t, b, z, z + h), (a, b, z, z + t), (a, b, z + h - t, z + h), *[(a + w * i / nx - t / 2, a + w * i / nx + t / 2, z, z + h) for i in range(1, nx)], *[(a, b, z + h * i / nz - t / 2, z + h * i / nz + t / 2) for i in range(1, nz)]]: s.C(x0, x1, z0, z1, -.11, -.05, "Aluminio", cor)
        if mold: e = .11; [s.C(*q, 0, .05, "Pintura", mold, .1) for q in ((a - e, b + e, z + h, z + h + e), (a - e, a, z, z + h), (b, b + e, z, z + h))]
        s.C(a - .08, b + .08, z - .07, z, -.05, .10, "Granito", (.6,) * 3)
    def arco(s, u, z, w, h, cor=BR, mold=BR, vidro="Vidro"):
        """janela com verga em arco pleno: vao reto e meia-lua em relevo"""
        s.janela(u, z, w, h, cor, 2, 2, vidro=vidro); s.disco(u, z + h, w / 2, .0, .056, vidro, UM, 18, 0., 0, PI); s.disco(u, z + h, w / 2 + .12, 0, .09, "Pintura", mold, 18, w / 2, 0, PI); [s.C(k, k + .12, z, z + h, 0, .09, "Pintura", mold, .1) for k in (u - w / 2 - .12, u + w / 2)]; s.tubo([(u, z + h, .06), (u, z + h + w / 2, .06)], .02, "Aluminio", cor, 5)
    # ---- complementos
    def toldo(s, a, b, z, prof=1.1, cor=UM, listra=None, queda=.45, babado=True):
        n = max(1, round((b - a) / (.45 if s.leve else .3))); w = (b - a) / n; W = s.W
        for i in range(n):
            c = listra if listra and i % 2 else cor; x, y = a + w * i, a + w * (i + 1); P = [W.P(x, z, .03), W.P(y, z, .03), W.P(y, z - queda, prof), W.P(x, z - queda, prof)]; s.m.face(P[::-1], "Lona", c); s.m.face(P, "Lona", c)
            if babado: B = [W.P(x, z - queda, prof), W.P(y, z - queda, prof), W.P(y - w * .12, z - queda - .17, prof), W.P((x + y) / 2, z - queda - .22, prof), W.P(x + w * .12, z - queda - .17, prof)]; s.m.face(B[::-1], "Lona", c); s.m.face(B, "Lona", c)
        [s.tubo([(k, z - .5, .02), (k, z - queda + .02, prof - .03)], .013, "Galvanizado", CZ, 5) for k in (a + .05, b - .05)]
    def marquise(s, z, prof=1.0, cor=CZ, esp=.18, a=0., b=None, tirante=True):
        b = s.L if b is None else b; s.C(a, b, z, z + esp, 0, prof, "Pintura", cor, .15); s.C(a, b, z - .02, z, .05, prof - .05, "Forro", UM); n = max(2, round((b - a) / 2.5)); [s.C(k - .07, k + .07, z - .035, z - .02, prof * .5 - .07, prof * .5 + .07, "LuzQuente", UM) for k in np.linspace(a + .6, b - .6, n)]
        if tirante: [s.tubo([(k, z + esp + 1.0, .02), (k, z + esp, prof - .1)], .012, "Galvanizado", CZ, 6) for k in (a + .3, b - .3)]
    def faixas(s, z0, z1, cores, a=0., b=None, d=.04, mat="Letreiro"):
        b = s.L if b is None else b; h = (z1 - z0) / len(cores); [s.C(a, b, z0 + h * i, z0 + h * (i + 1), 0, d, mat, c, furos=True) for i, c in enumerate(cores)]
    def painel(s, a, b, z0, z1, mat, cor=UM, d=.07, furos=True, junta=0.):
        if furos: s.tarde.append((a, b, z0, z1, d, mat, cor, junta)); return            # revestimento entra por ultimo, recortado em volta de cada vao
        s.C(a, b, z0, z1, 0, d, mat, cor, .05)
        if junta: [s.C(x - .008, x + .008, z0, z1, d, d + .003, "Escuro", furos=furos) for x in np.arange(a + junta, b - .1, junta)]
    def reveste(s):
        for a, b, z0, z1, d, mat, cor, junta in s.tarde:
            V = [v for v in s.W.v if v[0] < b and v[1] > a and v[2] < z1 and v[3] > z0]; Z = sorted({z0, z1, *[min(z1, max(z0, k)) for v in V for k in v[2:]]})
            for p, q in zip(Z, Z[1:]):
                x = a
                if q - p < .004: continue
                for c, e in sorted((v[0], v[1]) for v in V if v[2] < (p + q) / 2 < v[3]) + [(b, b)]:
                    if c > x + .004: s.C(x, min(c, b), p, q, 0, d, mat, cor, .05); junta and [s.C(j - .008, j + .008, p, q, d, d + .003, "Escuro") for j in np.arange(a + junta, b - .1, junta) if x < j < c]
                    x = max(x, e)
        s.tarde = []
    def brise(s, z0, z1, cor, a=.1, b=None, passo=.22, d=.32, vert=False):
        b = s.L - .1 if b is None else b
        if vert: [s.C(x, x + .045, z0, z1, .06, d, "Aluminio", cor) for x in np.arange(a, b, passo)]; [s.C(a, b, z, z + .05, .04, .10, "Aluminio", cor) for z in (z0 + .1, z1 - .15)]
        else: [s.C(a, b, z, z + .035, .06, d, "Aluminio", cor) for z in np.arange(z0, z1, passo)]; [s.C(x, x + .05, z0, z1, .02, .10, "Aluminio", cor) for x in np.linspace(a, b - .05, max(2, round((b - a) / 2.2)))]
    def cobogo(s, a, b, z0, z1, cor, m=.32):
        m = m * 1.5 if s.leve else m
        s.W.v.append((a, b, z0, z1)); nx, nz = max(1, round((b - a) / m)), max(1, round((z1 - z0) / m)); w, h = (b - a) / nx, (z1 - z0) / nz
        for i in range(nx + 1): s.C(a + w * i - .02, a + w * i + .02, z0, z1, -.13, .0, "Concreto", cor)
        for j in range(nz + 1): s.C(a, b, z0 + h * j - .02, z0 + h * j + .02, -.13, .0, "Concreto", cor)
        [s.disco(a + w * (i + .5), z0 + h * (j + .5), min(w, h) * .5, -.13, .0, "Concreto", cor, 10, min(w, h) * .34) for i in range(nx) for j in range(nz)]
    def sacada(s, a, b, z, pr=.95, modo="ferro", cor=PT, piso=CZ):
        s.C(a, b, z - .06, z + .1, 0, pr, "Concreto", (1, 1, 1), .25)
        if modo == "muro": [s.C(*q, "Pintura", cor, .2) for q in ((a, b, z + .1, z + 1.05, pr - .12, pr), (a, a + .12, z + .1, z + 1.05, 0, pr), (b - .12, b, z + .1, z + 1.05, 0, pr))]; s.C(a - .02, b + .02, z + 1.05, z + 1.1, pr - .15, pr + .03, "Granito"); s.m.face([s.W.P(b, z + .1, pr - .12), s.W.P(a, z + .1, pr - .12), s.W.P(a, z + 1.05, pr - .12), s.W.P(b, z + 1.05, pr - .12)], "Pintura", cor)
        elif modo == "vidro": s.C(a, b, z + .1, z + 1.02, pr - .04, pr - .025, "VidroClaro", (.5, .7, .72)); s.tubo([(a, z + 1.06, pr - .03), (b, z + 1.06, pr - .03)], .025, "Aluminio", (.75,) * 3); [s.C(k, k + .04, z + .1, z + 1.05, pr - .06, pr - .02, "Aluminio", (.7,) * 3) for k in np.linspace(a, b - .04, max(2, round((b - a) / 1.3) + 1))]; [s.tubo([(k, z + 1.06, .02), (k, z + 1.06, pr - .03)], .02, "Aluminio", (.75,) * 3, 6) for k in (a + .02, b - .02)]
        else:
            for k in (z + .2, z + 1.03): s.tubo([(a + .03, k, 0), (a + .03, k, pr - .04), (b - .03, k, pr - .04), (b - .03, k, 0)], .016, "MetalPintado", cor, 6)
            for x in np.arange(a + .03, b, .2 if s.leve else .12): s.tubo([(x, z + .1, pr - .04), (x, z + .55, pr - .04 + (.09 if modo == "bojo" else 0)), (x, z + 1.03, pr - .04)], .007, "MetalPintado", cor, 4)
            [s.tubo([(k, z + .1, y), (k, z + 1.03, y)], .007, "MetalPintado", cor, 4) for k in (a + .03, b - .03) for y in np.arange(.1, pr - .1, .25 if s.leve else .12)]
    def frontao(s, perfil, cor, esp=.22, mat="Pintura", filete=None):
        """coroamento recortado acima da laje; perfil em fracao da largura e metros acima da laje"""
        P = [(u * s.L, s.H + z) for u, z in perfil]; Q = [(0, s.H - .05), (s.L, s.H - .05)] + P[::-1] if P[0][0] < P[-1][0] else P; s.prisma(Q, -.05, .12, mat, cor)
        W = s.W; R = [W.P(u, z, -.05) for u, z in Q]; V = [Vector((u, z, 0)) for u, z in Q]; [s.m.face([R[i] for i in (t if (Q[t[1]][0] - Q[t[0]][0]) * (Q[t[2]][1] - Q[t[0]][1]) - (Q[t[2]][0] - Q[t[0]][0]) * (Q[t[1]][1] - Q[t[0]][1]) < 0 else t[::-1])], mat, cor) for t in tessellate_polygon([V])]
        if filete: [s.tubo([(*a, .13), (*b, .13)], .045, "Pintura", filete, 6) for a, b in zip(P, P[1:])]
    def floreira(s, u, z, w=1.3, cor=hx("8A5A3C")):
        s.C(u - w / 2, u + w / 2, z, z + .2, .04, .28, "Concreto", cor); q = .26 if s.leve else .16; n = int(w / q); [s.bola(u - w / 2 + .1 + q * i, z + .27 + .04 * (i % 3), .16, .10, "Lona", s.r.choice(((.05, .16, .03), (.04, .12, .03), (.07, .2, .04))), 7) for i in range(n)]; [s.bola(u - w / 2 + .14 + .22 * i, z + .38, .2, .035, "Lona", s.r.choice((hx("D8324A"), hx("F2C230"), hx("E26AA5"))), 6) for i in range(int(w / .22))]
    def pneus(s, u, n=4, d=.36, r=.3): s.sala or [s.m.tube([s.W.P(u + .0 + (r - .09) * math.cos(a * PI / 9), s.k + .12 + .2 * j, d + (r - .09) * math.sin(a * PI / 9)) for a in range(19)], .095, "Borracha", (.022,) * 3, 8, False) for j in range(n)]; s.sala or s.obst.append((*s.W.P(u, 0, d)[:2], .6))
    def vaso(s, u, d=.3, h=.55, cor=CZ):
        if s.sala: return
        s.m.lathe([(0, 0), (.13, 0), (.20, h), (.17, h), (.15, h - .06), (0, h - .06)], "Concreto", cor, 14, s.W.P(u, s.k, d)); [s.bola(u + .09 * math.cos(i * 2.4), s.k + h + .1 + .09 * (i % 4), d + .09 * math.sin(i * 2.4), .14, "Lona", ((.04, .13, .03), (.06, .18, .04))[i % 2], 7) for i in range(6)]; s.obst.append((*s.W.P(u, 0, d)[:2], .45))
    def luminaria(s, u, z, cor=PT): s.C(u - .05, u + .05, z, z + .2, 0, .05, "Plastico", cor); s.C(u - .06, u + .06, z + .02, z + .16, .05, .16, "LuzQuente", UM)
    def rampa(s, u, w=1.2): s.sala or s.tubo([(u - w / 2, s.k, .25), (u - w / 2, s.k + .9, .25), (u + w / 2, s.k + .9, .25), (u + w / 2, s.k, .25)], .02, "Galvanizado", (.7,) * 3, 8)
    def ardes(s, z, n=1): [s.inst("SM_ArCondicionado", *s.W.P(s.L * (i + .5) / n + s.r.uniform(-.3, .3), z, .02), s.W.yaw) for i in range(n)]
# ================================================================ andares de cima
def andares(o, modo, cor=None, z=None):
    """modo pode ser um texto ou lista por andar"""
    e = o.est; cor = cor or e["friso"]; z = o.T if z is None else z; L = o.L
    for k, hp in enumerate(o.pisos[1:]):
        md = modo if isinstance(modo, str) else modo[min(k, len(modo) - 1)]; md = "moldura" if k == 0 and o.nome and md in ("ferro", "bojo", "vidro_sac", "muro") else md; n = max(1, int((L - .3) / 2.9)); U = [L * (i + .5) / n for i in range(n)]; al = min(1.7, L / n - .5)
        if md == "fita": o.janela(L / 2, z + .95, L - .5, 1.35, PT, max(2, round(L / 1.2)), 1); o.C(.1, L - .1, z + 2.32, z + 2.42, 0, .22, "Pintura", cor, .1)
        elif md == "vidro": o.janela(L / 2, z + .12, L - .3, hp - .28, PT, max(2, round(L / 1.25)), 2)
        elif md == "brise": o.janela(L / 2, z + .8, L - .6, 1.6, PT, max(2, round(L / 1.4)), 1); o.brise(z + .55, z + 2.6, cor)
        elif md == "ripas": [o.janela(u, z + .9, al, 1.3, PT, 2) for u in U]; o.brise(z + .3, z + 2.65, hx("9A6B43"), passo=.17, d=.16, vert=True) if L < 4 else [o.brise(z + .3, z + 2.65, hx("9A6B43"), u - al / 2 - .5, u - al / 2 - .05, .12, .14, True) for u in U]
        elif md == "arcos": [o.arco(u, z + .75, min(1.25, al), 1.05, BR, cor) for u in U]; o.C(0, L, z + .0, z + .1, 0, .10, "Pintura", cor, .2)
        elif md == "moldura": [o.janela(u, z + .95, min(1.5, al), 1.2, e["ferro"], 2, 1, cor) for u in U]; [o.C(0, L, q, q + .09, 0, .08, "Pintura", cor, .2) for q in (z + .02, z + hp - .2)]
        elif md == "veneziana": [o.W.vao(u, z + 1., 1.5, 1.2, "SM_Janela_Veneziana_150x120") if al >= 1.5 else o.janela(u, z + 1, al, 1.2) for u in U]; [o.floreira(u, z + .72, min(1.4, al)) for u in U[::2]]
        elif md in ("ferro", "bojo", "vidro_sac", "muro"):
            [o.W.vao(u, z + .12, 1.6, 2.15, "SM_PortaBalcao_160x215") if al >= 1.6 and i % 2 == 0 else o.janela(u, z + 1., min(1.4, al), 1.2, e["ferro"], 2) for i, u in enumerate(U)]; o.sacada(.15, L - .15, z, .9, {"vidro_sac": "vidro"}.get(md, md), {"muro": cor}.get(md, e["ferro"]))
        elif md == "cobogo": o.cobogo(L * .5 - .75, L * .5 + .75, z + .35, z + hp - .3, cor); [o.janela(u, z + 1., 1.2, 1.2, BR, 2) for u in (L * .5 - 1.75, L * .5 + 1.75) if .75 < u < L - .75]
        elif md == "basculante": [o.janela(u, z + 1.15, min(1.6, al), .95, (.3, .32, .34), 3, 3) for u in U]
        elif md == "redonda": [o.disco(u, z + 1.5, .55, 0, .06, "Pintura", cor, 26, .44) or o.disco(u, z + 1.5, .44, 0, .02, "Vidro", UM, 24) for u in U]; o.C(0, L, z, z + .08, 0, .07, "Pintura", cor, .2)
        elif md == "cega": o.painel(.0, L, z + .1, z + hp - .05, "Letreiro", cor, .08, junta=1.2)
        else: [o.W.vao(u, z + 1., 1.5, 1.2, e["jan"] % "150x120") if al >= 1.5 else o.janela(u, z + 1, al, 1.2) for u in U]
        z += hp
# ================================================================ comercio, tipo por tipo
def banco(o):
    c = o.est["forte"]; o.est["cor"] = hx("E9EAEA"); V = o.vagas(); po = len(V) // 2
    for i, u in enumerate(V):
        o.vitrine(u, [], i == po, parede=(.80, .83, .86)); z = o.k + .03
        if i != po:                                                   # caixas eletronicos
            for du in (-.85, 0, .85): a = u + du; q = -min(o.f, 2.) + .02; o.C(a - .34, a + .34, z, z + 1.75, q, q + .45, "Plastico", (.75, .77, .8)); o.C(a - .22, a + .22, z + 1.1, z + 1.45, q + .45, q + .46, "LuzPainel", (.5, .75, 1)); o.C(a - .26, a + .26, z + .82, z + .95, q + .45, q + .58, "Aluminio", (.4,) * 3); o.C(a - .34, a + .34, z + 1.75, z + 2.1, q, q + .5, "Letreiro", c)
        else: o.itens(u, [("Movel_Balcao", .3, 2.1, 0, .9)])
    o.painel(0, o.L, o.T - .55, o.T + .55, "Letreiro", c, .3, False, 1.5); o.texto(o.nome, o.L / 2, o.T, o.L * .7, .62, .3, BR); u = .35; o.C(u - .3, u + .3, o.k, o.H + .9, .02, .42, "Letreiro", c); o.C(u - .3, u + .3, o.H + .55, o.H + .62, .0, .44, "LuzLetreiro", BR); andares(o, "fita", hx("C9CDD0")); o.rampa(V[po] if V else o.L / 2, 1.0); o.numero()
def veiculos(o, moto=False):
    """salao aberto com os veiculos a vista, bandeirolas e refletores"""
    c = o.est["forte"]; o.est["cor"] = hx("EDEDE8"); k = o.k; larg = 3.3 if moto or o.L < 6 else 5.4; n = max(1, int((o.L - .5) / larg)); w = min((o.L - .5) / n - .35, 6.2); pr = min(o.f, 2.4) if moto else o.funda; M = ["SM_Moto_Naked_Parada", "SM_Moto_Trail_Parada", "SM_Moto_Scooter_Parada", "SM_Moto_Street_Parada", "SM_Moto_Cub_Parada"] if moto else ["SM_Carro_Sedan", "SM_Carro_Crossover", "SM_Carro_Hatch", "SM_Carro_PicapeDupla", "SM_Carro_SUVGrande", "SM_Carro_Compacto"]; T = [hx(q) for q in "C9CBCD 1B1C1E 7A1518 1D3557 F2F2F0 D9622B".split()]; o.r.shuffle(M)
    for i in range(n):
        u = o.L * (i + .5) / n; o.abre(u, w, 2.9, pr, parede=(.82, .83, .84))
        if moto: [o.inst(M[(i * 2 + j) % 5], *o.W.P(u + (j - .5) * 1.15, k + .03, -min(1.2, pr / 2)), o.W.yaw + PI / 2 + .35, 1, T[(i * 2 + j) % 6]) for j in range(2)]
        elif pr > 4.4: o.inst(M[i % 6], *o.W.P(u, k + .03, -pr / 2 + .1), o.W.yaw + PI / 2 - .12, 1, T[i % 6])
        else: o.inst(M[i % 6], *o.W.P(u, k + .03, -1.25), o.W.yaw + .02, 1, T[i % 6]) if w > 4.8 and pr >= 2.4 else None
    o.letreiro("caixa", c, BR, o.T - .55, .95); o.painel(0, o.L, o.T + .42, o.T + .55, "Aluminio", (.75,) * 3, .3, False); andares(o, "vidro" if len(o.pisos) < 3 else ["vidro", "fita"]); z = o.T + .7
    for i in range(int(o.L / .32)): u = .2 + .32 * i; q = [o.W.P(u, z - .12 * math.sin(PI * ((u / 3) % 1)), .42), o.W.P(u + .24, z - .12 * math.sin(PI * (((u + .24) / 3) % 1)), .42), o.W.P(u + .12, z - .42, .42)]; cc = (c, BR, hx("F2C230"))[i % 3]; o.m.face(q, "Lona", cc); o.m.face(q[::-1], "Lona", cc)
    o.numero()
def motos(o): veiculos(o, True)
def autopecas(o):
    a, p = hx("F2B705"), PT; o.est["cor"] = hx("E4E0D6")
    for i, u in enumerate(o.vagas()): o.abre(u, 3., 2.8, parede=(.62, .63, .64), chao=(.6,) * 3); o.itens(u, [("Movel_Balcao", 0, 1.1, 0, 1.2), ("Movel_Prateleira", -.9, 2.3, 0, 1.15), ("Movel_Prateleira", .5, 2.3, 0, 1.15)]); o.C(u - 1.5, u + 1.5, o.k + 2.55, o.k + 2.82, -.1, .06, "Galvanizado", (.6,) * 3)
    o.letreiro("caixa", p, a, o.T - .5, .85); n = int(o.L / .4); [o.prisma([(i * .4, o.T + .42), (i * .4 + .2, o.T + .42), (i * .4 + .38, o.T + .66), (i * .4 + .18, o.T + .66)], .0, .2, "Letreiro", a) for i in range(n)]
    u, z = o.L - 1.0, o.T + 1.75; P = [(u + (.62 if i % 4 < 2 else .48) * math.cos(i * PI / 20), z + (.62 if i % 4 < 2 else .48) * math.sin(i * PI / 20)) for i in range(40)]; andares(o, ["basculante", "cega"], hx("D8D4C8")); o.prisma(P, .1, .28, "Galvanizado", (.75,) * 3); o.disco(u, z, .2, .28, .30, "Escuro"); o.pneus(.45, 4); o.numero(o.L - .5)
def oficina(o):
    c = o.est["forte"]; o.est["cor"] = hx("DAD9D3"); n = max(1, int((o.L - .3) / 3.7)); M = ["SM_Carro_Hatch", "SM_Carro_Picape", "SM_Carro_Perua"]; w = min(3.6, o.L / n - .4)
    for i in range(n):
        u = o.L * (i + .5) / n; o.abre(u, w, 3.2, o.funda, "Concreto", (.72, .73, .74), (.7,) * 3); z = o.k + .03
        if o.funda > 4.6:
            [o.C(u + s * 1.32 - .12, u + s * 1.32 + .12, z, z + 2.9, -o.funda / 2 - .15, -o.funda / 2 + .15, "Esmalte", c) for s in (-1, 1)]; h = .95 if i % 2 == 0 else 0.; o.inst(M[i % 3], *o.W.P(u, z + h, -o.funda / 2 - .1), o.W.yaw + PI / 2, 1, (hx("9DA1A4"), hx("1D3557"), hx("F2F2F0"))[i % 3])
            if h: [o.C(u + s * .75 - .45, u + s * .75 + .45, z + .92, z + 1.0, -o.funda / 2 - .1 + e - .06, -o.funda / 2 - .1 + e + .06, "Esmalte", c) for s in (-1, 1) for e in (-.9, .9)]
        else: o.itens(u, [("Movel_Ferramentas", 0, o.f - .1, 0, 1.2)])
    n = int(o.L / .25); [o.C(i * .25, i * .25 + .25, o.T + .42 + .125 * j, o.T + .545 + .125 * j, 0, .16, "Letreiro", PT if (i + j) % 2 else BR) for i in range(n) for j in (0, 1)]; o.letreiro("caixa", c, BR, o.T - .28, .7); andares(o, ["basculante", "moldura"], CZ); o.pneus(.4, 5); o.pneus(o.L - .4, 3); o.numero(o.L - .6)
def surfe(o):
    """a loja se entra; aqui entram o letreiro ripado, as pranchas e a onda da parede de cima"""
    o.est["cor"] = hx("F3EFE4"); o.letreiro("ripa", None, BR, o.T - .5, 1.0); z = o.T + .75; h = o.H - o.T - .3; P = lambda a, f: [(o.L * i / 40, z + a + f * math.sin(i * .31 + a * 2) + .12 * math.sin(i * .8)) for i in range(41)]
    for a, c, d in ((h * .42, hx("9FD3D6"), .03), (h * .27, hx("3C9DAA"), .06), (h * .13, hx("0E5A6B"), .09)): q = P(a, .22); o.prisma([(0, z - .15), (o.L, z - .15)] + q[::-1], 0, d, "Pintura", c)
    for i, (u, c) in enumerate(((o.L * .16, "F2C230"), (o.L * .30, "E4572E"), (o.L * .84, "F7F3E8"))): H = 2.5; c = hx(c); b = z + h * .34; q = [(u + .27 * math.sin(PI * (t / 16)) ** .72 * s, b + H * t / 16) for s, R in ((1, range(17)), (-1, range(15, 0, -1))) for t in R]; o.prisma(q, .12, .20, "Vidrado", c); o.C(u - .012, u + .012, b + .1, b + H - .1, .2, .205, "Vidrado", BR)
    [o.janela(o.L * .57, o.T + 1. + 2.85 * k + (1.1 if k == 0 else .1), 2.6, 1.1, PT, 3) for k in range(1, len(o.pisos) - 1)]; o.luminaria(.35, 2.3); o.luminaria(o.L - .35, 2.3)
def moveis(o):
    o.est["cor"] = hx("D9CDBB"); T = [hx("E8DCC8"), hx("7C8B7A"), hx("B9866A")]
    for i, u in enumerate(o.vagas()):
        p = i == len(o.vagas()) // 2; o.vitrine(u, [("Movel_Sofa", 0, 1.7, 0, 1.1), ("Movel_Pendente", -.8, 1.2, 0, 1.)] if not p else [("Movel_Quadro", 0, o.f - .05, 0, 1.2)], p, "Porcelanato", T[i % 3]); [o.C(u + s * 1.35 - .12, u + s * 1.35 + .12, o.k + .1, o.k + 2.75, -.42, -.3, "Lona", hx("EDE4D3")) for s in (-1, 1)] if not p else None
    o.letreiro("moldura", hx("3A2C22"), hx("E9C98B"), o.T - .5, .85); o.marquise(o.T + .4, .8, hx("3A2C22"), .12, tirante=False); andares(o, "ripas"); o.vaso(.35); o.vaso(o.L - .35); o.numero()
def barbearia(o):
    o.est["cor"] = hx("2C2F31"); V = o.vagas(3.3)
    for i, u in enumerate(V): o.vitrine(u, [("Movel_CadeiraSalao", -.6, 1.4, PI, 1.), ("Movel_CadeiraSalao", .7, 1.4, PI, 1.), ("Movel_Espelho", -.6, o.f - .1, 0, 1.), ("Movel_Espelho", .7, o.f - .1, 0, 1.)], i == 0, parede=(.35, .13, .10))
    n = int(o.L / .2); [o.C(i * .2, i * .2 + .2, o.k + .2 * j, o.k + .2 * j + .2, 0, .03, "Azulejo", BR if (i + j) % 2 else PT, furos=True) for i in range(n) for j in range(4)]; o.letreiro("moldura", PT, hx("E9C98B"), o.T - .45, .8); o.toldo(.2, o.L - .2, o.T - .5, .9, hx("8E1B1B"), BR); o.bandeira(o.L - .3, o.T + .7, hx("8E1B1B"))
    for u in (o.L - .28,):                                             # poste de barbeiro: listras em helice
        for i in range(60):
            t = i / 60; a0 = t * 6 * PI; 
            for j, c in enumerate((hx("B5282A"), BR, hx("1D3557"), BR)): q = [o.W.P(u + .10 * math.cos(a0 + (j + e) * PI / 2), o.k + 1.25 + (t + f / 60) * .95, .2 + .10 * math.sin(a0 + (j + e) * PI / 2)) for e, f in ((0, 0), (1, 0), (1, 1), (0, 1))]; o.m.face(q, "Vidrado", c); o.m.face(q[::-1], "Vidrado", c)
        [o.m.lathe([(0, 0), (.13, 0), (.13, .07), (.05, .12), (0, .12)], "Galvanizado", (.85,) * 3, 16, o.W.P(u, z, .2)) for z in (o.k + 1.16, o.k + 2.2)]; o.C(u - .03, u + .03, o.k + 1.6, o.k + 1.7, 0, .12, "Galvanizado")
    andares(o, "arcos", hx("C9A15A")); o.numero(.6)
def farmacia(o):
    o.est["cor"] = hx("F1F3F4"); c = hx("0B3C7D"); o.letreiro("caixa", c, BR, o.T - .5, 1.); o.faixas(o.T + .5, o.T + .66, [hx("D9222A")], d=.24); o.bandeira(.4, o.T + .85, hx("22A05A"), .95, .95, "cruz"); andares(o, ["moldura", "vidro_sac", "moldura"], hx("C6D2DC")); [o.C(x - .2, x + .2, o.T + .7, o.H, 0, .16, "Pintura", c) for x in (.2, o.L - .2)]; o.rampa(o.L * .5, 1.)
def academia(o):
    v, p = hx("B6E33B"), PT; o.est["cor"] = hx("2A2C2E"); V = o.vagas()
    for i, u in enumerate(V):
        o.vitrine(u, [], i == len(V) // 2, "Borracha", (.12, .12, .13), (.08,) * 3); z = o.k + .03
        if i != len(V) // 2:                                          # esteiras
            for du in (-.75, .55): a = u + du; o.C(a - .32, a + .32, z + .08, z + .2, -2.0, -.55, "Borracha", (.03,) * 3); [o.tubo([(a + s * .3, z + .2, -.75), (a + s * .3, z + 1.2, -.6)], .025, "Galvanizado", (.6,) * 3) for s in (-1, 1)]; o.C(a - .3, a + .3, z + 1.18, z + 1.42, -.66, -.6, "Plastico", (.05,) * 3)
    o.letreiro("bloco", None, v, o.T - .15, .85); [o.prisma([(a, o.T + .9), (a + .3, o.T + .9), (a + 1.3, o.H), (a + 1.0, o.H)], 0, .05, "Letreiro", v) for a in (.2, .8)]; andares(o, ["vidro", "vidro"]); u, z = o.L - 1.9, o.T + .92; o.tubo([(u - .9, z, .35), (u + .9, z, .35)], .05, "Galvanizado", (.8,) * 3, 12)
    for s in (-1, 1): [o.tubo([(u + s * e, z, .35), (u + s * (e + .11), z, .35)], q, "Borracha", (.03,) * 3, 22) for e, q in ((.48, .34), (.62, .27))]
    o.numero()
def bombeiro(o):
    v = hx("B01E1E"); o.est["cor"] = hx("EFEAE0"); V = o.vagas(3.3)
    for i, u in enumerate(V): o.vitrine(u, [("Movel_Balcao", 0, 1.8, 0, .9)] if i else [("Movel_Quadro", 0, o.f - .05, 0, 1.3)], i == 0)
    o.painel(0, o.L, o.k, o.T - .55, "Tijolo", (.95, .62, .55), .05); o.letreiro("caixa", v, hx("F6D34A"), o.T - .5, .85); andares(o, "moldura", v); [o.tubo([(o.L - .7 + d, o.T + .5, .22), (o.L - .7 + d, o.H + .4, .22)], .025, "MetalPintado", v) for d in (0, .42)]; [o.tubo([(o.L - .7, z, .22), (o.L - .28, z, .22)], .017, "MetalPintado", v, 6) for z in np.arange(o.T + .7, o.H + .3, .3)]
    u = .3; o.m.lathe([(0, 0), (.085, 0), (.09, .42), (.05, .5), (.02, .52), (.02, .6), (0, .6)], "Vidrado", v, 16, o.W.P(u, o.k + .95, .12)); o.numero()
def autoescola(o):
    a = hx("F4B400"); o.est["cor"] = hx("F1EFE8"); V = o.vagas(3.2)
    for i, u in enumerate(V): o.vitrine(u, [("Movel_Balcao", 0, 1.7, 0, .9), ("Movel_Quadro", -.5, o.f - .05, 0, 1.)], i == 0)
    o.painel(0, o.L, o.T - .55, o.T + .75, "Letreiro", a, .14, False); o.texto(o.nome, o.L / 2, o.T + .15, o.L * .84, .5, .14, PT); n = int(o.L / .5); [o.prisma([(i * .5, o.T + .62), (i * .5 + .25, o.T + .62), (i * .5 + .42, o.T + .75), (i * .5 + .17, o.T + .75)], .14, .15, "Letreiro", PT) for i in range(n)]; andares(o, ["moldura", "fita"], a); z = o.H - .75
    if len(o.pisos) > 2: u = o.L - .8; o.prisma([(u + .5 * math.cos(PI / 8 + i * PI / 4), o.T + 2.6 + .5 * math.sin(PI / 8 + i * PI / 4)) for i in range(8)], .12, .2, "Placa", hx("B5141A")); o.texto("PARE", u, o.T + 2.6, .7, .24, .2, BR, "Placa", .01)
    for u in (.35, .75): o.m.lathe([(.16, 0), (.16, .03), (.11, .03), (.03, .5), (0, .5)], "Plastico", hx("E8590C"), 14, o.W.P(u, o.k, .3)); o.m.lathe([(.078, .2), (.058, .32)], "Placa", BR, 14, o.W.P(u, o.k + .001, .3))
    o.numero()
def boteco(o):
    v = hx("7A2E1D"); o.est["cor"] = hx("E7D2A4"); V = o.vagas(3.2)
    for i, u in enumerate(V): o.abre(u, 3., 2.8, piso="Ladrilho", parede=(.80, .74, .58)); o.itens(u, [("Movel_BalcaoBar", 0, 1.5, 0, 1.), ("Movel_Banqueta", -.6, .8, 0, 1.), ("Movel_Banqueta", .1, .8, 0, 1.), ("Movel_Garrafas", 0, o.f - .15, 0, 1.05)] if i % 2 == 0 else [("Movel_MesaRest", 0, 1.1, 0, 1.), ("Movel_Geladeira", -1., o.f - .4, 0, 1.)]); o.C(u - 1.5, u + 1.5, o.k + 2.5, o.k + 2.82, -.12, .08, "Galvanizado", (.55,) * 3)
    o.painel(0, o.L, o.k, o.k + 1.15, "Azulejo", hx("7FB3C8"), .03); o.C(.3, o.L - .3, o.T + .22, o.T + .98, .92, .97, "Letreiro", hx("F4EBD2")); o.texto(o.nome, o.L / 2, o.T + .6, (o.L - .6) * .9, .42, .97, v); o.toldo(.15, o.L - .15, o.T - .5, 1.2, v, hx("F4EBD2")); andares(o, ["ferro", "veneziana"], v); u = o.L - .4; o.C(u - .3, u + .3, o.k, o.k + .95, .28, .33, "Madeira", (.6, .5, .4)); o.C(u - .25, u + .25, o.k + .2, o.k + .9, .33, .335, "Placa", (.03, .05, .04)); o.obst.append((*o.W.P(u, 0, .3)[:2], .5)); o.numero(.6)
def restaurante(o):
    o.est["cor"] = hx("E9D9B8"); v = hx("7A2E1D"); o.letreiro("ripa", None, hx("F4E3BE"), o.T - .5, .9); o.prisma([(0, o.T + .55), (o.L, o.T + .55), (o.L, o.T + .62), (0, o.T + .62)], 0, 1.0, "Telha", UM); n = int(o.L / .24); [o.tubo([(i * .24 + .12, o.T + .98, .02), (i * .24 + .12, o.T + .58, 1.0)], .085, "Telha", UM, 6) for i in range(n)]; andares(o, "arcos", v); [o.luminaria(u, 2.45) for u in (.3, o.L - .3)]; [o.vaso(u, .3, .5, hx("A0522D")) for u in (.35, o.L - .35)]; o.numero(.7, 2.0)
def igreja(o):
    c = hx("F4F1EA"); o.est["cor"] = c; A = hx("2B4C7E"); u = o.L / 2; o.vitrine(u, [("Movel_Quadro", 0, o.f - .05, 0, .8)], True, piso="PisoMadeira", parede=(.7, .62, .5)); [o.arco(q, o.k + .9, 1.1, 1.3, BR, A, "Vidrado") for q in (u - 2.5, u + 2.5) if .8 < q < o.L - .8]
    [o.C(q - .22, q + .22, o.k, o.H + .1, 0, .28, "Pintura", c, .15) for q in (.25, u - 1.9, u + 1.9, o.L - .25) if q > .2 and q < o.L - .2]; o.C(.5, o.L - .5, o.T - .42, o.T + .4, .28, .34, "Pintura", BR); o.texto(o.nome, u, o.T, (o.L - 1) * .86, .5, .34, A, esp=.05); z = o.T + .55
    while z + 2.4 < o.H + .6: [o.arco(q, z + .2, .9, 1.35, BR, A) for q in (u - 2.7, u, u + 2.7) if .7 < q < o.L - .7]; z += 2.85
    o.frontao([(0, .75), (.5, 2.9), (1, .75)], c, filete=A); o.disco(u, o.H + 1.35, .5, .1, .16, "Vidrado", hx("D9A520"), 26, .4); o.disco(u, o.H + 1.35, .4, .1, .14, "Vidro", UM, 24); [o.C(u - a, u + a, o.H + b, o.H + d, -.02, .06, "LuzLetreiro", BR) for a, b, d in ((.05, 2.95, 3.9), (.3, 3.45, 3.56))]; o.numero()
def construcao(o):
    c = hx("E8590C"); o.est["cor"] = hx("EDEBE4"); V = o.vagas(3.2)
    for i, u in enumerate(V):
        q = ([("Movel_Ferramentas", 0, o.f - .1, 0, 1.2), ("Movel_Balcao", 0, 1.3, 0, 1.)], [("Movel_Tintas", -.7, 2.1, 0, 1.), ("Movel_Tintas", .75, 2.1, 0, 1.)], [("Movel_Sacaria", -.5, 1.5, 0, 1.1)])[i % 3]; o.vitrine(u, q, True) if i % 3 == 0 else o.vitrine(u, q)
    o.painel(0, o.L, o.T - .55, o.T + .7, "Letreiro", c, .25, False, 2.); o.texto(o.nome, o.L / 2, o.T + .07, o.L * .86, .55, .25, BR); z = o.T + .9; andares(o, ["fita", "cega"], hx("C9C4B8")); u = .5
    [o.tubo([(u + .13 * (i % 3), o.k + .05, .15 + .12 * (i // 3)), (u + .13 * (i % 3), o.k + 2.3 + .1 * (i % 4), .06 + .12 * (i // 3))], .045, "Plastico", (hx("8A5A2B"), BR, hx("8E9396"))[i % 3], 10) for i in range(6)]; o.obst.append((*o.W.P(u, 0, .2)[:2], .5)); o.numero()
def decoracao(o):
    o.est["cor"] = hx("EFE6D8"); c = hx("4B3A5A"); V = o.vagas(3.2)
    for i, u in enumerate(V):
        o.vitrine(u, [("Movel_Pendente", 0, 1.2, 0, 1.), ("Movel_Quadro", -.4, o.f - .05, 0, 1.1)], i == 0, parede=(.72, .66, .74)); n = 14
        if i: [o.tubo([(u - 1.4 + .2 * j, o.k + .06, -.75 - .05 * (j % 2)), (u - 1.4 + .2 * j, o.k + 2.75, -.75 - .05 * (j % 2))], .075, "Lona", (hx("C9A2B8"), hx("E6DCCB"), hx("8FA7B5"))[(j // 5) % 3], 8) for j in range(n)]
    [o.m.lathe([(0, 0), (.2, 0), (.2, .1), (.14, .16), (.12, 2.9), (.2, 3.0), (.2, 3.1), (0, 3.1)], "Pintura", BR, 18, o.W.P(u, o.k, .24)) for u in (.25, o.L - .25)]; o.letreiro("moldura", c, hx("EBD9A8"), o.T - .82, .72); o.frontao([(0, .55), (.12, .55), (.2, .85), (.38, .95), (.5, 1.45), (.62, .95), (.8, .85), (.88, .55), (1, .55)], hx("EFE6D8"), filete=BR); andares(o, "bojo", BR); o.numero()
def chocolate(o):
    c, d = hx("3B1F14"), hx("C8944B"); o.est["cor"] = hx("F0E2CF"); V = o.vagas(3.)
    for i, u in enumerate(V or [o.L / 2]): o.vitrine(u, [("Movel_Prateleira", -.85, 2.2, 0, .95), ("Movel_Prateleira", .4, 2.2, 0, .95), ("Movel_Balcao", -.2, 1.1, 0, .8)], i == 0, piso="PisoMadeira", parede=(.42, .25, .16))
    o.letreiro("caixa", c, d, o.T - .45, .8); o.toldo(.15, o.L - .15, o.T - .5, .9, c, d); andares(o, "redonda", d); u, z = o.L / 2, o.T + 1.5 + (2.85 if len(o.pisos) > 2 else 0); [o.bola(q, o.T + .52, .22, .12, "Vidrado", k, 14) for q, k in zip(np.linspace(.5, o.L - .5, 7), (c, d, hx("7A2E1D"), BR, hx("7A2E1D"), d, c))]; o.numero()
def festas(o):
    K = [hx(q) for q in "E4417A F2C230 3BB0C9 7B4FA3 F26B38".split()]; o.est["cor"] = hx("FBF3EA"); V = o.vagas(3.2); u0 = V[0]
    for i, u in enumerate(V): o.vitrine(u, [("Movel_Prateleira", -.7, 2.2, 0, 1.), ("Movel_Prateleira", .7, 2.2, 0, 1.)] if i else [("Movel_Balcao", .3, 1.8, 0, .8)], i == 0, parede=(.93, .80, .84))
    for i in range(38): t = i / 37; a = PI * t; q = (u0 + 1.75 * math.cos(a), o.k + (1.9 * t * 2 if t < .5 else 1.9 * (1 - t) * 2) * .0 + 1.7 + 1.35 * math.sin(a)); [o.bola(q[0] + .10 * math.cos(i * 2.1 + j), q[1] + .10 * math.sin(i * 1.7 + j), .18 + .09 * (j % 2), .125 + .03 * ((i + j) % 3), "Vidrado", K[(i + j) % 5], 9) for j in range(2)]
    [o.bola(u0 + s * 1.75, o.k + .15 + .2 * j, .2, .13, "Vidrado", K[(j + (s > 0)) % 5], 9) for s in (-1, 1) for j in range(8)]; o.letreiro("caixa", K[3], BR, o.T - .38, .72); o.faixas(o.T + .4, o.T + .7, K, d=.05); andares(o, "moldura", K[0]); o.numero()
def clinica(o):
    v = hx("2F8F83"); o.est["cor"] = hx("F6F8F7"); V = o.vagas(3.1) or [o.L / 2]
    if o.L >= 3.3: [o.vitrine(u, [("Movel_Sofa", 0, 1.8, 0, .9), ("Movel_Balcao", .4, 2.3, 0, .8)], i == 0) or [o.C(u - 1.45, u + 1.45, o.k + 1. + .13 * j, o.k + 1.07 + .13 * j, -.05, -.045, "Vidrado", BR) for j in range(5) if i] for i, u in enumerate(V)]
    else: o.porta(o.L / 2, "SM_Porta_Ferro_90x215", BR)
    o.painel(0, o.L, o.T - .5, o.T + .3, "Letreiro", BR, .12, False); o.texto(o.nome, o.L / 2 + .2, o.T - .1, o.L * .72, .4, .12, v); [o.C(.12, .5, o.T - .16, o.T - .04, .12, .16, "LuzLetreiro", v), o.C(.25, .37, o.T - .29, o.T + .09, .12, .16, "LuzLetreiro", v)]; o.painel(0, o.L, o.T + .3, o.T + .38, "Letreiro", v, .2, False); andares(o, ["ripas", "fita"], v); o.vaso(.3, cor=BR) if o.L > 4 else None; o.numero()
def grafica(o):
    K = [hx("00A0D6"), hx("D6187E"), hx("F6D600"), PT]; o.est["cor"] = BR; V = o.vagas(3.2) or [o.L / 2]
    for i, u in enumerate(V): o.vitrine(u, [("Movel_Quadro", -.6, o.f - .05, 0, 1.1), ("Movel_Quadro", .6, o.f - .05, 0, 1.1), ("Movel_Balcao", 0, 1.4, 0, .9)], i == 0)
    w = o.L / 4; [o.C(w * i, w * (i + 1), o.T + .38, o.T + .62, 0, .18, "Letreiro", K[i]) for i in range(4)]; o.letreiro("caixa", BR, PT, o.T - .45, .8); andares(o, "fita", K[0]); [o.disco(o.L - .9 + .22 * math.cos(a), o.H - .15 + .22 * math.sin(a), .3, .08 + .01 * i, .1 + .012 * i, "Vidrado", K[i]) for i, a in enumerate((PI / 2, PI * 7 / 6, -PI / 6))]; o.numero()
def eletronica(o):
    c = hx("123B5D"); o.est["cor"] = hx("DDE3E6"); V = o.vagas(3.2) or [o.L / 2]
    for i, u in enumerate(V):
        o.vitrine(u, [("Movel_Balcao", 0, 1.5, 0, .95)], i == 0, parede=(.55, .62, .68)); q = -o.f + .03
        for a in (-1.0, 0, 1.0): [o.C(u + a - .32, u + a + .32, o.k + z, o.k + z + .4, q, q + .06, "Plastico", (.03,) * 3) or o.C(u + a - .29, u + a + .29, o.k + z + .03, o.k + z + .37, q + .06, q + .065, "LuzPainel", (.25, .6, .9)) for z in (1.15, 1.75)]
    o.letreiro("moldura", c, hx("5FD0F0"), o.T - .5, .8); andares(o, "fita", c); [o.C(0, o.L, z, z + .04, .0, .06, "LuzLetreiro", hx("5FD0F0")) for z in (o.T + .42, o.H + .25)]; o.numero()
def industria(o):
    c = o.est["forte"]; o.est["cor"] = hx("C9CED0"); n = max(1, int(o.L / .16)); [o.C(o.L * i / n, o.L * i / n + .08, o.T + .1, o.H + .1, 0, .06, "MetalPintado", hx("B9C2C6"), furos=True) for i in range(n)]; V = o.vagas(3.8); [o.rolo(u, 3.0, c) if i % 2 == 0 else o.janela(u, o.k + 1.1, 2.2, 1.3, (.3,) * 3, 3, 2) for i, u in enumerate(V)]
    u = o.L - .7; o.porta(u, cor=c) if not any(abs(u - v) < 2.1 for v in V) else None; [o.tubo([(v + s * 1.65, o.k, .25), (v + s * 1.65, o.k + .9, .25)], .06, "MetalPintado", hx("F2B705"), 10) for v in V[::2] for s in (-1, 1)]; q = max(2, round(o.L / 4)); P = [(0, .3)]
    for i in range(q): P += [(i / q, 1.3), ((i + 1) / q, .3)]
    o.frontao(P, hx("B9C2C6"), mat="MetalPintado", filete=c); o.letreiro("bloco", None, c, o.T + .35, .9, .5, min(o.L - .5, 12)); andares(o, "basculante") if len(o.pisos) > 1 and False else None; o.C(0, o.L, o.T - .1, o.T + .1, 0, .09, "Pintura", c); o.numero()
def roupas(o):
    o.est["cor"] = hx("ECE7E1"); V = o.vagas(3.2) or [o.L / 2]
    for i, u in enumerate(V): o.vitrine(u, [("Movel_Manequim", -.8, .8, 0, 1.), ("Movel_Manequim", .8, .8, 0, 1.), ("Movel_Arara", 0, 2., 0, 1.)] if i else [("Movel_MesaCamisas", .4, 1.7, 0, .9)], i == 0, parede=(.88, .84, .80))
    o.C(0, .3, o.k, o.T + .5, 0, .35, "Porcelanato", UM); o.C(o.L - .3, o.L, o.k, o.T + .5, 0, .35, "Porcelanato", UM); o.C(0, o.L, o.T - .5, o.T + .5, 0, .35, "Porcelanato", UM); o.texto(o.nome, o.L / 2, o.T, o.L * .72, .45, .35, PT, esp=.06); andares(o, "moldura", PT); o.numero()
def escritorio(o):
    o.est["cor"] = hx("D5D2CB"); V = o.vagas(3.3) or [o.L / 2]; o.painel(0, o.L, o.k, o.T + .3, "Granito", (1.6, 1.55, 1.5), .06, junta=1.2); [o.vitrine(u, [("Movel_Balcao", 0, 1.9, 0, .9), ("Movel_Quadro", 0, o.f - .05, 0, 1.)], i == 0) for i, u in enumerate(V)]; o.marquise(o.T - .5, 1.1, PT, .14); o.letreiro("bloco", None, BR if False else PT, o.T - .3, .55, .5, o.L - .5); andares(o, "brise", hx("8E9396")); [o.vaso(u, cor=PT) for u in (.3, o.L - .3)]; o.numero()
def posto(o):
    c = o.est["forte"]; o.est["cor"] = BR; n = max(1, int(o.L / 4.2)); w = o.L / n - .5
    for i in range(n):
        u = o.L * (i + .5) / n; o.abre(u, w, 3.1, o.funda, "Concreto", (.85, .86, .86), (.8,) * 3); z = o.k + .03
        for v in (1.0,): a = u; o.C(a - .75, a + .75, z, z + .16, -v - .35, -v + .35, "Concreto", (.9, .85, .3)); o.C(a - .36, a + .36, z + .16, z + 1.75, -v - .22, -v + .22, "Vidrado", c); o.C(a - .28, a + .28, z + 1.15, z + 1.5, -v + .22, -v + .23, "LuzPainel", (.6, .9, .7)); [o.tubo([(a + s * .37, z + 1.2, -v), (a + s * .5, z + .7, -v + .1), (a + s * .42, z + .5, -v + .15), (a + s * .38, z + 1.0, -v + .2)], .016, "Borracha", PT, 6) for s in (-1, 1)]
    o.painel(0, o.L, o.T - .5, o.T + .5, "Letreiro", c, .9, False); o.C(0, o.L, o.T - .54, o.T - .5, 0, .9, "LuzPainel", (1, 1, 1)); o.texto(o.nome, o.L / 2, o.T, o.L * .8, .5, .9, BR); andares(o, "fita", c); o.numero()
# sem nome publicado: nada de inventar empresa
def fechada(o):
    c = o.est["rolo"]; V = o.vagas(3.35) or [o.L / 2]; [o.rolo(u, 3.0 if o.L > 3.4 else 2.4, c) for u in V]; o.painel(0, o.L, o.k, o.k + .9, o.r.choice(("Azulejo", "Pastilha", "Granito")), o.est["base"], .03); o.marquise(o.T - .1, .8, o.est["friso"], .16, tirante=False); andares(o, o.andar, o.est["friso"])
def alugase(o):
    V = o.vagas(3.2) or [o.L / 2]
    for i, u in enumerate(V): o.vitrine(u, [], i == 0, teto=None, parede=(.7, .69, .66), chao=(.6,) * 3) if o.L > 3.4 else o.rolo(u, 2.4); o.C(u - .6, u + .6, o.k + 1.2, o.k + 1.9, -.03, -.02, "Placa", BR) if i % 2 == 0 else None; o.texto("ALUGA-SE", u, o.k + 1.55, 1.0, .26, -.02, hx("B5141A"), "Placa", .005) if i % 2 == 0 else None
    o.C(.2, o.L - .2, o.T - .45, o.T + .2, 0, .12, "Letreiro", o.est["friso"]); andares(o, o.andar, o.est["friso"])
def antiga(o):
    n = max(1, int((o.L - .3) / 1.9)); o.est["cor"] = o.r.choice([hx(q) for q in ("D9B26A", "A9B7A8", "D7A98C", "B9C7C9")]); b = BR
    for i in range(n): u = o.L * (i + .5) / n; o.soleira(u); o.W.vao(u, o.k + .02, .95, 2.35, "SM_Portao_Lambril_095", hx("3B4A3F")); o.disco(u, o.k + 2.37, .62, 0, .06, "Pintura", b, 16, .48, 0, PI); o.disco(u, o.k + 2.37, .48, 0, .015, "Vidro", UM, 16, 0, 0, PI); [o.C(u + s * .55 - .06, u + s * .55 + .06, o.k, o.k + 2.37, 0, .06, "Pintura", b) for s in (-1, 1)]
    o.C(0, o.L, o.T - .15, o.T + .02, 0, .16, "Pintura", b, .2); o.frontao([(0, .5), (.08, .9), (.3, .9), (.36, 1.25), (.5, 1.5), (.64, 1.25), (.7, .9), (.92, .9), (1, .5)], o.est["cor"], filete=b); andares(o, o.r.choice(("arcos", "moldura", "ferro")), b)
def tijolo(o):
    """loja de tijolo aparente com esquadria preta de fabrica"""
    o.est["cor"] = hx("E9E4DA"); V = o.vagas(3.4) or [o.L / 2]; o.painel(0, o.L, o.k - .2, o.H, "Tijolo", (1, .95, .9), .05)
    for i, u in enumerate(V): (o.janela(u, o.k + .5, 2.8, 2.3, PT, 4, 3) if i % 2 else o.rolo(u, 3.0 if o.L > 3.4 else 2.4, PT))
    o.C(0, o.L, o.T - .35, o.T - .05, 0, .12, "MetalPintado", PT); [o.luminaria(q, 2.9, PT) for q in np.linspace(.3, o.L - .3, len(V) + 1)]
    z = o.T
    for hp in o.pisos[1:]: n = max(1, int(o.L / 3)); [o.janela(o.L * (i + .5) / n, z + .6, min(2.1, o.L / n - .6), 1.8, PT, 3, 3) for i in range(n)]; z += hp
def galeria(o):
    """entrada de sobreloja no meio, portinhas dos lados e toldo por vao"""
    o.est["cor"] = o.r.choice([hx(q) for q in ("DCE3DA", "EADBC8", "D3DAE0")]); c = o.est["forte"]; u = o.L / 2; o.porta(u, "SM_Portao_Lambril_095", c, o.k); o.C(u - .75, u - .6, o.k, o.H, 0, .12, "Pastilha", c); o.C(u + .6, u + .75, o.k, o.H, 0, .12, "Pastilha", c); w = u - .9
    for a in (.15 + w / 2 - .1, o.L - .05 - w / 2): (o.rolo(a, 3.0 if w > 3.15 else 2.4, o.est["rolo"]), o.toldo(a - min(w, 3.2) / 2, a + min(w, 3.2) / 2, 3.35 + o.k, .8, c, BR, .35)) if w > 2.5 else o.janela(a, o.k + 1.0, max(.5, w - .5), 1.3, PT, 2, 2)
    z = o.T
    for hp in o.pisos[1:]: o.janela(u, z + .5, .9, 1.9, PT, 1, 4); [o.janela(a, z + .95, min(1.8, w - .4), 1.2, BR, 2, mold=c) for a in (.05 + w / 2, o.L - .05 - w / 2) if w > 1.2]; z += hp
def placas(o):
    """revestimento de placas claras com pele de ripas metalicas em cima"""
    c = o.r.choice((hx("5F6B70"), hx("8A5A3C"), hx("3C5A52"))); o.est["cor"] = hx("E3E4E2"); V = o.vagas(3.5) or [o.L / 2]; o.painel(0, o.L, o.k, o.T - .1, "Letreiro", hx("CFD2D1"), .05, junta=1.1); [o.rolo(u, 3.0 if o.L > 3.4 else 2.4, c) for u in V]; o.marquise(o.T - .1, .6, c, .14, tirante=False); z = o.T
    for hp in o.pisos[1:]: o.janela(o.L / 2, z + .5, o.L - .8, 1.9, PT, max(2, round(o.L / 1.4))); z += hp
    o.brise(o.T + .15, o.H + .2, c, passo=.28, d=.26, vert=True) if len(o.pisos) > 1 else None
TIPOS = {"Banco": banco, "Venda de veículos": veiculos, "Autopeças": autopecas, "Serviço automotivo": oficina, "Artigos esportivos": surfe, "Serviço para casa": moveis, "Beleza e cuidados": barbearia, "Farmácia": farmacia, "Academia": academia, "Escola": bombeiro, "Curso": autoescola, "Bar": boteco, "Restaurante": restaurante, "Igreja": igreja, "Casa e construção": construcao, "Lanches e doces": chocolate, "Loja especializada": festas, "Clínica especializada": clinica, "Gráfica": grafica, "Assistência técnica": eletronica, "Atacado": industria, "Loja": industria, "Roupas e acessórios": industria, "Serviço profissional": escritorio, "Posto de combustível": posto}
NOMES = {"Guru Motos": motos, "Nova Decorações Osasco": decoracao}
# ================================================================ casas, modelo por modelo
def garagem(o, u, w=3.0, cor=None): o.W.vao(u, o.nivel(u) + .02, w, 2.35 if w > 1 else 2.35, f"SM_Portao_{o.r.choice(('Lambril', 'Ripado'))}_300", cor or o.est["ferro"])
def lados(o, fgar=True):
    """posicoes de garagem, porta e janela no terreo"""
    e = o.r.random() < .5; L = o.L; return (1.8, L - .8, 1) if e else (L - 1.8, .8, -1)
def casa_platibanda(o):
    b = BR; L = o.L; o.est["cor"] = o.r.choice([hx(q) for q in ("E3C9A8", "B9C7C9", "D7A98C", "D8DCCB")]); u = .85; o.porta(u, "SM_Porta_Madeira_90x215"); n = max(1, int((L - 1.7) / 1.9)); [o.janela(1.7 + (L - 1.9) * (i + .5) / n, o.k + .95, 1.0, 1.5, hx("3B4A3F"), 2, 3, b) for i in range(n)]; o.painel(0, L, o.k, o.k + .55, "Reboco", (.8, .76, .7), .05); [o.C(x - .16, x + .16, o.k, o.H, 0, .07, "Pintura", b) for x in (.16, L - .16)]; andares(o, "moldura", b); o.C(0, L, o.H - .28, o.H - .14, 0, .14, "Pintura", b); o.frontao([(0, .55), (.1, .55), (.1, .8), (.35, .8), (.42, 1.15), (.58, 1.15), (.65, .8), (.9, .8), (.9, .55), (1, .55)], o.est["cor"], filete=b); o.disco(L / 2, o.H + .75, .2, .12, .16, "Pintura", b, 18, .13)
def casa_arcos(o):
    L = o.L; b = hx("F3F0EA"); o.est["cor"] = b; n = max(1, int((L - .4) / 2.3)); w = min(1.7, (L - .4) / n - .4)
    for i in range(n): u = L * (i + .5) / n; o.abre(u, w, 1.95, 1.5, "Ladrilho", (.86, .80, .70), teto=None); o.prisma([(u - w / 2 - .02, o.k + 1.92), *[(u + (w / 2 - .01) * math.cos(a), o.k + 1.9 + (.35) * math.sin(a)) for a in np.linspace(PI, 0, 15)], (u + w / 2 + .02, o.k + 1.92), (u + w / 2 + .14, o.k + 1.9), *[(u + (w / 2 + .14) * math.cos(a), o.k + 1.9 + .5 * math.sin(a)) for a in np.linspace(0, PI, 15)], (u - w / 2 - .14, o.k + 1.9)], 0, .07, "Tijolo", UM); q = -min(1.5, o.f) + .02; (o.C(u - .45, u + .45, o.k + .03, o.k + 2.1, q, q + .05, "Madeira", (.6, .45, .35)) if i == 0 else o.C(u - .6, u + .6, o.k + 1., o.k + 1.9, q, q + .04, "Vidro"))
    [o.C(L * i / n - .14, L * i / n + .14, o.k, o.k + .5, 0, .12, "Tijolo", UM) for i in range(1, n)]; andares(o, "veneziana", hx("8A4B36")); [o.vaso(u, .25, .4, hx("A0522D")) for u in (.3, L - .3)]
def casa_geminada(o):
    L = o.L; A, B = o.r.sample([hx(q) for q in ("E9D8A6", "9FB3BD", "D9A38C", "BFD0B6", "EFE3D0")], 2); o.est["cor"] = A; h = L / 2; o.painel(h, L, o.k - .3, o.H, "Pintura", B, .03); o.C(h - .06, h + .06, o.k, o.H + .6, 0, .12, "Pintura", BR)
    for a, c in ((0, 1), (h, 0)):
        if h > 4.1: garagem(o, a + 1.75); o.porta(a + 3.75 if h > 4.4 else a + h - .55, "SM_Porta_Ferro_90x215", o.est["ferro"]) if h > 4.4 else None
        else: o.porta(a + .75); o.janela(a + h - .95, o.k + 1.05, 1.1, 1.1, o.est["ferro"]) if h > 2.6 else None
        z = o.T
        for hp in o.pisos[1:]: o.janela(a + h / 2, z + .14, min(1.9, h - .7), 2.1, BR, 2); o.sacada(a + .12, a + h - .12, z, .85, "bojo", (PT, BR)[c]); z += hp
def casa_moderna(o):
    L = o.L; o.est["cor"] = hx("EDEBE6"); g, p, s = lados(o); w = L * .58; a = 0 if s > 0 else L - w; o.W.vao(g, o.nivel(g) + .02, 3., 2.35, "SM_Portao_Ripado_300", hx("6B4A2F")) if L > 4.6 else None; o.porta(p, "SM_Porta_Madeira_90x215"); z = o.T
    for i, hp in enumerate(o.pisos[1:]):
        x = a if i % 2 == 0 else L - w - a; y = x + w; [o.C(*q, 0, .65, "Pintura", hx("33373A"), .05) for q in ((x, y, z, z + .16), (x, y, z + hp - .2, z + hp - .04), (x, x + .16, z + .16, z + hp - .2), (y - .16, y, z + .16, z + hp - .2))]; o.janela((x + y) / 2, z + .2, w - .5, hp - .5, PT, max(2, round(w / 1.3))); v0, v1 = (y + .1, L - .1) if x < L - y else (.1, x - .1); [o.C(k, k + .07, z + .05, z + hp - .05, 0, .07, "Madeira", (1, .8, .62)) for k in np.arange(v0, v1 - .05, .12)]; z += hp
    o.luminaria(p + s * -.7 if False else p - .65 * (1 if p > L / 2 else -1), 1.9)
def casa_pedra(o):
    L = o.L; o.est["cor"] = o.r.choice((hx("E8DFCB"), hx("D9C7A3"))); g, p, s = lados(o)
    if L > 4.8: garagem(o, g)
    o.porta(p, "SM_Porta_Madeira_90x215"); u0, u1 = (3.6, L - 1.4) if s > 0 else (1.4, L - 3.6); o.janela((u0 + u1) / 2, o.k + 1., min(1.6, u1 - u0 - .2), 1.2, BR) if u1 - u0 > 1.3 else None; r = o.r; z = o.k
    while z < o.T - .15:                                              # canjiquinha: filetes de pedra em relevo irregular
        u = 0; h = r.choice((.06, .08, .1))
        while u < L: w = min(L - u, r.uniform(.25, .7)); o.C(u, u + w - .008, z, z + h - .008, 0, r.uniform(.02, .06), "Concreto", r.choice((hx("C9A97E"), hx("B08D66"), hx("D8C3A0"), hx("9C8466"))), furos=True); u += w
        z += h
    andares(o, "muro", o.est["cor"])
def casa_tijolinho(o):
    L = o.L; o.est["cor"] = hx("F0ECE4"); g, p, s = lados(o); garagem(o, g, cor=BR) if L > 4.8 else None; o.porta(p, "SM_Porta_Madeira_90x215"); o.painel(0, L, o.k - .3, o.H - .1, "Tijolo", (1, .93, .88), .05); andares(o, "moldura", BR); [o.C(x - .13, x + .13, o.k, o.H, .0, .09, "Pintura", BR) for x in (.13, L - .13)]; o.C(0, L, o.H - .12, o.H + .06, 0, .16, "Pintura", BR)
def casa_azulejo(o):
    L = o.L; c = o.r.choice((hx("7FB3C8"), hx("9CC2A5"), hx("E0C27A"))); o.est["cor"] = hx("F1EFEA"); g, p, s = lados(o); garagem(o, g) if L > 4.8 else abs(L - 2 * p) > 1.2 and o.janela(L - p, o.k + 1.1, 1.2, 1., (.3,) * 3, 3, 3); o.porta(p, "SM_Porta_Ferro_90x215", c); m = .3; n, q = int(L / m), int((o.T - o.k) / m); [o.C(L * i / n, L * (i + 1) / n, o.k + m * j, o.k + m * (j + 1), 0, .025, "Azulejo", c if (i + j) % 2 else BR, furos=True) for i in range(n) for j in range(q)]; andares(o, ["basculante", "redonda"], c); o.marquise(o.T - .06, .7, c, .12, tirante=False)
def casa_kitnets(o):
    L = o.L; o.est["cor"] = o.r.choice((hx("C2B8A3"), hx("CFD5D3"), hx("DDB892"))); n = max(2, min(4, int(L / 1.6))); [o.porta(L * (i + .5) / n, "SM_Porta_Ferro_90x215", o.est["ferro"]) for i in range(n)]; [o.inst("SM_MedidorLuz", *o.W.P(L * (i + .5) / n + .66, o.k + 1.0, .0), o.W.yaw) for i in range(n)]; z = o.T
    for hp in o.pisos[1:]: [o.porta(L * (i + .5) / n, "SM_Porta_Madeira_90x215", UM, z + .1) for i in range(n)]; o.sacada(.05, L - .05, z, .95, "ferro", o.est["ferro"]); z += hp
    q = z - o.pisos[-1] if len(o.pisos) > 1 else 0; [o.tubo([(L * (i + .2) / n, q + 1.95, .1), (L * (i + .2) / n + 1.0, q + 1.9, .85)], .006, "Plastico", BR, 4) for i in range(n)] if q else None
    for i in range(int(L / .55)) if q else ():                        # varal
        c = o.r.choice((BR, hx("3C7A89"), hx("B5382A"), hx("E0A526"), hx("6B7F8C"))); u = .35 + .55 * i; P = [o.W.P(u, q + 1.25, .84), o.W.P(u + .4, q + 1.25, .84), o.W.P(u + .4, q + 1.8, .84), o.W.P(u, q + 1.8, .84)]; o.m.face(P, "Lona", c); o.m.face(P[::-1], "Lona", c)
    o.tubo([(.1, q + 1.8, .84), (L - .1, q + 1.8, .84)], .005, "Plastico", BR, 4) if q else None
def casa_cobogo(o):
    L = o.L; c = o.r.choice((hx("C98F6B"), hx("E9D8A6"), hx("A9B7A8"))); o.est["cor"] = c; g, p, s = lados(o); garagem(o, g) if L > 4.8 else None; o.porta(p, "SM_Porta_Ferro_90x215", BR); o.painel(0, L, o.T - .14, o.T + .06, "Pastilha", BR, .10, False); andares(o, "cobogo", BR); [o.C(x, x + .22, o.T, o.H + .3, 0, .18, "Pastilha", hx("5F8F9B")) for x in (0, L - .22)]
def casa_obra(o):
    """andar de cima ainda no bloco, com espera de ferro e escada de madeira"""
    L = o.L; o.est["cor"] = hx("D8DCCB"); g, p, s = lados(o); garagem(o, g) if L > 4.8 else abs(L - 2 * p) > 1.2 and o.janela(L - p, o.k + 1., 1.2, 1.1); o.porta(p); z = o.T
    if len(o.pisos) > 1: o.painel(0, L, z, o.H + .1, "Tijolo", UM, .02); [o.C(0, L, z + sum(o.pisos[1:k + 1]) - .02, z + sum(o.pisos[1:k + 1]) + .2, 0, .04, "Concreto", UM, .3) for k in range(len(o.pisos))]; [o.C(x - .1, x + .1, z, o.H, 0, .035, "Concreto", UM, .3) for x in np.linspace(.12, L - .12, max(2, round(L / 3)))]
    andares(o, "comum"); [o.tubo([(x + d, o.H, -.05), (x + d + .02, o.H + 1.0 + .12 * i, -.05)], .008, "Galvanizado", (.35, .2, .12), 5) for x in np.linspace(.12, L - .12, max(2, round(L / 3))) for i, d in enumerate((-.07, 0, .07))]
CASAS = [casa_platibanda, casa_arcos, casa_geminada, casa_moderna, casa_pedra, casa_tijolinho, casa_azulejo, casa_kitnets, casa_cobogo, casa_obra]
SEMNOME = [fechada, alugase, antiga, tijolo, galeria, placas]; CORNOME = {"Banco do Brasil": "1F4E9E", "Bradesco": "B5122B", "Itaú": "E8650C"}; ANDARES = ["moldura", "ferro", "veneziana", "brise", "fita", "vidro_sac", "bojo", "cobogo", "muro", "ripas", "arcos"]
FEITOS = {}                                                           # celula de 30 m -> [(centro, desenho)]: vizinho nunca repete
ASSIN = {}                                                            # quadra de 60 m -> combinacoes ja usadas
nome_ = lambda f: f if isinstance(f, str) else f.__name__
def anota(c, n): FEITOS.setdefault((int(c[0] // 30), int(c[1] // 30)), []).append((c, n))
def distancias(c, perto):
    """desenho -> distancia ate o uso mais proximo, olhando as celulas que cobrem o raio"""
    k = int(perto // 30) + 1; a, b = int(c[0] // 30), int(c[1] // 30); d = {}
    for i in range(a - k, a + k + 1):
        for j in range(b - k, b + k + 1):
            for q, n in FEITOS.get((i, j), ()): d[n] = min(d.get(n, 1e9), math.dist(q, c))
    return d
def escolhe(L, r, c, perto, serve=lambda f: True):
    """sorteia entre os que ainda nao apareceram por perto; se todos ja apareceram, o que ficou mais longe"""
    d = distancias(c, perto); L = [f for f in L if serve(f)] or L; op = [f for f in L if d.get(nome_(f), 1e9) >= perto]
    return r.choice(op) if op else max(L, key=lambda f: d.get(nome_(f), 1e9))
def completa(o, tipo):
    """toda frente de comercio tem por onde entrar; os revestimentos entram por ultimo"""
    if tipo in ("comercio", "mercado") and not o.sala and not any(v[2] < o.k + .4 and v[3] - v[2] > 1.8 for v in o.W.v): o.L > 3.6 and [o.vitrine(u, [("Movel_Balcao", 0, 1.7, 0, .9)], i == 0) for i, u in enumerate(o.vagas(3.2))] or o.porta(o.L / 2)
    o.reveste()
    if not o.sala:
        for a, b, z0, z1 in [v for v in o.W.v if v[2] < o.T - 1.5 and v[3] - v[2] > 1.8]:      # porta que ficou alta na ladeira ganha degraus
            g = z0 - o.nivel((a + b) / 2)
            if .3 < g < 1.3: n = math.ceil(g / .18) - 1; o.l["degraus"] = True; [o.W.caixa(max(0, a - .1), min(o.L, b + .1), z0 - g - .4, z0 - .02 - .18 * i, 0, .3 + .28 * i, "Concreto", UM, .25) for i in range(n + 1)]
def fachada(l, W, H, pisos, tipo, est, inst, G, dentro, obst):
    """Devolve True quando a frente recebeu um desenho proprio."""
    import desenhos_lojas as DL, desenhos_casas as DC
    o = Obra(W, l, H, pisos, est, inst, G, dentro, obst); o.funda = o.f; p = 5.0
    while p > o.f and not all(dentro(W.P(u, 0, -p - .25)[:2], l["q"]) for u in np.linspace(.3, W.l - .3, 7)): p -= .2
    o.funda = max(o.f, p); r = o.r; c = l["c"]; np_ = len(pisos)
    if W.l < 1.9: return False
    o.andar = escolhe(ANDARES, r, c, 26); loc = l.get("local"); est["forte"] = hx(CORNOME[loc["name"]]) if loc and loc["name"] in CORNOME else est["forte"]
    if loc and tipo in ("comercio", "mercado", "galpao"):
        f = DL.alterna(DL.acha(loc["name"], loc.get("tipo")) or SEMNOME[0], c)
        if W.l < 3.5: f = DL.frente_estreita(f, est["forte"])
    elif W.l < 2.9 and tipo != "casa": return False
    elif tipo in ("comercio", "mercado"): f = escolhe(SEMNOME + DL.SEMNOME_NOVOS, r, c, 60, lambda f: f is not galeria or W.l > 5.6)
    elif tipo == "predio": f = escolhe(DC.PREDIOS, r, c, 70)
    elif tipo == "galpao": f = escolhe(DC.GALPOES, r, c, 80)
    else: f = escolhe(CASAS + DC.CASAS2, r, c, 60, lambda f: (f is not casa_geminada or W.l > 5.4) and (f not in (casa_moderna, casa_cobogo, DC.casa_madeira, DC.casa_pergola, DC.casa_brise, DC.casa_molduras, DC.casa_blocovidro, DC.casa_escada, DC.casa_floreiras, DC.casa_sacadacanto, DC.casa_tijolovitral) or np_ > 1) and (f is not casa_obra or np_ == 2) and (f is not casa_platibanda or np_ < 3) and (f is not DC.casa_portaozao or W.l > 4.4))
    if f in DC.RETOS or f in (igreja, DL.igrejinha, DL.templo, DL.s_galpaozinho, DL.noivas, DL.buffetinf, antiga, casa_platibanda, decoracao): l["reto"] = True         # coroamento proprio: sem telhado de duas aguas atras
    f(o); completa(o, tipo); k = (int(c[0] // 60), int(c[1] // 60)); usa = ASSIN.setdefault(k, set()); sg = lambda: (f.__name__, o.andar, tuple(round(x, 2) for x in est["cor"])); t = random.Random(l["id"] + 991); base = est["cor"]
    for _ in range(14):                                               # mesma quadra: muda o tom ate a combinacao ser unica
        if sg() not in usa: break
        est["cor"] = tuple(min(.95, max(.02, x * t.uniform(.72, 1.12))) for x in base)
    usa.add(sg()); l["assinatura"] = sg(); l["desenho"] = f.__name__; anota(c, f.__name__); anota(c, o.andar); return True
def lado(l, W, H, pisos, tipo, est, inst, G, dentro, obst):
    """face secundaria de um lote ja desenhado: mesma cor e mesmo ritmo de janelas, terreo sobrio"""
    o = Obra(W, l, H, pisos, est, inst, G, dentro, obst)
    if W.l < 1.4: return
    n = max(1, int(W.l / 3.2)); [o.janela(W.l * (i + .5) / n, max(1.5, o.k + 1.6), min(1.6, W.l / n - .5), .7, PT, 2) for i in range(n)]; W.l > 1.9 and andares(o, "moldura", BR)
