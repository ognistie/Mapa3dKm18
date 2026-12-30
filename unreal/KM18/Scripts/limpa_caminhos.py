"""Antes de um commit, com o editor fechado: troca o nome do usuario do Windows por um de mesmo tamanho nos caminhos gravados pelos .uasset."""
import glob, os, re, time
u = os.path.basename(os.path.expanduser("~")); n = (b"local" + b"_" * 99)[:len(u)]; k = 0
for f in glob.glob(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Content/KM18/**/*.u*"), recursive=True):
    b = open(f, "rb").read(); c = re.sub(rb"(Users[/\\])" + re.escape(u.encode()) + rb"(?=[/\\])", lambda m: m[1] + n, b)
    c = re.sub(b"(" + "Users".encode("utf-16le") + rb"[/\\]\x00)" + re.escape(u.encode("utf-16le")) + rb"(?=[/\\]\x00)", lambda m: m[1] + n.decode().encode("utf-16le"), c)  # as texturas guardam o caminho em UTF-16
    if c == b: continue
    for t in range(20):                                                  # o OneDrive trava o arquivo por instantes
        try: open(f, "r+b").write(c); k += 1; break  # mesmo tamanho: grava por cima, sem truncar
        except OSError:
            if t == 19: raise
            time.sleep(.5)
print("arquivos limpos", k)
