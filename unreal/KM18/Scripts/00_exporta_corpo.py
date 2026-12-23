"""Gera quatro corpos e rostos proprios com o MetaHuman instalado na engine (sem internet, sem retratar pessoa real) e exporta como base para scripts/unreal/pessoa.py.
O editor precisa abrir com o recurso ligado: Abrir-Editor.ps1 -Automacao -Extra "-EnablePlugins=MetaHumanCharacter". A saida fica so neste computador (conteudo da Epic)."""
import unreal, os, random
EL = unreal.EditorAssetLibrary; S = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem); D = "/Game/KM18/Pessoas/Base"; SAI = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()) + "Saved/Pessoa/"; os.makedirs(SAI, exist_ok=True)
QUEM = open(SAI + "quem.txt").read().split() if os.path.exists(SAI + "quem.txt") else ["H1", "M1", "H2", "M2"]      # um por vez poupa memoria
# medidas em cm; "Masculine/Feminine" vai de -2 a 2
GENTE = {"H1": ({"Height": 180, "Masculine/Feminine": -1.6, "Muscularity": -.1, "Across Shoulder": 41, "Chest": 102, "Waist": 86, "Hip": 99}, 3), "M1": ({"Height": 172, "Masculine/Feminine": 1.5, "Fat": -.5, "Waist": 76, "Hip": 101}, 8),
         "H2": ({"Height": 180, "Masculine/Feminine": -1.5, "Across Shoulder": 41, "Fat": 1.2, "Waist": 104}, 21), "M2": ({"Height": 172, "Masculine/Feminine": 1.4, "Fat": .9, "Waist": 90, "Hip": 112}, 34)}
for n, (med, sem) in GENTE.items():
    if n not in QUEM: continue
    p = f"{D}/MH_{n}"
    for q in (p, f"{D}/Geo/MH_{n}_Head", f"{D}/Geo/MH_{n}_Body"): EL.does_asset_exist(q) and EL.delete_asset(q)      # sempre do zero: a variacao do rosto e relativa ao padrao
    c = unreal.AssetToolsHelpers.get_asset_tools().create_asset("MH_" + n, D, unreal.MetaHumanCharacter, unreal.new_object(type=unreal.MetaHumanCharacterFactoryNew)); assert S.try_add_object_to_edit(character=c), n
    K = []
    for k in S.get_body_constraints(c): k.is_active = str(k.name) in med; k.target_measurement = float(med.get(str(k.name), k.target_measurement)); K.append(k)      # a lista devolvida e copia: precisa ser remontada
    S.set_body_constraints(c, K); S.commit_body_state(c); print(n, {str(k.name): round(k.target_measurement, 1) for k in S.get_body_constraints(c) if str(k.name) in med})
    # rosto: 22 regioes, cada uma com 8 numeros de posicao, a quantidade n e n feicoes; so as feicoes das regioes centrais variam, para o rosto continuar simetrico
    f = list(S.get_face_model_coefficients(c)); r = random.Random(sem); i = 1; k = 0
    for _ in range(int(f[0])):
        q = int(f[i + 8])
        if abs(f[i + 5]) < .5: f[i + 9:i + 9 + q] = [max(-1.6, min(1.6, r.gauss(0, .8))) for _ in range(q)]; k += 1
        i += 9 + q
    assert i == len(f), (i, len(f)); print(n, "regioes variadas", k); S.set_face_model_coefficients(c, f); S.commit_face_state(c)
    g = unreal.MetaHumanGeometryExportParams(); g.project_path = D + "/Geo"; g.head_skeletal_mesh = g.body_skeletal_mesh = g.overwrite_existing_assets = True; g.full_body_skeletal_mesh = False; unreal.MetaHumanCharacterExportBlueprintLibrary.export_geometry(c, g); S.remove_object_to_edit(character=c); EL.save_loaded_asset(c, False)
    for q in ("Head", "Body"):
        a = EL.load_asset(f"{D}/Geo/MH_{n}_{q}"); t = unreal.AssetExportTask(); t.object = a; t.filename = f"{SAI}MH_{n}_{q}.fbx"; t.automated = True; t.prompt = False; t.replace_identical = True; t.exporter = unreal.SkeletalMeshExporterFBX(); o = unreal.FbxExportOption(); o.level_of_detail = False; o.export_morph_targets = False; t.options = o; print(n, q, unreal.Exporter.run_asset_export_task(t), round(a.get_bounds().box_extent.z * 2, 1))
