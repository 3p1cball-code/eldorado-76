"""Factory-consistent registration of blueprint 01 (side) onto our metric side view.
Horizontal: bumper to bumper = 5692 mm. Vertical: ground row 151.5, roof 1374 mm.
python3 -I soll_overlay.py VIEWDIR OUT.png PROFILE.json
"""
import json,sys
from PIL import Image,ImageChops,ImageDraw,ImageFilter,ImageOps
vd,out,profout=sys.argv[1],sys.argv[2],sys.argv[3]
BP='/home/ariedel/work/1976-cadillac-eldorado/bilder/blueprints/01_blueprint_1976_coupe_side_front_getoutlines.gif'
bp=Image.open(BP).convert('L')
X_FRONT,X_REAR,GROUND,ROOF=597.5,8.5,151.5,11.0
SX=5692/(X_FRONT-X_REAR)       # mm per px, horizontal
SZ=1374/(GROUND-ROOF)          # mm per px, vertical
m=json.load(open(vd+'/views_ours.json'))['views']['links']
W,H,S,AC,BC=m['W'],m['H'],m['S'],m['AC'],m['BC']
def model_to_canvas(y,z):return (W/2+(y-AC)/S,H/2-(z-BC)/S)
def bp_to_model(u,v):return (-2.846+(X_FRONT-u)*SX/1000,(GROUND-v)*SZ/1000)
# canvas -> bp: inverse affine (with mirror)
# y = -2.846 + (X_FRONT-u)*SX/1000 -> u = X_FRONT - (y+2.846)*1000/SX ; y = AC + (px-W/2)*S
a=-S*1000/SX; c=X_FRONT-(AC+2.846-W/2*S)*1000/SX
e=S*1000/SZ;  f=GROUND-(BC+H/2*S)*1000/SZ
bpw=bp.crop((0,0,600,155)).transform((W,H),Image.AFFINE,(a,0,c,0,e,f),resample=Image.BICUBIC,fillcolor=255)
def lines(path):
    im=Image.open(path).convert('RGBA');al=im.getchannel('A')
    g=Image.new('L',im.size,255);g.paste(im.convert('L'),mask=al)
    ed=g.filter(ImageFilter.FIND_EDGES).point(lambda v:255 if v>60 else 0)
    s=al.filter(ImageFilter.FIND_EDGES).point(lambda v:255 if v>40 else 0)
    return ImageChops.lighter(ed,s).filter(ImageFilter.MaxFilter(3)),al
ours,al=lines(vd+'/links_ours_shade.png')
bg=bpw.point(lambda v:140+int(v*115/255))
canvas=Image.merge('RGB',(bg,bg,bg))
canvas.paste(Image.new('RGB',(W,H),(20,90,235)),mask=ours)
d=ImageDraw.Draw(canvas)
for z in range(0,1500,100):
    _,yy=model_to_canvas(0,z/1000);d.line((0,yy,30,yy),fill=(200,0,0));d.text((34,yy-6),str(z),fill=(200,0,0))
for yv in range(-28,29,2):
    xx,_=model_to_canvas(yv/10,0);d.line((xx,H-20,xx,H),fill=(200,0,0))
d.text((40,10),'Blau: unser Modell. Grau: Blueprint 01, auf Werksmaße entzerrt (Länge 5692, Höhe 1374, Boden). Raster 100 mm',fill='black')
canvas.save(out)
# Numeric profiles: silhouette top and bottom per 20 mm station, ours vs blueprint
ap=al.load();bpp=bpw.load()
prof=[]
for k in range(-284,285,2):
    y=k/100;cx=int(model_to_canvas(y,0)[0])
    if not 0<=cx<W:continue
    oc=[r for r in range(H) if ap[cx,r]>128];bc=[r for r in range(H) if bpp[cx,r]<200]
    def z(r):return round((BC+(H/2-r)*S)*1000)
    prof.append(dict(y=round(y*1000),ours_top=z(oc[0]) if oc else None,bp_top=z(bc[0]) if bc else None,ours_bottom=z(oc[-1]) if oc else None,bp_bottom=z(bc[-1]) if bc else None))
json.dump(prof,open(profout,'w'))
for p in prof[::10]:print(p)
