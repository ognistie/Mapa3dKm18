"""Exporta Manny e Quinn (conteudo da Epic instalado com a engine) como medida e esqueleto para scripts/unreal/pessoa.py."""
import unreal, os
D = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()) + "Saved/Pessoa/"; os.makedirs(D, exist_ok=True)
for n in ("SKM_Manny_Simple", "SKM_Quinn_Simple"):
    t = unreal.AssetExportTask(); t.object = unreal.load_asset("/Game/Characters/Mannequins/Meshes/" + n); t.filename = D + n + ".fbx"; t.automated = True; t.prompt = False; t.replace_identical = True; t.exporter = unreal.SkeletalMeshExporterFBX(); t.options = unreal.FbxExportOption(); print(n, unreal.Exporter.run_asset_export_task(t))
