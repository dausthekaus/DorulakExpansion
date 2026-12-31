"""Second Empire hand-repaired chalk enamel, canvas and iron. 4 by 4 BC3 atlas."""
from pathlib import Path
import sys,math,random
from PIL import Image,ImageDraw,ImageFilter
import numpy as np
root=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(root.parents[1]/'Dorulak/Dorulak-Linux/Dorulak-1.7'))
from dds import save
colors=['c9b9a6','a8957b','e1d1ba','4c4943','252222','6e665c','989087','423f3a',
        'bca989','d6c5a6','69503c','483328','171f26','344450','875134','515042']
raider='--raider' in sys.argv
scrap=['755345','bd782d','cdb88a','512e25','201b19','494744','948677','37302b',
       '90442c','9d754c','583928','382722','201b15','f7b147','aa4125','555142']
if raider:colors=scrap
n=512
x,y=np.meshgrid(np.arange(n),np.arange(n))
random.seed(912)
rng=np.random.default_rng(231)
rand=random.randrange
def noise(size):
 return np.asarray(Image.fromarray(rng.standard_normal((size,size)).astype('f')).resize((n,n),Image.Resampling.BICUBIC))
def tile(i,h):
 fabric=i in (3,7,8,9,15)
 steel=i in (0,1,2,5,6,14)
 a=noise(6); b=noise(26); c=noise(100); grain=noise(n)
 weave=np.sin(1.62*(x+.25*y))*np.cos(2.4*(y-.25*x))
 v=3*a+4*b+2*c+3*grain
 if fabric:v+=weave*12+4*np.sin(x*.21+y*.16+a)
 if i in (12,13):v=v*.18+np.sin(y*.05)*4
 rgb=np.array(list(bytes.fromhex(h)))+v[:,:,None]
 height=(v*.005).astype('f')
 if steel or fabric or i in (10,11):
  # Scattered clusters of oxidized chips, split fibres and fine scoring.
  mask=Image.new('L',(n,n));d=ImageDraw.Draw(mask)
  for _ in range(72 if steel else 24):
   u,w=rand(n),rand(n)
   for j in range(rand(4,28)):
    px=int(random.gauss(u,5));py=int(random.gauss(w,4))
    d.line((px,py,px+rand(1,6),py+rand(-2,3)),rand(100,256),rand(1,4))
  for _ in range(42 if steel else 13):
   u,w=rand(n),rand(n); dx,dy=rand(-22,23),rand(-22,23)
   d.line([(u,w),(u+dx*.5+1,w+dy*.5),(u+dx,w+dy)],rand(120,255),rand(1,3))
  rust=np.asarray(mask.filter(ImageFilter.GaussianBlur(6)))/255
  holes=np.asarray(mask)/255
  rgb=rgb*(1-.72*rust[:,:,None])+np.array([55,15,1])*rust[:,:,None]
  rgb+=np.maximum(0,np.roll(holes,1,0)-holes)[:,:,None]*58
  rgb=rgb*(1-holes[:,:,None])+np.array([72,42,24] if steel else [32,23,16])*holes[:,:,None]
  height-=holes*.55
 if i in (3,7,15):
  # Slashed outer layer reveals a faded ochre backing. Loose white thread across splits.
  im=Image.fromarray(rgb.clip(0,255).astype('uint8'));d=ImageDraw.Draw(im)
  for u,w in [(112,120),(193,343),(392,261),(276,201),(327,436),(64,407)]:
   t=rand(31,75)
   d.polygon([(u,w),(u+t*.32,w+12),(u+t*.42,w+9),(u+t*.9,w+38),(u+t*.51,w+16),(u+t*.38,w+20)],(24,19,14))
   d.line((u+4,w+4,u+.45*t,w+21,u+t*.83,w+32),(139,108,74),3)
   for j in range(7):
    q=rand(3,9)*.1;xx=u+t*q;yy=w+q*39
    d.line((xx-2,yy+4,xx+3,yy-4),(152,135,105),1)
  rgb=np.array(im)
 if raider and steel:
  oxide=np.clip((a*.61+b*.34+c*.32-.24)*1.6,0,1)
  rgb=rgb*(1-.57*oxide[:,:,None])+np.array([61,23,8])*oxide[:,:,None]
  height-=oxide*.21
  if i==1:
   bands=((x+y*.7+2*b)%125<54)&(b+.32*c<1.07)
   rgb[bands]=rgb[bands]*.21+13
 return rgb,height
atlas=np.empty((2048,2048,3),'f');height=np.empty((2048,2048),'f')
for i,h in enumerate(colors):
 u=(i%4)*n;v=(i//4)*n
 atlas[v:v+n,u:u+n],height[v:v+n,u:u+n]=tile(i,h)
dy,dx=np.gradient(height)
normal=np.stack([-dx,-dy,np.ones_like(dx)],axis=2)
prefix='Dorulak_Raider_' if raider else 'Dorulak_Recovered_'
save(prefix+'D',atlas)
save(prefix+'N',128+normal*127/np.linalg.norm(normal,axis=2,keepdims=True))
