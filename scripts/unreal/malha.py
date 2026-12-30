"""Construtor de malhas em metros com UV metrico, cor por vertice e materiais compartilhados."""
import bpy, math, numpy as np
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
MATS = {}
def material(n):
    m = bpy.data.materials.get(n) or bpy.data.materials.new(n); return m
class Malha:
    z = ()                                                            # malha vinda do cache antigo nao tem o campo
    def __init__(s): s.v = []; s.f = []; s.m = []; s.uv = []; s.c = []; s.sm = []; s.slots = []; s.z = ()
    def _partes(s):
        """Faces ainda em listas, viradas em vetores: posicao, uv, cor, tamanho da face, indices, material e suavizacao."""
        return (np.array(s.v, np.float32).reshape(-1, 3), np.array(s.uv, np.float32).reshape(-1, 2), np.array(s.c, np.float32).reshape(-1, 4), np.array([len(f) for f in s.f], np.int32), np.fromiter((i for f in s.f for i in f), np.int32), np.array(s.m, np.int32), np.array(s.sm, bool))
    def compacta(s):
        """Guarda o que ja foi montado em vetores, que ocupam cerca de um decimo das listas. Quem chama nao pode ter indices de vertice pendentes."""
        if s.f: s.z = [*s.z, s._partes()]; s.v = []; s.f = []; s.m = []; s.uv = []; s.c = []; s.sm = []
    def fim(s, *a): o = s.objeto(*a); s.__init__(); return o      # vira objeto e devolve a memoria
    def slot(s, n):
        if n not in s.slots: s.slots.append(n)
        return s.slots.index(n)
    def face(s, pts, mat, tint=(1, 1, 1), uv=None, smooth=False, dirt=0.):
        """Pontos em sentido anti-horario visto de fora. dirt: valor ou lista por ponto (0 limpo, 1 sujo)."""
        i = len(s.v); s.v.extend(tuple(p) for p in pts); s.f.append(tuple(range(i, i + len(pts)))); s.m.append(s.slot(mat)); s.sm.append(smooth)
        if uv is None:
            a, b, c = (Vector(pts[0]), Vector(pts[1]), Vector(pts[2])); n = (b - a).cross(c - a)
            if n.length < 1e-9 and len(pts) > 3: n = (c - a).cross(Vector(pts[3]) - a)
            n = n.normalized() if n.length > 1e-12 else Vector((0, 0, 1))
            if abs(n.z) > .75: uv = [(p[0], p[1]) for p in pts]
            else:
                t = Vector((-n.y, n.x, 0)).normalized(); up = n.cross(t)
                uv = [(p[0] * t.x + p[1] * t.y, p[2] if abs(n.z) < .2 else up.x * p[0] + up.y * p[1] + up.z * p[2]) for p in pts]
        s.uv.extend(uv)
        d = dirt if isinstance(dirt, (list, tuple)) else [dirt] * len(pts)
        s.c.extend((tint[0], tint[1], tint[2], 1 - k) for k in d)
    def poly(s, ring, z, mat, tint=(1, 1, 1), up=True, dirt=0.):
        """Poligono plano ou com cota por ponto; ring anti-horario."""
        P = [Vector((p[0], p[1], z if not callable(z) else z(p))) for p in ring]
        for t in tessellate_polygon([P]):
            a, b, c = [P[k] for k in t]
            if ((b - a).cross(c - a).z > 0) != up: a, c = c, a
            s.face([a, b, c], mat, tint, dirt=dirt)
    def box(s, x0, y0, z0, x1, y1, z1, mat, tint=(1, 1, 1), b=0., skip="", dirt=0.):
        """Caixa alinhada; b chanfra as arestas verticais e superiores."""
        if x1 < x0: x0, x1 = x1, x0
        if y1 < y0: y0, y1 = y1, y0
        b = min(b, (x1 - x0) * .45, (y1 - y0) * .45, (z1 - z0) * .45)
        if b <= 0:
            r = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        else: r = [(x0 + b, y0), (x1 - b, y0), (x1, y0 + b), (x1, y1 - b), (x1 - b, y1), (x0 + b, y1), (x0, y1 - b), (x0, y0 + b)]
        n = len(r); zt = z1 - b
        for i in range(n):
            p, q = r[i], r[(i + 1) % n]
            s.face([(*p, z0), (*q, z0), (*q, zt), (*p, zt)], mat, tint, dirt=dirt)
        if b > 0:
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; fx, fy = 1 - 2 * b / (x1 - x0), 1 - 2 * b / (y1 - y0)
            ri = [(cx + (p[0] - cx) * fx, cy + (p[1] - cy) * fy) for p in r]
            for i in range(n):
                j = (i + 1) % n; s.face([(*r[i], zt), (*r[j], zt), (*ri[j], z1), (*ri[i], z1)], mat, tint, dirt=dirt)
            s.face([(*p, z1) for p in ri], mat, tint, dirt=dirt)
        elif "t" not in skip: s.face([(*p, z1) for p in r], mat, tint, dirt=dirt)
        if "b" not in skip: s.face([(*p, z0) for p in reversed(r)], mat, tint, dirt=dirt)
    def tube(s, path, r, mat, tint=(1, 1, 1), n=8, caps=True, r2=None):
        P = [Vector(p) for p in path]; rings = []; acc = 0
        for i, p in enumerate(P):
            d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
            a = d.cross(Vector((0, 0, 1)));  a = a.normalized() if a.length > .05 else Vector((1, 0, 0)); b = a.cross(d).normalized()
            k = r if r2 is None else r + (r2 - r) * i / (len(P) - 1)
            if i: acc += (p - P[i - 1]).length
            rings.append(([p + a * math.cos(t * 2 * math.pi / n) * k + b * math.sin(t * 2 * math.pi / n) * k for t in range(n)], acc))
        for (A, la), (B, lb) in zip(rings, rings[1:]):
            for i in range(n):
                j = (i + 1) % n; w = 2 * math.pi * r / n
                s.face([A[j], A[i], B[i], B[j]], mat, tint, uv=[(w * (i + 1), la), (w * i, la), (w * i, lb), (w * (i + 1), lb)], smooth=True)
        if caps: s.face(list(rings[0][0]), mat, tint); s.face(list(reversed(rings[-1][0])), mat, tint)
    def cyl(s, x, y, z0, z1, r, mat, tint=(1, 1, 1), n=16, r2=None): s.tube([(x, y, z0), (x, y, z1)], r, mat, tint, n, True, r2)
    def lathe(s, prof, mat, tint=(1, 1, 1), n=20, at=(0, 0, 0)):
        """prof: lista (raio, z) de baixo para cima."""
        for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
            for i in range(n):
                a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
                q = [(at[0] + r * math.cos(t), at[1] + r * math.sin(t), at[2] + z) for r, z, t in ((r0, z0, a), (r0, z0, b), (r1, z1, b), (r1, z1, a))]
                if r0 < 1e-4: q = [q[0], q[2], q[3]]
                elif r1 < 1e-4: q = q[:3]
                s.face(q, mat, tint, smooth=True)
    def add(s, o, at=(0, 0, 0), yaw=0., sc=1.):
        """Funde outra malha transformada."""
        c, n = math.cos(yaw), math.sin(yaw); i = len(s.v)
        s.v.extend((at[0] + sc * (x * c - y * n), at[1] + sc * (x * n + y * c), at[2] + sc * z) for x, y, z in o.v)
        s.f.extend(tuple(k + i for k in f) for f in o.f); mp = [s.slot(k) for k in o.slots]; s.m.extend(mp[k] for k in o.m); s.uv.extend(o.uv); s.c.extend(o.c); s.sm.extend(o.sm)
    def text(s, txt, w, h, at, yaw, mat, tint=(1, 1, 1), depth=.02, flat=False):
        """Texto centrado em at, virado para -Y local; w,h limites em metros."""
        cu = bpy.data.curves.new("t", "FONT"); cu.body = txt; cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.extrude = 0; cu.resolution_u = 3
        ob = bpy.data.objects.new("t", cu); bpy.context.scene.collection.objects.link(ob)
        me = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); bpy.context.view_layer.update()
        V = [v.co.copy() for v in me.vertices]
        if V:
            x0, x1 = min(v.x for v in V), max(v.x for v in V); y0, y1 = min(v.y for v in V), max(v.y for v in V)
            k = min(w / (x1 - x0), h / (y1 - y0)); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; c, n = math.cos(yaw), math.sin(yaw)
            def T(v, d=0):
                a, b = (v.x - cx) * k, (v.y - cy) * k
                return (at[0] + a * c - b * n, at[1] + a * n + b * c, at[2]) if flat else (at[0] + a * c + d * n, at[1] + a * n - d * c, at[2] + b)
            for p in me.polygons:
                s.face([T(V[i], depth) for i in p.vertices], mat, tint)
            if not flat:
                cnt = {}
                for p in me.polygons:
                    vs = list(p.vertices)
                    for a, b in zip(vs, vs[1:] + vs[:1]): cnt[(a, b)] = 1
                for a, b in cnt:
                    if (b, a) not in cnt: s.face([T(V[a], 0), T(V[b], 0), T(V[b], depth), T(V[a], depth)], mat, tint)
        ob.to_mesh_clear(); bpy.data.objects.remove(ob); bpy.data.curves.remove(cu)
    def objeto(s, nome, col=None, merge=True):
        me = bpy.data.meshes.new(nome); T = [*s.z, s._partes()]; n0 = np.cumsum([0] + [len(t[0]) for t in T]); v, uv, c, lens, _, mat, sm = (np.concatenate([t[k] for t in T]) for k in range(7)); lp = np.concatenate([t[4] + b for t, b in zip(T, n0)]).astype(np.int32)
        me.vertices.add(len(v)); me.vertices.foreach_set("co", v.ravel()); me.loops.add(len(lp)); me.loops.foreach_set("vertex_index", lp); me.polygons.add(len(lens))
        me.polygons.foreach_set("loop_start", np.concatenate([[0], np.cumsum(lens)[:-1]]).astype(np.int32))
        for n in s.slots: me.materials.append(material(n))
        me.polygons.foreach_set("material_index", mat); me.polygons.foreach_set("use_smooth", sm)
        me.uv_layers.new(name="UVMap").data.foreach_set("uv", uv[lp].ravel())
        at = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER"); at.data.foreach_set("color", c[lp].ravel()); me.color_attributes.active_color = at
        me.update(calc_edges=True); me.validate()
        ob = bpy.data.objects.new(nome, me); (col or bpy.context.scene.collection).objects.link(ob)
        if merge and sm.any():
            import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bm.to_mesh(me); bm.free()
            me.set_sharp_from_angle(angle=math.radians(38))
        return ob
def exporta(objs, path):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_apply=True, export_yup=True, export_vertex_color="ACTIVE", export_all_vertex_colors=False,
        export_active_vertex_color_when_no_material=True, export_materials="EXPORT", export_tangents=False, export_animations=False, export_skins=False, export_morph=False)
