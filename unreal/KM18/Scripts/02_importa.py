"""Importa os GLB do Blender como StaticMesh Nanite e aplica materiais pelo nome do slot. ARQ define quais."""
import unreal, os, time, json
RAIZ = os.path.abspath(os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "../../art/unreal"))
EL = unreal.EditorAssetLibrary; SM = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
def importa(arq, pasta):
    t0 = time.time(); p = unreal.InterchangeGenericAssetsPipeline(); p.set_editor_property("use_source_name_for_asset", False)
    mp, ma = p.get_editor_property("mesh_pipeline"), p.get_editor_property("material_pipeline"); mp.set_editor_property("combine_static_meshes_behavior", unreal.InterchangeCombineStaticMeshesBehavior.DO_NOT_COMBINE); mp.set_editor_property("build_nanite", True); mp.set_editor_property("collision", arq == "kit"); mp.set_editor_property("generate_lightmap_u_vs", False); ma.set_editor_property("import_materials", False); ma.get_editor_property("texture_pipeline").set_editor_property("import_textures", False)
    c = p.get_editor_property("common_meshes_properties"); c.set_editor_property("vertex_color_import_option", unreal.InterchangeVertexColorImportOption.IVCIO_REPLACE); c.set_editor_property("recompute_normals", False); c.set_editor_property("recompute_tangents", True)
    im = unreal.InterchangeManager.get_interchange_manager_scripted(); src = im.create_source_data(f"{RAIZ}/glb/{arq}.glb"); a = unreal.ImportAssetParameters(); a.set_editor_property("is_automated", True); a.set_editor_property("replace_existing", True); a.set_editor_property("override_pipelines", [unreal.SoftObjectPath(p.get_path_name())]); im.import_asset(pasta, src, a); dg = open(f"{RAIZ}/glb/{arq}.glb", "rb").read(); NOVOS = {i["name"] for i in json.loads(dg[20:20 + int.from_bytes(dg[12:16], "little")])["meshes"]}
    n = 0; falta = set()
    for x in EL.list_assets(pasta, True):
        if x.split(".")[-1] not in NOVOS: continue
        m = EL.load_asset(x)
        if not isinstance(m, unreal.StaticMesh): continue
        n += 1; ms = m.get_editor_property("static_materials")
        for i, s in enumerate(ms):
            nome = str(s.get_editor_property("imported_material_slot_name")); nome = "Esmalte" if nome == "MetalPintado" and m.get_name().startswith("SM_Movel_") else nome; mi = f"/Game/KM18/Materiais/MI_{nome}"
            if EL.does_asset_exist(mi): s.set_editor_property("material_interface", EL.load_asset(mi)); ms[i] = s
            else: falta.add(nome)
        m.set_editor_property("static_materials", ms)      # todos de uma vez: trocar um por um reconstruia a malha a cada material
        b = m.get_editor_property("body_setup")
        if b: b.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        if "_Transp" in m.get_name(): q = m.get_editor_property("nanite_settings"); q.set_editor_property("enabled", False); SM.set_nanite_settings(m, q, True)
        EL.save_loaded_asset(m, False)
    print(arq, n, "malhas", f"{time.time()-t0:.0f}s", "sem material:", falta)
for a in ARQ: importa(a, "/Game/KM18/Malhas/" + a.split("_")[0].capitalize()); unreal.SystemLibrary.collect_garbage()
# O chao colide pela malha de reserva do Nanite: sem 100% dos triangulos ela abre furos e o pedestre trava.
_S = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
LOTE = globals().get("EM_LOTE", False)                                # importa_tudo.sh faz as duas revisoes uma vez so, no fim (ARQ = [])
for x in ([] if LOTE else unreal.EditorAssetLibrary.list_assets("/Game/KM18/Malhas/Vias", True, False)):
    m = unreal.load_asset(x)
    if isinstance(m, unreal.StaticMesh) and "Solo" in x and m.get_num_triangles(0) < 400000: n = m.get_editor_property("nanite_settings"); n.set_editor_property("fallback_target", unreal.NaniteFallbackTarget.PERCENT_TRIANGLES); n.set_editor_property("fallback_percent_triangles", 1.); _S.set_nanite_settings(m, n, True); unreal.EditorAssetLibrary.save_loaded_asset(m, False)
# Letras finas somem na simplificacao do Nanite: os lotes com nome de comercio usam a malha comum.
def letreiros():
    k = 0
    for x in [*unreal.EditorAssetLibrary.list_assets("/Game/KM18/Malhas/Lotes", True, False), *[q for q in unreal.EditorAssetLibrary.list_assets("/Game/KM18/Malhas/Vias", True, False) if "SM_Letras_" in q], "/Game/KM18/Malhas/Vias/SM_Estacao", "/Game/KM18/Malhas/Vias/SM_EstacaoPatio"]:
        m = unreal.load_asset(x)
        if isinstance(m, unreal.StaticMesh) and any("LuzLetreiro" in (q.material_interface.get_name() if q.material_interface else "") for q in m.static_materials):
            n = m.get_editor_property("nanite_settings")
            if n.get_editor_property("enabled"): n.set_editor_property("enabled", False); _S.set_nanite_settings(m, n, True); unreal.EditorAssetLibrary.save_loaded_asset(m, False); k += 1
    print("letreiros sem Nanite", k)
if not LOTE and (any(a.startswith(("lotes", "vias")) for a in ARQ) or not ARQ): letreiros()
