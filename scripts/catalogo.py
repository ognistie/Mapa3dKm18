"""Catalogo unico do recorte jogavel: site e Unreal leem o mesmo public/data/catalogo.json.
Uso: python scripts/catalogo.py            (usa os recortes guardados em .cache)
     python scripts/catalogo.py --baixar   (consulta Overture Maps e OpenStreetMap; requer pip install duckdb)
Presenca numa base nao comprova que o comercio esta aberto; por isso cada registro leva estado, fonte e data."""
import json, math, os, re, sys, unicodedata, urllib.parse, urllib.request, datetime
sys.stdout.reconfigure(encoding="utf-8")
RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); C = lambda *p: os.path.join(RAIZ, *p); VERSAO = "2026-12-16.0"
LON, LAT, K = -46.793872877353195, -23.530233920229968, 111320; KX = math.cos(math.radians(LAT)) * K
RECORTE = (-1400, -540, 690, 940)                    # bairro inteiro com faixa de contexto, em metros ao redor do cruzamento Olavo Bilac x Minhoto: oeste, sul, leste, norte
CONFIRMADO = {"Drogaria Comandante Sampaio": "Confiança 0,56 na base; mantida porque a presença de uma farmácia ao lado da B2 Surf Shop foi confirmada por quem conhece o local (22/12/2026)."}
xy = lambda lon, lat: (round((lon - LON) * KX, 2), round((lat - LAT) * K, 2)); dentro = lambda a: RECORTE[0] < a[0] < RECORTE[2] and RECORTE[1] < a[1] < RECORTE[3]
def baixar():
    import duckdb
    c = duckdb.connect(); c.execute("SET memory_limit='900MB'; SET threads=4; INSTALL httpfs; LOAD httpfs; SET s3_region='us-west-2'")
    r = c.execute(f"""SELECT id, names.primary nome, (bbox.xmin+bbox.xmax)/2 lon, (bbox.ymin+bbox.ymax)/2 lat, confidence, basic_category cat, addresses[1].freeform ende, phones, websites, socials,
        operating_status st, sources[1].dataset ds, sources[1].update_time up FROM read_parquet('s3://overturemaps-us-west-2/release/{VERSAO}/theme=places/type=place/*')
        WHERE bbox.xmin BETWEEN -46.8067 AND -46.7882 AND bbox.ymin BETWEEN -23.5342 AND -23.5215"""); n = [d[0] for d in r.description]
    json.dump([dict(zip(n, x)) for x in r.fetchall()], open(C(".cache/overture-locais.json"), "w", encoding="utf-8"), ensure_ascii=False, default=str)
    A, B = "(-23.5345,-46.8067,-23.5225,-46.7882)", "(-23.5280,-46.8010,-23.5225,-46.7905)"; F = "(-23.5330,-46.8060,-23.5180,-46.7830)"
    for arq, q in (("osm-pontos", f'way["building"]{B};way["highway"]{B};nwr["shop"]{A};nwr["amenity"]{A};'), ("osm-ferrovia", f'way["railway"]{F};nwr["public_transport"]{F};nwr["railway"="station"]{F};way["building"="train_station"]{F};')):
        p = urllib.request.Request("https://overpass-api.de/api/interpreter", urllib.parse.urlencode({"data": f"[out:json][timeout:50];({q});out body geom;"}).encode(), {"User-Agent": "km18-local-build"})
        novo = urllib.request.urlopen(p, timeout=60).read()
        if not json.loads(novo).get("elements"): sys.exit(f"{arq}: resposta vazia do OpenStreetMap; o cache anterior foi mantido")
        open(C(f".cache/{arq}.json"), "wb").write(novo)
if "--baixar" in sys.argv: os.makedirs(C(".cache"), exist_ok=True); baixar()
OV = json.load(open(C(".cache/overture-locais.json"), encoding="utf-8")); OSM = json.load(open(C(".cache/osm-pontos.json"), encoding="utf-8"))["elements"]; CONSULTA = datetime.date.fromtimestamp(os.path.getmtime(C(".cache/overture-locais.json"))).isoformat()
# rotulo e grupo por categoria da base; o que nao esta aqui nao e comercio nem servico ao publico e fica fora
CAT = {g: dict(p.split(":") for p in t.split("|")) for g, t in {
 "Alimentação": "restaurant:Restaurante|bar:Bar|casual_eatery:Lanches e doces|fast_food_restaurant:Lanchonete|food_and_beverage_store:Alimentos e bebidas|smoothie_juice_bar:Sucos e açaí|food_service:Serviço de alimentação|food_truck_stand:Barraca de comida|coffee_shop:Cafeteria|cafe:Cafeteria|food_and_drink:Lanchonete|brewery:Bar|lounge:Bar|alcoholic_beverage_venue:Bar|dance_club:Bar|bakery:Padaria",
 "Saúde": "pharmacy_and_drug_store:Farmácia|dental_clinic:Dentista|behavioral_or_mental_health_clinic:Psicologia|specialized_health_care:Clínica especializada|wellness_service:Bem-estar|fitness_studio:Estúdio de pilates|gym:Academia|sport_or_fitness_facility:Esporte|hospital:Hospital|health_care:Saúde|primary_care_or_general_clinic:Clínica|urgent_care_clinic:Clínica|surgery:Clínica especializada|medical_service:Clínica|physical_medicine_and_rehabilitation:Clínica especializada|reproductive_perinatal_and_womens_care:Clínica especializada",
 "Beleza": "personal_or_beauty_service:Beleza e cuidados|personal_care_and_beauty_store:Perfumaria e cosméticos",
 "Compras": "fashion_and_apparel_store:Roupas e acessórios|hardware_home_and_garden_store:Casa e construção|electronics_store:Eletrônicos|arts_crafts_and_hobby_store:Artesanato|specialty_store:Loja especializada|sporting_goods_store:Artigos esportivos|flowers_and_gifts_store:Presentes e papelaria|animal_and_pet_store:Loja para animais|warehouse_club_store:Atacado|shopping:Loja|shopping_mall:Galeria|musical_instrument_and_pro_audio_store:Instrumentos musicais|office_supply_store:Papelaria|toys_and_games_store:Brinquedos|convenience_store:Conveniência|grocery_store:Mercado|market:Mercado|farmers_market:Mercado|second_hand_store:Loja",
 "Veículos": "automotive_service:Serviço automotivo|vehicle_parts_store:Autopeças|auto_dealer:Venda de veículos|vehicle_dealer:Venda de veículos|gas_station:Posto de combustível|vehicle_service:Serviço automotivo|parking:Estacionamento",
 "Serviços": "professional_service:Serviço profissional|real_estate_service:Imobiliária|financial_service:Serviço financeiro|event_or_party_service:Festas e eventos|animal_or_pet_service:Serviço para animais|home_service:Serviço para casa|technical_service:Assistência técnica|printing_service:Gráfica|bank_or_credit_union:Banco|laundry_service:Lavanderia|design_service:Design|attorney_or_law_firm:Advocacia|specialty_school:Curso|place_of_learning:Escola|education:Escola|preschool:Escola infantil|elementary_school:Escola|college_university:Faculdade|christian_place_of_worship:Igreja|lodging:Hospedagem|telecommunications_service:Assistência técnica|shipping_or_delivery_service:Entregas|cultural_center:Cultura|sport_or_recreation_club:Clube|swimming_pool:Natação|travel_and_transportation:Viagem e transporte"}.items()}
GRUPO = {k: (g, r) for g, d in CAT.items() for k, r in d.items()}; LOJA = dict(pharmacy=("Saúde", "Farmácia"), convenience=("Compras", "Conveniência"), frozen_food=("Compras", "Congelados"), beverages=("Serviços", "Festas e eventos"), events_venue=("Serviços", "Festas e eventos"), pet=("Compras", "Loja para animais"), beauty=("Beleza", "Beleza e cuidados"), bank=("Serviços", "Banco"), bar=("Alimentação", "Bar"), fuel=("Veículos", "Posto de combustível"), restaurant=("Alimentação", "Restaurante"), supermarket=("Compras", "Mercado"))
ch = lambda s: re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFD", (s or "").lower())); DIA = dict(Mo="seg.", Tu="ter.", We="qua.", Th="qui.", Fr="sex.", Sa="sáb.", Su="dom.", PH="feriados")
def horario(h):                                       # opening_hours do OSM em portugues; so formatos simples, o resto fica como esta na fonte
    if not h: return None
    if h == "24/7": return "24 horas, todos os dias"
    if not re.fullmatch(r"[A-Za-z0-9:,;\- ]+", h): return h
    h = re.sub(r"\b(PH) off\b", "fechado em feriados", h); h = re.sub(r"\b(Mo|Tu|We|Th|Fr|Sa|Su|PH)\b", lambda m: DIA[m[1]], h); h = re.sub(r"(\.|feriados)-(?=[a-zá])", r"\1 a ", h); h = re.sub(r"(\d\d):00", r"\1h", h); h = re.sub(r"(\d\d):(\d\d)", r"\1h\2", h); return re.sub(r"(h\d*)-(\d)", r"\1 às \2", h).replace(",", ", ").replace("; ", " · ").replace("  ", " ")
def fone(t):
    d = re.sub(r"\D", "", t or ""); d = d[2:] if d.startswith("55") and len(d) > 11 else d
    if d.startswith("0800") or d.startswith("800"): d = d if d[0] == "0" else "0" + d; return f"{d[:4]} {d[4:7]} {d[7:]}"
    if d[:4] in ("4002", "4003", "4004", "3003") and len(d) == 8: return f"{d[:4]}-{d[4:]}"
    return f"({d[:2]}) {d[2:-4]}-{d[-4:]}" if len(d) in (10, 11) else None
url = lambda u: u if u and re.match(r"https?://[^/]+\.[a-z]{2,}", u) and not re.search(r"//(www\.)?(hotmail|gmail|outlook|yahoo)\.", u) else None
ALIAS = {"Mini Extra": "Minimercado Extra", "Bank of Brazil": "Banco do Brasil"}
MINUS = {"Ii": "II", "Iii": "III", "Km": "KM", "Dr": "Dr.", "E": "e", "Da": "da", "Do": "do", "De": "de", "Na": "na", "Dos": "dos"}
def nome(s): s = " ".join(s.split()); s = ALIAS.get(s, s); return " ".join(MINUS.get(w.capitalize(), w.capitalize()) for w in s.split()) if s.isupper() and len(s) > 6 or re.search(r"[a-zà-ú][A-ZÀ-Ú]{2}|[A-ZÀ-Ú]Í", s) else s
# referencia: o catalogo guardado da consulta anterior ou, sem ele, o publicado no repositorio
_ref = json.load(open(C(".cache/catalogo-ref.json") if os.path.exists(C(".cache/catalogo-ref.json")) else C("public/data/catalogo.json"), encoding="utf-8")); REF = _ref["locais"]; ANTES = {i: m for m in REF for i in (m["id"], *m.get("outrosIds", []))}      # catalogo da consulta anterior
def aceita(p):
    """Categoria conhecida e confianca suficiente. Quem ja estava no catalogo so sai se a confianca cair de verdade ou o registro sumir da base."""
    v = ANTES.get("overture-" + p["id"]); return bool(p["nome"]) and p["st"] not in ("permanently_closed", "temporarily_closed") and (p["cat"] in GRUPO or bool(v)) and (p["confidence"] >= (.55 if v else .75) or p["nome"] in CONFIRMADO)
def numero_bate(ende, at):
    """Na Autonomistas a numeracao sobe um numero por metro para oeste; numero muito distante do ponto indica coordenada ou endereco trocado na fonte."""
    m = re.search(r"utonomistas\D{0,12}(\d{3,5})\b", ende or ""); return not m or abs(4891 - 1.07 * at[0] - int(m[1])) < 380
L = []; TROCADOS = []
for p in OV:
    at = xy(p["lon"], p["lat"])
    if not dentro(at) or not aceita(p): continue
    if not numero_bate(p["ende"], at): TROCADOS.append(dict(nome=p["nome"], endereco=p["ende"], at=at)); continue
    g, r = GRUPO.get(p["cat"]) or (ANTES["overture-" + p["id"]]["grupo"], ANTES["overture-" + p["id"]]["tipo"]); so = [u for u in (p["websites"] or []) + (p["socials"] or []) if url(u)]
    L.append(dict(id="overture-" + p["id"], nome=nome(p["nome"]), grupo=g, tipo=r, endereco=p["ende"], at=at, lon=p["lon"], lat=p["lat"], telefone=next((f for f in map(fone, p["phones"] or []) if f), None), site=next((u for u in so if not re.search("facebook|instagram|wa.me|linktr", u)), None), redes=[u for u in so if re.search("facebook|instagram|wa.me", u)][:2], horario=None, _c=round(p["confidence"], 2),
        fontes=[dict(nome="Overture Maps", url=f"https://explore.overturemaps.org/?id={p['id']}", data=str(p["up"])[:10], licenca="CDLA-Permissive-2.0")]))
_u = []
for m in sorted(L, key=lambda m: (-m["_c"], m["id"])):                 # mesmo nome a menos de 120 m: um registro so
    d = next((o for o in _u if ch(o["nome"]) == ch(m["nome"]) and math.dist(o["at"], m["at"]) < 120), None)
    if d: d.setdefault("outrosIds", []).append(m["id"]); d["telefone"] = d["telefone"] or m["telefone"]; d["site"] = d["site"] or m["site"]
    else: _u.append(m)
print("repetidos unidos:", len(L) - len(_u), "endereco incompativel:", [(t["nome"], t["endereco"]) for t in TROCADOS]); L = _u
par = lambda a, b: ch(a)[:7] == ch(b)[:7] or (min(len(ch(a)), len(ch(b))) > 3 and (ch(a) in ch(b) or ch(b) in ch(a)))
for e in OSM:
    t = e.get("tags", {}); k = t.get("shop") or t.get("amenity")
    if "name" not in t or k not in LOJA: continue
    G = e.get("geometry") or [e]; lon, lat = sum(q["lon"] for q in G) / len(G), sum(q["lat"] for q in G) / len(G); at = xy(lon, lat)
    if not dentro(at): continue
    f = dict(nome="OpenStreetMap", url=f"https://www.openstreetmap.org/{e['type']}/{e['id']}", data=t.get("check_date"), licenca="ODbL"); ide = f"osm-{e['type']}-{e['id']}"; m = next((x for x in L if par(x["nome"], t["name"]) and math.dist(x["at"], at) < 90), None); g, r = LOJA[k]
    if m: m.setdefault("outrosIds", []).append(m["id"]); m["id"] = ide; m["fontes"].append(f); m.update(nome=t["name"], at=at, lon=lon, lat=lat, grupo=g, tipo=r)
    else: m = dict(id=ide, nome=t["name"], grupo=g, tipo=r, endereco=" ".join(filter(None, (t.get("addr:street"), t.get("addr:housenumber")))) or None, at=at, lon=lon, lat=lat, telefone=None, site=None, redes=[], horario=None, fontes=[f]); L.append(m)
    m["telefone"] = m["telefone"] or fone(t.get("phone")); m["site"] = m["site"] or url(t.get("website"))
    if t.get("opening_hours"): m["horario"] = dict(texto=horario(t["opening_hours"]), fonte="OpenStreetMap")
# conferencias feitas a mao em paginas publicas; divergencia fica registrada em vez de escolhida
DIR = lambda nome, url: dict(nome=nome, url=url, data=None, licenca=None)      # guia publico sem data: segunda fonte, mas nao prova funcionamento
CONF = {"Bradesco": dict(so="5129", fontes=[DIR("Guia de bancos emSampa", "https://www.emsampa.com.br/delpol/sp_390_bancos.htm")], nota="Agência 529 (KM 18) no guia consultado; nenhuma notícia de fechamento encontrada."),
 "Itaú": dict(so="4923", fontes=[DIR("Guia de bancos emSampa", "https://www.emsampa.com.br/delpol/sp_390_bancos.htm")], nota="Agência 8884 (Autonomistas KM 18) no guia consultado."),
 "Joli Materiais Para Construção": dict(so="5000", fontes=[DIR("Apontador", "https://www.apontador.com.br/local/sp/osasco/construcao/8QLJ32RW/joli.html")]),
 "Legiao Rock'n Beer": dict(nome="Legião Rock'n Beer", fontes=[dict(nome="BaresSP", url="https://baressp.com.br/bares/legiao-rockn-beer", data="2026-12-22", licenca=None)], horario=dict(texto="Fontes divergem. BaresSP: ter. a qui. e dom. 17h às 00h, sex. e sáb. 17h às 02h. Confirme por telefone.", fonte="BaresSP")),
 "Oxxo": dict(estado="divergente", nota="O OpenStreetMap indica a Av. Olavo Bilac; o Overture, a R. Prof. José Azevedo Minhoto, 324.", outro="ff"), "Drogaria Comandante Sampaio": dict(visto="2026-12-22", nota=CONFIRMADO["Drogaria Comandante Sampaio"]), "Swift": dict(fontes=[dict(nome="Tiendeo", url="https://www.tiendeo.com.br/Lojas/osasco/av-prof-jose-azevedo-minhoto/240008", data="2026-12-22", licenca=None)])}
INTERIOR = {"Legião Rock'n Beer": "bar", "Swift": "congelados", "Drogaria São Paulo": "farmacia", "Oxxo": "conveniencia", "Minimercado Extra": "mercado", "Salão Ponto Chic": "salao", "B2 Outlet": "roupas", "Joli Materiais Para Construção": "construcao", "Diferencial Salas": "moveis", "Drogaria Comandante Sampaio": "farmacia", "The Pet": "pet", "Comércio de Ferragens KM18 LTDA": "ferragens", "Nova Senzala Restaurante": "restaurante"}
HOJE = datetime.date.fromisoformat(CONSULTA); recente = lambda d, n=365: bool(d) and re.fullmatch(r"\d{4}-\d\d-\d\d", d) and (HOJE - datetime.date.fromisoformat(d)).days <= n
CONF.setdefault("B2 Surf Shop Outlet", dict(nome="B2 Outlet", tipo="Roupas", visto="2026-12-22", nota="Presença confirmada por quem conhece o local (22/12/2026). A base aberta usa o nome B2 Surf Shop Outlet; na frente aparecem roupas e tamanhos grandes, sem artigos de surfe."))
REFERENCIAS = json.load(open(C("art/unreal/referencias.json"), encoding="utf-8"))["unidades"]
def estado(m, c):
    """confirmado: visto por pessoa ou conferido em pagina propria/verificacao de campo ha menos de 12 meses. provavel: base recente e confiavel, ou duas fontes. a-verificar: o resto."""
    osm = next((f["data"] for f in m["fontes"] if f["nome"] == "OpenStreetMap" and recente(f["data"])), None); man = next((f["data"] for f in m["fontes"] if f["nome"] not in ("OpenStreetMap", "Overture Maps") and recente(f["data"])), None); v = c.get("visto") or osm or man
    m["evidencia"] = dict(data=v, tipo="vista no local" if c.get("visto") else "conferida no mapa aberto" if osm else "página consultada") if v else None; m["atualizado"] = max((f["data"] for f in m["fontes"] if f["data"]), default=None)
    return c.get("estado") or ("confirmado" if v else "provavel" if (m.pop("_c", 0) >= .9 and recente(m["atualizado"])) or len({f["nome"] for f in m["fontes"]}) > 1 else "a-verificar")
for m in L:
    c = CONF.get(m["nome"], {}); c = c if c.get("so", "") in (m["endereco"] or "") else {}; m["fontes"] += c.get("fontes", []); _n = m["nome"]; m["nome"] = c.get("nome", _n); m["tipo"] = c.get("tipo", m["tipo"]); _n != m["nome"] and m.setdefault("outrosNomes", []).append(_n); m["horario"] = c.get("horario", m["horario"])
    m["estado"] = estado(m, c); m.pop("_c", None); m["entrada"] = None
    if c.get("nota"): m["nota"] = c["nota"]
    u = next((u for u in REFERENCIAS if {m["id"], *m.get("outrosIds", [])} & set(u["catalogo"])), None)      # fachada conferida em imagem de rua, com data; ver art/unreal/referencias.json
    if u: m["referencia"] = dict(unidade=u["id"], visual=u["situacao"]["visual"], vista=max((f["imagem"] for f in u["fontes"] if f.get("imagem")), default=None), observado=u["observado"], ilustrativo=u["ilustrativo"], conflitos=u["conflitos"])
    if m["nome"] in INTERIOR: m["interior"] = INTERIOR[m["nome"]]      # lojas em que se entra no jogo; arranjo interno ilustrativo
FERRO = json.load(open(C(".cache/osm-ferrovia.json"), encoding="utf-8"))["elements"]; est = next(e for e in FERRO if e["id"] == 4593692582)
L += [dict(id="osm-node-4593692582", nome="Estação Comandante Sampaio", grupo="Transporte", tipo="Trem · Linha 8-Diamante", endereco="Av. dos Autonomistas, 5100", at=xy(est["lon"], est["lat"]), lon=est["lon"], lat=est["lat"], telefone=None, site="https://trilhos.motiva.com.br/viamobilidade8e9/linha-8---diamante/comandante-sampaio/", redes=[], horario=None, estado="confirmado", evidencia=dict(data="2026-12-26", tipo="página consultada"), atualizado="2026-12-26", transporte=[dict(item="Operadora", valor="ViaMobilidade"), dict(item="Linha", valor="8-Diamante"), dict(item="Acesso", valor="Acesso A, pela Av. dos Autonomistas, 5100"), dict(item="Na estação", valor="Banheiro"), dict(item="Funcionamento", valor=None, motivo="a página oficial da estação não publica o horário"), dict(item="Próximo trem", valor=None, motivo="sem fonte ligada ao jogo; veja o site da operadora")], entrada=None,
      nota="Próximas partidas: consulte o site da operadora. O jogo não mostra horários.", fontes=[dict(nome="OpenStreetMap", url="https://www.openstreetmap.org/node/4593692582", data=None, licenca="ODbL"), dict(nome="ViaMobilidade", url="https://trilhos.motiva.com.br/viamobilidade8e9/linha-8---diamante/comandante-sampaio/", data="2026-12-26", licenca=None)]),
      dict(id="osm-node-13446096248", nome="Parada de ônibus · Av. Olavo Bilac", grupo="Transporte", tipo="Ônibus", endereco="Avenida Olavo Bilac", at=(-83.4, 32.8), lon=LON - 83.4 / KX, lat=LAT + 32.8 / K, telefone=None, site=None, redes=[], horario=None, estado="provavel", evidencia=None, atualizado="2026-01-10", transporte=[dict(item="Linhas", valor=None, motivo="nenhuma fonte verificada para esta parada"), dict(item="Sentido", valor=None, motivo="lado da via sem confirmação"), dict(item="Próximo ônibus", valor=None, motivo="sem programação nem previsão ligada ao jogo"), dict(item="Viação Osasco", valor="0800 772 2004 (linhas municipais da zona sul)"), dict(item="CMTO", valor="0800 774 6262 (transporte municipal)")], entrada=None, nota="O jogo não mostra horários de ônibus: nenhum foi confirmado.", fontes=[dict(nome="CMTO, itinerários", url="https://cmto.com.br/itinerario.php", data="2026-12-26", licenca=None), dict(nome="OpenStreetMap", url="https://www.openstreetmap.org/node/13446096248", data="2026-01-10", licenca="ODbL")])]
# ids do catalogo anterior continuam validos: o que a triagem nova deixou de fora volta com a fonte original
ANT = json.load(open(C("art/unreal/trecho.json"), encoding="utf-8"))["places"]; tem = {m["id"] for m in L} | {i for m in L for i in m.get("outrosIds", [])}; print("ids anteriores ausentes:", [(p["name"], p["category"]) for p in ANT if p["id"] not in tem])
def no_limite(p, q=[xy(*c) for c in json.load(open(C("src/region.json"), encoding="utf-8"))["geometry"]["coordinates"][0]]):
    r = False; d = 1e9
    for (ax, ay), (bx, by) in zip(q, q[1:]):
        if (ay > p[1]) != (by > p[1]) and p[0] < (bx - ax) * (p[1] - ay) / (by - ay) + ax: r = not r
        v = (bx - ax, by - ay); k = max(0, min(1, ((p[0] - ax) * v[0] + (p[1] - ay) * v[1]) / (v[0] ** 2 + v[1] ** 2 or 1))); d = min(d, math.hypot(p[0] - ax - k * v[0], p[1] - ay - k * v[1]))
    return r or d < 45 or -420 < p[0] < 220 and -200 < p[1] < 560                               # margem: o contorno do IBGE e simplificado e corre pelo eixo das avenidas; a frente da estacao, ao norte dele, faz parte do recorte combinado
fora = [m for m in L if not no_limite(m["at"])]; L = [m for m in L if no_limite(m["at"])]; print("fora do bairro, retirados:", len(fora))
RUAS = {}
for s in json.load(open(C("art/unreal/trecho.json"), encoding="utf-8"))["streets"]:
    P = [p for p in s["line"] if dentro(p)]
    if s["name"] and len(P) > 1 and s["kind"] not in ("footway", "path", "steps"): RUAS.setdefault(s["name"], []).append([[round(k, 1) for k in p] for p in P])
ruas = sorted((dict(nome=n, at=min((p for l in L_ for p in l), key=lambda p: math.hypot(p[0] + 27, p[1] - 31)), linhas=L_) for n, L_ in RUAS.items() if "sem nome" not in n.lower()), key=lambda r: r["nome"])
L.sort(key=lambda m: ch(m["nome"])); assert len({m["id"] for m in L}) == len(L), "id repetido"
json.dump(dict(esquema=2, consulta=CONSULTA, recorte=dict(origem=dict(lon=LON, lat=LAT), metros=RECORTE, limite=[list(xy(*c)) for c in json.load(open(C("src/region.json"), encoding="utf-8"))["geometry"]["coordinates"][0]]), aviso="Presença numa base não comprova funcionamento. Entradas físicas não foram verificadas em campo.", ruas=ruas, locais=L), open(C("public/data/catalogo.json"), "w", encoding="utf-8", newline="\n"), ensure_ascii=False, separators=(",", ":"))
# o que mudou desde a consulta anterior: entra na lista publica, nao vira afirmacao de abertura ou fechamento
if _ref["consulta"] != CONSULTA:
    N = {i: m for m in L for i in (m["id"], *m.get("outrosIds", []))}; bruto = {"overture-" + p["id"]: p for p in OV}; f = lambda m, **k: dict(nome=m["nome"], endereco=m["endereco"], tipo=m["tipo"], **k)
    novos = [f(m, estado=m["estado"]) for m in L if not {m["id"], *m.get("outrosIds", [])} & ANTES.keys()]; fora_ = [f(m, motivo="saiu da base de origem" if m["id"] not in bruto and m["id"].startswith("overture") else "endereço incompatível com a posição" if m["nome"] in {t["nome"] for t in TROCADOS} else "confiança caiu ou categoria deixou de ser comércio") for m in REF if m["id"] not in N and not set(m.get("outrosIds", [])) & N.keys()]
    ren = [dict(antes=m["nome"], agora=N[m["id"]]["nome"], endereco=m["endereco"]) for m in REF if m["id"] in N and ch(N[m["id"]]["nome"]) != ch(m["nome"])]; mud = [dict(nome=m["nome"], antes=m["endereco"], agora=N[m["id"]]["endereco"]) for m in REF if m["id"] in N and re.findall(r"\d+", m["endereco"] or "")[:1] != re.findall(r"\d+", N[m["id"]]["endereco"] or "")[:1]]
    json.dump(dict(consulta=CONSULTA, base=VERSAO, novos=novos, renomeados=ren, mudaram_de_endereco=mud, retirados=fora_, endereco_trocado_na_fonte=TROCADOS), open(C("docs/estabelecimentos-mudancas.json"), "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1); print("novos", len(novos), "renomeados", len(ren), "mudaram", len(mud), "retirados", len(fora_))
# ferrovia e construcoes ao norte da Autonomistas, para o gerador do cenario
ml = lambda e: [list(xy(q["lon"], q["lat"])) for q in e["geometry"]]; perto = lambda P: any(RECORTE[0] - 60 < p[0] < RECORTE[2] + 60 and RECORTE[1] < p[1] < RECORTE[3] for p in P); T = lambda e, k, v=None: k in e.get("tags", {}) and (v is None or e["tags"][k] == v)
json.dump(dict(fonte="OpenStreetMap (ODbL)", consulta=CONSULTA, trilhos=[ml(e) for e in FERRO if e["type"] == "way" and T(e, "railway", "rail") and perto(ml(e))], plataformas=[dict(id=e["id"], linha=ml(e)) for e in FERRO if e["type"] == "way" and T(e, "railway", "platform") and e["id"] in (464231208, 464231209, 464231216, 464231217)],
    predio=next(ml(e) for e in FERRO if e["id"] == 162291270), construcoes=[dict(id=f"osm-way-{e['id']}", anel=ml(e)[:-1], pisos=e["tags"].get("building:levels")) for e in OSM if e["type"] == "way" and T(e, "building") and e["id"] != 162291270]), open(C("art/unreal/ferrovia.json"), "w", encoding="utf-8", newline="\n"))
import collections; print(len(L), "locais", collections.Counter(m["estado"] for m in L), collections.Counter(m["grupo"] for m in L), "com telefone", sum(bool(m["telefone"]) for m in L), "site", sum(bool(m["site"]) for m in L), "horario", sum(bool(m["horario"]) for m in L), "ruas", len(ruas))
