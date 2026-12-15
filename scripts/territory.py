"""DuckDB 1.4.3 + spatial. Extract SGB BC and SIG shapefiles into .cache first."""
import json,duckdb as db
from pathlib import Path
db.sql("set extension_directory='.cache/duckdb';load spatial")
boundary=json.dumps(json.loads(Path('src/region.json').read_text(encoding='utf8'))['geometry'])
features=[]
for layer,path,field in [('inundacao','12.Suscetibilidade/SuscetibilidadeInundacao','Classe'),('relevo','Altimetria/CurvaDeNivel','COTA'),('agua','Hidrografia/CursoDagua','NOME')]:
    rows=db.execute(f"""
    with b as (select st_transform(st_geomfromgeojson(?),'EPSG:4326','EPSG:31983',always_xy:=true) as area),
    clipped as (select {field} as label, st_intersection(geom,area) as g
    from st_read('.cache/{path}.shp',open_options=['ENCODING=ISO-8859-1']),b where st_intersects(area,geom))
    select label,st_asgeojson(st_transform(g,'EPSG:31983','EPSG:4326',always_xy:=true))
    from clipped where not st_isempty(g)""",[boundary]).fetchall()
    print(layer,len(rows),set(r[0] for r in rows))
    for label,g in rows:
        features.append(dict(type='Feature',properties=dict(layer=layer,label=label),geometry=json.loads(g)))
roads=json.loads(Path('public/data/streets.geojson').read_text(encoding='utf8'))['features']
for road in roads:
    coords=road['geometry']['coordinates']
    if road['properties']['name']=='Avenida Comandante Sampaio' and all(any(end in r['geometry']['coordinates'] and r['properties']['name'] in ['Rua São Mauricio','Rua Nossa Senhora da Imaculada Conceição'] for r in roads) for end in [coords[0],coords[-1]]):
        features.append(dict(type='Feature',geometry=road['geometry'],properties=dict(layer='historico',label='OSM / ODbL · referência aproximada')))
Path('public/data/territory.geojson').write_text(json.dumps(dict(type='FeatureCollection',features=features),separators=(',',':')),encoding='utf8')
