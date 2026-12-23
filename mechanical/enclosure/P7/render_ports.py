"""Render actual corrected STEP geometry, not an illustration.
python render_ports.py  (requires CadQuery, Blender and its CPU renderer).
"""
from pathlib import Path
import json,subprocess,tempfile
import cadquery as cq
root=Path(__file__).resolve().parent
out=root.parents[2]/'electrical/mainboard/renders/ports-fitted.png'
with tempfile.TemporaryDirectory() as work:
    work=Path(work)
    parts=[solid for shape in cq.importers.importStep(str(root/'SM128-P7-fit-study.step')).vals() for solid in shape.Solids()]
    assert len(parts)==4
    meshes=[]
    for s in parts:
        verts,faces=s.tessellate(.08,.12)
        meshes.append(dict(vertices=[v.toTuple() for v in verts],faces=faces,volume=s.Volume()))
    meshes.sort(key=lambda x:x['volume'],reverse=True)
    source=work/'mesh.json';source.write_text(json.dumps(meshes))
    script=work/'render.py';script.write_text("""
import bpy, json, sys
from mathutils import Vector
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
source,out=sys.argv[sys.argv.index('--')+1:]
colors=[(.52,.55,.60,1),(.05,.19,.10,1),(.70,.72,.74,1),(.70,.72,.74,1)]
for i,part in enumerate(json.load(open(source))):
    mesh=bpy.data.meshes.new('STEP tessellation');mesh.from_pydata(part['vertices'],[],part['faces']);mesh.update()
    obj=bpy.data.objects.new('CAD '+str(i),mesh);bpy.context.collection.objects.link(obj)
    mat=bpy.data.materials.new('Finish '+str(i));mat.diffuse_color=colors[min(i,3)];mat.use_nodes=True
    bs=mat.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=colors[min(i,3)];bs.inputs['Metallic'].default_value=.72 if i!=1 else .05;bs.inputs['Roughness'].default_value=.32
    obj.data.materials.append(mat)
    for p in mesh.polygons:p.use_smooth=True
def aim(obj,target):obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add(location=(24,180,150));cam=bpy.context.object;aim(cam,(0,0,23));cam.data.type='ORTHO';cam.data.ortho_scale=168;cam.data.clip_end=1000
scene=bpy.context.scene;scene.camera=cam
for loc,power,size in [((0,145,160),350000,130),((-140,80,100),200000,110),((130,-30,170),200000,100)]:
    bpy.ops.object.light_add(type='AREA',location=loc);l=bpy.context.object;aim(l,(0,10,25));l.data.energy=power;l.data.shape='DISK';l.data.size=size
scene.render.engine='CYCLES';scene.cycles.samples=48;scene.cycles.use_denoising=False
scene.world.color=(.18,.18,.18);scene.render.resolution_x=1500;scene.render.resolution_y=1100;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.render.filepath=out;scene.render.film_transparent=False
bpy.ops.render.render(write_still=True)
""")
    subprocess.run(['blender','-b','-t','4','--python-exit-code','1','-P',str(script),'--',str(source),str(out)],check=True)
