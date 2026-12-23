"""Junta imagens lado a lado: python junta.py saida.png colunas a.png b.png ..."""
import sys; from PIL import Image
I = [Image.open(f).convert("RGB") for f in sys.argv[3:]]; c = int(sys.argv[2]); w, h = I[0].size; r = (len(I) + c - 1) // c; S = Image.new("RGB", (w * c, h * r)); [S.paste(i, (k % c * w, k // c * h)) for k, i in enumerate(I)]; S.save(sys.argv[1])
