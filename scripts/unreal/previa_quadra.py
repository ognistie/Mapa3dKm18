"""Imagens da quadra-piloto sem gerar o bairro. blender -b --factory-startup --python previa_quadra.py -- prefixo "x,y,z,tx,ty,tz,lente" ... ; "lote:<sid>" enquadra a frente do lote; "folha:<n>/<k>" fotografa a parte n de k dos lotes da rua; "ref:<id>" enquadra uma unidade de art/unreal/referencias.json, com patio e canteiro"""
import os, sys, math; A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); os.environ.update(SO_LOTES="1")
arg = sys.argv[sys.argv.index("--") + 1:]; pre, vistas = arg[0], arg[1:]; REF = [v.split(":")[1].split("/")[0] for v in vistas if v.startswith(("ref:", "dentro:"))]
if REF:
    import json; U = {u["id"]: u for u in json.load(open(A + "/../../art/unreal/referencias.json", encoding="utf-8"))["unidades"]}
    def meio(u): q = u["lote"]["poligono"] if "lote" in u else [[float(v) for v in u["existente"][3:].split("_")]]; return [sum(p[i] for p in q) / len(q) for i in (0, 1)]
    AREAS = [(x - 34, y - 34, x + 34, y + 34) for x, y in (meio(U[i]) for i in REF)]; os.environ["SO_AREA"] = ";".join(",".join(f"{v:.1f}" for v in a) for a in AREAS)
else: AREAS = [(-330, 325, 50, 480)]; os.environ["SO_FRENTE"] = "1"
g = dict(__name__="__main__", __file__=A + "/trecho.py"); sys.argv = sys.argv[:1]
try: exec(compile(open(A + "/trecho.py", encoding="utf-8").read(), "trecho.py", "exec"), g)
except SystemExit: pass
import bpy, numpy as np
from mathutils import Vector
D = {}
for l, m in g["HEROIS"]: m.objeto("L_" + l["sid"]); D[l["sid"]] = l
with bpy.data.libraries.load(A + "/../../art/unreal/KM18_Kit.blend") as (src, dst): dst.objects = [n for n in src.objects if n.startswith("SM_")]
K = {o.name.split(".")[0]: o.data for o in dst.objects if o}; falta = set()
from malha import Malha
ch = Malha(); G = g["G"]; feito = set(); ps = 1. if REF else 2.
for x0, y0, x1, y1 in AREAS:
    nx, ny = int((x1 - x0) / ps), int((y1 - y0) / ps); P = np.array([(round(x0 / ps) * ps + ps * i, round(y0 / ps) * ps + ps * j) for i in range(nx) for j in range(ny)]); d = g["sdf"](P).reshape(nx, ny); P = P.reshape(nx, ny, 2); Z = np.array([[G(*P[i, j]) for j in range(ny)] for i in range(nx)])
    for i in range(nx - 1):
        for j in range(ny - 1):
            v = d[i, j]; k = tuple(P[i, j])
            if k not in feito: feito.add(k); ch.face([(*P[a, b], Z[a, b] + (.15 if v > 0 else 0)) for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))], "Asfalto" if v <= 0 else "Calcada")
if REF: import referencias; C = {**g["CTX"], "perto": lambda p: any(a[0] < p[0] < a[2] and a[1] < p[1] < a[3] for a in AREAS)}; c_ = Malha(); referencias.canteiro(c_, C, g["SEG"]); [m_.objeto(n_) for n_, m_ in (("patios", referencias.patios([l for l in g["LOTES"] if l.get("ref", {}).get("id") in REF], C)), ("canteiro", c_)) if m_.f]
for e in [*g["INST"], *([*e, 1., 1., 1.][:9] for d_ in (g["INTERIORES"] if any(v.startswith("dentro:") for v in vistas) else ()) for e in d_["moveis"])]:
    if e[0] not in K: falta.add(e[0]); continue
    o = bpy.data.objects.new("i", K[e[0]]); o.location = e[1:4]; o.rotation_euler = (0, 0, math.radians(e[4])); o.scale = (e[5],) * 3; o.color = (*e[6:9], 1); bpy.context.scene.collection.objects.link(o)
[m_.objeto("Letras_" + n_) for n_, m_ in g["LETRAS"].items() if m_.f or m_.z]; print("SEM MODULO", falta)
ch.objeto("chao"); V = []
def da_ref(v):
    i, *k = v.split("/"); l = next(l for l in g["LOTES"] if l.get("ref", {}).get("id") == i); a, b = l["q"][l["_prin"]], l["q"][(l["_prin"] + 1) % len(l["q"])]; W = g["Parede"](None, a, b, l["z0"]); lado, dist, alt = (float(x) for x in (k + ["", "", ""])[:3] or ()) if len(k) == 3 else (.35, max(11., W.l * .8 + 3), 2.4); return ((*W.P(W.l * .5 + dist * lado, alt, dist), *W.P(W.l * .5, l["H"] * .42, 0), 26), l["sid"])
def do_lote(l):
    i = l["sala"]["face"] if "sala" in l else l["_prin"]; a, b = l["q"][i], l["q"][(i + 1) % len(l["q"])]; W = g["Parede"](None, a, b, l["z0"]); r = max(9., W.l * .9 + 3); p = W.P(W.l * .5 + r * .42, 2.2, r * 1.02); t = W.P(W.l * .5, l["H"] * .46, 0); return (*p, *t, 21), l["sid"]
for v in vistas:
    if v.startswith("dentro:"):                                      # sala de uma loja, da porta para o fundo e do fundo para a porta
        l = next(l for l in g["LOTES"] if l.get("ref", {}).get("id") == v[7:]); s = l["sala"]; f = s["face"]; W = g["Parede"](None, l["q"][f], l["q"][(f + 1) % len(l["q"])], l["z0"]); a, b, p = s["u0"], s["u1"], s["p"]; V += [((*W.P(a + (b - a) * .72, 1.75, -.9), *W.P(a + (b - a) * .3, 1.1, -p), 20), l["sid"]), ((*W.P(a + (b - a) * .1, 1.9, -p + .8), *W.P(b - 1, .9, -1.), 20), l["sid"])]
        for k in range(3): lz = bpy.data.objects.new("luz", bpy.data.lights.new("luz", "AREA")); lz.data.energy = 170; lz.data.size = 3; lz.location = W.P((a + b) / 2, 2.75, -p * (k + .5) / 3); bpy.context.scene.collection.objects.link(lz)
    elif v.startswith("ref:"): V.append(da_ref(v[4:]))
    elif v.startswith("lote:"): V.append(do_lote(D[v[5:]]))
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
