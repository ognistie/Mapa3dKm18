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
    m.box(x - w / 2, y, z, x + w / 2, y + d, z + h, "Plastico", c, .004, "b"); k = tuple(min(1, v * .35 + .55) for v in c) if sum(c) < 1.5 else tuple(v * .35 for v in c)
    m.face([(x - w * .36, y - .0015, z + h * .28), (x + w * .36, y - .0015, z + h * .28), (x + w * .36, y - .0015, z + h * .66), (x - w * .36, y - .0015, z + h * .66)], "Plastico", k)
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
                elif modo == "frasco": m.box(x + .004, y, z, x + w - .004, y + .05, z + h * .82, "Plastico", c, .008, "b"); m.box(x + w * .3, y + .012, z + h * .82, x + w * .7, y + .038, z + h, "Plastico", BR, .003, "b")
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
    m.box(-.45, -.03, -.32, .45, 0, .32, "Madeira", (.2, .16, .13), .008); m.face([(-.41, -.032, -.28), (.41, -.032, -.28), (.41, -.032, .28), (-.41, -.032, .28)], "Placa", (.45, .05, .03)); m.face([(-.41, -.033, -.28), (.1, -.033, -.28), (-.12, -.033, .28), (-.41, -.033, .28)], "Placa", (.75, .45, .06)); m.lathe([(.12, 0), (.17, .001), (.17, .002), (.12, .003)], "Placa", PT, 24, (0, 0, 0)) if False else None
@movel("SM_Movel_Cesta")
def _(m, r):
    for i in range(5): m.box(-.21, -.15, .06 + i * .05, .21, .15, .26 + i * .05, "Plastico", (.55, .05, .04), .02, "t")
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
