"""Confere, num mapa vazio, se as malhas de BP_VeiculoSimulado sobrevivem a salvar e recarregar."""
import unreal
EL = unreal.EditorAssetLibrary; AS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); LS = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); T = "/Game/KM18/Maps/_teste_veiculo"
K = EL.load_blueprint_class("/Game/KM18/Jogo/BP_VeiculoSimulado"); CUBO = EL.load_asset("/Engine/BasicShapes/Cube")
def C(e, n): return next(c for c in e.get_components_by_class(unreal.StaticMeshComponent) if c.get_name() == n)
def estado(e): return {c.get_name(): (c.static_mesh.get_name() if c.static_mesh else None, c.get_instance_count() if isinstance(c, unreal.InstancedStaticMeshComponent) else "", round(c.relative_location.x)) for c in e.get_components_by_class(unreal.StaticMeshComponent)}
if EL.does_asset_exist(T): LS.load_level("/Engine/Maps/Entry"); EL.delete_asset(T)
LS.new_level(T)
a = AS.spawn_actor_from_class(K, unreal.Vector(0, 0, 0)); a.set_actor_label("velho"); a.set_editor_property("Raio", 30.); ks = {c.get_name(): c for c in a.get_components_by_class(unreal.StaticMeshComponent)}
m = ks["Malha"]; m.set_static_mesh(CUBO); print("1", estado(a)); m.set_mobility(unreal.ComponentMobility.MOVABLE); m.set_editor_property("num_custom_data_floats", 4); print("2", estado(a), "mesmo", C(a, "Malha") == m); m.add_instance(unreal.Transform()); ks["Freio"].set_static_mesh(CUBO); print("3", estado(a))
b = AS.spawn_actor_from_class(K, unreal.Vector(0, 900, 0)); b.set_actor_label("novo"); b.set_editor_property("Raio", 30.)
C(b, "Malha").set_editor_property("num_custom_data_floats", 4); C(b, "Malha").set_editor_property("static_mesh", CUBO); C(b, "Malha").add_instance(unreal.Transform()); [C(b, "Malha").set_custom_data_value(0, q, .5, True) for q in range(4)]
for n in ("Freio", "RodaDE", "RodaDD", "RodaTE", "RodaTD"): C(b, n).set_editor_property("static_mesh", CUBO); C(b, n).set_editor_property("relative_location", unreal.Vector(70, 0, 30))
print("4", estado(b)); LS.save_current_level(); LS.load_level("/Engine/Maps/Entry"); LS.load_level(T)
for e in AS.get_all_level_actors():
    if e.get_class().get_name() == "BP_VeiculoSimulado_C": print("depois", e.get_actor_label(), estado(e), list(C(e, "Malha").get_editor_property("per_instance_sm_custom_data"))[:4])
LS.load_level("/Engine/Maps/Entry"); EL.delete_asset(T)
