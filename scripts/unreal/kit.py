"""Kit modular do KM 18. blender -b --factory-startup --python scripts/unreal/kit.py
Convencao: metros, Z cima, frente em -Y. Esquadrias: origem na base central do vao, no plano externo da parede.
Saidas: art/unreal/KM18_Kit.blend e art/unreal/glb/kit.glb"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from malha import Malha, exporta, material
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../art/unreal"); os.makedirs(ROOT + "/glb", exist_ok=True)
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
KIT = {}
BR, PT, CZ, GR = (.92, .92, .90), (.05, .05, .055), (.42, .43, .44), (.18, .19, .20)
def kit(nome):
    def d(fn): m = Malha(); fn(m); KIT[nome] = m; return fn
    return d
def vidro(m, x0, z0, x1, z1, y): m.face([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], "Vidro", uv=[(x0, z0), (x1, z0), (x1, z1), (x0, z1)])
def quadro(m, x0, z0, x1, z1, y, t=.045, d=.05, mat="Aluminio", c=BR):
    m.box(x0, y, z0, x0 + t, y + d, z1, mat, c, .004); m.box(x1 - t, y, z0, x1, y + d, z1, mat, c, .004)
    m.box(x0 + t, y, z0, x1 - t, y + d, z0 + t, mat, c, .004); m.box(x0 + t, y, z1 - t, x1 - t, y + d, z1, mat, c, .004)
def peitoril(m, w, mat="Concreto", c=(1, 1, 1)): m.box(-w / 2 - .06, -.05, -.05, w / 2 + .06, .16, 0, mat, c, .008)
def correr(m, w, h, c=BR, folhas=2, y=.07):
    quadro(m, -w / 2, 0, w / 2, h, y, .04, .07, c=c)
    f = w / folhas
    for i in range(folhas):
        a = -w / 2 + i * f; yy = y + (.012 if i % 2 else .04); quadro(m, a + (.03 if i == 0 else -.01), .035, a + f - (.03 if i == folhas - 1 else -.01), h - .035, yy, .045, .022, c=c)
        vidro(m, a + .03, .06, a + f - .03, h - .06, yy + .012)
def grade(m, w, h, y=-.03, passo=.12, c=GR, arco=False):
    for z in (.04, h * .5, h - .04): m.box(-w / 2 - .03, y - .006, z - .01, w / 2 + .03, y + .006, z + .01, "MetalPintado", c)
    n = max(2, round(w / passo))
    for i in range(n + 1): x = -w / 2 + w * i / n; m.tube([(x, y, .02), (x, y, h - .02)], .006, "MetalPintado", c, 5, False)
    if arco:
        for i in range(0, n, 2):
            x = -w / 2 + w * (i + 1) / n; m.tube([(x + .05 * math.cos(t * math.pi / 4), y, h * .5 + .05 * math.sin(t * math.pi / 4)) for t in range(9)], .004, "MetalPintado", c, 4, False)
for w, h in ((1.5, 1.2), (2.0, 1.2), (1.2, 1.2)):
    n = f"{int(w * 100)}x{int(h * 100)}"
    m = Malha(); correr(m, w, h, BR, 4 if w > 1.8 else 2); peitoril(m, w); KIT["SM_Janela_Alum_" + n] = m
    m = Malha(); correr(m, w, h, PT, 4 if w > 1.8 else 2); peitoril(m, w, "Granito"); KIT["SM_Janela_Preta_" + n] = m
    m = Malha(); correr(m, w, h, BR); peitoril(m, w); grade(m, w, h, arco=True); KIT["SM_Janela_Grade_" + n] = m
    m = Malha(); quadro(m, -w / 2, 0, w / 2, h, .05, .05, .09, "MetalPintado", BR)       # veneziana de ferro
    k = 3 if w > 1.3 else 2
    for i in range(k):
        a = -w / 2 + .05 + (w - .1) * i / k; b = a + (w - .1) / k
        if i == 1: quadro(m, a, .05, b, h - .05, .08, .035, .025, "MetalPintado", BR); vidro(m, a + .03, .08, b - .03, h - .08, .095); continue
        quadro(m, a, .05, b, h - .05, .062, .035, .025, "MetalPintado", BR); z = .1
        while z < h - .1: m.face([(a + .035, .064, z), (b - .035, .064, z), (b - .035, .088, z + .032), (a + .035, .088, z + .032)], "MetalPintado", BR); m.face([(a + .035, .088, z + .032), (b - .035, .088, z + .032), (b - .035, .064, z + .038), (a + .035, .064, z + .038)], "MetalPintado", BR); z += .038
    peitoril(m, w); KIT["SM_Janela_Veneziana_" + n] = m
@kit("SM_Basculante_60x60")
def _(m):
    quadro(m, -.3, 0, .3, .6, .06, .035, .05)
    for i in range(3):
        z = .045 + i * .17; m.face([(-.26, .045, z), (.26, .045, z), (.26, .085, z + .165), (-.26, .085, z + .165)], "Vidro", uv=[(0, z), (.5, z), (.5, z + .16), (0, z + .16)]); m.box(-.265, .04, z - .008, .265, .055, z + .008, "Aluminio", BR)
    peitoril(m, .6)
@kit("SM_PortaBalcao_160x215")
def _(m): correr(m, 1.6, 2.15, BR); m.box(-.82, -.02, -.03, .82, .16, 0, "Granito", b=.005)
def maca(m, x, z, y): m.tube([(x, y, z), (x, y - .05, z)], .012, "Galvanizado", n=8); m.tube([(x, y - .05, z), (x + .11, y - .05, z)], .009, "Galvanizado", n=8)
@kit("SM_Porta_Madeira_90x215")
def _(m):
    quadro(m, -.45, -.04, .45, 2.15, .02, .06, .14, "Madeira", (.8, .7, .6)); m.box(-.39, .07, .01, .39, .105, 2.09, "Madeira", b=.004)
    for z0, z1 in ((.15, .75), (.88, 1.95)):
        for x in (-.32, .04): m.box(x, .055, z0, x + .28, .075, z1, "Madeira", (.85, .85, .85), .012)
    maca(m, .32, 1.02, .07); m.box(-.5, -.12, -.06, .5, .16, 0, "Granito", b=.006)
@kit("SM_Porta_Ferro_90x215")
def _(m):
    quadro(m, -.45, 0, .45, 2.15, .04, .05, .08, "MetalPintado", BR); m.box(-.4, .07, .02, .4, .1, 1.0, "MetalPintado", BR, .004)
    for i in range(5): m.box(-.34, .058, .12 + i * .17, .34, .072, .23 + i * .17, "MetalPintado", BR, .012)
    vidro(m, -.38, 1.03, .38, 2.08, .085)
    for i in range(7): x = -.36 + i * .12; m.box(x - .006, .06, 1.03, x + .006, .075, 2.08, "MetalPintado", BR)
    m.box(-.4, .06, 1.0, .4, .1, 1.05, "MetalPintado", BR); maca(m, .32, 1.02, .06)
def rolo(m, w, h, c=(1, 1, 1), aberto=0., mat="MetalPintado"):
    z = h * aberto; m.box(-w / 2, .0, 0, -w / 2 + .07, .09, h, "Galvanizado"); m.box(w / 2 - .07, .0, 0, w / 2, .09, h, "Galvanizado")
    passo = .085; k = z
    while k < h - .005:                                                 # perfil meia-cana real
        t = min(passo, h - k); P = [(.045, 0), (.028, .15), (.018, .35), (.018, .6), (.03, .85), (.045, 1)]
        for (y0, a), (y1, b) in zip(P, P[1:]): m.face([(-w / 2 + .05, y0, k + a * t), (w / 2 - .05, y0, k + a * t), (w / 2 - .05, y1, k + b * t), (-w / 2 + .05, y1, k + b * t)], mat, c)
        k += passo
    m.box(-w / 2 + .05, .005, z, w / 2 - .05, .06, z + .09, mat, tuple(x * .8 for x in c), .006)
    for x in (-w / 4, w / 4): m.box(x - .06, -.012, z + .02, x + .06, .01, z + .07, "Galvanizado", b=.006)
    m.box(-w / 2 - .04, -.10, h - .02, w / 2 + .04, .1, h + .3, mat, c, .015)
@kit("SM_PortaRolo_300x280")
def _(m): rolo(m, 3.0, 2.8)
@kit("SM_PortaRolo_240x280")
def _(m): rolo(m, 2.4, 2.8)
@kit("SM_PortaRolo_Meia_300x280")
def _(m): rolo(m, 3.0, 2.8, aberto=.72); vidro(m, -1.45, 0, 1.45, 2.05, .7); m.box(-1.5, .05, -.02, 1.5, .72, .0, "Azulejo", (.8, .8, .8))
def vitrine(m, w, h, porta=True, c=PT):
    quadro(m, -w / 2, 0, w / 2, h, .05, .06, .10, c=c); m.box(-w / 2 + .06, .06, 2.15, w / 2 - .06, .14, 2.21, "Aluminio", c)
    d = (w - 1.0) / 2 if porta else 0
    vidro(m, -w / 2 + .05, 2.2, w / 2 - .05, h - .05, .1)
    if porta:
        x0 = w / 2 - 1.06; vidro(m, -w / 2 + .05, .28, x0, 2.16, .1); m.box(-w / 2 + .06, .02, 0, x0, .15, .28, "Granito", b=.008); m.box(x0 - .03, .06, 0, x0 + .03, .14, 2.16, "Aluminio", c)
        quadro(m, x0 + .04, .02, w / 2 - .07, 2.14, .085, .07, .04, c=c); vidro(m, x0 + .1, .1, w / 2 - .12, 2.08, .11); m.tube([(x0 + .16, .02, .85), (x0 + .16, .02, 1.45)], .014, "Galvanizado"); [m.tube([(x0 + .16, .02, z), (x0 + .16, .09, z)], .008, "Galvanizado", n=6) for z in (.9, 1.4)]
        n = max(1, round((x0 + w / 2) / 1.4))
    else: vidro(m, -w / 2 + .05, .28, w / 2 - .05, 2.16, .1); m.box(-w / 2 + .06, .02, 0, w / 2 - .06, .15, .28, "Granito", b=.008); n = max(1, round(w / 1.4)); x0 = w / 2
    for i in range(1, n): x = -w / 2 + (x0 + w / 2) * i / n; m.box(x - .025, .06, .28, x + .025, .14, 2.16, "Aluminio", c)
@kit("SM_Vitrine_Porta_300x280")
def _(m): vitrine(m, 3.0, 2.8)
@kit("SM_Vitrine_300x280")
def _(m): vitrine(m, 3.0, 2.8, False)
@kit("SM_Vitrine_240x280")
def _(m): vitrine(m, 2.4, 2.8, False)
@kit("SM_Vitrine_Branca_300x280")
def _(m): vitrine(m, 3.0, 2.8, True, BR)
# Portoes de garagem e social: origem na base central, plano externo do muro
def portao(m, w, h, tipo, y=.03):
    quadro(m, -w / 2, .03, w / 2, h, y, .05, .05, "MetalPintado")
    if tipo == "lambril":
        n = round((w - .1) / .1)
        for i in range(n):
            a = -w / 2 + .05 + (w - .1) * i / n; b = a + (w - .1) / n; m.face([(a, y + .02, .08), (a + .012, y + .008, .08), (a + .012, y + .008, h - .05), (a, y + .02, h - .05)], "MetalPintado"); m.face([(a + .012, y + .008, .08), (b - .012, y + .008, .08), (b - .012, y + .008, h - .05), (a + .012, y + .008, h - .05)], "MetalPintado"); m.face([(b - .012, y + .008, .08), (b, y + .02, .08), (b, y + .02, h - .05), (b - .012, y + .008, h - .05)], "MetalPintado")
    elif tipo == "ripado":
        z = .1
        while z < h - .1: m.box(-w / 2 + .05, y + .005, z, w / 2 - .05, y + .03, z + .07, "Madeira" if w > 2 else "MetalPintado", b=.004); z += .095
    elif tipo == "grade":
        m.box(-w / 2 + .05, y + .01, .08, w / 2 - .05, y + .03, .75, "MetalPintado"); m.box(-w / 2 + .05, y, .75, w / 2 - .05, y + .05, .8, "MetalPintado"); n = round((w - .1) / .11)
        for i in range(1, n): x = -w / 2 + .05 + (w - .1) * i / n; m.tube([(x, y + .025, .8), (x, y + .025, h + .02)], .009, "MetalPintado", n=6); m.lathe([(.014, 0), (.02, .02), (0, .09)], "MetalPintado", n=6, at=(x, y + .025, h))
    if w > 2: m.box(-.03, y - .01, .03, .03, y + .06, h, "MetalPintado", b=.004); m.box(.05, y - .025, 1.0, .09, y + .01, 1.25, "Galvanizado", b=.005)
    else: m.box(w / 2 - .14, y - .03, 1.0, w / 2 - .06, y + .01, 1.14, "Galvanizado", b=.008)
for t in ("lambril", "ripado", "grade"):
    for w, n in ((3.0, "300"), (.95, "095")): m = Malha(); portao(m, w, 2.35, t); KIT[f"SM_Portao_{t.capitalize()}_{n}"] = m
@kit("SM_ArCondicionado")
def _(m):
    m.box(-.4, -.34, 0, .4, -.04, .56, "Plastico", (.88, .88, .86), .02); m.cyl(-.1, -.345, 0, .001, .01, "Plastico"); R = .22
    for r in (.06, .11, .16, .21): m.tube([(-.1 + r * math.cos(a * math.pi / 10), -.35, .28 + r * math.sin(a * math.pi / 10)) for a in range(21)], .005, "Plastico", GR, 4, False)
    m.face([(-.1 + R * math.cos(-a * math.pi / 10 + math.pi * 2), -.342, .28 - R * math.sin(-a * math.pi / 10)) for a in range(20)], "Plastico", (.06, .06, .06))
    for i in range(9): m.box(.18, -.347, .08 + i * .045, .36, -.338, .1 + i * .045, "Plastico", (.6, .6, .6))
    for x in (-.28, .28): m.box(x - .015, -.36, -.04, x + .015, 0, 0, "Galvanizado"); m.tube([(x, -.32, -.04), (x, 0, -.3)], .01, "Galvanizado", n=5)
    m.tube([(.38, -.1, .1), (.46, -.1, .05), (.46, -.02, -.1), (.46, -.02, -1.4)], .018, "Plastico", (.8, .8, .78), 6)
def caixa(m, c, r=.62, h=.72): m.lathe([(0, 0), (r * .82, 0), (r * .86, .04), (r * .97, h * .7), (r, h), (r + .035, h), (r + .035, h + .05), (r * .9, h + .13), (r * .3, h + .2), (r * .22, h + .23), (0, h + .23)], "Plastico", c, 28); [m.tube([(r * (.82 + .13 * z / .5 + .012) * math.cos(a * math.pi / 14), r * (.82 + .13 * z / .5 + .012) * math.sin(a * math.pi / 14), z) for a in range(29)], .012, "Plastico", c, 5, False) for z in (.18, .36, .52)]
@kit("SM_CaixaDagua_Azul")
def _(m): caixa(m, (.07, .22, .46)); m.box(-.75, -.75, -.1, .75, .75, 0, "Concreto")
@kit("SM_CaixaDagua_Cinza")
def _(m): caixa(m, (.42, .43, .42), .72, .85); m.box(-.85, -.85, -.1, .85, .85, 0, "Concreto")
@kit("SM_TorreCaixa")
def _(m):
    m.box(-1.1, -1.1, 0, 1.1, 1.1, 1.7, "Reboco", dirt=.2); m.box(-1.25, -1.25, 1.7, 1.25, 1.25, 1.82, "Concreto"); k = Malha(); caixa(k, (.07, .22, .46), .75, .8); m.add(k, (0, 0, 1.82)); m.tube([(1.13, .5, 0), (1.13, .5, 1.9)], .03, "Plastico", (.55, .33, .2))
@kit("SM_Parabolica")
def _(m):
    m.tube([(0, 0, 0), (0, 0, .55)], .025, "Galvanizado"); P = [(.0, .0), (.12, .008), (.22, .028), (.31, .058), (.36, .08)]; k = Malha(); k.lathe(P, "Plastico", (.55, .56, .57), 24); k.lathe([(r, z - .006) for r, z in reversed(P)], "Plastico", (.45, .46, .47), 24); a = math.radians(52)
    k.v = [(x, y * math.cos(a) - z * math.sin(a), y * math.sin(a) + z * math.cos(a)) for x, y, z in k.v]; m.add(k, (0, -.05, .6)); m.tube([(0, -.02, .32), (0, -.42, .62)], .01, "Galvanizado", n=6); m.box(-.03, -.47, .58, .03, -.37, .66, "Plastico", CZ, .01)
@kit("SM_AntenaTV")
def _(m):
    m.tube([(0, 0, 0), (0, 0, 2.6)], .016, "Galvanizado"); m.tube([(-.6, 0, 2.5), (.6, 0, 2.5)], .01, "Galvanizado", n=6)
    for i in range(9): x = -.55 + i * .135; l = .42 - i * .025; m.tube([(x, -l, 2.5), (x, l, 2.5)], .005, "Galvanizado", n=5)
@kit("SM_MedidorLuz")
def _(m): m.box(-.26, -.03, 0, .26, .02, .62, "Plastico", (.62, .63, .62), .01); m.box(-.2, -.045, .22, .2, -.025, .55, "Plastico", (.12, .14, .15), .01); m.tube([(.18, -.03, .62), (.18, -.03, 2.4)], .024, "Galvanizado")
@kit("SM_Toldo_300")
def _(m):
    P = [(0, .62), (-.45, .48), (-.85, .28), (-1.15, 0), (-1.15, -.2)]
    for (y0, z0), (y1, z1) in zip(P, P[1:]):
        for i in range(10): a, b = -1.5 + i * .3, -1.2 + i * .3; c = (1, 1, 1) if i % 2 else (.93, .93, .9); m.face([(a, y1, z1), (b, y1, z1), (b, y0, z0), (a, y0, z0)], "Lona", c); m.face([(a, y0, z0 - .01), (b, y0, z0 - .01), (b, y1, z1 - .01), (a, y1, z1 - .01)], "Lona", c)
    for s in (-1.48, 1.48): m.tube([(s, 0, .6), (s, -.45, .46), (s, -.85, .26), (s, -1.13, 0), (s, 0, 0)], .014, "Galvanizado", n=6)
    m.tube([(-1.48, -1.13, 0), (1.48, -1.13, 0)], .014, "Galvanizado", n=6)
@kit("SM_GuardaCorpo_Ferro_100")
def _(m):
    m.box(-.5, -.02, .98, .5, .02, 1.02, "MetalPintado", b=.004); m.box(-.5, -.012, .08, .5, .012, .105, "MetalPintado")
    for i in range(9): x = -.445 + i * .111; m.tube([(x, 0, .09), (x, 0, 1.0)], .007, "MetalPintado", n=6)
    m.box(-.515, -.015, 0, -.485, .015, 1.0, "MetalPintado")
@kit("SM_GuardaCorpo_Vidro_100")
def _(m):
    m.box(-.5, -.02, 1.0, .5, .02, 1.04, "Aluminio", CZ, .004); m.box(-.52, -.02, 0, -.48, .02, 1.0, "Aluminio", CZ, .004)
    for y, s in ((-.004, 1), (.004, -1)): q = [(-.46, y, .08), (.46, y, .08), (.46, y, .97), (-.46, y, .97)]; m.face(q if s > 0 else q[::-1], "VidroClaro")
# ---------- espaco publico
@kit("SM_Poste_Concreto")
def _(m):
    m.tube([(0, 0, -.6), (0, 0, 10.4)], .17, "Concreto", n=14, r2=.095);
    for z, l in ((9.9, 1.05), (9.1, .85)): m.box(-l, -.13, z, l, -.03, z + .11, "Madeira", (.6, .6, .58), .01)
    for x in (-.95, -.35, .95): m.lathe([(.02, 0), (.05, .03), (.03, .06), (.055, .09), (.03, .13), (.04, .16), (0, .19)], "Plastico", (.30, .17, .11), 12, (x, -.08, 10.01))
    for z in (7.1, 7.35, 7.6, 7.85): m.box(-.05, -.2, z, .05, -.1, z + .06, "Galvanizado"); m.lathe([(.03, 0), (.045, .03), (.03, .06)], "Plastico", (.75, .74, .7), 8, (0, -.22, z))
    m.tube([(.1, 0, 8.2), (1.0, -.0, 8.55), (2.1, 0, 8.6)], .028, "Galvanizado", n=8)
    m.box(1.95, -.13, 8.54, 2.65, .13, 8.64, "Plastico", (.45, .46, .47), .03); m.face([(2.05, -.1, 8.535), (2.05, .1, 8.535), (2.6, .1, 8.535), (2.6, -.1, 8.535)], "LuzPublica")
    m.box(-.22, -.2, 5.5, .02, -.1, 5.95, "Plastico", (.13, .13, .14), .02); m.box(-.2, -.17, 1.8, .2, -.165, 2.2, "Plastico", (.75, .72, .1)) if False else None
@kit("SM_Transformador")
def _(m):
    m.lathe([(.0, 0), (.24, 0), (.27, .04), (.27, .8), (.29, .82), (.29, .86), (.1, .92), (0, .92)], "Plastico", (.40, .42, .43), 20, (0, -.48, 6.0 + 2.0))
    for i in range(14): a = i * math.pi / 7; k = Malha(); k.box(.26, -.008, .15, .36, .008, .7, "Plastico", (.38, .40, .41)); m.add(k, (0, -.48, 8.0), a)
    for x in (-.12, .12): m.lathe([(.05, 0), (.03, .05), (.05, .08), (.03, .13), (.02, .2)], "Plastico", (.30, .17, .11), 10, (x, -.48, 8.9))
    m.box(-.06, -.25, 8.2, .06, -.05, 8.3, "Galvanizado"); m.box(-.06, -.25, 8.6, .06, -.05, 8.7, "Galvanizado")
@kit("SM_Semaforo")
def _(m):
    m.cyl(0, 0, 0, 5.6, .085, "MetalPintado", GR, 14); m.cyl(0, 0, 0, .25, .15, "MetalPintado", GR, 14); m.tube([(0, 0, 5.4), (.6, 0, 5.75), (4.2, 0, 5.85)], .06, "MetalPintado", GR, 10)
    def foco(x, y, z):
        m.box(x - .3, y - .02, z - .15, x + .3, y + .02, z + 1.15, "Plastico", (.03, .03, .03), .02); m.box(x - .17, y - .22, z, x + .17, y, z + 1.0, "Plastico", (.04, .04, .04), .02)
        for i, mt in enumerate(("LuzVerde", "LuzAmarela", "LuzVermelha")):
            c = z + .18 + i * .32; m.face([(x + .115 * math.cos(a * math.pi / 10), y - .226, c + .115 * math.sin(a * math.pi / 10)) for a in range(20)], mt)
            for a in range(10): t0, t1 = a * math.pi / 10, (a + 1) * math.pi / 10; q = [(x + .13 * math.cos(t0), y - .22, c + .13 * math.sin(t0)), (x + .13 * math.cos(t0), y - .40, c + .13 * math.sin(t0) - .02), (x + .13 * math.cos(t1), y - .40, c + .13 * math.sin(t1) - .02), (x + .13 * math.cos(t1), y - .22, c + .13 * math.sin(t1))]; m.face(q, "Plastico", (.04, .04, .04)); m.face(q[::-1], "Plastico", (.04, .04, .04))
    foco(4.0, 0, 5.0); foco(.0, -.1, 2.6)
def placa(m, h=2.9): m.cyl(0, 0, -.3, h, .03, "Galvanizado", n=10)
@kit("SM_Placa_Pare")
def _(m):
    placa(m); r = .33; O = lambda r, y: [(r * math.cos(math.pi / 8 + i * math.pi / 4), y, 2.55 + r * math.sin(math.pi / 8 + i * math.pi / 4)) for i in range(8)]
    m.face(O(r, -.036), "Placa", (.9, .9, .9)); m.face(O(r - .02, -.038), "Placa", (.62, .02, .02)); m.face(O(r, -.03)[::-1], "Galvanizado"); m.text("PARE", .52, .19, (0, -.038, 2.55), 0, "Placa", (.92, .92, .92), .003)
@kit("SM_Placa_Onibus")
def _(m): placa(m, 3.0); m.box(-.25, -.05, 2.2, .25, -.03, 2.95, "Placa", (.02, .13, .42), .01); m.box(-.19, -.054, 2.45, .19, -.049, 2.83, "Placa", (.9, .9, .9)); m.box(-.14, -.058, 2.53, .14, -.053, 2.78, "Placa", (.03, .03, .03), .02); m.box(-.115, -.06, 2.64, .115, -.057, 2.74, "Placa", (.8, .85, .9)); [m.cyl(x, -.057, 2.49, 2.54, .025, "Placa", (.03, .03, .03), 10) for x in (-.09, .09)]; m.text("PARADA", .4, .09, (0, -.05, 2.31), 0, "Placa", (.95, .95, .95), .003)
@kit("SM_AbrigoOnibus")
def _(m):
    for x in (-1.9, 1.9): m.box(x - .05, .55, 0, x + .05, .65, 2.5, "MetalPintado", GR, .01); m.box(x - .04, -.65, 2.42, x + .04, .65, 2.5, "MetalPintado", GR, .01)
    m.box(-2.1, -.8, 2.5, 2.1, .75, 2.57, "MetalPintado", (.55, .57, .58), .02)
    for i in range(3):
        a = -1.82 + i * 1.23; q = [(a, .6, .35), (a + 1.18, .6, .35), (a + 1.18, .6, 2.2), (a, .6, 2.2)]; m.face(q, "VidroClaro"); m.face(q[::-1], "VidroClaro"); m.box(a - .02, .58, .3, a + 1.2, .62, .35, "MetalPintado", GR); m.box(a - .02, .58, 2.2, a + 1.2, .62, 2.25, "MetalPintado", GR)
    for z in (.44, ): m.box(-1.4, .15, z, 1.2, .5, z + .05, "MetalPintado", (.25, .26, .27), .015)
    for x in (-1.1, .9): m.box(x - .03, .28, 0, x + .03, .38, .44, "MetalPintado", GR)
    m.box(1.96, -.55, .3, 2.06, .5, 2.2, "MetalPintado", GR, .01); m.face([(1.955, .45, .36), (1.955, -.5, .36), (1.955, -.5, 2.14), (1.955, .45, 2.14)], "LuzPainel"); m.face([(2.065, -.5, .36), (2.065, .45, .36), (2.065, .45, 2.14), (2.065, -.5, 2.14)], "LuzPainel")
@kit("SM_Lixeira")
def _(m): m.cyl(0, 0, 0, 1.15, .03, "Galvanizado", n=8); m.lathe([(.0, .42), (.15, .42), (.19, .98), (.21, .99), (.19, 1.02), (0, 1.1)], "Plastico", (.05, .20, .09), 18, (0, -.22, 0)); m.box(-.03, -.08, .8, .03, 0, .85, "Galvanizado")
@kit("SM_Hidrante")
def _(m): m.lathe([(.16, 0), (.16, .04), (.10, .06), (.10, .55), (.13, .57), (.13, .61), (.10, .66), (.05, .72), (.03, .78), (0, .78)], "MetalPintado", (.62, .03, .02), 18); [m.tube([(0, 0, .42), (x, y, .42)], .055, "MetalPintado", (.62, .03, .02), 10) for x, y in ((.2, 0), (-.2, 0), (0, -.2))]
@kit("SM_BocaDeLobo")
def _(m):
    m.box(-.6, -.10, -.12, .6, .55, .165, "Concreto", b=.015); m.box(-.48, -.115, -.02, .48, -.09, .1, "Plastico", (.01, .01, .01))
    for i in range(12): m.box(-.45 + i * .08, -.62, -.012, -.41 + i * .08, -.12, .012, "Galvanizado", (.4, .4, .4))
    m.box(-.5, -.64, -.05, .5, -.1, -.03, "Plastico", (.01, .01, .01))
@kit("SM_PocoVisita")
def _(m):
    m.lathe([(.42, .0), (.42, .012), (.34, .012), (.34, .008), (0, .008)], "Galvanizado", (.38, .37, .36), 32)
    for i in range(6): m.box(-.24, -.23 + i * .085, .008, .24, -.2 + i * .085, .014, "Galvanizado", (.36, .35, .34))
@kit("SM_Floreira")
def _(m): m.box(-.6, -.22, 0, .6, .22, .45, "Concreto", b=.02, skip="t"); m.box(-.55, -.17, .3, .55, .17, .4, "Terra")
@kit("SM_Banco")
def _(m):
    for x in (-.6, .6): m.box(x - .06, -.2, 0, x + .06, .22, .42, "Concreto", b=.015)
    for i in range(4): m.box(-.85, -.22 + i * .115, .42, .85, -.12 + i * .115, .46, "Madeira", b=.01)
    for i in range(3): m.box(-.85, .22, .55 + i * .12, .85, .25, .65 + i * .12, "Madeira", b=.01)
    for x in (-.6, .6): m.box(x - .02, .2, .42, x + .02, .22, .9, "Galvanizado")
@kit("SM_MesaBar")
def _(m):
    c = (.72, .10, .05); m.box(-.35, -.35, .7, .35, .35, .73, "Plastico", c, .015); [m.tube([(x, y, .7), (x * 1.12, y * 1.12, 0)], .02, "Plastico", c, 6) for x in (-.27, .27) for y in (-.27, .27)]
    for a in (1.5708, 4.7124):
        k = Malha(); k.box(-.2, -.2, .42, .2, .2, .45, "Plastico", c, .02); k.box(-.2, -.23, .45, .2, -.2, .85, "Plastico", c, .02); [k.tube([(x, y, .42), (x * 1.15, y * 1.15, 0)], .017, "Plastico", c, 6) for x in (-.17, .17) for y in (-.17, .17)]; m.add(k, (.62 * math.sin(a), -.62 * math.cos(a), 0), a)
@kit("SM_SacosLixo")
def _(m):
    rn = random.Random(4)
    for x, y, r in ((0, 0, .27), (.42, .08, .23), (.2, -.28, .2)):
        P = [(0, 0), (r * .8, .02), (r, r * .5), (r * .85, r * 1.0), (r * .35, r * 1.35), (r * .1, r * 1.5), (r * .22, r * 1.75), (0, r * 1.6)]; i = len(m.v); m.lathe(P, "Plastico", (.018, .018, .02), 14, (x, y, 0)); m.v[i:] = [(a + .035 * math.sin(a * 31 + c * 23), b + .035 * math.sin(b * 29 + c * 17), c) for a, b, c in m.v[i:]]
@kit("SM_PlacaRua")
def _(m): placa(m, 3.1); [(m.box(-.45, y - .008, z, .45, y + .008, z + .22, "Placa", (.015, .08, .30), .004)) for y, z in ((-.035, 2.82),)]
# ---------- veiculos: secoes transversais com cabine separada
import carro as _carros
for _n, _f in _carros.MODELOS.items(): KIT[_n] = _f()
import moveis; KIT.update(moveis.MOVEIS)
@kit("SM_Onibus")
def _(m):
    L, W, H = 11.8, 2.5, 3.15; C1, C2 = (.80, .81, .80), (.03, .20, .42); w = W / 2; rod = (3.2 - L / 2 - .4, L / 2 - 3.1); ks = sorted({-L / 2 + .12, L / 2 - .12} | {r + s * .56 for r in rod for s in (-1, 1)})
    def painel(a, b, z0):
        for s in (1, -1):
            for z, z1, mt, c in ((z0, .95, "PinturaAuto", C2), (.95, 1.25, "PinturaAuto", C1), (1.25, 2.35, "VidroAuto", (1, 1, 1)), (2.35, 2.95, "PinturaAuto", C1)):
                q = [(a, s * w, z), (b, s * w, z), (b, s * w, z1), (a, s * w, z1)]; m.face(q if s < 0 else q[::-1], mt, c)
    for a, b in zip(ks, ks[1:]): painel(a, b, .95 - .001 if any(abs((a + b) / 2 - r) < .1 for r in rod) else .34)
    n = 9
    for i in range(n + 1):
        x = -L / 2 + .12 + (L - .24) * i / n
        for s in (1, -1): m.box(x - .04, s * (w - .01), 1.25, x + .04, s * (w + .008), 2.35, "Plastico", (.02, .02, .02))
    for s, e in ((-1, -L / 2), (1, L / 2)):
        d = e - s * .12; P = [(.34, d, .95, "PinturaAuto", C2), (1.2, e, None, None, None)]
        for z0, z1, mt, c in ((.34, 1.1, "PinturaAuto", C2), (1.1, 2.45, "VidroAuto", (1, 1, 1)), (2.45, 2.95, "PinturaAuto", C1)):
            q = [(e, w - .12, z0), (e, -w + .12, z0), (e, -w + .12, z1), (e, w - .12, z1)]; m.face(q if s < 0 else q[::-1], mt, c)
            for t in (1, -1): k = [(d, t * w, z0), (e, t * (w - .12), z0), (e, t * (w - .12), z1), (d, t * w, z1)]; m.face(k if s * t > 0 else k[::-1], mt, c, smooth=True); m.face(k[::-1] if s * t > 0 else k, mt, c)
        for t in (1, -1): m.box(e - .02, t * (w - .5), .55, e + .02, t * (w - .2), .78, "Farol" if s < 0 else "Lanterna", b=.015)
    m.box(-L / 2 + .02, -w + .02, 2.93, L / 2 - .02, w - .02, 3.05, "PinturaAuto", C1, .06); m.box(-1.5, -.8, 3.03, 1.2, .8, 3.22, "PinturaAuto", C1, .05); m.box(-L / 2 - .015, -.85, 2.5, -L / 2 + .02, .85, 2.85, "Plastico", (.01, .01, .01)); m.text("KM 18  ·  SIMULAÇÃO", 1.5, .18, (-L / 2 - .015, 0, 2.67), -math.pi / 2, "LuzLetreiro", (1, .55, .08), .004)
    m.box(-L / 2 + .15, -w + .1, .3, L / 2 - .15, w - .1, .36, "Plastico", (.02, .02, .02))
    for x in (-L / 2 + 1.0, .6): m.box(x - .55, w + .0, .4, x + .55, w + .02, 2.4, "VidroAuto"); [m.box(x + k - .025, w, .38, x + k + .025, w + .03, 2.42, "Plastico", (.02, .02, .02)) for k in (-.55, 0, .55)]
    for r in rod:
        for s in (1, -1):
            for i in range(28):
                a, b = i * math.pi / 14, (i + 1) * math.pi / 14
                for ra, ya, rb, yb, mt, c in ((.48, -.28, .48, 0, "Borracha", (.02,) * 3), (.48, 0, .29, .01, "Borracha", (.02,) * 3), (.29, .01, .26, -.06, "Galvanizado", (1,) * 3), (.26, -.06, .1, -.05, "Galvanizado", (.7,) * 3), (.1, -.05, .0, .02, "Galvanizado", (.8,) * 3)):
                    q = [(r + u * math.cos(t), s * (w - .03 + y), .48 + u * math.sin(t)) for u, y, t in ((ra, ya, a), (ra, ya, b), (rb, yb, b), (rb, yb, a))]; m.face(q[::-1] if s > 0 else q, mt, c, smooth=True)
            m.box(r - .56, s * (w - .45), .3, r + .56, s * (w - .4), 1.0, "Plastico", (.01,) * 3)
@kit("SM_Moto")
def _(m):
    c = (.45, .02, .02)
    for x in (-.62, .62): m.tube([(x + .29 * math.cos(a * math.pi / 12), 0, .29 + .29 * math.sin(a * math.pi / 12)) for a in range(25)], .045, "Borracha", (.02,) * 3, 8, False); m.tube([(x + .22 * math.cos(a * math.pi / 12), 0, .29 + .22 * math.sin(a * math.pi / 12)) for a in range(25)], .016, "Galvanizado", n=6, caps=False); [m.tube([(x, 0, .29), (x + .22 * math.cos(a * math.pi / 3), 0, .29 + .22 * math.sin(a * math.pi / 3))], .009, "Galvanizado", n=5) for a in range(6)]; m.cyl(x, 0, .27, .31, .05, "Galvanizado", n=10)
    for y in (-.09, .09): m.tube([(-.62, y, .29), (-.42, y, .82), (-.38, y, .98)], .02, "Galvanizado", n=8); m.tube([(.62, y, .29), (.12, y, .34)], .02, "Plastico", GR, 6); m.tube([(.55, y, .36), (.42, y, .72)], .024, "Galvanizado", (.7,) * 3, 8)
    m.tube([(-.36, 0, .86), (.0, 0, .72), (.62, 0, .74)], .035, "Plastico", GR, 8); m.box(-.18, -.13, .28, .2, .13, .56, "Galvanizado", (.55,) * 3, .05); m.box(-.32, -.14, .72, .10, .14, .93, "PinturaAuto", c, .07); m.box(.06, -.13, .78, .66, .13, .86, "Plastico", (.02,) * 3, .035); m.box(.5, -.09, .68, .82, .09, .78, "PinturaAuto", c, .03)
    m.tube([(-.36, -.34, 1.03), (-.38, -.1, 1.0), (-.38, .1, 1.0), (-.36, .34, 1.03)], .013, "Plastico", (.03,) * 3, 8); m.box(-.53, -.09, .84, -.4, .09, 1.0, "Farol", b=.03); m.tube([(.1, .15, .3), (.72, .17, .36)], .035, "Galvanizado", n=10); m.box(.8, -.05, .7, .83, .05, .76, "Lanterna"); [m.tube([(-.36, y * .7, 1.03), (-.34, y, 1.18)], .006, "Plastico", GR, 5) or m.box(-.36, y - .05, 1.15, -.33, y + .05, 1.22, "Plastico", (.03,) * 3, .01) for y in (-.3, .3)]
if __name__ == "__main__":
    tot = 0
    for i, (n, m) in enumerate(sorted(KIT.items())):
        o = m.objeto(n); tot += sum(len(f) - 2 for f in m.f)
    objs = [bpy.data.objects[n] for n in KIT]; exporta(objs, ROOT + "/glb/kit.glb")
    for i, o in enumerate(sorted(objs, key=lambda o: o.name)): o.location = ((i % 10) * 5, -(i // 10) * 8, 0)          # exposicao apenas no .blend
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(ROOT + "/KM18_Kit.blend"), compress=True); print("KIT", len(objs), "modulos", tot, "triangulos", len(bpy.data.materials), "materiais", [m.name for m in bpy.data.materials])
