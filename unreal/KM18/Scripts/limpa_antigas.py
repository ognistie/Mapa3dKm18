"""Apaga de /Game/KM18/Malhas as malhas geradas que nao existem mais nos GLB atuais (nomes de setor antigos). So mexe em SM_ gerados pelo Blender; LISTA=True apenas lista."""
import unreal, os, json, glob
EL = unreal.EditorAssetLibrary; RAIZ = os.path.abspath(os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "../../art/unreal/glb"))
nomes = lambda f: {i["name"] for i in json.loads(open(f, "rb").read()[20:].split(b"BIN\0")[0].rsplit(b"}", 1)[0] + b"}")["meshes"]}; por = {}
for f in glob.glob(RAIZ + "/*.glb"): por.setdefault(os.path.basename(f)[:-4].split("_")[0].capitalize(), set()).update(nomes(f))
for pasta, bons in por.items():
    velhas = [x for x in EL.list_assets("/Game/KM18/Malhas/" + pasta, True) if x.split(".")[-1].startswith("SM_") and x.split(".")[-1] not in bons]; print(pasta, "atuais", len(bons), "antigas", len(velhas), velhas[:4])
    if not globals().get("LISTA"): [EL.delete_asset(x.split(".")[0]) for x in velhas]
