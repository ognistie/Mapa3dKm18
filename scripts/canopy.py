"""Run in Blender 4.3 with --background --factory-startup --python scripts/canopy.py."""
import bpy
from math import sin, cos, pi
from mathutils import Vector as V
from random import Random
from pathlib import Path
root = Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
for variant in range(2):
    rng = Random(432+variant)
    rand = rng.uniform
    verts, faces, colors = [], [], []
    def ring(c, radius, z, n, tint, jitter=0):
        start = len(verts)
        for j in range(n):
            a = 2*pi*j/n
            r = radius * (1+rand(-jitter,jitter))
            verts.append(c+V((cos(a)*r,sin(a)*r,z+rand(-jitter,jitter)*radius)))
            colors.append((*tint,1))
        return start
    def bridge(a,b,n):
        for j in range(n):
            k=(j+1)%n
            faces.append((a+j,a+k,b+k,b+j))
    bark=(.16,.088,.049)
    def limb(a,b,r,s):
        bridge(ring(a,r,0,6,bark),ring(b,s,0,6,bark),6)
    trunk=V((0,0,2.25))
    limb(V((0,0,-.15)),trunk,.194,.117)
    for i in range(11):
        a=i*2.4
        radius=(1.45-.08*i)*(1-.24*variant)
        end=V((cos(a)*radius,sin(a)*radius,3.05+i*(.22+.09*variant)))
        joint=trunk.lerp(end,.54)+V((.1,-.04,.19))
        limb(trunk,joint,.08,.052)
        limb(joint,end,.052,.026)
        for j in range(6):
            az=a+j*2.4
            c=end+V((.56*cos(az),.52*sin(az),rand(-.21,.55)))
            r=rand(.46,.87)
            h=rand(.65,1.06)*r
            tint=V(rng.choice([(.066,.157,.057),(.142,.228,.066),(.082,.182,.09),(.176,.251,.085)]))
            if variant and j==3: tint=V((.44,.27,.36))
            lo=ring(c,r*.36,-h*.8,6,tint*.42,.26)
            mid=ring(c,r,0,6,tint,.32)
            hi=ring(c,r*.48,h*.76,6,tint*1.54,.27)
            bridge(lo,mid,6)
            bridge(mid,hi,6)
            faces.extend([tuple(reversed(range(lo,lo+6))),tuple(range(hi,hi+6))])
            for n in range(5):
                u=V((cos(n*1.26),sin(n*1.26),rand(-.23,.39)))
                v=V((-u.y,u.x,.15))
                base=c+u*r*.75
                idx=len(verts)
                verts.extend([base,base+u*.2-v*.13,base+u*.42+V((0,0,-.09)),base+u*.23+v*.13])
                colors.extend([(*(tint*rand(.7,1.75)),1) for _ in range(4)])
                faces.append(tuple(range(idx,idx+4)))
    mesh=bpy.data.meshes.new('Copa'+str(variant))
    mesh.from_pydata(verts,[],faces)
    color=mesh.color_attributes.new(name='Color',type='FLOAT_COLOR',domain='POINT')
    for dest,src in zip(color.data,colors): dest.color=src
    obj=bpy.data.objects.new(mesh.name,mesh)
    bpy.context.collection.objects.link(obj)
    obj.location.x=variant*6
    for poly in mesh.polygons: poly.use_smooth=True
bpy.ops.wm.save_as_mainfile(filepath=str(root/'art/km18/Copas.blend'),compress=True)
bpy.ops.export_scene.gltf(filepath=str(root/'public/models/copas.glb'),export_materials='NONE',export_vertex_color='ACTIVE',export_all_vertex_colors=True)
