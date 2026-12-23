"""Salas das lojas exploraveis: medidas tiradas do proprio lote, distribuicao interna ilustrativa por categoria.
Eixos da sala: u ao longo da frente, v para dentro. put(modulo, u, v, giro): giro 0 olha para a rua, +90 olha para +u, -90 para -u."""
import math, numpy as np
from math import pi
TIPOS = {"Legiao Rock'n Beer": "bar", "Swift": "congelados", "Drogaria São Paulo": "farmacia", "Oxxo": "conveniencia", "Minimercado Extra": "mercado", "Salão Ponto Chic": "salao", "B2 Surf Shop Outlet": "surfe", "Drogaria Comandante Sampaio": "farmacia", "The Pet": "pet", "Comércio de Ferragens KM18 LTDA": "ferragens", "Nova Senzala Restaurante": "restaurante"}
# cor do letreiro (hex), piso, parede; aproximacao visual, sem logotipos
COR = dict(bar=("17191B", "Madeira", (.30, .13, .09)), congelados=("A5121C", "Porcelanato", (.86, .86, .85)), farmacia=("0B3C7D", "Porcelanato", (.87, .88, .89)), conveniencia=("B0101F", "Porcelanato", (.88, .86, .80)), mercado=("B5282A", "Porcelanato", (.86, .85, .80)), salao=("6B2737", "Porcelanato", (.84, .78, .74)), surfe=("0E5A6B", "Madeira", (.88, .87, .83)), pet=("2F6B4F", "Porcelanato", (.86, .88, .82)), ferragens=("D9622B", "Porcelanato", (.86, .85, .82)), restaurante=("7A2E1D", "Porcelanato", (.88, .80, .66)))
ALTO = 3.0
def sala(l, dentro):
    """Maior retangulo encostado numa testada que cabe no lote."""
    best = None; q = l["q"]
    for i, ln, d, n in l["fr"]:
        a, b = np.array(q[i]), np.array(q[(i + 1) % len(q)]); t = (b - a) / ln; n = np.array(n)
        for u0 in np.arange(.25, max(.3, ln - 5), .5):
            for u1 in np.arange(min(ln - .25, u0 + 13), u0 + 5.5, -.5):
                for p in np.arange(12, 4.4, -.5):
                    if best and (u1 - u0) * p <= best[0]: break
                    if all(dentro(tuple(a + t * u - n * v), q) for u in np.linspace(u0, u1, 9) for v in np.linspace(.2, p + .2, 9)): best = ((u1 - u0) * p, i, float(u0), float(u1), float(p)); break
    return best and dict(face=best[1], u0=best[2], u1=best[3], p=best[4], n=max(1, int((best[3] - best[2]) / 3.25)))
def vaos(s): L = (s["u1"] - s["u0"]) / s["n"]; return [s["u0"] + L * (i + .5) for i in range(s["n"])]
def porta(s): return s["n"] // 2                               # vao da entrada
def frente(l, W, inst):
    s, tipo = l["sala"], l["explora"]
    for i, u in enumerate(vaos(s)):
        W.vao(u, .03, 3.0, 2.8); W.abertos.append(W.v[-1])
        if tipo == "bar": inst("SM_Loja_RoloAberto_300x280", *W.P(u, .03), W.yaw); continue
        k = "Entrada" if i == porta(s) else "Fixa"; inst(f"SM_Loja_{k}_300x280", *W.P(u, .03), W.yaw); inst(f"SM_Loja_{k}_Vidro_Transp", *W.P(u, .03), W.yaw)
def casca(m, l, W, Parede):
    """Piso, paredes internas e forro; fica sempre carregada para a vitrine nunca mostrar vazio."""
    s = l["sala"]; _, piso, cor = COR[l["explora"]]; u0, u1, p = s["u0"], s["u1"], s["p"]; P = lambda u, v, z: W.P(u, z, -v); F = .18; z = .03
    m.face([P(u0, 0, z), P(u1, 0, z), P(u1, p, z), P(u0, p, z)], "PisoMadeira" if piso == "Madeira" else piso, (.60, .47, .36) if piso == "Madeira" else (1, 1, 1))
    m.face([P(u0, p, ALTO), P(u1, p, ALTO), P(u1, F, ALTO), P(u0, F, ALTO)], "Forro", (.12, .11, .11) if l["explora"] == "bar" else (1, 1, 1))
    cantos = [(u1, F), (u0, F), (u0, p), (u1, p)]
    for (a, b), (c, d) in zip(cantos, cantos[1:] + cantos[:1]):
        K = Parede(m, W.P(a, 0, -b)[:2], W.P(c, 0, -d)[:2], W.z)
        if b == d == F: K.v = [(u1 - v[1], u1 - v[0], v[2], v[3]) for v in W.abertos]; K.abertos = list(K.v)
        mat = "Tijolo" if l["explora"] == "bar" and b != d else "PinturaInterna"; K.muro(z, ALTO, mat, (.8, .8, .8) if mat == "Tijolo" else cor, 0., prof=.0); K.caixa(0, K.l, z, .13, 0, .014, "Granito" if piso != "Madeira" else "Madeira", furos=b == d == F)
        if l["explora"] in ("congelados", "farmacia", "conveniencia", "mercado", "surfe", "pet", "ferragens") and b != d or (b == d == p and l["explora"] != "bar"): K.caixa(0, K.l, 2.52, 2.98, 0, .02, "Letreiro", W.forte)
def mobilia(l, W, G):
    """Devolve moveis, luzes, pessoas e pontos de interacao em coordenadas do mundo."""
    s, tipo = l["sala"], l["explora"]; u0, u1, p = s["u0"], s["u1"], s["p"]; w = u1 - u0; ud = vaos(s)[porta(s)]; I, LZ, PE, PT = [], [], [], []; giro = lambda g: math.degrees(W.yaw + g)
    def put(n, u, v, g=0., z=.03, e=1.): x = W.P(u, z, -v); I.append(["SM_" + n, *[round(k, 3) for k in x], round(giro(g), 2), e])
    def pessoa(u, v, g, papel): x = W.P(u, .03, -v); PE.append(dict(x=round(x[0], 3), y=round(x[1], 3), z=round(x[2], 3), yaw=round(giro(g), 1), papel=papel))
    def ponto(tp, u, v, z, texto, titulo="", corpo=""): x = W.P(u, z, -v); PT.append(dict(tipo=tp, x=round(x[0], 3), y=round(x[1], 3), z=round(x[2], 3), texto=texto, titulo=titulo, corpo=corpo))
    def geladeira(u, v, g):
        put("Movel_Geladeira", u, v, g); c, k = math.cos(g), math.sin(g); du, dn = -.37 * c - .30 * k, -.37 * k + .30 * -c; x = W.P(u + du, .03, -v - dn if False else -(v) + (-.37 * k - .30 * c) * -1)
        x = W.P(u + (-.37 * c + .30 * k), .03, -v + (.37 * k + .30 * c)); PT.append(dict(tipo="porta", x=round(x[0], 3), y=round(x[1], 3), z=round(x[2], 3), yaw=round(giro(g), 2), texto="Abrir geladeira", titulo="", corpo=""))
    def parede(lado, mod, larg, prof, a, b, f=put):
        """Enche uma parede com modulos entre as cotas a e b."""
        n = int((b - a) / larg + 1e-6); sobra = (b - a - n * larg) / 2
        for i in range(n): c = a + sobra + larg * (i + .5); f(mod, *((c, p - prof, 0) if lado == "fundo" else (u0 + prof, c, pi / 2) if lado == "esq" else (u1 - prof, c, -pi / 2)))
    gel = lambda _, u, v, g: geladeira(u, v, g)
    if tipo == "bar":
        k = int((w - 5.2) / 1.86); c0 = u1 - .4 - k * 1.86                   # bar no fundo a direita, palco a esquerda
        for i in range(k): u = c0 + 1.86 * (i + .5); put("Movel_Garrafas", u, p - .16); put("Movel_BalcaoBar", u, p - 1.75, 0, e=1.); put("Movel_Banqueta", u - .5, p - 2.6); put("Movel_Banqueta", u + .4, p - 2.6)
        put("Movel_Chopeira", c0 + 1.86, p - 1.75, 0, 1.15); put("Movel_Palco", u0 + 1.75, p - 1.15); pessoa(c0 + 2.6, p - .95, 0, "atendente"); ponto("balcao", c0 + 2.6, p - 1.75, 1.2, "Ver dados do bar"); ponto("info", u0 + 1.75, p - 1.3, 1.1, "Ver o palco", "Palco", "Instrumentos ilustrativos. A programação de shows não foi verificada; confirme nos canais do bar.")
        for i in range(int(w / 2.6)):
            for j in range(max(1, int((p - 4.2) / 2.2))):
                u, v = u0 + 1.3 + 2.6 * i, 1.5 + 2.2 * j
                if abs(u - ud) > 1.1: put("Movel_MesaMadeira", u, v, i * .7); put("Movel_Pendente", u, v, 0, ALTO)
        for i in range(3): put("Movel_Quadro", u0 + .03, 1.6 + i * 1.6, pi / 2, 1.75); put("Movel_Quadro", u1 - .03, 1.6 + i * 1.6, -pi / 2, 1.75)
        for i in range(k): put("Movel_Pendente", c0 + 1.86 * (i + .5), p - 1.75, 0, ALTO)
        pessoa(u0 + 1.1, 2.4, .6, "cliente"); luz = (3000, 1100)
    elif tipo == "salao":
        n = max(2, int((p - 4.6) / 1.5))
        for lado, uu, g in (("esq", u0, pi / 2), ("dir", u1, -pi / 2)):
            for i in range(n): v = 3.2 + 1.5 * i; k = 1 if lado == "esq" else -1; put("Movel_Espelho", uu + k * .07, v, g); put("Movel_CadeiraSalao", uu + k * 1.15, v, g + pi)
        parede("fundo", "Movel_Lavatorio", 1.0, .75, u0 + .4, u0 + w * .55); parede("fundo", "Movel_Prateleira", 1.22, .24, u0 + w * .6, u1 - .1); put("Movel_Sofa", u0 + .5, 1.6, pi / 2); put("Movel_Caixa", u1 - 1.5, 1.7, 0); pessoa(u1 - 1.5, 2.4, 0, "atendente"); pessoa(u0 + 2.0, 3.9, pi / 2 + pi, "atendente"); ponto("balcao", u1 - 1.5, 1.7, 1.1, "Ver dados do salão"); luz = (4000, 1500)
    elif tipo == "restaurante":
        put("Movel_Buffet", u0 + w / 2 - .2, p - 1.5, 0); parede("dir", "Movel_Geladeira", .79, .36, p - 2.6, p - .4, gel); put("Movel_Caixa", u1 - 1.2, 1.6, -pi / 2); pessoa(u1 - .5, 1.6, -pi / 2, "atendente"); pessoa(u0 + w / 2, p - .55, 0, "atendente"); ponto("balcao", u1 - 1.2, 1.6, 1.1, "Ver dados do restaurante"); ponto("info", u0 + w / 2 - .2, p - 1.7, 1.1, "Ver o bufê", "Bufê", "Pratos genéricos, criados para o jogo. O cardápio e os preços reais não foram verificados.")
        for i in range(max(1, int((w - .8) / 1.95))):
            for j in range(max(1, int((p - 3.4) / 2.0))):
                u, v = u0 + 1.15 + 1.95 * i, 1.5 + 2.0 * j
                if abs(u - ud) > 1.2 and u < u1 - 2.0: put("Movel_MesaRest", u, v, 0)
        [put("Movel_Quadro", u0 + .03, 1.6 + i * 1.8, pi / 2, 1.75) for i in range(int((p - 2) / 1.8))]; pessoa(u0 + 2.0, 2.5, .4, "cliente"); luz = (3400, 1500)
    else:
        lado = 1 if u1 - ud > ud - u0 else -1; uc = ud + lado * 2.55                     # caixa ao lado da porta
        uc = min(u1 - 1.0, max(u0 + 1.0, uc)); put("Movel_Caixa", uc, 2.0, lado * -pi / 2); put("Movel_Cesta", ud - lado * 1.5, .9); pessoa(uc + lado * .75, 2.0, lado * -pi / 2, "atendente"); ponto("balcao", uc, 2.0, 1.1, "Ver dados da loja")
        if tipo == "farmacia":
            parede("fundo", "Movel_Remedios", 1.22, .19, u0 + .2, u1 - .2); parede("fundo", "Movel_Balcao", 2.04, 1.75, u0 + .3, u1 - 1.4); pessoa(u0 + w * .4, p - .95, 0, "farmacêutico"); ponto("balcao", u0 + w * .4, p - 1.75, 1.1, "Ver dados da farmácia"); parede("esq", "Movel_Prateleira", 1.22, .23, 1.0, p - 2.4); parede("dir", "Movel_Prateleira", 1.22, .23, 3.4 if lado > 0 else 1.0, p - 2.4); g_, va, vb = ("Higiene",), 3.7, p - 3.0
        elif tipo == "surfe":
            parede("fundo", "Movel_Pranchas", 2.05, .34, u0 + .2, u1 - .2); parede("esq", "Movel_Tenis", 1.22, .22, 1.2 if lado > 0 else 3.4, p - .9); parede("dir", "Movel_Tenis", 1.22, .22, 3.4 if lado > 0 else 1.2, p - .9); put("Movel_Manequim", ud - lado * 2.1, .75, 0); put("Movel_Sombra", ud - lado * 3.0, .95, 0) if ud - lado * 3.9 > u0 or lado < 0 else None; g_, va, vb = ("Arara", "MesaCamisas"), 2.6, p - 1.0
        elif tipo == "pet":
            parede("fundo", "Movel_Racao", 1.25, .33, u0 + .2, u1 - .2); parede("esq", "Movel_Racao", 1.25, .33, 1.2 if lado > 0 else 3.4, p - .9); parede("dir", "Movel_Prateleira", 1.22, .23, 3.4 if lado > 0 else 1.2, p - .9); put("Movel_Caminhas", ud - lado * 2.2, 1.1, 0); g_, va, vb = ("Gondola_Higiene",), 3.0, p - 1.2
        elif tipo == "ferragens":
            parede("fundo", "Movel_Ferramentas", 1.22, .06, u0 + .2, u1 - .2); parede("esq", "Movel_Tintas", 1.22, .21, 1.2 if lado > 0 else 3.4, p - .9); parede("dir", "Movel_Ferramentas", 1.22, .06, 3.4 if lado > 0 else 1.2, p - .9); put("Movel_Sacaria", ud - lado * 2.3, 1.3, pi / 2); g_, va, vb = ("Tintas",), 3.0, p - 1.4
        elif tipo == "congelados":
            parede("fundo", "Movel_Geladeira", .79, .36, u0 + .2, u1 - .2, gel); parede("esq", "Movel_Geladeira", .79, .36, 1.2 if lado > 0 else 3.4, p - 1.0, gel); g_, va, vb = ("Freezer",), 3.6, p - 1.7
        else:
            parede("fundo", "Movel_Geladeira", .79, .36, u0 + .2, u1 - .2, gel); parede("esq", "Movel_Prateleira", 1.22, .23, 1.0 if lado > 0 else 3.6, p - .9); parede("dir", "Movel_Prateleira", 1.22, .23, 3.6 if lado > 0 else 1.0, p - .9); g_, va, vb = ("Mercearia", "Higiene"), 3.8, p - 1.9
            if tipo == "mercado": [put("Movel_Hortifruti", u0 + 1.5 + 2.1 * i, 1.6, 0) for i in range(int((ud - lado * 1.5 - u0 - 1.2) / 2.1) if lado > 0 else 0)]
        nc = max(1, int((w - 2.6) / 2.35)); nl = max(1, int((vb - va + .2) / 1.95))
        for i in range(nc):
            u = u0 + w / 2 + (i - (nc - 1) / 2) * 2.35
            for j in range(nl):
                v = va + 1.0 + 1.95 * j
                if v + .95 > vb + .3: continue
                if g_[0] == "Freezer": put("Movel_Freezer", u, v, pi / 2); put("Movel_FreezerTampa_Transp", u, v, pi / 2)
                elif tipo == "ferragens": put("Movel_Tintas", u - .21, v, -pi / 2); put("Movel_Tintas", u + .21, v, pi / 2)
                elif tipo in ("surfe", "pet"): put("Movel_" + g_[(i + j) % len(g_)], u, v, pi / 2)
                else: put("Movel_Gondola_" + g_[i % len(g_)], u, v, pi / 2)
        pessoa(u0 + 1.35, p * .55, pi / 2 + pi, "cliente"); ponto("info", u0 + w / 2 - (nc - 1) / 2 * 2.35, va + 1.0, 1.2, "Ver produtos", "Produtos genéricos", "Embalagens sem marca, criadas para o jogo. Este interior é ilustrativo e não representa o estoque nem o arranjo da loja real."); luz = (4600, 2100)
    nx, ny = max(1, round(w / 4)), max(1, round(p / 4))
    for i in range(nx):
        for j in range(ny): x = W.P(u0 + w * (i + .5) / nx, ALTO - .12, -p * (j + .5) / ny); LZ.append([round(k, 3) for k in x])
    if tipo != "bar": [put("Movel_PainelLed", u0 + w * (i + .5) / (nx * 2), p * (j + .5) / (ny * 2), 0, ALTO - .001) for i in range(nx * 2) for j in range(ny * 2)]
    c = W.P((u0 + u1) / 2, 0, -p / 2); e = W.P(ud, .03, 0)
    return dict(id=l["local"]["id"], nome=l["local"]["name"], tipo=tipo, chave=l.get("chave", tipo), lote=l["id"], centro=[round(k, 3) for k in c], yaw=round(math.degrees(W.yaw), 2), meio=[round(w / 2, 2), round(p / 2, 2)], entrada=[round(k, 3) for k in e], automatica=tipo != "bar", temperatura=luz[0], lumens=luz[1], moveis=I, luzes=LZ, pessoas=PE, pontos=PT)
