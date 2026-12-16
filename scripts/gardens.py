"""Generate illustrative planting from existing free ground. Requires Shapely 2."""
from pathlib import Path
import json, random
from shapely.geometry import shape, Point
from shapely.affinity import affine_transform
from shapely import prepare, STRtree

root=Path(__file__).resolve().parents[1]
def read(name):
    return json.loads((root/name).read_text(encoding='utf8'))
def local(g):
    return affine_transform(shape(g),[102110,0,0,-110753,46.7988*102110,-23.529*110753])
land=read('public/data/walk.json')
area=local(read('src/region.json')['geometry']).buffer(-2)
roads=[local(land[k]) for k in ('asphalt','sidewalk')]
parks=[local(f['geometry']) for f in read('src/parks.json')['features']]
blocks=STRtree([local(f['geometry']) for file in ['scene-buildings','infill','plan']
                for f in read('public/data/'+file+'.geojson')['features']])
for g in [area,*roads,*parks]: prepare(g)
rng=random.Random(1818)
output=[]
cells={}
def plant(x,z,park):
    p=Point(x,z)
    if not area.contains(p) or any(g.intersects(p) for g in roads): return
    if not park and any(g.contains(p) for g in parks): return
    if len(blocks.query(p,predicate='dwithin',distance=1.85)): return
    key=(int(x//7),int(z//7))
    for i in (-1,0,1):
        for j in (-1,0,1):
            if any(p.distance(q)<(5 if park else 7) for q in cells.get((key[0]+i,key[1]+j),[])):return
    cells.setdefault(key,[]).append(p)
    output.append([round(x,2),round(z,2),round(rng.uniform(.87,1.27) if park else rng.uniform(.68,.95),2),int(park)])
for g in parks:
    l,n,r,s=g.bounds
    for _ in range(int(g.area/21)):
        x,z=rng.uniform(l,r),rng.uniform(n,s)
        if abs(x-(l+r)/2)>2.6 and g.contains(Point(x,z)):plant(x,z,True)
for f in read('public/data/streets.geojson')['features']:
    line=local(f['geometry'])
    for side in [-1,1]:
        u=rng.uniform(6,16)
        while u<line.length-5:
            a,b=line.interpolate(u),line.interpolate(u+1)
            v=side*(f['properties']['width']/2+rng.uniform(2.3,3.8))
            plant(a.x+(b.y-a.y)*v,a.y-(b.x-a.x)*v,False)
            u+=rng.uniform(13,31)
print(len(output),sum(p[3] for p in output))
(root/'src/gardens.json').write_text(json.dumps(output,separators=(',',':'))+'\n')
