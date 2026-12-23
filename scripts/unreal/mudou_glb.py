"""Separa em <grupo>_mudou_NN.glb so as malhas que mudaram entre duas impressoes de assinatura_glb.py. Uso: mudou_glb.py antes.json depois.json"""
import json, glob, struct, sys, os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../art/unreal/glb"); a, b = (json.load(open(f)) for f in sys.argv[1:3]); M = {k for k, v in b.items() if a.get(k) != v}; [os.remove(f) for f in glob.glob(R + "/*_mudou_*.glb")]; N = []
for f in sorted(glob.glob(R + "/*.glb")):
    d = open(f, "rb").read(); n = struct.unpack("<I", d[12:16])[0]; j = json.loads(d[20:20 + n]); fica = [i for i, m in enumerate(j["meshes"]) if m["name"] in M]
    if not fica: continue
    novo = {i: k for k, i in enumerate(fica)}; j["meshes"] = [j["meshes"][i] for i in fica]; nos = [q for q in j["nodes"] if q.get("mesh") in novo]
    for q in nos: q["mesh"] = novo[q["mesh"]]
    j["nodes"] = nos; j["scenes"] = [{"nodes": list(range(len(nos)))}]; j["scene"] = 0; t = json.dumps(j, separators=(",", ":")).encode(); t += b" " * (-len(t) % 4); r = d[20 + n:]
    g = os.path.basename(f).split("_")[0]; nome = f"{g}_mudou_{os.path.basename(f)[:-4].split('_', 1)[1] if '_' in os.path.basename(f) else '00'}"; open(f"{R}/{nome}.glb", "wb").write(struct.pack("<III", 0x46546C67, 2, 20 + len(t) + len(r)) + struct.pack("<II", len(t), 0x4E4F534A) + t + r); N.append(nome)
print(" ".join(N))
