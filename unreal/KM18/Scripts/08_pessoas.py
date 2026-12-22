"""Importa as pessoas vestidas no esqueleto do Mannequin e cria variacoes de roupa/pele."""
import unreal, os
exec(open(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()) + "Scripts/bp.py", encoding="utf-8").read())
RAIZ = os.path.abspath(os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "../../art/unreal")); DST = "/Game/KM18/Pessoas"; SK = EL.load_asset("/Game/Characters/Mannequins/Meshes/SK_Mannequin"); ME = unreal.MaterialEditingLibrary
for n in ("SKM_Pessoa_A", "SKM_Pessoa_B"):
    t = unreal.AssetImportTask(); t.filename = f"{RAIZ}/pessoas/{n}.fbx"; t.destination_path = DST; t.destination_name = n; t.automated = True; t.replace_existing = True; t.save = False
    o = unreal.FbxImportUI(); o.import_mesh = True; o.import_as_skeletal = True; o.mesh_type_to_import = unreal.FBXImportType.FBXIT_SKELETAL_MESH; o.skeleton = SK; o.import_materials = False; o.import_textures = False; o.import_animations = False; o.create_physics_asset = False; o.skeletal_mesh_import_data.set_editor_property("normal_import_method", unreal.FBXNormalImportMethod.FBXNIM_COMPUTE_NORMALS); t.options = o
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t]); m = EL.load_asset(f"{DST}/{n}"); b = m.get_bounds(); print(n, m, "altura cm", round(b.box_extent.z * 2, 1), [str(x.material_slot_name) for x in m.materials], m.skeleton.get_name())
def mi(n, cor, rug):
    p = f"{DST}/MI_{n}"; a = EL.load_asset(p) if EL.does_asset_exist(p) else unreal.AssetToolsHelpers.get_asset_tools().create_asset("MI_" + n, DST, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); ME.set_material_instance_parent(a, EL.load_asset("/Game/KM18/Materiais/M_Liso")); ME.set_material_instance_vector_parameter_value(a, "Cor", unreal.LinearColor(*cor, 1)); ME.set_material_instance_scalar_parameter_value(a, "Rugosidade", rug); ME.update_material_instance(a); EL.save_loaded_asset(a, False); return a
PELE = [mi(f"Pele{i}", c, .5) for i, c in enumerate(((.46, .27, .18), (.24, .125, .075), (.10, .05, .032), (.58, .37, .27)))]; CAM = [mi(f"Camisa{i}", c, .88) for i, c in enumerate(((.10, .20, .17), (.62, .60, .55), (.30, .05, .045), (.05, .055, .065), (.55, .33, .06), (.10, .17, .33)))]; CAL = [mi(f"Calca{i}", c, .9) for i, c in enumerate(((.030, .045, .080), (.045, .045, .045), (.26, .21, .14)))]; CAB = [mi(f"Cabelo{i}", c, .62) for i, c in enumerate(((.012, .009, .007), (.05, .027, .014), (.22, .21, .20)))]
FIX = dict(Sapato=mi("Sapato", (.55, .54, .51), .7), Sola=mi("Sola", (.03, .03, .03), .8), Labio=mi("Labio", (.30, .12, .095), .5), Olho=mi("Olho", (.72, .71, .68), .25), Iris=mi("Iris", (.012, .008, .006), .15))
def traje(m, p, c, k, h): return [dict(Pele=PELE[p], Camisa=CAM[c], Calca=CAL[k], Cabelo=CAB[h], **FIX)[str(x.material_slot_name)] for x in m.materials]
for n, t in (("SKM_Pessoa_A", (0, 0, 0, 0)), ("SKM_Pessoa_B", (1, 4, 0, 0))):
    m = EL.load_asset(f"{DST}/{n}"); L = list(m.materials)
    for s, x in zip(L, traje(m, *t)): s.set_editor_property("material_interface", x)
    m.set_editor_property("materials", L); EL.save_loaded_asset(m, False)
for bn, comp_ in (("BP_Pedestre", "mesh"),):
    b = EL.load_asset(f"{JOGO}/{bn}"); _B.call_method("GetDefaultObject", (b,)).get_editor_property("mesh").set_skinned_asset_and_update(EL.load_asset(f"{DST}/SKM_Pessoa_A")); compila(b)
import random; r = random.Random(3)
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if a.get_actor_label().startswith("Pedestre_"):
        c = a.get_component_by_class(unreal.SkeletalMeshComponent); m = EL.load_asset(f"{DST}/SKM_Pessoa_{r.choice('AB')}"); c.set_skinned_asset_and_update(m); [c.set_material(i, x) for i, x in enumerate(traje(m, r.randrange(4), r.randrange(6), r.randrange(3), r.choice((0, 0, 1, 2))))]; s = r.uniform(.92, 1.02); c.set_relative_scale3d(unreal.Vector(s, s, s))
