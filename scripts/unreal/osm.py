"""Baixa e resume o OpenStreetMap do retangulo do bairro em art/unreal/osm-bairro.json (ODbL 1.0). Uso: python scripts/unreal/osm.py [--baixar]"""
import json, math, os, sys, urllib.parse, urllib.request, datetime
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../.."); C = f"{R}/.cache/km18/osm.json"; LON, LAT = -46.793872877353195, -23.530233920229968; KX = math.cos(math.radians(LAT)) * 111320
if "--baixar" in sys.argv or not os.path.exists(C):
    B = "(-23.5350,-46.8075,-23.5220,-46.7875)"; q = "[out:json][timeout:80];(" + "".join(f'{t}{B};' for t in ('way["highway"]', 'way["building"]', 'node["highway"]', 'node["traffic_calming"]', 'way["railway"]', 'way["landuse"]', 'way["leisure"]', 'way["waterway"]', 'way["amenity"]', 'way["natural"]')) + ");out body geom;"
    os.makedirs(os.path.dirname(C), exist_ok=True); novo = urllib.request.urlopen(urllib.request.Request("https://overpass-api.de/api/interpreter", urllib.parse.urlencode({"data": q}).encode(), {"User-Agent": "km18-local-build"}), timeout=100).read()
    if not json.loads(novo).get("elements"): sys.exit("resposta vazia do OpenStreetMap; o cache anterior foi mantido")
    open(C, "wb").write(novo)
J = json.load(open(C, encoding="utf-8"))["elements"]; xy = lambda g: [round((g["lon"] - LON) * KX, 2), round((g["lat"] - LAT) * 111320, 2)]
vias, nos, areas = [], dict(faixas=[], lombadas=[], pare=[], semaforos=[], pontos=[]), []
for e in J:
    t = e.get("tags", {})
    if e["type"] == "way" and "geometry" in e:
        L = [xy(g) for g in e["geometry"]]
        if "highway" in t: vias.append(dict(id=e["id"], nome=t.get("name"), tipo=t["highway"], maoUnica=t.get("oneway") == "yes", faixas=int(t["lanes"]) if t.get("lanes", "").isdigit() else None, piso=t.get("surface"), travessia=t.get("footway") == "crossing", ponte="bridge" in t, tunel="tunnel" in t, linha=L))
        elif len(L) > 3 and L[0] == L[-1] and (k := next((k for k in ("leisure", "landuse", "natural", "amenity") if k in t), None)): areas.append(dict(id=e["id"], tipo=t[k], nome=t.get("name"), anel=L[:-1]))
        elif "waterway" in t: areas.append(dict(id=e["id"], tipo="curso", nome=t.get("name"), coberto="tunnel" in t, linha=L))
    elif e["type"] == "node":
        k = "faixas" if t.get("highway") == "crossing" and t.get("crossing:markings") != "no" and t.get("crossing") != "unmarked" else "lombadas" if t.get("traffic_calming") == "hump" else {"stop": "pare", "traffic_signals": "semaforos", "bus_stop": "pontos"}.get(t.get("highway"))
        if k: nos[k].append(dict(p=xy(e), abrigo=t.get("shelter"), banco=t.get("bench"), nome=t.get("name")) if k == "pontos" else xy(e))
json.dump(dict(consulta=datetime.date.fromtimestamp(os.path.getmtime(C)).isoformat(), fonte="© OpenStreetMap contributors, ODbL 1.0", vias=vias, nos=nos, areas=areas), open(f"{R}/art/unreal/osm-bairro.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print("vias", len(vias), {k: len(v) for k, v in nos.items()}, "areas", len(areas))
