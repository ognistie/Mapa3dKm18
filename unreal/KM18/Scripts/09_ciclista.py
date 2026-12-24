"""Cria as animacoes do ciclista (pedalar e montar) no esqueleto do Mannequin: maos no guidao, pes nos pedais, joelhos e cotovelos por cinematica inversa.
As medidas da bicicleta sao as de scripts/unreal/moveis.py. Eixos do corpo: frente +Y, direita -X, cima +Z (cm)."""
import unreal, math
EL = unreal.EditorAssetLibrary; DST = "/Game/KM18/Pessoas"; SK = EL.load_asset("/Game/Characters/Mannequins/Meshes/SK_Mannequin"); APE = unreal.AnimPoseExtensions
# ---- quaternions (x, y, z, w) e vetores
def qm(a, b): ax, ay, az, aw = a; bx, by, bz, bw = b; return (aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx, aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz)
qi = lambda q: (-q[0], -q[1], -q[2], q[3])
def qv(q, v): p = qm(qm(q, (*v, 0.)), qi(q)); return p[:3]
ad = lambda a, b: tuple(x + y for x, y in zip(a, b)); su = lambda a, b: tuple(x - y for x, y in zip(a, b)); es = lambda a, k: tuple(x * k for x in a); pt = lambda a, b: sum(x * y for x, y in zip(a, b)); mo = lambda a: math.sqrt(pt(a, a)); no = lambda a: es(a, 1 / (mo(a) or 1)); cr = lambda a, b: (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def entre(a, b):
    a, b = no(a), no(b); d = pt(a, b)
    if d < -.9999: return (0., 0., 1., 0.)
    c = cr(a, b); q = (*c, 1 + d); l = math.sqrt(sum(k * k for k in q)); return tuple(k / l for k in q)
def eixo(v, g): v = no(v); s = math.sin(math.radians(g) / 2); return (*es(v, s), math.cos(math.radians(g) / 2))
def mist(a, b, t):
    if sum(x * y for x, y in zip(a, b)) < 0: b = es(b, -1)
    q = tuple(x * (1 - t) + y * t for x, y in zip(a, b)); l = math.sqrt(sum(k * k for k in q)); return tuple(k / l for k in q)
ref = APE.get_reference_pose(SK); NOMES = [str(n) for n in APE.get_bone_names(ref)]
def bruto(n): t = APE.get_ref_bone_pose(ref, n, unreal.AnimPoseSpaces.LOCAL) if hasattr(APE, "get_ref_bone_pose") else APE.get_bone_pose(ref, n, unreal.AnimPoseSpaces.LOCAL); return (t.translation.x, t.translation.y, t.translation.z), (t.rotation.x, t.rotation.y, t.rotation.z, t.rotation.w)
def mundo(n): t = APE.get_bone_pose(ref, n, unreal.AnimPoseSpaces.WORLD); return (t.translation.x, t.translation.y, t.translation.z), (t.rotation.x, t.rotation.y, t.rotation.z, t.rotation.w)
LOCAL = {n: bruto(n) for n in NOMES}; W0 = {n: mundo(n) for n in NOMES}
# pai de cada osso, deduzido da hierarquia: mundo(pai) * local(osso) = mundo(osso)
PAI = {}
def combina(p, l): return ad(p[0], qv(p[1], l[0])), qm(p[1], l[1])
for i, n in enumerate(NOMES):
    if i == 0: PAI[n] = None; continue
    PAI[n] = min(NOMES[:i], key=lambda k: (lambda w: mo(su(w[0], W0[n][0])) + 40 * (1 - abs(sum(a * b for a, b in zip(w[1], W0[n][1])))))(combina(W0[k], LOCAL[n])))
print("ossos", len(NOMES), {k: PAI[k] for k in ("pelvis", "thigh_r", "calf_r", "foot_r", "hand_l", "index_02_l")}); print({k: [round(v, 1) for v in W0[k][0]] for k in ("pelvis", "thigh_r", "calf_r", "foot_r", "ball_r", "clavicle_r", "upperarm_r", "lowerarm_r", "hand_r", "head")})
class Pose:
    def __init__(s): s.l = {n: LOCAL[n] for n in NOMES}; s.at()
    def at(s):
        s.w = {}
        for n in NOMES: s.w[n] = s.l[n] if PAI[n] is None else combina(s.w[PAI[n]], s.l[n])
    def gira(s, n, q):                                                # rotacao no espaco do corpo
        pw = s.w[PAI[n]][1]; s.l[n] = (s.l[n][0], qm(qi(pw), qm(q, s.w[n][1]))); s.at()
    def move(s, n, p): P = s.w[PAI[n]]; s.l[n] = (qv(qi(P[1]), su(p, P[0])), s.l[n][1]); s.at()
    def mundo_rot(s, n, q): s.l[n] = (s.l[n][0], qm(qi(s.w[PAI[n]][1]), q)); s.at()
    def dois(s, a, b, c, alvo, polo):
        """Leva o osso c ate o alvo dobrando a-b-c para o lado do polo."""
        A, B, C = (s.w[k][0] for k in (a, b, c)); la, lb = mo(su(B, A)), mo(su(C, B)); d = su(alvo, A); L = min(mo(d), (la + lb) * .995); dr = no(d); x = (la * la - lb * lb + L * L) / (2 * L); h = math.sqrt(max(0., la * la - x * x)); u = su(polo, A); u = no(su(u, es(dr, pt(u, dr))))
        j = ad(A, ad(es(dr, x), es(u, h))); s.gira(a, entre(su(B, A), su(j, A))); s.gira(b, entre(su(s.w[c][0], s.w[b][0]), su(ad(A, es(dr, L)), s.w[b][0]))); return mo(d) / (la + lb)
B = lambda x, y, z: (-y * 100, x * 100, z * 100)                       # bicicleta (frente, direita, cima, metros) -> corpo (cm)
MC, PM = .285, .17; FT = lambda k: [n for n in NOMES if n.startswith(k)]
def pedal(lado, ang): s = 1 if lado == "r" else -1; a = math.radians(ang); return B(s * PM * math.cos(a), s * .125, MC - s * PM * math.sin(a))
def agarra(p, l, s, mao, cot):
    """leva a mao ao punho, palma para baixo e dedos fechados"""
    p.gira(f"clavicle_{l}", eixo((0, 0, 1), s * 3)); e_ = (p.dois(f"upperarm_{l}", f"lowerarm_{l}", f"hand_{l}", mao, cot))
    dedo = su(p.w[f"middle_01_{l}"][0], p.w[f"hand_{l}"][0]); p.gira(f"hand_{l}", entre(dedo, (-s * 1.5, 8., -3.2)))
    pal = cr(su(p.w[f"index_01_{l}"][0], p.w[f"hand_{l}"][0]), su(p.w[f"pinky_01_{l}"][0], p.w[f"hand_{l}"][0])); pal = pal if (s > 0) == PALMA else es(pal, -1); ex = no(su(p.w[f"middle_01_{l}"][0], p.w[f"hand_{l}"][0])); q_ = no(su(pal, es(ex, pt(pal, ex)))); b_ = no(su((0, 0, -1), es(ex, pt((0, 0, -1), ex)))); a_ = math.degrees(math.atan2(pt(cr(q_, b_), ex), pt(q_, b_))); p.gira(f"hand_{l}", eixo(ex, a_))
    cx = no(cr(ex, (0, 0, -1)))
    for d in ("index", "middle", "ring", "pinky"): [p.gira(f"{d}_0{i}_{l}", eixo(cx, g_)) for i, g_ in ((1, 48), (2, 62), (3, 40)) if f"{d}_0{i}_{l}" in NOMES]
    [p.gira(f"thumb_0{i}_{l}", eixo((0, 0, 1), s * g_)) for i, g_ in ((2, -18), (3, -20)) if f"thumb_0{i}_{l}" in NOMES]
    return e_
def ciclista(ang, m=1.):
    """m = 1 sentado; m < 1 mistura com a entrada pelo lado esquerdo (montar)."""
    p = Pose(); s_ = lambda a, b, t: (lambda k: k * k * (3 - 2 * k))(max(0., min(1., (t - a) / (b - a)))); g = s_(.15, .8, m); inc = 40 * g + 9 * (1 - g); X = (1., 0., 0.)
    bal = 1.1 * math.sin(math.radians(2 * ang)) * (m >= 1); quad = B(-.225, -.50 * (1 - g), 1.055 + .10 * math.sin(math.pi * s_(.1, .9, m))); quad0 = B(-.10, -.52, W0["pelvis"][0][2] / 100 - .02); quad = tuple(a * (1 - s_(0, .25, m)) + b * s_(0, .25, m) for a, b in zip(quad0, quad)); p.move("pelvis", (quad[0], quad[1], quad[2] + bal * .15)); p.gira("pelvis", eixo(X, -inc * .55))
    for n, k in (("spine_01", .15), ("spine_02", .2), ("spine_03", .25), ("spine_04", .2), ("spine_05", .1)): n in NOMES and p.gira(n, eixo(X, -inc * k * 1.1))
    for n, k in (("neck_01", .5), ("neck_02", .35), ("head", .55)): n in NOMES and p.gira(n, eixo(X, inc * k))
    ext = []
    for l, s in (("r", 1), ("l", -1)):
        ped = pedal(l, ang); al = ad(ped, (0, -11.5, 10.5)); rot = W0[f"foot_{l}"][1]                    # tornozelo atras e acima do eixo do pedal
        if m < 1:
            if l == "l": chao = (54., -4., W0["foot_l"][0][2]); k = s_(.72, 1., m); al = ad(tuple(a * (1 - k) + b * k for a, b in zip(chao, al)), (0, 0, 9 * math.sin(math.pi * k)))
            else:                                                      # perna direita passa por tras do selim
                C = [(38., 2., W0["foot_r"][0][2]), (44., -60., 62.), (4., -92., 104.), (-34., -52., 72.), al]; t = s_(.05, .8, m) * 4; i = min(3, int(t)); f = t - i; P0, P1, P2, P3 = C[max(0, i - 1)], C[i], C[i + 1], C[min(4, i + 2)]; al = tuple(.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (-a + 3 * b - 3 * c + d) * f ** 3) for a, b, c, d in zip(P0, P1, P2, P3))
        joelho = (-s * (13 if m >= 1 else 16), 200, 95); ext.append(p.dois(f"thigh_{l}", f"calf_{l}", f"foot_{l}", al, joelho)); k = 1 if m >= 1 else s_(.75, 1, m); p.mundo_rot(f"foot_{l}", qm(eixo(X, -(9 + 7 * math.sin(math.radians(ang + (0 if l == "r" else 180)))) * k), rot))
        ext.append(agarra(p, l, s, B(.335, s * .305, 1.045), B(-.15, s * .62, .85)))
    return p, ext
# sentido da palma na pose de referencia (bracos abertos para baixo): define o sinal do produto vetorial na mao direita
_c = cr(su(W0["index_01_r"][0], W0["hand_r"][0]), su(W0["pinky_01_r"][0], W0["hand_r"][0])); PALMA = pt(_c, su(W0["pelvis"][0], W0["hand_r"][0])) > 0
def grava(nome, poses, dur):
    cam = f"{DST}/{nome}"
    if EL.does_asset_exist(cam): EL.delete_asset(cam)
    f = unreal.AnimSequenceFactory(); f.set_editor_property("target_skeleton", SK); a = unreal.AssetToolsHelpers.get_asset_tools().create_asset(nome, DST, unreal.AnimSequence, f); c = a.controller; n = len(poses); c.open_bracket(unreal.Text("ciclista"), False); c.set_frame_rate(unreal.FrameRate(round((n - 1) / dur), 1), False); c.set_number_of_frames(unreal.FrameNumber(n - 1), False); g = 0
    for b in NOMES:
        try: c.add_bone_curve(b, False)
        except Exception: c.add_bone_track(b, False)
        L = [p.l[b] for p in poses]; g += bool(c.set_bone_track_keys(b, [unreal.Vector(*k[0]) for k in L], [unreal.Quat(*k[1]) for k in L], [unreal.Vector(1, 1, 1)] * n, False))
    c.close_bracket(False); EL.save_loaded_asset(a, False); print(nome, "quadros", n, "ossos gravados", g, "duracao", round(a.get_play_length(), 3))
N = 30; R_ = [ciclista(360 * i / N) for i in range(N + 1)]; print("extensao maxima (perna, braco)", round(max(e[0] for _, e in R_), 3), round(max(e[1] for _, e in R_), 3)); grava("AS_Pedala", [p for p, _ in R_], 1.)
M_ = [ciclista(0, i / 30) for i in range(31)]; grava("AS_Monta", [p for p, _ in M_], 1.)
p = R_[0][0]; print("quadro 0", {k: [round(v, 1) for v in p.w[k][0]] for k in ("pelvis", "foot_r", "ball_r", "foot_l", "ball_l", "hand_r", "middle_02_r", "hand_l", "head")}, "pedal", pedal("r", 0), pedal("l", 0))
# ---- piloto de moto: medidas de scripts/unreal/moto.py (frente = -x). banco (frente, altura), punho (frente, meia largura, altura), apoio do pe (frente, lado, altura), tronco em graus
MOTOS = dict(Street=((-.10, .845), (.345, .34, 1.04), (-.02, .20, .315), 13), Entrega=((-.10, .845), (.345, .34, 1.04), (-.02, .20, .315), 13), Naked=((-.12, .855), (.345, .35, 1.05), (-.02, .20, .315), 22), Trail=((-.12, .945), (.345, .38, 1.13), (-.02, .20, .34), 15), Scooter=((-.08, .815), (.405, .32, 1.05), (.17, .085, .316), 13), Cub=((-.12, .815), (.345, .31, 1.02), (-.02, .20, .285), 12))
def motociclista(nome, fase):
    (bx, bz), (gx, gy, gz), (px, py, pz), inc = MOTOS[nome]; p = Pose(); X = (1., 0., 0.); inc += .8 * math.sin(fase); p.move("pelvis", B(bx, 0, bz + .105)); p.gira("pelvis", eixo(X, -inc * .5 + 6)); ext = []
    for n, k in (("spine_01", .2), ("spine_02", .25), ("spine_03", .25), ("spine_04", .2), ("spine_05", .1)): n in NOMES and p.gira(n, eixo(X, -inc * k - 1.2))
    for n, k in (("neck_01", .4), ("neck_02", .3), ("head", .3)): n in NOMES and p.gira(n, eixo(X, inc * k))
    for l, s in (("r", 1), ("l", -1)):
        ext.append(p.dois(f"thigh_{l}", f"calf_{l}", f"foot_{l}", B(px - .07, s * py, pz + .092), B(1.6, s * .24, .95))); p.mundo_rot(f"foot_{l}", W0[f"foot_{l}"][1]); ext.append(agarra(p, l, s, B(gx - .085, s * (gy - .055), gz + .035), B(-.05, s * .62, .80)))
    return p, ext
def sentar(m):
    """m = 0 em pe, m = 1 sentado num assento de 46 cm, maos sobre as coxas."""
    p = Pose(); k = m * m * (3 - 2 * m); X = (1., 0., 0.); z0 = W0["pelvis"][0][2] / 100; inc = 30 * math.sin(math.pi * k) + 1.5 * k; p.move("pelvis", B(-.03 * k, 0, z0 * (1 - k) + .565 * k)); mix = lambda a, b: tuple(x * (1 - k) + y * k for x, y in zip(a, b))
    for n, f in (("spine_01", .25), ("spine_02", .25), ("spine_03", .25), ("spine_04", .15), ("spine_05", .1)): n in NOMES and p.gira(n, eixo(X, -inc * f))
    for n, f in (("neck_01", .3), ("head", .4)): n in NOMES and p.gira(n, eixo(X, inc * f))
    ext = []
    for l, s in (("r", 1), ("l", -1)):
        pe = W0[f"foot_{l}"][0]; ext.append(p.dois(f"thigh_{l}", f"calf_{l}", f"foot_{l}", mix(pe, B(.40, s * .12, pe[2] / 100)), B(1.6, s * .20, .75))); p.mundo_rot(f"foot_{l}", W0[f"foot_{l}"][1])
        q0 = p.w[f"upperarm_{l}"][0]; solta = ad(q0, B(.03, s * .07, -.50)); ext.append(p.dois(f"upperarm_{l}", f"lowerarm_{l}", f"hand_{l}", mix(solta, B(.27, s * .13, .70)), ad(q0, B(-.60, s * .25, -.30))))
        dedo = su(p.w[f"middle_01_{l}"][0], p.w[f"hand_{l}"][0]); p.gira(f"hand_{l}", entre(dedo, mix(B(.012, 0, -.08), B(.08, -s * .012, -.022)))); [p.gira(f"{d}_0{i}_{l}", eixo(no(cr(su(p.w[f"middle_01_{l}"][0], p.w[f"hand_{l}"][0]), (0, 0, -1) if k > .5 else (0, -1, 0))), g_ * .4)) for d in ("index", "middle", "ring", "pinky") for i, g_ in ((1, 20), (2, 25)) if f"{d}_0{i}_{l}" in NOMES]
    return p, ext
Q = [sentar(i / 30) for i in range(31)]; print("sentar: extensao", round(max(max(e) for _, e in Q), 3), {k: [round(v, 1) for v in Q[-1][0].w[k][0]] for k in ("pelvis", "calf_r", "foot_r", "hand_r", "head")}); grava("AS_Senta", [p for p, _ in Q], 1.)
for n in MOTOS:
    Q = [motociclista(n, 2 * math.pi * i / 24) for i in range(25)]; print(n, "extensao", round(max(max(e) for _, e in Q), 3)); grava("AS_Moto_" + n, [p for p, _ in Q], 2.4)
