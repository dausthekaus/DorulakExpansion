"""DHN station prototype. BC1 atlas with worn steel, dressed stone and sealed observation panes."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import io,struct,random
root=Path(__file__).resolve().parent
colors=['39403e','222925','798279','ca873b','82422c','536965','c4b699','936345',
        '314a4b','d19a51','464844','454742','998775','a89378','817362','263131']
a=Image.new('RGB',(2048,2048))
rng=np.random.default_rng(327); random.seed(37)
def noise(x,y=None):
    return np.asarray(Image.fromarray(rng.normal(size=(y or x,x)).astype('float32')).resize((512,512), Image.Resampling.BICUBIC))
Y,X=np.mgrid[:512,:512]
edge=np.minimum.reduce([Y,X,511-X,511-Y])
for i,c in enumerate(colors):
    im=Image.new('RGB',(512,512),'#'+c)
    d=ImageDraw.Draw(im)
    if i==15:
        d.rectangle((20,18,492,494),outline='#bb8e55',width=10)
        d.text((256,233),'DHN',font=ImageFont.truetype('/usr/share/fonts/adobe-source-code-pro-fonts/SourceCodePro-Black.otf',237),fill='#e4d8b9',anchor='mm',stroke_width=3)
        d.line((55,419,456,419),'#d68735',26)
    if i==9:
        for x in range(-256,700,136):d.polygon([(x,0),(x+62,0),(x-122,512),(x-184,512)],'#252c2a')
    if i==10:
        for y in range(0,520,30):
            for x in range((y//30%2)*16,520,32):
                d.line((x-5,y-9,x+4,y+8),'#212728',9);d.line((x-6,y-11,x+3,y+6),'#858273',5)
    if i==11:
        for y in range(14,510,41):
            d.rectangle((12,y,500,y+29),'#1d2221')
            d.line((12,y+30,500,y+30),'#888877',5)
    stone=i in [12,13,14]
    if i==8:
        shade=29*(1-Y/256)+noise(4)*4+noise(512)*3-14*(edge<18)+17*((X+Y*.6)%370<55)
    else:
        for j in range(180):
            x,y=random.randrange(512),random.randrange(512)
            if j<90: y=random.choice([10,498])+random.randrange(-9,10)
            d.line((x,y,x+random.randrange(3,28),y+random.randrange(-12,13)),random.choice(['#80604a','#b9ab94','#292827']),random.randrange(1,4))
        shade=noise(512)*10+noise(114)*6+noise(36)*5+noise(7)*6
        if stone: shade+=noise(22)*11+noise(65)*9-28*np.maximum(0,1-edge/34)
        else: shade+=noise(98,5)*5+noise(36,9)*4+np.maximum(0,15-edge)*2
    patina=0.0 if stone or i==8 else np.clip((noise(8)+noise(60)*.39+noise(512)*.25+1.5*np.exp(-edge/38)-1.45)*.7,0,.79)[:,:,None]
    a.paste(Image.fromarray(np.clip((np.array(im)+shade[:,:,None])*(1-patina)+patina*np.array([132,69,39]),0,255).astype('uint8')),((i%4)*512,(i//4)*512))
a.save(root/'Maps/DHN_Post.png')
def bc1(im):
    buf=io.BytesIO(); im.save(buf,format='DDS',pixel_format='DXT1')
    return buf.getvalue()
data=bytearray(bc1(a))
assert data[84:88]==b'DXT1'
for level in range(1,12):
    side=2048>>level
    data.extend(bc1(a.resize((side,side),Image.Resampling.LANCZOS))[128:])
struct.pack_into('<I',data,8,struct.unpack_from('<I',data,8)[0]|0x20000)
struct.pack_into('<I',data,28,12)
struct.pack_into('<I',data,108,0x401008)
(root/'Assets/DHN_Post.dds').write_bytes(data)
