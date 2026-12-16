"""python scripts/plan.py caminho/km18.pdf (pymupdf, shapely 2, numpy)."""
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
import pymupdf
import shapely as sh
from shapely.affinity import affine_transform

root = Path(__file__).resolve().parents[1]
data = root / 'public/data'
pdf = Path(sys.argv[1])
if hashlib.sha256(pdf.read_bytes()).hexdigest() != 'b206b6e6bbbe1ec1c6a702db722fa7bbce7ce7603dcaf3e656b2cdad7d753f1d':
    raise ValueError('Planta diferente. Recalibre os controles antes de importar.')

# OSM intersections and manually observed corrections on 6 px/pt crops
# centered on the initial overlay of the 1100 px wide sheet.
controls = np.array([[-46.8052766,-23.5248468],[-46.8031593,-23.5253552],[-46.8028815,-23.5287107],[-46.8037091,-23.5307488],[-46.7992922,-23.5285057],[-46.7970648,-23.5276789],[-46.7956336,-23.5288816],[-46.7919914,-23.5286982],[-46.7917497,-23.5307855],[-46.7973982,-23.5323916],[-46.8020121,-23.5311871],[-46.7995956,-23.5306322]])
pixels = ((controls - [-46.807, -23.523]) * [51055, -55376] - [393, 305]) * 1.038 + [499, 480]
points = pixels * 1191 / 1100 + np.array([
    [-11,23], [-13,19], [-9,-7], [-2,12], [-15,1], [-16,-10],
    [-3,-19], [-9,-19], [1,-31], [7,-3], [0,10], [2,-3]
]) / 6
origin = [-46.799, -23.528]
scale = [102110, -110753]
def complex_xy(xy):
    return xy[:,0] + 1j * xy[:,1]

# Two independent checks in the western and eastern parts of the map.
z = complex_xy(points)
target = complex_xy((controls-origin)*scale)
fit = np.delete(np.arange(len(z)), [2,7])
k, offset = np.linalg.lstsq(np.column_stack((z[fit], np.ones(len(fit)))), target[fit], rcond=None)[0]
errors = abs(z*k + offset - target)
print('Residuals (m)', errors.round(2))
if errors.max() > 6 or not 1.77 < abs(k) < 1.79:
    raise ValueError('Revisar alinhamento da folha')

def read(path):
    return json.loads(path.read_text(encoding='utf8'))

def local(geometry):
    return sh.transform(sh.geometry.shape(geometry), lambda xy: (xy-origin)*scale)

area = local(read(root/'src/region.json')['geometry'])
land = read(data/'walk.json')
roads = [local(land[key]) for key in ('asphalt','sidewalk')]
old = [local(f['geometry']) for file in [data/'scene-buildings.geojson', data/'infill.geojson', root/'src/parks.json']
       for f in read(file)['features']]
index = sh.STRtree(old)
for g in [area,*roads]:
    sh.prepare(g)

layers = {'1000-R_IE-CONTORNO_EDIFICACOES':'edificações',
          '1000-R_IE-MURO':'muros','1000-R_SV-VIA_PAV':'vias'}
traces = {name:[] for name in layers.values()}
with pymupdf.open(pdf) as doc:
    for drawing in doc[0].get_drawings():
        if drawing['layer'] not in layers:
            continue
        for kind,*args in drawing['items']:
            if kind == 'qu':
                q = args[0]
                args = [q.ul,q.ur,q.lr,q.ll,q.ul]
            elif kind != 'l':
                raise ValueError(kind)
            traces[layers[drawing['layer']]].append(sh.LineString([(round(v.x,2),round(v.y,2)) for v in args]))

overlay = []
for label, paths in traces.items():
    merged = sh.line_merge(sh.MultiLineString(paths))
    projected = affine_transform(merged,[k.real,-k.imag,k.imag,k.real,offset.real,offset.imag])
    clipped = sh.intersection(projected,area.buffer(-.05)).simplify(.18)
    geo = sh.transform(clipped, lambda xy: np.round(xy/scale + origin,7))
    overlay.append(dict(type='Feature',properties=dict(kind=label),geometry=sh.geometry.mapping(geo)))
(data/'plan-lines.geojson').write_text(json.dumps(dict(type='FeatureCollection',features=overlay),
    ensure_ascii=False,separators=(',',':')),encoding='utf8')
lines = traces['edificações']
# Polygonize the noded linework. Keep entire faces only, without stretching
# footprints to fit gaps. Leave small clearance for coordinate rounding.
faces = sh.get_parts(sh.polygonize(sh.get_parts(sh.union_all(lines))))
features = []
for face in faces:
    g = affine_transform(face,[k.real,-k.imag,k.imag,k.real,offset.real,offset.imag])
    if not 24 <= g.area <= 2000 or g.interiors or g.buffer(-1.5).is_empty:
        continue
    margin = g.buffer(.35)
    if not area.contains(margin) or any(r.intersects(margin) for r in roads):
        continue
    if len(index.query(margin,predicate='intersects')):
        continue
    geo = sh.transform(g, lambda xy: np.round(xy/scale + origin,8))
    if not geo.is_valid:
        continue
    features.append(dict(type='Feature',geometry=sh.geometry.mapping(geo),
        properties=dict(name='Edificação da planta',source='km18.pdf · contorno de edificação',
            height=6,heightSource='estimativa visual',color='#ddc6ac',roofColor='#b57458',
            renderAdjustment='Alinhamento aproximado por cruzamentos. Altura e uso sem confirmação.')))
print(len(faces), 'faces, additions:',len(features))
if not features:
    raise ValueError('Nenhuma geometria compatível')
(data/'plan.geojson').write_text(json.dumps(dict(type='FeatureCollection',features=features),
    ensure_ascii=False,separators=(',',':')),encoding='utf8')
