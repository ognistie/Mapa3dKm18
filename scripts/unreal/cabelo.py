"""Cabelos em mechas (tiras com transparencia) e acessorios. Uso: blender -b -P scripts/unreal/cabelo.py -- <corpo> <peca> ...  [foto=nome so_foto=1]
Cada cabelo leva o morfo "Bone": o que ficaria acima da aba entra por baixo do bone ou do capacete."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from roupa import *; import random
def textura():
    """quatro colunas de fios: liso, fino, ondulado e crespo. R = cobertura, G = variacao do fio"""
    f = TEX + "/T_Cabelo.png"
    if os.path.exists(f): return
    n = 1024; A = np.zeros((n, n), np.float32); G = np.full((n, n), .5, np.float32); r = np.random.default_rng(4); y = np.arange(n)
    for col in range(4):
        x0 = col * 256
        for k in range((70, 46, 60, 64)[col]):
            b = r.uniform(26, 230); amp, fr = ((3, 1.2), (5, 1.6), (13, 3.2), (20, 9))[col]; t = y / n; x = b + (128 - b) * (.55 * t ** 1.5) + amp * np.sin(t * fr * 2 * np.pi + r.uniform(0, 6.3)) * (.3 + t) + r.normal(0, 5) * t; fim = r.uniform(.62, 1.0); larg = r.uniform(1.3, 2.8) * np.clip((fim - t) / .22, 0, 1) ** .7; v = r.uniform(.15, .95)
            for d in range(-4, 5): xi = np.clip(np.round(x).astype(int) + d, 3, 252) + x0; c = np.clip(larg + .5 - np.abs(d + np.round(x) - x), 0, 1); m = c > A[y, xi]; A[y[m], xi[m]] = c[m]; G[y[m], xi[m]] = v
    np.save(f + ".npy", np.stack([A, G, np.repeat(np.linspace(0, 1, n)[:, None], n, 1)], -1)); im = np.load(f + ".npy")[::-1]; i = bpy.data.images.new("c", n, n); i.colorspace_settings.name = "Non-Color"; i.pixels.foreach_set(np.ascontiguousarray(np.concatenate([im, np.ones((n, n, 1), np.float32)], -1), np.float32).ravel()); i.update(); i.filepath_raw = f; i.file_format = "PNG"; i.save(); os.remove(f + ".npy")
def mat_cabelo(cor):
    m = bpy.data.materials.get("Cabelo")
    if m: return m
    m = bpy.data.materials.new("Cabelo"); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links.new; b = N["Principled BSDF"]; t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(TEX + "/T_Cabelo.png"); t.image.colorspace_settings.name = "Non-Color"; s = N.new("ShaderNodeSeparateColor"); L(t.outputs[0], s.inputs[0]); L(s.outputs[0], b.inputs["Alpha"]); k = N.new("ShaderNodeMix"); k.data_type = "RGBA"; k.inputs[6].default_value = (*(c * .45 for c in cor), 1); k.inputs[7].default_value = (*(c * 1.7 for c in cor), 1); L(s.outputs[1], k.inputs["Factor"]); L(k.outputs[2], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .72; b.inputs["Specular IOR Level"].default_value = .25; return m
class Couro:
    """pontos do couro cabeludo (mascara do MetaHuman) e distancia ate a cabeca"""
    def __init__(s, c, sem=1):
        s.c = c; s.r = random.Random(sem); me = c.ca.data; im = bpy.data.images.load(BASE + "/tex/T_region_face_A.1001.png"); w, h = im.size; px = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(px); px = px.reshape(h, w, 4)[..., 0]; U = np.empty(len(me.loops) * 2); me.uv_layers[0].data.foreach_get("uv", U); U = U.reshape(-1, 2); V = V_(c.ca); s.T = []; ar = []
        for p in me.polygons:
            if p.material_index: continue
            u = U[list(p.loop_indices)].mean(0)
            if px[int(np.clip(u[1], 0, .999) * h), int(np.clip(u[0], 0, .999) * w)] > .5: s.T.append(V[list(p.vertices)]); ar.append(p.area)
        s.ar = np.cumsum(ar); P = np.concatenate(s.T); s.topo = P[:, 2].max(); s.C = np.array((0, (P[:, 1].min() + P[:, 1].max()) / 2, s.topo - .105)); s.frente = P[:, 1].min(); s.bvh = c.bvh; print("couro", len(s.T), "centro", s.C.round(3), "topo", round(s.topo, 3))
    def ponto(s):
        t = s.T[int(np.searchsorted(s.ar, s.r.random() * s.ar[-1]))]; w = np.array([s.r.random() for _ in t]); w /= w.sum(); p = w @ t; q, n, _, _ = s.bvh.find_nearest(Vector(p)); return np.array(q), np.array(n)
def un(v): return v / (np.linalg.norm(v) + 1e-9)
def deita(v, n, x, q, cam):
    """perto da cabeca o fio acompanha a superficie em vez de sair voando"""
    p, _, _, d = q.bvh.find_nearest(Vector(x), .3); k = v @ n; return v - n * k * (1 if k > 0 else 0) * float(ss(.06, .03, d or 1)) - n * .35 * float(ss(cam, cam + .02, d or 1))
class Mechas:
    def __init__(s, q): s.q = q; s.V, s.F, s.U, s.N = [], [], [], []
    def fio(s, p, n, dirf, comp, larg, col, seg=5, camada=.004, grav=0., cola=True, abre=0.):
        """integra o caminho da mecha: direcao, gravidade e afastamento da cabeca"""
        r = s.q.r; h = comp / seg; P = [p + n * .0005]; d = un(dirf(p, n, 0)); NN = [n]
        for i in range(seg):
            t = (i + 1) / seg; v = un(dirf(P[-1], NN[-1], t)) + np.array((0, 0, -grav * t)); v = deita(v, NN[-1], P[-1], s.q, camada) if cola == 2 else v; d = un(d * .45 + un(v) * .55); x = P[-1] + d * h; y, m, _, k = s.q.bvh.find_nearest(Vector(x), .2); m = np.array(m) if y is not None else NN[-1]
            if cola and y is not None:
                a = (x - np.array(y)) @ m; al = camada * min(1, .35 + t * 1.3)
                if a < al: x = np.array(y) + m * al
            P.append(x); NN.append(m)
        b = len(s.V); la = un(np.cross(d, n)); cl = col * .25
        for i, x in enumerate(P):
            t = i / seg; dd = un(P[min(i + 1, seg)] - P[max(i - 1, 0)]); e = un(np.cross(dd, NN[i])); w = larg * (.75 + .5 * t - .45 * t * t) / 2; nn = un(NN[i] + .55 * un(x - s.q.C)); s.V += [x - e * w - NN[i] * larg * .10, x + e * w - NN[i] * larg * .10]; s.U += [(cl + .008, 1 - t), (cl + .242, 1 - t)]; s.N += [un(nn - e * .35), un(nn + e * .35)]
        s.F += [(b + 2 * i, b + 2 * i + 1, b + 2 * i + 3, b + 2 * i + 2) for i in range(seg)]
    def fecha(s, nome, cor):
        me = bpy.data.meshes.new(nome); me.from_pydata([tuple(map(float, v)) for v in s.V], [], s.F); o = bpy.data.objects.new(nome, me); bpy.context.collection.objects.link(o); me.materials.append(mat_cabelo(cor)); L = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", L); me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.array(s.U)[L].ravel()); me.polygons.foreach_set("use_smooth", np.ones(len(s.F), bool)); me.normals_split_custom_set_from_vertices([tuple(map(float, v)) for v in s.N]); return o
def curto(q):
    m = Mechas(q); C = q.C
    for _ in range(1500): p, n = q.ponto(); a = ss(C[2] - .01, C[2] + .07, p[2]); m.fio(p, n, lambda x, n, t: un(np.array((x[0] * 1.5, -.9, -.35 + .5 * a))) * .8 + n * (.55 - .5 * t) + np.array([q.r.gauss(0, .16) for _ in range(3)]), .010 + .020 * a + q.r.uniform(0, .008), .013, q.r.choice((0, 0, 1)), 3, .003 + .006 * a)
    return m
def topete(q):
    m = Mechas(q); C = q.C
    for _ in range(1500):
        p, n = q.ponto(); a = float(ss(C[2] + .035, C[2] + .075, p[2])); fr = float(ss(C[1] + .03, C[1] - .08, p[1]))
        if a > .4: m.fio(p, n, lambda x, n, t: np.array((.18 - x[0] * 2.2 * t, .95, .05 - .5 * t)) + n * (1.25 * (1 - t) ** 1.5 * (.45 + fr)) * (.4, 1, 1) + np.array([q.r.gauss(0, .12) for _ in range(3)]), .055 + .035 * fr, .017, q.r.choice((0, 0, 2)), 6, .008 + .018 * fr, .5)
        else: m.fio(p, n, lambda x, n, t: np.array((0, .5, -1)) + n * .3, .010, .012, 0, 2, .002)
    return m
def crespo(q):
    m = Mechas(q); C = q.C
    for _ in range(2300): p, n = q.ponto(); a = float(ss(C[2] - .06, C[2] + .05, p[2])); m.fio(p, n, lambda x, n, t: un(x - C - (0, 0, .01)) + np.array([q.r.gauss(0, .55) for _ in range(3)]), (.018 + .040 * a) * q.r.uniform(.75, 1.1), .024, 3, 3, .002, 0, False)
    return m
def longo(q):
    m = Mechas(q); C = q.C
    for _ in range(1250):
        p, n = q.ponto(); s = 1 if p[0] > .012 else -1; tr = float(ss(C[1] - .05, C[1] + .04, p[1])); cam = .006 + .020 * q.r.random()
        def f(x, n, t, s=s, tr=tr): h = float(ss(C[2] + .10, C[2] - .02, x[2])); v = np.array((s * (1 - h) * 1.3, .30 + .2 * tr - .25 * h, -.25 - 1.6 * h)); v = v + n * (.25 * (1 - h)); v = v + np.array((s * .9 * ss(C[1] + .02, C[1] - .07, x[1]), .55 * ss(C[1] - .02, C[1] - .07, x[1]), 0)) * (x[2] < C[2] + .055); return v + np.array((.05 * math.sin(x[2] * 60 + x[0] * 40), .05 * math.sin(x[2] * 50), 0))
        m.fio(p, n, f, max(.10, (p[2] - (C[2] - .27)) * 1.10 + q.r.uniform(-.03, .01)), .031, q.r.choice((0, 0, 2)), 10, cam, .15, 2)
    return m
def puxado(q, m, alvo, n_):
    C = q.C
    for _ in range(n_): p, n = q.ponto(); d = np.linalg.norm(alvo - p); m.fio(p, n, lambda x, n, t: un(alvo - x) + n * .10, d * 1.12, .022, q.r.choice((0, 0, 1)), 7, .003 + .004 * q.r.random())
def rabo(q):
    m = Mechas(q); C = q.C; A = np.array((0, C[1] + .118, C[2] + .040)); puxado(q, m, A, 1300)
    for _ in range(230): a = q.r.uniform(0, 6.283); u = np.array((math.cos(a), 0, math.sin(a))); m.fio(A + u * .010, un(u + (0, .4, 0)), lambda x, n, t: un(np.array((u[0] * (.28 - .5 * t), .9 * (1 - 2.6 * t), .45 * (1 - 5 * t) + u[2] * .18 * (1 - 2 * t)))) + np.array((.06 * math.sin(t * 9 + a), 0, -1.5 * t)), .27 * q.r.uniform(.8, 1.05), .026, q.r.choice((0, 0, 2)), 11, .012, .4)
    return m
def coque(q):
    m = Mechas(q); C = q.C; A = np.array((0, C[1] + .098, C[2] + .085)); puxado(q, m, A, 1300); B = A + np.array((0, .024, .022))
    for _ in range(420): u = un(np.array([q.r.gauss(0, 1) for _ in range(3)])); w = un(np.cross(u, (.3, 1, .5))); b = B + u * (.030 + .004 * q.r.random()); m.fio(b, u, lambda x, n, t: un(np.cross(un(x - B), (.3, 1, .5))) + un(B - x) * .75, .055, .022, q.r.choice((0, 2)), 5, 0, 0, False)
    return m
def trancas(q):
    """trancas finas: tubos com gomos"""
    J = []; C = q.C; us = []
    while len(us) < 95:
        p, n = q.ponto()
        if all(np.linalg.norm(p - k) > .0155 for k, _ in us) or q.r.random() < .002: us.append((p, n))
        if len(us) < 95 and q.r.random() < .0004: break
    V, F = [], []
    for p, n in us:
        s = 1 if p[0] > 0 else -1; P = [p]; d = n; cam = .006 + .010 * q.r.random(); k = 30; h = max(.12, p[2] - (C[2] - .27)) * 1.08 / k
        for i in range(k):
            x = P[-1]; b = float(ss(C[2] + .10, C[2] - .01, x[2])); alvo = np.array((s * (1 - b) * 1.2 + s * .8 * ss(C[1] + .02, C[1] - .07, x[1]) * (x[2] < C[2] + .055), .45 + .5 * ss(C[1] - .02, C[1] - .07, x[1]) - .4 * b, -.2 - 1.7 * b)); d = un(d * .45 + un(deita(un(alvo), np.array(q.bvh.find_nearest(Vector(x))[1]), x, q, cam)) * .55); y = x + d * h; w, m, _, _ = q.bvh.find_nearest(Vector(y), .2)
            if w is not None and (y - np.array(w)) @ np.array(m) < cam: y = np.array(w) + np.array(m) * cam
            P.append(y)
        b = len(V); r0 = .0046
        for i, x in enumerate(P):
            t = un(P[min(i + 1, k)] - P[max(i - 1, 0)]); a = un(np.cross(t, (.2, 1, .1))); e = np.cross(t, a); r_ = r0 * (.78 + .30 * (i % 2)) * (1 - .35 * i / k); V += [x + r_ * (math.cos(g) * a + math.sin(g) * e) for g in np.linspace(0, 2 * math.pi, 6, False)]
        F += [(b + i * 6 + j, b + i * 6 + (j + 1) % 6, b + (i + 1) * 6 + (j + 1) % 6, b + (i + 1) * 6 + j) for i in range(k) for j in range(6)]
    return V, F
# ------------------------------------------------------------------ acessorios
def casco(q, c, z0, d, tilt=.22, vox=.007):
    """superficie da cabeca acima de um plano inclinado (nuca mais baixa)"""
    P = np.concatenate(q.T); o = c.ref.copy(); o.data = c.ref.data.copy(); bpy.context.collection.objects.link(o); aplica(o, "REMESH", mode="VOXEL", voxel_size=vox); V = V_(o); F = [tuple(p.vertices) for p in o.data.polygons]; bpy.data.objects.remove(o); N = normais(V, F); W = V + N * d; g = (W[:, 2] - (q.C[2] + z0 - tilt * (W[:, 1] - q.C[1]))) ; W, F, _ = corta(W, F, g); o = objeto("peca", W, F); limpa(o, .002); V = V_(o); F = [tuple(p.vertices) for p in o.data.polygons]; bd = np.zeros(len(V), bool); [bd.__setitem__(i, 1) for L in bordas(o) for i in L]; V = suaviza(V, F, 12, .5, bd); o.data.vertices.foreach_set("co", V.ravel()); alisa_borda(o, 20); afasta(c, o, lambda v: d * .8, 1); return o
def bone(q, c):
    o = casco(q, c, .034, .013); L = max(bordas(o), key=len); T, Q, ce = ordena(o, L); I = [i for i, t in enumerate(T) if abs(t) < .95]; V, F = [], []; n = 7
    for i in I:
        k = math.cos(T[i] / .95 * math.pi / 2) ** .6; u = un((Q[i] - ce) * (1, 1, 0)); u = un(u * .35 + np.array((0, -1, 0)) * .65)
        for lado in (1, -1): pass
        V += [Q[i] + u * (.074 * k * j / (n - 1)) + np.array((0, 0, -.004 - .016 * (j / (n - 1)) ** 1.5 - .020 * (T[i] / .95) ** 2 * (j / (n - 1)))) for j in range(n)]
    F = [(i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1) for i in range(len(I) - 1) for j in range(n - 1)]; a = objeto("aba", V, F, ("Detalhe",)); aplica(a, "SOLIDIFY", thickness=.003, offset=0); borda_grossa(o); tp = V_(o)[np.argmax(V_(o)[:, 2])]; return [o, a, objeto("botao", *disco(tp, (0, 0, 1), .007, .004), ("Detalhe",))]
def capacete(q, c):
    o = casco(q, c, .040, .030, .12, .009); V = V_(o); y = V[:, 1] - q.C[1]; V += np.outer(np.cos(V[:, 0] * 95) * .003 * ss(q.C[2] + .05, q.C[2] + .09, V[:, 2]), (0, 0, 1)); o.data.vertices.foreach_set("co", V.ravel()); marca(o, c, lambda P, S: .0085 - np.abs(np.abs(P[:, 0]) - .034) if True else 0, "Dentro"); borda_grossa(o, .018); J = [o]
    for s in (-1, 1): P = [c.b["head"] * (0, 1, 1) + np.array((s * (.083 - .048 * t ** 2), -.005 - .045 * t - .01, .065 - .125 * t)) for t in np.linspace(0, 1, 10)]; J.append(objeto("fita", *tubo(P, .0035, 6), ("Dentro",)))
    return J
def capacete_moto(q, c):
    """capacete fechado com viseira escura e queixeira"""
    C = q.C + np.array((0, -.004, -.012)); nu, nv = 64, 34; V, F, M = [], [], []; ang = lambda i: 2 * math.pi * i / nu
    for j in range(nv + 1):
        f = -.92 + (math.pi / 2 + .92) * j / nv
        for i in range(nu):
            a = ang(i); x, y, z = math.sin(a) * math.cos(f), -math.cos(a) * math.cos(f), math.sin(f); fr = max(0., -y); q_ = math.exp(-((z + .52) / .26) ** 2) * fr ** 3; R = np.array((.128 * x, (.152 if y < 0 else .148) * y - .030 * q_, .150 * z)); rec = ss(1.18, 1.10, abs(((a + math.pi) % (2 * math.pi)) - math.pi)) * ss(-.30, -.25, z) * ss(.40, .35, z); V.append(C + R * (1 - .035 * rec)); M.append(rec)
    for j in range(nv):
        for i in range(nu): k = (i + 1) % nu; f = (j * nu + i, j * nu + k, (j + 1) * nu + k, (j + 1) * nu + i); F.append(f)
    o = objeto("casca", V, F, ("Tecido", "Lente", "Detalhe"))
    for p in o.data.polygons:
        m = np.mean([M[i] for i in p.vertices]); z = np.mean([V[i][2] for i in p.vertices]) - C[2]; p.material_index = 1 if m > .55 else 2 if z < -.092 else 0; p.use_smooth = True
    borda_grossa(o, .012); J = [o]
    for s in (-1, 1): J.append(objeto("pino", *disco(C + np.array((s * .122, -.012, .010)), (s, 0, 0), .016, .010, 20), ("Dentro",)))
    return J
def oculos(q, c, sol=True):
    e = V_(c.ca); mi = np.zeros(len(e), bool); [mi.__setitem__(list(p.vertices), True) for p in c.ca.data.polygons if p.material_index == 1]; J = []; R = e[mi]; zc = R[:, 2].mean(); yf = R[:, 1].min(); xc = np.abs(R[:, 0]).mean(); na = c.bvh.ray_cast(Vector((0, -.4, zc - .004)), Vector((0, 1, 0)))[0]; yl = min(yf - .014, na.y - .001)
    for s in (-1, 1):
        A = np.linspace(0, 2 * math.pi, 29)[:-1]; w, h = .0265, .0205; P = [np.array((s * (xc + .002) + w * np.sign(math.cos(a)) * abs(math.cos(a)) ** .75, yl + .10 * (abs(s * (xc + .002) + w * math.cos(a)) - .02) ** 2 * 12 * .6, zc - .003 + h * np.sign(math.sin(a)) * abs(math.sin(a)) ** .75)) for a in A]; J.append(objeto("aro", *tubo(P + P[:2], .0017, 6), ("Tecido",))); ce = np.mean(P, 0); J.append(objeto("lente", [ce, *P], [(0, 1 + i, 1 + (i + 1) % 28) for i in range(28)], ("Lente",) if sol else ("LenteClara",))); f = np.array((s * .074, q.C[1] - .010, zc + .008)); b = P[0 if s > 0 else 14] + (0, 0, .006); H = [b, b * (1, 1, 1) + (s * .008, .006, .001), f, f + (s * -.001, .016, -.004), f + (-s * .003, .030, -.022)]; J.append(objeto("haste", *tubo(H, .0019, 6), ("Tecido",)))
    J.append(objeto("ponte", *tubo([np.array((x, yl - .003 * math.cos(x * 180), zc + .004 + .003 * math.cos(x * 180))) for x in np.linspace(-.011, .011, 7)], .0017, 6), ("Tecido",))); return J
def fone(q, c):
    C = q.C; J = [objeto("arco", *tubo([np.array((math.sin(a) * .092, C[1] + .008, C[2] - .008 + math.cos(a) * .128)) for a in np.linspace(-1.62, 1.62, 26)], .0055, 8), ("Tecido",))]
    for s in (-1, 1):
        for r, x, e, m in ((.034, .078, .012, "Dentro"), (.036, .089, .013, "Tecido"), (.022, .102, .002, "Detalhe")): J.append(objeto("concha", *disco(np.array((s * x, C[1] + .008, C[2] - .020)), (s, 0, 0), r, e, 24), (m,)))
    return J
def mochila(q, c):
    pes = c.b["neck_01"]; J = []; X = c.X; cos = X[(np.abs(X[:, 0]) < .1) & (X[:, 2] > 1.1) & (X[:, 2] < 1.45)][:, 1].max() + .022; bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.scale = (.29, .15, .42); o.location = (0, cos + .078, 1.235); bpy.ops.object.transform_apply(location=True, scale=True); aplica(o, "BEVEL", width=.055, segments=5); aplica(o, "SUBSURF", levels=1); o.name = "corpo_m"; o.data.materials.append(mat("Tecido", CORES["Tecido"], .8)); J.append(o); bpy.ops.mesh.primitive_cube_add(size=1); b = bpy.context.object; b.scale = (.23, .06, .19); b.location = (0, cos + .160, 1.145); bpy.ops.object.transform_apply(location=True, scale=True); aplica(b, "BEVEL", width=.026, segments=4); b.name = "bolso_m"; b.data.materials.append(mat("Detalhe", CORES["Detalhe"], .8)); J.append(b)
    J.append(objeto("ziper", *tubo([np.array((math.sin(a) * .135, cos + .100, 1.24 + math.cos(a) * .200)) for a in np.linspace(-1.9, 1.9, 30)], .0035, 6), ("Aviamento",))); J.append(objeto("alca", *tubo([np.array((x, cos + .03, 1.452 + .03 * math.cos(x * 40))) for x in np.linspace(-.035, .035, 8)], .006, 6), ("Tecido",)))
    for s in (-1, 1):
        P = []
        for t in np.linspace(0, 1, 24):                                # sobe das costas, passa no ombro, desce no peito e volta sob o braco
            a = t * math.pi * 1.28 - .25; y = .005 + math.cos(a) * .20; z = 1.30 + math.sin(a) * .26; x = s * (.095 + .045 * max(0, t - .6) * 2.5); ce = np.array((x * .9, .005, min(z, 1.33))); d = un(np.array((x, y, z)) - ce); h = c.bvh.ray_cast(Vector(ce + d * .45), Vector(-d), .45)[0]; P.append((np.array(h) if h else np.array((x, y, z))) + d * .030)
        P = [np.array((s * .095, cos + .02, 1.41))] + P[2:] + [np.array((s * .125, cos + .02, 1.06))]; P = np.array(P)
        for _ in range(4): P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
        V, F = [], []
        for i, p in enumerate(P): t = un(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]); e = np.array((1., 0, 0)); e = un(e - t * (e @ t)); n = np.cross(t, e) * s; V += [p + e * a + n * b for a, b in ((-.026, 0), (-.022, .006), (.022, .006), (.026, 0), (.022, -.004), (-.022, -.004))]
        J.append(objeto("alca", V, [(i * 6 + j, i * 6 + (j + 1) % 6, (i + 1) * 6 + (j + 1) % 6, (i + 1) * 6 + j) for i in range(len(P) - 1) for j in range(6)], ("Tecido",)))
    return J
CORES.update(Lente=(.015, .015, .018), LenteClara=(.6, .7, .75)); CAB = dict(curto=curto, topete=topete, crespo=crespo, longo=longo, rabo=rabo, coque=coque, trancas=trancas); ACE = dict(bone=bone, capacete=capacete, capacete_moto=capacete_moto, oculos=lambda q, c: oculos(q, c), fone=fone, mochila=mochila)
def rigido(o, c, solto):
    G = {g: o.vertex_groups.new(name=g) for g in c.gn}; hz = c.b["head"][2]
    for i, v in enumerate(V_(o)):
        k = float(ss(hz - .03, hz - .16, v[2])) if solto else 0; G["head"].add([i], 1 - k, "REPLACE")
        if k: G["neck_01"].add([i], k * .45, "REPLACE"); G["spine_05"].add([i], k * .55, "REPLACE")
def faz_cabelo(nome, q, c, cor):
    r = CAB[nome](q)
    if nome == "trancas":
        o = objeto("trancas", *r, ("Cabelo",)) if False else objeto("trancas", *r, ("Dentro",)); m = bpy.data.materials.new("Tranca"); m.use_nodes = True; m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*cor, 1); o.data.materials[0] = m; o.data.uv_layers.new(name="UVMap")
    else: o = r.fecha(nome, cor)
    rigido(o, c, nome in ("longo", "rabo", "trancas")); V = V_(o); W = V.copy(); pl = V[:, 2] - (q.C[2] + .030 - .22 * (V[:, 1] - q.C[1])); k = ss(-.012, .004, pl)
    for i in np.nonzero(k > 0)[0]:
        p, n, _, d = q.bvh.find_nearest(Vector(V[i]), .4)
        if d > .003: W[i] = V[i] + k[i] * (np.array(p) + np.array(n) * .003 - V[i])
    o.shape_key_add(name="Basis"); b = o.shape_key_add(name="Bone"); b.data.foreach_set("co", W.ravel()); b.value = 0; return o
if __name__ == "__main__":
    A = sys.argv[sys.argv.index("--") + 1:]; op = dict(a.split("=") for a in A if "=" in a); A = [a for a in A if "=" not in a]; textura(); c = Corpo(A[0], rasp=1. if any(a in CAB for a in A) else None, tom={"a": (.46, .27, .18), "b": (.17, .085, .052), "c": (.30, .165, .105)}[op.get("tom", "a")]); q = Couro(c); FF = []; cor = {"a": (.020, .012, .008), "b": (.008, .006, .005), "c": (.075, .036, .016)}[op.get("tom", "a")]
    for p in A[1:]:
        if p in CAB: o = faz_cabelo(p, q, c, cor); o.name = f"SKM_{A[0]}_{p}"; o.data.shape_keys.key_blocks["Bone"].value = 1 if op.get("bone") else 0
        else:
            J = ACE[p](q, c)
            for x in J:
                import bmesh; b = bmesh.new(); b.from_mesh(x.data); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(x.data); b.free(); uv(x, c)
                if p == "mochila": G = {g: x.vertex_groups.new(name=g) for g in c.gn}; [(G["spine_05"].add([i], float(ss(1.05, 1.30, v[2])), "REPLACE"), G["spine_03"].add([i], 1 - float(ss(1.05, 1.30, v[2])), "REPLACE")) for i, v in enumerate(V_(x))]
                else: rigido(x, c, False)
            ativa(*J); bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; o.name = f"SKM_{A[0]}_{p}"
        FF.append(o); print("PECA", o.name, "tris", sum(len(k.vertices) - 2 for k in o.data.polygons))
    if op.get("foto"): h = q.C; foto(RZ + f"/.cache/km18/roupa/{op['foto']}", [((.35, -.95, h[2] + .06), (0, 0, h[2] - .05), 60), ((-.55, .85, h[2] + .12), (0, 0, h[2] - .05), 60)], 600, 700)
    if not op.get("so_foto"): [exporta(o, c.arm, o.name, bool(o.data.shape_keys)) for o in FF]
