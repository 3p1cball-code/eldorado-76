"""Before/after strip of the side fit: python3 -I side_compare.py BEFORE.png AFTER.png OUT.png
Both inputs are photo_overlay renders (3400 x 1000, 2 mm per pixel, wheel frame)."""
import sys
from PIL import Image,ImageDraw
a,b,out=sys.argv[1:4]
W,H,S,AC,BC=3400,1000,.002,-.1,.75
def X(y):return int(W/2+(y-AC)/S)
def Y(z):return int(H/2-(z-BC)/S)
box=(X(-2.95),Y(1.45),X(2.95),Y(-.02))
ims=[Image.open(p).convert('RGB').crop(box) for p in (a,b)]
w,h=ims[0].size
res=Image.new('RGB',(w,2*h+60),'white');d=ImageDraw.Draw(res)
for i,(im,t) in enumerate(zip(ims,('Vorher: unser Modell (rot) auf Foto 30','Nachher: nach dem Abgleich (rot) auf Foto 30'))):
    res.paste(im,(0,30+i*(h+30)));d.text((10,8+i*(h+30)),t,fill='black')
res=res.resize((2400,int(res.height*2400/res.width)),Image.LANCZOS)
res.save(out)
