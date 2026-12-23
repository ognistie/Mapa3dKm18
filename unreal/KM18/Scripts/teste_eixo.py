"""Mostra o giro dos nos de BP_VeiculoSimulado num ator recem-criado e onde ficam os farois da malha."""
import unreal
BF = unreal.SubobjectDataBlueprintFunctionLibrary; print([k for k in dir(BF) if "parent" in k or "attach" in k], [k for k in dir(unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)) if "attach" in k])
AS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); EL = unreal.EditorAssetLibrary
a = AS.spawn_actor_from_class(EL.load_blueprint_class("/Game/KM18/Jogo/BP_VeiculoSimulado"), unreal.Vector(0, 0, 0))
for c in a.get_components_by_class(unreal.SceneComponent): print(c.get_name(), "pai", c.get_attach_parent().get_name() if c.get_attach_parent() else None, "giro", c.relative_rotation, "mundo", c.get_world_rotation())
AS.destroy_actor(a)
for n in ("SM_Freio_Hatch", "SM_Freio_MotoScooter"):
    for p in EL.list_assets("/Game/KM18/Malhas/Kit", True, False):
        if p.endswith("." + n): b = EL.load_asset(p).get_bounds(); print(n, "centro x", round(b.origin.x), "meia", round(b.box_extent.x))
