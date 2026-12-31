"""Render a turnaround of the actual Ogre mesh reimports. The body is a local fitting reference only."""
import sys,bpy,math
from pathlib import Path
from mathutils import Matrix,Vector
base=Path(__file__).resolve().parent
tools=base.parents[1]/'Dorulak/src/C1/Game'
src=(tools/'coverage.py').read_text()
src=src[src.index("sex="):src.index('# Stress test')]
src=src.replace('root=Path(__file__).resolve().parent','root=tools')
src=src.replace('import_normals=False','import_normals=True')
root=tools
work=base
where=base/'Assets'
series='Raider' if '--raider' in sys.argv else 'Recovered'
b=bpy
exec(compile(src,'review_setup','exec'))
for key in ('Base Color','Emission Color'):bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs[key].default_value=(.41,.223,.131,1)
bs.inputs['Emission Strength'].default_value=0
bs=nt.nodes.get('Principled BSDF')
bs.inputs['Metallic'].default_value=.19;bs.inputs['Roughness'].default_value=.57
norm=nt.nodes.new('ShaderNodeTexImage');norm.image=b.data.images.load(str(where/('Dorulak_'+series+'_N.dds')));norm.image.colorspace_settings.name='Non-Color'
nm=nt.nodes.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=.67
nt.links.new(norm.outputs[0],nm.inputs['Color']);nt.links.new(nm.outputs[0],bs.inputs['Normal'])
rig.data.pose_position='POSE';rig.hide_render=True
for ob in kit+[body]:ob.hide_render=False
# Arrange three evaluated copies, so the rear tubing and both shoulder silhouettes can be inspected.
for j,(angle,x) in enumerate([(15,-8.2),(85,0),(162,8.2)]):
 C.view_layer.update()
 graph=C.evaluated_depsgraph_get()
 for ob in kit+[body]:
  temp=b.data.meshes.new_from_object(ob.evaluated_get(graph))
  copy=b.data.objects.new('Inspection',temp);sc.collection.objects.link(copy)
  copy.rotation_euler.z=math.radians(angle);copy.location.x=x
for ob in kit+[body]:ob.hide_render=True
cam=sc.camera;cam.location=(0,-90,14.3);cam.rotation_euler=(Vector((0,0,9.72))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.ortho_scale=25.5
sc.render.resolution_x=1620;sc.render.resolution_y=1380;sc.cycles.samples=7
sc.view_settings.exposure=-.19
sc.render.filepath=str(base/'Review'/(('Raider_' if series=='Raider' else '')+sex+'-Ogre.png'))
B.render.render(write_still=True)
