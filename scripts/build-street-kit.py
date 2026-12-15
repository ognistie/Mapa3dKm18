"""Build original metric street modules with Blender 4.3 in an isolated background session."""
from pathlib import Path
import bpy
from math import pi
from mathutils import Vector

output = Path(__file__).resolve().parents[1] / "public" / "models"
output.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
metal, light, timber, glass, jade = '253947','EBE7D9','AC6338','23506A','007B76'
parts = []
materials = {}

def finish(color, bevel=0):
    obj = bpy.context.object
    if bevel:
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        mod = obj.modifiers.new("edge", "BEVEL")
        mod.width = bevel
        mod.segments = 2
        bpy.ops.object.modifier_apply(modifier=mod.name)
    if color not in materials:
        mat = bpy.data.materials.new(color)
        mat.diffuse_color = tuple((int(color[i:i+2],16)/255)**2.2 for i in (0,2,4)) + (1,)
        materials[color] = mat
    obj.data.materials.append(materials[color])
    parts.append(obj)
    return obj

# Blender -Y is the storefront normal, glTF +Z after export.
def block(x,d,h,w,depth,height,color,bevel=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x,-d,h))
    bpy.context.object.scale=(w,depth,height)
    return finish(color,bevel)

def module(name):
    bpy.ops.object.select_all(action='DESELECT')
    for part in parts:
        part.select_set(True)
    bpy.context.view_layer.objects.active=parts[0]
    bpy.ops.object.join()
    obj=bpy.context.object
    obj.name=name
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    mesh=obj.data
    colors=mesh.color_attributes.new(name="Color",type="BYTE_COLOR",domain="CORNER")
    for poly in mesh.polygons:
        rgb=mesh.materials[poly.material_index].diffuse_color
        for i in poly.loop_indices:
            colors.data[i].color=rgb
    mesh.materials.clear()
    parts.clear()

def bench():
    for x in [-.72,.72]:
        block(x,0,.23,.085,.46,.46,metal,.015)
        block(x,-.19,.66,.06,.055,.52,metal)
        block(x,0,.57,.05,.45,.055,metal,.012)
    for i in range(5):
        block(0,i*.093-.18,.445,1.92,.08,.045,timber,.008)
    for i in range(3):
        block(0,-.17,.59+i*.112,1.92,.045,.09,'CD8750',.008)
bench()
module('Banco')
for x in [-1.46,1.46]:
    block(x,-.31,1.21,.10,.12,2.42,metal,.014)
    block(x,.14,2.32,.095,1.31,.09,metal)
block(0,-.335,1.4,2.88,.046,1.52,'487382')
block(0,-.295,1.52,2.86,.04,.105,'E7B548')
block(0,.12,2.45,3.31,1.48,.14,jade,.04)
block(0,.85,2.39,3.23,.072,.18,metal)
block(0,.894,2.36,3.17,.02,.035,light)
block(1.19,-.242,1.37,.38,.08,.67,light)
for i in range(5):
    block(1.19,-.195,1.53-i*.079,.26,.014,.017,jade)
module('Abrigo')
block(0,.01,1.45,5,.1,2.9,'203140')
for x in [-1.72,0,1.72]:
    block(x,.078,1.15,1.54,.075,2.2,glass)
    for sign in [-1,1]:
        block(x+sign*.776,.16,1.15,.045,.07,2.32,light)
    block(x,.123,1.35,1.5,.015,.065,'93CFD2')
    block(x,.121,1.93,1.51,.018,.30,'4B7891')
    if x:
        for j in range(2):
            block(x,.17,.35+j*.45,1.48,.14,.08,'94B6BF')
            for i in range(6):
                block(x-.6+i*.24,.17,.50+j*.45,.15,.105,.2,['DC9558','DDE6C7','8CB5BA'][(i+j)%3])
    else:
        block(0,.15,1.11,.045,.05,2.2,light)
        for s in [-1,1]:
            block(s*.11,.2,1.12,.024,.09,.39,'E2C099')
for x in [-2.41,2.41]:
    block(x,.125,1.2,.2,.24,2.4,timber,.015)
block(0,.15,2.72,5,.26,.62,metal,.035)
for i in range(15):
    x=(i-7)/3
    color='E9B255' if i%2==0 else light
    block(x,.49,2.337,.3335,.84,.058,color).rotation_euler[0]=.23
    block(x,.897,2.169,.3335,.044,.146,color,.009)
module('Vitrine')
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(output/'km18.blend'),compress=True)
bpy.ops.export_scene.gltf(filepath=str(output/'km18.glb'),export_format='GLB',export_materials='NONE',export_vertex_color='ACTIVE',export_yup=True)
