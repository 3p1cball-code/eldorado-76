"""Overlay a front or rear photo on our orthographic view (views.py), scaled on the width of the car.
python3 -I front_overlay.py VIEWDIR front|heck PHOTO OUT u_left u_right v_ref z_ref z_width [mirror]
u_left/u_right: outer car edge in the photo at the height z_width (metres, wheel frame).
v_ref/z_ref: one photo row and its model height (a feature on the end face, e.g. bumper top).
Perspective: the end face is nearest to the camera, so features further back (windscreen, mirrors,
tyres) appear smaller in the photo. Compare only the end face.
"""
import json,sys
from PIL import Image,ImageChops,ImageDraw,ImageFilter,ImageOps
vd,view,photo,out=sys.argv[1:5];ul,ur,vref,zref,zw=map(float,sys.argv[5:10]);mirror=len(sys.argv)>10
m=json.load(open(vd+'/views_ours.json'))['views'][view]
W,H,S,AC,BC=m['W'],m['H'],m['S'],m['AC'],m['BC']
al=Image.open(vd+'/%s_ours.png'%view).getchannel('A');ap=al.load()
row=int(round(H/2-(zw-BC)/S));cols=[c for c in range(W) if ap[c,row]>128]
xl,xr=AC+(cols[0]-W/2)*S,AC+(cols[-1]-W/2)*S          # model 'right' axis at the outer edges
k=(ur-ul)/(xr-xl)                                     # photo px per metre
ph=Image.open(photo).convert('L')
def c2p(X,Y):
    a=AC+(X-W/2)*S;b=BC+(H/2-Y)*S
    return ul+(a-xl)*k,vref-(b-zref)*k
u0,v0=c2p(0,0);u1,v1=c2p(1,0);u2,v2=c2p(0,1)
bg=ImageOps.autocontrast(ph.transform((W,H),Image.AFFINE,(u1-u0,u2-u0,u0,v1-v0,v2-v0,v0),resample=Image.BICUBIC,fillcolor=255))
im=Image.open(vd+'/%s_ours_shade.png'%view).convert('RGBA');a2=im.getchannel('A')
g=Image.new('L',im.size,255);g.paste(im.convert('L'),mask=a2)
ed=ImageChops.lighter(g.filter(ImageFilter.FIND_EDGES).point(lambda v:255 if v>60 else 0),a2.filter(ImageFilter.FIND_EDGES).point(lambda v:255 if v>40 else 0))
can=Image.merge('RGB',(bg,bg,bg));can.paste(Image.new('RGB',(W,H),(255,0,0)),mask=ed)
d=ImageDraw.Draw(can)
for z in range(0,1500,50):
    y=H/2-(z/1000-BC)/S;d.line((0,y,25 if z%100 else 45,y),fill=(0,150,0),width=2)
    if z%100==0:d.text((48,y-6),str(z),fill=(0,150,0))
for x in range(-1000,1001,50):
    X=W/2+(x/1000-AC)/S;d.line((X,H-(25 if x%100 else 45),X,H),fill=(0,0,220),width=2)
    if x%200==0:d.text((X+3,H-40),str(x),fill=(0,0,220))
d.text((60,10),'Rot: unser Modell. Grau: %s, Breite an den Enden bei z=%d, Hoehe an z=%d.'%(photo.split('/')[-1],zw*1000,zref*1000),fill='black')
can.save(out);print('model width at z',zw,round((xr-xl)*1000),'mm, px/m',round(k,1))
