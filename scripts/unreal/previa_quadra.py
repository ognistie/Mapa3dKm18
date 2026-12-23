"""Imagens da quadra-piloto sem gerar o bairro. blender -b --factory-startup --python previa_quadra.py -- prefixo "x,y,z,tx,ty,tz,lente" ... ; "lote:<sid>" enquadra a frente do lote; "folha:<n>/<k>" fotografa a parte n de k dos lotes da rua"""
import os, sys, math; A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); os.environ.update(SO_LOTES="1", SO_FRENTE="1")
arg = sys.argv[sys.argv.index("--") + 1:]; pre, vistas = arg[0], arg[1:]; g = dict(__name__="__main__", __file__=A + "/trecho.py"); sys.argv = sys.argv[:1]
try: exec(compile(open(A + "/trecho.py", encoding="utf-8").read(), "trecho.py", "exec"), g)
except SystemExit: pass
import bpy, numpy as np
from mathutils import Vector
D = {}
for l, m in g["HEROIS"]: m.objeto("L_" + l["sid"]); D[l["sid"]] = l
with bpy.data.libraries.load(A + "/../../art/unreal/KM18_Kit.blend") as (src, dst): dst.objects = [n for n in src.objects if n.startswith("SM_")]
K = {o.name.split(".")[0]: o.data for o in dst.objects if o}; falta = set()
for e in g["INST"]:
    if e[0] not in K: falta.add(e[0]); continue
    o = bpy.data.objects.new("i", K[e[0]]); o.location = e[1:4]; o.rotation_euler = (0, 0, math.radians(e[4])); o.scale = (e[5],) * 3; o.color = (*e[6:9], 1); bpy.context.scene.collection.objects.link(o)
print("SEM MODULO", falta)
from malha import Malha
P = np.array([(x, y) for x in np.arange(-330, 50, 2.) for y in np.arange(325, 480, 2.)]); d = g["sdf"](P).reshape(190, -1); ch = Malha(); G = g["G"]; nx, ny = d.shape; P = P.reshape(nx, ny, 2); Z = np.array([[G(*P[i, j]) for j in range(ny)] for i in range(nx)])
for i in range(nx - 1):
    for j in range(ny - 1): v = d[i, j]; ch.face([(*P[a, b], Z[a, b] + (.15 if v > 0 else 0)) for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))], "Asfalto" if v <= 0 else "Calcada")
ch.objeto("chao"); V = []
def do_lote(l):
    i = l["sala"]["face"] if "sala" in l else l["_prin"]; a, b = l["q"][i], l["q"][(i + 1) % len(l["q"])]; W = g["Parede"](None, a, b, l["z0"]); r = max(9., W.l * .9 + 3); p = W.P(W.l * .5 + r * .42, 2.2, r * 1.02); t = W.P(W.l * .5, l["H"] * .46, 0); return (*p, *t, 21), l["sid"]
for v in vistas:
    if v.startswith("lote:"): V.append(do_lote(D[v[5:]]))
    elif v.startswith("folha:"):
        n, k = map(int, v[6:].split("/")); L = sorted((l for l, _ in g["HEROIS"] if l.get("desenho")), key=lambda l: (l["tipo"], l["desenho"], l["c"])); V += [do_lote(l) for l in L[n::k]]
    else: V.append((tuple(map(float, v.split(","))), None))
import time; t0 = time.time(); arq = lambda i: f"{pre}_{i:02d}.png"; sys.argv = ["x", "--", os.path.abspath(arq(0)), *map(str, V[0][0])]; exec(open(A + "/previa.py", encoding="utf-8").read().replace("__file__", repr(A + "/previa.py")))
sc = bpy.context.scene; cam = sc.camera; pq = len(V) > 4
if pq: sc.render.resolution_x, sc.render.resolution_y = 800, 560
for i, (v, n) in enumerate(V):
    if i or pq: cam.location = v[:3]; cam.rotation_euler = (Vector(v[3:6]) - Vector(v[:3])).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = v[6]; sc.render.filepath = os.path.abspath(arq(i)); bpy.ops.render.render(write_still=True)
    print("VISTA", i, n, (D[n]["desenho"], (D[n].get("local") or {}).get("name", "")) if n else "")
print("render", round(time.time() - t0))
