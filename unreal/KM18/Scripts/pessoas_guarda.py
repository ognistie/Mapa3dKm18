"""Guarda-roupa: nomes das pecas e materiais. Carregado por 08_pessoas.py e 03_mapa.py; o site usa os mesmos nomes (src/jogo/visual.ts)."""
CORPOS = ("H1", "H2", "M1", "M2")
CIMA = ("camiseta", "regata", "polo", "camisa", "moletom", "jaqueta", "futebol", "manga_longa", "cropped", "vestido"); BAIXO = ("jeans", "social", "jogger", "bermuda", "short", "legging", "saia"); PES = ("tenis", "corrida", "bota", "sapatilha", "chinelo"); CABELO = ("curto", "topete", "crespo", "longo", "rabo", "coque", "trancas"); ACESS = ("bone", "capacete", "capacete_moto", "oculos", "fone", "mochila")
# tecido de cada peca: (trama, rugosidade, modo) - modo 3 = jeans com costura
TECIDO = dict(jeans=("Sarja", .82, 3), social=("Sarja", .78, 0), bermuda=("Sarja", .82, 0), jogger=("Moletom", .92, 0), moletom=("Moletom", .93, 0), jaqueta=("Sarja", .58, 0), futebol=("Malha", .52, 0), short=("Malha", .55, 0), legging=("Malha", .60, 0), manga_longa=("Malha", .62, 0), tenis=("Sarja", .75, 0), corrida=("Malha", .6, 0), bota=("Moletom", .45, 0), sapatilha=("Moletom", .38, 0), chinelo=("Moletom", .5, 0), bone=("Sarja", .8, 0), mochila=("Sarja", .7, 0), oculos=("Moletom", .25, 0), fone=("Moletom", .35, 0), capacete=("Moletom", .3, 0), capacete_moto=("Moletom", .22, 0))
PELES = ((.62, .40, .30), (.50, .30, .205), (.40, .225, .145), (.27, .145, .088), (.165, .083, .050), (.085, .042, .027)); PELOS = ((.010, .008, .007), (.028, .016, .010), (.075, .036, .016), (.30, .17, .07), (.24, .23, .22), (.20, .035, .018))
# o que cada peca esconde do corpo (partes: Tronco 1, Pernas 2, Pes 3)
TAPA = {**{k: ("Tronco",) for k in CIMA if k != "cropped"}, **{k: ("Pernas",) for k in ("jeans", "social", "jogger", "legging")}, **{k: ("Pes",) for k in ("tenis", "corrida", "bota", "sapatilha")}}
import random as _rd
_lin = lambda c: "R=%.4f G=%.4f B=%.4f" % tuple(c)
TINTAS = ((.79, .76, .69), (.26, .27, .27), (.020, .021, .024), (.016, .032, .068), (.050, .147, .292), (.014, .102, .080), (.147, .195, .042), (.687, .376, .031), (.558, .122, .024), (.371, .023, .023), (.571, .212, .275), (.109, .050, .138), (.195, .102, .051), (.546, .407, .238))
def traje(r, uniforme=None):
    """Sorteia uma pessoa coerente. Campos: corpo;pele;cabelo;corPelo;cima;cor1;cor2;estampa;baixo;cor;pes;cor;cor2;cabeca;cor;oculos;mochila;cor;barba"""
    corpo = r.choice(CORPOS); h = corpo[0] == "H"; ve = not h and r.random() < .10; cima = "vestido" if ve else r.choice(("camiseta", "camiseta", "camiseta", "regata", "polo", "polo", "camisa", "camisa", "moletom", "jaqueta", "futebol", "manga_longa") if h else ("camiseta", "camiseta", "regata", "camisa", "moletom", "jaqueta", "manga_longa", "cropped", "polo")); baixo = "-" if ve else r.choice(("jeans", "jeans", "jeans", "social", "jogger", "bermuda", "bermuda", "short") if h else ("jeans", "jeans", "jeans", "legging", "saia", "short", "social", "jogger")); pes = r.choice(("tenis", "tenis", "corrida", "chinelo", "bota") if h else ("tenis", "tenis", "corrida", "sapatilha", "sapatilha", "chinelo", "bota")); cab = r.choice(("curto", "curto", "topete", "crespo", "raspado") if h else ("longo", "longo", "rabo", "coque", "trancas", "crespo")); c1 = r.choice(TINTAS); c2 = r.choice([c for c in TINTAS if c != c1])
    if uniforme: cima, c1, c2, baixo = "polo", uniforme, TINTAS[0], r.choice(("jeans", "social")); pes = "tenis"
    cb = {"jeans": r.choice(((.045, .085, .16), (.02, .035, .07), (.11, .17, .26), (.03, .03, .035))), "social": r.choice((TINTAS[2], TINTAS[3], TINTAS[12]))}.get(baixo, r.choice(TINTAS[1:7] + TINTAS[12:])); idade = r.random(); pelo = PELOS[4] if idade > .86 else r.choice(PELOS[:3]) if r.random() < .93 else PELOS[3]
    return ";".join(str(x) for x in (corpo, _lin(r.choice(PELES)), cab, _lin(pelo), cima, _lin(c1), _lin(c2), r.choice((0, 0, 0, 1, 2) if cima in ("camiseta", "camisa", "polo", "manga_longa") else (0,)) if not uniforme else 0, baixo, _lin(cb), pes, _lin(r.choice(TINTAS[:4] + TINTAS[12:])), _lin(TINTAS[r.choice((0, 1, 2))]), "bone" if h and r.random() < .22 and not uniforme else "-", _lin(r.choice(TINTAS)), "oculos" if r.random() < .12 else "-", "mochila" if r.random() < .16 and not uniforme else "-", _lin(r.choice(TINTAS[1:7])), int(h and r.random() < .5)))
def piloto(r):
    """quem pilota moto: roupa comum com calca, calcado fechado e capacete fechado"""
    while True:
        c = traje(r).split(";")
        if c[4] != "vestido" and c[8] in ("jeans", "social", "jogger", "legging") and c[10] in ("tenis", "corrida", "bota"): break
    c[13], c[14], c[15] = "capacete_moto", _lin(r.choice((TINTAS[0], TINTAS[2], TINTAS[2], TINTAS[3], TINTAS[9], TINTAS[8], TINTAS[4]))), "-"; return ";".join(c)
PARTES = ("Rosto", "Cima", "Baixo", "Pes", "Cabelo", "Cabeca", "Oculos", "Mochila")
def veste(bp, corpo, pose=None):
    """Acrescenta a um blueprint as pecas (que seguem a pose de `corpo`), Veste(Texto) e Pisca(Dt). Usa os ajudantes de bp.py."""
    F_ = "Float (double-precision)"
    for n in PARTES:
        k = comp(bp, unreal.SkeletalMeshComponent, "Peca" + n, corpo); k.set_editor_property("visibility_based_anim_tick_option", unreal.VisibilityBasedAnimTickOption.ONLY_TICK_POSE_WHEN_RENDERED); k.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    for n, t in (("Traje", "String"), ("Campos", "Array of String"), ("RelogioPisca", F_)): var(bp, n, t, n == "Traje")
    compila(bp, True); funcao(bp, "Veste", "Peca", "Pinta", "Tapa", "Pisca"); compila(bp, True); M = f"(`self.{corpo}`)"; SKC = '"SkeletalMeshComponent Object Reference"'
    dsl(bp, f"""(fn `Veste` (params (Texto :type String)))
(fn `Peca` (params (Alvo :type {SKC}) (Nome :type String)))
(fn `Pinta` (params (Alvo :type {SKC}) (Parametro :type "Name") (Campo :type Integer)))
(fn `Tapa` (params (Fatia :type "Name") (Mostra :type Boolean)))
(fn `Pisca` (params (Dt :type "{F_}")))""", ""); compila(bp, True); A = lambda i: f"(`KismetArrayLibrary.Array_Get` (`self.Campos`) {i})"; P = lambda n: f"(`self.Peca{n}`)"; ES = lambda alvo, n, v: f"(`MeshComponent.SetScalarParameterValueOnMaterials` {alvo} \"{n}\" {v})"; OU = lambda c, L: "(or " * (len(L) - 1) + f'(== {c} "{L[0]}")' + "".join(f' (== {c} "{x}"))' for x in L[1:])
    tapa = {t: [k for k, v in TAPA.items() if t in v] for t in ("Tronco", "Pernas", "Pes")}; dentro = [k for k in CIMA if k in ("camiseta", "regata", "polo", "camisa", "futebol", "manga_longa")]
    guia = f"(`SkinnedMeshComponent.SetLeaderPoseComponent` Alvo {M} true false)"; guia = f"(if (> (`self.Estado`) 0) {guia.replace(M, f'(`self.{pose}`)')} (else {guia}))" if pose else guia
    lods = "\n".join(f"  (`SkinnedMeshComponent.ShowMaterialSection` {M} Ix Ix Mostra {i})" for i in range(4))
    if pose: lods += "\n" + lods.replace(M, f"(`self.{pose}`)")
    copia = f"(`SkinnedMeshComponent.SetSkinnedAssetAndUpdate` (`self.{pose}`) (`SkeletalMeshComponent.GetSkeletalMeshAsset` {M}) true) (bind (Lp Okp) (`KismetStringLibrary.Conv_StringToColor` {A(1)})) (`MeshComponent.SetVectorParameterValueOnMaterials` (`self.{pose}`) \"CorPele\" (`KismetMathLibrary.Conv_LinearColorToVector` Lp)) " if pose else ""
    dsl(bp, f"""(fn `Peca`
  (if (or (== Nome "-") (== Nome "")) (`SkeletalMeshComponent.SetSkeletalMeshAsset` Alvo null)
    (else
      (bind Arq (`KismetStringLibrary.Concat_StrStr` (`KismetStringLibrary.Concat_StrStr` "SKM_" {A(0)}) (`KismetStringLibrary.Concat_StrStr` "_" Nome)))
      (bind Cam (`KismetStringLibrary.Concat_StrStr` (`KismetStringLibrary.Concat_StrStr` "/Game/KM18/Pessoas/" Arq) (`KismetStringLibrary.Concat_StrStr` "." Arq)))
      (bind Ref (`KismetSystemLibrary.Conv_SoftObjPathToSoftObjRef` (`KismetSystemLibrary.MakeSoftObjectPath` Cam)))
      (bind Mal (cast `SkeletalMesh` (`KismetSystemLibrary.LoadAsset_Blocking` Ref)))
      (`SkeletalMeshComponent.SetSkeletalMeshAsset` Alvo Mal)
      (if (`KismetMathLibrary.NotEqual_ObjectObject` Alvo {M}) {guia}))))
(fn `Pinta`
  (bind (Lc Ok) (`KismetStringLibrary.Conv_StringToColor` (`KismetArrayLibrary.Array_Get` (`self.Campos`) Campo)))
  (`MeshComponent.SetVectorParameterValueOnMaterials` Alvo Parametro (`KismetMathLibrary.Conv_LinearColorToVector` Lc)))
(fn `Tapa`
  (bind Ix (`PrimitiveComponent.GetMaterialIndex` {M} Fatia))
{lods})
(fn `Veste`
  (set `self.Campos` (`KismetStringLibrary.ParseIntoArray` Texto ";" false))
  (if (>= (`KismetArrayLibrary.Array_Length` (`self.Campos`)) 19)
    (set `self.Traje` Texto)
    (bind Cb {A(2)}) (bind Ci {A(4)}) (bind Bx {A(8)}) (bind Pe {A(10)}) (bind Cc {A(13)})
    (`self.Peca` {M} "corpo") {copia}(`self.Peca` {P('Rosto')} "rosto") (`self.Peca` {P('Cima')} Ci) (`self.Peca` {P('Baixo')} Bx) (`self.Peca` {P('Pes')} Pe)
    (`self.Peca` {P('Cabelo')} (select `bool` (== Cb "raspado") :`true` "-" :`false` Cb))
    (`self.Peca` {P('Cabeca')} Cc) (`self.Peca` {P('Oculos')} {A(15)}) (`self.Peca` {P('Mochila')} {A(16)})
    (`self.Pinta` {M} "CorPele" 1) (`self.Pinta` {P('Rosto')} "CorPele" 1) (`self.Pinta` {P('Rosto')} "CorPelo" 3) (`self.Pinta` {P('Cabelo')} "CorPelo" 3)
    {ES(P('Rosto'), 'Raspado', '0.92')} {ES(P('Rosto'), 'Touca', '(select `bool` (== Cb "raspado") :`true` 0.0 :`false` 1.0)')} {ES(P('Rosto'), 'Barba', f"(* 0.85 (`KismetStringLibrary.Conv_StringToDouble` {A(18)}))")}
    (`self.Pinta` {P('Cima')} "Cor1" 5) (`self.Pinta` {P('Cima')} "Cor2" 6) {ES(P('Cima'), 'Modo', f"(`KismetStringLibrary.Conv_StringToDouble` {A(7)})")}
    (`self.Pinta` {P('Baixo')} "Cor1" 9) (`self.Pinta` {P('Baixo')} "Cor2" 9) (`self.Pinta` {P('Pes')} "Cor1" 11) (`self.Pinta` {P('Pes')} "Cor2" 12)
    (`self.Pinta` {P('Cabeca')} "Cor1" 14) (`self.Pinta` {P('Cabeca')} "Cor2" 14) (`self.Pinta` {P('Mochila')} "Cor1" 17) (`self.Pinta` {P('Mochila')} "Cor2" 17)
    (`SkeletalMeshComponent.SetMorphTarget` {P('Cabelo')} "Bone" (select `bool` (or (== Cc "bone") (or (== Cc "capacete") (== Cc "capacete_moto"))) :`true` 1.0 :`false` 0.0) false)
    (`SkeletalMeshComponent.SetMorphTarget` {P('Cima')} "Dentro" (select `bool` (and (== Bx "saia") {OU('Ci', dentro)}) :`true` 1.0 :`false` 0.0) false)
    (`self.Tapa` "Tronco" (not {OU('Ci', tapa['Tronco'])})) (`self.Tapa` "Pernas" (not {OU('Bx', tapa['Pernas'])})) (`self.Tapa` "Pes" (not {OU('Pe', tapa['Pes'])}))))
(fn `Pisca`
  (set `self.RelogioPisca` (- (`self.RelogioPisca`) Dt))
  (if (< (`self.RelogioPisca`) 0.17)
    (`SkeletalMeshComponent.SetMorphTarget` {P('Rosto')} "Pisca" (`KismetMathLibrary.FClamp` (- 1.25 (* 14.0 (`KismetMathLibrary.Abs` (- (`self.RelogioPisca`) 0.085)))) 0.0 1.0) false)
    (if (<= (`self.RelogioPisca`) 0.0)
      (`SkeletalMeshComponent.SetMorphTarget` {P('Rosto')} "Pisca" 0.0 false)
      (set `self.RelogioPisca` (`KismetMathLibrary.RandomFloatInRange` 1.8 5.5)))))"""); compila(bp)
