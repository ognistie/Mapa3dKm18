"""Pecas comuns das pessoas: carrega a base ajustada, limpa partes que nao aparecem, materiais de previa e exportacao para o Unreal."""
import bpy, numpy as np, os, sys, math
from mathutils import Vector, Matrix
RZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")); BASE = RZ + "/unreal/KM18/Saved/Pessoa"; SAI = RZ + "/art/unreal/pessoas"; TEX = SAI + "/tex"
def V_(o): a = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", a); return a.reshape(-1, 3)
def grupos(o): return [g.name for g in o.vertex_groups]
def pesos(o):
    """matriz vertice x osso"""
    g = grupos(o); W = np.zeros((len(o.data.vertices), len(g)), np.float32)
    for i, v in enumerate(o.data.vertices):
        for k in v.groups: W[i, k.group] = k.weight
    return g, W
def ativa(*os_):
    for o in bpy.context.view_layer.objects: o.select_set(o in os_)
    bpy.context.view_layer.objects.active = os_[0]
def aplica(o, tipo, **k):
    ativa(o); m = o.modifiers.new("x", tipo); [setattr(m, a, b) for a, b in k.items()]; bpy.ops.object.modifier_apply(modifier=m.name)
def mat(n, cor=(.5, .5, .5), rug=.7, metal=0.):
    m = bpy.data.materials.get(n)
    if m: return m
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*cor, 1); b.inputs["Roughness"].default_value = rug; b.inputs["Metallic"].default_value = metal; return m
def mat_pele(n, tex, tom, pelo=(.02, .013, .009), rasp=.0, barba=.0):
    m = bpy.data.materials.new(n); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links.new; b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = .5; b.inputs["Subsurface Weight"].default_value = .12; b.inputs["Subsurface Radius"].default_value = (.01, .004, .002); b.inputs["Subsurface Scale"].default_value = .3
    t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(f"{TEX}/{tex}_M.png"); t.image.colorspace_settings.name = "Non-Color"; v = N.new("ShaderNodeVectorMath"); v.operation = "MULTIPLY"; v.inputs[1].default_value = tuple(2 * c for c in tom); L(t.outputs[0], v.inputs[0]); s = v.outputs[0]
    if tex == "T_Rosto":
        x = N.new("ShaderNodeTexImage"); x.image = bpy.data.images.load(f"{TEX}/T_Rosto_X.png"); x.image.colorspace_settings.name = "Non-Color"; x.image.alpha_mode = "CHANNEL_PACKED"; p = N.new("ShaderNodeSeparateColor"); L(x.outputs[0], p.inputs[0])
        for i, f in ((0, .92), (1, rasp), (2, barba)):
            q = N.new("ShaderNodeMath"); q.operation = "MULTIPLY"; q.inputs[1].default_value = f; L(p.outputs[i], q.inputs[0]); k = N.new("ShaderNodeMix"); k.data_type = "RGBA"; L(q.outputs[0], k.inputs["Factor"]); L(s, k.inputs[6]); k.inputs[7].default_value = (*pelo, 1); s = k.outputs[2]
        L(x.outputs[1], b.inputs["Roughness"])
    L(s, b.inputs["Base Color"]); return m
def mat_tex(n, tex, rug, alfa=False):
    m = bpy.data.materials.new(n); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links.new; b = N["Principled BSDF"]; t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(f"{TEX}/{tex}.png"); b.inputs["Roughness"].default_value = rug
    if alfa: b.inputs["Base Color"].default_value = (.01, .008, .006, 1); L(t.outputs[0], b.inputs["Alpha"])
    else: t.image.alpha_mode = "CHANNEL_PACKED"; L(t.outputs[0], b.inputs["Base Color"])
    return m
def base(n, tom=(.46, .27, .18), **k):
    """abre a base e devolve (armadura, corpo, cabeca) ja com os materiais do jogo e so com as partes visiveis"""
    bpy.ops.wm.open_mainfile(filepath=f"{BASE}/base_{n}.blend"); arm = next(o for o in bpy.data.objects if o.type == "ARMATURE"); co, ca = bpy.data.objects["Body"], bpy.data.objects["Head"]; nm = [m.name.split("_shader")[0] for m in ca.data.materials]; usa = {"head": "Rosto", "eyeLeft": "Olho", "eyeRight": "Olho", "eyelashes": "Cilios"}
    import bmesh; b = bmesh.new(); b.from_mesh(ca.data); bmesh.ops.delete(b, geom=[f for f in b.faces if nm[f.material_index] not in usa], context="FACES"); novo = ["Rosto", "Olho", "Cilios"]
    for f in b.faces: f.material_index = novo.index(usa[nm[f.material_index]]); f.smooth = True
    ix = [f.material_index for f in b.faces]; b.to_mesh(ca.data); b.free(); ca.data.materials.clear(); [ca.data.materials.append(m) for m in (mat_pele("Rosto", "T_Rosto", tom, **k), mat_tex("Olho", "T_Olho", .08), mat_tex("Cilios", "T_Cilios", .6, True))]; ca.data.polygons.foreach_set("material_index", ix); co.data.materials.clear(); [co.data.materials.append(mat_pele(k, "T_Corpo", tom)) for k in ("Corpo", "Tronco", "Pernas", "Pes")]
    g, W = pesos(co); Z = V_(co)[:, 2]; som = lambda f: W[:, [i for i, k in enumerate(g) if f(k)]].sum(1); br = som(lambda k: k.startswith(("upperarm", "lowerarm", "hand", "thumb", "index", "middle", "ring", "pinky", "clavicle"))); r = np.where(Z < .075, 3, np.where((Z < .92) & (br < .3), 2, np.where((Z < 1.33) & (br < .02), 1, 0))); co.data.polygons.foreach_set("material_index", [int(min(r[list(p.vertices)])) for p in co.data.polygons]); co.data.polygons.foreach_set("use_smooth", np.ones(len(co.data.polygons), bool))
    # costura entre rosto e corpo: leva a borda de um ate a borda do outro, para nao aparecer linha no colo
    from mathutils import kdtree
    def borda(o):
        c = {}
        for p in o.data.polygons:
            for e in p.edge_keys: c[e] = c.get(e, 0) + 1
        return sorted({i for e, k in c.items() if k == 1 for i in e})
    A, B = V_(ca), V_(co); K = [i for i in borda(co) if B[i, 2] > 1.2]; kd = kdtree.KDTree(len(K)); [kd.insert(B[i], i) for i in K]; kd.balance(); kb = ca.data.shape_keys.key_blocks
    for i in borda(ca):
        if A[i, 2] < 1.52 and ca.data.vertices[i].co.z < 1.52:
            v, j, d = kd.find(A[i])
            if d < .02:
                for k in kb: k.data[i].co = v
                ca.data.vertices[i].co = v
    return arm, co, ca
def exporta(o, arm, sai, morfos=False):
    """FBX_SCALE_ALL deixa a raiz com escala 1 em centimetros (escala diferente quebra a animacao no Unreal)"""
    os.makedirs(SAI, exist_ok=True); o.parent = arm; o.matrix_parent_inverse = arm.matrix_world.inverted(); m = o.modifiers.new("Armature", "ARMATURE"); m.object = arm; ativa(arm, o)
    bpy.ops.export_scene.fbx(filepath=f"{SAI}/{sai}.fbx", use_selection=True, object_types={"ARMATURE", "MESH"}, add_leaf_bones=False, bake_anim=False, mesh_smooth_type="FACE", use_armature_deform_only=False, apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL", use_mesh_modifiers=not morfos); print("EXP", sai, "tris", sum(len(p.vertices) - 2 for p in o.data.polygons), [x.name for x in o.data.materials])
def foto(arq, cams, w=600, h=800, fundo=(.62, .68, .74)):
    """cams: lista de (posicao, alvo, lente)"""
    sc = bpy.context.scene; W = bpy.data.worlds.get("w") or bpy.data.worlds.new("w"); sc.world = W; W.use_nodes = True; W.node_tree.nodes["Background"].inputs[0].default_value = (*fundo, 1); W.node_tree.nodes["Background"].inputs[1].default_value = .55
    if "s0" not in bpy.data.objects:
        for i, (r, e) in enumerate((((.95, 0, -.7), 3.2), ((1.2, 0, 1.1), .9), ((-1.1, 0, .4), 1.2))): s = bpy.data.objects.new(f"s{i}", bpy.data.lights.new("s", "SUN")); s.data.energy = e; s.data.angle = .1; s.rotation_euler = r; sc.collection.objects.link(s)
    c = bpy.data.objects.get("cam") or bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    if c.name not in sc.collection.objects: sc.collection.objects.link(c)
    sc.camera = c; c.data.clip_start = .01; sc.render.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = 16; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = .35; sc.render.resolution_x, sc.render.resolution_y = w, h; sc.render.image_settings.file_format = "PNG"; F = []
    for o in bpy.data.objects:
        if o.type == "ARMATURE": o.hide_render = True
    for i, (p, t, l) in enumerate(cams): c.location = p; c.rotation_euler = (Vector(t) - Vector(p)).to_track_quat("-Z", "Y").to_euler(); c.data.lens = l; sc.render.filepath = f"{arq}_{i}.png"; bpy.ops.render.render(write_still=True); F.append(sc.render.filepath)
    return F
