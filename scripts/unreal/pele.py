"""Compoe as texturas de pele, olho e cilios a partir das mascaras instaladas com o MetaHuman (exportadas para unreal/KM18/Saved/Pessoa/tex, nao versionadas).
Saida em art/unreal/pessoas/tex (nao versionada): *_M = modulacao da cor da pele (0,5 = neutro); *_X = sobrancelha, raspado do couro cabeludo, barba, rugosidade."""
import numpy as np, os, random
from PIL import Image, ImageDraw, ImageFilter
RZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")); E = RZ + "/unreal/KM18/Saved/Pessoa/tex/"; S = RZ + "/art/unreal/pessoas/tex/"; os.makedirs(S, exist_ok=True); N = 2048
def le(n, c, t=N): return np.asarray(Image.open(E + n + ".png").convert("RGB").resize((t, t), Image.BILINEAR), np.float32)[..., "RGB".index(c)] / 255
def bor(a, r): return np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)), np.float32) / 255
def ruido(t, esc, sem):
    r = np.random.default_rng(sem); a = np.zeros((t, t), np.float32); p = 1.; tot = 0
    for o in esc: a += p * np.asarray(Image.fromarray((r.random((o, o)) * 255).astype(np.uint8)).resize((t, t), Image.BICUBIC), np.float32) / 255; tot += p; p *= .75
    a /= tot; return (a - a.mean()) / a.std()
def grava(n, *c): Image.fromarray((np.clip(np.stack(c, -1), 0, 1) * 255 + .5).astype(np.uint8)).save(S + n + ".png")
def multiplica(M, m, cor, f=1.): return M * (1 + (np.array(cor, np.float32) - 1) * (m * f)[..., None])
# ---------------- rosto
R = "T_region_face_"; labio = np.clip(le(R + "E.1001", "R") + le("T_SkinAccentRegions_002", "R"), 0, 1); boche, queixo, orelha = (le("T_SkinAccentRegions_001", c) for c in "RGB"); nariz = le("T_SkinAccentRegions_002", "B"); palp = le(R + "E.1001", "B"); couro = le(R + "A.1001", "R"); sob = le(R + "G.1001", "G")
M = np.ones((N, N, 3), np.float32); r1, r2, r3 = ruido(N, (7, 15, 31), 1), ruido(N, (128, 256, 512), 2), ruido(N, (700, 1400), 3)
M *= 1 + .030 * r1[..., None] + .022 * r2[..., None] + .020 * r3[..., None]; M[..., 0] *= 1 + .012 * r2; M[..., 2] *= 1 - .02 * r1
M = multiplica(M, boche, (1.09, .84, .82), .8); M = multiplica(M, bor(nariz, 10), (1.07, .84, .82), .8); M = multiplica(M, orelha, (1.08, .82, .80), .8); M = multiplica(M, queixo, (1.02, .92, .91), .6); M = multiplica(M, bor(palp, 8), (.86, .76, .78), .55); M = multiplica(M, bor(labio, 3), (.86, .56, .56), .95)
som = le("T_shadows", "R"); M = multiplica(M, bor(som, 3), (.35, .22, .2), .9)
im = Image.new("L", (N, N)); d = ImageDraw.Draw(im); rd = random.Random(5); ys, xs = np.nonzero(sob > .35); cx = N / 2
for _ in range(1700):                                                  # fios: na raiz sobem, na ponta deitam para fora
    k = rd.randrange(len(xs)); x, y = xs[k], ys[k]; s = 1 if x > cx else -1; t = np.clip((abs(x - cx) - 90) / 260, 0, 1); a = np.radians(68 * (1 - t) - 14 * t + rd.gauss(0, 9)); l = rd.uniform(16, 32) * (1 - .35 * t); d.line((x, y, x + s * np.cos(a) * l, y - np.sin(a) * l), fill=rd.randint(90, 235), width=rd.choice((1, 2, 2)))
afina = np.clip((np.abs(np.arange(N) - cx) - 95) / 90, .25, 1)[None, :] ** .8
F = np.asarray(im.filter(ImageFilter.GaussianBlur(.7)), np.float32) / 255 * np.clip(bor(sob, 9) * 1.7 - .35, 0, 1) * afina + .16 * bor(sob, 14) * afina
def pontos(dens, sem, comp):
    r = np.random.default_rng(sem); a = np.zeros((N, N), np.float32); a[r.random((N, N)) < dens] = 1; return np.clip(np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(comp)), np.float32) / 255 * 3.2 * comp ** 2, 0, 1)
# barba: maxilar, queixo e bigode, sem invadir labios nem macas do rosto
g = Image.new("L", (N, N)); q = ImageDraw.Draw(g); u = lambda *p: [(x * N, y * N) for x, y in p]
q.polygon(u((.165, .50), (.21, .53), (.27, .60), (.36, .655), (.40, .60), (.42, .555), (.46, .53), (.5, .535), (.54, .53), (.58, .555), (.60, .60), (.64, .655), (.73, .60), (.79, .53), (.835, .50), (.80, .66), (.70, .77), (.60, .82), (.5, .835), (.40, .82), (.30, .77), (.20, .66)), fill=255); barba = bor(np.asarray(g, np.float32) / 255, 16) * (1 - np.clip(bor(labio, 5) * 1.6, 0, 1))
couro = bor(couro, 12); rasp = couro * (.52 + .48 * pontos(.10, 8, 1.1)); bar = barba * (.45 + .55 * pontos(.06, 9, 1.)); rug = .50 - .10 * bor(nariz, 20) - .06 * boche + .04 * r2 * .3 - .13 * labio + .05 * queixo
grava("T_Rosto_M", *(M[..., i] * .5 for i in range(3))); Image.merge("RGBA", [Image.fromarray((np.clip(k, 0, 1) * 255).astype(np.uint8)) for k in (F, rasp, bar, rug)]).save(S + "T_Rosto_X.png")
# ---------------- corpo
C = np.ones((N, N, 3), np.float32); C *= 1 + .035 * r1[..., None] + .02 * r2[..., None] + .02 * r3[..., None]; unha = np.clip(le("T_region_body_C.1002", "G") + le("T_region_body_D.1002", "G"), 0, 1); palma = np.clip(bor(le("T_region_body_D.1002", "R"), 6), 0, 1)
C = multiplica(C, palma, (1.08, .92, .90), .5); C = multiplica(C, bor(unha, 1.5), (1.22, 1.02, 1.0), 1.); vei = np.clip(np.abs(ruido(N, (24, 40), 6)) * -6 + 1, 0, 1); C = multiplica(C, vei, (.93, .97, 1.0), .35); grava("T_Corpo_M", *(C[..., i] * .5 for i in range(3)))
# ---------------- olho: iris aplicada sobre a esclera; o raio e o do globo do MetaHuman
T = 1024; es = np.asarray(Image.open(E + "T_EyeSclera_D.png").convert("RGB").resize((T, T)), np.float32) / 255; ir = np.asarray(Image.open(E + "T_Iris001_01_D.png").convert("RGB").resize((T, T)), np.float32) / 255; y, x = np.mgrid[0:T, 0:T] / (T - 1.) - .5; rr = np.hypot(x, y); RI = .152
ix = np.clip(((x / RI * .46 + .5) * (T - 1)).astype(int), 0, T - 1); iy = np.clip(((y / RI * .46 + .5) * (T - 1)).astype(int), 0, T - 1); I = ir[iy, ix]; m = 1 / (1 + np.exp((rr - RI) / .0035)); lim = np.exp(-((rr - RI * .97) / .012) ** 2); esc = es * np.array((.98, .99, 1.02)); esc = esc * .55 + .45 * esc.mean(-1, keepdims=True) * np.array((1.06, 1.02, 1.0)); pup = 1 / (1 + np.exp((rr - RI * .30) / .003))
I = I * 1.25 * (1 - .75 * lim[..., None]) * (1 - pup[..., None]); O = esc * (1 - m[..., None]) * (1 - .35 * lim[..., None]) + I * m[..., None]; Image.merge("RGBA", [Image.fromarray((np.clip(k, 0, 1) * 255).astype(np.uint8)) for k in (*(O[..., i] for i in range(3)), m)]).save(S + "T_Olho.png")
Image.open(E + "T_Eyelashes_L_SlightCurl_Coverage.png").convert("L").resize((1024, 1024)).save(S + "T_Cilios.png")
print("ok", os.listdir(S))
