"""Antes de um commit: tira o nome do usuario do Windows dos .blend (o Blender grava a pasta pessoal neles).
blender -b --factory-startup --python scripts/unreal/limpa_blend.py"""
import glob, os, re
import bpy, zstandard
RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../art/unreal"); u = os.path.basename(os.path.expanduser("~")).encode(); n = (b"local" + b"_" * 99)[:len(u)]
for f in glob.glob(RAIZ + "/*.blend"):
    f = os.path.abspath(f); b = zstandard.ZstdDecompressor().stream_reader(open(f, "rb"), read_across_frames=True).read()
    c = re.sub(rb"(Users[/\\])" + re.escape(u) + rb"(?=[/\\])", lambda m: m[1] + n, b)     # mesmo tamanho: nao desloca blocos
    if c != b:
        with open(f + ".tmp", "wb") as h: h.write(zstandard.ZstdCompressor(level=3).compress(c))
        bpy.ops.wm.open_mainfile(filepath=f + ".tmp"); assert len(bpy.data.objects) > 10, f    # so substitui se abrir
        os.replace(f + ".tmp", f)
    print("LIMPO", os.path.basename(f), c != b, len(bpy.data.objects), "objetos")
