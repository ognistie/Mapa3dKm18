"""Casas, predios e galpoes, modelo por modelo. O que muda de um lote para outro com o mesmo modelo e a combinacao (cor, andar de cima, esquadria, lado da garagem), guardada em l["assinatura"]."""
import math
import numpy as np
from desenhos import *
import desenhos as D_
from desenhos import garagem, lados
from desenhos_lojas import quadros, H, sen, cos, VERD
PI = math.pi
def terreo(o, porta="SM_Porta_Madeira_90x215", jan=True, gar=True, cor=None, mold=None):
    """garagem, porta e janela em posicoes que variam por lote; devolve (garagem, porta, lado)"""
    L = o.L; g, p, s = lados(o); L > 4.8 and gar and garagem(o, g, cor=cor); o.porta(p, porta, UM if "Madeira" in porta else cor or o.est["ferro"]); u0, u1 = (3.55, L - 1.4) if s > 0 else (1.4, L - 3.55)
    if not gar or L <= 4.8: u0, u1 = (.5, L - 1.4) if s > 0 else (1.4, L - .5)
    jan and u1 - u0 > 1.1 and o.janela((u0 + u1) / 2, o.k + 1.0, min(1.7, u1 - u0 - .1), 1.2, BR, 2, 1, mold); return g, p, s
def telhinha(o, a, b, z, pr=.7, cor=UM):
    """beiral curto de telha ceramica sobre maos francesas"""
    W = o.W; o.m.face([W.P(a, z + .32, .0), W.P(a, z, pr), W.P(b, z, pr), W.P(b, z + .32, .0)], "Telha", cor); o.m.face([W.P(a, z - .05, pr), W.P(a, z + .27, 0), W.P(b, z + .27, 0), W.P(b, z - .05, pr)], "Madeira", (.7, .6, .5)); o.C(a, b, z - .06, z + .0, pr - .03, pr + .01, "Madeira", (.6, .5, .42))
    [o.tubo([(x, z + .33, 0), (x, z + .01, pr)], .06, "Telha", cor, 6) for x in np.arange(a + .1, b, .45 if o.leve else .24)]; [o.tubo([(x, z - .4, .02), (x, z, pr * .75)], .035, "Madeira", (.6, .48, .38), 4) for x in (a + .12, b - .12)]
def cor_(o, *k): o.est["cor"] = o.r.choice([H(q) for q in k])
def topo(o, cor=None, h=.28, d=.14): o.C(0, o.L, o.H - h, o.H, 0, d, "Pintura", cor or BR)
# ---------------------------------------------------------------- casas
def casa_colonial(o):
    b = o.r.choice((H("1F5FA8"), H("2F6B4F"), H("8A5A1E"), H("8C2F39"))); cor_(o, "F7F4EC", "FBF7E8", "F1EDE4"); L = o.L; n = max(1, int((L - 1.5) / 1.9)); o.porta(.8); [o.janela(1.6 + (L - 1.8) * (i + .5) / n, o.k + .9, 1.0, 1.4, BR, 2, 4, b) for i in range(n)]
    for i in range(n): u = 1.6 + (L - 1.8) * (i + .5) / n; [o.C(u + s * .78 - .2, u + s * .78 + .2, o.k + .9, o.k + 2.3, 0, .05, "Pintura", b, furos=True) for s in (-1, 1)]
    o.painel(0, L, o.k - .3, o.k + .5, "Pintura", b, .03); [o.C(x - .12, x + .12, o.k, o.H, 0, .06, "Pintura", b) for x in (.12, L - .12)]; andares(o, "ferro", b); telhinha(o, -.1, L + .1, o.H - .1, .6)
def casa_alpendre(o):
    L = o.L; cor_(o, "E8DFCB", "D7A98C", "C9D3BF"); terreo(o); telhinha(o, 0, L, o.T - .25, 1.0); [o.C(x - .1, x + .1, o.k, o.T - .3, .72, .92, "Tijolo") for x in (.2, L - .2)] if o.k > -1.2 and L > 5.5 else None; andares(o, "veneziana", BR)
def casa_madeira(o):
    cor_(o, "F2F0EA", "E7E3D8"); terreo(o, cor=PT); o.painel(0, o.L, o.T + .05, o.H - .1, "Madeira", (.95, .78, .62), .06, junta=.4 if o.leve else .2); andares(o, "vidro_sac", PT); topo(o, PT, .12, .2)
def casa_concreto(o):
    o.est["cor"] = H("BDBBB5"); terreo(o, cor=H("6B4A2F")); o.painel(0, o.L, o.k - .3, o.H + .1, "Concreto", (1.05, 1.05, 1.03), .04, junta=1.4); andares(o, "fita", PT); o.marquise(o.T - .1, .8, H("9A9892"), .16, tirante=False)
def casa_chale(o):
    L = o.L; cor_(o, "F3E9D2", "E3D2B0"); terreo(o, mold=H("6B4226")); andares(o, "veneziana", H("6B4226")); h = min(2.6, L * .34); o.frontao([(0, .05), (.5, h), (1, .05)], H("C79A6A"), mat="Madeira", filete=H("6B4226")); o.disco(L / 2, o.H + h * .42, .34, .12, .16, "Pintura", BR, 18, .26); o.disco(L / 2, o.H + h * .42, .26, .12, .13, "Vidro", UM, 16)
def casa_deco(o):
    L = o.L; b = BR; cor_(o, "C7D6CF", "E9C9A9", "D9D2E0", "F0DDB0"); terreo(o, "SM_Porta_Ferro_90x215"); [o.C(0, L, o.T - .1 + .16 * i, o.T - .04 + .16 * i, 0, .07, "Pintura", b, furos=True) for i in range(4)]; andares(o, ["redonda", "moldura"], b); x = L * .5; [o.C(x - w, x + w, o.k + 2.4 if False else o.T + .7, o.H + h, .0, .08 + .03 * i, "Pintura", c, furos=True) for i, (w, h, c) in enumerate(((.9, .35, b), (.55, .7, H("3C7A89")), (.2, 1.05, b)))]; o.frontao([(0, .3), (.25, .3), (.25, .55), (.38, .55), (.38, .8), (.62, .8), (.62, .55), (.75, .55), (.75, .3), (1, .3)], o.est["cor"], filete=None)
def casa_duascores(o):
    A, B = o.r.choice(((H("8C4A3A"), H("F0E2CF")), (H("3E6E7E"), H("E6EDEC")), (H("5E7345"), H("EFEBD8")), (H("6E5A7E"), H("F0EAF2")), (H("B98A2E"), H("F7EFD8")))); o.est["cor"] = B; terreo(o, mold=B); o.painel(0, o.L, o.k - .4, o.T - .05, "Pintura", A, .03); o.C(0, o.L, o.T - .06, o.T + .08, 0, .1, "Pintura", BR); andares(o, "moldura", A)
def casa_grades(o):
    L = o.L; f = o.est["ferro"]; cor_(o, "E3C9A8", "CFD5D3", "D8DCCB"); g, p, s = terreo(o, "SM_Porta_Ferro_90x215"); andares(o, "comum"); z = o.T
    for hp in o.pisos[1:]:
        n = max(1, int((L - .3) / 2.9))
        for i in range(n): u = L * (i + .5) / n; w = min(1.9, L / n - .3) / 2; [o.tubo([(u + x, z + .85, .02), (u + x, z + .95, .16), (u + x, z + 2.3, .16), (u + x, z + 2.4, .02)], .008, "MetalPintado", f, 4) for x in np.linspace(-w, w, 7)]; [o.tubo([(u - w, q, .16), (u + w, q, .16)], .012, "MetalPintado", f, 4) for q in (z + .98, z + 1.6, z + 2.27)]
        z += hp
    o.painel(0, L, o.k, o.k + .9, "Ladrilho", UM, .03)
def casa_pastilha(o):
    c = o.r.choice((H("4F8FA8"), H("6B9A6B"), H("B9763C"), H("7E6A9A"))); cor_(o, "F4F2EC", "ECE9DF"); terreo(o); o.painel(0, o.L, o.k - .2, o.T - .1, "Pastilha", c, .03); andares(o, "vidro_sac", c); o.C(0, .5, o.T, o.H + .3, 0, .12, "Pastilha", c)
def casa_brise(o):
    c = o.r.choice((H("8A5A3C"), H("4A4F52"), H("E8E4DA"))); cor_(o, "E9E6DE", "D9DDDA"); terreo(o, cor=c); z = o.T
    for hp in o.pisos[1:]: o.janela(o.L / 2, z + .5, o.L - 1.0, 1.9, PT, max(2, round(o.L / 1.4))); o.brise(z + .3, z + 2.65, c, .4, o.L * .62, .3 if o.leve else .2, .24, True); z += hp
    o.marquise(o.T - .1, .7, BR, .14, tirante=False)
def casa_reboco(o):
    cor_(o, "C9B79C", "B7AFA2", "C6A98A"); terreo(o, mold=BR); o.painel(0, o.L, o.k - .4, o.H, "Reboco", o.est["cor"], .025); andares(o, "moldura", BR); [o.C(x - .1, x + .1, o.k, o.H, 0, .07, "Pintura", BR) for x in (.1, o.L - .1)]; topo(o)
def casa_colunas(o):
    L = o.L; b = BR; cor_(o, "F0E4CC", "E7DCD0", "DDE3E2"); terreo(o); h = o.T - .25 - o.k; X = [.25, L - .25] + ([L / 2] if L > 9 else []); o.C(0, L, o.T - .3, o.T + .05, 0, .75, "Pintura", b); [o.m.lathe([(0, 0), (.2, 0), (.2, .14), (.13, .22), (.115, h - .2), (.2, h - .06), (.2, h), (0, h)], "Pintura", b, 9 if o.leve else 18, o.W.P(u, o.k, .5)) for u in X if not any(v[0] < u < v[1] and v[2] < 1 for v in o.W.v)]; andares(o, "arcos", b); o.frontao([(0, .3), (.2, .3), (.5, 1.2), (.8, .3), (1, .3)], o.est["cor"], filete=b)
def casa_ladrilho(o):
    K = o.r.choice(((H("3C7A89"), BR, H("E0A526")), (H("8C2F39"), H("F0E2CF"), PT), (H("4E6B4A"), BR, H("C98F6B")))); cor_(o, "F6F1E6", "EEE8DC"); terreo(o); u = o.L - 1.1 if o.r.random() < .5 else 1.1; quadros(o, 0, o.L, o.k, o.k + 1.2, .4, lambda i, j: K[(i + 2 * j) % 3]); andares(o, "bojo", K[0]); quadros(o, u - .8, u + .8, o.T + .1, o.H, .4, lambda i, j: K[(i * 2 + j) % 3])
def casa_blocovidro(o):
    L = o.L; cor_(o, "D8DCCB", "E5D3C3", "C2CED2"); terreo(o); u = L * .5; z0, z1 = o.T + .3, o.H - .35
    if z1 - z0 > 1.5: o.W.v.append((u - .5, u + .5, z0, z1)); o.W.q(u - .5, u + .5, z0, z1, "VidroClaro", (.6, .8, .78), 0., -.05); [o.C(u - .5, u + .5, z, z + .025, -.05, .0, "Concreto", BR) for z in np.arange(z0, z1, .25)]; [o.C(u + x - .012, u + x + .012, z0, z1, -.05, .0, "Concreto", BR) for x in (-.5, -.25, 0, .25, .5)]
    z = o.T
    for hp in o.pisos[1:]: [o.janela(q, z + 1., min(1.5, L / 2 - 1.2), 1.2, PT, 2, 1, BR) for q in (L * .5 / 2 - .2, L - L * .5 / 2 + .2) if L > 4.2]; z += hp
    o.C(0, L, o.T - .06, o.T + .08, 0, .09, "Pintura", BR)
def casa_escada(o):
    """entrada do andar de cima por escada externa"""
    L = o.L; cor_(o, "B9C7C9", "E3C9A8", "D9A38C"); f = o.est["ferro"]
    if len(o.pisos) < 2 or L < 6.4: terreo(o, "SM_Porta_Ferro_90x215"); andares(o, "comum"); o.painel(0, L, o.k, o.k + 1., "Azulejo", o.est["base"], .03); return
    garagem(o, 1.85, cor=f); o.porta(4.1, "SM_Porta_Ferro_90x215", f); n = 14; h = (o.T + .12 - o.k) / n; run = min(.26, (L - 4.9 - .9) / n) if L > 7 else .12; a = L - 1.1 - run * n; [o.C(a + run * i, a + run * (i + 1) + .02, o.k + h * i, o.k + h * (i + 1), .0, .85, "Concreto") for i in range(n)]; o.tubo([(a, o.k + 1., .82), (L - 1.1, o.T + 1.1, .82), (L - .1, o.T + 1.1, .82)], .02, "MetalPintado", f, 6); [o.tubo([(a + run * i, o.k + h * i + .1, .82), (a + run * i, o.k + h * i + 1.0, .82)], .008, "MetalPintado", f, 4) for i in range(0, n, 2)]; o.C(L - 1.15, L, o.T, o.T + .12, 0, .85, "Concreto"); o.porta(L - .6, "SM_Porta_Madeira_90x215", UM, o.T + .1); z = o.T; m = max(1, int((L - 1.4) / 2.8)); [o.janela((L - 1.4) * (i + .5) / m + .1, z + 1., 1.4, 1.2, BR, 2, 1, BR) for i in range(m)]
    for hp in o.pisos[1:-1]: z += hp; [o.janela(L * (i + .5) / m, z + 1., 1.4, 1.2, BR) for i in range(m)]
def casa_portaozao(o):
    L = o.L; c = o.r.choice((H("6B4A2F"), H("2B2E31"), H("3B4A3F"))); cor_(o, "EFEBE1", "D9DDDA", "E8DFCB"); n = max(1, int((L - 1.1) / 3.15)); [o.W.vao(.15 + 1.55 + (L - 1.2) * i / n, o.nivel(.15 + 1.55 + (L - 1.2) * i / n) + .02, 3.0, 2.35, "SM_Portao_Ripado_300", c) for i in range(n)] if L > 4.4 else None; o.porta(L - .6, "SM_Portao_Lambril_095", c); o.C(0, L, o.T - .35, o.T + .05, 0, .18, "Madeira", (.8, .62, .48)); andares(o, ["fita", "moldura"], c)
def casa_pergola(o):
    L = o.L; cor_(o, "F1ECE2", "E0D6C6"); terreo(o); andares(o, "muro", o.est["cor"]); z = o.H + .1; [o.C(x - .06, x + .06, z, z + 2.3, -.3, -.18, "Madeira", (.75, .58, .44)) for x in np.linspace(.2, L - .2, max(2, round(L / 3)))]; o.C(0, L, z + 2.3, z + 2.42, -.32, -.16, "Madeira", (.75, .58, .44)); [o.C(x, x + .06, z + 2.42, z + 2.54, -1.8, .35, "Madeira", (.8, .62, .46)) for x in np.arange(.1, L, .5)]
def casa_bloco(o):
    o.est["cor"] = H("C98F6B"); terreo(o, "SM_Porta_Ferro_90x215"); o.painel(0, o.L, o.k - .4, o.H + .1, "Tijolo", (1.05, .92, .85), .025); z = 0; [o.C(0, o.L, q - .12, q + .1, 0, .05, "Concreto", UM, .35, furos=True) for q in np.cumsum(o.pisos)]; [o.C(x - .1, x + .1, o.k, o.H, 0, .04, "Concreto", UM, .3, furos=True) for x in np.linspace(.1, o.L - .1, max(2, round(o.L / 3)))]; andares(o, "comum")
def casa_molduras(o):
    c = o.r.choice((H("E0A526"), H("2F6B6B"), H("B5382A"), H("33373A"))); cor_(o, "F6F4EE", "E9ECEA"); terreo(o, mold=c); z = o.T; L = o.L; n = max(1, int(L / 3)); 
    for hp in o.pisos[1:]:
        for i in range(n): u = L * (i + .5) / n; w = min(1.8, L / n - .7); o.janela(u, z + .8, w, 1.4, PT, 2); [o.C(*q, 0, .32, "Pintura", c) for q in ((u - w / 2 - .16, u + w / 2 + .16, z + 2.22, z + 2.36), (u - w / 2 - .16, u + w / 2 + .16, z + .58, z + .72), (u - w / 2 - .16, u - w / 2 - .02, z + .72, z + 2.22), (u + w / 2 + .02, u + w / 2 + .16, z + .72, z + 2.22))]
        z += hp
def casa_telhadinhos(o):
    L = o.L; cor_(o, "E9D8A6", "F0E6D8", "D3B59A"); g, p, s = terreo(o); telhinha(o, p - .75, p + .75, o.k + 2.45, .55); n = max(1, int(L / 3)); z = o.T
    for hp in o.pisos[1:]: [(o.janela(L * (i + .5) / n, z + .9, 1.3, 1.2, BR, 2, 2, BR), telhinha(o, L * (i + .5) / n - .9, L * (i + .5) / n + .9, z + 2.35, .4)) for i in range(n)]; z += hp
    o.painel(0, L, o.k - .3, o.k + .7, "Tijolo", UM, .04)
def casa_floreiras(o):
    cor_(o, "FBF6EA", "F0E0D0", "E6EDE2"); terreo(o); z = o.T; L = o.L; n = max(1, int(L / 2.8))
    for hp in o.pisos[1:]: [(o.janela(L * (i + .5) / n, z + 1., 1.3, 1.25, H("3B4A3F"), 2, 2, BR), o.floreira(L * (i + .5) / n, z + .68, 1.4)) for i in range(n)]; z += hp
    [o.C(x, x + .02, o.k, o.H, .02, .05, "Madeira", BR) for x in ()]; o.vaso(.3, cor=H("A0522D")); topo(o, H("8A4B36"), .1, .2)
def casa_sacadacanto(o):
    L = o.L; c = o.est["ferro"]; cor_(o, "D7C4B0", "C6D0CC", "EBDDB8"); terreo(o); z = o.T; e = o.r.random() < .5; a, b = (.1, L * .55) if e else (L * .45, L - .1)
    for hp in o.pisos[1:]: o.W.vao((a + b) / 2, z + .12, 1.6, 2.15, "SM_PortaBalcao_160x215") if b - a > 2 else o.janela((a + b) / 2, z + 1, .9, 1.2); o.sacada(a, b, z, 1.0, "bojo", c); q = L * .78 if e else L * .22; o.janela(q, z + 1., min(1.4, L * .4 - .3), 1.2, BR, 2, 1, BR); z += hp
    topo(o, BR, .18, .12)
def casa_pilares(o):
    L = o.L; c = o.r.choice((H("9C6B4A"), H("6E7F86"), H("8C2F39"))); cor_(o, "EFEAE0", "DFE3DF"); terreo(o); X = np.linspace(.18, L - .18, max(2, round(L / 3) + 1)); [o.C(x - .16, x + .16, o.k - .2, o.H + .35, 0, .14, "Pintura", c, furos=True) for x in X]; andares(o, "moldura", c); topo(o, c, .1, .16)
def casa_tijolovitral(o):
    L = o.L; o.est["cor"] = H("E6D8C2"); terreo(o); o.painel(0, L, o.T, o.H, "Tijolo", (.95, .85, .8), .05); z = o.T; n = max(1, int(L / 2.6))
    for hp in o.pisos[1:]: [o.arco(L * (i + .5) / n, z + .7, 1.0, 1.15, H("5A3A22"), BR) for i in range(n)]; z += hp
    o.C(0, L, o.T - .08, o.T + .1, 0, .14, "Pintura", BR)
def casa_vila(o):
    """sobradinho estreito de vila: porta com bandeira, oculo e lambrequim"""
    L = o.L; b = BR; cor_(o, "9FB3BD", "D9A38C", "C4CFA8", "E8C97A"); n = max(1, int(L / 2.4))
    for i in range(n): u = L * (i + .5) / n; o.porta(u - .5 if L / n > 2.1 else u, "SM_Porta_Madeira_90x215"); L / n > 2.1 and o.janela(u + .6, o.k + .95, .85, 1.35, BR, 2, 3, b)
    andares(o, "moldura", b); m = max(4, int(L / .35)); [o.prisma([(L * i / m, o.H - .1), (L * (i + 1) / m, o.H - .1), (L * (i + .5) / m, o.H - .42)], .02, .06, "Madeira", BR) for i in range(m)]; telhinha(o, -.1, L + .1, o.H - .08, .45); o.C(0, L, o.T - .05, o.T + .06, 0, .1, "Pintura", b)
CASAS2 = [casa_colonial, casa_alpendre, casa_madeira, casa_concreto, casa_chale, casa_deco, casa_duascores, casa_grades, casa_pastilha, casa_brise, casa_reboco, casa_colunas, casa_ladrilho, casa_blocovidro, casa_escada, casa_portaozao, casa_pergola, casa_bloco, casa_molduras, casa_telhadinhos, casa_floreiras, casa_sacadacanto, casa_pilares, casa_tijolovitral, casa_vila]
# ---------------------------------------------------------------- predios
def portaria(o, c, u=None, vidro=True):
    """entrada do condominio: porta de vidro ou ferro, marquise curta, garagem e interfone"""
    L = o.L; u = (L * .5 if L < 7.5 else L * .62) if u is None else u
    if L > 4: o.abre(u, 1.9, 2.4, 1.6, parede=(.82, .80, .75)); [o.C(u + x, u + x + .05, o.k + .05, o.k + 2.4, -.12, -.06, "Aluminio", c) for x in (-.95, -.02, .9)]; o.C(u - .92, u + .92, o.k + .1, o.k + 2.36, -.1, -.09, "VidroClaro", (.5, .65, .68)); o.marquise(o.k + 2.55, 1.2, c, .14, u - 1.3, u + 1.3, False)
    else: o.porta(L / 2, "SM_Porta_Ferro_90x215", c)
    if L > 7.5: garagem(o, 1.95, cor=c)
    if L > 9.5: o.janela(L - 1.5, o.k + 1.1, 1.6, 1.2, BR)
    o.inst("SM_Interfone", *o.W.P(u + 1.15, o.k + 1.35, .0), o.W.yaw) if L > 4 else None
def colunas_jan(o, z, n, w, h, dz=1.0, cor=BR, nx=2, mold=None): [o.janela(o.L * (i + .5) / n, z + dz, w, h, cor, nx, 1, mold) for i in range(n)]
def andar_(o):
    z = o.T
    for k, hp in enumerate(o.pisos[1:]): yield k, z, hp; z += hp
def predio_varandas(o):
    c = o.est["friso"]; cor_(o, "E8E2D4", "DAD3C6"); portaria(o, PT); L = o.L; n = max(1, int(L / 4.2))
    for k, z, hp in andar_(o):
        for i in range(n): u = L * (i + .5) / n; o.janela(u, z + .14, min(2.2, L / n - .8), 2.1, BR, 2); o.sacada(u - min(1.7, L / n / 2 - .15), u + min(1.7, L / n / 2 - .15), z, 1.0, "muro", c)
def predio_pastilha(o):
    c = o.r.choice((H("4F8FA8"), H("7E9A6B"), H("B98A5A"))); cor_(o, "EDEAE0"); portaria(o, PT); L = o.L; n = max(1, int(L / 2.9)); [o.C(L * i / n - .16, L * i / n + .16, o.T, o.H, 0, .1, "Pastilha", c) for i in range(n + 1) if 0 <= i <= n]
    for k, z, hp in andar_(o): colunas_jan(o, z, n, min(1.7, L / n - .8), 1.3, .95, (.3,) * 3, 3); o.C(0, L, z - .06, z + .1, 0, .06, "Pintura", BR)
def predio_tijolo(o):
    o.est["cor"] = H("E6DCCB"); portaria(o, PT); L = o.L; o.painel(0, L, o.T, o.H, "Tijolo", (.95, .88, .82), .05); n = max(1, int(L / 2.8))
    for k, z, hp in andar_(o): colunas_jan(o, z, n, min(1.5, L / n - .7), 1.4, .85, PT, 2, BR); o.C(0, L, z - .12, z + .06, 0, .09, "Concreto")
def predio_brise(o):
    c = o.r.choice((H("8A5A3C"), H("3C5A6E"), H("5E6B4A"))); cor_(o, "E9EAE8"); portaria(o, c); L = o.L
    for k, z, hp in andar_(o): o.janela(L / 2, z + .8, L - .6, 1.5, PT, max(2, round(L / 1.4))); a, b = ((.3, L * .5), (L * .5, L - .3))[k % 2]; o.brise(z + .4, z + hp - .25, c, a, b, .35 if o.leve else .22, .26, True); o.C(0, L, z - .08, z + .08, 0, .2, "Concreto")
def predio_grelha(o):
    o.est["cor"] = H("B9B7B0"); portaria(o, H("4A4F52")); L = o.L; n = max(1, round(L / 3.2)); [o.C(L * i / n - .14 if i else 0, L * i / n + .14 if i < n else L, o.T, o.H, 0, .42, "Concreto") for i in range(n + 1)]
    for k, z, hp in andar_(o): o.C(0, L, z - .12, z + .12, 0, .4, "Concreto"); colunas_jan(o, z, n, L / n - .5, 1.7, .6, PT, 3)
def predio_vidro(o):
    c = o.r.choice((H("2B4C5E"), H("3E4A3E"), H("4A3F3A"))); o.est["cor"] = c; portaria(o, PT); L = o.L
    for k, z, hp in andar_(o): o.janela(L / 2, z + .1, L - .2, hp - .2, PT, max(2, round(L / 1.5)), 2)
    o.C(0, .3, o.k, o.H + .6, 0, .25, "Aluminio", (.6,) * 3); o.C(L - .3, L, o.T, o.H + .2, 0, .15, "Aluminio", (.6,) * 3)
def predio_conjunto(o):
    """conjunto habitacional: escada ventilada por cobogo no meio e varais nas janelas"""
    c = o.r.choice((H("C98F6B"), H("6E93A6"), H("9AAE7E"))); cor_(o, "EFE9DA"); portaria(o, c); L = o.L; u = L / 2; n = max(1, int((L / 2 - 1.1) / 2.3))
    for k, z, hp in andar_(o): o.cobogo(u - .8, u + .8, z + .3, z + hp - .2, c, .42); [o.janela(q, z + 1.05, 1.3, 1.1, BR, 2) for i in range(n) for q in (((L / 2 - 1.) * (i + .5) / n), L - (L / 2 - 1.) * (i + .5) / n) if L > 5]
    [o.C(x, x + .3, o.T, o.H + .1, 0, .06, "Pintura", c) for x in (u - 1.15, u + .85)]
def predio_deco(o):
    b = BR; cor_(o, "E9D3B0", "CBD6CE", "E3C3B4"); portaria(o, PT); L = o.L; n = max(1, int(L / 2.6))
    for k, z, hp in andar_(o): colunas_jan(o, z, n, min(1.2, L / n - .6), 1.4, .85, PT, 2, b); [o.C(0, L, z + q, z + q + .05, 0, .06, "Pintura", b, furos=True) for q in (.0, .16)]
    o.C(L / 2 - .9, L / 2 - .7, o.T, o.H + .9, 0, .2, "Pintura", b, furos=True); o.C(L / 2 + .7, L / 2 + .9, o.T, o.H + .9, 0, .2, "Pintura", b, furos=True); o.frontao([(0, .3), (.3, .3), (.3, .9), (.7, .9), (.7, .3), (1, .3)], o.est["cor"], filete=b)
def predio_blocos(o):
    """volumes coloridos alternados"""
    K = o.r.sample([H(q) for q in ("D9A441", "B5533C", "3E6E7E", "6B8E5A", "8A6A9A")], 2); o.est["cor"] = H("F2F1EC"); portaria(o, PT); L = o.L; n = max(1, int(L / 3))
    for k, z, hp in andar_(o): i = k % n; a, b = L * i / n + .08, L * (i + 1) / n - .08; colunas_jan(o, z, n, min(1.7, L / n - .8), 1.3, .95, PT); o.painel(a, b, z + .06, z + hp - .06, "Pintura", K[k % 2], .22)
def predio_sacadavidro(o):
    c = H("C9BFAE"); cor_(o, "F3EFE6", "E4E1DA"); portaria(o, H("4A3F38")); L = o.L; w = min(L * .6, 5.5); a = .15 if o.r.random() < .5 else L - w - .15; b = a + w
    for k, z, hp in andar_(o): o.janela((a + b) / 2, z + .14, w - .7, 2.25, PT, max(2, round(w / 1.2))); o.sacada(a, b, z, 1.15, "vidro"); q = b + (L - b) / 2 if a < 1 else a / 2; L - w > 1.8 and o.janela(q, z + 1.1, min(1.3, L - w - .8), 1.1, PT)
    o.painel(0 if a > 1 else b, a if a > 1 else L, o.T, o.H, "Madeira", (.8, .65, .5), .04, junta=.5) if L - w > 1.8 else None
PREDIOS = [predio_varandas, predio_pastilha, predio_tijolo, predio_brise, predio_grelha, predio_vidro, predio_conjunto, predio_deco, predio_blocos, predio_sacadavidro]
# ---------------------------------------------------------------- galpoes
def docas(o, larg=5., cor=None, cada=1):
    V = o.vagas(larg) or [o.L / 2]; [o.rolo(u, 3.0 if o.L > 3.4 else 2.4, cor or o.est["rolo"]) for i, u in enumerate(V) if i % cada == 0]; o.L > 7 and not any(abs(o.L - .7 - v) < 2.2 for v in V) and o.porta(o.L - .7, "SM_Porta_Ferro_90x215", cor or o.est["ferro"]); return V
def chapa(o, z0, z1, c, a=0., b=None, d=.06): b = o.L if b is None else b; q = .55 if o.leve else .22; [o.C(x, x + q / 2, z0, z1, 0, d, "MetalPintado", c, furos=True) for x in np.arange(a, b - q / 2, q)]
def galpao_shed(o):
    c = o.r.choice((H("B9C2C6"), H("A8B2A4"))); o.est["cor"] = H("D5D6D1"); V = docas(o); q = max(2, round(o.L / 4)); chapa(o, o.k + 3.3, o.H, c); P = [(0, .2)]
    for i in range(q): P += [(i / q, 1.4), ((i + 1) / q, .2)]
    o.frontao(P, c, mat="MetalPintado", filete=o.est["forte"]); [o.janela(o.L * (i + .5) / q, o.H - .95, min(2.4, o.L / q - .8), .6, PT, 3) for i in range(q)]
def galpao_arco(o):
    cor_(o, "D9D2C0", "C9CEC8"); docas(o); L = o.L; h = min(2.6, L * .16); o.frontao([(i / 16, .1 + h * sen(PI * i / 16)) for i in range(17)], o.est["cor"], filete=H("8E9396")); [o.C(x - .18, x + .18, o.k, o.H, 0, .16, "Concreto", furos=True) for x in np.linspace(.18, L - .18, max(2, round(L / 5) + 1))]; o.disco(L / 2, o.H + h * .4, min(.6, h * .3), .12, .16, "Escuro", UM, 16)
def galpao_tijolo(o):
    o.est["cor"] = H("E2D6C4"); V = docas(o, 4.6, H("3B4A3F")); o.painel(0, o.L, o.k - .4, o.H, "Tijolo", (.92, .82, .76), .05); n = max(1, round(o.L / 4.6)); [o.C(x - .22, x + .22, o.k, o.H + .4, 0, .2, "Tijolo", (.85, .75, .7), furos=True) for x in np.linspace(.22, o.L - .22, n + 1)]; o.H > o.k + 4.6 and [o.arco(o.L * (i + .5) / n, o.H - 1.7, min(1.6, o.L / n - 1.2), .75, H("3B4A3F"), BR) for i in range(n)]; o.C(0, o.L, o.H - .1, o.H + .1, 0, .24, "Concreto")
def galpao_docas(o):
    c = H("F2B705"); o.est["cor"] = H("DDE1E3"); V = docas(o, 4.4, H("C9CCCB")); [(o.C(u - 1.9, u - 1.6, o.k, o.k + 3.1, 0, .3, "Borracha", PT), o.C(u + 1.6, u + 1.9, o.k, o.k + 3.1, 0, .3, "Borracha", PT), o.C(u - 1.9, u + 1.9, o.k + 3.1, o.k + 3.45, 0, .35, "Borracha", PT), o.C(u - 1.6, u + 1.6, o.k + 3.5, o.k + 3.62, 0, .9, "MetalPintado", c)) for u in V if o.L > 4.2]; chapa(o, o.k + 3.7, o.H, H("BFC6C9")); o.faixas(o.H - .5, o.H, [o.est["forte"]])
def galpao_premoldado(o):
    o.est["cor"] = H("C5C3BC"); docas(o, 5.4); o.painel(0, o.L, o.k - .3, o.H, "Concreto", (1.05, 1.05, 1.02), .06, junta=2.4); n = max(1, round(o.L / 2.4)); o.H > o.k + 4.4 and [o.janela(o.L * (i + .5) / n, o.H - 1.1, min(1.9, o.L / n - .4), .6, PT, 2) for i in range(n)]; o.C(0, o.L, o.k, o.k + .5, 0, .07, "Pintura", o.est["base"], furos=True)
def galpao_vidro(o):
    c = o.est["forte"]; o.est["cor"] = H("E6E7E5"); L = o.L; V = docas(o, 5.0, PT, 2); X = [u for i, u in enumerate(o.vagas(5.0)) if i % 2]; [o.janela(u, o.k + .3, 3.2, 2.9, PT, 3, 2) for u in X]; o.painel(0, L, o.H - 1.3, o.H + .1, "Letreiro", c, .3, False, 2.4); o.C(0, L, o.k + 3.35, o.k + 3.5, 0, 1.0, "Pintura", BR); o.H - 1.3 > o.k + 4.6 and o.janela(L / 2, o.k + 3.7, L - .8, o.H - 5.2 - o.k, PT, max(2, round(L / 1.6)))
def galpao_antigo(o):
    b = BR; cor_(o, "D9B26A", "B9C7C9", "D3A58C"); docas(o, 4.8, H("5A4A3A")); L = o.L; [o.C(0, L, z, z + .1, 0, .1, "Pintura", b, furos=True) for z in (o.H - .2, o.H - .7)]; [o.C(x - .15, x + .15, o.k, o.H + .3, 0, .13, "Pintura", b, furos=True) for x in np.linspace(.15, L - .15, max(2, round(L / 4.8) + 1))]; o.frontao([(0, .5), (.2, .5), (.2, 1.), (.38, 1.), (.38, 1.6), (.62, 1.6), (.62, 1.), (.8, 1.), (.8, .5), (1, .5)], o.est["cor"], filete=b); n = max(1, round(L / 4.8)); o.H > o.k + 4.9 and [o.janela(L * (i + .5) / n, o.H - 1.75, 1.8, .9, (.3,) * 3, 4, 2) for i in range(n)]
def galpao_duplo(o):
    """chapa colorida em cima, alvenaria pintada embaixo e faixa de telha translucida"""
    A, B = o.r.choice(((H("2F5E8C"), H("E4E6E4")), (H("3E6B4A"), H("ECE8DA")), (H("8C3A2E"), H("E9E2D6")), (H("4A5560"), H("D9DDDE")))); o.est["cor"] = B; docas(o, 5.0, A); z = o.k + 3.2; chapa(o, z, o.H + .1, A); [o.C(x, x + .9, z + .3, o.H - .3, .06, .075, "VidroClaro", (.8, .85, .75)) for x in np.arange(1., o.L - 1.4, 4.)]; o.C(0, o.L, z - .08, z + .04, 0, .12, "Aluminio", CZ)
GALPOES = [industria, galpao_shed, galpao_arco, galpao_tijolo, galpao_docas, galpao_premoldado, galpao_vidro, galpao_antigo, galpao_duplo]
RETOS = {casa_chale, casa_deco, casa_colunas, casa_pergola, *PREDIOS, *GALPOES}
BEIRAL = {casa_colonial, casa_vila}
