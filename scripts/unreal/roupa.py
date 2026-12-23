"""Guarda-roupa: cada peca e cortada sobre o corpo, simulada como tecido (Blender Cloth) e acabada com gola, punho, bolso, ziper ou botoes.
Uso: blender -b -P scripts/unreal/roupa.py -- <corpo> <peca> [peca ...]   (corpos H1 H2 M1 M2)   opcao foto=1 grava a previa em .cache/km18/roupa"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gente import *; from mathutils import bvhtree, kdtree, noise
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); PEQ = 1e3
CORES = {"Tecido": (.10, .20, .26), "Detalhe": (.62, .60, .55), "Aviamento": (.45, .44, .42), "Solado": (.70, .69, .66), "Dentro": (.03, .03, .035)}
class Corpo:
    def __init__(s, n, tom=(.40, .235, .155), rasp=None):
        s.n = n; s.fem = n[0] == "M"; s.arm, s.co, s.ca = base(n, tom, rasp=rasp if rasp is not None else 0 if s.fem else .85, barba=0 if s.fem else .3); g, W = pesos(s.co)
        s.b = {b.name: np.array(s.arm.matrix_world @ b.head_local) for b in s.arm.data.bones}
        # referencia unica (corpo + rosto) para pesos, colisao e distancia
        a = s.co.copy(); a.data = s.co.data.copy(); c = s.ca.copy(); c.data = s.ca.data.copy(); c.shape_key_clear(); [bpy.context.collection.objects.link(o) for o in (a, c)]; ativa(a, c); bpy.ops.object.join(); s.ref = a; a.name = "ref"
        import bmesh; b = bmesh.new(); b.from_mesh(a.data); im = [i for i, m in enumerate(a.data.materials) if m.name.startswith(("Olho", "Cilios"))]; bmesh.ops.delete(b, geom=[f for f in b.faces if f.material_index in im], context="FACES"); b.to_mesh(a.data); b.free(); a.hide_render = True
        s.gn, s.W = pesos(a); s.X = V_(a); s.bvh = bvhtree.BVHTree.FromPolygons([tuple(v) for v in s.X], [tuple(p.vertices) for p in a.data.polygons]); s.kd = kdtree.KDTree(len(s.X)); [s.kd.insert(v, i) for i, v in enumerate(s.X)]; s.kd.balance()
        s.col = a.copy(); s.col.data = a.data.copy(); bpy.context.collection.objects.link(s.col); s.col.name = "col"; aplica(s.col, "REMESH", mode="VOXEL", voxel_size=.012); s.col.hide_render = True; m = s.col.modifiers.new("c", "COLLISION"); s.col.collision.thickness_outer = .003; s.col.collision.cloth_friction = 12; s.rem = {}
    def malha(s, vox, alisa=6):
        """superficie do corpo em quadrados regulares, com os sinais usados nos cortes"""
        if vox in s.rem: return s.rem[vox]
        o = s.ref.copy(); o.data = s.ref.data.copy(); bpy.context.collection.objects.link(o); aplica(o, "REMESH", mode="VOXEL", voxel_size=vox); V = V_(o); F = [tuple(p.vertices) for p in o.data.polygons]; V = suaviza(V, F, alisa); s.rem[vox] = (V, F); bpy.data.objects.remove(o); return s.rem[vox]
    def sinais(s, V):
        W = np.array([s.W[s.kd.find(v)[1]] for v in V]); som = lambda f: W[:, [i for i, g in enumerate(s.gn) if f(g)]].sum(1); S = {}; S["braco"] = som(lambda g: g.startswith(("upperarm", "lowerarm", "hand", "thumb", "index", "middle", "ring", "pinky"))); S["perna"] = som(lambda g: g.startswith(("thigh", "calf", "foot", "ball"))); S["lado"] = np.sign(V[:, 0]); A = V.copy(); A[:, 0] = np.abs(A[:, 0])
        o, c, m = (s.b[k + "_l"] for k in ("upperarm", "lowerarm", "hand")); S["L1"], S["L2"] = np.linalg.norm(c - o), np.linalg.norm(m - c); e1, e2 = (c - o) / S["L1"], (m - c) / S["L2"]; t1 = (A - o) @ e1; t2 = (A - c) @ e2; S["tb"] = np.where(t1 < S["L1"], t1, S["L1"] + np.maximum(t2, 0)); ce = np.where((t1 < S["L1"])[:, None], o + t1[:, None] * e1, c + t2[:, None] * e2); d = A - ce; S["ab"] = np.arctan2(d[:, 1], d[:, 2]); S["eixo"] = ce; q = s.b["thigh_l"]; k = s.b["calf_l"]; f = s.b["foot_l"]; S["px"] = np.interp(A[:, 2], [f[2], k[2], q[2]], [f[0], k[0], q[0]]); S["py"] = np.interp(A[:, 2], [f[2], k[2], q[2]], [f[1], k[1], q[1]]); return S
def suaviza(V, F, n, k=.5, fixo=None):
    E = np.array([(f[i], f[i - 1]) for f in F for i in range(len(f))]); g = np.bincount(E.ravel(), minlength=len(V))[:, None]
    for _ in range(n):
        S = np.zeros_like(V); np.add.at(S, E[:, 0], V[E[:, 1]]); np.add.at(S, E[:, 1], V[E[:, 0]]); D = k * (S / np.maximum(g, 1) - V)
        if fixo is not None: D[fixo] = 0
        V = V + D
    return V
def normais(V, F):
    N = np.zeros_like(V)
    for f in F:
        p = V[list(f)]; n = np.cross(p[1] - p[0], p[2] - p[0]) if len(f) == 3 else np.cross(p[2] - p[0], p[3] - p[1])
        N[list(f)] += n
    return N / np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]
def corta(V, F, g, extra=()):
    """recorta a malha em g >= 0 com borda limpa (interpola nas arestas); extra = listas por vertice a interpolar"""
    V = list(map(np.array, V)); g = list(g); X = [list(e) for e in extra]; no = {}; out = []
    def meio(a, b):
        k = (min(a, b), max(a, b))
        if k not in no:
            t = g[a] / (g[a] - g[b]); t = min(1., max(0., t)); no[k] = len(V); V.append(V[a] + t * (V[b] - V[a])); g.append(0.)
            for e in X: e.append(e[a] + t * (e[b] - e[a]))
        return no[k]
    for f in F:
        q = [g[i] >= 0 for i in f]
        if all(q): out.append(f); continue
        if not any(q): continue
        r = []
        for i, a in enumerate(f):
            b = f[(i + 1) % len(f)]
            if g[a] >= 0: r.append(a)
            if (g[a] >= 0) != (g[b] >= 0): r.append(meio(a, b))
        r = [a for i, a in enumerate(r) if a != r[i - 1]]
        if len(r) >= 3: out.append(tuple(r))
    us = sorted({i for f in out for i in f}); mp = {u: i for i, u in enumerate(us)}; return np.array([V[u] for u in us]), [tuple(mp[i] for i in f) for f in out], [np.array([e[u] for u in us]) for e in X]
def objeto(n, V, F, mats=("Tecido",), idx=None):
    me = bpy.data.meshes.new(n); me.from_pydata([tuple(map(float, v)) for v in V], [], F); o = bpy.data.objects.new(n, me); bpy.context.collection.objects.link(o)
    for m in mats: me.materials.append(mat(m, CORES[m], .85 if m in ("Tecido", "Detalhe", "Dentro") else .4))
    if idx is not None: me.polygons.foreach_set("material_index", idx)
    me.polygons.foreach_set("use_smooth", np.ones(len(F), bool)); me.update(); return o
def limpa(o, d=.0035):
    import bmesh; b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b, verts=b.verts, dist=d); bmesh.ops.dissolve_degenerate(b, edges=b.edges, dist=1e-4)
    # ilhas soltas
    vis = set(); g = []
    for v in b.verts:
        if v in vis: continue
        p = [v]; vis.add(v); q = []
        while p: a = p.pop(); q.append(a); [(vis.add(k), p.append(k)) for e in a.link_edges for k in [e.other_vert(a)] if k not in vis]
        g.append(q)
    m = max(map(len, g)); [bmesh.ops.delete(b, geom=q, context="VERTS") for q in g if len(q) < m * .25]; b.to_mesh(o.data); b.free()
def bordas(o):
    """contornos abertos como listas ordenadas de vertices"""
    c = {}
    for p in o.data.polygons:
        for e in p.edge_keys: c[e] = c.get(e, 0) + 1
    A = {}; [(A.setdefault(a, []).append(b), A.setdefault(b, []).append(a)) for (a, b), k in c.items() if k == 1]; out = []; vis = set()
    for a in A:
        if a in vis: continue
        L = [a]; vis.add(a)
        while True:
            p = [k for k in A[L[-1]] if k not in vis]
            if not p: break
            L.append(p[0]); vis.add(p[0])
        if len(L) > 8: out.append(L)
    return out
def alisa_borda(o, n=10):
    V = V_(o)
    for L in bordas(o):
        L = np.array(L)
        for _ in range(n): V[L] += .5 * ((V[np.roll(L, 1)] + V[np.roll(L, -1)]) / 2 - V[L])
    o.data.vertices.foreach_set("co", V.ravel()); o.data.update()
def afasta(c, o, dmin, voltas=3):
    """mantem a peca a pelo menos dmin (funcao do ponto) da pele"""
    V = V_(o); F = [tuple(p.vertices) for p in o.data.polygons]
    for k in range(voltas):
        mv = np.zeros(len(V), bool)
        for i, v in enumerate(V):
            p, n, _, d = c.bvh.find_nearest(Vector(v), .12)
            if p is None: continue
            h = (Vector(v) - p).dot(n); q = dmin(v)
            if h < q and (d < .05 or h < 0): V[i] = np.array(p) + np.array(n) * q; mv[i] = True
        if k < voltas - 1 and mv.any(): V = V + .35 * (suaviza(V, F, 1, 1.) - V) * mv[:, None]
    o.data.vertices.foreach_set("co", V.ravel()); o.data.update()
def simula(c, o, preso=None, quadros=26, folga=.04, massa=.25, tens=20, dobra=.6, vento=1.):
    sc = bpy.context.scene; sc.frame_start, sc.frame_end = 1, quadros; m = o.modifiers.new("pano", "CLOTH"); s = m.settings; s.quality = 6; s.mass = massa; s.air_damping = vento; s.tension_stiffness = s.compression_stiffness = tens; s.shear_stiffness = tens * .5; s.bending_stiffness = dobra; s.tension_damping = s.compression_damping = 12; s.bending_damping = 1; s.shrink_min = -folga; s.shrink_max = -folga; m.collision_settings.collision_quality = 3; m.collision_settings.distance_min = .003; m.collision_settings.use_self_collision = False
    if preso is not None: g = o.vertex_groups.new(name="_p"); [g.add([i], float(w), "REPLACE") for i, w in enumerate(preso) if w > 0]; s.vertex_group_mass = "_p"; s.pin_stiffness = 3
    m.point_cache.frame_start, m.point_cache.frame_end = 1, quadros
    for f in range(1, quadros + 1): sc.frame_set(f)
    d = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(d); X = np.empty(len(o.data.vertices) * 3); e.data.vertices.foreach_get("co", X); V0 = V_(o); X = X.reshape(-1, 3); o.modifiers.clear(); o.vertex_groups.clear(); o.data.vertices.foreach_set("co", X.ravel()); o.data.update(); sc.frame_set(1); return float(np.abs(X - V0).max())
def borda_grossa(o, e=.003): aplica(o, "SOLIDIFY", thickness=e, offset=-1, use_rim=True, use_rim_only=True, use_even_offset=False)
def faixa(P, prof, fecha=True):
    """varre um perfil (funcao i,t -> deslocamento 3D) ao longo de uma lista de pontos"""
    n = len(P); m = len(prof(0)); V = [np.array(p) + np.array(q) for i, p in enumerate(P) for q in prof(i)]; F = [(i * m + j, ((i + 1) % n) * m + j, ((i + 1) % n) * m + j + 1, i * m + j + 1) for i in range(n if fecha else n - 1) for j in range(m - 1)]; return V, F
def tubo(P, r, n=8):
    V, F = [], []
    for i, p in enumerate(P):
        t = np.array(P[min(i + 1, len(P) - 1)]) - np.array(P[max(i - 1, 0)]); t = t / np.linalg.norm(t); a = np.cross(t, (0, 0, 1.) if abs(t[2]) < .9 else (1., 0, 0)); a /= np.linalg.norm(a); b = np.cross(t, a); V += [np.array(p) + r * (math.cos(q) * a + math.sin(q) * b) for q in np.linspace(0, 2 * math.pi, n, False)]
    for i in range(len(P) - 1): F += [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for j in range(n)]
    F += [tuple(range(n))[::-1], tuple(range((len(P) - 1) * n, len(P) * n))]; return V, F
def disco(p, n, r, e=.002, k=12):
    n = np.array(n) / np.linalg.norm(n); a = np.cross(n, (0, 0, 1.) if abs(n[2]) < .95 else (0, 1., 0)); a /= np.linalg.norm(a); b = np.cross(n, a); T = np.linspace(0, 2 * math.pi, k, False); V = [np.array(p) + r * (math.cos(t) * a + math.sin(t) * b) for t in T] + [np.array(p) + r * .85 * (math.cos(t) * a + math.sin(t) * b) + n * e for t in T]; return V, [tuple(range(k, 2 * k))] + [(j, (j + 1) % k, k + (j + 1) % k, k + j) for j in range(k)]
def na_frente(o, x, z, d=.002, tras=False):
    """ponto e normal da peca visto de frente (ou de tras) em x, z"""
    b = bvhtree.BVHTree.FromObject(o, bpy.context.evaluated_depsgraph_get()); s = 1 if tras else -1; p, n, _, _ = b.ray_cast(Vector((x, s * .8, z)), Vector((0, -s, 0)))
    if p is None: return None, None
    n = n if n.y * s > 0 else -n; return np.array(p + n * d), np.array(n)
# ------------------------------------------------------------------ cima
def gola_campo(V, cx, ax, bf, bb, v=0.):
    """abertura do pescoco vista de cima: elipse (v > 0 afunila a frente em V)"""
    y = V[:, 1] - cx; f = y < 0; r = np.hypot(V[:, 0] / ax * np.where(f, 1 + v * np.clip(-y / bf, 0, 1.5), 1), y / np.where(f, bf, bb)); return np.where(V[:, 2] > 1.33, (r - 1) * .07, PEQ)
def torso(c, manga, barra, folga=.012, cint=.012, gola=(.080, .078, .066, 0.), vox=.011, cava=None, solto_manga=.008, aberto=0., alisa=8, sim=True, barra_f=None, **k):
    if c.fem: gola = (gola[0] * .90, gola[1] * .97, gola[2] * .92, gola[3])
    V, F = c.malha(vox, alisa); S = c.sinais(V); N = normais(V, F); pes = c.b["neck_01"]; L = S["L1"]; g = np.where(S["braco"] > .5, manga * L - S["tb"], PEQ) if cava is None else (cava - S["braco"]) * .09; zb = barra if barra_f is None else barra_f(V); g = np.minimum(g, np.where(S["braco"] < .5, V[:, 2] - zb, PEQ)); g = np.minimum(g, np.where(S["braco"] < .6, gola_campo(V, pes[1] - .004, *gola) if not k.get("nuca") else np.where((V[:, 1] > pes[1] - .004) & (N[:, 1] > 0), np.maximum(gola_campo(V, pes[1] - .004, *gola), pes[2] + k["nuca"] - V[:, 2]), gola_campo(V, pes[1] - .004, *gola)), PEQ)); g = np.where((V[:, 2] > pes[2] + .035), -1, g)
    if aberto: g = np.where((V[:, 1] < pes[1]) & (N[:, 1] < 0) & (np.abs(V[:, 0]) < .2) & (S["braco"] < .4), np.minimum(g, np.abs(V[:, 0]) - aberto * (1 + .5 * ss(1.1, 1.45, V[:, 2]))), g)
    z = V[:, 2]; d = folga + cint * ss(c.b["neck_01"][2] - .2, 1.05, z) * (S["braco"] < .4) + solto_manga * ss(.0, max(.3, manga) * L, S["tb"]) * (S["braco"] > .5); W = V + N * d[:, None]
    # tecido nao entra na cintura nem entre os seios: envolve por fora
    if not k.get("justo"):
        t = S["braco"] < .5; ang = np.arctan2(W[:, 0], -(W[:, 1] - .0)); rr = np.hypot(W[:, 0], W[:, 1]); bi = np.round((ang + math.pi) / (2 * math.pi) * 48).astype(int) % 48; zi = np.clip(((1.45 - z) / .02).astype(int), 0, 40); R = np.zeros((41, 48)); np.maximum.at(R, (zi[t & (z < 1.45)], bi[t & (z < 1.45)]), rr[t & (z < 1.45)])
        for i in range(1, 41): R[i] = np.maximum(R[i], R[i - 1] * k.get("cai", .985))
        for _ in range(3): R = (np.roll(R, 1, 1) + 2 * R + np.roll(R, -1, 1)) / 4
        al = np.maximum(rr, R[zi, bi] * .995); m = t & (z < 1.40) & (z > barra - .03); f = np.where(m, 1 + (al / np.maximum(rr, 1e-6) - 1) * ss(1.40, 1.30, z), 1); W[:, 0] *= f; W[:, 1] *= f
    W = suaviza(W, F, 3); W, F, (tb, br) = corta(W, F, g, (S["tb"], S["braco"])); o = objeto("peca", W, F); limpa(o); alisa_borda(o)
    if sim: simula(c, o, preso=np.where(np.abs(gola_campo(V_(o), pes[1] - .004, *gola)) < .014, .7, 0), folga=k.get("pano", .035), massa=k.get("massa", .2), dobra=k.get("dobra", .35), tens=k.get("tens", 18), quadros=k.get("quadros", 24))
    q = k.get("dmin", .006); zc = 1.06; afasta(c, o, lambda v: q + .008 * max(0., min(1., (zc - v[2]) / .06)) if abs(v[0]) < .24 else q); alisa_borda(o, 4); return o
def barra_reta(o, faixa_=.05):
    """a barra de baixo fica numa linha so, sem bicos, e as dobras morrem perto dela"""
    L = min(bordas(o), key=lambda b: V_(o)[b][:, 2].mean()); V = V_(o); B = V[L]; a = np.arctan2(B[:, 0], -B[:, 1]); T = np.linspace(-math.pi, math.pi, 72, False); i = np.argsort(a); z = np.interp(T, a[i], B[i, 2], period=2 * math.pi); r = np.interp(T, a[i], np.hypot(B[i, 0], B[i, 1]), period=2 * math.pi); r0, z0 = r.copy(), z.copy()
    for _ in range(60): z = (np.roll(z, 1) + 2 * z + np.roll(z, -1)) / 4
    for _ in range(4): r = (np.roll(r, 1) + 2 * r + np.roll(r, -1)) / 4
    A = np.arctan2(V[:, 0], -V[:, 1]); S = np.interp(A, T, z0, period=2 * math.pi); k = np.clip(1 - (V[:, 2] - S) / faixa_, 0, 1) * (np.hypot(V[:, 0], V[:, 1]) < np.interp(A, T, r0, period=2 * math.pi) + .06); f = np.interp(A, T, r / np.maximum(r0, 1e-6), period=2 * math.pi)
    V[:, 2] += k * (np.interp(A, T, z, period=2 * math.pi) - S); V[:, :2] *= (1 + (f - 1) * k)[:, None]; V[L, 2] = np.interp(a, T, z, period=2 * math.pi); o.data.vertices.foreach_set("co", V.ravel()); o.data.update()
def marca(o, c, f, slot, voltas=10):
    """passa para outro material a parte em que o campo f(pontos, sinais) >= 0; a malha e cortada na linha, sem serrilhado"""
    if slot not in [m.name for m in o.data.materials]: o.data.materials.append(mat(slot, CORES[slot], .8))
    k = [m.name for m in o.data.materials].index(slot); V = V_(o); g = np.asarray(f(V, c.sinais(V)), float); me = o.data; E = np.array([e.vertices[:] for e in me.edges]); n = np.maximum(np.bincount(E.ravel(), minlength=len(V)), 1)
    for _ in range(voltas): q = g * n; np.add.at(q, E[:, 0], g[E[:, 1]]); np.add.at(q, E[:, 1], g[E[:, 0]]); g = q / (2 * n)
    F = [tuple(p.vertices) for p in me.polygons]; I = [p.material_index for p in me.polygons]; Vs, Fs, Is = [], [], []
    for sg in (1, -1):
        for m in sorted(set(I)):
            f_ = [q for q, i in zip(F, I) if i == m]; v_, q_, _ = corta(V, f_, g * sg)
            if len(q_): b = len(Vs); Vs += list(v_); Fs += [tuple(i + b for i in q) for q in q_]; Is += [k if sg > 0 else m] * len(q_)
    import bmesh; mt = list(me.materials); me.clear_geometry(); me.from_pydata([tuple(map(float, v)) for v in Vs], [], Fs); me.polygons.foreach_set("material_index", Is); me.polygons.foreach_set("use_smooth", np.ones(len(Fs), bool)); b = bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b, verts=b.verts, dist=.0008); b.to_mesh(me); b.free()
BR = lambda S, v: np.where(S["braco"] > .5, v, -1.)
def anel_gola(o, c): L = [b for b in bordas(o) if V_(o)[b][:, 2].mean() > 1.38 and np.abs(V_(o)[b][:, 0]).max() < .17]; return max(L, key=lambda b: V_(o)[b][:, 2].mean()) if L else None
def ordena(o, L):
    P = V_(o)[L]; ce = P.mean(0); a = np.arctan2(P[:, 0] - ce[0], -(P[:, 1] - ce[1])); T = np.linspace(-math.pi, math.pi, 64, False); i = np.argsort(a); Q = np.stack([np.interp(T, a[i], P[i, k], period=2 * math.pi) for k in range(3)], 1)
    for _ in range(3): Q = (np.roll(Q, 1, 0) + 2 * Q + np.roll(Q, -1, 0)) / 4
    return T, Q, ce
def ribana(o, c, alt=.016, sobe=.010, esp=.0035, slot="Detalhe"):
    T, Q, ce = ordena(o, anel_gola(o, c)); u = Q - ce; u[:, 2] = 0; u /= np.linalg.norm(u, axis=1)[:, None]; V, F = faixa(Q, lambda i: [u[i] * (.004) + (0, 0, -alt * .55), u[i] * (.0045 + esp * .3), -u[i] * .004 + (0, 0, sobe), -u[i] * .0075 + (0, 0, sobe * .75), -u[i] * .004 + (0, 0, -.004)]); return objeto("ribana", V, F, (slot,))
def colarinho(o, c, slot="Tecido", alt=.032, aba=.052, abre=.14, ponta=.022):
    """pe de gola em pe e aba dobrada para fora, aberta na frente"""
    T, Q, ce = ordena(o, anel_gola(o, c)); T2 = np.linspace(-math.pi + 1e-3, math.pi - 1e-3, 72); s = np.sign(T2); T2 = np.linspace(abre, 2 * math.pi - abre, 72); Q = np.stack([np.interp(T2, np.concatenate([T, T + 2 * math.pi]), np.concatenate([Q[:, k], Q[:, k]])) for k in range(3)], 1); u = Q - ce; u[:, 2] = 0; u /= np.linalg.norm(u, axis=1)[:, None]; fr = np.array([max(0, 1 - min(t, 2 * math.pi - t) / .75) for t in T2]); L = lambda i: 1 + .25 * fr[i]
    def p(i): a = alt * (1 - .28 * fr[i]); b = aba * L(i); return [(0, 0, -.004), -u[i] * .004 + (0, 0, a * .6), -u[i] * .006 + (0, 0, a), u[i] * .001 + (0, 0, a + .004), u[i] * .009 + (0, 0, a - .006), u[i] * (.017 + .006 * fr[i]) + (0, 0, a - b * .55), u[i] * (.024 + .010 * fr[i]) + (0, -.004 * fr[i], a - b - ponta * fr[i] ** 2)]
    V, F = faixa(Q, p, False); g = objeto("colarinho", V, F, (slot,)); aplica(g, "SOLIDIFY", thickness=.0022, offset=0); return g
def carcela(o, z0, z1, botoes, larg=.017, slot="Tecido", bot="Aviamento"):
    Z = np.linspace(z1, z0, 14); V, F = [], []; J = []
    for z in Z:
        for x, d in ((-larg, .0005), (-larg * .97, .0028), (larg * .97, .0028), (larg, .0005)):
            p, n = na_frente(o, x, z, d); V.append(p if p is not None else V[-1])
    F = [(i * 4 + j, (i + 1) * 4 + j, (i + 1) * 4 + j + 1, i * 4 + j + 1) for i in range(len(Z) - 1) for j in range(3)]; J.append(objeto("carcela", V, F, (slot,)))
    for z in np.linspace(z1 - .012, z0 + .015, botoes) if botoes else ():
        p, n = na_frente(o, 0, z, .003)
        if p is not None: J.append(objeto("botao", *disco(p, n, .0055), (bot,)))
    return J
def bolso(o, x, z, w, h, slot="Tecido", tras=False, d=.004):
    m = 10; sy = 1 if tras else -1; P = np.zeros((m + 1, m + 1, 3)); ult = None
    for i in range(m + 1):
        for j in range(m + 1):
            p, n = na_frente(o, x + w * (i / m - .5), z + h * (.5 - j / m) + (-.010 if j == m and 1 < i < m - 1 else 0), 0, tras); ult = p if p is not None else ult; P[i, j] = ult if ult is not None else 0
    Y = P[..., 1] * sy; Y0 = Y.copy()                                   # o bolso fica esticado sobre as dobras do pano
    for _ in range(6): A = np.pad(Y, 1, mode="edge"); Y = np.maximum((A[:-2, 1:-1] + A[2:, 1:-1] + A[1:-1, :-2] + A[1:-1, 2:]) / 4, Y0)
    E = np.zeros_like(Y); E[1:-1, 1:-1] = 1; P[..., 1] = sy * np.where(E > 0, Y + d, Y0 + d * .2); V = list(P.reshape(-1, 3))
    F = [(i * (m + 1) + j, i * (m + 1) + j + 1, (i + 1) * (m + 1) + j + 1, (i + 1) * (m + 1) + j) for i in range(m) for j in range(m)]; F = [f[::-1] for f in F] if tras else F; return objeto("bolso", V, F, (slot,))
def camiseta(c): o = torso(c, .56, .90, folga=.010, cint=.014); barra_reta(o); return [o, ribana(o, c, slot="Tecido")]
def regata(c): o = torso(c, 0, .91, folga=.007, cint=.012, cava=.30, gola=(.105, .118, .085, 0.), pano=.02); alisa_borda(o, 14); barra_reta(o); borda_grossa(o); return [o]
def polo(c): o = torso(c, .54, .90, folga=.010, cint=.013, gola=(.076, .070, .064, 0.)); marca(o, c, lambda C, S: BR(S, S["tb"] - .54 * S["L1"] + .020), "Detalhe"); return [o, colarinho(o, c, "Detalhe", .026, .046), *carcela(o, 1.34, 1.455, 3)]
def camisa(c): o = torso(c, 1.88, .87, folga=.010, cint=.013, gola=(.076, .072, .064, 0.), solto_manga=.013, dobra=.8, barra_f=lambda V: .865 + .03 * ss(.06, .16, np.abs(V[:, 0]))); marca(o, c, lambda C, S: BR(S, S["tb"] - S["L1"] - .88 * S["L2"] + .045), "Tecido"); return [o, colarinho(o, c, "Tecido"), *carcela(o, .90, 1.455, 7), bolso(o, .085 if not c.fem else .08, 1.33, .085, .095)]
def moletom(c):
    o = torso(c, 1.90, .925, folga=.020, cint=.020, gola=(.088, .082, .074, 0.), solto_manga=.016, vox=.0145, massa=.45, dobra=3., pano=.05, dmin=.012, cai=.99); marca(o, c, lambda C, S: np.where(S["braco"] > .5, S["tb"] - S["L1"] - .90 * S["L2"] + .050, .970 - C[:, 2]), "Detalhe")
    T, Q, ce = ordena(o, anel_gola(o, c)); u = Q - ce; u[:, 2] = 0; u /= np.linalg.norm(u, axis=1)[:, None]; k = ss(.35, 2.6, np.abs(T)); V, F = faixa(Q, lambda i: [u[i] * .003 + (0, 0, -.012), u[i] * (.022 + .050 * k[i]) + (0, 0, -.022 - .075 * k[i]), u[i] * (.030 + .075 * k[i]) + (0, 0, -.004 - .055 * k[i]), u[i] * (.026 + .070 * k[i]) + (0, 0, .016 + .018 * k[i]), u[i] * (.008 + .030 * k[i]) + (0, 0, .022 + .036 * k[i]), u[i] * (-.004 + .010 * k[i]) + (0, 0, .012 + .012 * k[i]), u[i] * (.012 + .03 * k[i]) + (0, 0, -.006 - .02 * k[i])]); cap = objeto("capuz", V, F); aplica(cap, "SUBSURF", levels=1); J = [o, cap]
    for s in (-1, 1): P = [na_frente(o, s * (.028 + .004 * math.sin(i)), 1.445 - i * .022, .006)[0] for i in range(9)]; J.append(objeto("cordao", *tubo([p for p in P if p is not None], .0028, 6), ("Detalhe",)))
    J.append(bolso(o, 0, 1.075, .27, .155, d=.007)); return J
def jaqueta(c):
    zb = .955 if c.fem else .915; o = torso(c, 1.90, zb, folga=.022, cint=.016, gola=(.086, .080, .072, 0.), solto_manga=.016, vox=.0145, aberto=.036, massa=.5, dobra=5., pano=.03, dmin=.015, quadros=18, cai=.99, nuca=-.015); aplica(o, "DECIMATE", ratio=.55); marca(o, c, lambda C, S: np.where(S["braco"] > .5, S["tb"] - S["L1"] - .90 * S["L2"] + .040, zb + .035 - C[:, 2]), "Dentro", 1); borda_grossa(o, .006); d = torso(c, .25, .95, folga=.006, cint=.004, sim=False, justo=True, vox=.014); d.data.materials[0] = mat("Detalhe", CORES["Detalhe"], .85); J = [o, d]
    B = V_(o); M = [i for i in range(len(B)) if abs(B[i, 0]) < .075 and B[i, 1] < 0 and .93 < B[i, 2] < 1.44]
    for s in (-1, 1):
        Z = np.linspace(.93, 1.44, 22); P = []
        for z in Z:
            L = [B[i] for i in M if B[i, 0] * s > 0 and abs(B[i, 2] - z) < .02]
            if L:
                q = min(L, key=lambda p: abs(p[0])) + (0, -.003, 0)
                if not P or np.linalg.norm(q - P[-1]) > .004: P.append(q)      # ponto repetido gera tubo sem direcao
        if len(P) > 3: J.append(objeto("ziper", *tubo(P, .0035, 6), ("Aviamento",)))
    pes = c.b["neck_01"]; L = [i for b in bordas(o) for i in b if B[i, 2] > 1.42 and abs(B[i, 0]) < .13]; ce = np.array((0, pes[1], 0)); A = np.arctan2(B[L, 0], -(B[L, 1] - ce[1])) % (2 * math.pi); k = np.argsort(A); T = np.linspace(.45, 2 * math.pi - .45, 60); Q = np.stack([np.interp(T, A[k], B[L][k, j]) for j in range(3)], 1)
    for _ in range(4): Q[1:-1] = (Q[:-2] + 2 * Q[1:-1] + Q[2:]) / 4
    u = Q - Q.mean(0); u[:, 2] = 0; u /= np.linalg.norm(u, axis=1)[:, None]; V, F = faixa(Q, lambda i: [u[i] * .010 + (0, 0, -.010), u[i] * .009 + (0, 0, .015), u[i] * .004 + (0, 0, .040), -u[i] * .004 + (0, 0, .043), -u[i] * .006 + (0, 0, .01), -u[i] * .004 + (0, 0, -.015)], False); J.append(objeto("gola", V, F, ("Dentro",))); [J.append(bolso(o, s * .12, 1.06, .02, .13, "Dentro", d=.003)) for s in (-1, 1)]; return J
def futebol(c): o = torso(c, .62, .885, folga=.014, cint=.018, gola=(.078, .085, .064, .9), solto_manga=.014, massa=.2, dobra=.5, pano=.028); alisa_borda(o, 14); barra_reta(o); marca(o, c, lambda C, S: BR(S, S["tb"] - .62 * S["L1"] + .024), "Detalhe"); return [o, ribana(o, c, .018, .004)]
def manga_longa(c): o = torso(c, 1.93, .93, folga=.0055, cint=.004, solto_manga=.001, justo=True, sim=False, vox=.010); borda_grossa(o); return [o, ribana(o, c, .012, .006, .002, "Tecido")]
def cropped(c): o = torso(c, .30, 1.10, folga=.007, cint=.006, gola=(.094, .100, .070, .2), pano=.02); return [o, ribana(o, c, .010, .004, .002, "Tecido")]
# ------------------------------------------------------------------ baixo
def calca(c, barra, folga=(.007, .010, .014), cos_z=1.03, vox=.011, sim=True, pano=.03, dobra=1.5, massa=.35, franze=0., joelho=0., dmin=.004, alisa=6):
    V, F = c.malha(vox, alisa); S = c.sinais(V); N = normais(V, F); z = V[:, 2]; kn, q = c.b["calf_l"][2], c.b["thigh_l"][2]; d = np.interp(z, [barra, kn, q, 1.03], [folga[2], folga[1], folga[0], .005]); W = V + N * d[:, None]
    if franze: W += N * (franze * ss(barra + .02, barra + .12, z) * ss(kn, kn - .15, z))[:, None]
    # perna de tecido e um tubo: preenche a cava do joelho e da canela
    m = (z < q - .06) & (S["perna"] > .5); A = np.abs(W[:, 0]) - S["px"]; B = W[:, 1] - S["py"]; r = np.hypot(A, B); an = np.arctan2(B, A); bi = np.round((an + math.pi) / (2 * math.pi) * 24).astype(int) % 24; zi = np.clip(((q - .06 - z) / .02).astype(int), 0, 44); R = np.zeros((45, 24)); np.maximum.at(R, (zi[m], bi[m]), r[m])
    for i in range(1, 45): R[i] = np.maximum(R[i], R[i - 1] * joelho)
    for _ in range(3): R = (np.roll(R, 1, 1) + 2 * R + np.roll(R, -1, 1)) / 4
    if joelho: f = np.where(m, 1 + (np.maximum(r, R[zi, bi]) / np.maximum(r, 1e-6) - 1) * ss(q - .06, q - .16, z), 1); W[:, 0] = np.sign(W[:, 0]) * (S["px"] + A * f); W[:, 1] = S["py"] + B * f
    W = suaviza(W, F, 3); cz = cos_z + .012 * ss(-.05, .1, V[:, 1]); g = np.minimum(np.where(S["braco"] > .3, -1, PEQ), np.minimum(cz - z, z - barra)); W, F, _ = corta(W, F, g); o = objeto("peca", W, F); limpa(o); alisa_borda(o)
    if sim: Z = V_(o)[:, 2]; simula(c, o, preso=np.clip(ss(.97, 1.0, Z), 0, 1) + (Z < barra + .025) * .35 * (barra < .3), folga=pano, massa=massa, dobra=dobra, tens=25)
    afasta(c, o, lambda v: dmin if v[2] > .95 else dmin + .002 + .012 * max(0., min(1., (.24 - v[2]) / .06)) * (barra < .3) * (not franze)); alisa_borda(o, 4); return o
def cos_(o, c, z, slot="Tecido", alt=.036, passantes=True):
    """cos com volta, botao e passantes"""
    L = max(bordas(o), key=lambda b: V_(o)[b][:, 2].mean()); T, Q, ce = ordena(o, L); u = Q - ce; u[:, 2] = 0; u /= np.linalg.norm(u, axis=1)[:, None]; V, F = faixa(Q, lambda i: [u[i] * .0025 + (0, 0, -alt), u[i] * .0045 + (0, 0, -alt + .002), u[i] * .0042 + (0, 0, .002), u[i] * .001 + (0, 0, .003), -u[i] * .004 + (0, 0, -.01)]); J = [objeto("cos", V, F, (slot,))]
    if passantes:
        for t in (-2.6, -1.6, -.55, .55, 1.6, 2.6): i = int((t + math.pi) / (2 * math.pi) * 64); e = np.cross((0, 0, 1), u[i]); p = Q[i]; V = [p + u[i] * d + e * s * .005 + (0, 0, h) for h, d in ((-alt - .004, .003), (-alt + .002, .008), (.0, .008), (.006, .003)) for s in (-1, 1)]; J.append(objeto("passante", V, [(k * 2, k * 2 + 1, k * 2 + 3, k * 2 + 2) for k in range(3)], (slot,)))
        J.append(objeto("botao", *disco(Q[32] + u[32] * .006 + (0, 0, -alt / 2), u[32], .008), ("Aviamento",)))
    return J
def jeans(c): o = calca(c, .078, folga=(.006, .009, .014), joelho=.978, dobra=4., pano=.045); borda_grossa(o); return [o, *cos_(o, c, 1.03), *[bolso(o, s * .085, .90, .115, .125, tras=True) for s in (-1, 1)]]
def social(c): o = calca(c, .070, folga=(.009, .018, .026), joelho=.992, dobra=2., pano=.02, massa=.3); borda_grossa(o); return [o, *cos_(o, c, 1.03, alt=.034)]
def jogger(c): o = calca(c, .115, folga=(.013, .020, .004), franze=.016, joelho=0, dobra=1.2, pano=.06); marca(o, c, lambda C, S: .165 - C[:, 2], "Detalhe"); return [o, *cos_(o, c, 1.03, "Detalhe", .042, False), *[objeto("cordao", *tubo([na_frente(o, s * (.012 + .002 * i), 1.0 - .016 * i, .008)[0] for i in range(8)], .0025, 6), ("Detalhe",)) for s in (-1, 1)]]
def bermuda(c): o = calca(c, .485, folga=(.010, .022, .026), joelho=.995, dobra=2.5, pano=.03); borda_grossa(o, .004); return [o, *cos_(o, c, 1.03), *[bolso(o, s * .085, .90, .11, .12, tras=True) for s in (-1, 1)]]
def short(c): o = calca(c, .66, folga=(.012, .024, .024), joelho=.998, dobra=.2, massa=.12, pano=.06); marca(o, c, lambda C, S: np.minimum(np.abs(C[:, 0]) - S["px"] - .02, .024 - np.abs(C[:, 1] - S["py"])), "Detalhe"); return [o, *cos_(o, c, 1.03, "Tecido", .038, False)]
def legging(c): o = calca(c, .10, folga=(.0035, .0035, .003), sim=False, cos_z=1.07, vox=.010, dmin=.003); borda_grossa(o, .002); return [o]
def saia(c, topo=1.045, barra=.60, abre=1.0):
    X = c.X[(c.X[:, 2] > barra) & (np.abs(c.X[:, 0]) < .30)]; S = c.sinais(X); X = X[S["braco"] < .2]; T = np.linspace(-math.pi, math.pi, 96, False); Z = np.arange(topo, barra - .001, -.012); R = np.zeros((len(Z), 96)); cy = .0
    for i, z in enumerate(Z):
        P = X[np.abs(X[:, 2] - z) < .012]; a = np.arctan2(P[:, 0], -(P[:, 1] - cy)); r = np.hypot(P[:, 0], P[:, 1] - cy)
        for j, t in enumerate(T): d = np.abs((a - t + math.pi) % (2 * math.pi) - math.pi); w = d < .5; R[i, j] = (r[w] * np.cos(d[w])).max() if w.any() else 0
        if i: R[i] = np.maximum(R[i], R[i - 1] * (1.0 if z < .93 else .99))
    R += .006; k = np.clip((.95 - Z) / .35, 0, 1)[:, None]; R = R + k * (.05 * abre + .012 * np.sin(T * 9)[None] * k); lim = (R[Z > .84] * np.abs(np.sin(T))[None]).max() + .009; q = lim / np.maximum(np.abs(np.sin(T)), .05); R = np.where(Z[:, None] < .97, np.minimum(R, np.maximum(q[None], lim * .8)), R); V = [(math.sin(t) * R[i, j], cy - math.cos(t) * R[i, j], z) for i, z in enumerate(Z) for j, t in enumerate(T)]; F = [(i * 96 + j, (i + 1) * 96 + j, (i + 1) * 96 + (j + 1) % 96, i * 96 + (j + 1) % 96) for i in range(len(Z) - 1) for j in range(96)]; o = objeto("peca", V, F); simula(c, o, preso=ss(.985, 1.02, V_(o)[:, 2]), pano=None, folga=.02, dobra=.4, massa=.2) if False else simula(c, o, preso=ss(.985, 1.02, V_(o)[:, 2]), folga=.02, dobra=.4, massa=.2); afasta(c, o, lambda v: .005); borda_grossa(o); o["saia"] = 1; return [o]
def enfia(c, o, z0, z1, d=.003):
    V = V_(o)
    for i, v in enumerate(V):
        k = float(ss(z0, z1, v[2]))
        if k > 0: p, n, _, _ = c.bvh.find_nearest(Vector(v), .3); V[i] = v + k * (np.array(p) + np.array(n) * d - v) if p is not None else v
    o.data.vertices.foreach_set("co", V.ravel()); o.data.update()
def vestido(c):
    o = torso(c, 0, 1.03, folga=.006, cint=.004, cava=.34, gola=(.100, .112, .080, .1), justo=True, pano=.015); borda_grossa(o); enfia(c, o, 1.10, 1.075); s = saia(c, 1.085, .56, 1.0); return [o, *s]
# ------------------------------------------------------------------ calcados
def pe(c, lado):
    """contorno da sola e altura do peito do pe a partir da malha do corpo"""
    X = c.X[(np.sign(c.X[:, 0]) == lado) & (c.X[:, 2] < .16)]; return X
def forma(c, s, folga, cano, bico=0., salto=0.):
    """casco do pe em aneis transversais: y ao longo do pe (frente = -Y)"""
    X = pe(c, s); y0, y1 = X[:, 1].min() - .008 - bico, X[X[:, 2] < .05][:, 1].max() + .006; n = 34; Y = np.linspace(y0, y1, n); A = []
    f = X[X[:, 1] < X[:, 1].min() + .04][:, 0].mean(); t = X[(X[:, 1] > y1 - .05) & (X[:, 2] < .05)][:, 0].mean()
    for i, y in enumerate(Y):
        P = X[(np.abs(X[:, 1] - y) < .010) & (X[:, 2] < cano)]; k = i / (n - 1)
        if len(P) < 4: P = X[np.argsort(np.abs(X[:, 1] - y))[:40]]
        B = P[P[:, 2] < .045] if (P[:, 2] < .045).sum() > 3 else P; A.append((B[:, 0].min(), B[:, 0].max(), P[:, 2].max()))
    A = np.array(A); 
    for _ in range(3): A[1:-1] = (A[:-2] + 2 * A[1:-1] + A[2:]) / 4
    cx = (A[:, 0] + A[:, 1]) / 2; hw = (A[:, 1] - A[:, 0]) / 2 + folga; e = np.sqrt(np.clip(1 - np.clip((Y[0] + .075 - Y) / .075, 0, 1) ** 2.4, .02, 1)); e2 = np.sqrt(np.clip(1 - np.clip((Y - Y[-1] + .045) / .045, 0, 1) ** 2.4, .02, 1)); return Y, cx, hw * e * e2, A[:, 2] + folga
def solado(Y, cx, hw, z0, z1, sobra=.004, bico=.010, slot="Solado"):
    n = len(Y); V = []; F = []; L = [(cx[i] - hw[i] - sobra, Y[i]) for i in range(n)] + [(cx[i] + hw[i] + sobra, Y[i]) for i in range(n - 1, -1, -1)]; m = len(L); lev = lambda y: bico * np.clip((Y[0] + .07 - y) / .07, 0, 1) ** 2
    for k, (z, e) in enumerate(((z0, .93), (z0 + .003, .99), ((z0 + z1) / 2, 1.), (z1 - .002, .99), (z1, .95))): V += [((x - cx[min(i, m - 1 - i)]) * e + cx[min(i, m - 1 - i)], y, z + lev(y)) for i, (x, y) in enumerate(L)]
    F = [(k * m + j, k * m + (j + 1) % m, (k + 1) * m + (j + 1) % m, (k + 1) * m + j) for k in range(4) for j in range(m)]; F += [(i, i + 1, m - 2 - i, m - 1 - i) for i in range(n - 1)]; F += [(4 * m + m - 1 - i, 4 * m + m - 2 - i, 4 * m + i + 1, 4 * m + i) for i in range(n - 1)]; return objeto("sola", V, F, (slot,))
def cabedal(c, s, Y, cx, hw, H, z0, cano, slot="Tecido", lingua=True, quad=1.):
    """parte de cima: arcos transversais ate a boca do calcado"""
    n = len(Y); m = 17; V = []; tn = c.b["foot_l"]; ab = tn[1] - .055                                       # comeca a abertura
    Hm = np.minimum(H, cano) + .003; Hm = np.maximum(Hm, z0 + .022)
    for i in range(n):
        for j in range(m): a = math.pi * j / (m - 1); q = abs(math.cos(a)) ** (.72 * quad) * np.sign(math.cos(a)); V.append((cx[i] - hw[i] * q * (1 - .10 * math.sin(a) ** 2 * ss(.3, 1., i / n)), Y[i], z0 + (Hm[i] - z0) * math.sin(a) ** .82))
    F = [(i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1) for i in range(n - 1) for j in range(m - 1)]; V = np.array(V); boca = np.array([(ss(ab - .01, ab + .012, v[1]) * ss(tn[1] + .062, tn[1] + .046, v[1])) * (np.abs(v[0] - s * abs(tn[0])) < .034) * 1. for v in V]); g = np.where((boca > .5) & (V[:, 2] > z0 + .035), -1., 1.) * .01; return V, F, g
def tenis(c, corrida=False):
    J = []
    for s in (-1, 1):
        al = .030 if corrida else .024; Y, cx, hw, H = forma(c, s, .006, .105); J.append(solado(Y, cx, hw, 0, al, .004 if not corrida else .007, .012 if corrida else .006)); X = pe(c, s); o = pano_pe(c, s, .0065, al - .006, .098, .004); J.append(o)
        tn = c.b["foot_l"]; b = bvhtree.BVHTree.FromObject(o, bpy.context.evaluated_depsgraph_get())
        for i in range(5):                                             # cadarcos acompanham o peito do pe
            y = tn[1] - .070 - i * .0165; P = []
            for x in np.linspace(-.022, .022, 9): h = b.ray_cast(Vector((s * abs(tn[0]) + x + .004 * s, y + .004 * math.sin(x * 90 + i), .3)), Vector((0, 0, -1)))[0]; P.append(np.array(h) + (0, 0, .0025) if h else None)
            P = [p for p in P if p is not None]; len(P) > 4 and J.append(objeto("cadarco", *tubo(P, .0026, 6), ("Detalhe",)))
        C = np.array([p.center for p in o.data.polygons]); o.data.materials.append(mat("Detalhe", CORES["Detalhe"], .7)); y0 = C[:, 1].min(); f = (C[:, 2] < al + .030 - .012 * ss(y0 + .02, y0 + .10, C[:, 1])) & (C[:, 1] < y0 + .07) | (C[:, 1] > tn[1] + .045) & (C[:, 2] < .075) if not corrida else np.abs((C[:, 1] - tn[1] + .05) * .8 + (C[:, 2] - .05) * 1.1 + .0) < .012; [setattr(o.data.polygons[j], "material_index", 1) for j in np.nonzero(f)[0]]
    return J
def pano_pe(c, s, d, zmin, zmax, boca=.0, vox=.006, hem=True):
    """capa do pe a partir do corpo, sem os dedos marcados"""
    k = ("pe", vox)
    if k not in c.rem:
        import bmesh; o = c.ref.copy(); o.data = c.ref.data.copy(); bpy.context.collection.objects.link(o); b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.delete(b, geom=[v for v in b.verts if v.co.z > .34], context="VERTS"); bmesh.ops.holes_fill(b, edges=b.edges); b.to_mesh(o.data); b.free(); m = o.modifiers.new("i", "DISPLACE"); m.strength = .009; m.mid_level = 0; ativa(o); bpy.ops.object.modifier_apply(modifier="i"); aplica(o, "REMESH", mode="VOXEL", voxel_size=vox); V = V_(o); F = [tuple(p.vertices) for p in o.data.polygons]; W = suaviza(V, F, 26); p = ss(-.02, -.10, V[:, 1]) * (V[:, 2] < .09); V = V + (W - V) * np.maximum(p, .5)[:, None]; c.rem[k] = (V - normais(V, F) * .0085, F); bpy.data.objects.remove(o)
    V, F = c.rem[k]; N = normais(V, F); W = V + N * d; W[:, 2] = np.maximum(W[:, 2], zmin); tn = c.b["foot_l"]; g = np.minimum(np.where(np.sign(V[:, 0]) == s, 1, -1), zmax + .010 * ss(tn[1], tn[1] + .05, V[:, 1]) - .012 * np.exp(-((V[:, 1] - tn[1]) / .025) ** 2) * (zmax < .12) - V[:, 2]); W, F, _ = corta(W, F, g); o = objeto("cabedal", W, F); limpa(o, .002); alisa_borda(o, 12)
    if hem: borda_grossa(o, .005)
    return o
def bota(c):
    J = []
    for s in (-1, 1): Y, cx, hw, H = forma(c, s, .009, .105); J += [solado(Y, cx, hw, 0, .030, .004, .006, "Dentro"), pano_pe(c, s, .010, .024, .185)]; tn = c.b["foot_l"]; b = bvhtree.BVHTree.FromObject(J[-1], bpy.context.evaluated_depsgraph_get()); [(lambda P: len(P) > 4 and J.append(objeto("cadarco", *tubo(P, .0028, 6), ("Detalhe",))))([np.array(h) + np.array(n) * .003 for x in np.linspace(-.02, .02, 7) for h, n in [b.ray_cast(Vector((s * abs(tn[0]) + x, -.4, z + .002 * math.sin(x * 80))), Vector((0, 1, 0)))[:2]] if h]) for z in np.linspace(.095, .17, 5)]
    return J
def sapatilha(c):
    J = []
    for s in (-1, 1): Y, cx, hw, H = forma(c, s, .003, .10); J += [solado(Y, cx, hw, 0, .012, .001, .003, "Dentro"), pano_pe(c, s, .004, .008, .052)]
    return J
def chinelo(c):
    J = []
    for s in (-1, 1):
        Y, cx, hw, H = forma(c, s, .004, .10); J.append(solado(Y, cx, hw, -.002, .012, .003, 0, "Solado")); X = pe(c, s); tn = c.b["foot_l"]; b = c.bvh; ty = Y[0] + .045; tx = s * abs(c.b["ball_l"][0]) - s * .012; pt = np.array((tx, ty, .012))
        for q in (-1, 1):
            i = 17; fim = np.array((cx[i] + q * (hw[i] + .001), Y[i], .012)); P = []
            for t in np.linspace(0, 1, 12): p = pt * (1 - t) + fim * t; p[0] += q * .012 * math.sin(math.pi * t); h = b.ray_cast(Vector((p[0], p[1], .25)), Vector((0, 0, -1)))[0]; P.append((p[0], p[1], max(p[2], (h.z if h else .012)) + .0025))
            V, F = [], []
            for k, p in enumerate(P): e = np.array((0, 1., 0)); w = .005 + .006 * k / 11; V += [np.array(p) - e * w, np.array(p) - e * w * .7 + (0, 0, .003), np.array(p) + e * w * .7 + (0, 0, .003), np.array(p) + e * w]
            J.append(objeto("tira", V, [(k * 4 + j, (k + 1) * 4 + j, (k + 1) * 4 + j + 1, k * 4 + j + 1) for k in range(11) for j in range(3)], ("Tecido",)))
    return J
# ------------------------------------------------------------------ uv, pesos e saida
def uv(o, c):
    me = o.data; V = V_(o); S = c.sinais(V); me.uv_layers.new(name="UVMap") if not me.uv_layers else None; U = np.zeros((len(me.loops), 2))
    for p in me.polygons:
        I = list(p.vertices); br, pr = S["braco"][I].mean(), S["perna"][I].mean() * (V[I, 2].mean() < .82)
        if br > .5: a = S["ab"][I]; r, h = .055, -S["tb"][I]
        elif pr > .5: a = np.arctan2(np.abs(V[I, 0]) - S["px"][I], -(V[I, 1] - S["py"][I])) * S["lado"][I]; r, h = .085, V[I, 2]
        else: a = np.arctan2(V[I, 0], -V[I, 1]); r, h = .16, V[I, 2]
        a = np.where(a - a[0] > math.pi, a - 2 * math.pi, np.where(a - a[0] < -math.pi, a + 2 * math.pi, a)); U[list(p.loop_indices)] = np.stack([a * r, h], 1)
    me.uv_layers[0].data.foreach_set("uv", U.ravel())
def veste(o, c, corpete=False):
    """pesos copiados do corpo; saia divide as coxas de forma suave para nao rasgar no meio"""
    [o.vertex_groups.new(name=g) for g in c.gn]; aplica(o, "DATA_TRANSFER", object=c.ref, use_vert_data=True, data_types_verts={"VGROUP_WEIGHTS"}, vert_mapping="POLYINTERP_NEAREST")
    if "saia" not in o and V_(o)[:, 2].max() > 1.2:         # blusa: a barra segue o quadril, e nao cada coxa, para nao virar um bico com as pernas abertas
        G = {g.name: g for g in o.vertex_groups}; t = {g.index: g for g in o.vertex_groups if g.name.startswith(("thigh", "calf", "foot", "ball"))}; f = 0. if corpete else .28
        for v in o.data.vertices:
            w = {g.group: g.weight for g in v.groups}; s = sum(w.get(i, 0) for i in t)
            if s > 0: [g.remove([v.index]) for i, g in t.items() if i in w]; l = float(ss(-.13, .13, v.co.x)); G["pelvis"].add([v.index], w.get(G["pelvis"].index, 0) + (1 - f) * s, "REPLACE"); G["thigh_l"].add([v.index], f * s * l, "REPLACE"); G["thigh_r"].add([v.index], f * s * (1 - l), "REPLACE")
    if "saia" in o:
        G = {g.name: g for g in o.vertex_groups}; V = V_(o)
        for i, v in enumerate(V):
            if v[2] > .99:                                             # cos: so quadril, senao abre um degrau no meio
                w = {q.group: q.weight for q in o.data.vertices[i].groups}; L = [g for g in o.vertex_groups if g.index in w and g.name.startswith(("thigh", "calf", "foot", "ball"))]; p = sum(w[g.index] for g in L); [g.remove([i]) for g in L]; G["pelvis"].add([i], w.get(G["pelvis"].index, 0) + p, "REPLACE"); continue
            k = float(ss(.995, .85, v[2])); l = float(ss(-.05, .05, v[0])); m = (1 - abs(2 * l - 1)) * .15; [G[g.name].remove([i]) for g in list(o.vertex_groups)]; p = .97 * k * (1 - m);      # sentado na bicicleta a coxa sobe quase 80 graus: tecido que so acompanha parte do giro e atravessado
            G["pelvis"].add([i], 1 - p, "REPLACE"); G["thigh_l"].add([i], p * l, "REPLACE"); G["thigh_r"].add([i], p * (1 - l), "REPLACE")
POSES = ((0, 0, 0), (14, -10, 3), (-10, 14, 3), (30, -24, 2), (-24, 30, 2), (4, 4, 9))
def posa(c, X, W, gn, pose):
    """dobra so as coxas (graus: esquerda, direita, abertura), com os pesos da peca"""
    O = X.copy()
    for lado, g, s in (("l", pose[0], 1), ("r", pose[1], -1)):
        w = W[:, [i for i, n in enumerate(gn) if n.endswith("_" + lado) and n.startswith(("thigh", "calf", "foot", "ball"))]].sum(1)[:, None]; h = c.b["thigh_" + lado]; a = math.radians(-g); b = math.radians(-s * pose[2]) * (1 if h[0] * s > 0 else -1)
        Rx = np.array([(1, 0, 0), (0, math.cos(a), -math.sin(a)), (0, math.sin(a), math.cos(a))]); Ry = np.array([(math.cos(b), 0, math.sin(b)), (0, 1, 0), (-math.sin(b), 0, math.cos(b))]); O = O + w * (((X - h) @ (Ry @ Rx).T + h) - X)
    return O

def folga_pernas(o, c, dmin, mede=False, topo=1.045):
    """a coxa nao pode furar a barra com as pernas em movimento: afasta o tecido onde alguma pose encosta. Devolve o pior aperto (m) e quantos pontos ficam abaixo do minimo"""
    gn, W = pesos(o); W = W / np.maximum(W.sum(1), 1e-6)[:, None]; F = [tuple(p.vertices) for p in o.data.polygons]; E = np.array([(q[i], q[i - 1]) for q in F for i in range(len(q))]); bra = c.W[:, [i for i, g in enumerate(c.gn) if g.startswith(("upperarm", "lowerarm", "hand", "thumb", "index", "middle", "ring", "pinky"))]].sum(1) > .3; FB = [tuple(p.vertices) for p in c.ref.data.polygons if not bra[list(p.vertices)].any() and c.X[list(p.vertices)][:, 2].min() > .35 and c.X[list(p.vertices)][:, 2].max() < 1.2 and p.normal.z > -.45 and (p.center.z > .97 or p.normal.x * (1 if p.center.x > 0 else -1) > .05 and abs(p.center.x) > .02)]; V = V_(o); ii = np.nonzero(V[:, 2] < 1.03)[0]; pio = 9.; n = 0
    PB = [(q, bvhtree.BVHTree.FromPolygons([tuple(v) for v in posa(c, c.X, c.W, c.gn, q)], FB)) for q in (((9, -6, 1), (-20, 22, 2), (22, -18, 2)) if mede else POSES)]
    for volta in range(1 if mede else 4):
        M = np.zeros_like(V); t = np.zeros(len(V))
        for q, b in PB:
            P = posa(c, V, W, gn, q)
            for i in ii:
                p, nn, _, d = b.find_nearest(Vector(P[i]), .12)
                if p is None or nn[0] ** 2 + nn[1] ** 2 < .3: continue
                d = float((Vector(P[i]) - p).dot(nn))
                if d < -.05: continue                              # encostou na outra perna, nao e furo
                if d < pio: pio = d
                if d < dmin * .5: n += 1
                k = min(dmin - d, .03)
                if d > -.05 and k > t[i]: t[i] = k; M[i] = np.array((nn[0], nn[1], 0)) * k
        if mede: return pio, n
        for _ in range(6):                                             # espalha o afastamento para a barra nao ficar serrilhada
            S = np.zeros_like(M); g = np.zeros(len(V)); np.add.at(S, E[:, 0], M[E[:, 1]]); np.add.at(S, E[:, 1], M[E[:, 0]]); np.add.at(g, E.ravel(), 1); S /= np.maximum(g, 1)[:, None]; M = np.where((np.linalg.norm(S, axis=1) > np.linalg.norm(M, axis=1))[:, None], S, .5 * M + .5 * S)
        M *= ss(topo, topo - .045, V[:, 2])[:, None]; V = V + M
    o.data.vertices.foreach_set("co", V.ravel()); o.data.update()
def acaba(J, c, sai, rel=1.):
    for o in J:
        import bmesh; b = bmesh.new(); b.from_mesh(o.data)
        if not o.name.startswith("peca"): bmesh.ops.recalc_face_normals(b, faces=b.faces)
        b.to_mesh(o.data); b.free()
        if o.name.startswith(("peca", "cabedal")) and len(o.data.polygons) > 3500 and not (sai.endswith("jaqueta") and any(m.name.startswith("Dentro") for m in o.data.materials)): aplica(o, "DECIMATE", ratio=.55)
        uv(o, c); veste(o, c, sai.endswith("vestido"))
        if "saia" in o: a = folga_pernas(o, c, .009, True); folga_pernas(o, c, .009, topo=1.075); print("PERNAS", sai, "antes", a[1], "depois", folga_pernas(o, c, .009, True)[1])
    sa = [o for o in J if "saia" in o]; ativa(*J); bpy.ops.object.join() if len(J) > 1 else None; o = bpy.context.view_layer.objects.active; o.name = sai; bpy.ops.object.vertex_group_limit_total(group_select_mode="ALL", limit=4); bpy.ops.object.vertex_group_normalize_all(lock_active=False); o.data.polygons.foreach_set("use_smooth", np.ones(len(o.data.polygons), bool))
    peca = sai.split("_", 2)[2]
    if peca in CIMA + ("moletom", "jaqueta"): d = .019; a = folga_pernas(o, c, d, True); folga_pernas(o, c, d, topo=1.045); print("PERNAS", sai, "antes", round(a[0] * 1000), "mm", a[1], "depois", *(lambda q: (round(q[0] * 1000), "mm", q[1]))(folga_pernas(o, c, d, True)))
    if peca == "jaqueta":                                              # a camiseta de baixo some para dentro da calca: empurrada junto com a jaqueta ela aparecia por fora
        V = V_(o); de = {i for p in o.data.polygons if o.data.materials[p.material_index].name.startswith("Detalhe") for i in p.vertices}; k = np.maximum(ss(1.075, 1.05, V[:, 2]), ss(.10, .13, np.abs(V[:, 0])))      # e nos lados, onde ninguem ve, fica rente ao corpo
        for i in de:
            if k[i] > 0:
                q, n, _, d = c.bvh.find_nearest(Vector(V[i]), .3)
                if q is not None: V[i] += k[i] * (np.array(q) - np.array(n) * .006 - V[i])
        o.data.vertices.foreach_set("co", V.ravel()); o.data.update()
    if sai.split("_", 2)[2] in CIMA:                                   # morfo "Dentro": a barra entra por baixo da saia ou da calca
        V = V_(o); W = V.copy(); k = ss(1.055, 1.035, V[:, 2]) * (np.abs(V[:, 0]) < .24)
        for i in np.nonzero(k > 0)[0]:
            p, n, _, d = c.bvh.find_nearest(Vector(V[i]), .3)
            if p is not None: W[i] = V[i] + k[i] * (np.array(p) - np.array(n) * .004 - V[i])
        o.shape_key_add(name="Basis"); q = o.shape_key_add(name="Dentro"); q.data.foreach_set("co", W.ravel()); q.value = 0
    return o
CIMA = ("camiseta", "regata", "polo", "camisa", "futebol", "manga_longa")
PECAS = dict(camiseta=camiseta, regata=regata, polo=polo, camisa=camisa, moletom=moletom, jaqueta=jaqueta, futebol=futebol, manga_longa=manga_longa, cropped=cropped, vestido=vestido, jeans=jeans, social=social, jogger=jogger, bermuda=bermuda, short=short, legging=legging, saia=saia, tenis=tenis, corrida=lambda c: tenis(c, True), bota=bota, sapatilha=sapatilha, chinelo=chinelo)
if __name__ == "__main__":
    import time; A = sys.argv[sys.argv.index("--") + 1:]; op = dict(a.split("=") for a in A if "=" in a); A = [a for a in A if "=" not in a]; t0 = time.time(); c = Corpo(A[0]); print("CORPO", round(time.time() - t0, 1)); feitas = []; CORES.update({k: v for k, v in zip(("Tecido", "Detalhe"), ((.10, .20, .26), (.62, .60, .55)))})
    for p in A[1:]:
        t0 = time.time(); o = acaba(PECAS[p](c), c, f"SKM_{A[0]}_{p}"); print("PECA", A[0], p, "s", round(time.time() - t0, 1), "tris", sum(len(q.vertices) - 2 for q in o.data.polygons)); feitas.append(o); r = __import__("random").Random(p)
        for i, m in enumerate(o.data.materials):
            if m.name.startswith("Tecido"): q = m.copy(); q.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*{"jeans": (.035, .055, .10), "calca": (.05,) * 3}.get(p, tuple(r.uniform(.03, .45) for _ in range(3))), 1); o.data.materials[i] = q
            if op.get("dentro") and o.data.shape_keys: o.data.shape_keys.key_blocks["Dentro"].value = 1
    if op.get("passo"):                                                # previa com as pernas em passo
        for o in [*feitas, *[q for q in (c.co, c.ref) if q]]:
            if o.data.shape_keys: o.shape_key_clear()
            gn, W = pesos(o); o.data.vertices.foreach_set("co", posa(c, V_(o), W / np.maximum(W.sum(1), 1e-6)[:, None], gn, tuple(map(float, op.get("pose", "22,-18,2").split(",")))).ravel()); o.data.update()
    if op.get("foto"):
        os.makedirs(RZ + "/.cache/km18/roupa", exist_ok=True); foto(RZ + f"/.cache/km18/roupa/{op['foto']}", [((.55, -3.0, 1.25), (0, 0, .93), 62), ((-1.3, 2.75, 1.35), (0, 0, .93), 62), ((.35, -1.35, 1.45), (0, 0, 1.30), 62), ((.75, -.85, .42), (0, -.03, .08), 62)], 500, 800)
    if not op.get("so_foto"): [exporta(o, c.arm, o.name, bool(o.data.shape_keys)) for o in feitas]
