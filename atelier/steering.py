"""Front steer, parallel pitman and idler arms. See GM Fig. 9-101."""
def joint(p,r=20):
    turn(cast,p,Z,[(-19,.59*r),(-13,r),(4,r),(9,.87*r)],16)
    turn(T,p,Z,[(8,.77*r),(11,r),(16,r),(22,.6*r),(25,.54*r)],16)
    turn(S,p,Z,[(19,9),(54,7)],12)
    bolt(p+46*Z,Z,11)
    turn('brass',p,-Z,[(19,4),(24,3),(26,4)],6)
def forged(pts):
    loft(cast,[[(x+dx*r,y,z+dz*h) for dx,dz in [(-1,-.62),(-.7,-1),(.7,-1),(1,-.62),(1,.62),(.7,1),(-.7,1),(-1,.62)]] for x,y,z,r,h in pts])
begin('saginaw_gear',6)
pin=datum('steering_input',(306,-1967,417))
worm=V((.15,1,.25)).normalized()
turn(cast,pin,worm,[(-211,38),(-207,48),(-192,51),(-52,51),(-49,54),(-39,54),(-32,42),(-21,37),(-17,25),(0,23)])
turn(cast,(265,-2060,326),Z,[(-8,37),(6,42),(79,56),(117,52),(120,60),(132,60),(139,46),(142,32)])
turn(alu,(265,-2060,468),Z,[(0,42),(5,42),(8,21)])
ringbolts((265,-2060,458),Z,X,Y,49,4,8)
bolt((265,-2060,477),Z,10)
for y,z in [(-2118,369),(-2070,352),(-2008,379)]:
    turn(cast,(310,y,z),X,[(-15,25),(17,24),(62,19)])
    bolt((371,y,z),X,10)
done()
begin('steering_shaft',6,pin,worm)
coupler=pin+worm*32
turn(S,pin,worm,[(-5,17),(14,17),(17,37),(23,37),(24,18),(43,18),(45,38),(51,38),(54,16),(101,15)])
turn(T,coupler,worm,[(-9,41),(12,41)])
for j in (-1,1):
    bolt(coupler+X*j*28+worm*18,worm,8)
    bolt(coupler+Z*j*27-worm*9,-worm,8)
done()
B=globals().get('bodyp',lambda p:V(p))      # body fit from fit.py: firewall and column follow the body
shaft=[datum('shaft_coupler',pin+worm*96),datum('shaft_lower',(441,-1680,535)),datum('shaft_upper',B((403,-915,783))),datum('shaft_hub',B((403,-418,885)))]
for i,(a,b) in enumerate(zip(shaft,shaft[1:])):
    u=(b-a).normalized();d=(b-a).length
    begin('steering_segment_'+str(i),6,a,u)
    turn(S,a,u,[(0,14),(d,14)],16)
    turn(cast,a,u,[(d*.27,17),(d*.29,20),(d*.64,20),(d*.66,17)],16)
    if i<2:
        for axis in (X,Z):
            turn(alu,b,axis,[(-26,12),(-21,14),(-15,10),(15,10),(21,14),(26,12)],12)
        for side in (-1,1):
            tube(cast,[b-44*u,b-23*u+side*X*17,b+side*X*19],[14,11,11])
    done()
begin('column_seal',4)
# Firewall grommet where the intermediate shaft passes into the cabin.
u=(shaft[2]-shaft[1]).normalized()
seal=shaft[1]+u*((-1068-shaft[1].y)/u.y)
turn(T,seal,u,[(-34,16),(-27,24),(-15,33),(-6,42),(-2,47),(2,47),(5,41),(9,28),(13,17)],24)
lathe(G,seal,u,[(-1,47),(-1,58),(2,58),(2,47)],32)
for w in seq(0,tau,4)[:-1]:bolt(seal+52*(u.orthogonal().normalized()*cos(w)+u.cross(u.orthogonal().normalized())*sin(w))+2*u,u,4)
done()
begin('ps_reservoir',4)
turn('enamel',(295,-2096,550),Y,[(0,60),(6,68),(81,68),(88,62)])
turn('enamel',(299,-2052,574),Z,[(0,38),(52,36),(74,23),(87,21)])
turn(S,(299,-2052,661),Z,[(0,29),(6,30),(10,22)])
done()
begin('ps_plumbing',4)
# Pump, Hydro-Boost, gear, return with crimp collars at the ends.
# Pressure line crosses over the steering shaft, the booster return runs below it.
for route in [[(333,-2029,586),(380,-2052,613),(452,-2011,604),(481,-1760,627),(479,-1293,682),(476,-1250,762),(408,-1180,768),(347,-1128,758)],
              [(354,-1124,672),(430,-1140,655),(500,-1200,650),(520,-1329,640),(463,-1756,587),(403,-1957,524),(341,-2020,490),(318,-2020,454)],
              [(317,-2050,462),(357,-2062,496),(367,-2014,516),(345,-2008,552)]]:
    path=spline(route)
    tube(T,path,7.5,10)
    for p,u in [(path[0],(path[1]-path[0]).normalized()),(path[-1],(path[-2]-path[-1]).normalized())]:
        turn('brass',p,u,[(-7,11),(8,11)],6)
        turn(alu,p,u,[(8,9),(11,10),(28,10),(32,9)],10)
done()
for s,side in sides:
    base=datum('sector_'+side,(265*s,-2060,317))
    end=datum('drag_'+side,(265*s,-1905,317))
    if s<0:
        begin('idler_bracket',6)
        turn(cast,base,Z,[(0,25),(27,34),(93,34),(102,28)])
        for y in (-37,37):
            tube(cast,[base+Z*77,base+V((-55,y*.65,65)),base+V((-129,y,39))],[26,22,17])
            bolt(base+V((-129,y,39)),-X,11)
        done()
    begin('pitman_arm' if s==1 else 'idler_arm',6,base,Z)
    forged([(s*x,y,z,w,h) for x,y,z,w,h in [(265,-2060,308,31,16),(267,-2039,308,28,16),(273,-1988,304,18,14),(271,-1953,299,16,12),(265,-1905,295,21,12)]])
    turn(cast,base,Z,[(-27,29),(-25,35),(6,35),(12,31)])
    bolt(base-27*Z,-Z,17)
    turn(cast,end,Z,[(-34,18),(-32,25),(-12,25),(-9,19)])
    done()
    rod_in=datum('tie_in_'+side,(s*405,-1826,327))
    rod_out=datum('tie_out_'+side,(s*702,-1866,327))
    begin('tierod_'+side,6,rod_in,Z)
    u=(rod_out-rod_in).normalized()
    turn(cast,rod_in,u,[(11,13),(36,11),(63,10),(246,10),(279,12),(291,14)],16)
    turn(alu,rod_in,u,[(83,14),(86,16),(208,16),(211,14)],16)
    for d in (100,194):
        p=rod_in+d*u
        lathe(cast,p,u,[(-9,15),(-9,20),(9,20),(9,15)],16)
        turn(cast,p-Z*19,Y,[(-16,10),(16,10)],8)
        bolt(p-Z*19-16*Y,-Y,8)
    for p in (rod_in,rod_out):joint(p)
    done()
    hub=points['cv_'+side]
    begin('steering_arm_'+side,6,hub,Z)
    forged([(s*x,y,z,w,h) for x,y,z,w,h in [(702,-1866,361,19,10),(688,-1836,364,17,11),(698,-1793,369,16,13),(706,-1775,373,18,16),(712,-1760,376,17,18)]])
    turn(cast,rod_out,Z,[(23,20),(27,24),(40,24),(46,20)])
    done()
    for k,z,x in [('upper',486,465),('lower',238,365)]:
        if k=='lower':x=460
        datum(k+'_ball_'+side,(668*s,F,z))
        for tag,i in [('fore',-1),('aft',1)]:datum(k+'_'+tag+'_'+side,(s*(365 if i<0 and k=='lower' else x),F+190*i,z+18))
begin('drag_link',6)
path=[(405,-1826,361),(362,-1846,353),(326,-1886,329),(265,-1905,321),(214,-1914,318),(170,-1922,317)]
tube(cast,spline([(-x,y,z) for x,y,z in path]+list(reversed(path))),15,12)
for s,side in sides:
    turn(cast,points['tie_in_'+side],Z,[(24,20),(26,25),(42,25),(45,21)],16)
    p=V(points['drag_'+side])
    turn(cast,p,Z,[(-10,22),(11,23),(19,16)],16)
    bolt(p-33*Z,-Z,12)
    turn(S,p,Z,[(-35,10),(18,10)],12)
    turn(T,p,Z,[(-14,21),(-8,24),(-4,20)],16)
anchor=datum('damper_moving',(-185,-1930,248))
tube(cast,[anchor,anchor+Z*42,(-185,-1920,318)],[15,11,16])
done()
mount=datum('damper_fixed',(178,-1989,248))
begin('stabilizer_bracket',6)
tube(cast,[mount,(175,-2033,238),(174,-2047,233)],[15,17,22])
done()
for name,p,d in [('steering_damper',mount,anchor-mount),('steering_damper_rod',anchor,mount-anchor)]:
    begin(name,6,p,Z)
    lathe(cast,p,Z,[(-14,13),(-14,21),(14,21),(14,13)],16)
    turn(T,p,Z,[(-16,13),(16,13)],14)
    bolt(p-Z*16,-Z,10)
    if name.endswith('_rod'):turn(C,p,d.normalized(),[(12,8),(230,8)],12)
    else:turn(cast,p,d.normalized(),[(14,14),(26,23),(32,25),(224,25),(229,27),(233,27),(236,18)],20)
    done()
# Remaining suspension stations of the first parametric model, moved to the current axle datum.
FZ=globals().get('frame_dz',lambda y,z=0:0.)
def fr(p):return [p[0],p[1],round(p[2]+1000*FZ(p[1]/1000,p[2]/1000),1)]
for s,side in sides:
    points.update({'front_damper_low_'+side:[582*s,-1601,254],'front_damper_high_'+side:[502*s,-1577,701],
                   'torsion_front_'+side:[460*s,-1556,253],'torsion_rear_'+side:fr([405*s,-184,249]),
                   'rear_upper_axle_'+side:[397*s,1497,426],'rear_upper_frame_'+side:fr([187*s,797,355]),
                   'rear_lower_axle_'+side:[597*s,1497,308],'rear_lower_frame_'+side:fr([621*s,797,237]),
                   'rear_spring_low_'+side:[462*s,1497,411],'rear_spring_high_'+side:fr([462*s,1497,689]),
                   'rear_damper_low_'+side:[617*s,1579,304],'rear_damper_high_'+side:fr([382*s,1678,710])})
layout=dict(units='mm',axes=['driver','rear','up'],status='estimated packaging, not factory hardpoints',points=points,
            references=['GM 7-115','GM 3-71','GM 9-101','GM 3-40','underbody photos 01, 12'],
            drive=['converter','chain','THM425','final_drive','open_diff','tripod','shaft','outer_cv','front_hub'],
            forward=[2.48,1.48,1.0],final_ratio=2.73,steering_ratio=[20,16])
(root/'hardpoints.json').write_text(json.dumps(layout,indent=2))
sc.name='Eldorado | Riedel 47 | UPP'
