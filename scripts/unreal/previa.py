"""Previa rapida (EEVEE). blender -b arquivo.blend --python previa.py -- saida.png x y z  tx ty tz [lente]"""
import bpy, sys, os, math
from mathutils import Vector
ARQT = lambda n, s: next((f for e in ("jpg", "png") for f in [f"{T}/T_{n}_{s}.{e}"] if os.path.exists(f)), "")
a = sys.argv[sys.argv.index("--") + 1:]; T = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../art/unreal/texturas")
if "Trecho" in bpy.data.filepath or "Bairro" in bpy.data.filepath:                                  # encaixa o kit conforme layout.json
    import json
    A = os.path.dirname(T); px, py = float(a[1]), float(a[2])
    with bpy.data.libraries.load(A + "/KM18_Kit.blend") as (src, dst): dst.objects = [n for n in src.objects if n.startswith("SM_")]
    K = {o.name.split(".")[0]: o.data for o in dst.objects}; J = json.load(open(A + "/layout.json", encoding="utf-8"))
    for e in J["instancias"]:
        if (e[1] - px) ** 2 + (e[2] - py) ** 2 < 190 ** 2:
            o = bpy.data.objects.new("i", K[e[0]]); o.location = e[1:4]; o.rotation_euler = (0, 0, math.radians(e[4])); o.scale = (e[5],) * 3; o.color = (*e[6:9], 1); bpy.context.scene.collection.objects.link(o)
    for x, y, z, k, h in J["arvores"]:
        if (x - px) ** 2 + (y - py) ** 2 < 150 ** 2: bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=h * .27, location=(x, y, z + h * .7))
ESC = dict(Pintura=3, Reboco=2.6, Concreto=2.7, Tijolo=1.2, Tijolinho=1, Telha=2.5, Fibro=1.8, Asfalto=4.5, Calcada=2, Ladrilho=1.2, Pastilha=.8, Azulejo=1.2, Madeira=1.2, MetalPintado=2, Galvanizado=1, Terra=3, Grama=2)
LISO = dict(Guia=(.42, .42, .4, .9), Quintal=(.35, .33, .29, .9), Faixa=(1, 1, 1, .6), Letreiro=(1, 1, 1, .4), Escuro=(.01, .01, .01, .9), Vidro=(.04, .06, .07, .08), VidroAuto=(.01, .013, .015, .05), VidroClaro=(.3, .4, .4, .05), Aluminio=(1, 1, 1, .4), Plastico=(1, 1, 1, .5), PinturaAuto=(1, 1, 1, .2), Borracha=(1, 1, 1, .8), Lona=(1, 1, 1, .8), Granito=(.1, .1, .1, .2), Placa=(1, 1, 1, .5), Farol=(.8, .8, .8, .1), Lanterna=(.4, .02, .02, .15))
for m in bpy.data.materials:
    m.use_nodes = True; nt = m.node_tree; b = nt.nodes.get("Principled BSDF")
    if not b: continue
    vc = nt.nodes.new("ShaderNodeVertexColor"); vc.layer_name = "Col"; mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1; nt.links.new(vc.outputs[0], mx.inputs[6]); oi = nt.nodes.new("ShaderNodeObjectInfo"); m2 = nt.nodes.new("ShaderNodeMix"); m2.data_type = "RGBA"; m2.blend_type = "MULTIPLY"; m2.inputs[0].default_value = 1 if m.name in ("MetalPintado", "PinturaAuto", "Lona", "Madeira") else 0; nt.links.new(mx.outputs[2], m2.inputs[6]); nt.links.new(oi.outputs["Color"], m2.inputs[7]); nt.links.new(m2.outputs[2], b.inputs["Base Color"])
    if m.name in ESC and ARQT(m.name, "C"):
        uv = nt.nodes.new("ShaderNodeUVMap"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / ESC[m.name],) * 3; nt.links.new(uv.outputs[0], mp.inputs[0])
        for s, t in (("C", mx.inputs[7]), ("N", None), ("R", None)):
            im = nt.nodes.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(os.path.abspath(ARQT(m.name, s)), check_existing=True); nt.links.new(mp.outputs[0], im.inputs[0])
            if s == "C": nt.links.new(im.outputs[0], t)
            else: im.image.colorspace_settings.name = "Non-Color"
            if s == "R": sp = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(im.outputs[0], sp.inputs[0]); nt.links.new(sp.outputs[1], b.inputs["Roughness"])
    else: c = LISO.get(m.name, (1, 1, 1, .5)); mx.inputs[7].default_value = (*c[:3], 1); b.inputs["Roughness"].default_value = c[3]
    if m.name.startswith("Luz"): b.inputs["Emission Strength"].default_value = 1; nt.links.new(vc.outputs[0], b.inputs["Emission Color"])
sc = bpy.context.scene; w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.45, .6, .85, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .8
s = bpy.data.objects.new("sol", bpy.data.lights.new("sol", "SUN")); s.data.energy = 4; s.data.angle = .01; s.rotation_euler = (math.radians(48), 0, math.radians(35)); sc.collection.objects.link(s)
p, t = Vector(map(float, a[1:4])), Vector(map(float, a[4:7])); c = bpy.data.objects.new("c", bpy.data.cameras.new("c")); c.location = p; c.rotation_euler = (t - p).to_track_quat("-Z", "Y").to_euler(); c.data.lens = float(a[7]) if len(a) > 7 else 28; c.data.clip_end = 3000; sc.collection.objects.link(c); sc.camera = c
sc.render.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = 16; sc.render.resolution_x, sc.render.resolution_y = 1400, 800; sc.view_settings.view_transform = "AgX"; sc.render.filepath = os.path.abspath(a[0]); bpy.ops.render.render(write_still=True)
