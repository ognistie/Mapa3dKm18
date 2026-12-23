"""Texturas PBR tileaveis do KM 18 (autoria procedural do projeto).
blender -b --factory-startup --python scripts/unreal/texturas.py
Saidas: art/unreal/texturas/T_<nome>_{C,N,R}.png  (cor sRGB, normal DirectX, AO/rugosidade/metal)"""
import numpy as np, OpenImageIO as oiio, os
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../art/unreal/texturas")
os.makedirs(OUT, exist_ok=True)
N = 1024
Y, X = np.mgrid[0:N, 0:N] / N            # Y cresce para baixo na imagem
R = np.random.default_rng(18)

def noise(f0, f1, slope=1.0, sx=1, sy=1):
    """Ruido tileavel em banda [f0,f1] ciclos por textura, normalizado para ~N(0,1)."""
    f = np.fft.fft2(R.standard_normal((N, N)))
    k = np.fft.fftfreq(N) * N
    r = np.hypot(k[None, :] * sx, k[:, None] * sy)
    r[0, 0] = 1
    m = np.where((r >= f0) & (r <= f1), r ** -slope, 0)
    a = np.fft.ifft2(f * m).real
    return (a - a.mean()) / (a.std() + 1e-9)
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def cells(n, jit=1.0):
    """Worley tileavel: distancia F1, F2 e id."""
    g = R.random((n, n, 2)); gx, gy = X * n, Y * n; ix, iy = gx.astype(int), gy.astype(int)
    f1 = np.full((N, N), 9.); f2 = f1.copy(); idd = np.zeros((N, N)); ids = R.random((n, n))
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            cx, cy = (ix + dx) % n, (iy + dy) % n
            px = ix + dx + .5 + (g[cy, cx, 0] - .5) * jit; py = iy + dy + .5 + (g[cy, cx, 1] - .5) * jit
            d = np.hypot(gx - px, gy - py); near = d < f1
            f2 = np.where(near, f1, np.minimum(f2, d)); idd = np.where(near, ids[cy, cx], idd); f1 = np.minimum(f1, d)
    return f1, f2, idd
def rgb(*c): return np.array(c, float)[None, None, :]
def mix(a, b, t): return a * (1 - t[..., None]) + b * t[..., None]
def grid(nx, ny, bond=False, gap=.04):
    """Juntas retangulares. Retorna mascara de peca (1) e id aleatorio."""
    row = np.floor(Y * ny).astype(int)
    u = X * nx + (.5 * (row % 2) if bond else 0); col = np.floor(u).astype(int) % nx
    fu, fv = u % 1, (Y * ny) % 1
    asp = nx / ny
    e = np.minimum(np.minimum(fu, 1 - fu) / asp, np.minimum(fv, 1 - fv))
    return ss(gap * .5, gap * 1.3, e), R.random((ny, nx))[row, col], fu, fv
def save(name, col, h, rough, metal=0., ao=None, tile=2.0, depth=.004):
    """depth = metros por unidade de altura; tile = lado da textura em metros."""
    px = tile / N; s = depth / (2 * px)
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * s; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * s
    n = np.stack([-dx, -dy, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    if ao is None:
        blur = np.fft.ifft2(np.fft.fft2(h) * np.exp(-(np.hypot(*np.meshgrid(np.fft.fftfreq(N), np.fft.fftfreq(N))) * 40) ** 2)).real
        ao = np.clip(1 - np.clip(blur - h, 0, None) * .5, .35, 1)
    orm = np.stack([np.broadcast_to(ao, h.shape), np.broadcast_to(np.clip(rough, .04, 1), h.shape), np.full_like(h, metal) if np.isscalar(metal) else metal], -1)
    for suf, a in (("C", np.clip(col, 0, 1)), ("N", n * .5 + .5), ("R", orm)):
        o = oiio.ImageOutput.create("x.png"); p = os.path.join(OUT, f"T_{name}_{suf}.png")
        o.open(p, oiio.ImageSpec(N, N, 3, "uint8")); o.write_image(np.ascontiguousarray(np.clip(a * 255 + .5, 0, 255).astype(np.uint8))); o.close()
    print("tex", name)

fine, mid, big = noise(120, 480, .3), noise(18, 120, .8), noise(2, 14, 1.0)
stain = ss(.5, 2.4, .35 * noise(2, 40, 1.3) + noise(3, 90, 1, sx=.55, sy=5))       # escorridos verticais
crk = noise(3, 60, 1.35); crack = 1 - ss(.0, .035, np.abs(crk)); crack *= ss(.3, 1.3, noise(2, 7, 1))

# Pintura latex sobre reboco: quase branca, recebe a cor do vertice
h = fine * .25 + mid * .35 - crack * 1.6
peel = ss(2.75, 2.95, noise(3, 90, 1.25))
c = rgb(.86, .86, .85) * (1 + (.010 * mid + .012 * big)[..., None]); c = mix(c, rgb(.66, .64, .60), stain * .12); c = mix(c, rgb(.52, .50, .47), np.maximum(peel * .7, crack * .25))
save("Pintura", c, h - peel * .9, .72 + .06 * mid - .05 * peel + .1 * stain, tile=3, depth=.0016)
# Reboco sem pintura
h = fine * .6 + mid * .7 + big * .3 - crack * 1.5
c = rgb(.56, .54, .51) * (1 + (.035 * mid + .035 * big + .04 * fine)[..., None]); c = mix(c, rgb(.38, .36, .34), stain * .18)
save("Reboco", c, h, .9 + .03 * mid, tile=2, depth=.0022)
# Concreto com nata, bolhas e marcas de forma
bub = 1 - ss(.05, .16, cells(46)[0]); h = fine * .2 + mid * .35 - bub * 1.2 - crack
c = rgb(.56, .55, .52) * (1 + (.025 * mid + .035 * big)[..., None]); c = mix(c, rgb(.36, .35, .33), stain * .16)
save("Concreto", c, h, .84 + .05 * mid, tile=3, depth=.0016)
# Bloco ceramico aparente (30 x 20 cm)
m, idd, fu, fv = grid(4, 6, True, .07); groove = np.sin(fv * 2 * np.pi * 7) * .12 * m
h = m * 1.6 + groove + fine * .15 + mid * .2 * (1 - m)
c = mix(rgb(.55, .52, .47) * (1 + .1 * mid[..., None]), rgb(.70, .45, .34) * (.80 + .38 * idd + .05 * mid)[..., None], m); c = mix(c, rgb(.42, .33, .27), stain * .12)
save("Tijolo", c, h, .88 + .03 * mid, tile=1.2, depth=.006)
# Telha ceramica: 8 canais x 4 fiadas em 1,6 m
u = X * 8; v = Y * 4; iu = np.floor(u).astype(int) % 8; iv = np.floor(v).astype(int) % 4; tid = R.random((4, 8))[iv, iu]
prof = np.abs(np.sin(u * np.pi)) ** .8; step = (v % 1); lip = ss(.93, 1, step)
h = prof * 5 + step * 1.8 - lip * 2.2 + fine * .1
c = rgb(.66, .42, .31) * (.82 + .26 * tid + .05 * mid)[..., None]; c = mix(c, rgb(.20, .17, .14), np.clip(ss(.45, .0, prof) * .6 + stain * .18 + lip * .4, 0, .85))
save("Telha", c, h, .82 + .06 * mid, tile=1.6, depth=.012, ao=np.clip(.45 + .55 * prof, 0, 1) * (1 - .4 * lip))
# Fibrocimento / metalica ondulada: 10 ondas em 1,8 m
w = .5 + .5 * np.sin(X * 20 * np.pi)
c = rgb(.60, .60, .58) * (.86 + .14 * w + .03 * mid + .03 * big)[..., None]; c = mix(c, rgb(.21, .20, .18), np.clip(stain * .25 + (1 - w) * .22, 0, .9))
save("Fibro", c, w * 5 + fine * .12, .86, tile=1.8, depth=.010)
# Asfalto usinado: agregado, desgaste nas trilhas e fissuras
f1, f2, i1 = cells(170); stone = ss(.62, .25, f1); f1b, _, i2 = cells(300); s2 = ss(.6, .3, f1b)
ck = noise(2, 70, 1.3); ac = (1 - ss(0, .02, np.abs(ck))) * ss(.5, 1.4, noise(2, 6, 1))
h = stone * (.5 + i1) + s2 * .5 + mid * .15 - ac * 2.5
c = rgb(.31, .31, .315) * (.75 + .55 * i1 * stone + .35 * i2 * s2 + .035 * big + .03 * mid)[..., None]; c = mix(c, rgb(.13, .13, .13), ac * .8)
save("Asfalto", c, h, .86 - .08 * stone * i1 + .03 * big, tile=3, depth=.0022)
# Calcada cimentada com juntas a cada 1 m
m, idd, *_ = grid(2, 2, False, .012)
h = m * 2.0 + fine * .25 + mid * .35 - crack * 2
c = rgb(.50, .49, .46) * (.93 + .10 * idd + .025 * mid + .03 * big)[..., None]; c = mix(c, rgb(.20, .19, .17), np.clip((1 - m) * .8 + stain * .12 + crack * .45, 0, .9))
gum = 1 - ss(.10, .15, cells(24)[0]); c = mix(c, rgb(.16, .15, .15), gum * .16 * (R.random() + .3))
save("Calcada", c, h, .86 + .04 * mid, tile=2, depth=.003)
# Ladrilho 20 cm, desenho geometrico preto e branco comum em calcadas paulistas
m, idd, fu, fv = grid(6, 6, False, .03); q = (np.floor(X * 6) + np.floor(Y * 6)).astype(int) % 3
pat = np.where(q == 0, 1., np.where(q == 1, (fu > fv) * 1., 0.)); c = mix(rgb(.27, .27, .27), rgb(.66, .65, .62), pat) * (.84 + .24 * idd + .06 * mid)[..., None]
c = mix(c, rgb(.25, .24, .22), np.clip((1 - m) * .6 + stain * .15, 0, .9)); save("Ladrilho", c, m * 1.4 + fine * .15 + mid * .15, .78 + .06 * mid, tile=1.2, depth=.0025)
# Pastilha e azulejo de fachada: claros, tingidos pelo vertice
for nm, n, t in (("Pastilha", 32, .8), ("Azulejo", 8, 1.2)):
    m, idd, *_ = grid(n, n, False, .09 if n > 9 else .03)
    c = mix(rgb(.60, .58, .54), rgb(.88, .88, .87) * (.88 + .16 * idd)[..., None], m); c = mix(c, rgb(.5, .48, .45), stain * .08)
    save(nm, c, m * 1.0 + idd * .15, np.where(m > .5, .22 + .12 * stain, .85), tile=t, depth=.0014)
# Porcelanato de piso 60 cm e forro modular mineral
m, idd, *_ = grid(2, 2, False, .006); vein = np.abs(noise(1, 9, 1.4)); c = rgb(.80, .79, .77) * (.985 + .02 * idd + .012 * big - .035 * ss(.10, 0, vein))[..., None]; c = mix(rgb(.55, .54, .52), c, m)
save("Porcelanato", c, m * 1.0, np.where(m > .5, .16 + .03 * ss(-1, 1, mid), .8), tile=1.2, depth=.0008)
m, idd, *_ = grid(2, 2, False, .02); furo = 1 - ss(.10, .2, cells(120)[0]); c = mix(rgb(.70, .70, .70), rgb(.88, .88, .87) * (1 - .10 * furo)[..., None], m); save("Forro", c, m * 1.5 - furo * .3, .92, tile=1.2, depth=.003)
# Madeira
g = noise(6, 300, .7, sx=1, sy=14); ring = np.sin((X * 14 + .35 * noise(1, 6, 1, sx=1, sy=3)) * 2 * np.pi)
c = rgb(.47, .33, .22) * (1 + .08 * g + .07 * ring)[..., None]; save("Madeira", c, g * .4, .55 + .07 * g, tile=1.2, depth=.0010)
# Metal pintado (tingivel) e galvanizado
rust = ss(2.3, 3.1, noise(4, 120, 1.1)); c = mix(rgb(.86, .86, .86) * (1 + .02 * mid)[..., None], rgb(.30, .14, .06), rust * .8)
save("MetalPintado", c, noise(20, 200, .8) * .15 - rust * .5, .42 + .05 * mid + .35 * rust, tile=2, depth=.0008)
sp = cells(26)[2]; c = rgb(.55, .56, .57) * (.93 + .10 * sp + .02 * mid)[..., None]; c = mix(c, rgb(.30, .18, .11), rust * .5)
save("Galvanizado", c, fine * .1, .40 + .16 * sp + .3 * rust, metal=np.clip(.95 - rust, 0, 1), tile=1, depth=.0004)
# Solo: terra com pedriscos e grama rasteira
f1, _, i1 = cells(70); peb = ss(.45, .2, f1) * (i1 > .62); c = rgb(.44, .34, .26) * (1 + .07 * mid + .06 * big)[..., None]; c = mix(c, rgb(.46, .42, .37), peb * .7)
save("Terra", c, mid + fine * .4 + peb * 2, .95, tile=3, depth=.005)
bl = noise(60, 420, .4, sx=1, sy=.35) + noise(60, 420, .4, sx=.35, sy=1); dry = ss(.2, 1.8, noise(2, 20, 1))
c = rgb(.30, .35, .17) * (1 + .28 * bl + .12 * mid)[..., None]; c = mix(c, rgb(.46, .42, .27), dry * .6); save("Grama", c, bl * 1.2 + mid, .93, tile=2, depth=.006)
# Casca de arvore
g = noise(5, 200, .9, sx=1, sy=4); c = rgb(.42, .37, .31) * (1 + .15 * g + .04 * big)[..., None]; save("Casca", c, g * 1.5, .93, tile=1, depth=.006)
# Ruido de variacao macro (R grande, G medio, B escorrido)
o = oiio.ImageOutput.create("x.png"); o.open(os.path.join(OUT, "T_Macro_M.png"), oiio.ImageSpec(N, N, 3, "uint8"))
a = np.stack([ss(-2, 2, big), ss(-2.2, 2.2, mid), stain], -1); o.write_image(np.ascontiguousarray((a * 255).astype(np.uint8))); o.close(); print("fim")
