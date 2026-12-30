"""Superficies escaneadas do Poly Haven (CC0) no formato do projeto: T_<nome>_{C,N,R}.jpg, 2048 px, com a cor media das texturas anteriores.
Uso: python scripts/unreal/texturas_escaneadas.py (numpy, opencv). Entrada em .cache/texturas-ph: asphalt_02, concrete_floor_worn_001, concrete_wall_008, white_rough_plaster, red_brick_03 e clay_roof_tiles_02, em 2K (Diffuse, nor_dx, Rough)."""
import os, numpy as np, cv2
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../.."); IN, OUT = R + "/.cache/texturas-ph/", R + "/art/unreal/texturas/"; N = 2048
le = lambda a, m: cv2.imread(f"{IN}{a}_{m}.jpg").astype(np.float32) / 255; borra = lambda x, s: cv2.GaussianBlur(np.pad(x, [(256, 256), (256, 256)] + [(0, 0)] * (x.ndim - 2), mode="wrap"), (0, 0), s)[256:-256, 256:-256]
cinza = lambda c: c @ np.array([.114, .587, .299], np.float32); mistura = lambda a, b, t: a * (1 - t[..., None]) + b * t[..., None]; rgb = lambda r, g, b: np.array([b, g, r], np.float32)
def tom(c, alvo, sat=1.):
    g = cinza(c)[..., None]; c = g + (c - g) * sat; return c * (np.array(alvo[::-1], np.float32) / c.reshape(-1, 3).mean(0))
def grava(nome, c, n, rug, ao=1.):
    n = n * 2 - 1; n /= np.linalg.norm(n, axis=-1, keepdims=True); r = np.stack([np.zeros((N, N), np.float32), np.broadcast_to(np.clip(rug, .04, 1), (N, N)), np.broadcast_to(ao, (N, N))], -1)      # BGR: metal, rugosidade, oclusao
    for s, a, q in (("C", c, 90), ("N", n * .5 + .5, 92), ("R", r, 88)): cv2.imwrite(f"{OUT}T_{nome}_{s}.jpg", np.clip(a * 255 + .5, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, q, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, 0x111111])
    print(nome, (c.reshape(-1, 3).mean(0)[::-1]).round(2), [os.path.getsize(f"{OUT}T_{nome}_{s}.jpg") // 1024 for s in "CNR"])
as_, an, ar = le("asphalt_02", "Diffuse"), le("asphalt_02", "nor_dx"), le("asphalt_02", "Rough")[..., 1]; g = cinza(as_); viz = borra(g, 30); fenda = np.clip((viz * .70 - borra(g, 2)) / (viz * .16), 0, 1); fenda = np.clip(borra(cv2.dilate(fenda, np.ones((13, 13))), 5) * 1.3, 0, 1); viz = borra(g * (1 - fenda), 30) / borra(1 - fenda, 30)
grava("Asfalto", tom(mistura(as_, borra(as_ * (1 - fenda[..., None]), 30) / borra(1 - fenda, 30)[..., None] * np.roll((g / viz).clip(.7, 1.3), 512, 1)[..., None], fenda * .86), (.29, .29, .295), .6), mistura(an, np.broadcast_to(np.float32([1, .5, .5]), an.shape), fenda * .7), ar * .35 + .56)      # fissura longa so de leve: ela se repete a cada 4,5 m
c, n, r = (le("concrete_wall_008", m) for m in ("Diffuse", "nor_dx", "Rough")); grava("Concreto", tom(c, (.55, .54, .52), .12), n, r[..., 1] * .4 + .52)
f, fn, fr = (le("concrete_floor_worn_001", m) for m in ("Diffuse", "nor_dx", "Rough")); grao = 1 + ((g / viz).clip(.7, 1.3) - 1) * (1 - fenda); c = f * (1 + .30 * (grao - 1))[..., None]; m = borra(cinza(le("white_rough_plaster", "Diffuse")), 26); m = (m - m.mean()) / m.std()
grava("Reboco", tom(c * (1 + .03 * m)[..., None], (.55, .53, .50), .5), fn * .55 + an * .45, .90 + .03 * m)
y, x = np.mgrid[0:N, 0:N] / N * 2 % 1; e = np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y)); junta = np.clip(1 - (e - .004) / .006, 0, 1).astype(np.float32); idd = np.float32([[0, .06], [-.04, .02]])[(np.mgrid[0:N, 0:N][0] * 2 // N), (np.mgrid[0:N, 0:N][1] * 2 // N)]
nj = np.stack([np.ones((N, N), np.float32), .5 + .5 * np.gradient(borra(junta, 1.6), axis=0) * 6, .5 + .5 * np.gradient(borra(junta, 1.6), axis=1) * 6], -1).clip(0, 1); c = f * (1 + .5 * (grao - 1) + idd + .025 * m)[..., None]
grava("Calcada", mistura(tom(c, (.50, .49, .46), .4), rgb(.20, .19, .17), junta * .8), mistura(fn * .4 + an * .6, nj, np.clip(borra(junta, 2) * 1.6, 0, 1)), .86 + .03 * m, 1 - .4 * junta)
c, n, r = (le("clay_roof_tiles_02", k) for k in ("Diffuse", "nor_dx", "Rough")); gt = cinza(c); grava("Telha", tom(c, (.55, .34, .24), .72), n, r[..., 1] * .4 + .5, np.clip(.35 + gt / borra(gt, 24) * .6, .3, 1))
c, n, r = (le("red_brick_03", k) for k in ("Diffuse", "nor_dx", "Rough")); grava("Tijolinho", tom(c, (.46, .28, .21), 1.15), n, r[..., 1] * .4 + .5)
c, r = le("white_rough_plaster", "Diffuse"), le("white_rough_plaster", "Rough")[..., 1]; g = cinza(c); casca = np.clip((.60 - borra(g, 1.5)) / .12, 0, 1); cv2.imwrite(OUT + "T_Desgaste_M.jpg", (np.stack([r, np.clip(g / g[casca > .5].mean() * .5, 0, 1), casca], -1) * 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 90])      # R tinta caida, G tom do reboco exposto, B rugosidade
print("desgaste", round(float(casca.mean()), 3))
