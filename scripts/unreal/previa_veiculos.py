"""Mostruario de veiculos. blender -b --factory-startup --python previa_veiculos.py -- carros|motos|motorista saida.png [modelos]"""
import sys, os, math; A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import bpy
[bpy.data.objects.remove(o) for o in list(bpy.data.objects)]
q, saida = sys.argv[sys.argv.index("--") + 1:][:2]
CORES = [(.75, .76, .78), (.02, .02, .025), (.30, .31, .33), (.45, .02, .02), (.02, .07, .28), (.8, .8, .78), (.05, .16, .10), (.42, .34, .22)]
if q in ("carros", "motorista"):
    import carro; M_ = sys.argv[sys.argv.index("--") + 3:] or [*carro.MODELOS];  D = {k: carro.MODELOS["SM_Carro_" + k.replace("SM_Carro_", "")](**(dict(motorista=i + 1) if q == "motorista" else {})) for i, k in enumerate(M_)}; n, dx, dy = min(5, len(M_)), 5.2, 4.2
else: import moto; D = {k: f() for k, f in moto.MOTOS.items()} | {k + "_parada": moto.parada(k) for k in moto.MOTOS}; n, dx, dy = 4, 2.7, 2.0
for i, (k, m) in enumerate(D.items()): o = m.objeto(k); o.location = ((i % n) * dx, (i // n) * dy, 0); o.rotation_euler = (0, 0, math.radians(28 if i < 99 and q != "tras" else 208)); o.color = (*CORES[i % len(CORES)], 1); print(k, "tris", sum(len(f) - 2 for f in m.f), m.info if hasattr(m, "info") else "")
L = -(-len(D) // n); cx, cy = (n - 1) * dx / 2, (L - 1) * dy / 2; f = (1 if len(D) > 6 else .62 if len(D) > 3 else .3) if q != "motos" else .42
sys.argv = sys.argv[:sys.argv.index("--") + 1] + [saida, *map(str, (cx, cy - 27 * f, 15 * f, cx, cy - .6 * f, .4, 36))]
exec(open(A + "/previa.py", encoding="utf-8").read().replace("__file__", repr(A + "/previa.py")))
