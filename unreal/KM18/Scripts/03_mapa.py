"""Monta /Game/KM18/Maps/KM18 a partir de art/unreal/layout.json. Metros (X leste, Y norte) -> cm (X, -Y, Z)."""
import unreal, json, os, math, random, collections, shutil, time
# Tres camadas: art/unreal/*.json (geografia), o que este script gera (apagado e refeito) e o subnivel KM18_Ajustes (feito a mao, nunca tocado aqui).
exec(open(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()) + "Scripts/pessoas_guarda.py", encoding="utf-8").read())
RAIZ = os.path.abspath(os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "../../art/unreal")); J = json.load(open(RAIZ + "/layout.json", encoding="utf-8"))
base = [(-27.4, 30.7), (30, 36.4), (89.7, 42.4), (97.05, -29.3), (101.7, -76.9), (63.6, -81.4), (-12, -90.5), (-19.8, -28)]
# segundo circuito: Minhoto (sul), Hildebrando (oeste), Horacio Lafer (norte), Tafarello (leste); maos conforme OpenStreetMap
base2 = [(-39.3, 146.1), (-27.4, 30.7), (-19.8, -28), (-12, -90.5), (-77, -96.4), (-148, -103.4), (-234, -111.6), (-221, 10), (-204.7, 152.3), (-171.5, 149.9), (-121.2, 144.2), (-95.6, 141.8), (-74.1, 142.6)]
def eixo(x, y):                                                        # distancia ao eixo das rotas simuladas
    m = 1e9
    for B in (base, base2):
        for (ax, ay), (bx, by) in zip(B, B[1:] + B[:1]): dx, dy = bx - ax, by - ay; t = max(0, min(1, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy))); m = min(m, math.hypot(ax + t * dx - x, ay + t * dy - y))
    return m
# carro estacionado a menos de 3,1 m do eixo (faixa 1,25 + sensor 0,7 + meia largura) trava o transito simulado
_VIA = collections.defaultdict(list)
for q in J["rotas"]: [_VIA[int(a[0] // 20) + i, int(a[1] // 20) + j].append((*a[:2], *b[:2])) for a, b in zip(q["pontos"], q["pontos"][1:] + q["pontos"][:1]) for i in (-1, 0, 1) for j in (-1, 0, 1)]
def faixa(x, y):                                                       # distancia ao centro da faixa dos circuitos do bairro (pontos a cada 16 m)
    m = 1e9
    for ax, ay, bx, by in _VIA.get((int(x // 20), int(y // 20)), ()): dx, dy = bx - ax, by - ay; t = max(0, min(1, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy or 1))); m = min(m, math.hypot(ax + t * dx - x, ay + t * dy - y))
    return m
_e = len(J["instancias"]); J["instancias"] = [e for e in J["instancias"] if not ("Carro_" in e[0] and (eixo(e[1], e[2]) < 3.1 or faixa(e[1], e[2]) < 2.2))]; print("estacionados retirados da faixa", _e - len(J["instancias"]))
EL = unreal.EditorAssetLibrary; LS = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); AS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); SO = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); BF = unreal.SubobjectDataBlueprintFunctionLibrary
MAPA = "/Game/KM18/Maps/KM18"; JOGO = globals().get("JOGO", True)
unreal.SystemLibrary.collect_garbage()
_cont = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_content_dir()) + "KM18/Maps/"
for n in ("KM18", "KM18_Ajustes"):                                     # copia dos niveis antes de remontar; ficam as tres ultimas
    if os.path.exists(_cont + n + ".umap"): d = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir()) + "CopiasMapa/"; os.makedirs(d, exist_ok=True); shutil.copy2(_cont + n + ".umap", d + time.strftime(f"{n}-%Y%m%d-%H%M%S.umap")); [os.remove(d + f) for f in sorted(f for f in os.listdir(d) if f.startswith(n + "-"))[:-3]]
MANUAL = lambda a: "KM18_Ajustes" in a.get_path_name()
if EL.does_asset_exist(MAPA): LS.load_level(MAPA); [AS.destroy_actor(a) for a in AS.get_all_level_actors() if not isinstance(a, unreal.WorldSettings) and not MANUAL(a)]
else: LS.new_level(MAPA, False)
V = lambda x, y, z: unreal.Vector(x * 100, -y * 100, z * 100)
def XF(x, y, z, yaw=0, s=1., pitch=0.): return unreal.Transform(V(x, y, z), unreal.Rotator(0, pitch, -yaw), unreal.Vector(s, s, s))
def ator(cls, loc=unreal.Vector(), rot=unreal.Rotator(), nome=None, pasta=None):
    a = AS.spawn_actor_from_class(cls, loc, rot);
    if nome: a.set_actor_label(nome)
    if pasta: a.set_folder_path(pasta)
    return a
MALHAS = {x.split(".")[-1]: x for x in EL.list_assets("/Game/KM18/Malhas", True)}
def malha(nome, pasta):
    a = AS.spawn_actor_from_object(EL.load_asset(MALHAS[nome]), unreal.Vector()); a.set_actor_label(nome); a.set_folder_path(pasta); return a
for n in MALHAS:
    if n.startswith("SM_Lote_"): malha(n, "KM18/Lotes")
    elif n.startswith("SM_Entorno_"): c = malha(n, "KM18/Entorno")
    elif n.startswith("SM_Letras_"): q = malha(n, "KM18/Letras").static_mesh_component; q.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION); q.set_editor_property("cast_shadow", False); q.set_editor_property("ld_max_draw_distance", 32000)      # nomes e simbolos das lojas, sem sombra e sem colisao
    elif n.startswith(("SM_Solo_", "SM_Sinalizacao_", "SM_Fiacao_", "SM_MurosDivisa_", "SM_Ferrovia", "SM_Estacao", "SM_Patios", "SM_Canteiro", "SM_Calcada")): malha(n, "KM18/Vias")
def comp(host, cls, nome):
    h = SO.k2_gather_subobject_data_for_instance(host)[0]; p = unreal.AddNewSubobjectParams(); p.set_editor_property("parent_handle", h); p.set_editor_property("new_class", cls); nh, err = SO.add_new_subobject(p); c = BF.get_object(BF.get_data(nh)); SO.rename_subobject(nh, unreal.Text(nome)); return c
def ism(nome, mesh, xfs, cores=None, pasta="KM18/Instancias", colide=True, dist=0, sombra=True):
    a = ator(unreal.Actor, nome=nome, pasta=pasta); c = comp(a, unreal.InstancedStaticMeshComponent, "Instancias"); c.set_static_mesh(mesh); c.set_editor_property("mobility", unreal.ComponentMobility.STATIC)
    if cores: c.set_editor_property("num_custom_data_floats", 4)
    c.add_instances(xfs, False, True)
    if cores: [c.set_custom_data_value(i, j, float(v), False) for i, k in enumerate(cores) for j, v in enumerate(k)]
    if not colide: c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    if dist: c.set_cull_distances(int(dist * .85), dist)
    c.set_editor_property("cast_shadow", sombra); return c
PORTAS = [q["entrada"] for q in J["interiores"]]                       # nada de mesa, vaso ou cavalete na passagem da porta
J["instancias"] = [e for e in J["instancias"] if e[0] not in ("SM_MesaBar", "SM_Cavalete") or all(math.dist(e[1:3], p[:2]) > 2.1 for p in PORTAS)]
grupos = collections.defaultdict(list)
for e in J["instancias"]: grupos[e[0]].append(e)
rua = ("Poste", "Semaforo", "Placa", "Abrigo", "Lixeira", "Hidrante", "Banco", "Floreira", "MesaBar", "Carro", "Moto", "Portao", "Vitrine", "Porta", "Loja", "Paraciclo")   # vaso e cavalete ficam de fora: soltos na calcada, prendiam quem anda rente a vitrine
J["instancias"] += [["SM_Vaso", *v, 0, 1., 1, 1, 1] for v in J["vasos"]]; grupos["SM_Vaso"] = [e for e in J["instancias"] if e[0] == "SM_Vaso"]
for n, L in grupos.items():
    fase = lambda e: (.5 if abs(math.cos(math.radians(e[4]))) > .7 else 0.) if "Semaforo" in n else 0.
    ism(n.replace("SM_", "Kit_"), EL.load_asset(MALHAS[n]), [XF(*e[1:4], e[4], e[5], e[9] if len(e) > 9 else 0) for e in L], [[*e[6:9], fase(e)] for e in L], colide=any(k in n for k in rua), dist=7000 if any(k in n for k in ("Numero", "Interfone", "CaixaCorreio", "Medidor")) else 30000 if any(k in n for k in ("ArCond", "Sacos", "Basculante", "BocaDe", "Poco")) else 12000 if "_Transp" in n else 0, sombra="_Transp" not in n)
r = random.Random(5); rel = J["relevo"]
RX, RY, RP, RL, RC = rel["x0"], rel["y0"], rel["passo"], len(rel["z"]), len(rel["z"][0]); A0, A1, A2, A3 = J["area"]
def alt(x, y): return rel["z"][min(RL - 1, max(0, int((y - RY) / RP)))][min(RC - 1, max(0, int((x - RX) / RP)))]
def altf(x, y):                                                      # colinas suaves alem da base de relevo (ilustrativas)
    fora = math.hypot(max(A0 - x, 0, x - A2), max(A1 - y, 0, y - A3)); b = alt(max(A0, min(A2, x)), max(A1, min(A3, y))); k = max(0, min(1, fora / 900)); return b * (1 - k) + k * (18 + 16 * math.sin(x / 410 + 1) * math.cos(y / 530) + 9 * math.sin(x / 173 + y / 211))
def anel(d0, d1):                                                     # ponto sorteado na moldura em volta do bairro
    while True:
        x, y = r.uniform(A0 - d1, A2 + d1), r.uniform(A1 - d1, A3 + d1)
        if max(A0 - x, x - A2, A1 - y, y - A3) > d0: return x, y
for i in range(10):
    L = [c for c in J["casas"] if c[2] == i]; ism(f"Horizonte_Casa_{i}", EL.load_asset(MALHAS[f"SM_Casa_Horizonte_{i}"]), [XF(c[0], c[1], altf(c[0], c[1]) - .3, c[3], 1) for c in L], pasta="KM18/Horizonte", colide=False)
for i in range(4):
    L = []
    while len(L) < 30: L.append(anel(60, 1100))
    ism(f"Horizonte_Torre_{i}", EL.load_asset(MALHAS[f"SM_Torre_Horizonte_{i}"]), [XF(x, y, altf(x, y) - 1, r.uniform(0, 90), r.uniform(.8, 1.1)) for x, y in L], pasta="KM18/Horizonte", colide=False)
# vegetacao do plugin Procedural Vegetation Editor (conteudo Epic, referenciado e nao copiado); especies nao identificadas em campo
PV = "/ProceduralVegetationEditor/SampleAssets/StarterContent/"
def veg(nome, asset, xfs, dist=0):
    a = ator(unreal.Actor, nome=nome, pasta="KM18/Vegetacao"); c = comp(a, unreal.InstancedSkinnedMeshComponent, "Instancias"); c.set_skinned_asset_and_update(EL.load_asset(PV + asset)); [c.add_instance(x, 0, True) for x in xfs]; c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    if dist: c.set_cull_distances(int(dist * .85), dist) if hasattr(c, "set_cull_distances") else [c.set_editor_property(k, v) for k, v in (("instance_start_cull_distance", int(dist * .85)), ("instance_end_cull_distance", dist))]
    return c
T = json.load(open(RAIZ + "/trecho.json", encoding="utf-8"))
_CEL = collections.defaultdict(set)
for st in T["streets"]:
    for a, b in zip(st["line"], st["line"][1:]):
        n = max(1, int(math.dist(a, b) // 15)); q = (*a, *b)
        for i in range(n + 1): _CEL[int((a[0] + (b[0] - a[0]) * i / n) // 40), int((a[1] + (b[1] - a[1]) * i / n) // 40)].add(q)
def perto(x, y):
    m = (1e9, x, y); u, v = int(x // 40), int(y // 40)
    for ax, ay, bx, by in {q for i in range(-2, 3) for j in range(-2, 3) for q in _CEL.get((u + i, v + j), ())}:
        L = (bx - ax) ** 2 + (by - ay) ** 2 or 1; t = max(0, min(1, ((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / L)); px, py = ax + t * (bx - ax), ay + t * (by - ay); m = min(m, (math.hypot(px - x, py - y), px, py))
    return m
A = J["arvores"]; arv, arb = [], []; _bb = EL.load_asset(PV + "DeciduousTree_01/PVE_Deciduous_Tree_01").get_bounds().box_extent.z * 2 / 100; print("altura nativa da arvore", round(_bb, 1))
_ac = [(q["x"], q["y"], *perto(q["x"], q["y"])[1:]) for q in J["locais"]]; _AC = collections.defaultdict(list)
for q in _ac: [_AC[int(q[0] // 40) + i, int(q[1] // 40) + j].append(q) for i in range(-2, 3) for j in range(-2, 3)]
def livre(x, y):                                                       # nada plantado entre a via e a porta de um local
    for qx, qy, bx, by in _AC.get((int(x // 40), int(y // 40)), ()):
        dx, dy = bx - qx, by - qy; t = max(0, min(1, ((x - qx) * dx + (y - qy) * dy) / (dx * dx + dy * dy or 1)))
        if math.hypot(qx + t * dx - x, qy + t * dy - y) < 2.8: return False
    return True
_n = len(A); A = [a for a in A if livre(a[0], a[1])]; print("plantio retirado de acessos", _n - len(A))
for x, y, z, k, h in A:                                              # h: altura da copa estimada por satelite, em metros
    if k == "arbusto": arb.append(XF(x, y, z - .1, r.uniform(0, 360), r.uniform(.5, 1.1)))
    else: arv.append(XF(x, y, z - .05, r.uniform(0, 360), max(.28, min(1.6, h * r.uniform(.94, 1.06) / _bb))))
for _ in range(1500):
    x, y = anel(20, 900); arv.append(XF(x, y, altf(x, y) - .2, r.uniform(0, 360), r.uniform(.8, 1.4)))
veg("Arvores", "DeciduousTree_01/PVE_Deciduous_Tree_01", arv); veg("Arbustos", "Deciduous_Shrub_01/PVE_Deciduous_Shrub_01", arb)
# canteiros: guia de concreto baixa e folhagem nas arvores de calcada
pl = []
for x, y, z, k, h in A:
    if k == "rua": pl += [XF(x + r.uniform(-.35, .35), y + r.uniform(-.35, .35), z, r.uniform(0, 360), r.uniform(.6, 1.3)) for _ in range(4)]
for e in grupos["SM_Floreira"]: c, s = math.cos(math.radians(e[4])), math.sin(math.radians(e[4])); pl += [XF(e[1] + c * t, e[2] + s * t, e[3] + .38, r.uniform(0, 360), r.uniform(.8, 1.4)) for t in (-.42, -.2, 0, .22, .44)]
pl += [XF(x + r.uniform(-.06, .06), y + r.uniform(-.06, .06), z + .38, r.uniform(0, 360), r.uniform(1., 1.5)) for x, y, z in ([*v[:3]] for v in (e[1:4] for e in grupos["SM_Vaso"])) for _ in range(3)]
veg("Folhagem", "Plant_01/PVE_Plant_01", pl, 9000); veg("Trepadeiras", "Deciduous_Shrub_01/PVE_Deciduous_Shrub_01", [XF(x, y, z - .25, r.uniform(0, 360), k) for x, y, z, k in J["trepadeiras"]])
# ambiente
sol = ator(unreal.DirectionalLight, rot=unreal.Rotator(0, -47, -128), nome="Sol", pasta="KM18/Ambiente"); d = sol.light_component; d.set_mobility(unreal.ComponentMobility.MOVABLE); d.set_intensity(75000.); d.set_editor_property("atmosphere_sun_light", True); d.set_editor_property("light_source_angle", .54); d.set_editor_property("use_temperature", True); d.set_editor_property("temperature", 5900.)
lua = ator(unreal.DirectionalLight, rot=unreal.Rotator(0, -52, 40), nome="Lua", pasta="KM18/Ambiente"); ld = lua.light_component; ld.set_mobility(unreal.ComponentMobility.MOVABLE); ld.set_intensity(0.); ld.set_editor_property("atmosphere_sun_light", False); ld.set_editor_property("light_color", unreal.Color(r=150, g=180, b=255)); ld.set_editor_property("forward_shading_priority", -1)
ceu = ator(unreal.SkyAtmosphere, nome="Atmosfera", pasta="KM18/Ambiente"); sk = ator(unreal.SkyLight, nome="LuzCeu", pasta="KM18/Ambiente").light_component; sk.set_mobility(unreal.ComponentMobility.MOVABLE); sk.set_editor_property("real_time_capture", True); sk.set_editor_property("lower_hemisphere_is_black", False)
fog = ator(unreal.ExponentialHeightFog, unreal.Vector(0, 0, -500), nome="Neblina", pasta="KM18/Ambiente"); FA = fog; fog = fog.component; fog.set_editor_property("fog_density", .0022); fog.set_editor_property("fog_height_falloff", .12); fog.set_editor_property("start_distance", 9000.)
nuv = ator(unreal.VolumetricCloud, unreal.Vector(0, 0, 0), nome="Nuvens", pasta="KM18/Ambiente")
pp = ator(unreal.PostProcessVolume, nome="Pos", pasta="KM18/Ambiente"); pp.set_editor_property("unbound", True); s = pp.get_editor_property("settings")
for k, v in dict(color_saturation=unreal.Vector4(1.1, 1.1, 1.1, 1), color_contrast=unreal.Vector4(1.05, 1.05, 1.05, 1), auto_exposure_method=unreal.AutoExposureMethod.AEM_HISTOGRAM, auto_exposure_bias=-.2, auto_exposure_min_brightness=1.8, auto_exposure_max_brightness=15., auto_exposure_speed_up=3., auto_exposure_speed_down=7., bloom_intensity=.35, vignette_intensity=.12, motion_blur_amount=.15, film_slope=.86, film_toe=.52, white_temp=6500., lumen_scene_detail=1., lumen_final_gather_quality=1., lumen_max_trace_distance=20000., local_exposure_highlight_contrast_scale=.85, local_exposure_shadow_contrast_scale=.72).items(): s.set_editor_property("override_" + k, True); s.set_editor_property(k, v)
pp.set_editor_property("settings", s)
chao = AS.spawn_actor_from_object(EL.load_asset("/Engine/BasicShapes/Plane"), unreal.Vector(0, 0, -1800)); chao.set_actor_scale3d(unreal.Vector(9000, 9000, 1)); chao.set_actor_label("ChaoDistante"); chao.set_folder_path("KM18/Horizonte"); chao.static_mesh_component.set_material(0, EL.load_asset("/Game/KM18/Materiais/MI_Grama"))
for i, (x, y, z, yaw) in enumerate(J["postes"]):                      # luminarias publicas; acendem com o ciclo do dia
    a = math.radians(yaw); l = ator(unreal.SpotLight, V(x + math.cos(a) * 2.3, y + math.sin(a) * 2.3, z + 8.5), unreal.Rotator(0, -90, 0), f"Luminaria_{i:03d}", "KM18/Luminarias"); c = l.light_component; c.set_editor_property("max_draw_distance", 9500.); c.set_editor_property("max_distance_fade_range", 2500.); c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_editor_property("intensity_units", unreal.LightUnits.LUMENS); c.set_intensity(0.); c.set_outer_cone_angle(74); c.set_inner_cone_angle(35); c.set_attenuation_radius(3400); c.set_editor_property("use_temperature", True); c.set_editor_property("temperature", 3900.); c.set_editor_property("cast_shadows", i % 2 == 0); l.tags = ["Luminaria"]
# jogo: ambiente, camera aerea, pontos do catalogo e circulacao simulada (JOGO=False monta so o cenario)
def bil(x, y):
    u, v = max(0, min(RC - 1.01, (x - RX) / RP)), max(0, min(RL - 1.01, (y - RY) / RP)); i, j = int(u), int(v); f, g = u - i, v - j; z = rel["z"]; return (z[j][i] * (1 - f) + z[j][i + 1] * f) * (1 - g) + (z[j + 1][i] * (1 - f) + z[j + 1][i + 1] * f) * g
K = lambda n: unreal.load_class(None, f"/Game/KM18/Jogo/{n}.{n}_C")
if JOGO:
    am = ator(K("BP_Ambiente"), nome="Ambiente", pasta="KM18/Jogo"); am.set_editor_property("Sol", sol); am.set_editor_property("Lua", lua); am.set_editor_property("Neblina", FA); am.set_editor_property("Ceu", sk.get_owner()); am.set_editor_property("Hora", 15.6)
    ator(K("BP_CameraAerea"), V(35, -20, 4), nome="CameraAerea", pasta="KM18/Jogo")
    CAT = json.load(open(RAIZ + "/../../public/data/catalogo.json", encoding="utf-8")); D = {q["id"]: q for q in CAT["locais"]}; LJ = {q["id"]: q for q in J["interiores"]}; prio = lambda q: (q["id"] not in LJ, D[q["id"]]["grupo"] != "Transporte", q["associacao"] == "coordenada da fonte", D[q["id"]]["estado"] == "a-verificar")
    for q in sorted(J["locais"], key=prio):                            # a ordem define quem ganha o espaco quando rotulos disputam a tela
        w = ator(K("BP_Local"), V(q["x"], q["y"], q["z"]), nome="Local_" + D[q["id"]]["nome"][:40], pasta="KM18/Locais"); w.set_editor_property("Id", q["id"]); w.set_editor_property("Nome", D[q["id"]]["nome"][:34]); w.set_editor_property("Destaque", q["id"] in LJ or D[q["id"]]["grupo"] == "Transporte"); w.set_editor_property("Chegada", V(q["cx"], q["cy"], q["cz"]))
    for i, e in enumerate(e for e in J["instancias"] if e[0] == "SM_Banco"):      # sentar nos bancos da rua, de frente para o lado mais aberto
        g = max((e[4] + 90, e[4] - 90), key=lambda g: -eixo(e[1] + 1.5 * math.cos(math.radians(g)), e[2] + 1.5 * math.sin(math.radians(g)))); a = ator(K("BP_Interacao"), V(*e[1:4]), unreal.Rotator(0, 0, -g), f"Banco_{i}", "KM18/Interacoes"); a.set_editor_property("Tipo", "senta"); a.set_editor_property("Texto", "Sentar")
    # lojas: cada interior e um subnivel carregado por proximidade (BP_Loja); a casca da sala faz parte do lote e fica sempre
    MUNDO = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); ELU = unreal.EditorLevelUtils
    # os moveis sao modelos compartilhados: uma copia oculta de cada um evita a travada ao chegar perto da primeira loja
    for n in sorted({e[0] for q in J["interiores"] for e in q["moveis"]}): ism("Acervo_" + n[3:], EL.load_asset(MALHAS[n]), [XF(0, 0, -40)], pasta="KM18/Acervo", colide=False, sombra=False).get_owner().set_actor_hidden_in_game(True)
    for q in J["interiores"]:
        ch = q["chave"]; nv = f"KM18_Loja_{ch}"; cam = f"/Game/KM18/Maps/Lojas/{nv}"; ls = unreal.GameplayStatics.get_streaming_level(MUNDO, nv) or (ELU.add_level_to_world(MUNDO, cam, unreal.LevelStreamingDynamic) if EL.does_asset_exist(cam) else ELU.create_new_streaming_level(unreal.LevelStreamingDynamic, cam, False)); ls.set_editor_property("initially_loaded", False); ls.set_editor_property("initially_visible", False); LS.set_current_level_by_name("KM18")
        antes = set(AS.get_all_level_actors()); mv = collections.defaultdict(list); [mv[e[0]].append(e) for e in q["moveis"]]; pasta = f"Loja {ch}"
        for n, L in mv.items(): ism("Loja_" + n[3:], EL.load_asset(MALHAS[n]), [XF(*e[1:4], e[4], e[5]) for e in L], pasta=pasta, colide=not any(k in n for k in ("Painel", "Pendente", "Quadro", "Calha", "Trilho", "Plafon", "Campanula")), sombra="_Transp" not in n)
        for i, (x, y, z) in enumerate(q["luzes"]):
            l = ator(unreal.SpotLight, V(x, y, z), unreal.Rotator(0, -90, 0), f"LuzLoja_{ch}_{i}", pasta); c = l.light_component; c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_editor_property("intensity_units", unreal.LightUnits.LUMENS); c.set_intensity(14000.); c.set_outer_cone_angle(79); c.set_inner_cone_angle(50); c.set_attenuation_radius(560 if q.get("alto", 3.) < 3.3 else 720); c.set_editor_property("cast_shadows", i == len(q["luzes"]) // 2); c.set_editor_property("max_draw_distance", 2600.); c.set_editor_property("max_distance_fade_range", 500.); c.set_editor_property("use_temperature", True); c.set_editor_property("temperature", float(q["temperatura"])); l.tags = ["LuzLoja"]
        for i, e in enumerate(q["pessoas"]):
            a = ator(K("BP_PedestreSimulado"), V(e["x"], e["y"], e["z"]), unreal.Rotator(0, 0, -e["yaw"]), f"Pessoa_{ch}_{i}", pasta); rp = _rd.Random(f"{ch}{i}"); a.set_editor_property("Traje", traje(rp, TINTAS[(3, 5, 9, 11, 6)[sum(map(ord, ch)) % 5]] if i == 0 else None)); a.set_editor_property("Dist", float(i) * .7)
        for i, e in enumerate(q["pontos"]):
            a = ator(K("BP_Interacao"), V(e["x"], e["y"], e["z"]), unreal.Rotator(0, 0, -e.get("yaw", 0)), f"Interacao_{ch}_{i}", pasta); [a.set_editor_property(k, x) for k, x in dict(Tipo=e["tipo"], Texto=e["texto"], Titulo=e["titulo"], Corpo=e["corpo"], IdLocal=q["id"]).items()]
            if e["tipo"] == "objeto": [k.set_static_mesh(EL.load_asset(MALHAS[e["malha"]])) for k in a.get_components_by_class(unreal.StaticMeshComponent)]
            if e["tipo"] == "porta": [k.set_static_mesh(EL.load_asset(MALHAS["SM_Movel_GeladeiraPorta_Transp"])) for k in a.get_components_by_class(unreal.StaticMeshComponent)]
        # A sala faz parte da malha do lote e o Lumen nao a enxerga por dentro: estas caixas ocultas dao a ele piso, paredes e teto, e barram o ceu.
        ya = math.radians(q["yaw"]); ex, ey = (math.cos(ya), math.sin(ya)), (math.sin(ya), -math.cos(ya)); mw, mp = q["meio"]; zc = q["entrada"][2]
        for i, (lx, ly, lz, sx, sy, sz, mt) in enumerate(((0, 0, zc - .23, 2 * mw, 2 * mp, .5, "Porcelanato"), (0, 0, zc + q.get("alto", 3.) + .22, 2 * mw + .3, 2 * mp + .2, .5, "Forro"), (-mw - .08, 0, zc + q.get("alto", 3.) / 2, .2, 2 * mp, q.get("alto", 3.), "PinturaInterna"), (mw + .08, 0, zc + q.get("alto", 3.) / 2, .2, 2 * mp, q.get("alto", 3.), "PinturaInterna"), (0, -mp - .08, zc + q.get("alto", 3.) / 2, 2 * mw, .2, q.get("alto", 3.), "PinturaInterna"))):
            a = AS.spawn_actor_from_object(EL.load_asset("/Engine/BasicShapes/Cube"), V(q["centro"][0] + ex[0] * lx + ey[0] * ly, q["centro"][1] + ex[1] * lx + ey[1] * ly, lz), unreal.Rotator(0, 0, -q["yaw"])); a.set_actor_scale3d(unreal.Vector(sx, sy, sz)); a.set_actor_label(f"LuzInterna_{ch}_{i}"); a.set_folder_path(pasta); a.set_actor_hidden_in_game(True)
            k = a.static_mesh_component; k.set_material(0, EL.load_asset(f"/Game/KM18/Materiais/MI_{mt}")); k.set_visibility(False); k.set_editor_property("cast_shadow", False); k.set_editor_property("affect_indirect_lighting_while_hidden", True); k.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        novos = [a for a in AS.get_all_level_actors() if a not in antes]; print(nv, "movidos", ELU.move_actors_to_level(novos, ls, False, False), "de", len(novos)); LS.set_current_level_by_name("KM18")
        b = ator(K("BP_Loja"), V(*q["entrada"]), unreal.Rotator(0, 0, -q["yaw"]), "Loja_" + q["nome"][:30], "KM18/Locais"); cl = unreal.MathLibrary.inverse_transform_location(b.get_actor_transform(), V(*q["centro"])); [b.set_editor_property(k, x) for k, x in dict(IdLocal=q["id"], Nome=q["nome"], Nivel=nv, Automatica=q["automatica"], Meio=unreal.Vector(q["meio"][0] * 100, q["meio"][1] * 100, 0), Centro=cl).items()]
        for k, lado in zip(sorted(b.get_components_by_class(unreal.StaticMeshComponent), key=lambda k: k.get_name()), (-1, 1)): k.set_editor_property("relative_location", unreal.Vector(lado * 50., 0, 0)); k.set_editor_property("visible", q["automatica"]); k.set_collision_enabled(unreal.CollisionEnabled.QUERY_AND_PHYSICS if q["automatica"] else unreal.CollisionEnabled.NO_COLLISION)
    for q in J["interiores"]:                                          # piso mais de 28 cm acima da calcada ganha um degrau: o passo maximo da pessoa e 38 cm
        cz = next(l["cz"] for l in J["locais"] if l["id"] == q["id"]); ex, ey, ez = q["entrada"]; ya = math.radians(q["yaw"]); sobe = ez - cz
        if sobe < .28: continue
        d = AS.spawn_actor_from_object(EL.load_asset("/Engine/BasicShapes/Cube"), V(ex + math.sin(ya) * .3, ey - math.cos(ya) * .3, ez - sobe / 2 - .2), unreal.Rotator(0, 0, -q["yaw"])); d.set_actor_scale3d(unreal.Vector(2.3, .56, .4)); d.set_actor_label("Degrau_" + q["nome"][:30]); d.set_folder_path("KM18/Locais"); d.static_mesh_component.set_material(0, EL.load_asset("/Game/KM18/Materiais/MI_Concreto")); print("degrau", q["nome"], round(sobe, 2))
    # limite navegavel: contorno do IBGE afastado 45 m, somado a frente da estacao; paredes invisiveis que nao afetam a camera
    def parede(nome, x, y, a, b, g=0.):
        p = AS.spawn_actor_from_object(EL.load_asset("/Engine/BasicShapes/Cube"), V(x, y, 20), unreal.Rotator(0, 0, -g)); p.set_actor_scale3d(unreal.Vector(a, b, 90)); p.set_actor_label(nome); p.set_folder_path("KM18/Jogo"); p.set_actor_hidden_in_game(True); m = p.static_mesh_component; m.set_visibility(False); m.set_editor_property("cast_shadow", False); m.set_collision_profile_name("InvisibleWall"); [m.set_collision_response_to_channel(k, unreal.CollisionResponseType.ECR_IGNORE) for k in (unreal.CollisionChannel.ECC_CAMERA, unreal.CollisionChannel.ECC_VISIBILITY)]
    for i, (a, b) in enumerate(zip(J["cerca"], J["cerca"][1:] + J["cerca"][:1])): L_ = math.dist(a, b); parede(f"Limite_{i:02d}", (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, L_ + 1, 1, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))
    def rota(nome, off, inv, tipo, corte, base=base):
        n = len(base); L = []
        def folga(a, b): return off + (math.copysign(2., off) if tipo == "calcada" and max(a[1], b[1]) < -75 else 0)   # Hildebrando: meia pista de 6,4 m, contra 4,4 m nas demais
        for i in range(n):                                             # desloca cada lado para dentro (+) ou para fora (-) e cruza as duas retas
            a, b, c = base[i - 1], base[i], base[(i + 1) % n]; d1, d2 = math.atan2(b[1] - a[1], b[0] - a[0]), math.atan2(c[1] - b[1], c[0] - b[0]); n1, n2 = (math.sin(d1), -math.cos(d1)), (math.sin(d2), -math.cos(d2)); o1, o2 = folga(a, b), folga(b, c); k = n1[0] * n2[1] - n1[1] * n2[0]
            L.append((b[0] + (o1 * n2[1] - o2 * n1[1]) / k, b[1] + (o2 * n1[0] - o1 * n2[0]) / k) if abs(k) > .05 else (b[0] + n1[0] * (o1 + o2) / 2, b[1] + n1[1] * (o1 + o2) / 2))
        P = []
        for i in range(n):
            a, b, c = L[i - 1], L[i], L[(i + 1) % n]; da, dc = math.dist(a, b), math.dist(b, c)
            for q, e, dd in ((a, 1, da), (None, 0, 1), (c, 1, dc)): P.append(b if q is None else (b[0] + (q[0] - b[0]) * corte / dd, b[1] + (q[1] - b[1]) * corte / dd)) if q is not None or corte < 1.5 else P.append(tuple(.5 * b[z] + .25 * (P[-1][z] + b[z] + (c[z] - b[z]) * corte / dc) for z in (0, 1)))
            m = int(math.dist(b, c) // 14)
            for j in range(1, m): t = j / m; P.append((b[0] + (c[0] - b[0]) * t, b[1] + (c[1] - b[1]) * t)) if corte < dc * t < dc - corte else None
        if inv: P.reverse()
        a = ator(K("BP_Rota"), nome=nome, pasta="KM18/Simulacao"); a.tags = [nome]; a.set_editor_property("Tipo", tipo); sp = a.get_component_by_class(unreal.SplineComponent); sp.set_spline_points([V(x, y, bil(x, y) + (.17 if tipo == "calcada" else .02)) for x, y in P], unreal.SplineCoordinateSpace.WORLD, True); sp.set_closed_loop(True, True); [sp.set_spline_point_type(q, unreal.SplinePointType.LINEAR, False) for q in range(len(P))] if tipo == "calcada" else None; sp.update_spline(); sp.set_editor_property("spline_has_been_edited", True); sp = a.get_component_by_class(unreal.SplineComponent); _pol = sum(math.dist(u, v) for u, v in zip(P, P[1:] + P[:1])); assert abs(sp.get_spline_length() / 100 / _pol - 1) < .03, f"{nome}: laco na curva ({sp.get_spline_length() / 100:.0f} contra {_pol:.0f} m)"; return a, sp.get_spline_length()
    R1, R2 = rota("Rota_Horaria", 1.25, False, "via", 6.), rota("Rota_Oeste", 1.25, False, "via", 6., base2); C1, C2 = rota("Calcada_Interna", 5.7, False, "calcada", 1.), rota("Calcada_Externa", -5.8, True, "calcada", 1.)
    def trilha(nome, tipo, P):
        a = ator(K("BP_Rota"), nome=nome, pasta="KM18/Simulacao"); a.tags = [nome]; a.set_editor_property("Tipo", tipo); sp = a.get_component_by_class(unreal.SplineComponent); sp.set_spline_points([V(*p) for p in P], unreal.SplineCoordinateSpace.WORLD, True); sp.set_closed_loop(True, True); [sp.set_spline_point_type(q, unreal.SplinePointType.LINEAR, False) for q in range(len(P))]; sp.update_spline(); sp.set_editor_property("spline_has_been_edited", True); return a, a.get_component_by_class(unreal.SplineComponent).get_spline_length()
    J["calcadas"] = [q for q in J["calcadas"] if sum(math.dist(a[:2], b[:2]) for a, b in zip(q["pontos"], q["pontos"][1:])) > 120]   # contorno curto demais vira vaivem
    RN = [(trilha("Rota_" + q["nome"], "via", q["pontos"]), q["carros"]) for q in J["rotas"]]; CN = [(trilha("Passeio_" + q["nome"], "calcada", q["pontos"]), q["pessoas"]) for q in J["calcadas"]]
    CORES = [(.75, .75, .73), (.05, .05, .055), (.42, .43, .44), (.20, .205, .215), (.75, .75, .73), (.32, .03, .03), (.04, .09, .2), (.05, .05, .055), (.38, .33, .26), (.10, .16, .11), (.42, .43, .44), (.22, .07, .03)]; TV = [(.40, .02, .02), (.02, .02, .024), (.04, .10, .30), (.70, .70, .68), (.55, .16, .02), (.12, .12, .13)]
    VD = json.load(open(os.path.join(RAIZ, "veiculos.json"), encoding="utf-8")); CA, MO = [n for n, k in dict(VD["frota"], Furgao=1, Van=1).items() for _ in range((k + 1) // 2)], list(VD["motos"]); r9 = _rd.Random(18); fila = {"c": [], "m": [], "t": [], "u": []}
    def tira(k, base, ult=[None]):                                     # esgota o baralho antes de repetir modelo ou cor
        if not fila[k]: fila[k] = r9.sample(list(range(len(base))), len(base))
        return base[fila[k].pop()]
    for z, (R, n) in enumerate(((R1, 6), (R2, 6), *RN)):
        for i in range(n):
            moto = (i + z) % 4 == 3; nm = tira("m" if moto else "c", MO if moto else CA); d = VD["motos" if moto else "carros"][nm]; cor = tira("u" if moto else "t", TV if moto else CORES)
            e = ator(K("BP_VeiculoSimulado"), unreal.Vector(0, 0, 100 * i), nome=f"Veiculo_{z}{i}", pasta="KM18/Simulacao")
            for k, v in (("Rota", R[0]), ("Dist", R[1] * (i + .3) / n), ("Cruzeiro", (700. if z < 2 else 980. if z == 2 else 760.) + 40 * (i % 6)), ("Raio", (d["r"][0] if moto else d["r"]) * 100), ("Moto", moto)): e.set_editor_property(k, v)
            if moto: g = ator(K("BP_PedestreSimulado"), unreal.Vector(0, 0, 100 * i), nome=f"Piloto_{z}{i}", pasta="KM18/Simulacao"); g.set_editor_property("Traje", piloto(_rd.Random(f"m{z}{i}"))); g.set_editor_property("Assento", EL.load_asset("/Game/KM18/Pessoas/AS_Moto_" + nm)); e.set_editor_property("Piloto", g)
            pega = lambda n, e=e: next(c for c in e.get_components_by_class(unreal.StaticMeshComponent) if c.get_name() == n)      # buscar sempre de novo: cada propriedade alterada recria os componentes
            pega("Malha").set_editor_property("num_custom_data_floats", 4); pega("Malha").set_editor_property("static_mesh", EL.load_asset(MALHAS[("SM_MotoM_" if moto else "SM_CarroM_") + nm])); pega("Malha").add_instance(unreal.Transform()); [pega("Malha").set_custom_data_value(0, q, x, True) for q, x in enumerate(cor)]
            pega("Freio").set_editor_property("static_mesh", EL.load_asset(MALHAS["SM_Freio_" + ("Moto" if moto else "") + nm]))
            for q, (x, lado) in {"RodaDE": (0, 1), "RodaDD": (0, -1), "RodaTE": (1, 1), "RodaTD": (1, -1)}.items():
                if moto and lado < 0: continue
                rr = d["r"][x] if moto else d["r"]; pega(q).set_editor_property("static_mesh", EL.load_asset(MALHAS[f"SM_Roda_Moto_{int(d['liga'])}" if moto else f"SM_Roda_Carro_{d['aro']}_{'E' if lado > 0 else 'D'}"]))
                pega(q).set_editor_property("relative_location", unreal.Vector(d["x"][x] * 100, 0 if moto else -lado * d["y"] * 100, rr * 100)); pega(q).set_editor_property("relative_scale3d", unreal.Vector(*[rr / (.30 if moto else .33)] * 3))
    for z, (R, n) in enumerate(((C1, 9), (C2, 9), *CN)):
        for i in range(n):
            e = ator(K("BP_PedestreSimulado"), unreal.Vector(0, 300, 100 * i), nome=f"Pedestre_{z}{i}", pasta="KM18/Simulacao"); e.set_editor_property("Rota", R[0]); e.set_editor_property("Dist", R[1] * (i + r.random() * .7) / n); e.set_editor_property("Cruzeiro", r.uniform(105, 150)); e.set_editor_property("Lado", r.uniform(-45, 45)); e.set_editor_property("Traje", traje(_rd.Random(f"p{z}{i}")))
    TINTA = [(.42, .03, .025), (.02, .10, .24), (.03, .16, .11), (.62, .60, .55)]
    for q in J["bicicletas"]:                                          # cada bicicleta e um ator: fica onde for deixada ate o jogo fechar
        e = ator(K("BP_Bicicleta"), V(q["x"], q["y"], q["z"]), unreal.Rotator(0, 0, -q["yaw"]), "Bicicleta_" + q["id"], "KM18/Bicicletas"); e.set_editor_property("Id", q["id"]); e.set_editor_property("Cor", unreal.Vector(*TINTA[q["cor"]]))
    unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_world_settings().set_editor_property("default_game_mode", K("BP_Modo"))
sx, sy = -42.5, 24.3; ps = ator(unreal.PlayerStart, V(sx, sy, alt(sx, sy) + 1.6), unreal.Rotator(0, 0, -5), "Inicio", "KM18")
_m = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); _aj = "/Game/KM18/Maps/KM18_Ajustes"
if not unreal.GameplayStatics.get_streaming_level(_m, "KM18_Ajustes"):  # sempre carregado; so recebe o que for colocado a mao no editor
    _l = unreal.EditorLevelUtils.add_level_to_world(_m, _aj, unreal.LevelStreamingAlwaysLoaded) if EL.does_asset_exist(_aj) else unreal.EditorLevelUtils.create_new_streaming_level(unreal.LevelStreamingAlwaysLoaded, _aj, False); LS.set_current_level_by_name("KM18")
print("ajustes manuais preservados", sum(MANUAL(a) and not isinstance(a, unreal.WorldSettings) for a in AS.get_all_level_actors()))
LS.save_all_dirty_levels(); LS.save_current_level(); print("atores", len(AS.get_all_level_actors()), "grupos", len(grupos), "arvores", len(arv), len(arb), len(pl))
# As splines so sobrevivem ao recarregamento com "Override Construction Script"; sem isso a simulacao fica parada na origem, sem erro.
LS.load_level("/Game/KM18/Maps/KM18"); _r = {a.get_actor_label(): round(a.get_component_by_class(unreal.SplineComponent).get_spline_length() / 100) for a in AS.get_all_level_actors() if a.get_class().get_name() == "BP_Rota_C"}
_v = [a for a in AS.get_all_level_actors() if a.get_class().get_name() == "BP_VeiculoSimulado_C"]; _s = [a.get_actor_label() for a in _v for c in a.get_components_by_class(unreal.StaticMeshComponent) if not c.static_mesh and not (a.get_editor_property("Moto") and c.get_name() in ("RodaDD", "RodaTD")) or c.get_name() == "Malha" and c.get_instance_count() != 1]; print("veiculos", len(_v), "sem malha", len(_s), _s[:6]); assert not _s, "veiculo invisivel"
print("rotas apos recarregar (m)", _r); assert len(_r) == 4 + len(J["rotas"]) + len(J["calcadas"]) and min(_r.values()) > 100, "rotas perdidas"
