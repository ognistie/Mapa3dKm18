"""Canal local de automacao: executa, no editor aberto, os .py colocados em Saved/Bridge/in.
Uso: python Scripts/send.py arquivo.py   (nao abre porta de rede)"""
import unreal, os, io, traceback, contextlib, glob
ROOT = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir()), "Bridge")
IN, OUT = os.path.join(ROOT, "in"), os.path.join(ROOT, "out")
os.makedirs(IN, exist_ok=True); os.makedirs(OUT, exist_ok=True)
STATE = {"busy": False}
SCOPE = {"unreal": unreal, "__name__": "__bridge__"}
def _tick(_dt):
    if STATE["busy"]: return
    files = sorted(glob.glob(os.path.join(IN, "*.py")))
    if not files: return
    STATE["busy"] = True
    f = files[0]; name = os.path.basename(f)[:-3]; buf = io.StringIO(); ok = True
    try:
        src = open(f, encoding="utf-8").read(); os.remove(f)
        with contextlib.redirect_stdout(buf):
            exec(compile(src, name, "exec"), SCOPE)
    except BaseException:
        ok = False; buf.write(traceback.format_exc())
    finally:
        STATE["busy"] = False
    tmp = os.path.join(OUT, name + ".tmp")
    open(tmp, "w", encoding="utf-8").write(("OK\n" if ok else "FAIL\n") + buf.getvalue())
    os.replace(tmp, os.path.join(OUT, name + ".txt"))
HANDLE = unreal.register_slate_post_tick_callback(_tick)
open(os.path.join(ROOT, "ready"), "w").write("ok")
unreal.log("KM18_BRIDGE_READY")
