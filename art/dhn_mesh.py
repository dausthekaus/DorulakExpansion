"""DHN building primitives. Z up, south entrance. Runs in Blender with Kenshi IO."""
from pathlib import Path
import bpy,math,random,os
from mathutils import Matrix, Vector
from math import sin,cos,pi
root=Path(__file__).resolve().parent
out=root/'Assets'
ops=bpy.ops
ops.wm.read_homefile(use_empty=True)
ops.preferences.addon_enable(module="bl_ext.user_default.kenshi_io_tools")
bpy.context.preferences.filepaths.save_version=0
s=bpy.context.scene
m=bpy.data.materials.new('DHN • sand-worn steel');m.use_nodes=True
t=m.node_tree.nodes.new('ShaderNodeTexImage')
t.image=bpy.data.images.load(str(root/'Maps/DHN_Post.png'));t.image.pack()
shader=m.node_tree.nodes.get('Principled BSDF')
shader.inputs['Metallic'].default_value=.22
shader.inputs['Roughness'].default_value=.62
m.node_tree.links.new(t.outputs[0],shader.inputs['Base Color'])
random.seed(28)
parts={}
def begin():
    global verts,faces,tiles,uv
    verts=[];faces=[];tiles=[];uv=[]
def face(points,c,coords=None):
    faces.append(tuple(range(len(verts),len(verts)+len(points))))
    verts.extend(points);tiles.append(c)
    if coords==None:
        coords=[(0,0),(1,0),(1,1),(0,1)] if len(points)==4 else [(.5+.49*cos(i*2*pi/len(points)),.5+.49*sin(i*2*pi/len(points))) for i in range(len(points))]
    uv.extend([((c%4+.024+u*.952)/4,(3-c//4+.024+v*.952)/4) for u,v in coords])
def finish(name):
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(verts,[],faces);mesh.update()
    u=mesh.uv_layers.new(name="PlateUV");u.data.foreach_set('uv',[v for a in uv for v in a])
    mesh.materials.append(m)
    ob=bpy.data.objects.new('DHN_'+name,mesh);s.collection.objects.link(ob);parts[name]=ob
    begin()
def box(p,d,c,front=None,rot=None):
    x,y,z=[a*.5 for a in d]
    pts=[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
    v=[Vector(p)+(rot@Vector(q) if rot else Vector(q)) for q in pts]
    for j,f in enumerate([(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7),(3,2,1,0)]):
        face([v[i] for i in f],front if j==0 and front!=None else c)
def beam(a,b,w,h,c):
    x,y=Vector(a),Vector(b);delta=y-x
    box((x+y)/2,(w,h,delta.length),c,rot=delta.to_track_quat('Z','Y').to_matrix())
def pipe(a,b,r,c,n=10):
    a,b=Vector(a),Vector(b);mat=(b-a).to_track_quat('Z','Y').to_matrix()
    ring=[mat@Vector((r*cos(i*2*pi/n),r*sin(i*2*pi/n),0)) for i in range(n)]
    face([a+p for p in reversed(ring)],c);face([b+p for p in ring],c)
    for i,v in enumerate(ring):
        u=ring[i-1];face([a+u,a+v,b+v,b+u],c)
def angle(r,axis):return Matrix.Rotation(r,3,axis)
begin()
