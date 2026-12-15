import bpy, math
from mathutils import Vector
from pathlib import Path
P=Path(__file__).resolve().parents[1];bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(P/'public/models/km18-pro.glb'))
assets={o.name:o for o in bpy.context.scene.objects if o.type=='MESH'}
for o in assets.values():
 if not o.data.materials:
  m=bpy.data.materials.new('Vertex palette');m.use_nodes=True
  attr=m.node_tree.nodes.new('ShaderNodeVertexColor');attr.layer_name=o.data.color_attributes[0].name
  m.node_tree.links.new(attr.outputs['Color'],m.node_tree.nodes.get('Principled BSDF').inputs['Base Color']);o.data.materials.append(m)
 o.hide_render=True
 for m in o.data.materials:
  if m and m.use_nodes:
   bs=m.node_tree.nodes.get('Principled BSDF')
   if bs:bs.inputs['Metallic'].default_value=0;bs.inputs['Roughness'].default_value=.8
# Show the complete library as a collection of scaled models, including their backs and volume.
layout=[('CasaTerrea',(-11,4,0),1),('Sobrado',(-1,5,0),1),('ComercioCafe',(10,4,0),1),('ComercioMercado',(20,4,0),1),('PredioResidencial',(20,21,0),.85),('ArvoreOiti',(-10,17,0),1.2),('ArvoreIpe',(-3,17,0),1.2),('Floreira',(-7,-4,0),1.4),('BancoPro',(-2,-4,0),1.3),('AbrigoPro',(5,-4,0),1.2),('PosteLED',(11,-3,0),1),('RuaCalcada',(-15,-7,-.1),.7)]
for name,p,s in layout:
 o=assets[name];o.hide_render=False;o.location=p;o.scale=(s,)*3
bpy.ops.mesh.primitive_plane_add(size=200);ground=bpy.context.object;m=bpy.data.materials.new('Warm studio');m.diffuse_color=(.57,.6,.53,1);ground.data.materials.append(m);ground.location.z=-.16
world=bpy.data.worlds.new('Sky');bpy.context.scene.world=world;world.use_nodes=True;world.node_tree.nodes.get('Background').inputs[0].default_value=(.66,.78,.9,1);world.node_tree.nodes.get('Background').inputs[1].default_value=.6
bpy.ops.object.light_add(type='SUN');sun=bpy.context.object;sun.rotation_euler=(.4,-.5,-.4);sun.data.energy=3;sun.data.angle=.15
bpy.ops.object.camera_add(location=(39,-48,37));cam=bpy.context.object;cam.rotation_euler=(Vector((3,8,3))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=56
scene=bpy.context.scene;scene.camera=cam;scene.render.engine='CYCLES';scene.cycles.samples=32;scene.cycles.use_denoising=False;scene.view_settings.view_transform='AgX';scene.render.resolution_x=1600;scene.render.resolution_y=1100;scene.render.resolution_percentage=100;scene.render.filepath=str(P/'art/km18/asset-library.png');bpy.ops.render.render(write_still=True)
# Source saved in original scale at origin, all modules separate.
for name,o in assets.items():o.location=(0,0,0);o.scale=(1,1,1);o.hide_render=False
bpy.data.objects.remove(ground,do_unlink=True)
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(P/'art/km18/AssetLibrary.blend'),compress=True)
