"""Pessoas vestidas sobre o esqueleto do UE5 Mannequin. Entrada: FBX exportado localmente do projeto (nao versionado, licenca Epic). Saida: art/unreal/pessoas/SKM_Pessoa_{A,B}.fbx"""
import bpy, numpy as np, math, os, sys
from mathutils import Vector, kdtree, noise
RZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")); ENT = RZ + "/unreal/KM18/Saved/Pessoa"; SAI = RZ + "/art/unreal/pessoas"; os.makedirs(SAI, exist_ok=True)
MAT = dict(Pele=(.42, .24, .16), Cabelo=(.03, .02, .015), Camisa=(.12, .22, .30), Calca=(.035, .045, .07), Sapato=(.75, .74, .70), Olho=(.8, .8, .78), Iris=(.03, .015, .01), Labio=(.33, .14, .11), Sola=(.05, .05, .05))
def mat(n):
    m = bpy.data.materials.get(n) or bpy.data.materials.new(n); m.use_nodes = True; m.diffuse_color = (*MAT[n], 1); b = m.node_tree.nodes.get("Principled BSDF"); b.inputs["Base Color"].default_value = (*MAT[n], 1); b.inputs["Roughness"].default_value = .8 if n != "Olho" else .2; return m
def malha(nome, V, F, mats, idx):
    me = bpy.data.meshes.new(nome); me.from_pydata([tuple(v) for v in V], [], [tuple(f) for f in F]); o = bpy.data.objects.new(nome, me); bpy.context.collection.objects.link(o)
    for m in mats: me.materials.append(mat(m))
    me.polygons.foreach_set("material_index", np.asarray(idx, np.int32)); me.polygons.foreach_set("use_smooth", np.ones(len(F), bool)); me.update(); return o
def dados(o):
    me = o.data; V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", V); N = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("normal", N); return V.reshape(-1, 3), N.reshape(-1, 3), [tuple(p.vertices) for p in me.polygons]
def suaviza(V, F, n, k=.5):
    E = np.array([(f[i], f[i - 1]) for f in F for i in range(len(f))]); g = np.bincount(E.ravel(), minlength=len(V))[:, None]
    for _ in range(n): S = np.zeros_like(V); np.add.at(S, E[:, 0], V[E[:, 1]]); np.add.at(S, E[:, 1], V[E[:, 0]]); V = V + k * (S / np.maximum(g, 1) - V)
    return V
def borda(V, F, n=14):
    """Alisa somente o contorno aberto (barras, gola, mangas)."""
    c = {}; [c.__setitem__(e, c.get(e, 0) + 1) for f in F for i in range(len(f)) for e in [tuple(sorted((f[i], f[i - 1])))]]; E = np.array([e for e, k in c.items() if k == 1])
    if not len(E): return V
    g = np.bincount(E.ravel(), minlength=len(V))[:, None]; b = g[:, 0] > 0
    for _ in range(n): S = np.zeros_like(V); np.add.at(S, E[:, 0], V[E[:, 1]]); np.add.at(S, E[:, 1], V[E[:, 0]]); V = V.copy(); V[b] += .5 * (S[b] / g[b] - V[b])
    return V
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def cabeca(cx, cy, z0, h, fem):
    """Esfera deformada: proporcoes de cranio, orbitas, nariz, boca, queixo; -Y e a frente."""
    nu, nv = 200, 160; th = np.linspace(0, 2 * math.pi, nu, False); ph = np.linspace(.02, math.pi - .02, nv); T, P = np.meshgrid(th, ph); D = np.stack([np.sin(P) * np.sin(T), -np.sin(P) * np.cos(T), np.cos(P)], -1).reshape(-1, 3)
    a, b, c = .0770 if not fem else .0735, .097, .114; X = D * (a, b, c); z = X[:, 2] / c; fr = ss(.05, .75, -D[:, 1])
    X[:, 0] *= 1 - (.17 if fem else .10) * ss(-.15, -.80, z) + .30 * ss(-.55, -1, z) * fr; X[:, 1] *= 1 - .20 * ss(-.2, -1, z) * (1 - fr) ; X[:, 1] += .012 * ss(.2, .9, z) * 0 + .010 * ss(0, -.8, z) * -fr; X[:, 1] = np.where(X[:, 1] < 0, X[:, 1] * (1 - .10 * fr), X[:, 1])
    def bump(x, zz, sx, sz, d, par=False):
        g = np.exp(-(((np.abs(X[:, 0]) if par else X[:, 0]) - x) / sx) ** 2 - ((X[:, 2] - zz) / sz) ** 2) * (D[:, 1] < -.2); X[:, 1] -= g * d
    bump(.031, .010, .015, .010, -.0095, True); bump(.030, .031, .020, .007, .0045 if not fem else .002, True); bump(0, .018, .009, .020, .006); bump(0, -.004, .0085, .017, .012); bump(0, -.018, .011, .0085, .0165); bump(.011, -.0205, .006, .006, .006, True); bump(.040, -.016, .018, .016, .004, True); bump(0, -.045, .019, .0055, .0062); bump(0, -.0535, .016, .0055, .0066); bump(0, -.0492, .021, .0016, -.0022); bump(0, -.066, .018, .006, -.002); bump(0, -.086, .019, .014, .0085)
    V = X + (cx, cy, z0 + c * .93); F = []; cor = []
    for i in range(nv - 1):
        for j in range(nu): F.append((i * nu + j, (i + 1) * nu + j, (i + 1) * nu + (j + 1) % nu, i * nu + (j + 1) % nu))
    xc = X[np.array(F)].mean(1); idx = np.zeros(len(F), int); idx[(np.abs(xc[:, 0]) < .022 - 1.1 * np.abs(xc[:, 2] + .0495)) & (np.abs(xc[:, 2] + .0495) < .0080 - 9 * xc[:, 0] ** 2) & (xc[:, 1] < -.05)] = 1; so = (np.abs(np.abs(xc[:, 0]) - .031) < .016) & (np.abs(xc[:, 2] - .0265 + .15 * np.abs(np.abs(xc[:, 0]) - .031)) < .0034 * (1 - .5 * ss(.031, .047, np.abs(xc[:, 0])))) & (xc[:, 1] < -.04); idx[so] = 2
    out = [malha("cab", V, F, ("Pele", "Labio", "Cabelo"), idx)]; C = np.array((cx, cy, z0 + c * .93))
    # cabelo: casca acima da linha capilar
    lin = np.where(D[:, 1] < 0, .052 - .012 * np.abs(D[:, 0]) - .058 * ss(.55, .95, np.abs(D[:, 0])), .052 - .10 * ss(.55, .2, -D[:, 1]) * 0 - .115 * ss(-.30, .35, D[:, 1])); vis = X[:, 2] > lin - (.05 * ss(.2, .7, D[:, 1]) if fem else 0); r = np.array([noise.noise(Vector(d * 9)) + .35 * noise.noise(Vector((d[0] * 26, d[1] * 26, d[2] * 9))) for d in D]); esp = (.013 if fem else .009) + .0045 * r + .008 * ss(.5, 1, D[:, 2]); H = X + D * (esp * ss(-.002, .022, X[:, 2] - lin + (.05 * ss(.2, .7, D[:, 1]) if fem else 0)))[:, None] + D * .0012; HF = [f for f in F if vis[list(f)].all()]; out.append(malha("cabelo", H + C, HF, ("Cabelo",), [0] * len(HF)))
    def esf(p, s, m, n=16):
        t = np.linspace(0, 2 * math.pi, n, False); q = np.linspace(.01, math.pi - .01, n); A, B = np.meshgrid(t, q); W = np.stack([np.sin(B) * np.cos(A), np.sin(B) * np.sin(A), np.cos(B)], -1).reshape(-1, 3) * s + np.array(p) + C; out.append(malha(m, W, [(i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n) for i in range(n - 1) for j in range(n)], (m,), [0] * ((n - 1) * n)))
    for sg in (-1, 1): esf((sg * .031, -.0668, .0095), (.0125, .0108, .0088), "Olho"); esf((sg * .0308, -.0752, .0100), (.0058, .0030, .0058), "Iris", 14); esf((sg * .031, -.0668, .0142), (.0150, .0118, .0072), "Pele", 18); esf((sg * .031, -.0668, .0028), (.0140, .0108, .0050), "Pele", 18); esf((sg * (a + .001), .010, .002), (.0055, .0155, .027), "Pele")
    if fem: esf((0, .098, -.012), (.026, .024, .032), "Cabelo", 20); esf((0, .112, -.085), (.022, .017, .070), "Cabelo", 20)
    return out
def faz(src, sai, fem):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=f"{ENT}/{src}.fbx"); arm = next(o for o in bpy.data.objects if o.type == "ARMATURE"); ms = [o for o in bpy.data.objects if o.type == "MESH"]
    bpy.context.view_layer.objects.active = ms[0]; [o.select_set(o in ms) for o in bpy.data.objects]
    if len(ms) > 1: bpy.ops.object.join()
    ref = bpy.context.view_layer.objects.active; ref.name = "ref"; mw = ref.matrix_world.copy(); ref.parent = None; ref.modifiers.clear(); ref.data.transform(mw); ref.matrix_world.identity()
    b = lambda n: np.array(arm.matrix_world @ arm.data.bones[n].head_local)
    corpo = ref.copy(); corpo.data = ref.data.copy(); bpy.context.collection.objects.link(corpo); bpy.context.view_layer.objects.active = corpo; m = corpo.modifiers.new("r", "REMESH"); m.mode = "VOXEL"; m.voxel_size = .0075; [o.select_set(o == corpo) for o in bpy.data.objects]; bpy.ops.object.modifier_apply(modifier="r")
    V, N, F = dados(corpo); gn = [g.name for g in ref.vertex_groups]; dom = [max(v.groups, key=lambda g: g.weight).group if v.groups else 0 for v in ref.data.vertices]; kd = kdtree.KDTree(len(dom)); [kd.insert(v.co, i) for i, v in enumerate(ref.data.vertices)]; kd.balance(); R = np.array([gn[dom[kd.find(v)[1]]] for v in V]); z = V[:, 2]
    mao = np.char.startswith(R, "hand") | (np.char.find(R, "metacarpal") >= 0); mao |= np.isin([r[:5] for r in R], ("index", "middl", "thumb", "pinky", "ring_")); Vs = suaviza(V, F, 16); V = np.where(mao[:, None], suaviza(V, F, 1), Vs); corpo.data.vertices.foreach_set("co", V.ravel()); corpo.data.update(); V, N, F = dados(corpo)
    tronco = np.char.startswith(R, "spine") | np.char.startswith(R, "clav") | (R == "pelvis"); braco = np.char.startswith(R, "upperarm"); ant = np.char.startswith(R, "lowerarm"); perna = np.char.startswith(R, "thigh") | np.char.startswith(R, "calf"); pe = np.char.startswith(R, "foot") | np.char.startswith(R, "ball"); neck = b("neck_01"); cot = b("lowerarm_l"); omb = b("upperarm_l"); eixo = (cot - omb) / np.linalg.norm(cot - omb); A = V.copy(); A[:, 0] = np.abs(A[:, 0]); tb = ((A - omb) @ eixo) / np.linalg.norm(cot - omb); n3 = lambda s, seed: np.array([noise.noise(Vector(v * s) + Vector((seed, 0, 0))) for v in V]); tn = b("foot_l")[2]
    partes = []; Fa = np.array([f if len(f) == 4 else (*f, f[-1]) for f in F])
    def peca(nome, sel, desl, hem=0, extra=None):
        fs = [F[i] for i in np.nonzero(sel[Fa].all(1))[0]]; W = V + N * desl[:, None]
        if extra is not None: W = extra(W)
        us = sorted({i for f in fs for i in f}); mp = {u: i for i, u in enumerate(us)}; fs = [tuple(mp[i] for i in f) for f in fs]; W = borda(suaviza(W[us], fs, 4, .5), fs); o = malha(nome, W, fs, (nome,), [0] * len(fs))
        if hem: m = o.modifiers.new("s", "SOLIDIFY"); m.thickness = hem; m.offset = -1; bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier="s")
        m = o.modifiers.new("d", "DECIMATE"); m.ratio = .34; bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier="d"); partes.append(o); return o
    # camiseta: solta na cintura, manga ate ~58% do braco; dobras de baixa frequencia
    dob = n3(9, 0) * .0040 + n3(22, 7) * .0018; cint = ss(neck[2] - .22, 1.0, z); cam = ((tronco & (z > .905)) | (perna & (z > .905)) | (braco & (tb < .60))) & (z < neck[2] + .012) & ~(np.char.startswith(R, "neck") & (z > neck[2] + .004)); peca("Camisa", cam, np.where(braco, .010 + .008 * ss(.1, .6, tb), .009 + .013 * cint) + dob, .004)
    cal = (perna | (R == "pelvis") | np.char.startswith(R, "spine_01") | (pe & (z > tn - .035))) & (z < 1.02) & (z > .035); d2 = .008 + .012 * ss(.60, .12, z) + dob * .8 + .004 * np.sin(z * 95 + n3(6, 3) * 6) * ss(.32, .1, z); peca("Calca", cal, d2, .004)
    def bota(W): W = W.copy(); W[:, 2] = np.maximum(W[:, 2], .001); return W
    sp = peca("Sapato", pe & (z < tn + .045), .007 + 0 * z, .003, bota); sp.data.materials.append(mat("Sola")); [setattr(p, "material_index", 1) for p in sp.data.polygons if p.center.z < .022]
    pel = (ant | mao | (braco & (tb > .42)) | np.char.startswith(R, "neck") | (R == "head") | (tronco & (z > neck[2] - .06))) & (z < b("head")[2] + .006)
    def pesc(W): W = W.copy(); k = ss(neck[2] + .01, b("head")[2] - .01, W[:, 2]) * (np.abs(W[:, 0]) < .12); e = b("head")[1] + .012; W[:, 0] *= 1 - .26 * k; W[:, 1] = e + (W[:, 1] - e) * (1 - .22 * k); lim = e - .050 - .10 * (1 - k) ; W[:, 1] = np.where((np.abs(W[:, 0]) < .12) & (W[:, 2] > neck[2] - .03), np.maximum(W[:, 1], lim), W[:, 1]); return W
    peca("Pele", pel, 0 * z - .0005, 0, pesc)
    hd = b("head"); topo = V[:, 2].max(); H = cabeca(0, hd[1] - .012, hd[2] - .040, .22, fem); partes += H; print(sai, "cabeca", hd, "topo", topo)
    # pesos do corpo de referencia; cabeca rigida
    for o in partes:
        rig = o in H
        if rig: g = o.vertex_groups.new(name="head"); g.add(range(len(o.data.vertices)), 1., "REPLACE")
        else:
            [o.vertex_groups.new(name=n) for n in gn]; m = o.modifiers.new("t", "DATA_TRANSFER"); m.object = ref; m.use_vert_data = True; m.data_types_verts = {"VGROUP_WEIGHTS"}; m.vert_mapping = "POLYINTERP_NEAREST"; bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier="t")
    [o.select_set(o in partes) for o in bpy.data.objects]; bpy.context.view_layer.objects.active = partes[0]; bpy.ops.object.join(); P = partes[0]; P.name = sai; bpy.data.objects.remove(ref); bpy.data.objects.remove(corpo)
    bpy.context.view_layer.objects.active = P; bpy.ops.object.vertex_group_limit_total(group_select_mode="ALL", limit=4); bpy.ops.object.vertex_group_normalize_all(lock_active=False)
    me = P.data; uv = me.uv_layers.new(name="UVMap"); L = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", L); co, no, _ = dados(P); U = np.stack([np.arctan2(co[:, 0], -co[:, 1]) * .16, co[:, 2]], 1) * 4; uv.data.foreach_set("uv", U[L].ravel()); print(sai, "tris", sum(len(p.vertices) - 2 for p in me.polygons), [m.name for m in me.materials])
    bpy.ops.wm.save_as_mainfile(filepath=f"{SAI}/{sai}.blend")
    # FBX_SCALE_ALL deixa a raiz com escala 1 em centimetros (escala diferente quebra a animacao no Unreal)
    P.parent = arm; P.matrix_parent_inverse = arm.matrix_world.inverted(); m = P.modifiers.new("Armature", "ARMATURE"); m.object = arm; [o.select_set(True) for o in (arm, P)]
    bpy.ops.export_scene.fbx(filepath=f"{SAI}/{sai}.fbx", use_selection=True, object_types={"ARMATURE", "MESH"}, add_leaf_bones=False, bake_anim=False, mesh_smooth_type="FACE", use_armature_deform_only=False, apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL")
for a in (("SKM_Manny_Simple", "SKM_Pessoa_A", False), ("SKM_Quinn_Simple", "SKM_Pessoa_B", True)): faz(*a)
