"""Check the exported meshes in the driver camera's rest pose (metres)."""
import json
import numpy as np
from skin import Skin,dae,load
from meshwork import meshes

parts=json.loads(dae.with_suffix('.jbeam').read_text())
j=parts['eld76_cadillac']
m=load()
eye=np.array(j['camerasInternal'][1][1:4])
mount=next(row[-1] for row in j['props'][1:] if row[1]=='eld76_steeringwheel')
pivot=np.array([mount['baseTranslationGlobal'][k] for k in 'xyz'])
a=np.radians(mount['baseRotationGlobal']['x'])
basis=np.array([[1,0,0],[0,np.cos(a),-np.sin(a)],[0,np.sin(a),np.cos(a)]])
wheel=m['steeringwheel']
outer=wheel[np.hypot(wheel[:,:,0],wheel[:,:,1]).max(1)>.15]
grip=Skin({'outer':outer},['outer'])
r=[]
for a in np.radians(np.arange(360)):
    d=np.array([np.cos(a),np.sin(a),0])
    r.append(grip.cast(.18*d+[0,0,-.001],-d,.02)@d)
print('Grip radius %.3f..%.3f mm, radial runout %.3f mm'%(1000*min(r),1000*max(r),1000*np.ptp(r)))
assert np.ptp(r)<.00025

for name in ('steeringwheel','steering_trim'):
    m[name]=m[name]@basis+pivot
obstacles=Skin(m,['steeringwheel','steering_trim','column','column_case','shift_lever','dashboard','instrument_bezel'])
dial=Skin(m,['gauges'])
n=0
for x in np.linspace(.305,.499,25):
    for z in np.linspace(.982,1.003,5):
        p=dial.cast((x,0,z),(0,-1,0))
        assert p is not None
        assert obstacles.cast(eye,p-eye,np.linalg.norm(p-eye)) is None,p
        n+=1
print('Driver: %d clear sightlines through the straight wheel'%n)
pad=Skin(m,['dashboard'])
gap=[]
for name in ('gauges','instrument_bezel'):
    for x,y,z in np.unique(m[name].reshape(-1,3),axis=0):
        if z<1.04:continue
        hit=pad.top(x,y,1.15,.12)
        assert hit is not None and hit[2]>z,(x,y,z,hit)
        gap.append(hit[2]-z)
print('Minimum cover over the upper corners %.2f mm'%(1000*min(gap)))

_,v,t,mat=next(meshes(dae,{'mirror_center'}))
glass=v[t[mat=='mirror_F']]
assert len(glass)==80 and set(mat)=={'mirror_F','black'}
normal=np.cross(glass[:,1]-glass[:,0],glass[:,2]-glass[:,0])
normal/=np.linalg.norm(normal,axis=1)[:,None]
n=normal.mean(0)
assert np.linalg.norm(n)>.99999
o=glass.mean((0,1))
d=o-eye
ray=d-2*n*(n@d)
hit=Skin(m,['backlight']).cast(o,ray)
assert hit is not None and abs(hit[0])<.025
roof=[k for k in m if k.startswith('convertible_top')]
assert Skin(m,roof+['seat_FL','seat_R']).cast(o,ray,np.linalg.norm(hit-o)) is None
print('Mirror: centre ray crosses backlight at x=%.1f mm, z=%.1f mm'%(hit[0]*1000,hit[2]*1000))

for end,names in [('F',['bumper_F','grille','plate_F','plate_surround']),
                  ('R',['bumper_R','rear_panel','trunklid','fuel_door','plate_surround_rear'])]:
    plate=parts['eld76_licenseplate_'+end]['flexbodies'][-1][-1]['pos']
    behind=Skin(m,names)
    sign=np.sign(plate['y'])
    gaps=[]
    for x in np.linspace(-.15253,.15253,21):
        for z in np.linspace(-.076,.076,17):
            p=behind.end(x,plate['z']+z,sign)
            gaps.append(sign*(plate['y']-p[1]))
    print('Plate %s: %.2f..%.2f mm to backing'%(end,min(gaps)*1000,max(gaps)*1000))
    assert min(gaps)>.001 and max(gaps)<.005

# ------------------------------------------------------------ round 13
import re
import meshwork as mw
from PIL import Image
from scipy import ndimage
# Dial square to the car: both ends of each printed edge at the same height
# and the same depth.
_,v,t,mat=next(meshes(dae,{'gauges'}))
plate=v[t[mat=='r13gauges']].reshape(-1,3)
for f in (mw.SPLIT,18.):
    ends=[p for p in plate if abs(mw.to_dial(p)[1]-f)<.01 and abs(mw.to_dial(p)[2])<.01]
    ends=np.unique(np.array(ends).round(7),axis=0)
    assert len(ends)==2 and np.ptp(ends[:,2])<2e-5 and np.ptp(ends[:,1])<2e-5,ends
print('Dial: printed edges level and square to the car (dz, dy < 0.02 mm)')
# The pivot and the angles in meshwork.py against the printed ticks.
o,old,new,uv=mw.dial_frame()
inv=np.linalg.inv(uv[:2].T)
def local(px,row):return inv@(np.array([(px+.5)/2048,1-(row+.5)/2048])-uv[2])
atlas=np.asarray(Image.open(dae.with_name('eld76_atlas.color.png')).convert('RGB')).astype(float)[:400]
bright=(atlas.mean(2)>150)&(abs(atlas[:,:,0]-atlas[:,:,2])<40)
bright[:239]=False;bright[295:]=False
lab,count=ndimage.label(bright)
ticks=[]
for i in range(1,count+1):
    ys,xs=np.nonzero(lab==i)
    if len(xs)<40 or np.ptp(ys)<38:continue
    p=np.array([local(x,y) for x,y in zip(xs,ys)])
    c=p.mean(0);d=np.linalg.svd(p-c)[2][0]
    ticks.append((c,d if d[1]>0 else -d,xs.mean()))
assert len(ticks)==9
A=np.array([[d[1],-d[0]] for c,d,_ in ticks]);b=np.array([a@c for a,(c,_,_) in zip(A,ticks)])
pivot=np.linalg.lstsq(A,b,rcond=None)[0]
assert np.linalg.norm(pivot-mw.PIVOT)<.05 and abs(A@pivot-b).max()<.2,pivot
for (mph,deg),(c,_,_) in zip(mw.SPEEDO,sorted(ticks,key=lambda t:-t[2])[::-1]):
    a=np.degrees(np.arctan2(-(c[0]-pivot[0]),c[1]-pivot[1]))
    assert abs(a-deg)<.05,(mph,a,deg)
print('Needle pivot X=%.2f F=%.2f mm, all nine major ticks within 0.05 deg'%tuple(pivot))
lua=open('eld76Motion.lua').read()
table=[tuple(map(float,m)) for m in re.findall(r'\{(\d+),(-?[\d.]+)\}',lua.split('local speedo')[1].split('local needle')[0])]
assert table==[tuple(map(float,s)) for s in mw.SPEEDO],table
prop=next(p for p in j['props'][1:] if p[0]=='eld76_speedo')
pv,pitch=mw.needle_pivot()
assert prop[1]=='eld76_r13needle' and prop[6]=={'x':0,'y':0,'z':-1}
assert np.allclose([prop[-1]['baseTranslationGlobal'][k] for k in 'xyz'],pv,atol=1e-6)
# Visible part of the needle between the bezel lip and the printed ticks.
r1,r2,_=mw.NEEDLE
for mph,deg in mw.SPEEDO:
    c=np.cos(np.radians(deg))
    lo=max(mw.PIVOT[1]+r1*c,-mw.WINDOW);hi=min(mw.PIVOT[1]+r2*c,mw.SPLIT)
    assert mw.PIVOT[1]+r1*c<-mw.WINDOW and mw.PIVOT[1]+r2*c>mw.SPLIT,(mph,deg)
    assert (hi-lo)/c>7.6,(mph,(hi-lo)/c)   # the band is 7.66 mm high
print('Needle: visible over the full band at 0..85 mph, lower end behind the lip')
dial=np.asarray(Image.open(dae.with_name('eld76_r13dial.color.png')).convert('RGB')).astype(float)[262:388,292:572]
assert not ((dial[...,0]-(dial[...,1]+dial[...,2])/2>25)&(dial[...,0]>60)).any()
print('Dial texture: printed needle removed')
# Column jacket centred in the sleeve where it enters it.
axis,across,side=mw.column_frame()
def centre(name,s0,s1,rmax):
    _,v,t,_=next(meshes(dae,{name}))
    q=np.unique(v[t].reshape(-1,3),axis=0)-mw.COLUMN_PIVOT
    s=q@axis;u=q@across;w=q@side;r=np.hypot(u,w)
    sel=(s>s0)&(s<s1)&(r<rmax)
    A=np.c_[u[sel],w[sel],np.ones(sel.sum())]
    k=np.linalg.lstsq(A,u[sel]**2+w[sel]**2,rcond=None)[0]
    return np.array([k[0]/2,k[1]/2])*1000,np.sqrt(k[2]+(k[0]/2)**2+(k[1]/2)**2)*1000
jacket,rj=centre('column_case',-.239,-.220,.045)
bore=[centre('column',-.2955,-.2225,.06)]
gap=np.linalg.norm(jacket-bore[0][0])
assert gap<.8,(jacket,bore)
print('Column: jacket centre %.1f/%.1f mm, sleeve %.1f/%.1f mm, offset %.2f mm (was 6.8)'%(*jacket,*bore[0][0],gap))
# Parade boot: the underside of its outer rim tucks under the belt
# moulding beside the rear seat, as in the source model. Round 12 had it
# 14 to 35 mm above the moulding at the same point.
boot=Skin(m,['top_well_cover'])
belt=Skin(m,['body'])
worst=-1
for y in np.arange(1.00,1.51,.05):
    for s in (1,-1):
        x=next(x for x in np.arange(.95,0,-.002) if boot.cast([s*x,y,.5],[0,0,1],1.) is not None)
        b=boot.cast([s*x,y,.5],[0,0,1],1.)
        t=belt.cast([s*x,y,1.3],[0,0,-1],1.)
        worst=max(worst,b[2]-t[2])
assert worst<.0005,worst
print('Parade boot: rim underside %.1f mm or more below the belt moulding at its edge'%(-worst*1000))
# Top well closed: from above, nothing of the trunk shows through the well.
mapping=json.loads((dae.parents[3]/'mapping.json').read_text())['flexbodies']
roofs={k for k,g in mapping.items() if any(x.startswith('roof') for x in g)}|{'top_well_cover','top_well_piping'}
static=Skin(m,[k for k in m if k in mapping and k not in roofs and not k.startswith(('tire','wheel'))])
low=min(static.cast([x,y,1.25],[0,0,-1],1.)[2] for x in np.arange(-.80,.81,.05) for y in np.arange(1.35,1.76,.03))
assert low>.865,low
print('Top well: lowest surface seen from above at z=%.3f m (trunk floor 0.53 to 0.61 m)'%low)
# Front suspension kinematics from the JBeam nodes (round 13).
from scipy.optimize import least_squares
X={r[0]:np.array(r[1:4],float) for r in j['nodes'][1:] if isinstance(r,list)}
def frame3(a,b,c):
    e1=(b-a)/np.linalg.norm(b-a);e2=c-a;e2-=e1*(e1@e2);e2/=np.linalg.norm(e2);return np.array([e1,e2,np.cross(e1,e2)])
for side in 'LR':
    lb,ub,to=X['lower'+side],X['upper'+side],X['arm'+side]
    pins=[X[k+side] for k in ('lowerfore','loweraft','upperfore','upperaft','rack')]
    d=lambda a,b:np.linalg.norm(a-b)
    L=[d(lb,pins[0]),d(lb,pins[1]),d(ub,pins[2]),d(ub,pins[3]),d(lb,ub),d(to,lb),d(to,ub),d(to,pins[4])]
    F0=frame3(lb,ub,to);ho=F0@(X['F'+side+'o']-lb);hi=F0@(X['F'+side+'i']-lb)
    def angles(q):
        a,b,c=q[:3],q[3:6],q[6:9];F=frame3(a,b,c);o=a+F.T@ho;i=a+F.T@hi;v=(o-i)/d(o,i)
        return (o+i)[2]/2,np.degrees(np.arcsin(v[2]))*-1,np.degrees(np.arctan2(v[1],abs(v[0])))
    z0,c0,t0=angles(np.r_[lb,ub,to])
    rows=[];prev=np.r_[lb,ub,to]
    for dz in (-.09,-.06,-.03,.03,.06,.09,.12,.15):
        def r(q):
            a,b,c=q[:3],q[3:6],q[6:9]
            return [d(a,pins[0])-L[0],d(a,pins[1])-L[1],d(b,pins[2])-L[2],d(b,pins[3])-L[3],d(a,b)-L[4],
                    d(c,a)-L[5],d(c,b)-L[6],d(c,pins[4])-L[7],a[2]-lb[2]-dz]
        q=least_squares(r,np.r_[lb,ub,to],xtol=1e-12,ftol=1e-12).x
        w,cam,toe=angles(q)
        rows.append((dz,(w-z0)*1000,cam-c0,toe-t0))
    toe=max(abs(t) for *_,t in rows)
    assert toe<1.6,rows
    droop=[c for dz,_,c,_ in rows if dz<0]
    assert min(droop)>-.5,rows
    # Full lock: the outer wheel (rod at inLimit) must not run away with
    # droop. The linkage flipped over at 90 mm droop before (lockstart.lua).
    h=next(r[2] for r in j['hydros'][1:] if r[0]=='rack'+side)
    L0=d(to,pins[4])
    for lim,name in ((h['inLimit'],'outer'),(h['outLimit'],'inner')):
        q=np.r_[lb,ub,to]
        for Lt in np.linspace(L0,lim*L0,20):
            q=least_squares(lambda x:[d(x[:3],pins[0])-L[0],d(x[:3],pins[1])-L[1],d(x[3:6],pins[2])-L[2],d(x[3:6],pins[3])-L[3],d(x[:3],x[3:6])-L[4],
                                      d(x[6:9],x[:3])-L[5],d(x[6:9],x[3:6])-L[6],d(x[6:9],pins[4])-Lt,x[2]-lb[2]],q,xtol=1e-12,ftol=1e-12).x
        lock=angles(q)[2]-t0;qq=q.copy();drift=0
        for dz in np.arange(-.01,-.131,-.01):
            sol=least_squares(lambda x:[d(x[:3],pins[0])-L[0],d(x[:3],pins[1])-L[1],d(x[3:6],pins[2])-L[2],d(x[3:6],pins[3])-L[3],d(x[:3],x[3:6])-L[4],
                                        d(x[6:9],x[:3])-L[5],d(x[6:9],x[3:6])-L[6],d(x[6:9],pins[4])-lim*L0,x[2]-lb[2]-dz],qq,xtol=1e-12,ftol=1e-12)
            assert np.abs(sol.fun).max()<1e-6,(side,name,dz)
            qq=sol.x
            if dz>=-.09:drift=max(drift,abs(angles(qq)[2]-t0-lock))
        assert drift<(6 if name=='outer' else 7),(side,name,drift)
        if side=='L':print('Front axle, %s wheel at full lock: %.1f deg, %.1f deg more at 90 mm droop, no flip up to 130 mm'%(name,abs(lock),drift))
print('Front axle: bump steer within %.2f deg from %.0f to %+.0f mm, camber %+.1f deg at %.0f mm droop, %+.1f deg at %+.0f mm bump'%(
      toe,rows[0][1],rows[-1][1],rows[0][2],rows[0][1],rows[4][2],rows[4][1]))
# Well liner under the body (round 13: its corner showed above the quarter).
_,v,t,_=next(meshes(dae,{'r13well'}))
body=Skin(m,['body'])
cover=min(h[2]-p[2] for p in np.unique(v.round(6),axis=0) if p[2]>.88 and (h:=body.top(p[0],p[1],1.2,.4)) is not None)
assert cover>.0095,cover
print('Top well liner: at least %.1f mm under the body'%(cover*1000))
