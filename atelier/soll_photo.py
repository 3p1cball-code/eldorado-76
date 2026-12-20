"""Side features of a near-orthographic photo, in the model's wheel frame (metres).

The photo is registered on both wheel centres (front y=-1.711, rear y=1.497, z=.365) with the
factory wheelbase. That frame does not depend on tyre deflection. Run:
    uv run --with numpy --with pillow python -I soll_photo.py PHOTO OUT.json uf vf ur vr
Writes arch lips (radius per angle around each wheel centre), moulding, rocker chrome,
belt and deck silhouette. Readings from the image itself, no model data involved.
"""
import json,math,sys
import numpy as np
from PIL import Image,ImageOps
photo,out=sys.argv[1:3];uf,vf,ur,vr=map(float,sys.argv[3:7])
WF,WR=(-1.711,.365),(1.497,.365)
k=(ur-uf)/(WR[0]-WF[0])                       # px per metre
im=Image.open(photo).convert('L')
raw=np.asarray(im,dtype=float)
eq=np.asarray(ImageOps.equalize(im),dtype=float)
def uv(y,z):return uf+(y-WF[0])*k,vf-(z-WF[1])*k
def sample(a,y,z):
    u,v=uv(y,z);i,j=int(round(v)),int(round(u))
    if 0<=i<a.shape[0] and 0<=j<a.shape[1]:return a[i,j]
    return np.nan
res={'photo':photo.split('/')[-1],'px_per_m':k,'frame':'wheel centres at z=.365, factory wheelbase'}
# Arch lips: walk outwards from the wheel centre; the chrome lip is the first bright run after the dark tyre/arch.
for tag,(yc,zc) in (('arch_F',WF),('arch_R',WR)):
    pts=[]
    for deg in range(-96,97,4):
        t=math.radians(deg);dy,dz=math.sin(t),math.cos(t)
        rs=np.arange(.345,.66,.002)
        prof=np.array([sample(raw,yc+r*dy,zc+r*dz) for r in rs])
        dark=np.where(prof<60)[0]
        if not len(dark):continue
        start=dark[0]
        hit=[i for i in range(start,len(rs)) if prof[i]>150]
        if not hit:continue
        i=hit[0];j=i
        while j+1<len(rs) and prof[j+1]>150:j+=1
        w=prof[i:j+1]-150;r=float((rs[i:j+1]*w).sum()/w.sum())
        pts.append([deg,round(r,4),round(yc+r*dy,4),round(zc+r*dz,4)])
    res[tag]=pts
# Moulding: brightest row between z .62 and .76 for each station that lies on a moulding.
def bright_line(y,z0,z1,thr=170):
    zs=np.arange(z0,z1,.002);prof=np.array([sample(raw,y,z) for z in zs])
    if np.nanmax(prof)<thr:return None
    w=np.clip(prof-thr,0,None)
    return float((zs*w).sum()/w.sum())
res['moulding']=[[round(y,3),round(z,4)] for y in np.arange(-1.38,1.08,.02)
                 for z in [bright_line(y,.62,.76)] if z is not None]
# Rocker: the ribbed chrome strip, top and bottom of the bright band.
def band(y,z0,z1,thr=140):
    zs=np.arange(z0,z1,.002);prof=np.array([sample(raw,y,z) for z in zs]);b=zs[prof>thr]
    return (float(b.min()),float(b.max())) if len(b) else None
res['rocker_chrome']=[[round(float(y),3),round(b[0],4),round(b[1],4)] for y in np.arange(-1.25,1.0,.02)
                      for b in [band(y,.295,.40)] if b is not None]
res['sill_reflection']=[[round(float(y),3),round(z,4)] for y in np.arange(-1.25,1.0,.02)
                        for z in [bright_line(y,.245,.29,150)] if z is not None]
# Deck and rear quarter silhouette: first dark pixel from above on the raw photo.
deck=[]
for y in np.arange(1.66,2.66,.02):
    zs=np.arange(1.25,.6,-.002);prof=np.array([sample(raw,y,z) for z in zs])
    idx=np.where(prof<110)[0]
    if len(idx):deck.append([round(float(y),3),round(float(zs[idx[0]]),4)])
res['deck_top']=deck
json.dump(res,open(out,'w'),indent=1)
for key in ('arch_F','arch_R'):print(key,[(p[0],round(p[3]*1000)) for p in res[key][::3]])
print('moulding',[(round(y*1000),round(z*1000)) for y,z in res['moulding'][::8]])
print('rocker',[(round(y*1000),round(a*1000),round(b*1000)) for y,a,b in res['rocker_chrome'][::8]])
print('sill',[(round(y*1000),round(z*1000)) for y,z in res['sill_reflection'][::8]])
print('deck',[(round(y*1000),round(z*1000)) for y,z in res['deck_top'][::5]])
