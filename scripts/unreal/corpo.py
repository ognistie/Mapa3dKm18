"""Ajusta os corpos gerados localmente (unreal/KM18/Scripts/00_exporta_corpo.py) ao esqueleto do UE5 Mannequin e guarda a base em unreal/KM18/Saved/Pessoa/base_{n}.blend (nao versionada).
Uso: blender -b -P scripts/unreal/corpo.py -- H1 M1 ..."""
import bpy, numpy as np, os, sys
from mathutils import Matrix, Vector
RZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")); ENT = RZ + "/unreal/KM18/Saved/Pessoa"
def importa(f):
    a = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=f); N = [o for o in bpy.data.objects if o not in a]; return next(o for o in N if o.type == "ARMATURE"), [o for o in N if o.type == "MESH"]
def ossos(arm): return {b.name: np.array(arm.matrix_world @ b.matrix_local) for b in arm.data.bones}, {b.name: b.parent.name if b.parent else None for b in arm.data.bones}
rot = lambda M: M[:3, :3] / np.linalg.norm(M[:3, :3], axis=0)
FILHO = {"pelvis": "spine_01", "spine_01": "spine_02", "spine_02": "spine_03", "spine_03": "spine_04", "spine_04": "spine_05", "spine_05": "neck_01", "neck_01": "neck_02", "neck_02": "head", **{f"{a}_{s}": f"{b}_{s}" for s in "lr" for a, b in (("clavicle", "upperarm"), ("upperarm", "lowerarm"), ("lowerarm", "hand"), ("thigh", "calf"), ("calf", "foot"), ("foot", "ball"), *((f"{d}_{i}", f"{d}_{j}") for d in ("index", "middle", "ring", "pinky") for i, j in (("metacarpal", "01"), ("01", "02"), ("02", "03"))), ("thumb_01", "thumb_02"), ("thumb_02", "thumb_03"))}}
def faz(n):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    man, mm = importa(f"{ENT}/{'SKM_Manny_Simple' if n[0] == 'H' else 'SKM_Quinn_Simple'}.fbx"); [bpy.data.objects.remove(o) for o in mm]; MD, _ = ossos(man); partes = []
    for q in ("Body", "Head"):
        arm, ms = importa(f"{ENT}/MH_{n}_{q}.fbx"); O, PAI = ossos(arm); T = {}
        for b in O:
            if b not in MD or b not in O: continue
            f = FILHO.get(b); A = rot(MD[b]) @ rot(O[b]).T; k = 1.; d0 = None
            if f in O and f in MD:                                        # gira pelo eixo real do osso e estica so no comprimento
                d0 = O[f][:3, 3] - O[b][:3, 3]; d1 = MD[f][:3, 3] - MD[b][:3, 3]; k = np.linalg.norm(d1) / np.linalg.norm(d0); u = d0 / np.linalg.norm(d0); v = d1 / np.linalg.norm(d1); r = np.array(Vector(A @ u).rotation_difference(Vector(v)).to_matrix()); A = r @ A; S = np.eye(3) + (k - 1) * np.outer(u, u)
            else: S = np.eye(3)
            T[b] = (A @ S, O[b][:3, 3], MD[b][:3, 3], k)
        for s in "lr":                                                  # torcao e auxiliares seguem o osso principal
            for a, pre in (("upperarm", "upperarm_twist"), ("lowerarm", "lowerarm_twist"), ("thigh", "thigh_twist"), ("calf", "calf_twist")):
                for b in O:
                    if b.startswith(pre) and b.endswith("_" + s) and f"{a}_{s}" in T: T[b] = T[f"{a}_{s}"]
        # tronco: deslocamento continuo entre marcos equivalentes (as vertebras do Mannequin ficam em alturas diferentes e arrastariam os ombros)
        mk = [b for b in ("pelvis", "clavicle_l", "neck_01", "neck_02", "head")]; zs = np.array([O[b][2, 3] for b in mk]); dl = np.array([MD[b][:3, 3] - O[b][:3, 3] for b in mk]); dl[:, 0] = 0; desl = lambda z: np.stack([np.interp(z, zs, dl[:, k]) for k in range(3)], 1)
        def dono(b, D):
            while b is not None and b not in D: b = PAI[b]
            return b or "pelvis"
        if q == "Body": print(n, "alongamento", {b: round(T[b][3], 2) for b in ("spine_02", "neck_01", "upperarm_l", "lowerarm_l", "thigh_l", "calf_l", "foot_l") if b in T}, "giro bracos", round(float(np.degrees(np.arccos(np.clip((np.trace(T["upperarm_l"][0]) - 1) / 2, -1, 1)))), 1))
        for o in ms:
            me = o.data; mw = np.array(o.matrix_world); V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", V); V = V.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3]; gn = [g.name for g in o.vertex_groups]; W = np.zeros_like(V); tot = np.zeros(len(V)); P = [{} for _ in V]
            C = {b: (dono(b, T), dono(b, MD)) for b in gn}; ent = {}
            for i, v in enumerate(me.vertices):
                for g in v.groups:
                    if g.weight > 1e-4: ent.setdefault(gn[g.group], []).append((i, g.weight))
            for b, L in ent.items():
                I = np.array([x[0] for x in L]); w = np.array([x[1] for x in L]); t = T[C[b][0]]; X = V[I] + desl(V[I][:, 2]) if C[b][0].startswith(("spine", "pelvis", "neck", "head")) else (V[I] - t[1]) @ t[0].T + t[2]; np.add.at(W, I, X * w[:, None]); np.add.at(tot, I, w); mb = C[b][1]
                for i, x in L: P[i][mb] = P[i].get(mb, 0) + x
            W /= np.maximum(tot, 1e-6)[:, None]; fecha = None
            if q == "Head":                                             # palpebra fechada: gira em torno do globo o que pesa nos ossos da palpebra
                fecha = W.copy()
                for s in "LR":
                    olho = O[f"FACIAL_{s}_Eye"][:3, 3]; olho = olho + desl(olho[None, 2])[0]
                    for alvo, g in (("EyelidUpper", 30.), ("EyelidLower", -8.)):
                        k = np.zeros(len(V))
                        for b, L in ent.items():
                            if f"FACIAL_{s}_{alvo}" in b: np.add.at(k, [x[0] for x in L], [x[1] for x in L])
                        a = np.radians(g) * np.clip(k, 0, 1); d = W - olho; fecha[:, 1] += np.cos(a) * d[:, 1] - np.sin(a) * d[:, 2] - d[:, 1]; fecha[:, 2] += np.sin(a) * d[:, 1] + np.cos(a) * d[:, 2] - d[:, 2]
                    print(n, "olho", s, olho.round(4), "vertices de palpebra", int((np.abs(fecha - W).sum(1) > 1e-4).sum()))
            o.parent = None; o.modifiers.clear(); o.matrix_world = Matrix.Identity(4); me.vertices.foreach_set("co", W.ravel()); o.vertex_groups.clear(); G = {b: o.vertex_groups.new(name=b) for b in MD}
            if fecha is not None: o.shape_key_add(name="Basis"); pk = o.shape_key_add(name="Pisca"); pk.data.foreach_set("co", fecha.ravel()); pk.value = 0
            for i, p in enumerate(P):
                L = sorted(p.items(), key=lambda k: -k[1])[:4]; s = sum(x for _, x in L) or 1
                for b, x in L: G[b].add([i], x / s, "REPLACE")
            me.update(); o.name = q; partes.append(o); print(n, q, "limites", W.min(0).round(3), W.max(0).round(3), "sem peso", int((tot < .5).sum()))
        bpy.data.objects.remove(arm)
    man.name = "root" if "root" in MD else man.name; bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=f"{ENT}/base_{n}.blend")
if __name__ == "__main__": [faz(n) for n in sys.argv[sys.argv.index("--") + 1:]]
