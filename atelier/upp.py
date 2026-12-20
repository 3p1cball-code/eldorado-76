"""L67 front package. Layout: GM 7-115, 3-71, 9-101; dimensions fitted in mm."""
X,Y,Z=V((1,0,0)),V((0,1,0)),V((0,0,1))
F=-1711
sides=((1,'L'),(-1,'R'))
cast='cast_iron';alu='cast_alloy';blue='cadillac_blue'
shade(cast,B,(.086,.092,.098),.51,.59)
shade(alu,S,(.335,.351,.348),.44,.72)
shade(blue,E,(.026,.092,.171),.305,.48)
points={}
def datum(k,p):
    points[k]=list(p)
    return V(p)
def remove(*names):
    for n in names:bpy.data.objects.remove(obj(n),do_unlink=True)
def begin(n,group=4,p=None,axis=None):
    geo(n,group,mm(p) if p is not None else None,list(V(axis).normalized()) if axis is not None else None)
def done():
    ob=finish()
    ob['source']='L67 | UPP study'
    return ob
def turn(k,p,a,stations,n=24):
    tube(k,[V(p)+V(a)*d for d,r in stations],[r for d,r in stations],n)
def bolt(p,d=Z,r=8):
    turn(S,p,d,[(-2,r*1.25),(1.6,r*1.25)],10)
    turn(G,p,d,[(1,r),(r*.8,r),(r*.97,r*.82)],6)
def ringbolts(p,a,u,v,r,n,size=8):
    for w in seq(0,tau,n)[:-1]:bolt(V(p)+r*(u*cos(w)+v*sin(w)),a,size)
def rounded(x,y,z,a,b,r):
    return [(x+sx*(a-r)+r*cos(t),y+sy*(b-r)+r*sin(t),z)
            for i,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1)))
            for t in seq(i*pi/2,(i+1)*pi/2,4)]
def drop_islands(n,ids):
    ob=obj(n);me=ob.data
    delete={v for i,faces in enumerate(comps(me)) if i in ids for j in faces for v in me.polygons[j].vertices}
    bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.index in delete],context='VERTS')
    bm.to_mesh(me);bm.free();me.update()
remove('transaxle','steering_linkage','tierod_L','tierod_R','halfshaft_L','halfshaft_R')
def cradle(i,me,faces,verts):
    for v in verts:
        p=me.vertices[v].co
        if i==7:p.y-=.234
        if i in (0,1,14,25,36,47):
            w=smooth((.5-abs(p.y+1.79))/.36)
            p.x+=math.copysign(.073*w,p.x);p.z-=w*(.097+.029*mix((p.z-.244)/.108))
split('frame',cradle)
drop_islands('frame',{14,25,36,47})
# Frame, brackets and mount caps in black chassis paint (underbody photos 01, 12); rubber pucks stay.
shade('chassis',K,(.011,.011,.012),.48,.05)
me=obj('frame').data
black=slot(me,'chassis')
for f in me.polygons:
    if me.materials[f.material_index].name in (mat(B).name,mat(S).name):f.material_index=black
def castings(i,me,faces,verts):
    for j in verts:
        p=me.vertices[j].co
        if i==10:p.z+=(.063+.069*smooth((p.x-.012)/.096))*mix((.616-p.z)/.258)
        if i==14:p.z+=.076*mix((.59-p.z)/.145)
        if i in (14,15):p.y+=.043*smooth((-p.y-1.91)/.106)
        if i in (2,3,4,5):p.z+=.092*smooth((.59-p.z)/.16)
        if i in (20,27):p.y-=.135
split('engine_500',castings)
drop_islands('engine_500',{11,20})
drop_islands('exhaust',{3})
begin('downpipe_L',5)
# The THM 425 case fills the space inboard of the LH rail, so the pipe runs outboard and under the rail.
# Over the body mount, down behind the wheelhouse, under the rail and the No. 2 crossmember.
pipe=spline([(340,-1401,521),(400,-1385,505),(455,-1320,455),(492,-1230,425),(515,-1158,405),(565,-1153,372),(580,-1150,300),(580,-1150,235),(563,-1148,178),(505,-1136,168),(450,-1060,165),(360,-960,170),(267,-846,186),(121,-660,187)])
tube(G,pipe,27,14)
for k,r in ((4,40),(len(pipe)-12,36)):
    u=(pipe[k+1]-pipe[k-1]).normalized()
    turn(cast,pipe[k],u,[(-6,r),(5,r)])
    for w in (0,pi):
        v=u.orthogonal().normalized();v=v*cos(w)+u.cross(v)*sin(w)
        bolt(pipe[k]+v*(r-6)-u*6,-u,6)
done()
# Alex's 19 Dec edit, baked in world space so the flexbody origin stays at zero.
obj('downpipe_L').data.transform(Matrix.Translation((0,0,.057628244161605835)))
def relocate_engine(i,me,faces,verts):
    for j in verts:
        p=me.vertices[j].co
        if i in (36,37,11):p.x-=.124
        if i in (9,33):p.x+=.119;p.y+=.078
        if i==25:p.y-=.043*mix((p.y+2.169)/.135);p.z+=.020
split('enginebay',relocate_engine)
drop_islands('enginebay',{28})
raise_mesh('aircleaner',lambda x,y,z:(x-49*smooth((x-401)/148),y,z))
for s,side in sides:
    raise_mesh('controlarm_F_lower_'+side,lambda x,y,z:(x+s*95*smooth((y+1711)/135)*smooth((547-abs(x))/122),y,z))
    raise_mesh('torsionbar_'+side,lambda x,y,z:(x+s*55*smooth((-y-1080)/366),y,z))
    raise_mesh('endlink_F'+side,lambda x,y,z:(x,y-49,238+(z-240)*.35))
raise_mesh('swaybar_F',lambda x,y,z:(x,y-49*smooth((abs(x)-532)/114)-84*smooth((496-abs(x))/178),z))
begin('sump_500')
# Shallow bridge over the long RH output and deep rear sump.
loft(blue,[rounded(x,y,z,a,b,r) for x,y,z,a,b,r in [
    (-45,-1707,430,111,312,29),(-45,-1707,422,111,312,29),(-45,-1707,419,105,305,24),
    (-40,-1503,399,98,96,22),(-39,-1501,267,95,89,27),(-39,-1501,251,87,79,36)]])
turn(S,(-58,-1470,251),-Z,[(-3,18),(3,18),(6,13)],16)
bolt((-58,-1470,245),-Z,12)
for x in (-151,61):
    for y in range(-1980,-1400,72):bolt((x,y,416),-Z,6)
done()
begin('starter_500')
turn(cast,(-224,-1600,361),Y,[(0,42),(7,55),(36,55),(40,53),(179,53),(183,56),(210,56),(225,42),(249,23)])
turn(alu,(-236,-1565,428),Y,[(0,25),(5,30),(116,30),(119,24)])
tube(K,spline([(-236,-1566,428),(-262,-1634,455),(-306,-1800,423),(-336,-1987,506)]),7)
done()
# Shaft axes parallel to the crankshaft. Housing opens towards the chain cover.
crank=datum('turbine',(0,-1154,505))
input425=datum('input425',(265,-1154,349))
begin('bellhousing')
lathe(alu,crank,Y,[(-222,188),(-222,204),(-212,204),(-207,189),(-174,187),(-112,178),(-82,148),(-62,102),(-40,95),(-40,39),(-53,39),(-75,97),(-95,135),(-120,164),(-177,177),(-214,178)],44)
ringbolts(crank-212*Y,Y,X,Z,194,12,7)
for t in seq(0,tau,12)[:-1]:
    v=cos(t)*X+sin(t)*Z
    tube(alu,[crank+y*Y+r*v for y,r in [(-213,192),(-160,185),(-114,176),(-64,101)]],[6,5,4,3],6)
done()
begin('torque_converter',4,crank,Y)
# Flat front cover with drive lugs, torus, pump hub into the case, turbine shaft to the drive sprocket.
turn(blue,crank,Y,[(-216,30),(-215,95),(-213,122),(-207,140),(-197,150),(-184,154),(-170,152),(-154,146),(-138,134),(-123,116),(-112,94),(-105,68),(-101,44),(-99,32),(-60,30),(-56,24),(-3,22)],48)
lathe(S,crank-183*Y,Y,[(-4,152),(-2,156),(2,156),(4,152)],48)
for w in seq(0,tau,3)[:-1]:
    v=X*cos(w)+Z*sin(w)
    turn(cast,crank+118*v,-Y,[(213,13),(222,13),(224,11)],12)
    bolt(crank+118*v-224*Y,-Y,6)
done()
begin('transaxle')
lathe(alu,input425,Y,[(-464,42),(-464,83),(-452,83),(-451,76),(-400,81),(-369,99),(-320,107),(-146,112),(-121,121),(-60,121),(-53,129),(-37,129),(-37,31),(-58,31),(-58,108),(-120,109),(-150,101),(-317,96),(-378,83),(-390,70),(-450,60),(-450,42)],36)
for y,r in [(-439,80),(-365,101),(-314,108),(-239,109),(-153,113),(-77,122)]:
    lathe(alu,input425+Y*y,Y,[(-5,r-3),(-4,r+6),(3,r+6),(6,r-3)],32)
for t in seq(0,pi,9):
    v=X*cos(t)+Z*sin(t)
    tube(alu,[input425+y*Y+r*v for y,r in [(-447,75),(-366,100),(-312,106),(-165,111),(-117,120),(-41,121)]],4,6)
ringbolts(input425-452*Y,Y,X,Z,73,8)
done()
begin('thm425_pan')
loft(alu,[rounded(254,-1370,z,a,b,r) for z,a,b,r in [(316,98,148,34),(263,138,178,32),(234,139,179,30),(232,151,192,32),(220,151,192,32)]])
loft(blue,[rounded(254,-1370,z,a,b,r) for z,a,b,r in [(220,151,192,32),(215,151,192,32),(214,137,176,26),(185,130,171,29),(179,124,165,32)]])
loft(blue,[rounded(246,-1343,z,a,b,18) for z,a,b in [(181,78,104),(174,73,99),(172,68,95)]])
for sign in (-1,1):
    for i in range(-2,3):bolt((254+sign*143,-1370+70*i,215),-Z,7)
    for i in range(-1,2):bolt((254+96*i,-1370+sign*184,215),-Z,7)
done()
# Section 7-115: turbine drives the chain, then the planetary gearbox.
across=(input425-crank).normalized();normal=Y.cross(across)
def race(r):
    return [c+r*(cos(t)*normal+sin(t)*across) for c,a in [(input425,0),(crank,pi)] for t in seq(a,a+pi,24)]
begin('chain_cover')
grid(alu,[[p+y*Y for p in race(r)] for y,r in [(-44,112),(-42,119),(-35,119),(-34,105),(24,105),(32,98),(32,92),(21,97),(-44,97)]],True,True)
loft(blue,[[p+y*Y for p in race(r)] for y,r in [(31,99),(38,99),(43,91)]])
for p in race(113)[::4]:bolt(p-35*Y,Y,6)
for p in (crank,input425):
    turn(alu,p,Y,[(42,67),(46,65),(56,48),(58,38)])
    ringbolts(p+46*Y,Y,X,Z,56,6,6)
done()
for label,p in [('drive',crank),('driven',input425)]:
    begin('sprocket_'+label,4,p,Y)
    turn(cast,p,Y,[(-53,27),(-20,31),(-18,77),(18,77),(19,31),(27,27)],44)
    lathe(S,p,Y,[(-21,62),(-21,80),(21,80),(21,62),(18,61),(18,73),(-18,73),(-18,61)],40)
    ringbolts(p+18*Y,Y,X,Z,46,8,6)
    done()
begin('morse_chain')
for k in range(5):
    grid(G if k%2 else S,[[p+y*Y for p in race(r)] for y,r in [(-24+10*k,80),(-24+10*k,91),(-16+10*k,91),(-16+10*k,80)]],True,True)
pins=[]
for i,(c,b) in enumerate([(crank,input425),(input425,crank)]):
    pins.extend(c.lerp(b,t)+normal*(85 if i==0 else -85) for t in seq(0,1,20)[:-1])
    pins.extend(b+85*(normal*cos(t)+across*sin(t)) for t in seq(i*pi,(i+1)*pi,17)[:-1])
for i,p in enumerate(pins):
    turn(cast,p,Y,[(-26,3.8),(26,3.8),(29,3.4)],10)
    a=pins[i-1];axis=(p-a).normalized();v=axis.cross(Y)
    # Stagger the outer guide plates; pitch is illustrative.
    contour=[(a if j==0 else p)+6*(axis*cos(t)+v*sin(t)) for j in (0,1)
             for t in seq(pi/2+j*pi,pi*1.5+j*pi,5)]
    loft(alu if i%2 else G,[[q+Y*(y+2*(i%2)) for q in contour] for y in (23,25)])
done()
diff=datum('differential',(222,F,365))
begin('final_drive')
turn(cast,diff,X,[(-150,47),(-140,58),(-105,70),(-76,101),(-48,113),(35,119),(74,109),(101,76),(111,57),(135,55)],36)
turn(alu,(265,F,349),Y,[(0,90),(64,78),(81,77),(83,83),(93,83)])
loft(blue,[rounded(222,F,z,a,b,r) for z,a,b,r in [(325,114,127,72),(312,114,127,72),(309,101,114,65),(269,95,108,58),(248,79,92,55),(237,52,61,45)]])
for p in rounded(222,F,312,108,121,68)[::2]:bolt(p,-Z,7)
for sign in (-1,1):
    turn(alu,diff,sign*X,[(112,50),(134,52),(138,58),(147,58),(148,43)])
    ringbolts(diff+147*sign*X,sign*X,Y,Z,50,6,6)
done()
begin('extension_R',4,diff,X)
turn(S,diff,-X,[(138,31),(163,31),(166,25),(464,25),(475,32),(519,32),(523,49),(535,49)])
done()
begin('carrier_R')
lathe(blue,(-261,F,365),X,[(-22,34),(-22,51),(-17,58),(21,58),(25,49),(25,34)],28)
for sign in (-1,1):
    tube(blue,[(-264,F+sign*42,386),(-244,F+sign*74,421),(-169,F+sign*78,459)],[17,21,18])
    bolt((-264,F+sign*55,410),-X,9)
done()
for s,side in sides:
    ax=s*X
    inner=datum('tripod_'+side,(403 if s==1 else -348,F,365))
    outer=datum('cv_'+side,(668*s,F,365))
    remove('knuckle_F'+side,'rotor_F'+side)
    begin('knuckle_F'+side,6,outer,Z)
    lathe(cast,outer,ax,[(20,62),(25,72),(52,72),(60,66),(60,37),(50,37),(44,46),(36,55)],36)
    for sign in (-1,1):
        loft(cast,[[outer+ax*(x+dx*w)+Y*(dy*b)+Z*sign*z for dx,dy in [(-1,-.46),(-.74,-1),(.72,-1),(1,-.6),(1,.6),(.72,1),(-.74,1),(-1,.46)]]
                   for z,x,w,b in [(54,40,16,39),(69,34,19,33),(92,17,20,24),(109,5,21,24),(118,0,23,26)]])
        turn(cast,outer,sign*Z,[(106,24),(110,29),(119,29),(121,26)])
        turn(T,outer,sign*Z,[(119,21),(124,25),(129,21)])
        for i in (-1,1):bolt(outer+42*ax+44*(sign*Z+i*Y),-ax,8)
    done()
    begin('rotor_F'+side,6,(809*s,F,365),ax)
    lathe(cast,outer,ax,[(49,30),(50,36),(62,36),(65,69),(90,69),(97,64),(150,64),(155,54),(155,24),(49,24)],40)
    for d in (62,80):
        lathe(S,outer,ax,[(d,67),(d,138),(d+1,140),(d+7,140),(d+8,137),(d+8,67)],64)
    for w in seq(0,tau,35)[:-1]:  # 35 cooling fins (S. 5-3)
        r=cos(w)*Y+sin(w)*Z;t=ax.cross(r)
        loft(cast,[[outer+ax*d+a*r+t*(b+.07*(a-73)) for a,b in [(73,-2),(136,-2),(136,2),(73,2)]] for d in (70,80)])
    ringbolts(outer+151*ax,ax,Y,Z,63.5,5,10)
    bolt(outer+145*ax,ax,21)
    done()
    # Single piston sliding caliper, Shop Manual Fig. 5-2: housing inboard, fingers outboard, two retainer bolts.
    remove('caliper_F'+side)
    begin('caliper_F'+side,6)
    w0=math.radians(21);rad=cos(w0)*Y+sin(w0)*Z;tan=ax.cross(rad).normalized()
    c=outer+75*ax+118*rad
    def section(d,dr,a,b,n=20):
        return [c+ax*d+rad*(dr+a*cos(t))+tan*(b*sin(t)) for t in seq(0,tau,n)[:-1]]
    # Distances along the axle from the disc mid plane: disc +-13, pads 9 mm, backing plates 3.5 mm.
    turn(cast,c,-ax,[(26,38),(28,47),(33,50),(60,50),(64,46),(67,34)],28)
    loft(cast,[section(d,35,a,b) for d,a,b in [(-42,5,40),(-38,7,46),(38,7,46),(42,5,38)]])
    loft(cast,[section(d,-6,a,b) for d,a,b in [(26,28,38),(28,32,44),(38,32,44),(40,26,36)]])
    for j in (-1,1):
        lug=c-ax*52+tan*j*70-rad*20
        tube(cast,[c-ax*36+tan*j*44,c-ax*46+tan*j*60-rad*12,lug],[15,13,12])
        turn(S,lug,ax,[(-18,9),(26,9)],10);bolt(lug-ax*18,-ax,9)
        turn(T,lug+ax*4,ax,[(0,11),(14,11)],10)
    for d0,d1,k in ((-26,-22.5,S),(-22.5,-13.5,K),(13.5,22.5,K),(22.5,26,S)):
        loft(k,[section(d,-4,a,b,24) for d,a,b in [(d0,22,48),(d1,22,48)]])
    bleed=c-ax*30+rad*44
    turn(S,bleed,rad,[(0,8),(10,8),(12,5),(19,4)],8)
    hose=c-ax*46+rad*30+tan*18
    turn('brass',hose,-ax,[(0,9),(14,9)],6)
    tube(T,spline([hose-ax*14,hose-ax*40+rad*20,hose-ax*58+rad*64]),6.5,10)
    done()
    begin('tripod_'+side,6,inner,ax)
    turn(alu,inner,ax,[(-39,51),(-32,53),(-27,52),(-23,46),(12,49),(22,49),(25,45)])
    for w in seq(0,tau,3)[:-1]:
        offset=35*(cos(w)*Y+sin(w)*Z)
        turn(alu,inner+offset,ax,[(-27,13),(-21,21),(18,21),(23,16)],12)
    ringbolts(inner-32*ax,ax,Y,Z,46,6,6)
    done()
    begin('halfshaft_'+side,6,inner,ax)
    length=(outer-inner).length
    turn(S,inner,ax,[(-9,18),(34,19),(53,16),(length-38,16),(length-27,19),(length+8,19)])
    if s<0:
        turn(T,inner,ax,[(117,28),(121,35),(125,38),(185,38),(190,34),(193,26)])
        for d in (128,178):turn(cast,inner,ax,[(d,39),(d+6,39)])
    done()
    begin('cv_outer_'+side,6,outer,ax)
    turn(alu,outer,ax,[(-26,51),(-25,58),(-19,61),(6,61),(23,57),(39,45),(45,32),(52,27),(131,23),(145,21)])
    for w in seq(0,tau,18)[:-1]:
        v=Y*cos(w)+Z*sin(w)
        tube(cast,[outer+d*ax+22*v for d in (76,140)],2,5)
    done()
    for which,p,a in [('inner',inner,ax),('outer',outer,-ax)]:
        begin('boot_'+which+'_'+side,6,p,a)
        prof=[(14,53),(17,56),(25,56),(28,54)]
        for j in range(5):
            r=52-6*j;d=29+j*14
            prof.extend([(d,r-12),(d+5,r),(d+8,r+.5),(d+11,r-2)])
        prof.extend([(100,19),(105,21),(114,21),(116,19)])
        turn(T,p,a,prof)
        for d,r in [(18,57),(106,22)]:
            lathe(S,p+d*a,a,[(0,r-2),(0,r),(6,r),(6,r-2)],24)
            turn(G,p+(d+3)*a+r*Z,Y,[(-6,4),(6,4)],7)
        done()
run('steering')
