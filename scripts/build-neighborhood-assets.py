"""Original KM18 modular assets, rigged visitor and georeferenced study. Blender 4.3+."""
from pathlib import Path
import bpy, math, random, json
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'public/models'; ART=ROOT/'art/km18'
OUT.mkdir(exist_ok=True); ART.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
random.seed(18)
M={}; parts=[]; assets={}; manifests=[]
def mat(name,color,rough=.8,metal=0):
 m=bpy.data.materials.new(name); m.diffuse_color=tuple((int(color[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,); m.use_nodes=True
 bs=m.node_tree.nodes.get('Principled BSDF'); bs.inputs['Base Color'].default_value=m.diffuse_color; bs.inputs['Roughness'].default_value=rough; bs.inputs['Metallic'].default_value=metal; M[name]=m; return m
for n,c,r,m in [('cream','D9D2BE',.87,0),('white','F1EADF',.75,0),('teal','286C68',.78,0),('ochre','C58D4F',.85,0),('rose','C77E67',.85,0),('blue','739DA6',.8,0),('roof','A95E3D',.9,0),('dark','26373D',.58,.5),('steel','A5B2AF',.4,.75),('glass','345965',.25,.35),('wood','975E38',.8,0),('bark','69503A',1,0),('leaf','427647',.95,0),('leaf2','6B974D',.95,0),('leaf3','315D3F',.95,0),('pink','DA8199',.8,0),('yellow','E7B851',.8,0),('soil','493C30',1,0),('skin','B57C58',.85,0),('pants','273B4B',.9,0),('asphalt','555C60',.98,0),('concrete','BDBAAE',.94,0)]:mat(n,c,r,m)

def finish(name,material,bevel=0):
 o=bpy.context.object; o.name=name; o.data.materials.append(M[material]); parts.append(o)
 if bevel:
  bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
  mod=o.modifiers.new('Edge highlights','BEVEL'); mod.width=bevel; mod.segments=2
  bpy.ops.object.modifier_apply(modifier=mod.name)
 return o

def box(name,p,s,material,bevel=.015):
 bpy.ops.mesh.primitive_cube_add(size=1,location=p); bpy.context.object.scale=s; return finish(name,material,bevel)
def sphere(name,p,s,material,segments=12):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=segments,ring_count=(4 if segments<=8 else 8),radius=1,location=p); o=finish(name,material);o.scale=s
 for f in o.data.polygons:f.use_smooth=True
 return o
def tube(name,a,b,r,material,r2=None,verts=10):
 a,b=Vector(a),Vector(b);d=b-a
 bpy.ops.mesh.primitive_cone_add(vertices=verts,radius1=r,radius2=r if r2 is None else r2,depth=d.length,location=(a+b)/2)
 o=finish(name,material);o.rotation_euler=d.to_track_quat('Z','Y').to_euler();return o

def text(value,p,size,material='white'):
 bpy.ops.object.text_add(location=p,rotation=(math.pi/2,0,0));o=bpy.context.object;o.data.body=value;o.data.align_x='CENTER';o.data.size=size;o.data.extrude=.002;o.data.materials.append(M[material]);bpy.ops.object.convert(target='MESH');parts.append(bpy.context.object)

def module(name,description):
 bpy.ops.object.select_all(action='DESELECT')
 for o in parts:o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();o=bpy.context.object;o.name=name
 bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
 colors=o.data.color_attributes.new(name='Color',type='FLOAT_COLOR',domain='CORNER')
 for f in o.data.polygons:
  rgb=o.data.materials[f.material_index].diffuse_color
  for i in f.loop_indices:colors.data[i].color=rgb
 o.data.color_attributes.active_color=colors
 assets[name]=o; manifests.append({'id':name,'description':description,'dimensions_m':list(o.dimensions),'placement':'origin at ground, front Blender -Y / glTF +Z','fidelity':'original illustrative model; not surveyed'});parts.clear();return o

def window(x,y,z,w=1.35,h=1.3):
 box('Recess',(x,y,z),(w+.18,.13,h+.18),'white');box('Glazing',(x,y-.08,z),(w,.055,h),'glass',0)
 box('Mullion',(x,y-.12,z),(.035,.05,h),'steel',0);box('Transom',(x,y-.12,z),(w,.05,.04),'steel',0)
 box('Sill',(x,y-.16,z-h/2-.1),(w+.3,.35,.09),'cream')
def door(x,y,z=1.17):
 box('Door frame',(x,y,z),(1.04,.15,2.34),'white');box('Wood door',(x,y-.1,z),(.87,.06,2.17),'wood')
 for i in range(4):box('Door panels',(x,y-.14,.42+i*.49),(.68,.02,.36),'ochre',.008)
 tube('Door handle',(x+.3,y-.2,1.04),(x+.3,y-.2,1.3),.019,'steel')

def roof(w,d,z):
 for side in [-1,1]:
  o=box('Terracotta roof',(side*w/4,0,z+.6),(w/2+.5,d+.6,.12),'roof');o.rotation_euler.y=side*.23
  for j in range(int(d/.4)+1):
   a=(side*(w/2+.12),-d/2+j*.4,z+.03);b=(0,-d/2+j*.4,z+1.18);tube('Tile ridge',a,b,.034,'roof',verts=6)
 tube('Roof ridge',(0,-d/2-.25,z+1.19),(0,d/2+.25,z+1.19),.09,'roof',verts=10)

# Residential modules, actual facade depths and roof silhouettes.
box('Casa plaster',(0,0,1.65),(7,8,3.3),'cream',.035);roof(7,8,3.3)
window(-1.8,-4.04,1.7);door(.3,-4.06);window(2.1,-4.04,1.7,1.1)
box('Front step',(.3,-4.45,.09),(1.4,.8,.18),'concrete');tube('Downpipe',(3.55,-4,3.2),(3.55,-4,.1),.042,'steel')
module('CasaTerrea','7 × 8 m house; tiled gable roof, deep windows and entrance')
box('Sobrado',(0,0,3),(6.5,8,6),'blue',.025);box('Roof slab',(0,0,6.08),(6.9,8.4,.18),'cream')
for z in [1.7,4.55]:
 for x in [-1.65,1.65]:window(x,-4.05,z,1.4,1.5)
door(0,-4.06);box('Balcony slab',(0,-4.55,3.15),(6.6,1.2,.18),'white')
for x in [i*.35-3.15 for i in range(19)]:tube('Balustrade',(x,-5.05,3.3),(x,-5.05,4.2),.018,'dark',verts=6)
tube('Handrail',(-3.23,-5.05,4.2),(3.23,-5.05,4.2),.035,'dark');module('Sobrado','Two-storey house with balcony and railings')

# Shops: unbranded labels are explicitly examples.
for name,paint,label in [('ComercioCafe','teal','CAFÉ · MODELO'),('ComercioMercado','ochre','MERCADO · MODELO')]:
 box('Shop',(0,0,1.8),(6,7,3.6),paint,.025)
 for x in [-1.65,1.65]:window(x,-3.54,1.32,2.2,2.25)
 box('Door glass',(0,-3.62,1.18),(.85,.06,2.3),'glass');tube('Pull handle',(.26,-3.72,.95),(.26,-3.72,1.45),.02,'steel')
 box('Shop fascia',(0,-3.64,3.02),(6,.25,.64),paint,.03);text(label,(0,-3.79,2.89),.27)
 for i in range(16):
  o=box('Awning',(-2.82+i*.375,-4.13,2.62),(.375,1.1,.055),'white' if i%2 else paint,.005);o.rotation_euler.x=.17
  box('Awning valance',(-2.82+i*.375,-4.66,2.45),(.375,.04,.2),'white' if i%2 else paint,.01)
 for x in [-1.9,1.9]:
  box('Planter',(x,-4.4,.3),(.65,.55,.6),'roof',.04)
  for j in range(5):sphere('Shrub',(x+random.uniform(-.2,.2),-4.4+random.uniform(-.13,.13),.7),(.23,.19,.26),'leaf2')
 box('Roof lip',(0,0,3.65),(6.25,7.25,.18),'cream');module(name,'Illustrative storefront, display glazing, striped awning and planters')

box('Apartment building',(0,0,8.3),(10,10,16.6),'cream',.04)
for z in [2.1,5.1,8.1,11.1,14.1]:
 for x in [-3.35,0,3.35]:
  window(x,-5.04,z,1.8,1.7)
  box('Balcony',(x,-5.52,z-.96),(2.5,1.1,.16),'white')
  for dx in [-1.12,1.12]:tube('Balcony post',(x+dx,-6,z-.83),(x+dx,-6,z),.025,'dark')
  for h in [-.74,-.4,-.06]:tube('Rail',(x-1.12,-6,z+h),(x+1.12,-6,z+h),.024,'dark')
for x in [-4.8,4.8]:box('Vertical facade',(x,-5.1,8.3),(.3,.25,16.6),'teal')
box('Penthouse',(0,1,17),(5,5,1),'white');box('Roof crown',(0,0,16.7),(10.5,10.5,.2),'white');module('PredioResidencial','Five-storey residential module; balcony rails and facade trim')

# Trees: tapered trunks, forked branches and discrete leaf clusters.
for name,flower in [('ArvoreOiti',False),('ArvoreIpe',True)]:
 tube('Trunk',(0,0,0),(0,0,3.5),.17,'bark',.075,12)
 for j in range(7):
  a=j*2.399; end=(math.cos(a)*1.55,math.sin(a)*1.55,3.8+(j%3)*.46)
  tube('Branch',(0,0,2+j*.13),end,.065,'bark',.015,8)
  for k in range(17):
   q=tuple(end[i]+random.uniform(-.72,.72) for i in range(3));sphere('Leaf crown',q,(.54,.44,.44),['leaf','leaf2','leaf3'][k%3],8)
  if flower:
   for k in range(10):
    q=tuple(end[i]+random.uniform(-.8,.8) for i in range(3));sphere('Ipê blossom',q,(.13,.13,.14),'pink',8)
 module(name,'Illustrative Brazilian streetscape tree; species and placement unverified')

# Flowerbed with individual petals and curved-looking tapered stems.
box('Flower planter',(0,0,.19),(1.8,.68,.38),'concrete',.06);box('Soil',(0,0,.39),(1.66,.54,.04),'soil',.01)
for i in range(17):
 x=random.uniform(-.73,.73);y=random.uniform(-.21,.21);z=random.uniform(.64,.94)
 tube('Stem',(x,y,.41),(x+.03,y,z),.008,'leaf',verts=5)
 sphere('Leaf',(x+.07,y,z-.12),(.12,.035,.045),'leaf2',8)
 for j in range(5):
  a=j*math.tau/5;sphere('Petal',(x+math.cos(a)*.055,y+math.sin(a)*.055,z),(.055,.035,.018),'pink' if i%2 else 'yellow',8)
 sphere('Pollen',(x,y,z+.016),(.025,.025,.025),'ochre',8)
module('Floreira','Concrete planter; stems, leaves and five-petal flowers')

# Benches and transport infrastructure.
for x in [-.73,.73]:
 for y in [-.23,.23]:tube('Bench leg',(x,y,0),(x,y,.45),.04,'dark')
 tube('Back support',(x,.23,.38),(x,.3,.95),.028,'dark')
for j in range(5):box('Seat slat',(0,-.22+j*.11,.47),(1.95,.09,.05),'wood',.012)
for j in range(3):box('Back slat',(0,.29,.63+j*.12),(1.95,.045,.09),'wood',.01)
module('BancoPro','Slatted timber bench with metal supports')
for x in [-1.5,1.5]:
 tube('Shelter post',(x,.3,0),(x,.3,2.55),.06,'dark');tube('Roof support',(x,.3,2.45),(x,-.95,2.45),.045,'dark')
box('Shelter roof',(0,-.35,2.6),(3.6,1.7,.14),'teal',.06);box('Back screen',(0,.37,1.5),(2.96,.05,1.8),'glass')
box('Safety stripe',(0,.33,1.5),(2.96,.03,.08),'yellow');box('Information board',(1.03,.29,1.45),(.48,.08,.8),'cream')
for j in range(6):box('Schedule line',(1.03,.24,1.71-j*.09),(.34,.01,.018),'teal',0)
module('AbrigoPro','Bus shelter; symbolic board with no fabricated operational timetable')

tube('Streetlight pole',(0,0,0),(0,0,6),.085,'steel',.045);tube('Arm',(0,0,5.9),(0,-1.5,6.2),.05,'steel',.035)
box('Lamp',(0,-1.5,6.15),(.35,.65,.11),'dark',.05);box('LED diffuser',(0,-1.5,6.08),(.27,.5,.03),'white');module('PosteLED','Six-metre illustrative LED streetlight')

# Street module, with tactile paving and modelled kerb, for the asset library only.
box('Road',(0,0,-.09),(8,12,.18),'asphalt',0)
for s in [-1,1]:
 box('Pavement',(s*5,0,.075),(2,12,.15),'concrete',0)
 for y in range(-6,6):
  box('Kerb',(s*4.06,y+.5,.085),(.12,.98,.17),'cream',.012)
  for j in range(4):box('Tactile rib',(s*4.55+(j-1.5)*.06,y+.5,.158),(.025,.6,.012),'yellow',.003)
for y in [-4,0,4]:box('Centre paint',(0,y,.008),(.09,2,.012),'yellow',0)
module('RuaCalcada','8 m illustrative road, 2 m sidewalks; not surveyed dimensions')

# Rigged visitor. Each rigid mesh has explicit bone weights and an armature modifier.
bodyparts=[]
def capture(start,bone):
 for o in parts[start:]:bodyparts.append((o,bone))
start=len(parts)
sphere('Torso',(0,0,1.16),(.23,.145,.31),'teal',20);sphere('Shoulders',(0,0,1.35),(.265,.15,.12),'teal',16)
box('Backpack',(0,.18,1.19),(.34,.19,.42),'ochre',.07);box('Backpack pocket',(0,.285,1.1),(.25,.06,.16),'wood',.03)
for s in [-1,1]:box('Backpack strap',(s*.15,-.12,1.21),(.035,.04,.34),'dark',.01)
capture(start,'spine');start=len(parts)
tube('Neck',(0,0,1.4),(0,0,1.52),.065,'skin');sphere('Head',(0,-.01,1.65),(.13,.125,.175),'skin',20)
sphere('Hair',(0,.008,1.74),(.139,.128,.09),'dark',16)
for s in [-1,1]:
 sphere('Ear',(s*.132,0,1.64),(.026,.029,.043),'skin');sphere('Eye',(s*.049,-.126,1.68),(.012,.009,.016),'dark')
sphere('Nose',(0,-.139,1.64),(.021,.025,.029),'skin');capture(start,'head')
for s,label in [(-1,'L'),(1,'R')]:
 start=len(parts);tube('Upper leg',(s*.105,0,.91),(s*.105,0,.51),.095,'pants',.075,12);capture(start,'thigh.'+label)
 start=len(parts);tube('Lower leg',(s*.105,0,.51),(s*.105,0,.13),.075,'pants',.055,12);box('Sneaker',(s*.105,-.055,.085),(.17,.3,.13),'white',.045);box('Sole',(s*.105,-.065,.025),(.175,.31,.035),'dark',.012);capture(start,'shin.'+label)
 start=len(parts);tube('Sleeve',(s*.255,0,1.35),(s*.285,0,1.12),.085,'teal',.067,12);capture(start,'upperarm.'+label)
 start=len(parts);tube('Forearm',(s*.285,0,1.12),(s*.3,-.03,.9),.055,'skin',.041,12);sphere('Hand',(s*.3,-.03,.86),(.047,.045,.07),'skin');capture(start,'forearm.'+label)
armdata=bpy.data.armatures.new('VisitorSkeleton');rig=bpy.data.objects.new('VisitorRig',armdata);bpy.context.collection.objects.link(rig);bpy.context.view_layer.objects.active=rig;rig.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
def bone(n,a,b,parent=None):
 q=armdata.edit_bones.new(n);q.head=a;q.tail=b
 if parent:q.parent=armdata.edit_bones[parent]
bone('hips',(0,0,.9),(0,0,1.02));bone('spine',(0,0,1.02),(0,0,1.42),'hips');bone('head',(0,0,1.42),(0,0,1.82),'spine')
for s,l in [(-1,'L'),(1,'R')]:
 bone('thigh.'+l,(s*.105,0,.91),(s*.105,0,.51),'hips');bone('shin.'+l,(s*.105,0,.51),(s*.105,0,.1),'thigh.'+l)
 bone('upperarm.'+l,(s*.255,0,1.35),(s*.285,0,1.12),'spine');bone('forearm.'+l,(s*.285,0,1.12),(s*.3,-.03,.86),'upperarm.'+l)
bpy.ops.object.mode_set(mode='OBJECT')
for o,n in bodyparts:
 bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 g=o.vertex_groups.new(name=n);g.add(list(range(len(o.data.vertices))),1,'REPLACE');mod=o.modifiers.new('Skeleton','ARMATURE');mod.object=rig;o.parent=rig
rig.animation_data_create()
for name,amp in [('Idle',0),('Walk',.42),('Run',.72)]:
 act=bpy.data.actions.new(name);rig.animation_data.action=act
 for frame in range(1,26,3):
  phase=(frame-1)/24*math.tau
  for s,l in [(-1,'L'),(1,'R')]:
   for n,angle in [('thigh.',math.sin(phase)*s*amp),('shin.',max(0,math.cos(phase)*s)*amp),('upperarm.',-math.sin(phase)*s*amp*.8),('forearm.',-.12-amp*.25)]:
    b=rig.pose.bones[n+l];b.rotation_mode='XYZ';b.rotation_euler.x=angle;b.keyframe_insert('rotation_euler',frame=frame,group=b.name)
  b=rig.pose.bones['hips'];b.location.y=(.01 if not amp else .025)*(1-math.cos(phase*2));b.keyframe_insert('location',frame=frame)
 track=rig.animation_data.nla_tracks.new();track.name=name;track.strips.new(name,1,act);track.mute=True
rig.animation_data.action=None
for b in rig.pose.bones:b.rotation_euler=(0,0,0);b.location=(0,0,0)
bpy.context.scene.frame_set(1)
bpy.ops.object.select_all(action='DESELECT');rig.select_set(True)
for o,n in bodyparts:o.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(OUT/'visitor.glb'),use_selection=True,export_format='GLB',export_animation_mode='ACTIONS',export_force_sampling=True,export_yup=True)
for o in list(parts)+[rig]:o.hide_render=True;o.hide_set(True)
parts.clear()

# Portable kit: one vertex-coloured geometry per named asset (existing loader compatible).
bpy.ops.object.select_all(action='DESELECT')
for o in assets.values():o.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(OUT/'km18-pro.glb'),use_selection=True,export_format='GLB',export_materials='NONE',export_vertex_color='ACTIVE',export_yup=True)
for o in assets.values():o.hide_render=True;o.hide_set(True)

# Scene study: actual local street centre lines and adjusted footprint polygons around spawn.
# Terrain is intentionally level in this export; live app retains its SRTM terrain.
window(0,0,0);facade_template=module('WindowDetail','Internal shared facade geometry');assets.pop('WindowDetail');manifests.pop();facade_template.hide_render=True;facade_template.hide_set(True)
origin=(-46.8043323,-23.5274567)
def xy(c):return ((c[0]-origin[0])*102110,(c[1]-origin[1])*110753)
def poly_mesh(name,coords,h,material):
 loops=[[xy(c) for c in ring[:-1]] for ring in coords if len(ring)>3]
 if not loops:return None
 rr=[p for loop in loops for p in loop];n=len(rr);vs=[(x,y,z) for z in [0,h] for x,y in rr];faces=[]
 triangles=tessellate_polygon([[Vector((x,y,0)) for x,y in loop] for loop in loops])
 lookup={(round(x,7),round(y,7)):i for i,(x,y) in enumerate(rr)}
 for tri in triangles:
  ids=list(tri) if isinstance(tri[0],int) else [lookup[(round(v.x,7),round(v.y,7))] for v in tri]
  faces.extend([tuple(reversed(ids)),tuple(i+n for i in ids)])
 offset=0
 for loop in loops:
  for i in range(len(loop)):
   a=offset+i;b=offset+(i+1)%len(loop);faces.append((a,b,b+n,a+n))
  offset+=len(loop)
 mesh=bpy.data.meshes.new(name);mesh.from_pydata(vs,[],faces);mesh.update();o=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(o);o.data.materials.append(M[material]);return o
scene_objects=[]
def inst(name,p,angle=0,scale=1):
 o=assets[name].copy();o.data=assets[name].data;o.name=name+'_placed';bpy.context.collection.objects.link(o);o.hide_set(False);o.hide_render=False;o.location=p;o.rotation_euler.z=angle;o.scale=(scale,)*3;scene_objects.append(o);return o
box('Study ground',(0,5,-.25),(160,150,.3),'concrete',0);scene_objects.extend(parts);parts.clear()
ground_data=json.loads((ART/'study-ground.json').read_text())
for kind,geometry in ground_data.items():
 polys=[geometry['coordinates']] if geometry['type']=='Polygon' else geometry['coordinates']
 for poly in polys:
  obj=poly_mesh('Unioned '+kind,poly,.15 if kind=='sidewalk' else .02,'concrete' if kind=='sidewalk' else 'asphalt')
  if obj:scene_objects.append(obj)

streets=json.loads((ROOT/'public/data/streets.geojson').read_text())['features'];segments=[]
for f in streets:
 cs=f['geometry']['coordinates'];width=f['properties']['width'];walk=f['properties'].get('sidewalkWidth',1.4)
 for ca,cb in zip(cs,cs[1:]):
  a,b=xy(ca),xy(cb)
  if max(abs((a[0]+b[0])/2),abs((a[1]+b[1])/2))>70:continue
  dx,dy=b[0]-a[0],b[1]-a[1];length=math.hypot(dx,dy)
  if length<.1:continue
  ang=math.atan2(dy,dx);segments.append((a,b,width,walk,ang,length))
  for u in range(3,int(length)-2,5):
   o=box('Illustrative centre marking',(a[0]+dx*u/length,a[1]+dy*u/length,.023),(2,.08,.008),'yellow',0);o.rotation_euler.z=ang
  # Instanced roadside vegetation, outside carriageway. Illustrative positions.
  for u in range(8,int(length)-5,18):
   side=1 if u%2 else -1;off=width/2+max(.8,walk*.65);p=(a[0]+dx*u/length-dy/length*off*side,a[1]+dy*u/length+dx/length*off*side,.17)
   inst('ArvoreOiti' if u%3 else 'ArvoreIpe',p,scale=.85);inst('Floreira',(p[0]+1.7*dy/length,p[1]-1.7*dx/length,.17),ang)
scene_objects.extend(parts);parts.clear()
buildings=json.loads((ROOT/'public/data/scene-buildings.geojson').read_text())['features'];building_count=0
for i,f in enumerate(buildings):
 geom=f['geometry'];polys=[geom['coordinates']] if geom['type']=='Polygon' else geom['coordinates']
 for coords in polys:
  pts=[xy(c) for c in coords[0][:-1]]
  if not pts or any(abs(x)>48 or abs(y)>48 for x,y in pts):continue
  height=float(f['properties'].get('height',6));paint=['cream','blue','rose','ochre'][i%4]
  o=poly_mesh('Footprint_'+str(i),coords,height,paint)
  if o is None:continue
  scene_objects.append(o);building_count+=1;print('Building',building_count,flush=True)
  # Keep the footprint intact. Add modular facade details against outward edge normals.
  area=sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(pts,pts[1:]+pts[:1]));sgn=1 if area>0 else -1
  for a,b in zip(pts,pts[1:]+pts[:1]):
   dx,dy=b[0]-a[0],b[1]-a[1];length=math.hypot(dx,dy)
   if length<2.8:continue
   angle=math.atan2(dy,dx);normal=(sgn*dy/length,-sgn*dx/length);mid=((a[0]+b[0])/2,(a[1]+b[1])/2)
   # Avoid detailing party walls: test point outside footprint against all scene footprint objects later only visually.
   cols=max(1,int(length/2.8))
   for row in range(min(4,int(height/2.8))):
    for col in range(cols):
     u=(col+.5)/cols;x=a[0]+dx*u;y=a[1]+dy*u
     r=angle if sgn>0 else angle+math.pi
     detail=facade_template.copy();detail.data=facade_template.data;bpy.context.collection.objects.link(detail);detail.hide_render=False;detail.hide_set(False)
     detail.location=(x+normal[0]*.08,y+normal[1]*.08,1.65+row*2.8);detail.rotation_euler.z=r;detail.scale.x=min(1.4,length/cols-.4)/1.35;scene_objects.append(detail)
   o=box('Parapet', (mid[0],mid[1],height+.08),(length+.06,.25,.18),'cream',.01);o.rotation_euler.z=angle
  scene_objects.extend(parts);parts.clear()
inst('BancoPro',(3,4,.21),.3);inst('AbrigoPro',(6,6,.21),.3);inst('PosteLED',(-3,8,.21))
# Static posed copy of visitor remains separate from exported animated asset.
for o,n in bodyparts:
 dup=o.copy();dup.data=o.data.copy();dup.modifiers.clear();dup.parent=None;dup.location=o.location+Vector((1.5,1,.025));dup.hide_render=False;bpy.context.collection.objects.link(dup);dup.hide_set(False);scene_objects.append(dup)

# Pack textures into the editable source; portable module pack uses vertex colours.
for name,file in [('asphalt','asphalt'),('concrete','concrete'),('cream','plaster'),('roof','roof'),('bark','bark')]:
 im=bpy.data.images.load(str(ART/'textures'/f'{file}.png'));im.pack();nodes=M[name].node_tree.nodes;tex=nodes.new('ShaderNodeTexImage');tex.image=im
 coord=nodes.new('ShaderNodeTexCoord');tex.projection='BOX';tex.projection_blend=.15;M[name].node_tree.links.new(coord.outputs['Generated'],tex.inputs['Vector']);M[name].node_tree.links.new(tex.outputs['Color'],nodes.get('Principled BSDF').inputs['Base Color'])

scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=32;scene.cycles.use_denoising=False
scene.world=bpy.data.worlds.new('Daylight');scene.world.color=(.25,.3,.4);world=scene.world;world.use_nodes=True;world.node_tree.nodes.get('Background').inputs[0].default_value=(.55,.7,.9,1);world.node_tree.nodes.get('Background').inputs[1].default_value=.55
bpy.ops.object.light_add(type='SUN',location=(20,-30,50));sun=bpy.context.object;sun.name='Late afternoon sun';sun.rotation_euler=(.5,-.45,-.5);sun.data.energy=3;sun.data.angle=.12
bpy.ops.object.camera_add(location=(50,-72,42));cam=bpy.context.object;cam.rotation_euler=(Vector((5,8,2))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=42;scene.camera=cam
scene.render.resolution_x=1500;scene.render.resolution_y=1000;scene.render.resolution_percentage=100;scene.view_settings.view_transform='AgX'
scene['geographic_origin_WGS84']=str(origin);scene['fidelity']='Street topology and adjusted footprints from repository; flat terrain study; heights and architecture approximate; vegetation illustrative.'
scene['building_count']=building_count
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(ART/'KM18_Atelier.blend'),compress=True)
bpy.ops.object.select_all(action='DESELECT')
for o in scene_objects:o.select_set(True)
# Keep procedural box textures in Blender; portable study uses reliable base colours.
texture_links=[]
for material in M.values():
 for link in list(material.node_tree.links):
  if link.to_node.type=='BSDF_PRINCIPLED' and link.to_socket.name=='Base Color':
   texture_links.append((material,link.from_socket,link.to_socket));material.node_tree.links.remove(link)
bpy.ops.export_scene.gltf(filepath=str(OUT/'km18-study.glb'),use_selection=True,export_format='GLB',export_yup=True,export_animations=False,export_vertex_color='NONE')
for material,source,target in texture_links:material.node_tree.links.new(source,target)
(OUT/'km18-assets.json').write_text(json.dumps({'units':'metres','license':'Original procedural assets CC0-1.0; geographic study preserves source licenses in repository README','assets':manifests,'study':{'origin_wgs84':origin,'buildings':building_count,'terrain':'flat study only','geography':'existing scene-buildings and streets; facade details illustrative'}},indent=2,ensure_ascii=False))
scene.render.filepath=str(ART/'km18-aerial.png');bpy.ops.render.render(write_still=True)
cam.location=(-9,1,2.7);cam.rotation_euler=(Vector((25,-2.7,1.9))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=28
scene.render.filepath=str(ART/'km18-street.png');bpy.ops.render.render(write_still=True)
print('KM18_COMPLETE',building_count,len(assets))
