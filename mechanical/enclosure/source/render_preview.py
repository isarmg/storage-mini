"""Render an exploded view from the FreeCAD tessellations (not image generation)."""
import bpy, json, sys, math
from pathlib import Path
from mathutils import Vector
out=Path(sys.argv[sys.argv.index('--')+1]).resolve()
m=json.loads((out/'.mesh.json').read_text())
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
s=bpy.context.scene
def mat(name,col,rough=.35,metal=.0):
    m=bpy.data.materials.new(name);m.diffuse_color=(*col,1);m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(*col,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
    return m
steel=mat('Lower shell',(.26,.38,.47),.32,.28)
cap=mat('Lid',(.47,.54,.58),.30,.32)
floor=mat('Stage',(.70,.77,.82),.84)
def adda(label,key,color,z):
    a=m[key]; mesh=bpy.data.meshes.new(label)
    mesh.from_pydata(a['points'], [], a['triangles']);mesh.validate();mesh.update()
    ob=bpy.data.objects.new(label,mesh);s.collection.objects.link(ob);ob.location.z=z
    mesh.materials.append(color)
    return ob
adda('Lower housing','lower-housing',steel,0)
adda('Separate flat lid','top-lid',cap,94)
bpy.ops.mesh.primitive_plane_add(size=1600,location=(0,0,-1));bpy.context.object.data.materials.append(floor)
def point(ob,to):ob.rotation_euler=(Vector(to)-ob.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add(location=(280,-355,234))
cam=bpy.context.object;point(cam,(0,0,47));s.camera=cam
cam.data.type='ORTHO';cam.data.ortho_scale=251;cam.data.clip_end=2550
for name,xyz,power,size in [
    ('Key',(-93,-220,265),2_800_000,245),
    ('Fill',(195,-2,166),1_350_000,180),
    ('Rim',(-72,170,234),2_350_000,160)]:
    light=bpy.data.lights.new(name,'AREA');light.energy=power;light.shape='DISK';light.size=size
    ob=bpy.data.objects.new(name,light);s.collection.objects.link(ob);ob.location=xyz;point(ob,(0,0,35))
s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.60,.68,.78,1)
s.world.node_tree.nodes['Background'].inputs[1].default_value=.32
s.render.engine='CYCLES';s.cycles.samples=28;s.cycles.use_denoising=False
s.render.resolution_x=1100;s.render.resolution_y=850;s.render.resolution_percentage=100
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=90;s.render.filepath=str(out/'SM128-L50-exploded.jpg')
bpy.ops.render.render(write_still=True)
