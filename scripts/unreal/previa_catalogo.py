"""Catalogo dos desenhos: uma foto de cada, em lote plano, sem gerar o bairro. blender -b --factory-startup --python previa_catalogo.py -- pasta lojas|casas|predios|galpoes|semnome|andar [parte/total]"""
import os, sys, math, random, time; A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import bpy
from mathutils import Vector
arg = sys.argv[sys.argv.index("--") + 1:]; dest, grupo = arg[0], arg[1]; n, k = map(int, arg[2].split("/")) if len(arg) > 2 and "/" in arg[2] else (0, 1); so = arg[3].split(",") if len(arg) > 3 else None
import desenhos as D, desenhos_lojas as DL, desenhos_casas as DC; from malha import Malha
INST = []; inst = lambda n_, x, y, z, yaw=0, s=1., c=(1, 1, 1): INST.append((n_, x, y, z, yaw, s, c)); src = open(A + "/trecho.py", encoding="utf-8").read(); g = dict(math=math, inst=inst); exec(src[src.index("class Parede"):src.index("COM_CARRO = {")], g)
L = dict(lojas=DL.LOJAS, casas=D.CASAS + DC.CASAS2, predios=DC.PREDIOS, galpoes=DC.GALPOES, semnome=D.SEMNOME + DL.SEMNOME_NOVOS)[grupo]; L = [f for f in L if not so or f.__name__ in so][n::k]; T0 = time.time(); os.makedirs(dest, exist_ok=True)
with bpy.data.libraries.load(A + "/../../art/unreal/KM18_Kit.blend") as (s_, d_): d_.objects = [q for q in s_.objects if q.startswith("SM_")]
K = {o.name.split(".")[0]: o.data for o in d_.objects if o}; V = []; falta = set(); G = lambda x, y: -.17
for i, f in enumerate(L):
    w = dict(lojas=7.4, casas=6.8, predios=11., galpoes=15., semnome=7.4)[grupo]; fundo = 9.; X = i * 60.; m = Malha(); q = [(X, 0), (X + w, 0), (X + w, fundo), (X, fundo)]; r = random.Random(i + 5); pisos = dict(lojas=[3.7, 2.85], casas=[2.95, 2.85], predios=[2.95] + [2.85] * 4, galpoes=[6.2], semnome=[3.7, 2.85])[grupo]; H = sum(pisos)
    l = dict(id=i * 37 + 11, q=q, c=(X, 0), hero=os.environ.get("LEVE") is None, _face=0); nome = f.__name__.replace("_", " ").title(); l.update(local=dict(name=nome, num=str(100 + i))) if grupo == "lojas" else None
    est = dict(cor=D.hx(r.choice("E8DFCB CFD5D3 E3C9A8 D8DCCB EFE3D0".split())), base=D.hx("7B6A58"), forte=D.hx(r.choice("B5382A 1F4E79 2F6B4F D9622B".split())), ferro=D.hx(r.choice(("F2F2EE", "2B2E31"))), friso=D.hx("F1EDE4"), rolo=D.hx("9AA0A3"), jan="SM_Janela_Alum_%s", telha=(1, 1, 1)); obst = []
    W = g["Parede"](m, q[0], q[1], 0.); dentro = lambda p, q_: X - .1 <= p[0] <= X + w + .1 and -.1 <= p[1] <= fundo; o = D.Obra(W, l, H, pisos, est, inst, G, dentro, obst); o.funda = 5.; o.andar = D.ANDARES[i % len(D.ANDARES)]; f(o); D.completa(o, "comercio" if grupo in ("lojas", "semnome") else "casa"); W.muro(-.6, H + .3, "Pintura", est["cor"])
    for a, b in ((q[1], q[2]), (q[2], q[3]), (q[3], q[0])): g["Parede"](m, a, b, 0.).muro(-.6, H + .3, "Pintura", est["cor"])
    m.poly(q, H + .02, "Concreto"); m.poly([(X - 9, -3.), (X + w + 9, -3.), (X + w + 9, 0), (X - 9, 0)], -.0 - .02, "Calcada"); m.poly([(X - 30, -30), (X + w + 30, -30), (X + w + 30, -3.), (X - 30, -3.)], -.17, "Asfalto"); m.objeto("L_" + f.__name__); print("DESENHO", i, f.__name__, "tris", sum(len(p) - 2 for p in m.f)); R = max(9.5, w * .95 + 2.6, H * 1.15 + 1.5); V.append(((X + w * .5 + R * .36, -R, 2.6 if H < 9 else 4.), (X + w * .5, 0, H * .47), f.__name__))
[bpy.data.objects.remove(q) for q in list(bpy.data.objects) if q.name == "Cube"]
for e in INST:
    if "_Transp" in e[0]: continue                                     # vidro sem material aqui: some para mostrar o interior
    if e[0] not in K: falta.add(e[0]); continue
    o = bpy.data.objects.new("i", K[e[0]]); o.location = e[1:4]; o.rotation_euler = (0, 0, e[4]); o.scale = (e[5],) * 3; o.color = (*e[6], 1); bpy.context.scene.collection.objects.link(o)
print("SEM MODULO", falta); arq = lambda i: os.path.abspath(f"{dest}/{V[i][2]}.png"); sys.argv = ["x", "--", arq(0), *map(str, (*V[0][0], *V[0][1], 23))]; bpy.context.scene.render.resolution_percentage = 100
exec(open(A + "/previa.py", encoding="utf-8").read().replace("__file__", repr(A + "/previa.py")).replace("1400, 800", "640, 480")); sc = bpy.context.scene; cam = sc.camera
for i in range(1, len(V)): cam.location = V[i][0]; cam.rotation_euler = (Vector(V[i][1]) - Vector(V[i][0])).to_track_quat("-Z", "Y").to_euler(); sc.render.filepath = arq(i); bpy.ops.render.render(write_still=True)
print("CATALOGO", grupo, len(V), round(time.time() - T0), "s")
