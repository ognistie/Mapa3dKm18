"""Antes de um commit, com o editor fechado: troca o nome do usuario do Windows por um de mesmo tamanho nos caminhos gravados pelos .uasset."""
import glob, os, re
u = os.path.basename(os.path.expanduser("~")); n = (b"local" + b"_" * 99)[:len(u)]; k = 0
for f in glob.glob(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Content/KM18/**/*.u*"), recursive=True):
    b = open(f, "rb").read(); c = re.sub(rb"(Users[/\\])" + re.escape(u.encode()) + rb"(?=[/\\])", lambda m: m[1] + n, b)
    if c != b: open(f, "wb").write(c); k += 1
print("arquivos limpos", k)
