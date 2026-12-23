"""Impressao digital de cada malha dos GLB, para importar no Unreal so o que mudou. Uso: assinatura_glb.py saida.json"""
import json, glob, hashlib, struct, sys, os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../art/unreal/glb"); S = {}
for f in sorted(glob.glob(R + "/*.glb")):
    if os.path.basename(f).startswith("mudou"): continue
    b = open(f, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20 + n]); B = b[28 + n:]; mats = [m["name"] for m in j.get("materials", [])]
    for m in j["meshes"]:
        h = hashlib.md5()
        for p in m["primitives"]:
            h.update(mats[p["material"]].encode() if "material" in p else b"-")
            for k, i in sorted({**p["attributes"], "i": p["indices"]}.items()): a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]; o = v.get("byteOffset", 0) + a.get("byteOffset", 0); h.update(k.encode()); h.update(B[o:v.get("byteOffset", 0) + v["byteLength"]])
        S[m["name"]] = (os.path.basename(f).split("_")[0], h.hexdigest())
json.dump(S, open(sys.argv[1], "w")); print("malhas", len(S))
