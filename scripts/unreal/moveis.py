"""Moveis, produtos genericos e esquadrias das lojas exploraveis. Interiores ilustrativos: nenhuma embalagem ou marca real.
Convencao do kit: metros, Z cima, frente em -Y, origem na base central. Nomes com _Transp usam vidro translucido e ficam fora do Nanite."""
import math, random
from malha import Malha
MOVEIS = {}
def movel(nome):
    def d(fn): m = Malha(); fn(m, random.Random(nome)); MOVEIS[nome] = m; return fn
    return d
BR, PT, CZ, IN = (.86, .86, .84), (.03, .03, .035), (.45, .46, .47), (.62, .63, .64)
TOM = [(.62, .05, .04), (.05, .20, .50), (.80, .50, .04), (.06, .34, .13), (.85, .83, .76), (.40, .06, .24), (.03, .33, .40), (.75, .22, .03), (.10, .10, .12), (.80, .72, .55), (.28, .42, .08), (.55, .30, .16)]
def caixinha(m, x, y, z, w, d, h, c, rot=0.):
    """Caixa de papelao impressa: faixa, selo e linhas de texto genericos na frente, aba no topo."""
    claro = sum(c) > 1.5; k = tuple(min(1, v * .35 + .55) for v in c) if not claro else tuple(v * .35 for v in c); e = tuple(v * .55 for v in c); f = y - .0012
    m.box(x - w / 2, y, z, x + w / 2, y + d, z + h, "Plastico", c, .003, "b"); q = lambda a, b, u, v, t, o=0.: m.face([(x + a * w, f - o, z + b * h), (x + u * w, f - o, z + b * h), (x + u * w, f - o, z + v * h), (x + a * w, f - o, z + v * h)], "Placa", t)
    g = int(abs(x) * 977 + h * 1301) % 3; q(-.46, .04, .46, .16, e)
    if g == 0: q(-.46, .52, .46, .82, k); q(-.30, .60, .30, .74, e, .0006)
    elif g == 1: m.face([(x + w * .34 * math.cos(a * math.pi / 5), f, z + h * .56 + w * .34 * math.sin(a * math.pi / 5)) for a in range(10)], "Placa", k); q(-.22, .50, .22, .60, e, .0006)
    else: m.face([(x - w * .46, f, z + h * .30), (x + w * .46, f, z + h * .55), (x + w * .46, f, z + h * .92), (x - w * .46, f, z + h * .70)], "Placa", k)
    for i in range(2): q(-.30, .22 + i * .07, .30 - .16 * i, .25 + i * .07, k, .0006)
def pacote(m, x, y, z, w, d, h, c):
    """Saco plastico: almofadado no meio, selado em cima e embaixo."""
    k = tuple(min(1, v * .3 + .6) for v in c) if sum(c) < 1.5 else tuple(v * .35 for v in c); N = [(0, .10), (.12, .46), (.5, .5), (.86, .42), (.94, .06), (1, .05)]; cy = y + d / 2
    for (a, u), (b, v) in zip(N, N[1:]):
        za, zb, da, db = z + a * h, z + b * h, u * d, v * d; ha, hb = w / 2 * (1 if a < .9 else 1.02), w / 2 * (1 if b < .9 else 1.02)
        m.face([(x - ha, cy - da, za), (x + ha, cy - da, za), (x + hb, cy - db, zb), (x - hb, cy - db, zb)], "Plastico", c, smooth=True); m.face([(x + ha, cy + da, za), (x - ha, cy + da, za), (x - hb, cy + db, zb), (x + hb, cy + db, zb)], "Plastico", c, smooth=True)
        m.face([(x + ha, cy - da, za), (x + ha, cy + da, za), (x + hb, cy + db, zb), (x + hb, cy - db, zb)], "Plastico", c); m.face([(x - ha, cy + da, za), (x - ha, cy - da, za), (x - hb, cy - db, zb), (x - hb, cy + db, zb)], "Plastico", c)
    f = cy - d * .5 - .002; m.face([(x + w * .36 * math.cos(a * math.pi / 6), f, z + h * .52 + h * .17 * math.sin(a * math.pi / 6)) for a in range(12)], "Placa", k); m.face([(x - w * .24, f - .0006, z + h * .47), (x + w * .24, f - .0006, z + h * .47), (x + w * .24, f - .0006, z + h * .56), (x - w * .24, f - .0006, z + h * .56)], "Placa", c)
def garrafa(m, x, y, z, r, h, c, tampa=(.8, .1, .05), mat="Vidrado"):
    m.lathe([(0, 0), (r * .94, 0), (r, .012), (r, h * .58), (r * .82, h * .68), (r * .36, h * .82), (r * .34, h * .95)], mat, c, 9, (x, y, z)); m.lathe([(r * .40, h * .94), (r * .40, h), (0, h)], "Plastico", tampa, 8, (x, y, z)); m.lathe([(r * 1.012, h * .2), (r * 1.012, h * .5)], "Plastico", (.86, .84, .78), 9, (x, y, z))
def lata(m, x, y, z, c): m.lathe([(0, 0), (.028, 0), (.033, .008), (.033, .108), (.028, .12), (0, .12)], "Galvanizado", tuple(.3 + .7 * v for v in c), 9, (x, y, z)); m.lathe([(.0335, .01), (.0335, .105)], "Plastico", c, 9, (x, y, z))
def fila(m, r, x0, x1, y, z, alt, fundo=.22, modo="caixa"):
    """Uma prateleira cheia, em blocos do mesmo produto, com algumas falhas."""
    x = x0 + .015
    while x < x1 - .06:
        c = r.choice(TOM); w = {"caixa": r.uniform(.07, .17), "garrafa": .078, "lata": .071, "frasco": r.uniform(.045, .07), "pacote": r.uniform(.14, .22)}[modo]; h = min(alt * .9, {"caixa": r.uniform(.14, .28), "garrafa": .29, "lata": .12, "frasco": r.uniform(.09, .17), "pacote": r.uniform(.18, .28)}[modo]); falha = r.random() < .05
        for _ in range(r.randint(2, 5)):
            if x + w > x1: return
            if not falha:
                if modo == "garrafa": garrafa(m, x + w / 2, y + .04, z, .035, h, r.choice(((.03, .11, .03), (.16, .06, .015), (.55, .60, .58), c)), c)
                elif modo == "lata": [lata(m, x + w / 2, y + .036, z + .121 * k, c) for k in range(2 if alt > .27 else 1)]
                elif modo == "frasco": q_ = w * .46; m.lathe([(q_ * .92, 0), (q_, .008), (q_, h * .66), (q_ * .8, h * .76), (q_ * .36, h * .80), (q_ * .36, h * .84)], "Plastico", c, 9, (x + w / 2, y + .03, z)); m.lathe([(q_ * .44, h * .82), (q_ * .40, h), (0, h)], "Plastico", BR if sum(c) < 1.8 else CZ, 8, (x + w / 2, y + .03, z)); m.lathe([(q_ * 1.015, h * .2), (q_ * 1.015, h * .56)], "Placa", tuple(min(1, v * .3 + .62) for v in c), 9, (x + w / 2, y + .03, z))
                elif modo == "pacote": pacote(m, x + w / 2, y + r.uniform(0, .012), z, w * .94, min(fundo, .12), h, c)
                else: caixinha(m, x + w / 2, y + r.uniform(0, .012), z, w * .94, fundo, h, c)
            x += w
        x += .012
def estante(m, r, w, h, d, n, modos, y0=0., mat="MetalPintado", c=BR, testeira=None):
    """Estante de parede; costas em y0+d."""
    m.box(-w / 2, y0 + d - .02, .0, w / 2, y0 + d, h, mat, c); m.box(-w / 2, y0 + .04, 0, w / 2, y0 + d, .12, mat, tuple(v * .5 for v in c))
    for s in (-1, 1): m.box(s * w / 2 - .015, y0, 0, s * w / 2 + .015, y0 + d, h, mat, c, .003)
    p = (h - .14) / n
    for i in range(n): z = .12 + p * i; m.box(-w / 2, y0 + .01, z, w / 2, y0 + d, z + .022, mat, c, .003); m.box(-w / 2, y0, z - .012, w / 2, y0 + .012, z + .028, "Plastico", (.75, .73, .10) if i % 2 else (.88, .88, .86)); fila(m, r, -w / 2 + .02, w / 2 - .02, y0 + .03, z + .023, p - .03, min(.24, d - .08), modos[i % len(modos)])
    if testeira: m.box(-w / 2, y0 + .02, h, w / 2, y0 + d, h + .24, "Plastico", testeira, .008)
for cor, sfx, modos in (((.62, .05, .04), "Mercearia", ("pacote", "caixa", "lata", "caixa", "pacote")), ((.05, .20, .50), "Higiene", ("frasco", "frasco", "caixa", "frasco", "caixa"))):
    @movel("SM_Movel_Gondola_" + sfx)
    def _(m, r):
        for s in (0, 1):
            k = Malha(); estante(k, r, 1.9, 1.5, .42, 4, modos, -.43); m.add(k, (0, 0, 0), s * math.pi)
        m.box(-.95, -.05, 1.5, .95, .05, 1.62, "Plastico", cor, .01)
@movel("SM_Movel_Remedios")
def _(m, r): estante(m, r, 1.2, 2.3, .34, 8, ("caixa", "frasco"), -.17)
@movel("SM_Movel_Prateleira")
def _(m, r): estante(m, r, 1.2, 2.1, .42, 5, ("frasco", "caixa", "frasco", "pacote"), -.21, testeira=(.80, .82, .84))
@movel("SM_Movel_Garrafas")
def _(m, r):
    m.box(-.9, .1, 0, .9, .14, 2.4, "Madeira", (.45, .40, .36))
    for i in range(5): z = .95 + i * .34; m.box(-.9, -.14, z, .9, .12, z + .03, "Madeira", (.55, .48, .42), .004); fila(m, r, -.86, .86, -.08, z + .03, .31, modo="garrafa"); m.box(-.86, .08, z + .27, .86, .1, z + .29, "LuzQuente")
    m.box(-.92, -.2, 0, .92, .14, .92, "Madeira", (.40, .34, .30), .008)
def geladeira(m, r, w=.78, modos=("lata", "garrafa", "garrafa", "lata", "garrafa")):
    m.box(-w / 2, .32, 0, w / 2, .36, 2.05, "MetalPintado", BR); m.box(-w / 2, -.3, 0, -w / 2 + .04, .34, 2.05, "MetalPintado", PT); m.box(w / 2 - .04, -.3, 0, w / 2, .34, 2.05, "MetalPintado", PT); m.box(-w / 2, -.3, 0, w / 2, .34, .16, "MetalPintado", PT); m.box(-w / 2, -.3, 1.95, w / 2, .34, 2.05, "MetalPintado", PT)
    for i, md in enumerate(modos): z = .18 + i * .35; m.box(-w / 2 + .04, -.24, z, w / 2 - .04, .32, z + .012, "Galvanizado"); fila(m, r, -w / 2 + .05, w / 2 - .05, -.2, z + .012, .33, modo=md); fila(m, r, -w / 2 + .05, w / 2 - .05, -.05, z + .012, .33, modo=md)
    m.face([(-w / 2 + .05, .315, .2), (w / 2 - .05, .315, .2), (w / 2 - .05, .315, 1.93), (-w / 2 + .05, .315, 1.93)], "LuzFria", (.35, .38, .42)); [m.box(s * (w / 2 - .055) - .008, -.27, .2, s * (w / 2 - .055) + .008, -.255, 1.93, "LuzFria") for s in (-1, 1)]
    m.box(-w / 2, -.31, 2.05, w / 2, .34, 2.32, "Plastico", (.05, .20, .50), .01)
@movel("SM_Movel_Geladeira")
def _(m, r): geladeira(m, r)
@movel("SM_Movel_GeladeiraPorta_Transp")                              # dobradica na origem, abre para -Y
def _(m, r):
    w = .74
    for a, b, c, d in ((0, .2, .04, 1.93), (w - .04, .2, w, 1.93), (.04, .2, w - .04, .25), (.04, 1.88, w - .04, 1.93)): m.box(a, -.03, b, c, 0, d, "Aluminio", PT, .003)
    m.face([(.04, -.016, .25), (w - .04, -.016, .25), (w - .04, -.016, 1.88), (.04, -.016, 1.88)], "VidroLoja"); m.tube([(w - .08, -.06, .85), (w - .08, -.06, 1.35)], .012, "Galvanizado", n=8); [m.tube([(w - .08, -.06, z), (w - .08, -.02, z)], .008, "Galvanizado", n=6) for z in (.88, 1.32)]
@movel("SM_Movel_Freezer")
def _(m, r):
    m.box(-.95, -.42, .06, .95, .42, .86, "MetalPintado", BR, .03, "t"); m.box(-.93, -.40, 0, .93, .40, .06, "Plastico", PT); m.box(-.95, -.43, .62, .95, -.42, .80, "Plastico", (.60, .05, .04))
    for a, b, c, d in ((-.95, -.42, .95, -.35), (-.95, .35, .95, .42), (-.95, -.35, -.88, .35), (.88, -.35, .95, .35)): m.box(a, b, .84, c, d, .92, "Plastico", CZ, .008)
    m.face([(-.88, -.35, .45), (.88, -.35, .45), (.88, .35, .45), (-.88, .35, .45)], "Plastico", BR)
    for s in (-1, 1): m.face([(s * -.88, s * -.35, .84), (s * .88, s * -.35, .84), (s * .88, s * -.35, .45), (s * -.88, s * -.35, .45)][::1], "Plastico", BR); m.face([(s * .88, s * -.35, .84), (s * .88, s * .35, .84), (s * .88, s * .35, .45), (s * .88, s * -.35, .45)], "Plastico", BR)
    for i in range(7):
        c = r.choice(TOM)
        for j in range(3):
            for k in range(2): x, y = -.75 + i * .25 + r.uniform(-.01, .01), -.23 + j * .23; m.box(x - .105, y - .095, .46 + k * .1, x + .105, y + .095, .55 + k * .1, "Plastico", c, .02, "b"); m.box(x - .06, y - .05, .551 + k * .1, x + .06, y + .05, .553 + k * .1, "Plastico", BR)
@movel("SM_Movel_FreezerTampa_Transp")
def _(m, r): m.face([(-.88, -.35, .90), (.88, -.35, .90), (.88, .35, .90), (-.88, .35, .90)], "VidroLoja"); m.box(-.015, -.35, .885, .015, .35, .912, "Aluminio", CZ)
@movel("SM_Movel_Caixa")
def _(m, r):
    m.box(-.8, -.32, 0, .8, .34, .92, "Madeira", (.80, .74, .66), .01); m.box(-.84, -.36, .92, .84, .38, .96, "Granito", b=.008); m.box(-.8, -.335, .12, .8, -.32, .80, "Plastico", (.86, .86, .84), .004)
    m.box(-.18, -.02, .96, .18, .26, 1.06, "Plastico", PT, .02); m.tube([(0, .12, 1.06), (0, .12, 1.2)], .02, "Plastico", PT); m.box(-.21, .06, 1.16, .21, .1, 1.44, "Plastico", PT, .01); m.face([(.19, .102, 1.18), (-.19, .102, 1.18), (-.19, .102, 1.42), (.19, .102, 1.42)], "LuzPainel")
    m.box(.42, -.2, .96, .52, -.06, 1.02, "Plastico", (.10, .22, .12), .012); m.box(-.62, -.26, .96, -.36, -.08, 1.12, "MetalPintado", IN, .006); fila(m, r, -.6, -.38, -.25, 1.0, .2, .1, "frasco")
@movel("SM_Movel_Balcao")
def _(m, r): m.box(-1., -.3, 0, 1., .3, 1.0, "Plastico", (.86, .87, .88), .01); m.box(-1.02, -.34, 1.0, 1.02, .34, 1.045, "Granito", b=.01); m.box(-1., -.312, .08, 1., -.3, .5, "Plastico", (.05, .20, .50)); m.box(-.95, -.31, .52, .95, -.302, .56, "Aluminio")
@movel("SM_Movel_BalcaoBar")
def _(m, r):
    m.box(-1., -.28, .1, 1., .3, 1.06, "Madeira", (.50, .42, .36), .006); m.box(-1.02, -.42, 1.06, 1.02, .36, 1.12, "Madeira", (.62, .50, .40), .015); m.tube([(-1., -.42, .2), (1., -.42, .2)], .022, "Galvanizado", (.85, .65, .35)); [m.tube([(x, -.42, .2), (x, -.28, .2)], .014, "Galvanizado", (.85, .65, .35), 6) for x in (-.8, 0, .8)]
    for i in range(6): m.box(-.97 + i * .325, -.292, .2, -.68 + i * .325, -.28, .98, "Madeira", (.42, .34, .28), .008)
@movel("SM_Movel_Chopeira")
def _(m, r):
    m.lathe([(.07, 0), (.075, .02), (.05, .05), (.05, .38), (.08, .42), (.08, .46), (0, .48)], "Galvanizado", (1, 1, 1), 18)
    for a in (-.045, .045): m.tube([(a, -.05, .34), (a, -.13, .34), (a, -.135, .29)], .010, "Galvanizado", n=8); m.box(a - .011, -.13, .36, a + .011, -.10, .50, "Plastico", (.02, .02, .02) if a < 0 else (.55, .05, .04), .006)
    m.box(-.18, -.2, 0, .18, -.05, .02, "Galvanizado", b=.004)
    for x in (-.32, .30, .40): m.lathe([(0, .0), (.034, 0), (.040, .15)], "Vidrado", (.72, .40, .06), 12, (x, -.06, 0)); m.lathe([(.040, .15), (.041, .175), (0, .18)], "Plastico", (.9, .88, .82), 12, (x, -.06, 0))
@movel("SM_Movel_MesaMadeira")
def _(m, r):
    m.cyl(0, 0, .72, .76, .36, "Madeira", (.62, .48, .38), 28); m.cyl(0, 0, .03, .72, .035, "MetalPintado", PT, 12); m.cyl(0, 0, 0, .03, .24, "MetalPintado", PT, 22); m.box(-.06, -.04, .76, .06, .04, .88, "Madeira", (.4, .3, .25), .006)
    for a in (.2, 1.9, 3.4, 5.0):
        k = Malha(); k.box(-.19, -.19, .43, .19, .19, .47, "Madeira", (.45, .36, .30), .01); [k.tube([(x, y, .43), (x * 1.18, y * 1.18, 0)], .013, "MetalPintado", PT, 8) for x in (-.16, .16) for y in (-.16, .16)]; [k.tube([(x, -.18, .45), (x, -.22, .90)], .012, "MetalPintado", PT, 8) for x in (-.16, .16)]; k.box(-.19, -.235, .68, .19, -.21, .92, "Madeira", (.45, .36, .30), .01); m.add(k, (.62 * math.sin(a), -.62 * math.cos(a), 0), a)
@movel("SM_Movel_Banqueta")
def _(m, r): m.cyl(0, 0, .72, .78, .17, "Plastico", (.30, .04, .03), 20); [m.tube([(.12 * math.cos(a), .12 * math.sin(a), .72), (.2 * math.cos(a), .2 * math.sin(a), 0)], .012, "MetalPintado", PT, 8) for a in (.8, 2.35, 3.9, 5.5)]; m.tube([(.165 * math.cos(a * math.pi / 10), .165 * math.sin(a * math.pi / 10), .32) for a in range(21)], .009, "Galvanizado", n=6, caps=False)
@movel("SM_Movel_Palco")
def _(m, r):
    m.box(-1.5, -1., 0, 1.5, 1., .2, "Madeira", (.35, .30, .27), .01); P = "Plastico"
    for x in (-1.15, 1.1): m.box(x - .3, .35, .2, x + .3, .7, .95, P, PT, .02); m.box(x - .26, .34, .24, x + .26, .35, .74, P, (.09, .09, .09)); [m.cyl(x - .2 + i * .08, .335, .84, .86, .014, "Galvanizado", n=8) for i in range(6)]
    m.lathe([(0, 0), (.27, 0), (.28, .02), (.28, .36), (.27, .38), (0, .38)], P, (.45, .04, .03), 26, (0, .2, .3)); k = Malha(); k.lathe([(0, 0), (.27, 0), (.28, .02), (.28, .36), (.27, .38), (0, .38)], P, (.45, .04, .03), 26)
    k.v = [(x, -z, y) for x, y, z in k.v]; m.add(k, (0, .15, .5)); m.v[-0:] = m.v[-0:]
    for x, y, z, q in ((-.24, .12, .82, .15), (.2, .12, .82, .15), (.5, .1, .45, .20), (-.52, -.02, .55, .17)): m.lathe([(0, 0), (q, 0), (q, .18), (0, .18)], P, (.45, .04, .03), 20, (x, y, z)); m.lathe([(q * 1.02, .165), (q * 1.02, .185), (0, .186)], P, BR, 20, (x, y, z))
    for x, y, z, q in ((-.72, .2, 1.18, .20), (.62, .3, 1.22, .24)): m.lathe([(0, .02), (q * .3, .012), (q, 0)], "Galvanizado", (.95, .72, .30), 24, (x, y, z)); m.lathe([(q, -.002), (0, .016)], "Galvanizado", (.95, .72, .30), 24, (x, y, z)); m.tube([(x, y, .2), (x, y, z)], .01, "Galvanizado", n=6)
    m.tube([(-.75, -.6, .2), (-.75, -.6, 1.55)], .011, P, PT, 8); m.tube([(-.75, -.6, 1.52), (-.75, -.78, 1.58)], .014, P, PT, 8); m.lathe([(0, 0), (.022, .01), (.026, .04), (0, .06)], "Galvanizado", n=10, at=(-.75, -.79, 1.56))
@movel("SM_Movel_Pendente")                                          # origem no forro
def _(m, r): m.tube([(0, 0, 0), (0, 0, -.7)], .005, "Plastico", PT, 5); m.lathe([(.16, -.90), (.15, -.84), (.06, -.72), (.02, -.70)], "MetalPintado", PT, 20); m.lathe([(.055, -.90), (.06, -.86), (.03, -.80)][::1], "LuzQuente", n=12)
@movel("SM_Movel_Calha")                                             # luminaria tubular de sobrepor, origem no teto
def _(m, r): m.box(-.62, -.075, -.055, .62, .075, 0, "MetalPintado", BR, .006); [m.tube([(-.585, y, -.072), (.585, y, -.072)], .014, "LuzFria", n=8) for y in (-.038, .038)]; [m.box(s * .60 - .015, -.06, -.09, s * .60 + .015, .06, -.05, "Plastico", BR) for s in (-1, 1)]
@movel("SM_Movel_Trilho")                                            # trilho preto com quatro refletores virados para as paredes
def _(m, r):
    m.box(-1.0, -.018, -.45, 1.0, .018, -.42, "MetalPintado", PT); [m.tube([(x, 0, 0), (x, 0, -.42)], .004, "Plastico", PT, 5) for x in (-.8, .8)]
    for i, x in enumerate((-.75, -.25, .25, .75)): d = 1 if i % 2 else -1; m.tube([(x, 0, -.45), (x, 0, -.50)], .010, "MetalPintado", PT, 6); m.tube([(x, -d * .05, -.50), (x, d * .09, -.62)], .042, "MetalPintado", PT, 14); m.tube([(x, d * .088, -.6185), (x, d * .0915, -.6215)], .034, "LuzQuente", n=14)
@movel("SM_Movel_Plafon")                                            # disco de sobrepor
def _(m, r): m.lathe([(.17, 0), (.18, -.035), (.165, -.045)], "MetalPintado", BR, 26); m.lathe([(.165, -.043), (.09, -.052), (0, -.054)], "LuzFria", n=26)
@movel("SM_Movel_Campanula")                                         # refletor industrial, pendurado na trelica
def _(m, r): m.tube([(0, 0, 0), (0, 0, -.62)], .006, "Plastico", PT, 5); m.cyl(0, 0, -.80, -.62, .07, "MetalPintado", (.16, .20, .24), 16); m.lathe([(.23, -1.02), (.215, -.96), (.13, -.84), (.07, -.79)], "Aluminio", (.75, .76, .78), 26); m.lathe([(.215, -.975), (0, -.975)], "LuzFria", n=24)
@movel("SM_Movel_PainelLed")
def _(m, r): m.box(-.31, -.31, -.02, .31, .31, 0, "Aluminio", BR); m.face([(-.28, .28, -.022), (.28, .28, -.022), (.28, -.28, -.022), (-.28, -.28, -.022)], "LuzFria")
@movel("SM_Movel_CadeiraSalao")
def _(m, r): m.cyl(0, 0, 0, .04, .28, "Galvanizado", n=26); m.cyl(0, 0, .04, .42, .035, "Galvanizado", n=12); m.box(-.26, -.24, .42, .26, .26, .54, "Plastico", PT, .04); m.box(-.24, .20, .54, .24, .30, 1.02, "Plastico", PT, .04); [m.box(s * .30 - .035, -.2, .62, s * .30 + .035, .22, .68, "Plastico", PT, .02) or m.tube([(s * .28, .1, .48), (s * .30, .1, .63)], .014, "Galvanizado", n=8) for s in (-1, 1)]; m.box(-.2, -.46, .16, .2, -.3, .19, "Galvanizado", b=.01); m.tube([(0, -.1, .2), (0, -.4, .17)], .02, "Galvanizado", n=8)
@movel("SM_Movel_Espelho")                                           # encostado na parede em +Y
def _(m, r):
    m.box(-.5, .02, .78, .5, .06, 2.05, "Madeira", (.75, .66, .56), .008); m.face([(-.45, .018, .83), (.45, .018, .83), (.45, .018, 2.0), (-.45, .018, 2.0)], "Espelho"); m.box(-.55, -.26, .72, .55, .06, .78, "Granito", b=.008); [m.box(s * .475 - .012, .008, .86, s * .475 + .012, .02, 1.97, "LuzFria") for s in (-1, 1)]
    fila(m, r, -.5, -.1, -.12, .78, .2, .1, "frasco"); m.box(.12, -.18, .78, .34, -.12, .84, "Plastico", (.30, .05, .16), .02); m.tube([(.2, -.15, .84), (.2, -.15, .97)], .025, "Plastico", (.30, .05, .16), 10)
@movel("SM_Movel_Lavatorio")
def _(m, r): m.box(-.3, .1, .35, .3, .7, .62, "Plastico", BR, .05); m.lathe([(.05, .02), (.2, .06), (.26, .16), (.28, .2), (.24, .19), (.18, .1), (0, .06)], "Plastico", BR, 22, (0, .38, .62)); m.box(-.27, -.7, .38, .27, .05, .5, "Plastico", PT, .05); m.box(-.25, -.1, .5, .25, .1, .88, "Plastico", PT, .05); m.box(-.2, -.6, 0, .2, .55, .38, "Plastico", (.12, .12, .13), .02); m.tube([(0, .62, .66), (0, .62, .95), (0, .45, .95)], .014, "Galvanizado", n=8)
@movel("SM_Movel_Sofa")
def _(m, r): m.box(-.8, -.36, .12, .8, .36, .42, "Lona", (.32, .34, .33), .05); m.box(-.8, .16, .42, .8, .38, .82, "Lona", (.32, .34, .33), .06); [m.box(s * .84 - .08, -.36, .12, s * .84 + .08, .38, .60, "Lona", (.32, .34, .33), .05) for s in (-1, 1)]; [m.cyl(x, y, 0, .12, .02, "Madeira", n=8) for x in (-.72, .72) for y in (-.28, .28)]
@movel("SM_Movel_Hortifruti")
def _(m, r):
    m.box(-.9, -.5, 0, .9, .5, .5, "Madeira", (.70, .60, .50), .01)
    for j in range(2):
        for i in range(4):
            x0, y0, z = -.88 + i * .445, -.48 + j * .49, .52 + j * .16; m.box(x0, y0, z - .02 if not j else .5, x0 + .42, y0 + .46, z + .02, "Madeira", (.80, .70, .58)); [m.box(*b, "Madeira", (.80, .70, .58)) for b in ((x0, y0, z, x0 + .42, y0 + .015, z + .12), (x0, y0 + .445, z, x0 + .42, y0 + .46, z + .16), (x0, y0, z, x0 + .015, y0 + .46, z + .12), (x0 + .405, y0, z, x0 + .42, y0 + .46, z + .12))]; c = ((.75, .30, .02), (.55, .03, .02), (.20, .38, .05), (.70, .55, .06), (.45, .28, .12), (.10, .28, .05), (.70, .10, .03), (.55, .50, .10))[i + j * 4]
            for a in range(5):
                for b in range(5): q = .040 + r.uniform(-.004, .004); m.lathe([(0, -q), (q * .8, -q * .6), (q, 0), (q * .8, q * .6), (0, q)], "Plastico", tuple(v * r.uniform(.8, 1.15) for v in c), 8, (x0 + .06 + a * .075, y0 + .07 + b * .08, z + .075 + r.uniform(0, .035)))
@movel("SM_Movel_Quadro")
def _(m, r):
    m.box(-.45, -.03, -.32, .45, 0, .32, "Madeira", (.2, .16, .13), .008); m.face([(-.41, -.032, -.28), (.41, -.032, -.28), (.41, -.032, .28), (-.41, -.032, .28)], "Placa", (.45, .05, .03)); m.face([(-.41, -.033, -.28), (.1, -.033, -.28), (-.12, -.033, .28), (-.41, -.033, .28)], "Placa", (.75, .45, .06))
@movel("SM_Movel_Cesta")
def _(m, r):
    for i in range(5): m.box(-.21, -.15, .06 + i * .05, .21, .15, .26 + i * .05, "Plastico", (.55, .05, .04), .02, "t")
# ---------- surfe, pet shop, ferragens e restaurante
def camisa(m, x, z, w, h, c, faixa=None, y=0., esp=.018):
    """Camiseta de frente para -Y, no plano y."""
    P = [(-.27, 0), (.27, 0), (.28, .62), (.45, .52), (.52, .70), (.30, .95), (.13, 1), (.06, .955), (-.06, .955), (-.13, 1), (-.30, .95), (-.52, .70), (-.45, .52), (-.28, .62)]; q = [(x + a * w, z + b * h) for a, b in P]
    for i in ((0, 1, 2, 5, 6, 7, 8, 9, 10, 13), (2, 3, 4, 5), (10, 11, 12, 13)): m.face([(q[k][0], y - esp, q[k][1]) for k in i], "Lona", c); m.face([(q[k][0], y + esp, q[k][1]) for k in i[::-1]], "Lona", c)
    for a, b in zip(q, q[1:] + q[:1]): m.face([(a[0], y - esp, a[1]), (a[0], y + esp, a[1]), (b[0], y + esp, b[1]), (b[0], y - esp, b[1])][::-1], "Lona", tuple(v * .8 for v in c))
    if faixa: m.face([(x - .17 * w, y - esp - .001, z + .55 * h), (x + .17 * w, y - esp - .001, z + .55 * h), (x + .17 * w, y - esp - .001, z + .72 * h), (x - .17 * w, y - esp - .001, z + .72 * h)], "Lona", faixa)
@movel("SM_Movel_Arara")                                              # arara com camisetas em cabides, vistas de lado
def _(m, r):
    for s in (-1, 1): m.tube([(s * .72, 0, .04), (s * .72, 0, 1.52)], .016, "Galvanizado", n=10); m.tube([(s * .72, -.26, .04), (s * .72, .26, .04)], .018, "Galvanizado", n=8)
    m.tube([(-.74, 0, 1.52), (.74, 0, 1.52)], .014, "Galvanizado", n=10); x = -.64
    while x < .64:
        c = r.choice(TOM); h = r.uniform(.68, .78)
        for _ in range(r.randint(1, 3)):
            if x > .64: break
            k = Malha(); camisa(k, 0, 1.43 - h, .50, h, tuple(v * .85 for v in c), r.choice(TOM), 0, .010); m.add(k, (x, 0, 0), math.pi / 2 + r.uniform(-.06, .06)); m.tube([(x, 0, 1.43), (x, 0, 1.50), (x, .012, 1.535)], .003, "Galvanizado", n=5); x += .043
def prancha(m, r, h, c, d):
    """Prancha em pe: contorno, espessura, longarina, faixas e quilhas."""
    n = 15; L = [(i / (n - 1), .255 * math.sin(math.pi * min(1, .06 + i / (n - 1) * .97)) ** .62) for i in range(n)]; T = lambda t: .008 + .030 * math.sin(math.pi * min(1, .05 + t * .95)) ** .6; Y = lambda t: -.10 * max(0, t - .72) ** 1.5 * 3
    for (a, wa), (b, wb) in zip(L, L[1:]):
        cor = d if .30 < a < .42 or .46 < a < .50 else c
        for s in (-1, 1):
            f = [(-wa * .8, Y(a) + s * T(a), a * h), (wa * .8, Y(a) + s * T(a), a * h), (wb * .8, Y(b) + s * T(b), b * h), (-wb * .8, Y(b) + s * T(b), b * h)]; m.face(f if s < 0 else f[::-1], "Vidrado", cor, smooth=True)
            for e in (-1, 1): f = [(e * wa * .8, Y(a) + s * T(a), a * h), (e * wa, Y(a), a * h), (e * wb, Y(b), b * h), (e * wb * .8, Y(b) + s * T(b), b * h)]; m.face(f if s * e < 0 else f[::-1], "Vidrado", cor, smooth=True)
    m.box(-.004, -.043, h * .12, .004, -.036, h * .7, "Madeira", (.7, .5, .3)); [m.face([(x, .03, h * .07), (x, .03, h * .13), (x, .13, h * .06)][::k], "Plastico", PT) for x in (-.09, 0, .09) for k in (1, -1)]
@movel("SM_Movel_Pranchas")
def _(m, r):
    m.box(-1., .10, 0, 1., .30, .12, "Madeira", (.55, .42, .30), .01); m.box(-1., .24, 1.1, 1., .30, 1.2, "Madeira", (.55, .42, .30), .006)
    for i, (h, c, d) in enumerate(((1.95, BR, (.05, .30, .55)), (2.2, (.80, .62, .30), (.55, .08, .05)), (1.85, (.10, .42, .45), BR), (2.05, BR, (.85, .35, .05)), (1.9, (.70, .12, .08), BR))): k = Malha(); prancha(k, r, h, c, d); m.add(k, (-.78 + i * .39, .10, .12), r.uniform(-.08, .08))
def tenis(m, x, y, z, c, s=1.):
    """Tenis de perfil (bico para +X) sobre a prateleira."""
    P = [(-.13, .02), (-.135, .085), (-.10, .095), (-.055, .078), (.01, .062), (.07, .046), (.115, .040), (.135, .02)]; w = .042
    for e in (-1, 1): f = [(x + s * a, y + e * w * (.86 if b > .05 else 1), z + b) for a, b in P]; m.face(f if e > 0 else f[::-1], "Lona", c, smooth=True)
    for (a, b), (d, g) in zip(P, P[1:]): u, v = (w * (.86 if k > .05 else 1) for k in (b, g)); m.face([(x + s * a, y - u, z + b), (x + s * d, y - v, z + g), (x + s * d, y + v, z + g), (x + s * a, y + u, z + b)][::1 if s > 0 else -1], "Lona", c if a > -.08 or a < -.11 else PT, smooth=True)
    m.box(x - .14, y - .046, z, x + .14, y + .046, z + .024, "Plastico", BR, .008); [m.box(x + s * (.0 + .022 * i) - .004, y - .026, z + .066 - .006 * i, x + s * (.0 + .022 * i) + .004, y + .026, z + .071 - .006 * i, "Plastico", BR) for i in range(3)]
@movel("SM_Movel_Tenis")
def _(m, r):
    m.box(-.6, .17, 0, .6, .21, 2.2, "Madeira", (.62, .52, .42))
    for i in range(6):
        z = .3 + i * .31; m.box(-.6, -.12, z, .6, .19, z + .022, "Madeira", (.80, .72, .62), .004); m.box(-.58, .15, z + .27, .58, .17, z + .285, "LuzQuente")
        for j in range(3): c = r.choice(TOM); [tenis(m, -.39 + j * .39, -.04 + e * .11, z + .022, c, 1 if e else -1) for e in (0, 1)]
@movel("SM_Movel_MesaCamisas")
def _(m, r):
    m.box(-.8, -.5, .72, .8, .5, .77, "Madeira", (.62, .48, .36), .008); [m.box(a - .03, b - .03, 0, a + .03, b + .03, .72, "MetalPintado", PT) for a in (-.74, .74) for b in (-.44, .44)]; m.box(-.76, -.46, .22, .76, .46, .25, "Madeira", (.62, .48, .36))
    for i in range(5):
        for j in range(3):
            c = r.choice(TOM)
            for k in range(r.randint(3, 7)): t = tuple(min(1, v * (1 if k % 2 else 1.18)) for v in c); m.box(-.76 + i * .31 + r.uniform(-.004, .004), -.46 + j * .32, .77 + k * .019, -.50 + i * .31, -.18 + j * .32, .787 + k * .019, "Lona", t, .007)
@movel("SM_Movel_Manequim")
def _(m, r):
    m.lathe([(0, 0), (.17, 0), (.17, .015), (0, .025)], "Galvanizado", n=22); m.cyl(0, 0, .02, .82, .014, "Galvanizado", n=8); c = (.05, .22, .36)
    for (a, wa, da), (b, wb, db) in zip(((.80, .155, .10), (.95, .175, .115), (1.10, .145, .095), (1.30, .185, .12), (1.42, .20, .10)), ((.95, .175, .115), (1.10, .145, .095), (1.30, .185, .12), (1.42, .20, .10), (1.50, .07, .06))):
        for i in range(18): u, v = 2 * math.pi * i / 18, 2 * math.pi * (i + 1) / 18; m.face([(wa * math.cos(u), da * math.sin(u), a), (wa * math.cos(v), da * math.sin(v), a), (wb * math.cos(v), db * math.sin(v), b), (wb * math.cos(u), db * math.sin(u), b)], "Lona", c, smooth=True)
    [m.tube([(s * .17, 0, 1.42), (s * .24, 0, 1.24)], .055, "Lona", c, 12) for s in (-1, 1)]; m.lathe([(.055, 1.49), (.05, 1.58), (0, 1.60)], "Plastico", BR, 16)
def saco(m, x, y, z, w, d, h, c): pacote(m, x, y, z, w, d, h, c)
# ---------- loja de roupas, salas de mobiliario e materiais de construcao; tudo generico e sem marca
JEANS = [(.055, .11, .23), (.10, .17, .32), (.025, .045, .10), (.20, .29, .42), (.04, .04, .05)]
def corpo_manequim(m, blusa, calca, passo=.0):
    """manequim de corpo inteiro: pernas, quadril, tronco, bracos e cabeca lisa"""
    E = lambda Z, mat, c, at=(0, 0): [m.face([(at[0] + a * math.cos(u), at[1] + b * math.sin(u), z0), (at[0] + a * math.cos(v), at[1] + b * math.sin(v), z0), (at[0] + p * math.cos(v), at[1] + q * math.sin(v), z1), (at[0] + p * math.cos(u), at[1] + q * math.sin(u), z1)], mat, c, smooth=True) for (z0, a, b), (z1, p, q) in zip(Z, Z[1:]) for i in range(16) for u, v in ((math.pi * i / 8, math.pi * (i + 1) / 8),)]
    pele = (.78, .74, .68); m.lathe([(0, 0), (.20, 0), (.20, .012), (0, .02)], "Galvanizado", n=22)
    for s in (-1, 1):
        x = .088 * s; m.tube([(x * 1.15, -.02 + s * passo, .03), (x, s * passo * .5, .46), (x * .95, 0, .90)], .062, "Lona", calca, 14, True, .088); m.box(x * 1.15 - .045, -.17 + s * passo, .015, x * 1.15 + .045, .07 + s * passo, .085, "Lona", PT, .02); m.tube([(x * 1.2 + .055 * s, -.015, .10), (x + .078 * s, 0, .86)], .004, "Lona", tuple(v * 1.6 for v in calca), 4)
        m.tube([(s * .175, 0, 1.40), (s * .235, .01, 1.17)], .052, "Lona", blusa, 12, True, .046); m.tube([(s * .235, .01, 1.18), (s * .245, -.05, .93)], .036, "Plastico", pele, 10, True, .026); m.lathe([(0, 0), (.024, .02), (.028, .06), (0, .09)], "Plastico", pele, 8, (s * .246, -.055, .85))
    E([(.84, .165, .115), (.96, .170, .118)], "Lona", calca); m.box(-.172, -.121, .945, .172, .121, .972, "Lona", (.10, .06, .03), .02)
    E([(.93, .168, .118), (1.08, .150, .102), (1.26, .180, .118), (1.38, .188, .105), (1.45, .11, .075), (1.465, .062, .058)], "Lona", blusa); m.lathe([(.052, 1.45), (.046, 1.52), (.066, 1.57), (.080, 1.64), (.074, 1.71), (.040, 1.765), (0, 1.775)], "Plastico", pele, 16)
for _n, (_b, _c, _p) in dict(A=((.62, .10, .08), JEANS[0], .05), B=((.84, .82, .76), JEANS[3], -.05), C=((.05, .18, .30), JEANS[4], .03), D=((.62, .44, .07), JEANS[1], .0)).items():
    @movel(f"SM_Movel_Manequim{_n}")
    def _(m, r, b=_b, c=_c, p=_p): corpo_manequim(m, b, c, p)
@movel("SM_Movel_JeansParede")                                       # nichos com calcas dobradas e uma fileira pendurada embaixo
def _(m, r):
    m.box(-.6, .17, 0, .6, .21, 2.3, "Madeira", (.70, .66, .58)); [m.box(x - .012, -.18, 0, x + .012, .19, 2.3, "Madeira", (.80, .76, .68)) for x in (-.6, -.2, .2, .6)]
    for i in range(4):
        z = 1.06 + i * .31; m.box(-.6, -.18, z, .6, .19, z + .02, "Madeira", (.80, .76, .68))
        for j in range(3):
            c = JEANS[(i + j * 2) % 5]
            for k in range(r.randint(4, 6)): t = tuple(v * (1 if k % 2 else 1.25) for v in c); x = -.4 + j * .4; m.box(x - .16, -.16 + r.uniform(0, .008), z + .02 + k * .036, x + .16, .14, z + .054 + k * .036, "Lona", t, .012); m.box(x - .05, -.166, z + .03 + k * .036, x + .05, -.158, z + .044 + k * .036, "Lona", (.34, .20, .10))
    m.tube([(-.58, -.03, .97), (.58, -.03, .97)], .012, "Galvanizado", n=8); x = -.53
    while x < .54:
        c = JEANS[r.randrange(5)]
        for _ in range(r.randint(2, 4)):
            if x < .55: m.box(x - .014, -.17, .14, x + .014, .11, .92, "Lona", c, .008); m.tube([(x, -.03, .92), (x, -.03, .985)], .003, "Galvanizado", n=4); x += .036
@movel("SM_Movel_Provador")
def _(m, r):
    c = (.86, .84, .80); m.box(-.55, .50, 0, .55, .54, 2.2, "Pintura", c); [m.box(s * .55 - .02, -.5, 0, s * .55 + .02, .54, 2.2, "Pintura", c) for s in (-1, 1)]; m.box(-.57, -.52, 2.12, .57, -.48, 2.24, "Madeira", (.60, .48, .36)); m.tube([(-.55, -.46, 2.08), (.55, -.46, 2.08)], .012, "Galvanizado", n=8); m.box(-.30, .485, .35, .30, .498, 1.95, "Espelho"); m.box(-.42, .20, .42, .42, .48, .47, "Madeira", (.60, .48, .36))
    n = 22; P = [(-.53 + .62 * i / n, -.46 + .030 * math.sin(i * 1.9)) for i in range(n + 1)]; [(m.face([(*a, .12), (*b, .12), (*b, 2.06), (*a, 2.06)], "Lona", (.07, .14, .34), smooth=True), m.face([(*b, .12), (*a, .12), (*a, 2.06), (*b, 2.06)], "Lona", (.07, .14, .34), smooth=True)) for a, b in zip(P, P[1:])]
def almofada(m, x, y, z, w, h, c, inc=.0): k = Malha(); k.box(-w / 2, -.06, 0, w / 2, .06, h, "Lona", c, .05); m.add(k, (x, y, z), inc)
@movel("SM_Movel_SalaEstar")                                          # tapete, sofa de tres lugares, mesa de centro e luminaria
def _(m, r):
    m.box(-1.35, -1.25, .004, 1.35, .75, .016, "Lona", (.52, .47, .40)); [m.box(-1.28, y, .016, 1.28, y + .05, .018, "Lona", (.24, .20, .17)) for y in (-1.15, .60)]; c = (.36, .37, .36)
    m.box(-1.05, .02, .13, 1.05, .82, .32, "Lona", c, .03); m.box(-1.05, .62, .30, 1.05, .86, .84, "Lona", c, .07); [m.box(s * 1.13 - .11, .02, .13, s * 1.13 + .11, .86, .62, "Lona", c, .06) for s in (-1, 1)]; [m.box(-1.0 + i * .67, .04, .32, -.34 + i * .67, .64, .47, "Lona", tuple(v * 1.12 for v in c), .055) for i in range(3)]; [m.cyl(x, y, 0, .13, .022, "Madeira", (.45, .32, .22), 8) for x in (-1.1, 1.1) for y in (.1, .78)]
    almofada(m, -.78, .55, .46, .42, .40, (.62, .30, .07), .12); almofada(m, .74, .55, .46, .42, .40, (.07, .22, .26), -.14); m.box(-.55, -.85, .30, .55, -.30, .345, "Madeira", (.62, .46, .32), .012); [m.tube([(x, y, 0), (x * .9, -.575 + (y + .575) * .85, .30)], .016, "MetalPintado", PT, 8) for x in (-.48, .48) for y in (-.79, -.36)]; m.box(-.30, -.68, .345, .02, -.46, .372, "Plastico", (.80, .78, .72), .004); m.lathe([(0, 0), (.055, 0), (.075, .08), (.045, .17), (.05, .19), (0, .19)], "Vidrado", (.12, .28, .30), 16, (.30, -.55, .345))
    m.cyl(1.52, .62, 0, .03, .15, "MetalPintado", PT, 18); m.cyl(1.52, .62, .03, 1.42, .012, "MetalPintado", PT, 8); m.lathe([(.20, 1.36), (.15, 1.66)], "LuzQuente", (1, 1, 1), 20, (1.52, .62, 0))
@movel("SM_Movel_SalaJantar")
def _(m, r):
    t = (.46, .30, .19); m.box(-.82, -.45, .72, .82, .45, .76, "Madeira", t, .012); [m.tube([(s * .28, y, .72), (s * .55, y * 1.2, 0)], .024, "MetalPintado", PT, 8) for s in (-1, 1) for y in (-.28, .28)]; m.lathe([(0, 0), (.07, 0), (.15, .06), (.16, .07), (.06, .018), (0, .015)], "Vidrado", (.80, .78, .72), 20, (0, 0, .76)); [m.lathe([(0, -.036), (.033, -.02), (.037, 0), (.03, .025), (0, .034)], "Plastico", c, 10, (x, y, .83)) for x, y, c in ((.04, .02, (.62, .08, .04)), (-.04, .03, (.70, .46, .05)), (0, -.05, (.30, .42, .08)))]
    for x, y, g in ((-.42, -.72, 0), (.42, -.72, 0), (-.42, .72, math.pi), (.42, .72, math.pi)): k = Malha(); c = (.66, .60, .50); k.box(-.23, -.22, .40, .23, .22, .48, "Lona", c, .035); k.box(-.22, -.27, .52, .22, -.20, .98, "Lona", c, .035); [k.tube([(a, b, .41), (a * 1.08, b * 1.1, 0)], .015, "Madeira", t, 8) for a in (-.19, .19) for b in (-.19, .19)]; [k.tube([(a, -.20, .42), (a, -.245, .56)], .014, "Madeira", t, 8) for a in (-.16, .16)]; m.add(k, (x, y, 0), g)
@movel("SM_Movel_PainelTV")
def _(m, r):
    m.box(-.95, .14, .55, .95, .18, 2.05, "Madeira", (.54, .38, .26)); [m.box(-.95 + i * .19 - .003, .136, .55, -.95 + i * .19 + .003, .141, 2.05, "Escuro") for i in range(1, 10)]; m.box(-.95, -.24, .20, .95, .18, .50, "Madeira", (.84, .82, .77), .008); [m.box(-.9 + i * .61, -.247, .23, -.33 + i * .61, -.24, .47, "Madeira", (.92, .90, .85), .003) for i in range(3)]; m.box(-.58, .10, 1.02, .58, .14, 1.70, "Plastico", (.012, .012, .014), .004); m.face([(-.56, .098, 1.04), (.56, .098, 1.04), (.56, .098, 1.68), (-.56, .098, 1.68)], "VidroAuto"); [m.box(x, -.12, .50, x + .05 + .02 * i, .02, .66 + .03 * i, "Plastico", c, .003) for i, (x, c) in enumerate(((.62, (.55, .12, .06)), (.68, (.08, .20, .24)), (.75, (.78, .74, .64))))]
@movel("SM_Movel_Pisos")                                              # mostruario de pisos: placas inclinadas e pilha de caixas
def _(m, r):
    [m.box(s * .6 - .02, -.18, 0, s * .6 + .02, .2, 2.1, "MetalPintado", (.12, .12, .13)) for s in (-1, 1)]; C = [(.70, .64, .54), (.34, .32, .30), (.80, .78, .74), (.50, .36, .24), (.62, .58, .52), (.16, .17, .18)]
    for i in range(3):
        for j in range(2):
            c = C[i * 2 + j]; x0, z0 = -.56 + j * .57, .52 + i * .53; q = [(x0, -.16 + .02, z0), (x0 + .54, -.14, z0), (x0 + .54, .10, z0 + .48), (x0, .10, z0 + .48)]; m.face(q, "Porcelanato", c); m.face(q[::-1], "Concreto"); [m.face([(q[0][0] + a, q[0][1] - .001 + .24 * f, z0 + .48 * f), (q[0][0] + a + .003, q[0][1] - .001 + .24 * f, z0 + .48 * f), (q[0][0] + a + .003, q[0][1] - .001 + .24 * (f + .5), z0 + .48 * (f + .5)), (q[0][0] + a, q[0][1] - .001 + .24 * (f + .5), z0 + .48 * (f + .5))], "Escuro") for a in (.268,) for f in (0, .5)]
    for k in range(4): m.box(-.55, -.2, .01 + k * .11, .0, .18, .115 + k * .11, "Plastico", (.56, .42, .28), .004); m.box(.03, -.2, .01 + k * .11, .55, .18, .115 + k * .11, "Plastico", (.60, .46, .31), .004); m.box(-.4, -.203, .04 + k * .11, -.15, -.2, .09 + k * .11, "Placa", (.86, .30, .05))
@movel("SM_Movel_Hidraulica")                                         # tubos em pe, conexoes em caixas e torneiras em painel
def _(m, r):
    m.box(-.6, .16, 0, .6, .2, 2.1, "MetalPintado", (.82, .82, .80)); m.box(-.6, -.18, 0, .6, .16, .10, "MetalPintado", CZ)
    for i in range(13): q = (.025, .02, .032)[i % 3]; m.cyl(-.55 + i * .042, .02 + .05 * (i % 3), .10, 1.95, q, "Plastico", ((.50, .27, .11), (.84, .84, .82))[i // 7], 10)
    for i in range(4):
        z = .16 + i * .24; m.box(.02, -.16, z, .58, .14, z + .015, "MetalPintado", CZ)
        for j in range(3): c = ((.05, .20, .50), (.62, .05, .04), (.72, .55, .04))[(i + j) % 3]; x = .03 + j * .185; m.box(x, -.16, z + .015, x + .17, .10, z + .13, "Plastico", c, .01); [m.cyl(x + .035 + .03 * a, -.10 + .05 * b, z + .12, z + .155, .012, "Plastico", (.50, .27, .11) if j else (.84, .84, .82), 8) for a in range(4) for b in range(3)]
    for i in range(3):
        for j in range(3): x, z = .10 + j * .19, 1.24 + i * .28; m.tube([(x, .16, z), (x, .06, z), (x, .02, z + .05), (x, -.03, z + .03)], .012, "Galvanizado", n=9); m.box(x - .035, .05, z + .015, x + .035, .065, z + .03, "Galvanizado", b=.004); m.lathe([(0, 0), (.026, 0), (.026, .006), (0, .008)], "Galvanizado", (1, 1, 1), 12, (x, .15, z - .003))
@movel("SM_Movel_CarroPrancha")                                       # carrinho de carga da loja
def _(m, r):
    m.box(-.38, -.62, .20, .38, .62, .235, "Madeira", (.62, .48, .34), .006); [m.tube([(x, .60, .22), (x, .66, .98)], .017, "MetalPintado", (.80, .28, .05), 10) for x in (-.33, .33)]; [m.tube([(-.33, .60 + .06 * (z - .22) / .76, z), (.33, .60 + .06 * (z - .22) / .76, z)], .014, "MetalPintado", (.80, .28, .05), 8) for z in (.60, .98)]
    for x in (-.30, .30):
        for y in (-.48, .48): k = Malha(); k.tube([(-.02, 0, 0), (.02, 0, 0)], .075, "Borracha", (.03, .03, .03), 16); m.add(k, (x, y, .075)); m.box(x - .03, y - .03, .14, x + .03, y + .03, .20, "Galvanizado")
@movel("SM_Movel_Mostruario")                                         # coluna baixa com um unico objeto para examinar
def _(m, r): m.box(-.20, -.20, 0, .20, .20, .88, "Madeira", (.80, .76, .68), .008); m.box(-.22, -.22, .88, .22, .22, .91, "Madeira", (.60, .48, .36), .006); m.box(-.17, -.203, .52, .17, -.20, .70, "Placa", (.09, .16, .22)); m.text("EXAMINAR", .28, .05, (0, -.2045, .62), 0., "Placa", BR, .001)
@movel("SM_Movel_Obj_Lata")
def _(m, r): m.lathe([(0, 0), (.085, 0), (.085, .19), (.080, .20), (.072, .195), (0, .195)], "Galvanizado", (1, 1, 1), 26); m.lathe([(.0856, .025), (.0856, .165)], "Placa", BR, 26); m.lathe([(.0862, .06), (.0862, .12)], "Placa", (.80, .24, .04), 26); m.tube([(.086 * math.cos(t), .012, .17 + .085 * math.sin(t)) for t in (k * math.pi / 10 for k in range(11))], .0025, "Galvanizado", n=5)
@movel("SM_Movel_Obj_Tenis")
def _(m, r): tenis(m, 0, 0, 0, (.08, .20, .45), 1)
@movel("SM_Movel_Obj_Caixa")
def _(m, r): m.box(-.055, -.025, 0, .055, .025, .15, "Placa", BR, .002); m.box(-.0555, -.0255, .10, .0555, .0255, .13, "Placa", (.05, .35, .55), .001); m.box(-.0555, -.0255, .02, .0555, .0255, .035, "Placa", (.70, .72, .72), .001)
@movel("SM_Movel_Obj_Bola")
def _(m, r): [m.lathe([(.075 * math.sin(a), .075 - .075 * math.cos(a)) for a in (math.pi * (i / 3 + j / 12) for j in range(5))], "Borracha", ((.75, .08, .05), BR, (.05, .20, .55))[i], 26) for i in range(3)]
@movel("SM_Movel_Obj_Vaso")
def _(m, r): m.lathe([(0, 0), (.055, 0), (.095, .07), (.10, .13), (.055, .22), (.045, .27), (.058, .30), (.050, .30), (.038, .27), (0, .26)], "Vidrado", (.08, .24, .30), 30); m.lathe([(.0985, .10), (.1012, .13), (.096, .155)], "Vidrado", (.80, .72, .55), 30)
@movel("SM_Movel_Obj_Pote")
def _(m, r): m.lathe([(0, 0), (.042, 0), (.046, .01), (.046, .10), (.040, .115), (0, .115)], "Vidrado", (.55, .20, .05), 24); m.lathe([(.042, .112), (.042, .135), (0, .137)], "MetalPintado", (.75, .62, .15), 24); m.lathe([(.0466, .025), (.0466, .085)], "Placa", BR, 24)
@movel("SM_Movel_Racao")
def _(m, r):
    for s in (-1, 1): m.box(s * .6 - .02, -.3, 0, s * .6 + .02, .3, 2.0, "MetalPintado", (.10, .22, .45), .003)
    for i, z in enumerate((.1, .78, 1.42)):
        m.box(-.6, -.3, z, .6, .3, z + .04, "MetalPintado", (.75, .30, .05), .004); x = -.56
        while x < .4: w = (.36, .28, .22)[i]; c = r.choice(TOM); [saco(m, x + w / 2, -.28 + k * .2, z + .04, w * .95, .19, (.60, .50, .40)[i] * r.uniform(.94, 1), c) for k in range(2)]; x += w + .01
@movel("SM_Movel_Caminhas")
def _(m, r):
    for i, (z, q, c) in enumerate(((0, .42, (.30, .34, .42)), (.18, .36, (.55, .30, .22)), (.34, .30, (.55, .52, .46)))): m.lathe([(0, .05), (q * .72, .05), (q * .8, .17), (q * .92, .18), (q, .1), (q * .95, 0), (0, 0)], "Lona", c, 26, (0, 0, z))
    for i in range(4): m.lathe([(0, 0), (.09, 0), (.11, .05), (.10, .06), (.085, .02), (0, .02)], "Galvanizado", (1, 1, 1), 16, (.62, -.2, i * .025))
@movel("SM_Movel_Ferramentas")                                        # painel perfurado com ferramentas penduradas
def _(m, r):
    m.box(-.6, .0, .5, .6, .04, 2.2, "MetalPintado", (.16, .18, .20)); m.box(-.6, -.32, 0, .6, .04, .5, "MetalPintado", (.55, .08, .05), .01); F = -.02
    for i in range(6): x = -.5 + i * .2; m.tube([(x, F, 1.78), (x, F, 2.05)], .014, "Madeira", (.75, .55, .32), 8); m.box(x - .055, F - .015, 2.03, x + .055, F + .015, 2.075, "Galvanizado", (.6, .6, .62), .006)
    for i in range(10): x = -.52 + i * .115; c = r.choice(((.75, .06, .04), (.80, .55, .03), (.05, .2, .5))); m.tube([(x, F, 1.60), (x, F, 1.69)], .015, "Plastico", c, 8); m.tube([(x, F, 1.42), (x, F, 1.60)], .004, "Galvanizado", n=6)
    for i in range(3): x = -.4 + i * .4; m.face([(x - .16, F, 1.10), (x + .12, F, 1.20), (x + .12, F, 1.26), (x - .16, F, 1.24)], "Galvanizado", (.8, .8, .8)); m.box(x - .24, F - .012, 1.10, x - .15, F + .012, 1.25, "Plastico", (.80, .30, .03), .01)
    for i in range(5): x = -.48 + i * .24; m.lathe([(.05, 0), (.085, 0), (.085, .04), (.05, .04)], "Plastico", r.choice(TOM), 16, (x, -.07, .86)); m.box(x - .07, -.03, .62, x + .07, .0, .80, "Plastico", r.choice(TOM), .006)
    for i in range(4):
        for j in range(3): m.box(-.56 + i * .285, -.31 + j * .11, .5, -.30 + i * .285, -.21 + j * .11, .56, "Plastico", (.05, .20, .50) if (i + j) % 2 else (.75, .5, .04), .004, "t"); [m.box(-.54 + i * .285 + k * .04, -.29 + j * .11, .51, -.52 + i * .285 + k * .04, -.23 + j * .11, .55, "Galvanizado", (.7, .66, .5)) for k in range(6)]
@movel("SM_Movel_Tintas")
def _(m, r):
    for s in (-1, 1): m.box(s * .6 - .015, -.18, 0, s * .6 + .015, .2, 2.0, "MetalPintado", CZ, .003)
    m.box(-.6, .18, 0, .6, .2, 2.0, "MetalPintado", CZ)
    for i in range(5):
        z = .1 + i * .38; q, h = ((.115, .25) if i < 2 else (.082, .19)); m.box(-.6, -.18, z, .6, .19, z + .02, "MetalPintado", CZ, .003); n = int(1.14 / (2 * q + .01))
        for k in range(n):
            c = r.choice(TOM); x = -.57 + (k + .5) * 1.14 / n; m.lathe([(0, 0), (q, 0), (q, h), (q * .96, h + .012), (q * .86, h + .004), (0, h + .004)], "Galvanizado", (1, 1, 1), 18, (x, -.04, z + .02)); m.lathe([(q * 1.006, h * .12), (q * 1.006, h * .88)], "Placa", BR, 18, (x, -.04, z + .02)); m.lathe([(q * 1.012, h * .30), (q * 1.012, h * .62)], "Placa", c, 18, (x, -.04, z + .02))
@movel("SM_Movel_Sacaria")
def _(m, r):
    m.box(-.6, -.5, 0, .6, .5, .12, "Madeira", (.70, .58, .42))
    for k in range(5):
        for a in range(2): y = -.25 + a * .5; m.box(-.55 + r.uniform(-.02, .02), y - .24, .12 + k * .13, .55, y + .24, .245 + k * .13, "Lona", (.62, .58, .50) if k % 2 else (.70, .67, .60), .05); m.box(-.2, y - .243, .15 + k * .13, .2, y - .238, .22 + k * .13, "Placa", (.05, .20, .45))
@movel("SM_Movel_Buffet")
def _(m, r):
    m.box(-1.5, -.42, 0, 1.5, .42, .82, "Madeira", (.55, .42, .32), .01); m.box(-1.55, -.62, .80, 1.55, .47, .86, "Granito", b=.01); [m.tube([(x, 0, .86), (x, 0, 1.42)], .016, "Galvanizado", n=8) for x in (-1.45, 1.45)]; m.box(-1.5, -.32, 1.40, 1.5, .32, 1.43, "Aluminio"); m.box(-1.45, -.05, 1.375, 1.45, .05, 1.40, "LuzQuente")
    C = ((.86, .84, .76), (.16, .06, .03), (.62, .34, .08), (.12, .32, .06), (.60, .08, .03), (.78, .60, .22), (.45, .22, .10), (.80, .74, .30), (.22, .40, .10), (.55, .28, .12))
    for i in range(5):
        for j in range(2):
            x, y, c = -1.16 + i * .58, -.19 + j * .40, C[i * 2 + j]; m.box(x - .26, y - .17, .855, x + .26, y + .17, .875, "Galvanizado", b=.004); m.box(x - .23, y - .14, .84, x + .23, y + .14, .880, "Plastico", tuple(v * .7 for v in c))
            for _ in range(46): q = r.uniform(.016, .034); m.lathe([(q, 0), (q * .8, q * .5), (0, q * .7)], "Plastico", tuple(min(1, v * r.uniform(.75, 1.25)) for v in c), 6, (x + r.uniform(-.2, .2), y + r.uniform(-.115, .115), .878))
            m.tube([(x + .1, y - .05, .90), (x + .22, y - .22, .96)], .007, "Galvanizado", n=6)
    [m.lathe([(0, 0), (.06, 0), (.125, .015), (.118, .02), (0, .008)], "Vidrado", (.86, .86, .84), 22, (-1.35, -.52, .86 + k * .012)) for k in range(12)]
@movel("SM_Movel_MesaRest")
def _(m, r):
    m.box(-.6, -.38, .72, .6, .38, .75, "Madeira", (.72, .60, .46), .008); [m.box(a - .02, b - .02, 0, a + .02, b + .02, .72, "MetalPintado", PT) for a in (-.55, .55) for b in (-.33, .33)]
    for x, y, g in ((-.3, -.62, 0), (.3, -.62, 0), (-.3, .62, math.pi), (.3, .62, math.pi)):
        k = Malha(); k.box(-.2, -.2, .43, .2, .2, .46, "Madeira", (.62, .48, .36), .008); k.box(-.2, -.21, .62, .2, -.185, .86, "Madeira", (.62, .48, .36), .008); [k.tube([(a, b, .43), (a, b * 1.1, 0)], .012, "MetalPintado", PT, 7) for a in (-.17, .17) for b in (-.17, .17)]; [k.tube([(a, -.19, .44), (a, -.2, .86)], .012, "MetalPintado", PT, 7) for a in (-.17, .17)]; m.add(k, (x, y, 0), g)
        s = 1 if y > 0 else -1; m.lathe([(0, 0), (.06, 0), (.115, .014), (.11, .019), (0, .007)], "Vidrado", BR, 20, (x, s * .22, .75)); m.box(x - .16, s * .22 - .09, .75, x - .148, s * .22 + .09, .754, "Galvanizado"); m.box(x + .148, s * .22 - .09, .75, x + .16, s * .22 + .09, .754, "Galvanizado")
    m.box(-.05, -.04, .75, .05, .04, .87, "MetalPintado", IN, .006); [m.lathe([(0, 0), (.022, 0), (.02, .09), (.008, .12), (0, .13)], "Vidrado", c, 10, (x, .02, .75)) for x, c in ((.12, (.5, .3, .05)), (.17, (.75, .74, .7)))]
@movel("SM_Movel_Sombra")                                            # guarda-sol e cadeira de praia, vitrine
def _(m, r):
    m.tube([(0, 0, 0), (0, 0, 2.05)], .018, "Aluminio", n=10)
    for i in range(8): a, b = i * math.pi / 4, (i + 1) * math.pi / 4; c = (.80, .12, .06) if i % 2 else BR; f = [(0, 0, 2.05), (.85 * math.cos(a), .85 * math.sin(a), 1.72), (.85 * math.cos(b), .85 * math.sin(b), 1.72)]; m.face(f, "Lona", c); m.face(f[::-1], "Lona", tuple(v * .7 for v in c))
# ---------- bicicleta (frente em +X, origem no chao sob o movimento central), paraciclo e detalhes de portao
RAIO, X_TRAS, X_FRENTE, MC = .335, -.455, .610, .285                      # raio da roda, eixos e altura do movimento central
@movel("SM_Bike_Quadro")
def _(m, r):
    c = (1, 1, 1); q = "PinturaAuto"; mc, se, di = (0, 0, MC), (-.175, 0, .76), (.425, 0, .80); dt = (.452, 0, .69)
    for a, b, k in ((mc, se, .017), (se, di, .017), (mc, dt, .021)): m.tube([a, b], k, q, c, 12)
    m.tube([dt, di], .023, q, c, 14)
    for s in (-1, 1): m.tube([(0, s * .035, MC), (X_TRAS, s * .062, RAIO)], .0105, q, c, 8); m.tube([(-.170, s * .022, .74), (X_TRAS, s * .062, RAIO)], .009, q, c, 8)
    m.tube([se, (-.207, 0, .90)], .0135, "Galvanizado", n=10); m.tube([(0, -.05, MC), (0, .05, MC)], .024, "Galvanizado", n=14)
    P = [(-.345, .075), (-.33, .088), (-.26, .080), (-.19, .045), (-.12, .020), (-.075, .012)]                                                          # selim
    for (a, w), (b, v) in zip(P, P[1:]):
        m.face([(a, -w, .945), (b, -v, .945), (b, v, .945), (a, w, .945)], "Borracha", (.05, .05, .055), smooth=True); m.face([(a, -w, .90), (b, -v, .915), (b, -v, .945), (a, -w, .945)], "Borracha", (.05, .05, .055), smooth=True); m.face([(b, v, .915), (a, w, .90), (a, w, .945), (b, v, .945)], "Borracha", (.05, .05, .055), smooth=True)
    m.face([(-.345, .075, .90), (-.345, -.075, .90), (-.345, -.075, .945), (-.345, .075, .945)], "Borracha", (.05, .05, .055))
    for a, b in (((0, -.045, MC + .092), (X_TRAS, -.045, RAIO + .036)), ((0, -.045, MC - .092), (X_TRAS, -.045, RAIO - .036))): m.tube([a, b], .0045, "Galvanizado", (.35, .34, .33), 5)   # corrente
    n = 14
    for i in range(n):                                                # paralama
        a, b = (math.radians(15 + 165 * k / n) for k in (i, i + 1)); k = RAIO + .028; A, B = ((X_TRAS + k * math.cos(t), RAIO + k * math.sin(t)) for t in (a, b)); f = [(A[0], -.028, A[1]), (A[0], .028, A[1]), (B[0], .028, B[1]), (B[0], -.028, B[1])]; m.face(f, "Plastico", PT, smooth=True); m.face(f[::-1], "Plastico", PT, smooth=True)
    for s in (-1, 1): m.tube([(-.21, s * .05, .735), (-.68, s * .065, .735)], .006, "MetalPintado", PT, 6); m.tube([(-.60, s * .062, .735), (X_TRAS, s * .066, RAIO)], .005, "MetalPintado", PT, 6)
    [m.tube([(x, -.065, .735), (x, .065, .735)], .005, "MetalPintado", PT, 6) for x in (-.68, -.55, -.42, -.29)]; m.box(-.705, -.035, .69, -.69, .035, .735, "Lanterna", (.7, .03, .02), .004)
@movel("SM_Bike_Garfo")                                                 # origem na caixa de direcao (0.44, 0, 0.75)
def _(m, r):
    c = (1, 1, 1); o = (.44, .75); L = lambda x, y, z: (x - o[0], y, z - o[1])
    for s in (-1, 1): m.tube([L(.462, s * .052, .66), L(.52, s * .056, .50), L(X_FRENTE, s * .058, RAIO)], .0115, "PinturaAuto", c, 8)
    m.tube([L(.462, -.058, .665), L(.462, .058, .665)], .016, "PinturaAuto", c, 8); m.tube([L(.425, 0, .80), L(.408, 0, .93)], .014, "Galvanizado", n=10); m.tube([L(.408, 0, .925), L(.462, 0, .965)], .015, "Galvanizado", n=10)
    G = [L(.33, -.30, 1.0), L(.40, -.27, 1.005), L(.455, -.12, .985), L(.462, 0, .965), L(.455, .12, .985), L(.40, .27, 1.005), L(.33, .30, 1.0)]; m.tube(G, .0115, "Galvanizado", n=10)
    for s in (-1, 1): m.tube([L(.31, s * .305, 1.0), L(.405, s * .268, 1.005)], .0165, "Borracha", (.05, .05, .055), 10); m.tube([L(.43, s * .20, .995), L(.44, s * .25, .975), L(.37, s * .315, .975)], .005, "Galvanizado", n=6)
    n = 9
    for i in range(n):
        a, b = (math.radians(35 + 95 * k / n) for k in (i, i + 1)); k = RAIO + .028; A, B = ((X_FRENTE + k * math.cos(t), RAIO + k * math.sin(t)) for t in (a, b)); f = [L(A[0], -.028, A[1]), L(A[0], .028, A[1]), L(B[0], .028, B[1]), L(B[0], -.028, B[1])]; m.face(f, "Plastico", PT, smooth=True); m.face(f[::-1], "Plastico", PT, smooth=True)
    x0, x1, z0, z1 = .53, .80, .77, .97                                # cestinho
    for z, e in ((z0, .03), (.87, .012), (z1, 0)): Q = [L(x0 + e, -.16 + e, z), L(x1 - e, -.16 + e, z), L(x1 - e, .16 - e, z), L(x0 + e, .16 - e, z), L(x0 + e, -.16 + e, z)]; m.tube(Q, .005, "MetalPintado", PT, 5)
    for i in range(9): y = -.15 + i * .0375; [m.tube([L(x, y, z1), L(x + (.03 if x < .6 else -.03), y * .85, z0)], .0025, "MetalPintado", PT, 4) for x in (x0, x1)]
    for i in range(8): x = x0 + .015 + i * .034; [m.tube([L(x, s * .16, z1), L(x, s * .13, z0)], .0025, "MetalPintado", PT, 4) for s in (-1, 1)]
    m.box(*L(x0 + .03, -.13, z0 - .004), *L(x1 - .03, .13, z0), "MetalPintado", PT); m.box(*L(.80, -.035, .80), *L(.835, .035, .86), "Farol", (1, 1, .95), .01); m.tube([L(.462, 0, .93), L(.56, 0, .80)], .007, "MetalPintado", PT, 6)
@movel("SM_Bike_Roda")                                                  # origem no eixo; gira em Y
def _(m, r):
    n = 40; an = lambda R, k, mat, c: m.tube([(R * math.cos(2 * math.pi * i / n), 0, R * math.sin(2 * math.pi * i / n)) for i in range(n + 1)], k, mat, c, 9, False)
    an(RAIO - .021, .021, "Borracha", (.045, .045, .05)); an(RAIO - .046, .011, "Aluminio", (.85, .86, .87)); m.tube([(0, -.05, 0), (0, .05, 0)], .017, "Galvanizado", n=12); m.tube([(0, -.068, 0), (0, .068, 0)], .006, "Galvanizado", n=8)
    for i in range(28): a = 2 * math.pi * i / 28; s = 1 if i % 2 else -1; b = a + (.35 if i % 4 < 2 else -.35); m.tube([(.017 * math.cos(b), s * .035, .017 * math.sin(b)), ((RAIO - .05) * math.cos(a), 0, (RAIO - .05) * math.sin(a))], .0014, "Galvanizado", n=4, caps=False)
    m.box(-.012, -.006, RAIO - .062, .012, .006, RAIO - .054, "Plastico", (.9, .55, .03))
@movel("SM_Bike_Pedivela")                                              # origem no movimento central; braco direito (-Y) para +X
def _(m, r):
    m.tube([(.092 * math.cos(2 * math.pi * i / 32), -.045, .092 * math.sin(2 * math.pi * i / 32)) for i in range(33)], .005, "Galvanizado", (.4, .4, .4), 6, False); [m.tube([(0, -.047, 0), (.09 * math.cos(a), -.045, .09 * math.sin(a))], .007, "Galvanizado", n=6) for a in (0, 1.257, 2.513, 3.77, 5.027)]
    m.tube([(0, -.058, 0), (.17, -.072, 0)], .011, "Galvanizado", n=8); m.tube([(0, .058, 0), (-.17, .072, 0)], .011, "Galvanizado", n=8)
@movel("SM_Bike_Pedal")                                                 # origem no eixo do pedal; corpo para +Y
def _(m, r): m.box(-.045, .012, -.012, .045, .105, .012, "Plastico", PT, .004); [m.box(x - .006, .02, -.014, x + .006, .095, .014, "Plastico", (.75, .4, .03), .002) for x in (-.046, .046)]
@movel("SM_Paraciclo")
def _(m, r): P = [(-.38, 0, -.15), (-.38, 0, .62), (-.33, 0, .74), (-.22, 0, .80), (.22, 0, .80), (.33, 0, .74), (.38, 0, .62), (.38, 0, -.15)]; m.tube(P, .024, "Galvanizado", n=12); [m.cyl(x, 0, 0, .008, .07, "Galvanizado", n=14) for x in (-.38, .38)]
@movel("SM_CaixaCorreio")
def _(m, r): m.box(-.15, -.10, 0, .15, .0, .24, "MetalPintado", (1, 1, 1), .008); m.box(-.11, -.103, .165, .11, -.10, .19, "Plastico", (.02, .02, .02)); m.box(-.165, -.125, .235, .165, .0, .255, "MetalPintado", (1, 1, 1), .004); m.box(-.012, -.106, .06, .012, -.10, .09, "Galvanizado")
@movel("SM_Interfone")
def _(m, r): m.box(-.05, -.03, 0, .05, 0, .17, "Plastico", (.70, .70, .68), .006); [m.box(-.03, -.032, .11 + i * .012, .03, -.03, .115 + i * .012, "Plastico", (.05, .05, .05)) for i in range(3)]; m.box(-.015, -.035, .035, .015, -.03, .065, "Plastico", (.1, .25, .5))
for _d in "0123456789":
    @movel("SM_Numero_" + _d)
    def _(m, r, d=_d): m.text(d, .11, .15, (0, -.004, 0), 0, "Galvanizado", (.12, .11, .10), .012)
# ---------- esquadrias abertas: moldura (Nanite) e vidro (_Transp) separados
def molduras(m, w, h, porta, c=PT):
    def q(x0, z0, x1, z1): t = .05; [m.box(a, .05, b, d, .13, e, "Aluminio", c, .004) for a, b, d, e in ((x0, z0, x0 + t, z1), (x1 - t, z0, x1, z1), (x0 + t, z0, x1 - t, z0 + t), (x0 + t, z1 - t, x1 - t, z1))]
    if porta: q(-w / 2, 0, -1.0, h); q(1.0, 0, w / 2, h); m.box(-1.0, .03, 2.2, 1.0, .17, 2.42, "Aluminio", c, .01); m.box(-1.0, .05, h - .05, 1.0, .13, h, "Aluminio", c, .004); m.box(-1., .0, -.02, 1., .2, .012, "Galvanizado")
    else: q(-w / 2, .0, 0, h); q(0, .0, w / 2, h); m.box(-w / 2, .04, 0, w / 2, .15, .12, "Granito", b=.006)
@movel("SM_Loja_Entrada_300x280")
def _(m, r): molduras(m, 3.0, 2.8, True)
@movel("SM_Loja_Fixa_300x280")
def _(m, r): molduras(m, 3.0, 2.8, False)
@movel("SM_Loja_Entrada_Vidro_Transp")
def _(m, r): [m.face([(a, .09, b), (c, .09, b), (c, .09, d), (a, .09, d)], "VidroLoja") for a, b, c, d in ((-1.45, .05, -1.05, 2.75), (1.05, .05, 1.45, 2.75), (-1., 2.42, 1., 2.75))]
@movel("SM_Loja_Fixa_Vidro_Transp")
def _(m, r): [m.face([(a, .09, .12), (c, .09, .12), (c, .09, 2.75), (a, .09, 2.75)], "VidroLoja") for a, c in ((-1.45, -.05), (.05, 1.45))]
@movel("SM_Loja_Folha_Transp")                                       # folha automatica: origem no centro da base, corre no eixo X
def _(m, r):
    for a, b, c, d in ((-.49, .02, -.45, 2.19), (.45, .02, .49, 2.19), (-.45, .02, .45, .10), (-.45, 2.13, .45, 2.19)): m.box(a, .12, b, c, .15, d, "Aluminio", PT, .003)
    m.face([(-.45, .135, .10), (.45, .135, .10), (.45, .135, 2.13), (-.45, .135, 2.13)], "VidroLoja"); m.box(-.40, .128, 1.05, .40, .130, 1.12, "Plastico", (.80, .80, .78))
@movel("SM_Loja_RoloAberto_300x280")
def _(m, r): [m.box(s * 1.465 - .035, 0, 0, s * 1.465 + .035, .09, 2.8, "Galvanizado") for s in (-1, 1)]; m.box(-1.54, -.10, 2.62, 1.54, .16, 3.1, "MetalPintado", (.35, .36, .37), .03); m.box(-1.45, .005, 2.50, 1.45, .06, 2.64, "MetalPintado", (.55, .56, .57), .01)
# ---------- detalhes de rua
@movel("SM_PlacaLateral")                                            # parede em +Y
def _(m, r): m.tube([(0, 0, 0), (0, -.95, 0)], .018, "MetalPintado", PT, 8); m.tube([(0, 0, -.62), (0, -.95, -.62)], .018, "MetalPintado", PT, 8); m.box(-.05, -.95, -.64, .05, -.15, .02, "Letreiro", b=.012); [m.face(q, "LuzLetreiro") for q in ([(-.052, -.2, -.58), (-.052, -.9, -.58), (-.052, -.9, -.04), (-.052, -.2, -.04)], [(.052, -.9, -.58), (.052, -.2, -.58), (.052, -.2, -.04), (.052, -.9, -.04)])]
@movel("SM_Cavalete")
def _(m, r):
    for s in (1, -1): q = [(-.3, -.24 * s, 0), (.3, -.24 * s, 0), (.3, -.02 * s, 1.0), (-.3, -.02 * s, 1.0)]; m.face(q if s > 0 else q[::-1], "Placa", (.03, .035, .035)); m.face((q if s < 0 else q[::-1]), "Madeira"); [m.tube([(x, -.24 * s, 0), (x, -.02 * s, 1.0)], .018, "Madeira", n=6) for x in (-.3, .3)]; [m.face([(a, -.243 * s + .22 * s * z - .003 * s, z) for a, z in (((-.22, h), (w, h), (w, h + .05), (-.22, h + .05)) if s > 0 else ((w, h), (-.22, h), (-.22, h + .05), (w, h + .05)))], "Placa", c) for h, w, c in ((.75, .22, (.85, .55, .08)), (.60, .12, BR), (.48, .18, BR), (.36, .05, BR))]
@movel("SM_Vaso")
def _(m, r): m.lathe([(0, 0), (.17, 0), (.24, .38), (.26, .40), (.26, .44), (.22, .44), (.21, .38), (0, .38)], "Pintura", (.55, .30, .20), 22); m.cyl(0, 0, .36, .385, .21, "Terra", n=18)
@movel("SM_Cartazes")                                                # lambe-lambe sobre muro, plano em Y=0
def _(m, r):
    for i in range(5):
        x, z, c = -1.15 + i * .56 + r.uniform(-.03, .03), 1.25 + r.uniform(-.05, .05), r.choice(TOM); q = lambda a, b, d, e, y: [(x + a, y, z + b), (x + d, y, z + b), (x + d, y, z + e), (x + a, y, z + e)]
        m.face(q(-.25, -.37, .25, .37, -.004), "Placa", (.72, .70, .64)); m.face(q(-.23, -.35, .23, .1, -.005), "Placa", c); m.face(q(-.2, .16, .2, .26, -.005), "Placa", PT); [m.face(q(-.18, -.30 + k * .08, .02 + r.uniform(0, .16), -.27 + k * .08, -.006), "Placa", (.85, .84, .8)) for k in range(4)]
