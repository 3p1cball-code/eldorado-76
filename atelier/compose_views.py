"""Overlay our model (blue), Alex' Max file (red) and the references in true metres.
python3 compose_views.py VIEWDIR OUTDIR
"""
import json,sys,math
from pathlib import Path
from PIL import Image,ImageChops,ImageDraw,ImageFilter,ImageOps
vd,out=Path(sys.argv[1]),Path(sys.argv[2]);out.mkdir(exist_ok=True)
REF='/mnt/main/Shares/3D/projekte/cadillac eldorado 1976 II/Referenz/Eldorado/ref.jpg'
BP='/home/ariedel/work/1976-cadillac-eldorado/bilder/blueprints/01_blueprint_1976_coupe_side_front_getoutlines.gif'
meta=json.loads((vd/'views_ours.json').read_text())['views']
ref=Image.open(REF).convert('L')
bp=Image.open(BP).convert('L')
PANELS={'front':(780,60,1980,888),'heck':(2120,60,3320,888),'links':(460,900,3900,1800),'rechts':(460,1840,3900,2760),'unten':(500,3100,3860,4340),'top':(500,4600,3880,5840)}
def lines(path):
    im=Image.open(path).convert('RGBA');a=im.getchannel('A')
    g=Image.new('L',im.size,255);g.paste(im.convert('L'),mask=a)
    e=g.filter(ImageFilter.FIND_EDGES).point(lambda v:255 if v>60 else 0)
    s=a.filter(ImageFilter.FIND_EDGES).point(lambda v:255 if v>40 else 0)
    return ImageChops.lighter(e,s).filter(ImageFilter.MaxFilter(3)),a
def bbox(mask):return mask.point(lambda v:255 if v>128 else 0).getbbox()
def to_px(m,a,b):return (m['W']/2+(a-m['AC'])/m['S'],m['H']/2-(b-m['BC'])/m['S'])
def warp(src,m,pts_src,pts_dst,iso=True):
    """Similarity transform from two point pairs; returns src resampled into the view canvas."""
    (u1,v1),(u2,v2)=pts_src;(x1,y1),(x2,y2)=pts_dst
    zs=complex(u2-u1,v2-v1);zd=complex(x2-x1,y2-y1);k=zs/zd  # canvas -> source
    # source = k*(canvas - p1) + q1
    a,b=k.real,k.imag
    coeffs=(a,-b,u1-(a*x1-b*y1),b,a,v1-(b*x1+a*y1))
    return src.transform((m['W'],m['H']),Image.AFFINE,coeffs,resample=Image.BICUBIC,fillcolor=255)
def photo_mask(c):
    return c.point(lambda v:255 if v<170 else 0)
def compose(view,background=None,label=''):
    m=meta[view]
    ours,ao=lines(vd/f'{view}_ours_shade.png');maxi,am=lines(vd/f'{view}_max_shade.png')
    W,H=m['W'],m['H']
    canvas=Image.new('RGB',(W,H),'white')
    if background is not None:
        bg=ImageOps.autocontrast(background).point(lambda v:150+int(v*105/255))
        canvas=Image.merge('RGB',(bg,bg,bg))
    d=ImageDraw.Draw(canvas)
    # Ground and wheel centre references
    gx,gy=to_px(m,0,0) if view in ('links','rechts','front','heck') else (None,None)
    if gy is not None:d.line((0,gy,W,gy),fill=(120,120,120),width=1)
    red=Image.new('RGB',(W,H),(220,30,30));blue=Image.new('RGB',(W,H),(20,90,235))
    canvas.paste(red,mask=maxi);canvas.paste(blue,mask=ours)
    both=ImageChops.multiply(maxi,ours);canvas.paste(Image.new('RGB',(W,H),(60,0,110)),mask=both)
    d=ImageDraw.Draw(canvas)
    d.rectangle((0,0,W,44),fill='white')
    d.text((12,12),f'{view}: blau = unser Modell, rot = Max-Datei (eldorado_47), violett = deckungsgleich. {label}   Raster 100 mm',fill='black')
    for k in range(-40,41):
        if view in ('links','rechts','top','unten'):
            x,_=to_px(m,k*.1,0)
            if 0<=x<W:d.line((x,44,x,52 if k%10 else 64),fill=(90,90,90))
    canvas.save(out/f'overlay_{view}.png')
    return ao,am
# Side: blueprint 01 (coupe, drawn facing right) registered on the wheel centres, ground at 151.5 px.
def bp_side(view):
    m=meta[view];s=3.208/323.0
    # model points: front wheel centre and rear wheel centre at the drawing's own centre height
    zf=(151.5-114.5)*s;zr=(151.5-116.0)*s
    pf=to_px(m,-1.711 if view=='links' else 1.711,zf);pr=to_px(m,1.497 if view=='links' else -1.497,zr)
    src=bp.crop((0,0,600,155))
    if view=='links':src=ImageOps.mirror(src);sf,sr=(600-479,114.5),(600-156,116.0)
    else:sf,sr=(479,114.5),(156,116.0)
    return warp(src,m,(sf,sr),(pf,pr))
def ref_side(view):
    m=meta[view];x0,y0,x1,y1=PANELS[view]
    src=ref.crop(PANELS[view])
    if view=='links':sf,sr=(1122-x0,1568-y0),(3081-x0,1579-y0);pf,pr=to_px(m,-1.711,.365),to_px(m,1.497,.365)
    else:
        # right side: find wheels by symmetry of the panel layout (mirror of the left panel)
        sf,sr=RIGHT_WHEELS;pf,pr=to_px(m,1.711,.365),to_px(m,-1.497,.365)
    return warp(src,m,(sf,sr),(pf,pr))
def ref_box(view,ao):
    """Isotropic fit of the photo silhouette to our silhouette: width from bbox, anchored at bottom centre."""
    m=meta[view];src=ref.crop(PANELS[view])
    pb=bbox(photo_mask(src));ob=bbox(ao)
    if view in ('front','heck'):
        su=(pb[0],pb[3]);sv=(pb[2],pb[3]);du=(ob[0],ob[3]);dv=(ob[2],ob[3])
    else:
        su=(pb[0],(pb[1]+pb[3])/2);sv=(pb[2],(pb[1]+pb[3])/2);du=(ob[0],(ob[1]+ob[3])/2);dv=(ob[2],(ob[1]+ob[3])/2)
    if view in ('top','unten'):src=ImageOps.mirror(src)
    if view in ('top','unten'):
        pb=bbox(photo_mask(src));su=(pb[0],(pb[1]+pb[3])/2);sv=(pb[2],(pb[1]+pb[3])/2)
    return warp(src,m,(su,sv),(du,dv))
RIGHT_WHEELS=None
if __name__=='__main__':
    if len(sys.argv)>3:RIGHT_WHEELS=json.loads(sys.argv[3])
    ao,am=compose('links',bp_side('links'),'Hintergrund: Blueprint 01 (Coupé), an Radmitten und Boden ausgerichtet')
    Path(out/'overlay_links.png').rename(out/'overlay_links_blueprint.png')
    compose('links',ref_side('links'),'Hintergrund: ref.jpg (Standmodell), an Radmitten ausgerichtet')
    Path(out/'overlay_links.png').rename(out/'overlay_links_ref.png')
    for v in ('front','heck','top','unten'):
        a,_=lines(vd/f'{v}_ours_shade.png')
        compose(v,ref_box(v,a),'Hintergrund: ref.jpg, auf unsere Breite/Länge skaliert')
    if RIGHT_WHEELS:
        compose('rechts',ref_side('rechts'),'Hintergrund: ref.jpg (Standmodell), an Radmitten ausgerichtet')
    else:
        compose('rechts',None,'')
    print('ok')
