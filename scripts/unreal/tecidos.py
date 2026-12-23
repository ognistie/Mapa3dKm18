"""Trama dos tecidos (normal repetivel): malha, sarja e moletom. Saida: art/unreal/pessoas/tex/T_Tec_*_N.png"""
import numpy as np, os
from PIL import Image
S = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../art/unreal/pessoas/tex")) + "/"; n = 512; y, x = np.mgrid[0:n, 0:n] / n; r = np.random.default_rng(2)
def normal(h, f, nome):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * f; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * f; N = np.stack([-dx, dy, np.ones_like(h)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True); Image.fromarray(((N * .5 + .5) * 255).astype(np.uint8)).save(S + nome)
def ruido(o):
    a = np.fft.fft2(r.normal(size=(n, n))); f = np.hypot(np.fft.fftfreq(n)[:, None], np.fft.fftfreq(n)[None]) * n; b = np.real(np.fft.ifft2(a * np.exp(-((f - o) / (o * .5)) ** 2))); return b / b.std()
k = 24; u, v = x * k, y * k * 1.5; malha = np.abs(np.sin(np.pi * (u + .22 * np.abs(((v * 2) % 2) - 1)))) * (.7 + .3 * np.abs(np.sin(np.pi * v))); normal(malha * 3 + ruido(60) * .12, 1., "T_Tec_Malha_N.png")
normal(np.abs(np.sin(np.pi * (x * 32 + y * 32))) * 2.4 + np.sin(2 * np.pi * x * 64) * .4 + ruido(80) * .25, 1., "T_Tec_Sarja_N.png"); normal(ruido(26) * .9 + ruido(70) * .6, 1., "T_Tec_Moletom_N.png")
