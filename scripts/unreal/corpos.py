"""Exporta rosto (com o morfo Pisca) e corpo dos quatro modelos. Uso: blender -b -P scripts/unreal/corpos.py -- H1"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gente import *
n = sys.argv[-1]; arm, co, ca = base(n)
for o, q in ((co, "corpo"), (ca, "rosto")):
    ativa(o); bpy.ops.object.vertex_group_limit_total(group_select_mode="ALL", limit=4); bpy.ops.object.vertex_group_normalize_all(lock_active=False); o.name = f"SKM_{n}_{q}"; exporta(o, arm, o.name, q == "rosto")
