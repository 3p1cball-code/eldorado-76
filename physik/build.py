"""L67 experimental soft body. Geometry in mm, mass in kg, stiffness in N/m."""
import json
import math
import re
import shutil
import sys
from itertools import combinations
from pathlib import Path

root=Path(__file__).resolve().parent
src=root.parent/'modell'
car='eld76_cadillac'
out=root/'testprofil'/'vehicles'/car
out.mkdir(parents=True,exist_ok=True)
parts=json.loads((src/'parts.json').read_text())
hp=json.loads((src/'hardpoints.json').read_text())
def write(path,data):
    path.write_text(json.dumps(data,indent=2,allow_nan=False)+'\n')

j={'information':{'name':'1976 Eldorado L67','authors':'Alex Riedel','value':12500},
   'slotType':'main','refNodes':[['ref:','back:','left:','up:'],['origin','back','left','up']],
   'cameraExternal':{'distance':7.3,'distanceMin':3,'offset':{'x':0,'y':0,'z':.42},'fov':58},
   'cameraChase':{'distance':7.3,'distanceMin':3,'offset':{'x':0,'y':0,'z':.42,'fov':55}},
   'input':{'steeringWheelLock':570},
   'nodes':[['id','posX','posY','posZ']],
   'beams':[['id1:','id2:']],
   'hydros':[['id1:','id2:']],
   'triangles':[['id1:','id2:','id3:']],
   'flexbodies':[['mesh','[group]:','nonFlexMaterials']],
   'pressureWheels':[['name','hubGroup','group','node1:','node2:','nodeS','nodeArm:','wheelDir']],
   'controller':[['fileName'],['vehicleController'],['eld76Motion']]}
xyz={}
groups={}
links=set()
mass={}
assigned={}
sides={'L':1,'R':-1}
SELF='--noself' not in sys.argv
# Damping factor of the rear axle location (bushings, hubs), round 10.
R9AXLE='--r9axle' in sys.argv
RDAMP=float(next((a[8:] for a in sys.argv if a.startswith('--rdamp=')),8))
# Axial rate of the rear link bushings. The upper and lower links meet the
# axle only 118 mm apart (estimated hardpoints), so the 2.3 kNm handbrake
# torque per wheel loads them with about 19 kN. At 4.2 MN/m the axle wound up
# by about 2 degrees and hopped at 9 Hz in a locked-wheel slide, 1.8 mm RMS
# against 0.3 mm on the stock cars (slide.lua). Stock full-size links: 15 MN/m.
RLINK=float(next((a[8:] for a in sys.argv if a.startswith('--rlink=')),20000000))
TREAD=float(next((a[8:] for a in sys.argv if a.startswith('--tread=')),.7))
SOFT=float(next((a[7:] for a in sys.argv if a.startswith('--soft=')),.7))
# Locked-brake stiffness at the rear as the stock full-size (150). With 65 at
# the rear the locked wheels wound up and released at 7 to 8 Hz in a
# handbrake slide and steered the axle by 0.26 degrees RMS (slide.lua).
# The front stays at 110: with 150 the front wheels crept against the
# service brake in D at idle and the discs reached 44 °C after 60 s.
BSPRING=float(next((a[10:] for a in sys.argv if a.startswith('--bspring=')),150))
def node(key,p,g,m,contact=True,**opt):
    assert key not in xyz,key
    xyz[key]=tuple(q*.001 for q in p)
    groups.setdefault(g,[]).append(key)
    mass[key]=m
    props=dict(group=g,nodeWeight=m,collision=contact,selfCollision=False,nodeMaterial='|NM_METAL',frictionCoef=.58)
    props.update(opt)
    j['nodes'].append([key,*xyz[key],props])
    return key

def beam(a,b,k=2400000,d=125,y=27000,f=69000,**kw):
    edge=tuple(sorted((a,b)))
    assert math.dist(xyz[a],xyz[b])>.013,edge
    if edge in links:return
    links.add(edge)
    j['beams'].append([a,b,dict(beamSpring=k,beamDamp=d,beamDeform=y,beamStrength=f,**kw)])

def truss(keys,*params,**kw):
    for a,b in combinations(keys,2):beam(a,b,*params,**kw)
def nearest(a,keys,n):
    return sorted(keys,key=lambda b:math.dist(xyz[a],xyz[b]))[:n]
def tie(a,keys,n=4,*params,**kw):
    for b in nearest(a,keys,n):beam(a,b,*params,**kw)
def quad(a,b,c,d,flip=False,drag=0,**kw):
    for tri in ((a,b,c),(a,c,d)):
        j['triangles'].append([*(tri[::-1] if flip else tri),dict(dragCoef=drag,**kw)])
def skin(names,g,glass=None,base='eld76_glass'):
    for name in names.split():
        mesh='eld76_'+name
        assert mesh in parts and name not in assigned,name
        assigned[name]=g.split()
        row=[mesh,g.split()]
        if glass:
            row.extend([[],dict(deformGroup=glass,deformMaterialBase=base,deformMaterialDamaged='eld76_r11cracks',
                                deformSound='event:>Destruction>Vehicle>Glass>glassbreaksound4',deformVolume=.65)])
        j['flexbodies'].append(row)

# Paired rail sections with yielding front horns, stiffer convertible sills,
# and a kick-up dimensioned independently of the wheel opening.
stations=[(-2530,480,338),(-2200,430,292),(-1900,402,245),(-1520,411,237),
          (-1090,524,214),(-650,715,210),(0,744,205),(560,715,213),
          (810,606,238),(1160,518,410),(1497,515,549),(1840,505,430),
          (2200,552,302),(2540,594,323)]
for i,(y,x,z) in enumerate(stations):
    row=[]
    for side,s in sides.items():
        for level in range(2):
            key=f'r{i}{side}{level}'
            row.append(node(key,(s*x,y,z+level*138),'rail',9.0 if i<4 else 3.0))
    k=4300000 if 2<=i<=10 else 2250000
    truss(row,k,180,52000,138000)
    if i:
        for a,b in zip(prev,row):beam(a,b,k,195,51000 if 3<=i<=10 else 25500,135000)
        for a,b in [(0,1),(2,3),(0,2),(1,3)]:
            beam(prev[a],row[b],k*.56,145,32000,93000)
            beam(prev[b],row[a],k*.56,145,32000,93000)
        if 3<=i<=11:
            for a,b in ((0,3),(1,2),(2,1),(3,0)):
                beam(prev[a],row[b],2100000,160,32000,92000)
        quad(prev[0],row[0],row[2],prev[2],True)
    prev=row
for key,p in [('origin',(0,0,350)),('back',(0,560,350)),('left',(560,0,350)),('up',(0,0,870)),('right',(-560,0,350))]:
    node(key,p,'cabin',9,False)
    # Reference frame of the game: it must not tear off (round 9: origin/up
    # broke over an 80 mm bump at 100 km/h).
    tie(key,groups['rail'],7,3150000,195,1e9,1e9)
truss(['origin','back','left','up','right'],2400000,125,1e9,1e9)
skin('frame','rail')
skin('underpan','cabin')

splits={}   # source mesh -> second piece, cut in assets.py
glass_int=set()   # glazing split into an outer and an inner shell (stock layout)
def glass_skin(name,g,crack):
    """Outer face with the sky reflection, inner face with a black sky cubemap,
    as the stock full-size car does (fullsize_glass / fullsize_glass_int)."""
    splits['eld76_'+name]='eld76_'+name+'_int'
    parts['eld76_'+name+'_int']=parts['eld76_'+name].copy()
    glass_int.add('eld76_'+name)
    skin(name,g,crack)
    skin(name+'_int',g,crack,base='eld76_glass_int')
exec((root/'shell.py').read_text())
for key in ['origin','left','right','back','up']:tie(key,[k for k in groups['cabin'] if k.startswith('c')],6,2400000,125,1e9,1e9)
skin('fueltank spare','cabin')
skin('exhaust tailpipe_lip swaybar_F swaybar_R stabilizer_bracket pitman_arm idler_arm '
     'idler_bracket drag_link saginaw_gear steering_segment_0 steering_segment_1 steering_damper '
     'steering_damper_rod steering_shaft torsionbar_L torsionbar_R','rail')

# Engine/transaxle package, four compliant mounts.
for i,(y,z) in enumerate([(-2050,370),(-1590,286),(-1180,291)]):
    row=[node(f'e{i}{s}{l}',(v*299,y,z+369*l),'engine',[37,43,26][i]) for s,v in sides.items() for l in range(2)]
    truss(row,6400000,390,89000,225000)
    if i!=1:quad(row[0],row[1],row[3],row[2],flip=i==0)
    if i:
        for a in row:
            for b in prev:beam(a,b,5900000,320,75000,200000)
        for l,r in ((0,1),(1,3),(3,2),(2,0)):
            quad(prev[l],row[l],row[r],prev[r])
    if i!=1:
        for a in row[::2]:tie(a,groups['rail'],4,440000,460,16000,28000,breakGroup=a+'mount')
    prev=row
skin('engine_500 sump_500 starter_500 ps_reservoir ps_plumbing accessories aircleaner fan '
     'bellhousing final_drive thm425_pan transaxle chain_cover torque_converter morse_chain '
     'sprocket_drive sprocket_driven tripod_L tripod_R downpipe_L','engine')

def pin(key,p,g='rail',weight=4.2):
    node(key,p,g+'Mount',weight,False)
    # Round 9: the stock full-size suspension mounts yield at 38 to 121 kN and
    # break at 245 to 541 kN. Ours tore at 100 kN: wheels came off over an
    # 80 mm bump at 100 km/h. Keep the yield point, raise the break load.
    tie(key,groups[g],6,2850000,144,37000,255000)
    if g=='rail':
        # A patch of one rail is nearly planar. Brace the pivots to the opposite rail.
        tie(key,[q for q in groups[g] if xyz[q][0]*p[0]<0],3,3100000,148,46000,250000)
    return key
def spring(a,b,rate,damping,preload,bump,split):
    length=math.dist(xyz[a],xyz[b])
    free=length+preload/rate
    beam(a,b,rate,damping,1e9,1e9,beamPrecompression=free/length,
         beamPrecompressionTime=.5,beamType='|BOUNDED',beamShortBound=1-(length-bump)/free,beamLongBound=1,
         beamLimitSpring=390000,beamLimitDamp=3050,beamDampRebound=damping*1.52,
         # Stock US dampers bleed off at high piston speeds. Keep the low-speed
         # roll and pitch control and the L67's own wheel rates.
         beamDampVelocitySplit=split,beamDampFast=damping*.5,beamDampReboundFast=damping*.76,
         # Ride damping acts below 60 Hz only: 8.1 kNs/m rebound damping alone
         # already used most of the stability margin of the 7 kg ball joint.
         dampCutoffHz=60)
def wheel(code,x,y,knuckle,arm):
    front=code[0]=='F'
    s=sides[code[1]]
    for suf,d in [('o',90),('i',-90)]:
        a=node(code+suf,(s*(x+d),y,365),'hub'+code,6,False)
        # Front spindle after the stock full-size hub (8.5 MN/m, 88 kN yield).
        for b in knuckle:
            if front:beam(a,b,8500000,100,88200,700000,breakGroup='stub'+code)
            else:beam(a,b,4200000,140*RDAMP,90000,450000,breakGroup='stub'+code,dampCutoffHz=100)
    beam(code+'o',code+'i',8500000 if front else 4800000,100 if front else 155,72000,135000,name='axle'+code)
    # Tyre structure after the stock full-size car (BeamNG 0.41), scaled for the heavier car.
    opts=dict(radius=.365,hubRadius=.205,hubWidth=.20,tireWidth=.205,numRays=20,
              hubWeight=22,tireWeight=9,pressurePSI=32,dragCoef=5,frictionCoef=1.0,slidingFrictionCoef=.97,
              treadCoef=TREAD,loadSensitivitySlope=.00012,noLoadCoef=1.33,fullLoadCoef=.5,softnessCoef=SOFT,
              collision=True,selfCollision=False,nodeMaterial='|NM_RUBBER',hubNodeMaterial='|NM_METAL',
              beamSpring=81000,beamDamp=35,beamDeform=23000,beamStrength=55000,
              hubTreadBeamSpring=990900,hubPeripheryBeamSpring=990900,hubSideBeamSpring=1701000,
              hubBeamDamp=32,hubBeamDeform=60000,hubBeamStrength=150000,
              wheelSideBeamSpring=26000,wheelSideBeamDamp=40,wheelSideBeamSpringExpansion=441000,
              wheelSideTransitionZone=.08,wheelSideBeamPrecompression=.99,
              brakeTorque=2730 if front else 1530,parkingTorque=0 if front else 2280,
               brakeSpring=110 if front else BSPRING,enableBrakeThermals=True,brakeDiameter=.305,brakeMass=10.4,
              brakeType='vented-disc',rotorMaterial='steel',brakeVentingCoef=1,axleBeams=['axle'+code])
    # 15-inch stock carcass layout: transverse L-beams, belt and circumference
    # reinforcements. Use radial rates for the LR78 rather than the F78 bias ply.
    opts.update(hasTire=True,enableTireReinfBeams=False,enableTireLbeams=True,
                enableTireSideReinfBeams=False,enableTreadReinfBeams=True,enableTirePeripheryReinfBeams=True,
                wheelSideBeamDampExpansion=40)
    for kind,k,d in [('Reinf',23000,180),('Tread',75000,75),('TreadReinf',170000,55),
                     ('Periphery',45000,45),('PeripheryReinf',85000,35)]:
        for field,val in [('Spring',k),('Damp',d),('DampCutoffHz',500),('Precompression',.985)]:
            opts['wheel'+kind+'Beam'+field]=val
    if front:opts.update({'steerAxisUp:':knuckle[0],'steerAxisDown:':knuckle[1]})
    if not front and '--notorquearm' not in sys.argv and not R9AXLE:
        # Brake and drive reaction points as on the stock live axle (round 10).
        opts['torqueCoupling:']='axtop'+code[1]
        opts['torqueArm:']='axweb'+code[1]
        opts['torqueArm2:']=code+'o'
    j['pressureWheels'].append([code,'rim'+code,'tyre'+code,code+'o',code+'i',9999,arm,-s,opts])
    skin('tire_lr78_15_'+code,'tyre'+code+' rim'+code)
    skin(' '.join(t+'_'+code for t in ['wheel_15x6jk','wheel_reveal','rim_barrel','hubcap','rotor']),'rim'+code)
    skin('knuckle_'+code+' caliper_'+code,'hub'+code+' '+('upright'+code if front else 'axle'))

added=[0.0]
for side,s in sides.items():
    def point(name):return hp['points'][name+'_'+side]
    code='F'+side
    balls=[]
    for arm in ['upper','lower']:
        # hardpoints.json is packaging, not factory data: its steering axis is vertical
        # with 141 mm scrub radius, and the spinning inner wheel then shimmies.
        # Estimate: about 10 degrees inclination, 2.3 degrees caster, 66 mm scrub.
        dx,dy={'upper':(-13,10),'lower':(32,0)}[arm]
        q=point(arm+'_ball')
        ball=node(arm+side,(q[0]+s*dx,q[1]+dy,q[2]),'upright'+code,7,False)
        balls.append(ball)
        for end in ['fore','aft']:
            q=point(arm+'_'+end)
            if arm=='upper':
                # Round 13: both arms sat level at ride height and the upper
                # arm is the shorter one. The wheel then cambered in by 7 deg
                # in 107 mm of droop and steered by 8.5 deg (hill.lua). Upper
                # inner pivots 20 mm lower: within 0.3 deg up to 90 mm droop,
                # -1.7 deg at 63 mm and -3.2 deg at 96 mm bump.
                q=(q[0],q[1],q[2]-20)
            key=pin(arm+end+side,q,weight=6)
            # Control arm as in the stock car: stiff, heavily damped below 500 Hz.
            # Break load raised from the stock 227.5 kN: over an 80 mm bump at
            # 100 km/h the lower arms tore and both front wheels came off.
            beam(ball,key,14000000,500,79200,700000,breakGroup=arm+side,dampCutoffHz=500)
        skin('controlarm_F_'+arm+'_'+side,'railMount upright'+code)
    tieout=node('arm'+side,point('tie_out'),'upright'+code,5.5,False)
    added[0]+=.9+4*(6-4.2)+(6.5-4.2)+4.2
    truss(balls+[tieout],10000000,150,115200,286000)
    # Round 13: inner tie rod end. The source point (300 mm tie rod) steered
    # the wheel by 8.5 deg in 107 mm of droop. On the line of the two arms
    # (0.25 deg) the outer wheel at full lock ran away with droop and flipped
    # over at 90 mm (starting on a 15 % grade, lockstart.lua). Compromise:
    # bump steer within 1.5 deg from 90 mm droop to 150 mm bump; at the new
    # outer lock of 28 deg the linkage flips only beyond 135 mm of droop.
    q=point('tie_in')
    rack=pin('rack'+side,(q[0]+s*33.0,q[1],q[2]+1.9),weight=6.5)
    # Steering link: stock full-size rate (14 MN/m); it no longer bends in a shimmy.
    # Strokes for 28 deg outer and 34 deg inner lock (the outer wheel had
    # 34.8 deg; no factory figure at hand). Same speed in m/s.
    link=math.dist(xyz[rack],xyz[tieout])
    j['hydros'].append([rack,tieout,dict(beamSpring=12000000,beamDamp=80,beamDeform=1e9,beamStrength=133250,
                   inLimit=round(1-.0764/link,4),outLimit=round(1+.0830/link,4),inputSource='steering_input',inputFactor=-s,
                   steeringWheelLock=570,inRate=round(2.1*.2997/link,3),outRate=round(2.1*.2997/link,3))])
    # Steering damper (mesh steering_damper): tie rod end to a frame bracket.
    damp=pin('steerDamper'+side,(s*400,-1880,300),weight=4.2)
    beam(tieout,damp,0,3000,1e9,1e9,dampCutoffHz=300)
    tower=pin('tower'+side,(s*655,-1711,707),weight=8)
    for b in ('apron1b','apron2b','apron3b','apron4b'):
        beam(tower,b+side,1650000,245,23000,58000,breakGroup='towerApron'+side)
    for b in ('r1','r4'):beam(tower,b+side+'0',2250000,240,35000,87000)
    truss([tower,rack]+[a+b+side for a in ('upper','lower') for b in ('fore','aft')],3050000,151,43000,97000)
    # The spring runs to the lower ball joint itself: 1.03 mm per mm of
    # wheel travel on the ramp, not 0.65 as estimated from the arm length.
    spring(tower,balls[1],34000,4400,6480,.109,.15)
    # Round 13: progressive rubber bump stop. The 390 kN/m stage alone let
    # the wheel run 70 mm past it over a 250 mm hill at 50 km/h (hill.lua).
    # Second stage from 115 mm of spring travel. Measured in hill.lua the
    # limit spring acts with about 16 % of its nominal rate (1.5 MN/m gave
    # 235 kN/m), so the nominal value is set high.
    reach=math.dist(xyz[tower],xyz[balls[1]])
    j['beams'].append([tower,balls[1],dict(beamSpring=0,beamDamp=0,beamDeform=1e9,beamStrength=1e9,beamType='|BOUNDED',
                      beamShortBound=round(.115/reach,5),beamLongBound=1,beamLimitSpring=5000000,beamLimitDamp=3000,
                      name='bumpStop'+side)])
    wheel(code,809,-1711,balls+[tieout],balls[1])
    skin(f'steering_arm_{side} cv_outer_{side} boot_outer_{side}','upright'+code+' hub'+code)
    skin(f'damper_{code} damper_rod_{code} endlink_{code} tierod_{side}','railMount upright'+code)
    skin(f'halfshaft_{side} boot_inner_{side}','engine upright'+code)
    linksR=[]
    for arm in ['upper','lower']:
        a=node('ra'+arm+side,point('rear_'+arm+'_axle'),'axle',8 if R9AXLE else 6.5,False)
        b=pin('rf'+arm+side,point('rear_'+arm+'_frame'))
        # Rubber bushings: damping below 60 Hz (round 10, handbrake slide).
        beam(a,b,RLINK,215*RDAMP,45500,500000,dampCutoffHz=60)
        linksR.append(a)
        skin(f'link_R_{arm}_{side}','axle railMount')
    low=node('rs'+side,point('rear_spring_low'),'axle',6,False)
    high=pin('rst'+side,point('rear_spring_high'))
    truss([high,'rfupper'+side,'rflower'+side,'r9'+side+'1','r8'+side+'0'])
    spring(high,low,25300,3200,4375,.091,.30)
    arm=node('shock'+side,point('rear_damper_low'),'axle',7,False)
    truss(linksR+[arm,low],4100000,175,70000,300000)
    # The shock foot is only 102 mm from the axle. Its high angular acceleration
    # made the handbrake oscillate at rest. React torque into the axle web.
    wheel('R'+side,807.5,1497,linksR+[arm,low],'axweb'+side)
    skin(f'damper_R{side} damper_rod_R{side} spring_R_{side} endlink_R{side}','axle railMount')
horns=[k for k in groups['rail'] if int(re.match(r'r(\d+)',k)[1])<4]
for k in horns:mass[k]-=added[0]/len(horns)
for row in j['nodes'][1:]:
    if row[0] in horns:row[-1]['nodeWeight']=mass[row[0]]
truss(groups['axle'],3700000,140*RDAMP,70000,350000,dampCutoffHz=100)
for side,s in sides.items():
    a=node('axweb'+side,(s*666,1250,412),'axle',5 if R9AXLE else 6,False)
    for b in ['raupper','ralower','shock','rs']:
        beam(a,b+side,4280000,170,70000,300000)
    for suffix in 'io':
        beam(a,'R'+side+suffix,4200000,185*RDAMP,90000,450000,breakGroup='stubR'+side,dampCutoffHz=100)
    top=node('axtop'+side,(s*692,1550,528),'axle',2.1 if R9AXLE else 4.5,False)
    for b in [a,'ralower'+side,'raupper'+side,'shock'+side,'rs'+side]:
        beam(top,b,4200000,165,70000,300000)
    for suffix in 'io':
        beam(top,'R'+side+suffix,4800000,185*RDAMP,90000,450000,breakGroup='stubR'+side,dampCutoffHz=100)
    # Fore-aft brace behind the axle. The hubs were held only by nodes at the
    # wheel centre line and 0.25 m ahead of it: in a handbrake slide the rear
    # wheels toed in and out by 0.53 degrees at about 7 Hz (slide.lua).
    # The stock live axle braces its spindles ahead of and behind the axle.
    if '--nobrace' not in sys.argv and not R9AXLE:
        back=node('axback'+side,(s*660,1740,380),'axle',4.5,False)
        for b in [a,top,'ralower'+side,'raupper'+side,'shock'+side,'rs'+side]:
            beam(back,b,4200000,165*RDAMP,70000,300000,dampCutoffHz=100)
        for suffix in 'io':
            beam(back,'R'+side+suffix,4200000,185*RDAMP,90000,450000,breakGroup='stubR'+side,dampCutoffHz=100)
beam('axwebL','axwebR',3000000,150,70000,300000)
# One rigid axle: every axle node braced to every other one. The brace nodes
# ahead, above and behind were held by a few links only and moved 5 to 21 mm
# against the axle centre line in a handbrake slide (slide.lua, round 10).
if not R9AXLE:truss(groups['axle'],3700000,140*RDAMP,70000,350000,dampCutoffHz=100)
for side in sides:
    # Separate outboard dampers limit roll and rear axle wind-up, with no
    # additional spring preload on the inboard coils.
    beam('shock'+side,'r10'+side+'1',0,1750,54000,325000,beamType='|BOUNDED',
         beamDampVelocitySplit=.30,beamDampFast=875,beamDampReboundFast=1350,
         beamDampRebound=2700,beamShortBound=.33,beamLongBound=.35,
         beamLimitSpring=190000,beamLimitDamp=1900)
# Equivalent lateral guide, pending rear bushing measurements.
for side,s in sides.items():
    pin('lateral'+side,(-552*s,1550,320))
    beam('lateral'+side,'ralower'+side,1350000,190*RDAMP,60000,450000,dampCutoffHz=60)
for side in sides:
    # Auxiliary rebound straps, free through the useful spring stroke.
    for a,b in [('tower'+side,'upper'+side),('rst'+side,'ralower'+side)]:
        rest=math.dist(xyz[a],xyz[b])
        if a.startswith('tower'):
            # Round 13: firm front rebound stop after 75 mm. With the soft
            # strap the wheels hung 125 to 130 mm low (hill.lua), beyond the
            # droop at which the steering at full lock can flip over.
            beam(a,b,0,45,80000,250000,beamType='|BOUNDED',beamLongBound=.075/rest,
                 beamShortBound=.105/rest,beamLimitSpring=3000000,beamLimitDamp=4000)
            continue
        beam(a,b,0,45,80000,250000,beamType='|BOUNDED',beamLongBound=.095/rest,
             beamShortBound=.105/rest,beamLimitSpring=390000,beamLimitDamp=2400)
skin('rearaxle','axle')
j['torsionbars']=[['id1:','id2:','id3:','id4:'],
    ['lowerL','lowerforeL','lowerforeR','lowerR',dict(spring=150,damp=10,deform=9000,strength=18000)],
    ['ralowerL','rflowerL','rflowerR','ralowerR',dict(spring=9000,damp=160,deform=9000,strength=18000)]]

exec((root/'panels.py').read_text())
exec((root/'bracing.py').read_text())
exec((root/'drive.py').read_text())
exec((root/'extras.py').read_text())
# Reduce plastic thresholds of the frame horns and the rear body: crumple zones.
groupof={k:g for g,keys in groups.items() for k in keys}
for a,b,opts in j['beams'][1:]:
    g=groupof[a]
    if g!=groupof[b]:continue
    tip=min(abs(xyz[a][1]),abs(xyz[b][1]))
    if g in ('rail','cabin') and tip>1.85:
        # Front: frame horns crumple first. Rear: milder, or the tail yields from inertia alone in a frontal hit.
        front=xyz[a][1]<0
        opts['beamDeform']*=(.48 if tip<2.2 else .32) if front else (.8 if tip<2.2 else .6)
        opts['beamStrength']*=1.2
exec((root/'contacts.py').read_text())

# Trim the static front axle load to FRONT with a linear gradient over the body shell
# (cowl, heater and air conditioning sit forward). Body mass stays the same.
FRONT=.58
wheelkg=2*(22+9)
def front_share(m):
    tot=sum(m.values())+4*wheelkg
    fuel=78  # 104 l over the tank nodes, behind the rear axle
    fr=sum(w*(1.497-xyz[k][1])/3.208 for k,w in m.items())+2*wheelkg+fuel*(1.497-2.37)/3.208
    return fr/(tot+fuel)
shellk=[k for k in groups['cabin'] if re.match(r'c\d',k)]
base={k:mass[k] for k in shellk}
lo,hi=-.6,.6
for _ in range(40):
    gmid=(lo+hi)/2
    w={k:base[k]*max(.7,1-gmid*xyz[k][1]) for k in shellk}
    s=sum(base.values())/sum(w.values())
    for k in shellk:mass[k]=w[k]*s
    if front_share(mass)<FRONT:lo=gmid
    else:hi=gmid
assert min(mass[k] for k in shellk)>0
for row in j['nodes'][1:]:
    if isinstance(row,list) and row[0] in mass:row[-1]['nodeWeight']=round(mass[row[0]],4)
print('front share',round(front_share(mass)*100,2),'% gradient',round(gmid,3))
# Explicit integration at 2 kHz: keep sum(k)/m per node below BETA/dt^2, otherwise light
# nodes oscillate and tear their beams at spawn. Scale the beams of over-stiff nodes.
DT,BETA=1/2000,float(next((a[7:] for a in sys.argv if a.startswith("--beta=")),4.0))
nodemass={r[0]:r[-1]['nodeWeight'] for r in j['nodes'][1:] if isinstance(r,list)}
groupof={k:g for g,keys in groups.items() for k in keys}
# Frame and body shell: the stock full-size car runs its frame and body nodes at a
# directional budget of 2.5 (median frame) and 1.95 (median body, p90 2.5), see
# compare.py. Raise the shell to that level; mounts, pins, springs, lamp and glass
# triggers keep their rates. Damping scales with sqrt(k) to keep the damping ratio.
STRUCT={'rail','cabin','apron','railMount','cabinMount','columnSupport'}
STIFF=float(next((a[8:] for a in sys.argv if a.startswith("--stiff=")),1.6))
for a,b_,o in j['beams'][1:]:
    if groupof[a] in STRUCT and groupof[b_] in STRUCT and not ({'beamType','breakGroup','eldActuator','deformGroup'}&set(o)):
        o['beamSpring']*=STIFF
        o['beamDamp']*=STIFF**.5
# Plasticity and damping after the stock full-size car (compare.py, round 5):
# elastic range before yield stock/ours in mm: body 5/15, frame 4/12, door 7/11,
# hood 8/15, lid 9/22, fender 12/14; damping ratio door .052/.029, fender
# .058/.038, bumper .091/.033. Yield moves toward the stock values (body 8 kN,
# frame 20 kN, hood 10 kN), not below them. Crumple zones, mounts, hinges, glass
# and lamp triggers keep their settings.
def family(g):
    if g in ('bumperF','bumperR'):return 'bumper'
    return re.sub(r'(?<=[a-z])(L|R)$','',g)
YIELD={'cabin':.5,'rail':.6,'door':.8,'hood':.7,'lid':.6,'wing':.85,'nose':.85}
DAMP={'cabin':1.3,'door':1.8,'hood':1.3,'lid':1.3,'wing':1.5,'nose':1.3,'bumper':2.5}
# Round 6: extra damping below 150 Hz on the large free panels. Their own modes lie
# at 6 to 12 Hz; the cutoff keeps the damping out of the stability budget.
DAMPCUT={'hood':3,'lid':3,'bumper':2,'wing':2}
# Round 9 (rough.lua, drops of 0.5 to 1.6 m and an 80 mm bump at 50 and 100
# km/h against the stock Moonhawk, Bluebuck and full-size): the shell twisted
# two to four times as much as the full-size and took 2 to 2.8 s instead of
# 0.8 s to settle, yet set only 2 beams after a 1.6 m drop (full-size: 15,
# frame 12 mm, windshield broken). Elastic range before yield, median of the
# stock full-size: body 4.2 mm, frame 3.3, door 3.9, fender 6.7, hood 8.3,
# trunk 7.5. Ours before: 8.9, 9.0, 9.4, 14.1, 9.7, 12.3.
YIELD9={'cabin':.3,'rail':.25,'door':.4,'hood':.7,'lid':.55,'wing':.45,'nose':.6}
# Shell damping that acts on the global twist and bending modes (21 to 50 Hz)
# but not on the 1 kHz stability mode: a damper behind a low-pass filter.
BODYDAMP={'cabin':32,'rail':32,'door':8,'nose':8}
BODYCUT=30
for arg in sys.argv:
    if arg.startswith('--yield9='):YIELD9={k:v*float(arg[9:]) for k,v in YIELD9.items()}
    if arg.startswith('--bodydamp='):BODYDAMP={k:v*float(arg[11:]) for k,v in BODYDAMP.items()}
    if arg.startswith('--bodycut='):BODYCUT=float(arg[10:])
if '--oldplastic' in sys.argv:YIELD,DAMP={},{}
if '--r8body' in sys.argv:YIELD9,BODYDAMP={},{}
# Anchors of the top, window and door drives and the spring and damper seats
# keep their round 8 yield. With the lower yield a floor beam at the top
# anchor c9F0 tore while the top folded.
anchors=set()
for a,b_,o in j['beams'][1:]:
    if {'beamType','eldActuator'}&set(o):anchors.update((a,b_))
for a,b_,o in j['beams'][1:]:
    fa,fb=family(groupof[a]),family(groupof[b_])
    if fa!=fb or {'beamType','breakGroup','eldActuator','deformGroup'}&set(o):continue
    if fa=='rail' and min(abs(xyz[a][1]),abs(xyz[b_][1]))>1.85:continue
    o['beamDeform']*=YIELD.get(fa,1)*(1 if a in anchors or b_ in anchors else YIELD9.get(fa,1))
    o['beamDamp']*=DAMP.get(fa,1)
    if fa in DAMPCUT:
        o['beamDamp']*=DAMPCUT[fa]
        o['dampCutoffHz']=150
    elif fa in BODYDAMP:
        o['beamDamp']*=BODYDAMP[fa]
        o['dampCutoffHz']=BODYCUT
    # A shell yields and stays bent; it does not tear apart at five times
    # its yield load (stock body beams have no break load at all).
    o['beamStrength']=max(o['beamStrength'],8*o['beamDeform'])
    # The frame bends but does not tear, as the stock frames (no break load).
    # Round 10: the rail behind the rear axle tore over an 80 mm bump at
    # 50 km/h in one of four variants of the rear axle.
    # The long diagonals across the door openings tore first at 100 km/h
    # over the bump, followed by the A pillars and rear deck. Keep the
    # existing plastic response and the separate break loads at the mounts.
    if fa in ('rail','cabin'):o['beamStrength']=max(o['beamStrength'],400000)
# Late motion 1 to 3 s after a 1 m drop (rough.lua, LATE): windshield glass
# nodes 22 mm, trunk lid 17 mm, raised side glass 16 mm. Their beams carry
# break or damage groups and were left out above. Damp them below 60 Hz.
WOBBLE=re.compile(r'^(screen|window|quarterWindow|lid|hood|door|roof)')
for a,b_,o in j['beams'][1:]:
    if o.get('beamType') or o.get('dampCutoffHz') or o['beamSpring']<=0:continue
    if WOBBLE.match(groupof[a]) or WOBBLE.match(groupof[b_]):
        o['beamDamp']*=6
        o['dampCutoffHz']=60
total={}
for a,b_,opts in j['beams'][1:]:
    for q in (a,b_):total[q]=total.get(q,0)+opts['beamSpring']
stat={}
for q,t in total.items():stat.setdefault(groupof[q],[]).append(t*DT*DT/nodemass[q])
print('beta by group (median/max):',{g:(round(sorted(v)[len(v)//2],1),round(max(v),1)) for g,v in sorted(stat.items(),key=lambda kv:-max(kv[1]))[:12]})
for _ in range(3):
    total={}
    for a,b_,opts in j['beams'][1:]:
        for q in (a,b_):total[q]=total.get(q,0)+opts['beamSpring']
    # Glass and the light windscreen frame tear at spawn above about 2; panels above about 3.
    cap=lambda q:(2.0 if groupof[q] in ('screen',) else
                  3.0 if groupof[q].startswith(('wing','hood','lid','door','nose','bumper','window','quarterWindow')) else
                  6.0 if groupof[q] in STRUCT else BETA)
    scale={q:min(1,cap(q)*nodemass[q]/DT**2/t) for q,t in total.items() if t>0}
    for a,b_,opts in j['beams'][1:]:
        f=min(scale.get(a,1),scale.get(b_,1))
        if f<1:opts['beamSpring']*=f;opts['beamDamp']*=f**.5
worst=sorted(((t*DT*DT/nodemass[q],q) for q,t in total.items()),reverse=True)[:3]
print('stiffness/mass worst before last pass',[(round(w,2),q) for w,q in worst],'scaled nodes',sum(1 for f in scale.values() if f<.999))
# The scalar spring budget misses aligned beams and explicit damping. Bound the
# largest directional load per node, including steering and rebound damping.
tensor={k:np.zeros((3,3)) for k in xyz}
for a,b,o in j['beams'][1:]+j['hydros'][1:]:
    v=np.subtract(xyz[a],xyz[b])
    # A damper limited to f_c acts on the 1 kHz stability mode at about f_c/1000.
    cut=min(1,o.get('dampCutoffHz',1000)/1000) if o.get('dampCutoffHz') else 1
    load=(o['beamSpring']*DT**2+2*DT*o.get('beamDampRebound',o['beamDamp'])*cut)
    for k in (a,b):tensor[k]+=np.outer(v,v)*(load/(v.dot(v)*nodemass[k]))
DIRECT=float(next((a[9:] for a in sys.argv if a.startswith("--direct=")),2.4))
# Front uprights and hubs: the stock spindle nodes run at 2.0 to 2.7.
SUSP=lambda g:g.startswith(('upright','hub'))
limit={k:min(1,(DIRECT if groupof[k] in STRUCT else 2.5 if SUSP(groupof[k]) else 1.80)/float(np.linalg.eigvalsh(t)[-1])) for k,t in tensor.items()}
print('directional limit: scaled structure nodes',sum(1 for k,f in limit.items() if f<.999 and groupof[k] in STRUCT),
      'other',sum(1 for k,f in limit.items() if f<.999 and groupof[k] not in STRUCT))
for a,b,o in j['beams'][1:]:
    if 'beamType' in o:continue
    factor=min(limit[a],limit[b])
    o['beamSpring']*=factor
    o['beamDamp']*=factor
# Aero (topspeed.lua, round 6): tyres had no dragCoef, BeamNG then treats every tyre
# triangle as a flat plate (100). Coast-down 159 to 92 km/h gave CdA 2.11 m2 and
# 163 km/h top speed. With stock tyre drag (5): CdA 1.02 m2, 196 km/h. Period figures
# say 109 to 115 mph, so the body share is raised to about CdA 1.36 m2.
# Round 10: with the factory net torque (488 Nm, 190 hp) the body share is
# lowered to about CdA 1.16 m2 (estimate from cw 0.52 and 2.37 m2: 1.23 m2).
# 0-60 mph 11.2 s, 0-100 mph 38.8 s, quarter mile 18.3 s at 77 mph (period
# tests: 10.9 to 13.2 s, see 02_Fahreigenschaften), 181 km/h after 80 s.
AERO=float(next((a[7:] for a in sys.argv if a.startswith('--aero=')),1.15))
for tri in j['triangles'][1:]:
    if tri[-1].get('dragCoef'):tri[-1]['dragCoef']=round(tri[-1]['dragCoef']*AERO,3)
assert not set(parts)-{'eld76_'+n for n in assigned}-{'eld76_'+n for n in omitted},set(parts)-{'eld76_'+n for n in assigned}
for gs in assigned.values():
    for g in gs:assert g in groups or g.startswith(('rim','tyre')) or g=='prop',g
# Round 10: materials whose definition changed get new names, because the game
# keeps a material for the whole session once loaded (assets.py renames the
# DAE and main.materials.json). The JBeam must name them the same way even if
# it is built without --assets.
RENAME={'eld76_glass_int':'eld76_r10glass_int','eld76_glass':'eld76_r10glass','eld76_chrome':'eld76_r10chrome',
        'eld76_lr78':'eld76_r11lr78','eld76_leather':'eld76_r12leather',
        'eld76_dashboard':'eld76_r12dashpad','eld76_carpet':'eld76_r12carpet','eld76_welt':'eld76_r13welt'}
for row in j['flexbodies'][1:]:
    if len(row)>3 and isinstance(row[3],dict) and row[3].get('deformMaterialBase') in RENAME:
        row[3]['deformMaterialBase']=RENAME[row[3]['deformMaterialBase']]
sys.path.insert(0,str(root))
import paints
options.update(paints.options(j['slots2']))
write(out/(car+'.jbeam'),{car:j,**options})
write(out/'info.json',{'Name':'Eldorado Convertible 1976','Brand':'Cadillac','Type':'Car','Body Style':'Convertible',
                       'Country':'United States','Region':'northAmerica','Derby Class':'Full-Size Car','Author':'Alex Riedel',
                       'Description':'Cadillac Eldorado Convertible 1976, 500 cu in V8, THM 425, front-wheel drive.',
                       'Years':{'min':1976,'max':1976},'default_pc':'L67','paints':paints.info(),
                       **paints.defaults})
write(out/'L67.pc',{'format':2,'model':car,'parts':{},'vars':{}})
# Performance from accel.lua and topspeed.lua (round 10), power and torque as
# the factory net rating. Power in the game's unit (PS) like the stock files.
write(out/'info_L67.json',{'Configuration':'L67 500 V8, THM 425','Transmission':'Automatic','Drivetrain':'FWD',
                           'Fuel Type':'Gasoline','Config Type':'Factory','Weight':2350,'Induction Type':'NA',
                           'Propulsion':'ICE','Power':193,'Torque':488,'PowerPeakRPM':'3600','TorquePeakRPM':'2000',
                           '0-60 mph':11.2,'0-100 km/h':12.0,'0-100 mph':38.8,'Top Speed':50.3,
                           **paints.defaults})
for name in ('default.jpg','L67.jpg'):
    if (root/'vorschau.jpg').exists():shutil.copyfile(root/'vorschau.jpg',out/name)
write(root/'mapping.json',{'flexbodies':assigned,'omitted':omitted})
lua=out/'lua/controller'
lua.mkdir(parents=True,exist_ok=True)
shutil.copyfile(root/'eld76Motion.lua',lua/'eld76Motion.lua')
static=sum(mass.values())+144
print(len(xyz),'nodes before wheels,',len(links),'beams,',len(assigned),'meshes, dry',round(static,2))
if '--assets' in sys.argv:
    exec((root/'assets.py').read_text())

# Static barrier, test profile only. Never include it in the vehicle package.
wall=out.parent/'eld76_wall'
wall.mkdir(exist_ok=True)
fixture={'slotType':'main','information':{'name':'L67 impact rig'},
         'refNodes':[['ref:','back:','left:','up:'],['w0','w1','w2','w3']],
         'nodes':[['id','posX','posY','posZ'],dict(fixed=True,nodeWeight=200,collision=True)],
         'beams':[['id1:','id2:'],dict(beamSpring=1000000,beamDamp=120,beamDeform=200000,beamStrength=500000)],
         'triangles':[['id1:','id2:','id3:']]}
for i,pt in enumerate([(0,0,0),(0,1,0),(1,0,0),(0,0,1)]):fixture['nodes'].append(['w'+str(i),*pt])
for i in range(-6,7):
    for z in range(5):
        key=f'p{i+6}_{z}'
        fixture['nodes'].append([key,i*.5,0,z*.5-.05])
        fixture['beams'].append(['w1',key])
        if i>-6 and z>0:
            a,b,c=f'p{i+5}_{z-1}',f'p{i+5}_{z}',f'p{i+6}_{z-1}'
            fixture['triangles'].extend([[a,b,key],[a,key,c]])
for a,b in combinations(range(4),2):fixture['beams'].append(['w'+str(a),'w'+str(b)])
write(wall/'eld76_wall.jbeam',{'eld76_wall':fixture})
# Fixed bump across the lane for rough.lua: 80 mm high, 300 mm ramps (15°),
# 300 mm crown. A 100 mm bump with 150 mm ramps acted like a kerb: every car
# tore its engine mounts at 60 km/h.
bump=out.parent/'eld76_bump'
bump.mkdir(exist_ok=True)
rig={'slotType':'main','information':{'name':'L67 bump rig'},
     'refNodes':[['ref:','back:','left:','up:'],['k0','k1','k2','k3']],
     'nodes':[['id','posX','posY','posZ'],dict(fixed=True,nodeWeight=200,collision=True,nodeMaterial='|NM_ASPHALT',frictionCoef=1)],
     'beams':[['id1:','id2:'],dict(beamSpring=1000000,beamDamp=120,beamDeform=1e9,beamStrength=1e9)],
     'triangles':[['id1:','id2:','id3:']]}
# spawnObject2 places k0 at its spawn point. Keep all four reference nodes
# below the road, and spawn at -1.3 m in rough.lua and ramp.lua.
for i,pt in enumerate([(0,0,-1.3),(0,1,-1.3),(1,0,-1.3),(0,0,-.3)]):rig['nodes'].append(['k'+str(i),*pt])
profile=[(-.45,0),(-.15,.08),(.15,.08),(.45,0)]
for i in range(13):
    for c,(y,z) in enumerate(profile):
        rig['nodes'].append([f'q{i}_{c}',i*.5-3,y,z])
        rig['beams'].append(['k0',f'q{i}_{c}'])
        if i and c:
            # Wound so that the normals face up and outward.
            a,b,d,e=f'q{i-1}_{c-1}',f'q{i}_{c-1}',f'q{i}_{c}',f'q{i-1}_{c}'
            rig['triangles'].extend([[a,b,d],[a,d,e]])
for a,b in combinations(range(4),2):rig['beams'].append(['k'+str(a),'k'+str(b)])
write(bump/'eld76_bump.jbeam',{'eld76_bump':rig})
# One wheel only, 1:10 grade, long flat to stop on. Test profile only.
ramp=out.parent/'eld76_ramp'
ramp.mkdir(exist_ok=True)
rig['information']['name']='L67 articulation ramp'
for row in rig['nodes'][6:]:
    i,c=map(int,row[0][1:].split('_'))
    row[1:]=[.46+.06*i,*[(-6.5,.16),(-5.3,.16),(-4.3,.16),(-2.7,0)][c]]
write(ramp/'eld76_ramp.jbeam',{'eld76_ramp':rig})
# Round 13: one-sided hill under the right wheels only (hill.lua), 250 mm
# high, 1.2 m ramps, 0.8 m crown, gentle inner flank under the floor.
hill=out.parent/'eld76_hill'
hill.mkdir(exist_ok=True)
rig['information']['name']='L67 roadside hill'
rig['nodes']=rig['nodes'][:6]
rig['beams']=rig['beams'][:2]+[['k'+str(a),'k'+str(b)] for a,b in combinations(range(4),2)]
rig['triangles']=rig['triangles'][:1]
for i,(x,gx) in enumerate([(-2.0,0),(-1.5,1),(-.55,1),(-.05,0)]):
    for c,(y,fy) in enumerate([(-1.6,0),(-.4,1),(.4,1),(1.6,0)]):
        rig['nodes'].append([f'q{i}_{c}',x,y,.25*gx*fy])
        rig['beams'].append(['k0',f'q{i}_{c}'])
        if i and c:
            a,b,d,e=f'q{i-1}_{c-1}',f'q{i}_{c-1}',f'q{i}_{c}',f'q{i-1}_{c}'
            rig['triangles'].extend([[a,b,d],[a,d,e]])
write(hill/'eld76_hill.jbeam',{'eld76_hill':rig})
# Round 13: inclined planes for lockstart.lua, 60 x 60 m on a 2 m grid,
# rising towards -y. A full-lock circle must stay on the plane.
for grade in (0,15,25):
    slope=out.parent/f'eld76_slope{grade}'
    slope.mkdir(exist_ok=True)
    rig['information']['name']=f'L67 slope {grade} %'
    rig['nodes']=rig['nodes'][:6]
    rig['beams']=rig['beams'][:2]+[['k'+str(a),'k'+str(b)] for a,b in combinations(range(4),2)]
    rig['triangles']=rig['triangles'][:1]
    n=31
    for i in range(n):
        for c in range(n):
            x,y=2.*i-30,2.*c-30
            rig['nodes'].append([f'q{i}_{c}',x,y,grade/100*(30-y)])
            if (i+c)%3==0:rig['beams'].append(['k0',f'q{i}_{c}'])
            if i and c:
                a,b,d,e=f'q{i-1}_{c-1}',f'q{i}_{c-1}',f'q{i}_{c}',f'q{i-1}_{c}'
                rig['triangles'].extend([[a,b,d],[a,d,e]])
    write(slope/f'eld76_slope{grade}.jbeam',{f'eld76_slope{grade}':rig})
