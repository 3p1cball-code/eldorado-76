"""Body shell, front structure and interior supports, sampled from the meshes.
Executed by build.py. Units: node() takes mm, the skin sampler works in metres.
Body nodes are named c<station><role><side>; F0 and D2 lie on the centre line.
"""
import re
import numpy as np
sys.path.insert(0,str(root))
from skin import load,Skin
tris=load()
for side in sides:
    for stem in ('headlight','headlight_glass'):
        inner=stem+'_inner_'+side
        if inner in tris:
            outer=stem+'_'+side
            tris[outer]=np.concatenate([tris[outer],tris[inner]])
def sk(*names):return Skin(tris,list(names))
def mm(p):return tuple(float(q)*1000 for q in p)

def face(a,b,c,drag=0,**kw):
    """Collision/aero triangle, wound outwards from the car's long axis."""
    pa,pb,pc=(np.array(xyz[k]) for k in (a,b,c))
    n=np.cross(pb-pa,pc-pa)
    m=(pa+pb+pc)/3
    ref=np.array((0,min(1.5,max(-1.5,m[1])),.62))
    tri=(a,b,c) if n.dot(m-ref)>=0 else (a,c,b)
    j['triangles'].append([*tri,dict(dragCoef=drag,**kw)])

def grid(g,pts,kg,k=1500000,d=80,y=14000,f=42000,bend=True,tri=True,drag=0,prefix=None,glass=None,depth=None,**opt):
    """Surface grid from rows of points (metres or None). Returns rows of keys.
    depth adds a second, inner layer at the cell centres: a single sheet of nodes has
    no stiffness across its plane and would hang like cloth."""
    # Two rays can land on the same spot where a panel wraps round: keep the first.
    pts=[list(row) for row in pts]
    seen=[]
    for row in pts:
        for c,p in enumerate(row):
            if p is None:continue
            if any(math.dist(p,q)<.03 for q in seen):row[c]=None
            else:seen.append(p)
    # A point with fewer than two grid neighbours would hang on a hinge line: drop it.
    while True:
        lone=[(i,c) for i,row in enumerate(pts) for c,p in enumerate(row) if p is not None and
              sum(1 for di,dc in ((1,0),(-1,0),(0,1),(0,-1)) if 0<=i+di<len(pts) and 0<=c+dc<len(pts[i+di]) and pts[i+di][c+dc] is not None)<2]
        if not lone:break
        for i,c in lone:pts[i][c]=None
    count=sum(p is not None for row in pts for p in row)
    def have(i,c):return 0<=i<len(pts) and 0<=c<len(pts[i]) and pts[i][c] is not None
    cells=[(i,c) for i in range(len(pts)-1) for c in range(len(pts[i])-1)
           if have(i,c) and have(i,c+1) and have(i+1,c) and have(i+1,c+1)] if depth else []
    if cells:kg_in,kg=kg*.25,kg*.75
    rows=[]
    props=dict(deformGroup=glass,deformationTriggerRatio=.013) if glass else {}
    if glass:opt['nodeMaterial']='|NM_GLASS'
    for i,row in enumerate(pts):
        rows.append([None if p is None else node(f'{prefix or g}_{i}_{c}',mm(p),g,kg/count,**opt) for c,p in enumerate(row)])
    def at(i,c):
        return rows[i][c] if 0<=i<len(rows) and 0<=c<len(rows[i]) else None
    for i in range(len(rows)):
        for c in range(len(rows[i])):
            a=at(i,c)
            if not a:continue
            for di,dc,kk in [(0,1,1),(1,0,1),(1,1,.55),(1,-1,.55)]:
                b=at(i+di,c+dc)
                if b and math.dist(xyz[a],xyz[b])>.02:beam(a,b,k*kk,d,y,f,**props)
            if bend:
                for di,dc in [(0,2),(2,0)]:
                    b=at(i+di,c+dc)
                    if b and at(i+di//2,c+dc//2) and math.dist(xyz[a],xyz[b])>.03:beam(a,b,k*.3,d*.6,y*.8,f,**props)
            if tri:
                q=[at(i,c),at(i,c+1),at(i+1,c+1),at(i+1,c)]
                if all(q):face(q[0],q[1],q[2],drag);face(q[0],q[2],q[3],drag)
    inner={}
    for i,c in cells:
        corners=[at(i,c),at(i,c+1),at(i+1,c+1),at(i+1,c)]
        P=[np.array(xyz[q]) for q in corners]
        m=sum(P)/4
        n=np.cross(P[2]-P[0],P[3]-P[1]);n/=np.linalg.norm(n)
        ref=np.array((0,min(1.5,max(-1.5,m[1])),.62))
        if n.dot(ref-m)<0:n=-n
        key=node(f'{prefix or g}rib_{i}_{c}',mm(m+n*depth),g,kg_in/len(cells),False)
        for q in corners:beam(key,q,k*.8,d,y,f,**props)
        inner[(i,c)]=key
    for (i,c),key in inner.items():
        for di,dc in ((0,1),(1,0)):
            if (i+di,c+dc) in inner:beam(key,inner[(i+di,c+dc)],k*.8,d,y,f,**props)
    return rows

def cast_or(p,fallback):
    return fallback if p is None else p

# ---------------------------------------------------------------- body shell
side_skin=sk('body','quarter_RL','quarter_RR','rocker_bead_L','rocker_bead_R')
floor_skin=sk('body','underpan')
# The deck nodes beside and behind the top well sit on the parade boot as
# raised in round 8 (60 % everywhere). Round 13 brings only the visible rim
# of the boot back down onto the belt; the structure stays unchanged.
import meshwork
_,v,t,_=next(meshwork.meshes(meshwork.MASTER,{'top_well_cover'}))
deck_boot=v[t].copy()
deck_boot[:,:,2]=np.where(deck_boot[:,:,2]>.95,.95+(deck_boot[:,:,2]-.95)*1.6,deck_boot[:,:,2])
deck_skin=Skin({**tris,'top_well_cover':deck_boot},['body','top_well_cover','scuttle_wipers','quarter_RL','quarter_RR'])
tail_skin=sk('rear_panel','body','quarter_RL','quarter_RR')
order=['F0','F1','F2','W0','W1','S0','S1','S2','P1','P2','P3','P4','D0','D1','D2']
levels={'S1':.31,'S2':.42,'P1':.54,'P2':.66,'P3':.79,'P4':.91}
def floorz(y):
    if y<-1.1:return .44
    if y<1.12:return None          # sampled
    if y<1.86:return .64           # kick-up over the axle and the top well
    return .47                     # trunk floor above the tank
stations=[(-1200,'firewall'),(-950,'pillarA'),(-690,'door'),(-440,'door'),(-190,'door'),(60,'door'),(310,'door'),
          (545,'pillarB'),(800,'quarter'),(1060,'bulk'),(1290,'arch'),(1500,'arch'),(1710,'arch'),
          (1950,'rear'),(2200,'rear'),(2450,'rear'),(2685,'tail')]
shell={}
for n,(ymm,kind) in enumerate(stations):
    y=ymm/1000
    pts={}
    fz=floorz(y)
    for role,x in [('F0',0),('F1',.35),('F2',.65)]:
        z=fz
        if z is None:
            hit=floor_skin.bottom(x,y)
            z=hit[2] if hit is not None and hit[2]<.40 else .29
        if kind=='arch' and role=='F2':x=.55
        pts[role]=(x,y,z)
    if kind not in ('arch',):
        pts['S0']=(.82,y,(fz or .30)+.10 if kind in ('rear','tail') else .41)
    if kind=='arch':
        pts['W0']=(.66,y,.58);pts['W1']=(.70,y,.82)
    for role,z in levels.items():
        if kind=='firewall' and role!='S1':continue
        if kind in ('door',) and role not in ('S1','S2'):continue
        if kind in ('rear','tail') and role=='S1':continue
        if kind=='arch' and z<.70:continue
        hit=side_skin.side(y,z,1)
        if hit is not None and hit[0]>.86:pts[role]=tuple(hit)
        elif kind=='pillarA':pts[role]=(.91,y,z)   # hinge pillar behind the fender
        elif kind=='firewall' and role=='S1':pts[role]=(.93,y,.31)
    if kind in ('firewall','pillarA','bulk','arch','tail'):
        for role,x in [('D0',.84),('D1',.44),('D2',0)]:
            if kind=='tail':
                hit=tail_skin.end(x,.62,1)
                pts[role]=tuple(hit) if hit is not None else (x,y,.62)
                continue
            hit=deck_skin.top(x,y,1.25)
            z=hit[2] if hit is not None and .9<hit[2]<1.12 else 1.0
            pts[role]=(x,y,z)
    if kind=='rear':
        hit=deck_skin.top(.86,y,1.2)
        pts['D0']=(.86,y,hit[2] if hit is not None else .9)
    if kind=='firewall':
        for role,x in [('M0',0),('M1',.40),('M2',.76)]:pts[role]=(x,y,.72)
    keys={}
    for role,p in pts.items():
        for side,s in sides.items():
            if role in ('F0','D2','M0'):
                if side=='R':continue
                key=f'c{n}{role}'
            else:key=f'c{n}{role}{side}'
            keys[(role,side)]=key
            node(key,(s*p[0]*1000,ymm,p[2]*1000),'cabin',1.0,role[0] in 'FSPD')
    for side in sides:
        for role in ('F0','D2','M0'):
            if (role,'L') in keys:keys[(role,'R')]=keys[(role,'L')]
    shell[n]=keys
def k_of(n,role,side):return shell.get(n,{}).get((role,side))
def ring(n,side):
    return [k for k in (k_of(n,r,side) for r in order) if k]
sill=(4600000,170,62000,150000)
panel_=(1900000,95,21000,60000)
floor_=(2100000,110,23000,70000)
def role_of(key):
    m=re.match(r'c\d+([A-Z]\d)',key)
    return m[1]
def props(a,b):
    ra,rb=role_of(a),role_of(b)
    if ra[0]=='S' and rb[0]=='S':return sill
    if ra[0]=='F' and rb[0]=='F':return floor_
    return panel_
for n in shell:
    for side in sides:
        r=ring(n,side)
        for a,b in zip(r,r[1:]):beam(a,b,*props(a,b))
        for a,b in zip(r,r[2:]):beam(a,b,panel_[0]*.45,60,panel_[2],panel_[3])
        if n+1 not in shell:continue
        for role in order:
            a,b=k_of(n,role,side),k_of(n+1,role,side)
            if a and b:beam(a,b,*props(a,b))
            c=k_of(n+2,role,side)
            if a and b and c:beam(a,c,panel_[0]*.35,55,panel_[2],panel_[3])
        # Shear diagonals and collision faces of each quad between neighbouring roles.
        present=[q for q in order if k_of(n,q,side) or k_of(n+1,q,side)]
        for ra,rb in zip(present,present[1:]):
            q=[k_of(n,ra,side),k_of(n,rb,side),k_of(n+1,rb,side),k_of(n+1,ra,side)]
            if q[0] and q[2] and q[0]!=q[2]:beam(q[0],q[2],panel_[0]*.6,70,panel_[2],panel_[3])
            if q[1] and q[3] and q[1]!=q[3]:beam(q[1],q[3],panel_[0]*.6,70,panel_[2],panel_[3])
            if all(q) and len(set(q))==4:face(q[0],q[1],q[2]);face(q[0],q[2],q[3])
for side in sides:
    for role in ('D0','D1','D2'):
        a=k_of(16,role,side)
        for b in nearest(a,sorted(set(shell[15].values())|set(shell[14].values())),3):beam(a,b,*panel_)
        beam(a,k_of(16,{'D0':'F2','D1':'F1','D2':'F0'}[role],side),1750000,190,22000,60000)
    beam('c16D2','c15F1'+side,1300000,160,21000,59000)
    beam('c16D1'+side,'c16F2'+side,1350000,150,21000,59000)
# Floors are flat: a central tunnel ridge gives them depth against vertical loads.
ridge={}
for n in shell:
    a=k_of(n,'F0','L')
    if not a:continue
    x,y,z=xyz[a]
    ridge[n]=node(f'c{n}T0',(0,y*1000,(z+.13)*1000),'cabin',1.0,False)
    for b in (a,k_of(n,'F1','L'),k_of(n,'F1','R')):beam(ridge[n],b,*floor_)
for n in ridge:
    for m_ in (n+1,):
        if m_ in ridge:
            beam(ridge[n],ridge[m_],*floor_)
            for b in (k_of(m_,'F0','L'),k_of(m_,'F1','L'),k_of(m_,'F1','R')):
                if b:beam(ridge[n],b,floor_[0]*.6,70,floor_[2],floor_[3])
            for b in (k_of(n,'F1','L'),k_of(n,'F1','R')):beam(ridge[m_],b,floor_[0]*.6,70,floor_[2],floor_[3])
# Firewall web
fw=[k for k in shell[0].values()]
for m in ('M0','M1','M2'):
    for side in sides:
        a=k_of(0,m,side)
        for b in nearest(a,sorted(set(fw)-{a}),5):beam(a,b,*panel_)
# Bulkhead behind the rear seat, across the open cockpit.
for n,role in [(9,'P4'),(9,'P2')]:
    beam(k_of(n,role,'L'),k_of(n,role,'R'),1400000,120,26000,64000)
for n in (9,10,11,12):
    for side in sides:
        for ra,rb in (('D2','F1'),('D1','F2'),('D0','F1')):
            beam(k_of(n,ra,side),k_of(n,rb,side),1450000,160,24000,70000)
        beam(k_of(n,'D1',side),k_of(n-1,'F1',side),1000000,100,20000,64000)

# Windscreen frame, header and dash bar
apil=[]
for side,s in sides.items():
    keys=[k_of(1,'D0',side)]
    for i,(x,y,z) in enumerate([(.86,-.66,1.22),(.78,-.34,1.385)]):
        keys.append(node(f'apillar{i}{side}',(s*x*1000,y*1000,z*1000),'cabin',2.2))
    apil.append(keys)
    for a,b in zip(keys,keys[1:]):beam(a,b,4200000,150,52000,130000)
    beam(keys[0],keys[2],1200000,90,30000,90000)
    for b in [k_of(1,'P4',side),k_of(1,'P3',side),k_of(1,'D1',side)]:beam(keys[1],b,2600000,120,36000,90000)
    beam(keys[0],k_of(1,'P3',side),3300000,130,46000,120000)
head=[node('header0',(0,-305,1410),'cabin',1.5)]
for side,s in sides.items():head.append(node('header1'+side,(s*390,-312,1404),'cabin',1.5))
for a,b in [('header1L','header0'),('header0','header1R'),('header1L','apillar1L'),('header1R','apillar1R')]:
    beam(a,b,3600000,130,40000,110000)
beam('header1L','apillar0L',1300000,90,22000,70000);beam('header1R','apillar0R',1300000,90,22000,70000)
for side,s in sides.items():
    inner=[k_of(1,'P4',side)]
    for i,(x,y,z) in enumerate([(.86,-.66,1.22),(.78,-.34,1.385)]):
        inner.append(node(f'apillarIn{i}{side}',(s*(x-.07)*1000,(y+.06)*1000,(z-.06)*1000),'cabin',1.6))
    outer=[k_of(1,'D0',side),'apillar0'+side,'apillar1'+side]
    for a,b in zip(inner,inner[1:]):beam(a,b,4200000,150,52000,130000)
    for i in range(3):
        beam(outer[i],inner[i],4200000,150,52000,130000)
        if i<2:beam(outer[i],inner[i+1],2600000,120,40000,110000);beam(inner[i],outer[i+1],2600000,120,40000,110000)
    hb=node('headerB'+side,(s*390,-240,1365),'cabin',1.2)
    for b in ('header1'+side,'header0','apillarIn1'+side,'apillar1'+side):beam(hb,b,3000000,120,36000,100000)
beam('headerBL','headerBR',3000000,120,36000,100000)
# The header is a closed box: add a lower flange so it has depth against vertical loads.
low=[node('headerLow0',(0,-268,1312),'cabin',1.2)]+[node('headerLow'+side,(s*390,-276,1306),'cabin',1.2) for side,s in sides.items()]
for a,b in [('headerLowL','headerLow0'),('headerLow0','headerLowR')]:beam(a,b,3000000,120,36000,100000)
for lowk,tops in [('headerLow0',('header0','header1L','header1R','headerBL','headerBR')),
                  ('headerLowL',('header1L','header0','headerBL','apillar1L','apillarIn1L')),
                  ('headerLowR',('header1R','header0','headerBR','apillar1R','apillarIn1R'))]:
    for b in tops:beam(lowk,b,3000000,120,36000,100000)
dash=[]
for x in (-800,-400,0,400,800):dash.append(node(f'dash{x//400+2}',(x,-790,870),'cabin',2.4,False))
for a,b in zip(dash,dash[1:]):beam(a,b,3800000,150,45000,120000)
for side,end in (('R',dash[0]),('L',dash[-1])):
    for b in ['apillar0'+side,k_of(1,'P3',side),k_of(1,'P4',side),k_of(1,'D0',side),k_of(0,'M2',side)]:beam(end,b,3200000,140,42000,110000)
for a in dash[1:-1]:
    for b in nearest(a,[k for k in shell[1].values()]+[k for k in shell[0].values()],3):beam(a,b,1400000,100,24000,70000)

# Tie the dash beam and A-pillars back to the firewall in depth.
for i,side in ((1,'R'),(3,'L')):
    for a in ('c0M1'+side,'c0D1'+side,'c1F1'+side,'c1D0'+side):
        beam(dash[i],a,1800000,150,26000,76000)
    for a,b in [('apillarIn0','dash'),('apillarIn1','dash'),('apillar0','c0M2'),
                ('apillar1','c1P2'),('headerLow','c1D1'),('headerB','apillarIn0')]:
        beam(a+side,dash[i] if b=='dash' else b+side,1400000,150,21000,64000)
    for n in (1,7,8,9,12,13,14,15):
        for role in ('P2','P4','S2','D0'):
            a=k_of(n,role,side)
            if a:
                for t in (n-1,n+1):
                    b=k_of(t,'F2',side)
                    if b:beam(a,b,1200000,110,18000,55000)
for a in ('c0M0','c1F0','c1D2'):beam('dash2',a,1800000,140,26000,76000)
# A stationary, triangulated column bracket. No rim nodes in the dashboard skin.
sw=parts['eld76_steeringwheel']
centre=np.array(sw['pivot'])
axis=np.array(sw['axis'])
u=np.array((1.,0,0));w=np.cross(axis,u)
for i,p in enumerate((centre,centre+.17*u,centre+.17*w)):
    a=node('steer'+str(i),mm(p),'columnSupport',1.6,False)
    for b in ('dash2','dash3','dash4','c1D1L','c2F1L','c1P2L'):
        beam(a,b,1080000,92,19000,62000)
truss(groups['columnSupport'],1600000,100,26000,76000)
# Seats: frames on the floor
for g,cushion,back,kg in [('seatF',(-.28,.30),(.46,1.04),24),('seatR',(.68,.98),(1.12,.98),14)]:
    keys=[]
    for x in (-.62,0,.62):
        for yy in cushion:keys.append(node(f'{g}{len(keys)}',(x*1000,yy*1000,500),g,kg/9,False))
    tops=[node(f'{g}{len(keys)+i}',(x*1000,back[0]*1000,back[1]*1000),g,kg/9,False) for i,x in enumerate((-.55,0,.55))]
    for a in keys:tie(a,[k for k in groups['cabin'] if k.startswith('c')],3,1500000,110,22000,48000)
    truss(keys[0:2]+keys[2:4],1500000,90,20000,50000);truss(keys[2:6],1500000,90,20000,50000)
    for a in tops:
        # Rear and front cushion rows: a triangle in side view, no hinge line.
        for b in nearest(a,keys,3)+nearest(a,keys[0::2],2):beam(a,b,1300000,85,18000,45000)
    for a,b in zip(tops,tops[1:]):beam(a,b,1300000,85,18000,45000)
    if g=='seatR':
        for a in tops:tie(a,[k for k in shell[9].values()],2,900000,80,15000,40000)

# Driver eye on the column centreline. Use the native driver view, including
# seat adjustments, with its own lightly damped, non-colliding camera anchor.
j['camerasInternal']=[['type','x','y','z','fov','id1:','id2:','id3:','id4:','id5:','id6:'],
    ['driver',.403,.106,1.215,62,'c1D1L','c1D1R','c7P4L','c7P4R','seatF7','seatF8',
     dict(nodeWeight=1.4,beamSpring=52000,beamDamp=155,beamStrength='FLT_MAX',beamDeform=1e7,
          collision=False,selfCollision=False,isInside=True,rightHandCamera=False,
          canUseVehicleTriggerCrosshair=True)]]
for i in range(9):mass[f'seatF{i}']-=1.4/9

# Front structure: radiator support and inner fender aprons
front={}
for side,s in sides.items():
    for i,(y,x0,z0,x1,z1) in enumerate([(-2.43,.42,.42,.78,.93),(-2.15,.60,.52,.68,.93),(-1.87,.60,.56,.66,.95),
                                         (-1.57,.60,.56,.66,.96),(-1.29,.60,.52,.70,.97)]):
        front[(i,0,side)]=node(f'apron{i}a{side}',(s*x0*1000,y*1000,z0*1000),'apron',2.6)
        front[(i,1,side)]=node(f'apron{i}b{side}',(s*x1*1000,y*1000,z1*1000),'apron',2.6)
for z in (420,930):front[('c',z)]=node(f'core{z}',(0,-2430,z),'apron',3.5)
for side in sides:
    for i in range(5):
        a,b=front[(i,0,side)],front[(i,1,side)]
        beam(a,b,2400000,110,26000,70000)
        if i<4:
            for c in (0,1):
                beam(front[(i,c,side)],front[(i+1,c,side)],2600000,110,25000,72000)
            beam(a,front[(i+1,1,side)],1500000,90,20000,60000);beam(b,front[(i+1,0,side)],1500000,90,20000,60000)
    beam(front[(0,0,side)],front[('c',420)],2800000,120,28000,80000)
    beam(front[(0,1,side)],front[('c',930)],2800000,120,28000,80000)
    beam(front[(0,0,side)],front[('c',930)],1500000,90,20000,60000)
    # Apron rear ends on the cowl, front feet on the frame horns.
    for c,targets in [(0,[k_of(0,'M2',side),k_of(0,'S1',side),k_of(0,'F2',side)]),(1,[k_of(0,'D0',side),k_of(0,'M2',side),k_of(1,'D0',side)])]:
        for b in targets:beam(front[(4,c,side)],b,3000000,130,34000,90000)
    for i in (0,1,2):
        tie(front[(i,0,side)],groups['rail'],3,2000000,140,30000,62000,breakGroup=f'apronMount{i}{side}')
beam(front[('c',420)],front[('c',930)],2400000,110,26000,70000)
beam(front[(0,0,'L')],front[(0,0,'R')],1800000,100,22000,60000)
beam(front[(0,1,'L')],front[(0,1,'R')],1800000,100,22000,60000)

# Body mounts: rubber pucks between floor/sill and frame. Firm, but they let go in big hits.
for n in shell:
    for side in sides:
        for role in ('F2','S0','W0'):
            a=k_of(n,role,side)
            if a:tie(a,groups['rail'],2,1700000,180,36000,82000,breakGroup=f'bodyMount{n}{side}')
        if n in (1,7,9,12,15):
            high=k_of(n,'D0',side) or k_of(n,'P4',side)
            for b in nearest(high,[q for q in groups['rail'] if q.endswith(side+'1')],2):
                beam(high,b,1300000,250,24500,65000,breakGroup=f'bodyMount{n}{side}')

body_nodes=[k for k in groups['cabin'] if k.startswith(('c','apillar','header','dash'))]
for k in body_nodes:mass[k]=0
shell_mass=520
for k in body_nodes:mass[k]=shell_mass/len(body_nodes)
for row in j['nodes'][1:]:
    if isinstance(row,list) and row[0] in body_nodes:row[-1]['nodeWeight']=mass[row[0]]
for row in j['nodes'][1:]:
    if isinstance(row,list) and row[0].startswith('apron'):mass[row[0]]=row[-1]['nodeWeight']

for side in sides:parts['eld76_hinge_pillar_'+side]=parts['eld76_body'].copy()
# Round 13: liner of the top well, generated in meshwork.well().
parts['eld76_r13well']=parts['eld76_interior'].copy()
skin('r13well','cabin')
skin('hinge_pillar_L hinge_pillar_R','cabin')
skin('body interior rocker_bead_L rocker_bead_R trunk_trim script_L script_R quarter_RL quarter_RR '
     'rear_panel fuel_door taillight_L taillight_R wheelhouse_RL wheelhouse_RR','cabin')
skin('carrier_R extension_R','engine')
# The fixed casing is split from the steering wheel in meshwork.py.
parts['eld76_column_case']=parts['eld76_steeringwheel'].copy()
skin('column column_case shift_lever steering_segment_2','columnSupport cabin')
skin('gauges instrument_bezel','cabin')
skin('dashboard column_seal radio vents pedal_brake pedal_gas pedal_parking '
     'scuttle_wipers windscreen_frame mirror_center '
     'carpet_mat_L carpet_mat_R','cabin')
skin('seat_F seat_FL seat_FR','seatF')
skin('seat_R','seatR')
skin('core_support radiator bay_liners enginebay','apron cabin')
splits['eld76_plate_surround']='eld76_plate_surround_rear'
parts['eld76_plate_surround_rear']=parts['eld76_plate_surround'].copy()
skin('plate_surround','bumperF')
skin('plate_surround_rear','cabin')
