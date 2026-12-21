"""Blender 4.3, metres. Local X along street, -Y towards street, Z up."""
from pathlib import Path
from math import sin, cos, pi
from random import Random
import bpy

root = Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
rng = Random(526)
stone, steel, chalk, dark = 'c5b6a1','39464a','eee8d9','18262c'
verts, faces, colors = [], [], []

def face(points, tint, light=1):
    i = len(verts)
    faces.append(tuple(range(i,i+len(points))))
    verts.extend((x,-d,y) for x,y,d in points)
    rgb = tuple((v/255)**2.2 * light for v in bytes.fromhex(tint))
    colors.extend([(*rgb,1)]*len(points))

def block(x,y,d,w,h,t,c):
    # Back faces buried in the wall are omitted. Bottom and sides bake contact shade.
    a,b=x-w/2,x+w/2
    l,u=y-h/2,y+h/2
    p,q=d-t/2,d+t/2
    face([(a,l,q),(b,l,q),(b,u,q),(a,u,q)],c)
    face([(a,u,q),(b,u,q),(b,u,p),(a,u,p)],c,1.06)
    face([(a,l,p),(b,l,p),(b,l,q),(a,l,q)],c,.56)
    face([(a,l,p),(a,l,q),(a,u,q),(a,u,p)],c,.81)
    face([(b,l,q),(b,l,p),(b,u,p),(b,u,q)],c,.89)

def planter(x,y,w):
    block(x,y,.25,w,.23,.36,'95563e')
    block(x,y+.1,.25,w+.04,.055,.4,'c7825b')
    for j in range(int(w*10)):
        a=x+rng.uniform(-.46,.46)*w
        for k in range(6):
            angle=k*pi/3
            h=rng.uniform(.18,.59)
            b=y+.11
            tip=(a+.21*cos(angle),b+h,.26+.2*sin(angle))
            leaf=[(a,b,.28),(a+.1*cos(angle)+.052,b+h*.61,.36),tip,
                  (a+.1*cos(angle)-.052,b+h*.5,.36)]
            c=rng.choice(['435c35','819551','568052','a2ae54'])
            face(leaf,c)
            face(leaf[::-1],c,.78)

def save(name,index):
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(verts,[],faces)
    attr=mesh.color_attributes.new(name='Color',type='FLOAT_COLOR',domain='POINT')
    for dest,src in zip(attr.data,colors): dest.color=src
    obj=bpy.data.objects.new(name,mesh)
    bpy.context.collection.objects.link(obj)
    obj.location.x=index*6
    verts.clear()
    faces.clear()
    colors.clear()

for variant,wall in enumerate(['caa589','acc0b7','d6cdbb']):
    block(0,1.24,.026,5,2.98,.12,wall)
    block(0,.16,.11,5,.46,.08,'726d64')
    block(0,2.64,.19,5,.14,.48,chalk)
    block(0,2.52,.14,5,.075,.21,steel)
    for x,w in [(-.73,3.12),(1.78,1.02)]:
        block(x,1.13,.11,w,2.64,.11,dark)
        if variant==1:
            for j in range(15):
                block(x,.02+j*.156,.174,w-.05,.136,.081,'687776' if j<12 else '475554')
        else:
            n=round(w/.135)
            for j in range(n):
                block(x-w/2+(j+.5)*w/n,1.14,.18,w/n*.7,2.51,.083,
                      rng.choice(['975e40','ab7852','89563c']) if variant==0 else '546167')
        for y in [.18,1.83,2.36]:
            block(x,y,.219,w,.064,.055,steel)
    # Bonded brick pier, intercom and letter slot
    for row in range(21):
        n=2+row%2
        for j in range(n):
            block(.845+(j-(n-1)/2)*.76/n,.065+.12*row,.146,.76/n-.012,.108,.125,
                  rng.choice(['ad7458','965941','bb805e','9b604b']))
    block(.85,1.48,.235,.24,.34,.08,steel)
    block(.85,1.53,.278,.16,.083,.02,dark)
    block(.85,1.4,.278,.056,.046,.022,chalk)
    block(.85,1.08,.231,.51,.098,.07,dark)
    block(1.45,1.16,.27,.037,.47,.07,stone)
    if variant!=1: planter(.84,.24,.67)
    if variant==0:
        for j in range(32):
            block(-2.42+j*.156,2.73,.24,.12,.076,.56,'b56443')
    save('Portal'+str(variant),variant)

# Shaded upper window with sill, clerestory, side shutters and a planter.
block(0,0,.06,2.36,1.59,.17,chalk)
block(0,0,.16,2.21,1.46,.05,'284655')
for i in [-1,1]:
    block(i*.54,.17,.19,1.04,1.02,.02,'65828c')
    block(i*1.27,0,.17,.35,1.61,.14,'486560')
    for j in range(9): block(i*1.27,j*.16-.66,.25,.33,.041,.07,'638179')
block(0,0,.21,.054,1.45,.036,chalk)
block(0,-.36,.21,2.22,.041,.042,chalk)
block(0,-.82,.23,2.98,.12,.56,stone)
block(0,.87,.31,3,.12,.77,'97634b')
planter(0,-.64,1.52)
save('JanelaJardim',3)
bpy.ops.wm.save_as_mainfile(filepath=str(root/'art/km18/Baptistone.blend'),compress=True)
bpy.ops.export_scene.gltf(filepath=str(root/'public/models/baptistone.glb'),export_materials='NONE',export_vertex_color='ACTIVE',export_all_vertex_colors=True)
