"""Recovered field suit. Bind-space centimetres follow Dorulak's local Blender units."""
import ast,sys,math,os,bpy,bmesh,numpy as np
from math import sin,cos,pi,radians
from mathutils import Matrix,Vector
from pathlib import Path
sys.dont_write_bytecode=True
out=Path(__file__).resolve().parent
here=out.parents[1]/'Dorulak/src/C1'
base=(here/'build.py').read_text()
game=infantry=True
scout=False
male='--male' in sys.argv
raider='--raider' in sys.argv
series='Raider' if raider else 'Recovered'
sex='Male' if male else 'Female'
B,D,C=bpy.ops,bpy.data,bpy.context
B.wm.read_factory_settings(use_empty=True)
C.preferences.filepaths.save_version=0
S=C.scene
# Use the project's world-space geometry helpers without running its model or package generator.
lib=ast.parse(base)
lib.body=[f for f in lib.body if isinstance(f,ast.FunctionDef) and f.name in
 'collection color part geo rings signed shell sym panel circle orb sweep line patch brow turn aim area frame'.split()]
exec(compile(lib,str(here/'build.py'),'exec'))
master=collection(series+' • '+sex)
slots=[collection(k,master) for k in ('01 Filter helmet','02 Core and harness','03 Wrapped sleeves','04 Fatigues','05 Field boots')]
ref=collection('00 Kenshi bind rig')
reference=here.parents[1]/'Dorulak-Linux/Dorulak-1.7'/('Dorulak-1.7.blend' if male else 'Dorulak-1.7_F.blend')
with D.libraries.load(str(reference),link=False) as (src,dst):dst.objects=[sex.lower()+'_skeleton']
rig=dst.objects[0];ref.objects.link(rig);rig.animation_data_clear()
rig.hide_render=True;rig.hide_set(True);rig.data.pose_position='REST'
for p in rig.pose.bones:p.matrix_basis=Matrix.Identity(4)
mats={}
keys='chalk ochre ivory seal black iron alloy cloth flax linen leather hide glass glaze rust olive'.split()
colors=ast.literal_eval(next(n.value for n in ast.parse((out/'atlas.py').read_text()).body if isinstance(n,ast.Assign) and getattr(n.targets[0],'id','')==('scrap' if raider else 'colors')))
maps=[]
for suffix in ['D','N']:
 im=D.images.load(str(out/'Maps'/('Dorulak_'+series+'_'+suffix+'.png')))
 if suffix=='N':im.colorspace_settings.name='Non-Color'
 im.pack();maps.append(im)
for i,key in enumerate(keys):
 m=D.materials.new('Salvage / '+key);m.use_nodes=True;m.diffuse_color=color(colors[i])
 nt=m.node_tree;bs=nt.nodes.get('Principled BSDF')
 bs.inputs['Metallic'].default_value=.43 if i in (0,1,2,5,6,14) else .07
 bs.inputs['Roughness'].default_value=.19 if i in (12,13) else .46 if i in (0,1,2,5,6,14) else .74
 for j,img in enumerate(maps):
  tex=nt.nodes.new('ShaderNodeTexImage');tex.image=img;tex.location=(-650,220-360*j)
  if j:
   nm=nt.nodes.new('ShaderNodeNormalMap');nm.location=(-310,-160);nm.inputs['Strength'].default_value=.7
   nt.links.new(tex.outputs[0],nm.inputs['Color']);nt.links.new(nm.outputs[0],bs.inputs['Normal'])
  else:nt.links.new(tex.outputs[0],bs.inputs['Base Color'])
 mats[key]=m
def box(label,col,x,y,z,w,d,h,cut=.05):
 a=min(w/4,h/4,cut)
 return panel(label,col,[(x+u,z+v) for u,v in sym([(0,-h/2),(w/2-a,-h/2),(w/2,-h/2+a),(w/2,h/2-a),(w/2-a,h/2),(0,h/2)])],y-d/2,d,.016)
def band(label,col,z,x,y,w,d,h,t=0,b=.016):
 return shell(label,col,[(z-h/2,x,y,w,d,t),(z+h/2,x,y,w,d,t)],b,16,.89)
def rivet(x,y,z,r=.052):
 circle('Inset rivet','iron',(x,y,z),r,.055,b=.006,N=8)
def buckle(x,y,z,w,h):
 box('Keeper','alloy',x,y,z,w,.085,h)
 box('Tongue','hide',x,y-.05,z,w-.105,.04,h-.108)
 box('Pin','iron',x,y-.083,z,.04,.033,h*.67)
# Drawn split crown, continuous dipped visor, tapered lower mask and three filter housings.
part(0,'Head')
shell('Gasket','black',[(16.57,0,-.38,.45,.86),(16.89,0,-.25,.723,1.106),(17.36,0,-.2,.94,1.27),(17.94,0,-.17,1.065,1.38),(18.45,0,-.12,1.065,1.32),(19.05,0,-.09,.84,1.03)],N=24,q=.84)
shell('Rear harness','iron',[(17.51,0,-.03,1.024,1.255),(17.67,0,-.03,1.104,1.295),(18.25,0,-.03,1.126,1.318)],N=24,q=.83)
shell('Crown','chalk',[(18.16,0,-.17,1.145,1.525,0,.07),(18.36,0,-.166,1.14,1.505),(18.91,0,-.156,1.043,1.308),(19.29,0,-.13,.852,1.054),(19.54,0,-.09,.548,.681),(19.665,0,-.094,.216,.283),(19.684,0,-.1,.052,.064)],.023,24,.88)
for w,off,c in [(.203,0,'iron'),(.166,.042,'ivory')]:
 patch('Crown spline',c,[[(t*w,y-off*max(0,(18.98-z)/.68),z+off) for t in (-1,1)] for y,z in [(-1.712,18.38),(-1.57,18.83),(-1.248,19.28),(-.814,19.58),(-.3,19.714),(.18,19.692),(.64,19.53),(1.07,19.16),(1.27,18.43)]],(0,0,-.093),.014)
rivet(0,-1.738,18.49)
brow('Optic gasket','black',[(17.535,.82,-1.65,.313,.23),(17.82,1.082,-1.694,.774,.216),(18.17,1.129,-1.712,.85,.119)])
brow('Smoked optic','glass',[(17.635,.837,-1.687,.318,.19),(17.814,1.062,-1.726,.699,.207),(18.098,1.093,-1.732,.801,.116)])
brow('Smoke highlight','glaze',[(17.983,.994,-1.747,.688,.108),(18.035,1,-1.747,.69,.11)])
brow('Face shell','chalk',[(16.63,.396,-1.38,.21,.12),(16.944,.749,-1.603,.43,.177),(17.39,.963,-1.656,.569,.224),(17.655,1.091,-1.705,.785,.256)],.21)
for side in (-1,1):
 part(0,'Head',side)
 patch('Malar armour','ochre' if side<0 else 'chalk',[
 [(.455,-1.348,16.865),(.729,-.991,17.032),(.843,-.46,17.328)],
 [(.643,-1.488,17.43),(.97,-.917,17.626),(1.099,-.215,17.824)],
 [(.925,-1.229,17.866),(1.103,-.89,18.115),(1.123,-.219,18.18)]],(-.12,.1,0))
 line('Split jaw','iron',[(.326,-1.599,16.97),(.473,-1.548,17.35),(.724,-1.442,17.797)],.039,N=7)
 for x,r,c in [(1.096,.499,'black'),(1.172,.444,'iron'),(1.242,.354,'alloy'),(1.291,.293,'iron'),(1.319,.069,'black')]:
  circle('Ear baffle',c,(x,-.232,17.922),r,.109,'X',.011,18)
 axis=Vector((.49,-.872,0));center=Vector((.545,-1.465,16.963))
 for col,off,r in [('black',0,.315),('iron',.116,.28),('alloy',.178,.227),('black',.204,.173),('iron',.235,.114)]:
  sweep('Respirator',col,[(*(center+axis*(off+f)),r,r) for f in (-.105,.04)],(0,0,1),16)
part(0,'Head')
panel('Breathing block','black',sym([(0,16.54),(.266,16.56),(.409,16.914),(.248,17.29),(0,17.34)]),-1.774,.462,.035)
box('Cartridge','iron',0,-1.81,16.921,.492,.205,.596,.108)
for i in range(3):box('Intake','black',0,-1.922,16.8+.108*i,.343,.036,.056)
part(1,'Neck')
shell('Canvas neck seal','seal',[(15.69,0,.186,.924,.959),(16.18,0,.08,.843,.857),(16.811,0,-.129,.702,.947),(17.11,0,-.15,.683,.92)],N=20)
part(1,'Spine2')
band('Collar','hide',16.04,0,.128,1.038,1.004,.357)
# Dished chest stamping, lower edge cut away for the overlapping abdominal lames.
part(1,'Spine2')
def chestrow(z,w,y,bend,dip):
 return [(t*w,y+bend*t*t,z-dip*max(0,(abs(t)-.55)*2.223)) for t in np.linspace(-1,1,13)]
for extra,col in [(.064,'hide'),(0,'chalk')]:
 rows=[chestrow(z-extra,w+extra,y+extra*1.4,b,d) for z,w,y,b,d in
  [(13.85,1.332,-1.717,.519,.582),(14.015,1.704,-1.771,.81,.283),(14.59,1.809,-1.708,.892,.124),(15.19,1.544,-1.336,.599,.174),(15.604,1.044,-1.031,.281,.084)]]
 patch('Sternal shell',col,rows,(0,.267,0),.032)
for side in (-1,1):
 part(1,'Spine2',side)
 sweep('Load strap','hide',[(1.32,-.866,14.98,.232,.122),(1.451,-.58,15.66,.244,.139),(1.46,-.243,15.936,.235,.139),(1.34,.448,16.09,.212,.114),(1.24,1.092,15.801,.225,.133),(1.145,1.501,15.236,.195,.128)],(1,0,0),8)
 buckle(1.343,-.922,15.33,.36,.394)
 panel('Floating rib','ochre' if side==1 else 'chalk',[(1.184,13.44),(1.512,13.067),(1.86,13.526),(1.8,14.355),(1.616,14.152)],lambda x,z:-1.344+1.6*(x-1.35),.206,.022)
 rivet(1.517,-1.104,13.512)
 rivet(1.27,-1.31,14.067)
 sweep('Rib belt','leather',[(1.445,-1.036,13.43,.12,.161),(1.787,-.601,13.495,.113,.165),(1.819,.216,13.763,.12,.167),(1.737,.884,13.92,.122,.157),(1.115,1.452,14.096,.151,.18)],(0,0,1),8)
part(1,'Spine2')
for size,dy,col in [(.559,0,'black'),(.488,-.052,'alloy'),(.36,-.089,'iron')]:
 panel('Adapter bay',col,[(.829+u*size,14.875+v*size) for u,v in [(-.5,-.61),(.5,-.61),(.414,.52),(-.579,.52)]],lambda x,z:-1.427+dy+.53*(x-.829)+.556*(z-14.875),.16,.023)
for j in range(2):
 box('Contact slot','black',.809,-1.583+j*.08,14.782+j*.154,.227,.103,.067)
# One visibly field-repaired cheek of the front shell.
panel('Sternal repair','ochre',[(-1.681,14.278),(-1.306,13.855),(-.886,14.143),(-1.326,14.51)],lambda x,z:-1.826+.275*x*x,.088,.012)
for x,z in [(-1.483,14.268),(-1.085,14.147)]:rivet(x,-1.851+.275*x*x,z)
for j,(z,w,depth) in enumerate([(13.512,.94,-1.63),(12.797,.816,-1.441),(12.073,.737,-1.361),(11.32,.639,-1.377)]):
 part(1,'Spine1' if j<2 else 'Spine')
 for front in [True,False]:
  y=depth if front else (1.615 if j<2 else 1.525)
  f=1 if front else -1
  for col,shift,pad in [('iron',.091,.054),('chalk' if j!=2 else 'ochre',0,0)]:
   panel('Sliding abdominal scale',col,[(x*(w+pad),z+a*(1+pad)) for x,a in sym([(0,-.386),(.72,-.367),(1,.061),(.868,.362),(0,.377)])],lambda x,h:y+f*(shift+.237*x*x+.154*(h-z)),f*.226,.031)
part(1,'Spine2')
box('Cell cradle','hide',0,1.394,14.63,2.55,.71,2.35,.312)
box('Generator body','iron',0,1.825,14.65,2.145,.693,2.024,.225)
box('Generator lid','chalk',0,2.129,14.675,1.96,.246,1.933,.227)
for j in range(4):
 z=14.057+j*.387
 box('Radiator slot','black',0,2.245,z,1.371,.102,.185)
 box('Vent lip','iron',0,2.291,z+.078,1.405,.109,.057)
for side in (-1,1):
 part(1,'Spine2',side)
 box('Dorsal clamp','ochre',1.118,1.851,14.736,.303,.456,.605)
 for z in (13.99,15.35):rivet(.802,2.251,z,.065)
 for col,z,r in [('iron',13.54,.248),('alloy',13.435,.212)]:
  band('Sternal coupler',col,z,.962,-1.479,r,r,.214)
 # Continuous flexible hoses from chest to cell. Ribs share the same spine blend as the tube.
 path=np.array([(.919,-1.375,13.89),(.96,-1.45,13.396),(1.143,-1.479,12.952),(1.473,-1.278,12.646),(1.778,-.718,12.497),(1.89,-.12,12.465),(1.854,.655,12.466),(1.579,1.228,12.445),(1.225,1.69,12.537),(.827,1.934,12.666),(.574,1.958,13.073),(.534,1.911,13.781)])
 path[:,2]+=(.1 if side==1 else -.12)*np.sin(np.linspace(0,pi,len(path)))
 for _ in range(2):path=np.vstack([path[0],np.stack([.75*path[:-1]+.25*path[1:],.25*path[:-1]+.75*path[1:]],axis=1).reshape(-1,3),path[-1]])
 axis=np.diff(path,axis=0);axes=np.vstack([axis,axis[-1]]);axes/=np.linalg.norm(axes,axis=1)[:,None]
 # Parallel-transport the ring so the elbow never twists on its axis.
 u=Vector((1,0,0));loops=[]
 for p,t in zip(path,axes):
  t=Vector(t);v=t.cross(u).normalized();u=v.cross(t)
  loops.append([tuple(Vector(p)+.156*(cos(a)*u+sin(a)*v)) for a in np.arange(10)*pi/5])
 rings('Assist hose','black',loops)
 for j in range(3,len(path)-2,2):
  p=path[j];t=axes[j];thick=j in (3,len(path)-3);r=.212 if thick else .17
  sweep('Hose collar','alloy' if thick else 'iron',[(*(p+t*k),r,r) for k in (-.10,.10) if thick] or [(*(p+t*k),r,r) for k in (-.033,.033)],(1,0,0) if abs(t[0])<.85 else (0,0,1),10)
# Shoulder plates end above the elbow, with a longer salvaged right cap.
for side in (-1,1):
 part(2,'*UpperArm',side)
 long=side<0
 shell('Sleeve','olive',[(12.969,1.614,.525,.56,.681),(13.403,1.598,.49,.61,.735),(14.376,1.658,.467,.663,.729),(15.313,1.751,.39,.704,.828),(15.722,1.696,.396,.505,.62)],N=16)
 band('Sleeve hem','cloth',13.35,1.59,.51,.631,.753,.168,.093)
 if long:
  shell('Lower pauldron','ochre',[(14.32,2.097,.36,.645,.812,-.39),(14.631,2.063,.38,.681,.91,-.37),(15.19,1.973,.41,.676,.877,-.24)],.025,12,.8)
 for col,z in [('hide',-.108),('chalk',0)]:
  shell('Scavenged pauldron',col,[(h+z+(.14 if not long else 0),x,.365,w if long else w*.92,d,a) for h,x,w,d,a in [(14.913,2.066,.787,1.02,-.412),(15.427,2.009,.788,1.025,-.333),(15.926,1.836,.621,.821,-.274),(16.109,1.697,.357,.599,-.122)]],.027,16,.76)
 for x in [1.83,2.37]:rivet(x,-.638+(x-2.07)**2*.54,15.092-.474*(x-2.067)+.14*(not long),.065)
 if not long:
  panel('Elbow patch','leather',[(1.385,13.69),(1.887,13.842),(1.836,14.404),(1.243,14.264)],lambda x,z:-.277+.66*(x-1.621)**2,.12)
 part(2,'*Forearm',side)
 # Overlapping, irregular linen turns. Nothing extends over the hand.
 for i in range(9):
  z=9.392+i*.272
  t=.102*sin(i*.93+side*1.1)
  w=.392+.027*i;d=.49+.032*i
  shell('Field dressing',('linen','flax','linen')[i%3],[(z-.166,1.776-.011*i,.555,w,d,t),(z+.066,1.776-.011*i,.555,w+.041,d+.036,t),(z+.193,1.776-.011*i,.555,w+.024,d+.031,t)],.012,16,.9)
 for i in (2,7):
  z=9.39+i*.272;d=.568+.031*i
  band('Brace strap','hide',z,1.769-.011*i,.555,.483+.027*i,d,.209,.035)
  buckle(1.88,.55-d,z,.337,.303)
 if side==1:
  panel('Salvaged arm splint','ochre',[(1.417,10.27),(1.698,10.304),(1.781,11.148),(1.44,11.192)],lambda x,z:-.054-.126*(z-10.2)+.8*(x-1.709)**2,.112)
  rivet(1.569,-.136,10.925)
part(3,'Pelvis')
band('Web belt','hide',10.343,0,.284,2.042,1.602,.477)
band('Web face','leather',10.363,0,.283,2.066,1.623,.352)
panel('Gut plate','chalk',sym([(0,9.757),(.43,9.878),(.687,10.478),(.581,10.622),(0,10.56)]),lambda x,z:-1.493+.21*x*x,.278,.046)
for side in (-1,1):
 part(3,'Pelvis',side)
 buckle(.846,-1.242,10.349,.309,.434)
 x=1.611;y=-.886;w=.446 if side<0 else .339
 z=9.612 if side<0 else 9.839
 for col,h,d in [('hide',1.425,.365),('leather',1.308,.41)]:
  box('Canvas pouch',col,x,y,z,w*2,d*2,h,.107)
 box('Folded flap','leather',x,y-.371,z+.387,w*2+.02,.208,.576)
 box('Pouch tab','hide',x,y-.489,z+.186,.166,.07,.343)
 rivet(x,y-.536,z+.127,.061)
 part(3,'*Thigh',side)
 band('Thigh webbing','hide',7.951,1.049,.179,1.012,1.163,.355,.167)
 buckle(1.301,-.973,7.988,.421,.383)
 if side==1:
  panel('Sewn reinforcement','olive',[(.761,6.478),(1.309,6.779),(1.353,7.48),(.619,7.266)],lambda x,z:-.89+.72*(x-1.036)**2-.185*(z-7),.165,.012)
 part(3,'*Calf',side)
 band('Knee strap','leather',5.454,1.076,.238,.768,.932,.332)
 for col,ds,w in [('hide',0,.659),('ochre' if side>0 else 'chalk',-.104,.541)]:
  panel('Knee cup',col,[(1.064+w*x,5.475+w*z) for x,z in sym([(0,-1.103),(.63,-1.043),(1,.052),(.683,1.038),(0,1.152)])],lambda x,z:-.847+ds+.544*(x-1.06)**2+.291*(z-5.475)**2,.277,.033)
 circle('Knee ratchet','iron',(1.733,.039,5.431),.308,.194,'X',N=12)
 circle('Knee pivot','alloy',(1.849,.039,5.431),.151,.069,'X',N=8)
 shell('Boot shaft','hide',[(.794,1.07,.184,.516,.687),(1.621,1.071,.215,.579,.702),(2.55,1.094,.274,.587,.742),(3.41,1.128,.395,.711,.884)],.023,16)
 band('Gaiter strap','leather',3.41,1.124,.394,.757,.922,.381)
 buckle(1.604,-.392,3.37,.312,.399)
 panel('Shin splint','chalk' if side==1 else 'ochre',[(.738,1.424),(1.384,1.464),(1.583,3.668),(1.429,3.839),(.714,3.732),(.627,3.614)],lambda x,z:-.643+.625*(x-1.102)**2-.043*(z-2),.189,.026)
 for z in [1.629,3.53]:rivet(1.155,-.65-.041*(z-2),z)
 part(4,'*Foot',side)
 for z0,z1,w,d,col in [(-.46,-.207,.728,1.623,'black'),(-.228,.004,.721,1.611,'hide'),(-.018,.37,.694,1.591,'leather')]:
  shell('Welt',col,[(z0,1.066,-.529,w,d),(z1,1.066,-.529,w-.018,d-.031)],.026,16,.54)
 for j in range(7):
  box('Lug','black',1.067,-1.873+.431*j,-.456,1.244 if j not in (0,6) else .924,.331,.188)
 shell('Vamp','hide',[(.151,1.07,-.465,.687,1.481),(.61,1.07,-.285,.645,1.198),(.975,1.07,.087,.595,.846),(1.37,1.07,.212,.593,.795)],.024,16,.69)
 shell('Toe guard','chalk',[(.008,1.064,-1.608,.686,.554),(.368,1.064,-1.589,.667,.526),(.55,1.064,-1.451,.571,.362)],.019,16,.57)
 band('Ankle strap','leather',1.038,1.07,.044,.681,.914,.294)
 buckle(1.379,-.853,1.044,.305,.317)
if raider:exec((out/'raider_parts.py').read_text())
if male:
 exec((here/'Game/fit.py').read_text())
# Run Dorulak's fitted, weighted surface algorithm without the glove or wrist inserts.
code=(here/'Game/seals.py').read_text()
code=code[:code.index('  if scout:\n   sleeve(k+')] + code[code.index("  sleeve(k+'elbow liner'"):]
code=code.replace('8.88,15.25','9.028 if not male else 9.04,15.48').replace('2.04,9.58','1.88,9.58')
code=code.replace('lambda z:.097,24,side','lambda z:.139 if 11.5<z<13 else .097,24,side').replace('else .132 if 4.3','else .155 if 4.3')
exec(compile(code,'weighted_liners','exec'))
# A bias-cut gusset below the pelvis stays seated between the independently flexing thighs.
part(3,'Pelvis')
shell('Seat gusset','cloth',[(8.603,0,.187,.387,.664),(8.856,0,.267,.569,1.043),(9.356,0,.227,.838,1.145),(9.638,0,.226,.715,1.172)],.01,16,.89)
for side in (-1,1):
 part(2,'*UpperArm',side)
 shell('Sleeve gusset','olive',[(13.74,1.599+.13*male,.53,.519,.598),(14.557,1.636+.14*male,.568,.622,.861),(15.13,1.706+.14*male,.492,.66,.924),(15.43,1.836+.14*male,.424,.497,.644)],.014,16)
if not male:
 for side in (-1,1):
  part(4,'*Foot',side)
  shell('Heel counter','hide',[(-.07,1.064,.395,.66,.703),(.492,1.064,.395,.651,.7),(.936,1.064,.232,.594,.776)],.015,16,.61)
 for ob in slots[3].objects:
  if 'seat' in ob.name:
   for v in ob.data.vertices:
    if 10.25<v.co.z<11.16 and v.co.y<0:v.co.y-=.061
if male:
 for ob in slots[4].objects:
  for v in ob.data.vertices:
   if v.co.y<-.93:v.co.y+=.162*(v.co.y+.93)
# Smooth feed from rigid cell on Spine2 to lower ribs on Spine1.
for ob in slots[1].objects:
 for v in ob.data.vertices:
  x,y,z=v.co
  if y<-.1 and ob.name.startswith(('Sternal','Contact slot','Adapter bay','Inset rivet','Floating rib','Assist hose','Hose collar','Sliding abdominal','Load strap','Keeper','Pin','Tongue')):
   f=float(np.interp(z,[12.95,13.38,13.9,14.31,14.94,15.84],[0,.186,.277,.177,.086,0]))
   v.co.y-=f*(.54 if male else 1)*min(1,-y/.79)
  if ob.name.startswith('Collar'):
   v.co.x*=1.12;v.co.y*=1.11;v.co.z+=.15
 if ob.name.startswith(('Assist hose','Hose collar')):
  lo=ob.vertex_groups.new(name='Bip01 Spine1')
  for v in ob.data.vertices:
   f=min(.9,max(0,(13.68-v.co.z)*.84))
   if f>.002:
    lo.add([v.index],f,'REPLACE');ob.vertex_groups[0].add([v.index],1-f,'REPLACE')
 if not male and ob.name.startswith(('Sternal','Contact slot','Adapter bay','Inset rivet','Floating rib')):
  lr=[ob.vertex_groups.new(name=k+' Boob') for k in 'LR']
  for v in ob.data.vertices:
   x,y,z=v.co
   if y>-.334:continue
   f=float(np.interp(z,[13,13.78,14.22,15,15.56],[.27,.66,.68,.29,.08]))
   a=min(.984,max(.016,.5+.422*x))
   ob.vertex_groups[0].add([v.index],1-f,'REPLACE')
   for g,weight in zip(lr,(f*a,f*(1-a))):g.add([v.index],weight,'REPLACE')
for ob in master.all_objects:
 if ob.name.startswith(('Field dressing','Brace strap','Knee strap','Ankle strap','Web belt','Web face')):
  arm=ob.name.startswith(('Field dressing','Brace strap'))
  for v in ob.data.vertices:
   x,y,z=v.co
   cy=.51 if arm else .246 if z>4 else .044
   cx=(1.87 if male else 1.73) if arm else 0 if z>9 else 1.094
   v.co.x+=(x+.04-math.copysign(cx,x))*(.046 if arm or z>9 else .081)
   v.co.y+=(y-cy)*(.156 if arm and y>cy else .08 if z<6 or (z>9 and not arm and y>cy) else 0)
 if ob.name.startswith('Flex'):
  if 'knee liner' in ob.name or 'seat' in ob.name:ob.data.materials[0]=mats['cloth']
  if 'elbow liner' in ob.name:ob.data.materials[0]=mats['olive']
  for v in ob.data.vertices:
   if 'knee liner' in ob.name or 'elbow' in ob.name:
    x,y,z=v.co
    f=.025*(1+sin(12*z+1.8*sin(3*y)+2*x))
    v.co.x+=f*(x-math.copysign(1.08 if 'knee' in ob.name else 1.72,x))
    v.co.y+=f*(y-.36)
 # Planar UVs per part with a stable projection across each polygon, before bevels.
 d=ob.data;d.update()
 uv=d.uv_layers.new(name='Salvage')
 xyz=np.array([v.co[:] for v in d.vertices])
 axes=np.array([[1,2],[0,2],[0,1]])
 plane=np.argmax(abs(np.array([f.normal[:] for f in d.polygons])),axis=1)
 ax=axes[np.repeat(plane,[len(f.vertices) for f in d.polygons])]
 tile=keys.index(next(k for k,m in mats.items() if m==d.materials[0]))
 center=(xyz.max(0)+xyz.min(0))*.5
 span=max(2.9 if tile in (0,1,2) else 1.6,np.ptp(xyz,axis=0).max())
 offset=np.array([tile%4,tile//4])+.5
 xy=np.take_along_axis((xyz-center)[[l.vertex_index for l in d.loops]],ax,axis=1)
 if center[0]<-.12:xy[:,0]*=-1
 if sum(map(ord,ob.name))%2==1:xy[:,1]*=-1
 uv.data.foreach_set('uv',np.ascontiguousarray(((offset+.926*xy/span)/4).ravel(),dtype='f'))
 for mod in ob.modifiers:
  if mod.type=='BEVEL':mod.segments=1
 ob.data.name=ob.name
rig.data.pose_position='POSE'
for side,sg in [('L',1),('R',-1)]:
 turn(side+' UpperArm',-sg*16,'Y');turn(side+' Forearm',-sg*2,'Y')
 turn(side+' Thigh',-sg*2.25,'Y');turn(side+' Foot',sg*2.25,'Y')
exec(base[base.index('# Studio'):base.index('def frame(')])
S.name=series+' | '+sex;cam.name='Inspection';rig.name=series+' · '+sex.lower()+' skeleton'
S.view_settings.exposure=-.38;S.cycles.samples=5;S.cycles.max_bounces=3
frame(18,9.67,22,730,1050,3)
for area in C.screen.areas:
 if area.type=='VIEW_3D':
  v=area.spaces.active.region_3d;v.view_perspective='ORTHO';v.view_distance=26;v.view_location=(0,0,10);v.view_rotation=cam.rotation_euler.to_quaternion()
  area.spaces.active.overlay.show_overlays=False;area.spaces.active.shading.color_type='MATERIAL'
B.preferences.addon_enable(module='bl_ext.user_default.kenshi_io_tools')
groups={'Cuirass':[1,2],'Helmet':[0],'Boots':[4],'Greaves':[3]}
B.wm.save_as_mainfile(filepath=str(out/'Source'/(series+'_'+sex+'.blend')))
def render(target,angle,z,scale,w,h,pitch=2):
 frame(angle,z,scale,w,h,pitch)
 S.render.filepath=str(out/target);B.render.render(write_still=True)
if '--preview' in sys.argv:
 # Show the actual fit-reference hands in the posed inspection only.
 with D.libraries.load(str(reference),link=False) as (src,dst):dst.objects=[k for k in src.objects if 'Fit reference' in k]
 body,=dst.objects;ref.objects.link(body);body.parent=None;body.matrix_world=Matrix.Identity(4)
 body.hide_render=False;body.hide_viewport=False;body.hide_set(False)
 body.modifiers.clear();body.modifiers.new('Fit','ARMATURE').object=rig
 skin=D.materials.new('Reference skin');skin.use_nodes=True;skin.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.41,.223,.131,1)
 body.data.materials.clear();body.data.materials.append(skin)
 render('Review/'+('Raider_' if raider else '')+sex+'.png',12,9.66,22,700,1024)
 render('Review/'+('Raider_' if raider else '')+sex+'-back.png',159,9.66,22,700,1024)
 render('Review/'+('Raider_' if raider else '')+sex+'-close.png',-31,15.74,9.5,930,930,5)
 D.objects.remove(body,do_unlink=True)
if '--draft' not in sys.argv:
 export=(here/'Game/export.py').read_text()
 if '--icons' in sys.argv:
  exec(export[export.index('  floor.hide_render'):export.index('for p in rig.pose')].replace('  floor.hide_render','if True:\n  floor.hide_render'))
 # Preserve the per-part UVs used by the Blender materials in the single-material game mesh.
 export=export[export.index('for p in rig.pose'):]
 export=export[:export.index(' # Major-axis')]+export[export.index(' d.materials.clear()'):]
 exec(compile(export,'export_recovered','exec'))
