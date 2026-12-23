"""Motocicletas genericas (sem marca). Frente em -X, origem no chao entre as rodas. MOTOS[nome](parada, rodas) devolve Malha com .info."""
import math
from malha import Malha
PT, GR, CZ, CR = (.018,) * 3, (.06,) * 3, (.42,) * 3, (.75,) * 3; UM = (1, 1, 1); PA = "PinturaAuto"
def loft(m, S, mat, c=UM, n=16, e=2.6):
    """S: (x, meia largura, z baixo, z alto) ; secoes superelipticas fechadas nas pontas"""
    A = []
    for x, w, a, b in S:
        r = []
        for i in range(n): t = 2 * math.pi * i / n; k, q = math.cos(t), math.sin(t); r.append((x, w * math.copysign(abs(k) ** (2 / e), k), (a + b) / 2 + (b - a) / 2 * math.copysign(abs(q) ** (2 / e), q)))
        A.append(r)
    for p, q in zip(A, A[1:]):
        for i in range(n): j = (i + 1) % n; m.face([p[i], p[j], q[j], q[i]][::-1], mat, c, smooth=True)
    m.face(A[0][::-1] if False else A[0], mat, c); m.face(A[-1][::-1], mat, c)
def aro(m, x, r, w=.05, disco=1, liga=False):
    an = lambda R, k, mt, c, n=8: m.tube([(x + R * math.cos(2 * math.pi * i / 36), 0, r + R * math.sin(2 * math.pi * i / 36)) for i in range(37)], k, mt, c, n, False)
    an(r - w, w, "Borracha", (.022,) * 3, 10); an(r - w * 1.9, .013, "Galvanizado", (.35,) * 3 if liga else CR, 6); m.tube([(x, -.06, r), (x, .06, r)], .03, "Galvanizado", CZ, 10); q = r - w * 1.9
    if liga: [m.tube([(x, 0, r), (x + q * math.cos(a), 0, r + q * math.sin(a))], .016, "Galvanizado", (.25,) * 3, 5) for a in (i * 2 * math.pi / 5 for i in range(5))]
    else: [m.tube([(x + .028 * math.cos(a + (.5 if i % 2 else -.5)), .035 if i % 2 else -.035, r + .028 * math.sin(a + (.5 if i % 2 else -.5))), (x + q * math.cos(a), 0, r + q * math.sin(a))], .0022, "Galvanizado", CR, 3, False) for i, a in enumerate(k * math.pi / 14 for k in range(28))]
    if disco: m.tube([(x, -.062, r), (x, -.067, r)], .115, "Galvanizado", (.6,) * 3, 24)
def paralama(m, x, r, a0, a1, w, mat, c, k=.035):
    n = 10; R = r + k
    for i in range(n):
        a, b = (math.radians(a0 + (a1 - a0) * j / n) for j in (i, i + 1)); P, Q = ((x + R * math.cos(t), r + R * math.sin(t)) for t in (a, b))
        for y0, y1, d in ((-w, -w * .5, -.012), (-w * .5, w * .5, 0), (w * .5, w, -.012)): f = [(P[0], y0, P[1] + (d if y0 < -w * .9 else 0)), (P[0], y1, P[1] + (d if y1 > w * .9 else 0)), (Q[0], y1, Q[1] + (d if y1 > w * .9 else 0)), (Q[0], y0, Q[1] + (d if y0 < -w * .9 else 0))]; m.face(f, mat, c, smooth=True); m.face(f[::-1], mat, c, smooth=True)
def motor(m, x, z, k=1.):
    m.tube([(x + .02, -.13 * k, z), (x + .02, .13 * k, z)], .105 * k, "Galvanizado", (.32,) * 3, 20); m.box(x - .05, -.10 * k, z - .10 * k, x + .22 * k, .10 * k, z + .06 * k, "Galvanizado", (.38,) * 3, .03)
    for i in range(7): c = .012 + i * .020; m.box(x - .15 * k - c * .55, -.075 * k, z + .02 + c, x - .01 - c * .55, .075 * k, z + .031 + c, "Galvanizado", (.30,) * 3, .003)
    m.box(x - .20 * k, -.06, z + .16, x - .06, .06, z + .23, "Galvanizado", (.45,) * 3, .015)
def comum(m, xf, xt, rf, rt, zg, wg, par, rodas, xg=-.34, disco=1, liga=False, garfo=True, retro=True):
    if rodas: aro(m, xf, rf, .042, disco, liga); aro(m, xt, rt, .05, 0, liga)
    ty = [(xg - .02, -wg, zg), (xg - .04, -.12, zg - .02), (xg - .05, 0, zg - .03), (xg - .04, .12, zg - .02), (xg - .02, wg, zg)]
    m.tube(ty, .011, "Galvanizado", GR, 8); [m.tube([(xg - .02, s * (wg - .12), zg - .001), (xg + .012, s * (wg + .01), zg + .001)], .017, "Borracha", PT, 10) for s in (1, -1)]; [m.tube([(xg - .05, s * (wg - .13), zg), (xg - .075, s * (wg - .03), zg - .012)], .005, "Galvanizado", CR, 5) for s in (1, -1)]
    if garfo: [m.tube([(xf, s * .075, rf), (xg + .02, s * .085, zg - .06)], .020, "Galvanizado", (.6,) * 3, 10) or m.tube([(xf, s * .075, rf), (xf + (xg + .02 - xf) * .45, s * .079, rf + (zg - .06 - rf) * .45)], .028, "Galvanizado", (.28,) * 3, 10) for s in (1, -1)]
    if retro: [m.tube([(xg - .03, s * .2, zg), (xg + .0, s * .27, zg + .16)], .005, "Plastico", PT, 5) or m.lathe([(0, 0), (.05, .004), (.052, .02), (0, .03)], "Plastico", PT, 14, (0, 0, 0)) if False else m.tube([(xg - .03, s * .2, zg), (xg + .0, s * .27, zg + .16)], .005, "Plastico", PT, 5) or m.box(xg - .02, s * .27 - .055, zg + .13, xg + .005, s * .27 + .055, zg + .21, "Plastico", PT, .012) or m.box(xg + .004, s * .27 - .045, zg + .14, xg + .008, s * .27 + .045, zg + .20, "Espelho", UM) for s in (1, -1)]
    if par: m.tube([(.12, .12, .30), (.04, .30, .02)], .011, "Galvanizado", GR, 6); m.box(.01, .28, .0, .07, .33, .015, "Galvanizado", GR)
    m.box(xt + .10, -.06, .52, xt + .115, .06, .64, "Placa", (.82, .83, .83), .003); m.info = dict(x=[xf, xt], r=[rf, rt], liga=liga)
def lateral(m, x0, x1, x2, z0, z1, y, mat=PA, c=UM):
    for s in (1, -1): f = [(x0, s * y, z0), (x2, s * y * .7, z0 + (z1 - z0) * .75), (x2, s * y * .7, z1), (x1, s * y, z1)]; m.face(f if s < 0 else f[::-1], mat, c); m.face(f[::-1] if s < 0 else f, mat, c)
def pisca(m, xf, zf, xt, zt): [m.tube([(x, s * .05, z), (x, s * .15, z)], .006, "Plastico", PT, 5) or m.box(x - .02, s * .15 - .025, z - .018, x + .02, s * .15 + .025, z + .018, "Plastico", (.9, .35, .02), .008) for x, z in ((xf, zf), (xt, zt)) for s in (1, -1)]
def quadro_street(m, xf, xt, rt, zb=.76):
    m.tube([(-.40, 0, .90), (-.02, 0, .74), (.30, 0, .72), (.62, 0, .80)], .022, "Plastico", GR, 8); m.tube([(-.42, 0, .84), (-.24, 0, .36), (.10, 0, .28)], .020, "Plastico", GR, 8)
    for s in (1, -1): m.tube([(xt, s * .095, rt), (.12, s * .09, .34)], .020, "Galvanizado", (.25,) * 3, 8); m.tube([(xt - .02, s * .11, rt + .04), (xt - .16, s * .115, zb)], .024, "Galvanizado", (.65,) * 3, 8); m.tube([(.02, s * .13, .31), (.02, s * .25, .30)], .014, "Borracha", PT, 8); m.tube([(.33, s * .11, .40), (.34, s * .23, .41)], .012, "Borracha", PT, 7)
    m.tube([(-.16, .10, .52), (-.23, .13, .36), (-.10, .15, .27), (.30, .15, .30)], .017, "Galvanizado", (.5,) * 3, 8); m.tube([(.28, .155, .30), (.72, .17, .42)], .042, "Galvanizado", (.55,) * 3, 14); m.box(.12, -.115, .335, xt, -.095, .40, "Plastico", PT, .008)
def street(par=False, rodas=True, carga=False):
    m = Malha(); quadro_street(m, -.64, .64, .30); motor(m, 0, .40); loft(m, [(-.35, .05, .80, .90), (-.30, .12, .74, 1.0), (-.18, .145, .75, 1.03), (-.02, .13, .78, .98), (.08, .08, .80, .88)], PA)
    loft(m, [(.02, .085, .77, .85), (.12, .12, .765, .84), (.35, .125, .775, .85), (.55, .115, .81, .89), (.70, .07, .84, .90)], "Borracha", (.025,) * 3); lateral(m, .05, .08, .66, .58, .77, .125); loft(m, [(.55, .10, .74, .82), (.72, .075, .78, .85), (.84, .045, .80, .84)], PA); m.box(.80, -.055, .74, .85, .055, .80, "Lanterna", UM, .008)
    loft(m, [(-.60, .06, .82, .93), (-.57, .09, .79, .96), (-.50, .10, .80, .97), (-.42, .07, .84, .95)], PA); m.tube([(-.615, 0, .875), (-.60, 0, .875)], .065, "Farol", UM, 16); m.box(-.47, -.07, .97, -.40, .07, 1.03, "Plastico", PT, .012)
    paralama(m, -.64, .30, 25, 165, .055, PA, UM); paralama(m, .64, .30, 10, 120, .06, "Plastico", PT, .05); pisca(m, -.55, .84, .78, .76); comum(m, -.64, .64, .30, .30, 1.04, .34, par, rodas)
    if carga: m.box(.44, -.25, .90, .94, .25, 1.36, "Plastico", (.82, .10, .05) if carga is True else carga, .03); m.box(.43, -.26, 1.33, .95, .26, 1.40, "Plastico", PT, .02); m.box(.939, -.18, 1.02, .944, .18, 1.10, "Placa", (.9, .9, .86)); m.tube([(.40, -.14, .885), (.92, -.14, .885)], .012, "Galvanizado", GR, 6); m.tube([(.40, .14, .885), (.92, .14, .885)], .012, "Galvanizado", GR, 6)
    return m
def naked(par=False, rodas=True):
    m = Malha(); quadro_street(m, -.68, .66, .315); motor(m, -.02, .42, 1.25); loft(m, [(-.42, .06, .84, .93), (-.36, .16, .78, 1.05), (-.20, .175, .78, 1.08), (-.04, .13, .80, 1.0), (.06, .08, .82, .88)], PA, e=3.4)
    loft(m, [(.0, .09, .80, .86), (.14, .135, .79, .855), (.30, .12, .80, .87)], "Borracha", (.025,) * 3); loft(m, [(.30, .10, .84, .93), (.45, .10, .88, .97), (.58, .05, .93, .98)], "Borracha", (.025,) * 3); loft(m, [(.10, .12, .70, .80), (.40, .11, .77, .87), (.66, .045, .90, .94)], PA, e=3.4); m.box(.63, -.05, .885, .68, .05, .915, "Lanterna", UM, .006)
    loft(m, [(-.66, .05, .84, .92), (-.62, .10, .80, .98), (-.52, .10, .82, 1.0), (-.44, .06, .86, .98)], "Plastico", PT, e=3.4); m.box(-.672, -.07, .845, -.655, .07, .90, "Farol", UM, .008); lateral(m, -.44, -.40, -.18, .58, .86, .17); m.tube([(.02, .16, .24), (.32, .17, .30)], .06, "Galvanizado", (.12,) * 3, 14); m.tube([(-.05, -.06, .20), (-.05, .06, .20)], .05, "Galvanizado", GR, 8)
    paralama(m, -.68, .315, 40, 150, .065, "Plastico", PT); paralama(m, .66, .315, 25, 75, .07, "Plastico", PT); pisca(m, -.60, .80, .62, .86); comum(m, -.68, .66, .315, .315, 1.05, .35, par, rodas, liga=True); return m
def trail(par=False, rodas=True):
    m = Malha(); quadro_street(m, -.70, .66, .33, .80); motor(m, 0, .47); loft(m, [(-.38, .05, .92, 1.0), (-.32, .12, .84, 1.08), (-.18, .13, .84, 1.10), (-.02, .10, .87, 1.02), (.06, .07, .88, .95)], PA); loft(m, [(-.06, .08, .90, .96), (.12, .10, .88, .945), (.40, .11, .89, .955), (.66, .08, .92, .98)], "Borracha", (.025,) * 3); lateral(m, -.42, -.40, -.10, .66, .98, .16); lateral(m, .08, .10, .66, .68, .87, .12)
    loft(m, [(-1.02, .03, .80, .82), (-.88, .075, .83, .86), (-.70, .085, .84, .87), (-.50, .06, .86, .90)], PA); loft(m, [(-.60, .06, .90, 1.0), (-.56, .10, .88, 1.10), (-.48, .10, .92, 1.16), (-.44, .06, .98, 1.12)], PA, e=3.2); m.box(-.612, -.05, .93, -.595, .05, 1.0, "Farol", UM, .008); loft(m, [(.55, .08, .84, .90), (.80, .06, .88, .92), (.98, .04, .88, .91)], PA); m.box(.93, -.045, .84, .97, .045, .88, "Lanterna", UM, .006); [m.tube([(.42, s * .12, .97), (.82, s * .11, .99)], .011, "Galvanizado", GR, 6) for s in (1, -1)]
    pisca(m, -.52, .90, .88, .84); comum(m, -.70, .66, .345, .325, 1.13, .38, par, rodas); return m
def scooter(par=False, rodas=True):
    m = Malha(); loft(m, [(.02, .12, .30, .50), (.12, .16, .28, .74), (.35, .18, .34, .78), (.60, .16, .46, .80), (.80, .07, .62, .78)], PA, e=3.); loft(m, [(.04, .10, .74, .79), (.14, .14, .75, .82), (.40, .15, .765, .84), (.62, .13, .80, .88), (.74, .08, .82, .87)], "Borracha", (.03,) * 3); m.box(-.34, -.15, .24, .10, .15, .31, "Plastico", PT, .02); m.box(-.32, -.13, .309, .06, .13, .316, "Borracha", GR)
    loft(m, [(-.62, .05, .62, .74), (-.58, .13, .46, .90), (-.48, .19, .34, .94), (-.36, .20, .28, .88), (-.32, .17, .28, .74)], PA, e=3.); loft(m, [(-.52, .07, .94, 1.03), (-.45, .13, .95, 1.07), (-.36, .10, .97, 1.06)], PA, e=3.); m.box(-.625, -.08, .70, -.59, .08, .78, "Farol", UM, .012); m.box(.79, -.09, .68, .82, .09, .75, "Lanterna", UM, .008)
    m.box(.22, .09, .17, .60, .17, .33, "Plastico", GR, .03); m.tube([(.34, .19, .30), (.72, .20, .36)], .05, "Galvanizado", (.2,) * 3, 12); [m.tube([(-.55, s * .06, .25), (-.42, s * .06, .60)], .022, "Galvanizado", (.3,) * 3, 8) for s in (1, -1)]; paralama(m, -.60, .245, 15, 150, .07, PA, UM); [m.tube([(.55, s * .13, .86), (.80, s * .10, .88), (.84, 0, .88)], .011, "Galvanizado", GR, 6) for s in (1, -1)]; pisca(m, -.56, .62, .78, .64)
    comum(m, -.60, .60, .245, .245, 1.05, .32, par, rodas, xg=-.40, garfo=False, liga=True); return m
def cub(par=False, rodas=True):
    m = Malha(); loft(m, [(-.44, .05, .66, .90), (-.36, .07, .56, .86), (-.20, .06, .48, .64), (.0, .07, .48, .70), (.10, .09, .50, .77)], PA); motor(m, -.02, .33, .85); loft(m, [(.0, .11, .74, .80), (.14, .13, .75, .815), (.45, .13, .765, .83), (.64, .09, .79, .84)], "Borracha", (.04, .025, .02)); loft(m, [(.06, .11, .52, .75), (.35, .12, .55, .77), (.62, .09, .64, .79), (.76, .04, .70, .77)], PA)
    for s in (1, -1): f = [(-.46, s * .10, .88), (-.40, s * .24, .80), (-.26, s * .24, .42), (-.30, s * .12, .36)]; m.face(f, PA, (.92, .92, .9)); m.face(f[::-1], PA, (.92, .92, .9)); m.tube([(.02, s * .10, .27), (.02, s * .25, .27)], .014, "Borracha", PT, 7); m.tube([(.62, s * .10, .30), (.50, s * .11, .62)], .022, "Galvanizado", CR, 8)
    loft(m, [(-.56, .05, .90, 1.0), (-.50, .085, .87, 1.03), (-.40, .07, .92, 1.02)], PA); m.tube([(-.575, 0, .95), (-.555, 0, .95)], .06, "Farol", UM, 16); paralama(m, -.62, .29, 15, 165, .06, PA, UM); paralama(m, .62, .29, 0, 130, .07, PA, UM); m.box(.80, -.04, .60, .84, .04, .66, "Lanterna", UM, .008); m.tube([(.0, .13, .25), (.70, .15, .32)], .034, "Galvanizado", CR, 12); pisca(m, -.52, .84, .80, .72)
    m.box(-.86, -.15, .84, -.60, .15, .86, "MetalPintado", GR); [m.tube([(-.86 + .26 * i / 3, -.15, .85), (-.88 + .28 * i / 3, -.17, 1.02), (-.88 + .28 * i / 3, .17, 1.02), (-.86 + .26 * i / 3, .15, .85)], .005, "MetalPintado", GR, 4) for i in range(4)]; [m.tube([(-.88, s * .165, z), (-.60, s * .165, z)], .005, "MetalPintado", GR, 4) for s in (1, -1) for z in (.93, 1.02)]; comum(m, -.62, .62, .29, .29, 1.02, .31, par, rodas); return m
MOTOS = dict(Street=street, Entrega=lambda p=False, r=True: street(p, r, True), Naked=naked, Trail=trail, Scooter=scooter, Cub=cub)
def parada(nome):
    """no descanso lateral: tombada para a esquerda"""
    m = MOTOS[nome](True); g = Malha(); a = math.radians(8.5); g.add(m); g.v = [(x, y * math.cos(a) + z * math.sin(a), z * math.cos(a) - y * math.sin(a) * 1.0) for x, y, z in g.v]; k = min(v[2] for v in g.v); g.v = [(x, y, z - k) for x, y, z in g.v]; return g
def roda_moto(liga): m = Malha(); aro(m, 0, .30, .046, 1, liga); m.v = [(x, y, z - .30) for x, y, z in m.v]; return m
