"""Salas das lojas exploraveis: medidas tiradas do proprio lote, distribuicao interna ilustrativa por categoria.
Eixos da sala: u ao longo da frente, v para dentro. put(modulo, u, v, giro): giro 0 olha para a rua, +90 olha para +u, -90 para -u."""
import math, numpy as np
from math import pi
TIPOS = {"Legiao Rock'n Beer": "bar", "Swift": "congelados", "Drogaria São Paulo": "farmacia", "Oxxo": "conveniencia", "Minimercado Extra": "mercado", "Salão Ponto Chic": "salao", "B2 Surf Shop Outlet": "roupas", "Drogaria Comandante Sampaio": "farmacia", "The Pet": "pet", "Comércio de Ferragens KM18 LTDA": "ferragens", "Nova Senzala Restaurante": "restaurante"}
# cor do letreiro (hex), piso, parede; aproximacao visual, sem logotipos
COR = dict(bar=("17191B", "Madeira", (.30, .13, .09)), congelados=("A5121C", "Porcelanato", (.86, .86, .85)), farmacia=("0B3C7D", "Porcelanato", (.87, .88, .89)), conveniencia=("B0101F", "Porcelanato", (.88, .86, .80)), mercado=("B5282A", "Concreto", (.86, .85, .80)), salao=("6B2737", "Madeira", (.84, .78, .74)), surfe=("0E5A6B", "Madeira", (.88, .87, .83)), pet=("2F6B4F", "Porcelanato", (.86, .88, .82)), ferragens=("D9622B", "Concreto", (.86, .85, .82)), roupas=("17408F", "Porcelanato", (.89, .88, .85)), moveis=("17181A", "Madeira", (.87, .84, .79)), construcao=("E8641B", "Concreto", (.88, .87, .83)), restaurante=("7A2E1D", "Ladrilho", (.88, .80, .66)))
ALTO = 3.0
# teto e luz de cada ramo, para nenhuma loja repetir a outra: (tipo de teto, cor, luminaria, passo em metros)
TETO = dict(bar=("laje", (.12, .11, .11), None, 0), farmacia=("modular", (1, 1, 1), "PainelLed", 2.0), conveniencia=("modular", (.96, .97, 1), "Calha", 1.9), mercado=("galpao", (.80, .80, .78), "Calha", 2.6), congelados=("gesso", (.90, .91, .92), "Plafon", 1.7), roupas=("aberto", (.035, .035, .04), "Trilho", 2.3), moveis=("ripado", (.40, .26, .15), "Plafon", 3.2), construcao=("galpao", (.62, .63, .64), "Campanula", 4.2), ferragens=("laje", (.78, .77, .74), "Calha", 2.4), pet=("pvc", (.90, .90, .87), "Plafon", 2.1), salao=("sanca", (.92, .89, .86), "Plafon", 1.8), restaurante=("ripado", (.20, .12, .075), None, 0))
PISO = dict(mercado=(1.12, 1.11, 1.06), construcao=(.86, .86, .87), ferragens=(.80, .78, .74), roupas=(.46, .46, .48), pet=(.84, .93, .88), restaurante=(1.05, .92, .78), congelados=(.94, .97, 1.))
def altura(l):
    """Pe-direito: galpao aproveita o andar alto do predio; as outras ficam em 3 m."""
    livre = l["andar"] - .5 if TETO[l["explora"]][0] == "galpao" and l.get("andar") else ALTO; return round(max(ALTO, min(4.8, livre)), 2)
def teto(m, l, W, P, alto):
    """Forro proprio do ramo. P(u, v, z) devolve o ponto no mundo, com v para dentro da loja."""
    s = l["sala"]; tipo, cor, _, _ = TETO[l["explora"]]; u0, u1, p = s["u0"], s["u1"], s["p"]; F = .18; f = lambda a, b, c, d, z, mat, k: m.face([P(a, d, z), P(b, d, z), P(b, c, z), P(a, c, z)], mat, k)
    def viga(a, b, c, d, z, h, mat, k):
        """caixa pendurada: a..b na largura, c..d na profundidade, do nivel z para baixo"""
        f(a, b, c, d, z - h, mat, k); Q = [(a, c), (b, c), (b, d), (a, d)]
        for (x, y), (x2, y2) in zip(Q, Q[1:] + Q[:1]): m.face([P(x, y, z - h), P(x2, y2, z - h), P(x2, y2, z), P(x, y, z)][::-1], mat, k)
    if tipo == "galpao":                                               # telha aparente sobre trelica de aco
        f(u0, u1, F, p, alto, "Fibro", cor); n = max(2, round(p / 3)); az = (.16, .20, .24)
        for i in range(n):
            v = F + (p - F) * (i + .5) / n; z1, z0 = alto - .06, alto - .46; k = max(3, round((u1 - u0) / .8)); X = [u0 + (u1 - u0) * j / k for j in range(k + 1)]
            for z in (z0, z1): m.tube([P(u0, v, z), P(u1, v, z)], .030, "MetalPintado", az, 6)
            for j in range(k): m.tube([P(X[j], v, z0 if j % 2 else z1), P(X[j + 1], v, z1 if j % 2 else z0)], .016, "MetalPintado", az, 5)
        return
    if tipo in ("ripado", "pvc"):                                      # tabuas de madeira afastadas, ou PVC encaixado
        larg, vao = (.11, .05) if tipo == "ripado" else (.19, .012); f(u0, u1, F, p, alto, "PinturaInterna", (.03, .028, .025) if tipo == "ripado" else tuple(k * .55 for k in cor)); v = F
        while v + larg < p: (viga if tipo == "ripado" else lambda a, b, c, d, z, h, mat, k: f(a, b, c, d, z - h, mat, k))(u0, u1, v, v + larg, alto, .035, "Madeira" if tipo == "ripado" else "Esmalte", tuple(k * 1.9 for k in cor) if tipo == "ripado" else cor); v += larg + vao
        return
    f(u0, u1, F, p, alto, dict(modular="Forro", laje="Concreto").get(tipo, "PinturaInterna"), cor)
    if tipo == "aberto":                                               # laje preta com dutos aparentes
        for k, r in ((.24, .17), (.78, .11)): u = u0 + (u1 - u0) * k; m.tube([P(u, F + .1, alto - r - .05), P(u, p - .1, alto - r - .05)], r, "Galvanizado", (.55, .56, .58), 16)
        for v in (p * .3, p * .7): m.tube([P(u0, v, alto - .05), P(u1, v, alto - .05)], .022, "MetalPintado", (.50, .04, .03), 6)
    if tipo == "laje" and l["explora"] != "bar":                       # vigas de concreto
        n = max(1, round(p / 3.6)); [viga(u0, u1, F + (p - F) * (i + 1) / (n + 1) - .09, F + (p - F) * (i + 1) / (n + 1) + .09, alto, .24, "Concreto", cor) for i in range(n)]
    if tipo == "sanca":                                                # moldura rebaixada com luz indireta
        b, h = .62, .16
        for q in ((u0, u1, F, F + b), (u0, u1, p - b, p), (u0, u0 + b, F + b, p - b), (u1 - b, u1, F + b, p - b)): viga(*q, alto, h, "PinturaInterna", cor)
        c = [(u0 + b + .02, F + b + .02), (u1 - b - .02, F + b + .02), (u1 - b - .02, p - b - .02), (u0 + b + .02, p - b - .02)]
        for (a, v), (a2, v2) in zip(c, c[1:] + c[:1]): m.tube([P(a, v, alto - .05), P(a2, v2, alto - .05)], .012, "LuzQuente", (1, 1, 1), 5)
def sala(l, dentro):
    """Maior retangulo encostado numa testada que cabe no lote."""
    best = None; q = l["q"]
    ref = l.get("ref"); lim = ref and ref.get("sala")
    for i, ln, d, n in l["fr"]:
        if ref and i != l["_prin"]: continue
        a, b = np.array(q[i]), np.array(q[(i + 1) % len(q)]); t = (b - a) / ln; n = np.array(n)
        for u0 in (lim[0],) if lim else np.arange(.25, max(.3, ln - 5), .5):
            for u1 in (lim[1],) if lim else np.arange(min(ln - .25, u0 + 13), u0 + 5.5, -.5):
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
    s = l["sala"]; _, piso, cor = COR[l["explora"]]; u0, u1, p = s["u0"], s["u1"], s["p"]; P = lambda u, v, z: W.P(u, z, -v); F = .18; z = .03; alto = altura(l); teto(m, l, W, P, alto)
    m.face([P(u0, 0, z), P(u1, 0, z), P(u1, p, z), P(u0, p, z)], "PisoMadeira" if piso == "Madeira" else piso, (.60, .47, .36) if piso == "Madeira" else PISO.get(l["explora"], (1, 1, 1)))
    cantos = [(u1, F), (u0, F), (u0, p), (u1, p)]
    for (a, b), (c, d) in zip(cantos, cantos[1:] + cantos[:1]):
        K = Parede(m, W.P(a, 0, -b)[:2], W.P(c, 0, -d)[:2], W.z)
        if b == d == F: K.v = [(u1 - v[1], u1 - v[0], v[2], v[3]) for v in W.abertos]; K.abertos = list(K.v)
        mat = "Tijolinho" if l["explora"] == "bar" and b != d or l["explora"] == "restaurante" and b == d == p else "PinturaInterna"; K.muro(z, alto, mat, (.85, .85, .85) if mat == "Tijolinho" else cor, 0., prof=.0); K.caixa(0, K.l, z, .13, 0, .014, "Granito" if piso != "Madeira" else "Madeira", furos=b == d == F)
        if l["explora"] in ("congelados", "farmacia", "conveniencia", "mercado", "roupas", "construcao", "pet", "ferragens") and b != d or (b == d == p and l["explora"] != "bar"): K.caixa(0, K.l, 2.52, 2.98, 0, .02, "Letreiro", W.forte)
OBJETO = dict(farmacia=("Caixa", "Caixa de remédio genérica"), roupas=("Tenis", "Tênis genérico"), construcao=("Lata", "Lata de tinta genérica"), ferragens=("Lata", "Lata de tinta genérica"), pet=("Bola", "Bola para cachorro"), moveis=("Vaso", "Vaso de cerâmica"), congelados=("Caixa", "Caixa de congelado genérica"), mercado=("Pote", "Pote de conserva genérico"), conveniencia=("Pote", "Pote de conserva genérico"))
def mobilia(l, W, G):
    """Devolve moveis, luzes, pessoas e pontos de interacao em coordenadas do mundo."""
    s, tipo = l["sala"], l["explora"]; u0, u1, p = s["u0"], s["u1"], s["p"]; w = u1 - u0; ud = vaos(s)[porta(s)]; I, LZ, PE, PT = [], [], [], []; alto = altura(l); giro = lambda g: math.degrees(W.yaw + g)
    def put(n, u, v, g=0., z=.03, e=1.): x = W.P(u, z, -v); I.append(["SM_" + n, *[round(k, 3) for k in x], round(giro(g), 2), e])
    def pessoa(u, v, g, papel): x = W.P(u, .03, -v); PE.append(dict(x=round(x[0], 3), y=round(x[1], 3), z=round(x[2], 3), yaw=round(giro(g), 1), papel=papel))
    def ponto(tp, u, v, z, texto, titulo="", corpo=""): x = W.P(u, z, -v); PT.append(dict(tipo=tp, x=round(x[0], 3), y=round(x[1], 3), z=round(x[2], 3), texto=texto, titulo=titulo, corpo=corpo))
    def senta(u, v, g, a, b, frente=1):
        """assento de um movel posto em (u, v, g): (a, b) no eixo do movel; quem senta olha para +y do movel, ou -y"""
        x = W.P(u + a * math.cos(g) - b * math.sin(g), .03, -(v + a * math.sin(g) + b * math.cos(g))); PT.append(dict(tipo="senta", x=round(x[0], 3), y=round(x[1], 3), z=round(x[2], 3), yaw=round(giro(g) + 90 * frente, 2), texto="Sentar", titulo="", corpo=""))
    def objeto(u, v):
        """um unico objeto por loja: sai da coluna, e examinado e volta para o mesmo lugar"""
        o, nome = OBJETO[tipo]; put("Movel_Mostruario", u, v); x = W.P(u, .94, -v); PT.append(dict(tipo="objeto", malha="SM_Movel_Obj_" + o, x=round(x[0], 3), y=round(x[1], 3), z=round(x[2], 3), yaw=round(giro(0), 2), texto="Examinar", titulo=nome, corpo="Objeto sem marca, criado para o jogo. Aperte E outra vez para devolver."))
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
                if abs(u - ud) > 1.1: put("Movel_MesaMadeira", u, v, i * .7); put("Movel_Pendente", u, v, 0, alto)
        for i in range(3): put("Movel_Quadro", u0 + .03, 1.6 + i * 1.6, pi / 2, 1.75); put("Movel_Quadro", u1 - .03, 1.6 + i * 1.6, -pi / 2, 1.75)
        for i in range(k): put("Movel_Pendente", c0 + 1.86 * (i + .5), p - 1.75, 0, alto)
        pessoa(u0 + 1.1, 2.4, .6, "cliente"); luz = (3000, 1100)
    elif tipo == "salao":
        n = max(2, int((p - 4.6) / 1.5))
        for lado, uu, g in (("esq", u0, pi / 2), ("dir", u1, -pi / 2)):
            for i in range(n): v = 3.2 + 1.5 * i; k = 1 if lado == "esq" else -1; put("Movel_Espelho", uu + k * .07, v, g); put("Movel_CadeiraSalao", uu + k * 1.15, v, g + pi)
        parede("fundo", "Movel_Lavatorio", 1.0, .75, u0 + .4, u0 + w * .55); parede("fundo", "Movel_Prateleira", 1.22, .24, u0 + w * .6, u1 - .1); put("Movel_Sofa", u0 + .5, 1.6, pi / 2); put("Movel_Caixa", u1 - 1.5, 1.7, 0); pessoa(u1 - 1.5, 2.4, 0, "atendente"); pessoa(u0 + 2.0, 3.9, pi / 2 + pi, "atendente"); senta(u0 + .5, 1.6, pi / 2, 0, -.08, -1); ponto("balcao", u1 - 1.5, 1.7, 1.1, "Ver dados do salão"); luz = (4000, 1500)
    elif tipo == "restaurante":
        put("Movel_Buffet", u0 + w / 2 - .2, p - 1.5, 0); parede("dir", "Movel_Geladeira", .79, .36, p - 2.6, p - .4, gel); put("Movel_Caixa", u1 - 1.2, 1.6, -pi / 2); pessoa(u1 - .5, 1.6, -pi / 2, "atendente"); pessoa(u0 + w / 2, p - .55, 0, "atendente"); ponto("balcao", u1 - 1.2, 1.6, 1.1, "Ver dados do restaurante"); ponto("info", u0 + w / 2 - .2, p - 1.7, 1.1, "Ver o bufê", "Bufê", "Pratos genéricos, criados para o jogo. O cardápio e os preços reais não foram verificados.")
        for i in range(max(1, int((w - .8) / 1.95))):
            for j in range(max(1, int((p - 3.4) / 2.0))):
                u, v = u0 + 1.15 + 1.95 * i, 1.5 + 2.0 * j
                if abs(u - ud) > 1.2 and u < u1 - 2.0: put("Movel_MesaRest", u, v, 0); senta(u, v, 0, -.3, -.64); senta(u, v, 0, .3, .64, -1)
        [put("Movel_Quadro", u0 + .03, 1.6 + i * 1.8, pi / 2, 1.75) for i in range(int((p - 2) / 1.8))]; pessoa(u0 + 2.0, 2.5, .4, "cliente"); luz = (3400, 1500)
    elif tipo == "moveis":                                              # ambientes montados, com corredor livre da porta ate o fundo
        k = 1 if u1 - ud > ud - u0 else -1; put("Movel_Balcao", ud, p - 1.6, 0, e=.9); pessoa(ud + .3, p - .8, 0, "atendente"); ponto("balcao", ud, p - 1.6, 1.1, "Ver dados da loja"); parede("fundo", "Movel_PainelTV", 2.0, .2, u0 + .2, ud - 1.4); parede("fundo", "Movel_PainelTV", 2.0, .2, ud + 1.4, u1 - .2); i = 0
        for a, b in ((u0, ud - .95), (ud + .95, u1)):
            for v in np.arange(1.9, p - 2.6, 2.7):
                if b - a < 2.6: put("Movel_SalaJantar" if b - a > 1.9 else "Movel_Sofa", (a + b) / 2, v, pi / 2 if b - a < 2.3 else 0); i += 1; continue
                n = max(1, int((b - a) / 3.4))
                for j in range(n): c = a + (b - a) * (j + .5) / n; put(("Movel_SalaEstar", "Movel_SalaJantar")[i % 2], c, v, 0); [senta(c, v, 0, *k) for k in (((-.42, -.74), (.42, .74, -1)) if i % 2 else ((-.67, .32, -1), (.67, .32, -1)))]; put("Movel_Pendente", c, v + (.0 if i % 2 else -.5), 0, alto); i += 1
        [put("Movel_Quadro", u0 + .03, 1.8 + 2.4 * j, pi / 2, 1.75) for j in range(int((p - 2) / 2.4))]; [put("Movel_Quadro", u1 - .03, 1.8 + 2.4 * j, -pi / 2, 1.75) for j in range(int((p - 2) / 2.4))]; objeto(min(u1 - .5, max(u0 + .5, ud + k * 1.5)), .75); pessoa(ud - k * .5, 2.6, .5, "cliente"); ponto("info", u0 + 1.6, 1.9, 1., "Ver ambiente", "Ambiente montado", "Móveis genéricos, criados para o jogo. Modelos, preços e arranjo da loja real não foram verificados."); luz = (3300, 1700)
    else:
        lado = 1 if u1 - ud > ud - u0 else -1; uc = ud + lado * 2.55                     # caixa ao lado da porta
        uc = min(u1 - 1.0, max(u0 + 1.0, uc)); put("Movel_Caixa", uc, 2.0, lado * -pi / 2); put("Movel_Cesta", ud - lado * 1.5, .9); pessoa(uc + lado * .75, 2.0, lado * -pi / 2, "atendente"); ponto("balcao", uc, 2.0, 1.1, "Ver dados da loja"); objeto(min(u1 - .5, max(u0 + .5, ud - lado * 1.35)), 2.0)
        if tipo == "farmacia":
            parede("fundo", "Movel_Remedios", 1.22, .19, u0 + .2, u1 - .2); parede("fundo", "Movel_Balcao", 2.04, 1.75, u0 + .3, u1 - 1.4); pessoa(u0 + w * .4, p - .95, 0, "farmacêutico"); ponto("balcao", u0 + w * .4, p - 1.75, 1.1, "Ver dados da farmácia"); parede("esq", "Movel_Prateleira", 1.22, .23, 1.0, p - 2.4); parede("dir", "Movel_Prateleira", 1.22, .23, 3.4 if lado > 0 else 1.0, p - 2.4); g_, va, vb = ("Higiene",), 3.7, p - 3.0
        elif tipo == "roupas":                                         # jeans na parede do fundo, provadores no canto, manequins na vitrine
            np_ = 2; parede("fundo", "Movel_JeansParede", 1.22, .23, *((u0 + .2, u1 - .3 - 1.16 * np_) if lado > 0 else (u0 + .3 + 1.16 * np_, u1 - .2))); [put("Movel_Provador", (u1 - .75 - 1.14 * i) if lado > 0 else (u0 + .75 + 1.14 * i), p - .58) for i in range(np_)]
            parede("esq", "Movel_JeansParede", 1.22, .23, 1.2 if lado > 0 else 3.4, p - 1.4); parede("dir", "Movel_Tenis", 1.22, .22, 3.4 if lado > 0 else 1.2, p - 1.4); U_ = [u for u in np.arange(u0 + .7, u1 - .4, .95) if abs(u - ud) > 1.7]; [put("Movel_Manequim" + "ABCD"[i % 4], u, .72, .2 * math.sin(i * 2)) for i, u in enumerate(U_)]; g_, va, vb = ("Arara", "MesaCamisas"), 2.7, p - 1.5
        elif tipo == "construcao":
            parede("fundo", "Movel_Ferramentas", 1.22, .06, u0 + .2, u1 - .2); parede("esq", "Movel_Pisos", 1.24, .22, 1.2 if lado > 0 else 3.4, p - .9); parede("dir", "Movel_Hidraulica", 1.24, .22, 3.4 if lado > 0 else 1.2, p - .9); put("Movel_Sacaria", ud - lado * 2.9, 1.4, pi / 2); put("Movel_CarroPrancha", ud - lado * 4.3, 1.3, .3); g_, va, vb = ("Tintas",), 3.2, p - 1.6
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
                elif tipo in ("ferragens", "construcao"): b_ = "Movel_" + ("Tintas", "Pisos", "Hidraulica", "Ferramentas")[i % 4 if tipo == "construcao" else 0]; put("Movel_Tintas", u - .21, v, -pi / 2); put(b_, u + .21, v, pi / 2)
                elif tipo in ("roupas", "pet"): put("Movel_" + g_[(i + j) % len(g_)], u, v, pi / 2)
                else: put("Movel_Gondola_" + g_[i % len(g_)], u, v, pi / 2)
        pessoa(u0 + 1.35, p * .55, pi / 2 + pi, "cliente"); ponto("info", u0 + w / 2 - (nc - 1) / 2 * 2.35, va + 1.0, 1.2, "Ver produtos", "Produtos genéricos", "Embalagens sem marca, criadas para o jogo. Este interior é ilustrativo e não representa o estoque nem o arranjo da loja real."); luz = (4600, 2100)
    nx, ny = max(1, round(w / 4)), max(1, round(p / 4))
    for i in range(nx):
        for j in range(ny): x = W.P(u0 + w * (i + .5) / nx, alto - (.12 if alto < 3.3 else .75), -p * (j + .5) / ny); LZ.append([round(k, 3) for k in x])
    _, _, lum, passo = TETO[tipo]
    if lum:
        a, b = max(1, round(w / passo)), max(1, round(p / (passo * (1.35 if lum == "Calha" else 1.))))
        for i in range(a):
            for j in range(b): put("Movel_" + lum, u0 + w * (i + .5) / a, .18 + (p - .18) * (j + .5) / b, pi / 2 if lum == "Calha" else 0, alto - (.05 if alto < 3.3 and lum == "Plafon" and tipo in ("moveis", "pet") else .5 if alto > 3.3 and lum == "Calha" else .001))
    c = W.P((u0 + u1) / 2, 0, -p / 2); e = W.P(ud, .03, 0)
    return dict(id=l["local"]["id"], nome=l["local"]["name"], tipo=tipo, chave=l.get("chave", tipo), lote=l["id"], centro=[round(k, 3) for k in c], yaw=round(math.degrees(W.yaw), 2), meio=[round(w / 2, 2), round(p / 2, 2)], entrada=[round(k, 3) for k in e], automatica=tipo != "bar", alto=alto, temperatura=dict(congelados=5600, conveniencia=5000, mercado=4700, construcao=5000, ferragens=4300, roupas=3700, pet=4400, farmacia=5200).get(tipo, luz[0]), lumens=luz[1], moveis=I, luzes=LZ, pessoas=PE, pontos=PT)
