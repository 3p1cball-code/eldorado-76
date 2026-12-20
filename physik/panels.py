"""Bolt-on panels, glazing and the powered top, sampled from the meshes. Executed by build.py
after shell.py and the suspension. Each panel is its own node group so that it can
deform on its own and fall off when its bolts, hinges or latches fail.
"""
omitted={'skirt_RL':'Optional skirt','skirt_RR':'Optional skirt',
         'roof_well_seal':'Canvas flap outside the tack moulding, visible over the deck',
          'skirt_moulding_RL':'Optional skirt','skirt_moulding_RR':'Optional skirt'}

# Split in the game copy only. Each new piece gets a separate vertex table;
# otherwise flexbody mapping may use vertices across the moving seam.
for side in sides:
    for base,new,group in [('rocker_bead','door_bright','door'),('window_binding','quarter_binding','quarterWindow')]:
        source='eld76_'+base+'_'+side
        sub=new+'_'+side
        splits[source]='eld76_'+sub
        parts[splits[source]]=parts[source].copy()
        skin(sub,group+side)
    skin('window_binding_'+side,'window'+side)

def bolt(a,base,n,k,y,f,name=None):
    """Breakable fasteners from node a to its n nearest nodes in base."""
    for b in nearest(a,base,n):beam(a,b,k,90,y,f,breakGroup=name or a+'Bolt')
def flat(rows):return [k for row in rows for k in row if k]
def gk(rows,i,c):
    try:return rows[i][c]
    except IndexError:return None

# ------------------------------------------------------------------ bumpers
for tag,sign,zs,xs,kg in [('F',-1,(.30,.42,.54),(-.84,-.62,-.40,-.20,0,.20,.40,.62,.84),49),
                          ('R',1,(.365,.43),(-.78,-.58,-.38,-.18,0,.18,.38,.58,.78),41)]:
    g='bumper'+tag
    s_=sk('bumper_'+tag)
    face_=[[cast_or(s_.end(x,z,sign),None) for x in xs] for z in zs]
    face_=[[None if p is None else tuple(p) for p in row] for row in face_]
    r=grid(g,face_,kg*.8,2200000,120,16000,76000,drag=40,depth=.10)
    back=[]
    for x in (-.62,-.20,.20,.62):
        front_y=min((p[1] for row in face_ for p in row if p is not None),key=lambda q:-q*sign)
        back.append(node(f'{g}back{len(back)}',(x*1000,(front_y-sign*.15)*1000,(sum(zs)/len(zs))*1000),g,kg*.2/4))
    for a,b in zip(back,back[1:]):beam(a,b,2400000,130,22000,60000)
    for a in back:
        for b in nearest(a,flat(r),4):beam(a,b,2200000,120,20000,52000)
    # Energy absorbers on the frame horns: yield first, then tear out.
    horn='r0' if tag=='F' else 'r13'
    second='r1' if tag=='F' else 'r12'
    hornnodes=[f'{st}{side}{lv}' for st in (horn,second) for side in sides for lv in (0,1)]
    for a in back:
        side='L' if xyz[a][0]>0 else 'R'
        for b in [q for q in hornnodes if q[len(horn) if q.startswith(horn) else len(second)]==side]:
            # Do not let a torn apron tab eject the entire bumper. Separate
            # frame brackets per side, with a yielding stroke before failure.
            if tag=='F':
                beam(a,b,1600000 if abs(xyz[a][0])>.4 else 760000,1900,16500,41000,
                     dampCutoffHz=100,breakGroup=g+'piston'+side)
            else:
                beam(a,b,1900000 if abs(xyz[a][0])>.4 else 900000,260,26000,41000,breakGroup=g+'mount'+side)
    # Upper face row to the upper horn nodes: support at two heights, no tipping axis.
    for a in [k for k in r[-1] if k and abs(xyz[k][0])>.3]:
        side='L' if xyz[a][0]>0 else 'R'
        beam(a,horn+side+'1',700000,120,14000,24000,breakGroup=g+'mount'+side)
    if tag=='F':
        # Compression-only backups to the second rail section, as on the
        # Bluebuck and Moonhawk. They cannot tow a loose bumper by its corners.
        for side,s in sides.items():
            for row,lv in ((1,0),(2,1)):
                a=r[row][7 if s>0 else 1]
                beam(a,second+side+str(lv),401000,150,7600,104000,
                     beamType='|SUPPORT',beamLongBound=6,breakGroup=g+'support'+side)
    skin('bumper_'+tag+(' plate_F' if tag=='F' else ''),g)

# --------------------------------------------------------------------- nose
s_=sk('grille','headlight_L','headlight_R','headlight_glass_L','headlight_glass_R','turnsignal_L','turnsignal_R',
      'parking_optics_L','parking_optics_R')
pts=[[s_.end(x,z,-1) for x in (-.83,-.64,-.44,-.22,0,.22,.44,.64,.83)] for z in (.45,.64,.755)]
# Carry both lamp buckets even where the grill casting stops short.
for i,z in enumerate((.45,.64,.755)):
    for c,x in enumerate((-.83,-.64,-.44,-.22,0,.22,.44,.64,.83)):
        if pts[i][c] is None:pts[i][c]=(x,-2.57,z)
nose=grid('nose',[[None if p is None else tuple(p) for p in row] for row in pts],46,1700000,90,12000,60000,drag=55,depth=.08)
for a in flat(nose):bolt(a,groups['apron'],2,900000,9000,15000)
skin('grille','nose')

# -------------------------------------------------------------------- wings
fender=sk('fender_FL','corner_L','fender_FR','corner_R')
for side,s in sides.items():
    g='wing'+side
    rows=[]
    for y in (-2.76,-2.46,-2.16,-1.86,-1.56,-1.26,-1.02):
        row=[]
        for z in (.42,.62,.82):
            p=fender.side(y,z,s)
            row.append(tuple(p) if p is not None and abs(p[0])>.86 else None)
        for x in (.93,.80):
            p=fender.top(s*x,y,1.3,.7)
            row.append(tuple(p) if p is not None and p[2]>.80 else None)
        rows.append(row)
    r=grid(g,rows,24,1650000,85,9000,129000,drag=8,depth=.08)
    # Bolts: top flange to the apron, front to the radiator support, rear to the cowl and sill.
    for i,row in enumerate(r):
        flange=next(a for a in reversed(row) if a)
        bolt(flange,[k for k in groups['apron'] if k.endswith('b'+side)],2,1100000,9500,15500)
        if row[2]:
            bolt(row[2],[k for k in groups['apron'] if k.endswith('a'+side)],1,670000,9500,17500)
    for a in [k for k in r[0] if k]:bolt(a,groups['apron']+groups['nose'],2,900000,8000,13000)
    for a in [k for k in r[-1] if k]:
        bolt(a,[k for k in shell[0].values()]+[k for k in shell[1].values()],2,1200000,10500,17000)
    skin(f'fender_F{side} corner_{side} sidemarker_{side}',g)
    skin(f'wheelhouse_F{side}','apron')
    skin(f'headlight_{side} headlight_glass_{side} lamp_seals_{side}','nose')
    # Small parts follow one assembly only (hierarchy.py): the signal lens and
    # parking reflectors sit in the bumper, the corner ribs on the fender.
    splits[f'eld76_parking_optics_{side}']=f'eld76_parking_{side}'
    parts[f'eld76_parking_{side}']=parts[f'eld76_parking_optics_{side}'].copy()
    skin(f'turnsignal_{side} parking_{side}','bumperF')
    skin(f'parking_optics_{side}',g)

# --------------------------------------------------------------------- hood
s_=sk('hood')
pts=[[s_.top(x,y,1.3,.6) for x in (-.84,-.42,0,.42,.84)] for y in (-2.55,-2.28,-1.98,-1.68,-1.38,-1.10)]
hood=grid('hood',[[None if p is None else tuple(p) for p in row] for row in pts],42,1500000,70,10000,1e9,drag=12,depth=.07)
assert all(hood[0]) and all(hood[-1]),'missing hood latch or hinge row'
for side,c in (('R',0),('L',4)):
    hinge=pin('hoodHinge'+side,(sides[side]*760,-1010,950),'apron')
    for a in (hood[-1][c],hood[-1][c+(1 if c==0 else -1)],hood[-2][c]):
        if a:beam(a,hinge,2300000,110,30000,70000,breakGroup='hoodHinge'+side)
    # Rests on the fender flanges.
    for row in hood[1:-1]:
        if row[c]:bolt(row[c],groups['wing'+side],2,350000,5500,11000,'hoodRest'+side)
for c,k in ((2,700000),(1,500000),(3,500000)):
    beam(hood[0][c],'core930',k,110,k/40,k/20,breakGroup='hoodLatch')
for c,side in ((0,'R'),(4,'L')):
    bolt(hood[0][c],['apron0a'+side,'apron0b'+side],2,450000,7500,15000,'hoodRest'+side)
skin('hood hood_spear emblem_hood','hood')

# ---------------------------------------------------------------- trunk lid
s_=sk('trunklid')
xs=(-.78,-.39,0,.39,.78)
pts=[[s_.top(x,y,1.3,.6) for x in xs] for y in (1.95,2.17,2.40,2.60)]
pts+=[[s_.end(x*.92,z,1) for x in xs] for z in (.71,.59)]
lid=grid('lid',[[None if p is None else tuple(p) for p in row] for row in pts],30,1500000,70,11000,1e9,drag=10,depth=.07)
for side,c in (('R',1),('L',3)):
    hinge=pin('lidHinge'+side,(sides[side]*520,1830,930),'cabin')
    for a in (lid[0][c],lid[0][c-1 if side=='R' else c+1],lid[1][c]):
        if a:beam(a,hinge,2300000,110,19000,36000,breakGroup='lidHinge'+side)
for a in (lid[-1][2],lid[-1][1],lid[-1][3]):
    if a:beam(a,'c16D2',700000,80,9000,14000,breakGroup='lidLatch')
for side,c in (('R',0),('L',4)):
    for row in lid[1:-1]:
        if row[c]:bolt(row[c],[k for k in groups['cabin'] if k.startswith('c') and k.endswith(side)],1,250000,3500,7000,'lidRest'+side)
skin('trunklid trunk_crest','lid')

# ------------------------------------------------------------- windscreen
s_=sk('windshield')
def halfwidth(y):return .873+(.741-.873)*(y+.95)/.62
# Cast along the screen normal; the glass leans back about 29 degrees.
nrm=np.array((0,-.49,.87))
def zplane(y):return 1.04+(y+.95)*.565
def glasspt(f,y):
    guess=np.array((f*halfwidth(y),y,zplane(y)))
    hit=s_.cast(guess+nrm*.3,-nrm,.6)
    return guess-nrm*.004 if hit is None else hit
pts=[[glasspt(f,y) for f in (-.85,-.42,0,.42,.85)] for y in (-.90,-.64,-.40)]
screen=grid('screen',[[None if p is None else tuple(p) for p in row] for row in pts],30,1160000,70,4600,12100,
            drag=45,glass='screenCrack',depth=.035)
frame_nodes=['apillar0L','apillar1L','apillar0R','apillar1R','header0','header1L','header1R',
             'c1D0L','c1D1L','c1D2','c1D1R','c1D0R']
for i,row in enumerate(screen):
    for c,a in enumerate(row):
        if a:
            for b in nearest(a,frame_nodes,3 if (i in (0,len(screen)-1) or c in (0,len(row)-1)) else 2):
                beam(a,b,1750000,110,5600,13800,deformGroup='screenCrack',deformationTriggerRatio=.013)
glass_skin('windshield','screen','screenCrack')

# Powered links are normal breakable beams. Stroke targets are distances, not
# world positions, so they cannot pin the vehicle in space after a collision.
def window_path(p,t):
    """Side glass into the door or quarter cavity (measured: inner trim at 0.80 to
    0.84 m, outer skin at 0.985 m). The pane leans in about 25 degrees; it tips
    21 degrees upright while its lower edge moves from (0.897, 0.970) to
    (0.930, 0.480). The top ends below the belt at 0.92 m."""
    s=1 if p[0]>0 else -1
    a=math.radians(-21*t);c,sn=math.cos(a),math.sin(a)
    bx,bz=.897+.033*t,.970-.490*t
    dx,dz=s*p[0]-.897,p[2]-.970
    return (s*(bx+c*dx-sn*dz),p[1],bz+sn*dx+c*dz)

def drive(a,b,mode,end,arch=0,stiffness=86000,limit=10600):
    start=xyz[a]
    fixed=xyz[b]
    end=tuple(v*.001 for v in end) if end else None
    rest=math.dist(start,fixed)
    values=[]
    for i in range(41):
        t=i/40
        if mode=='windows':
            p=window_path(start,t)
        elif mode.startswith('door'):
            s=sides[mode[-1]]
            angle=t*1.10
            x,y,z=start
            u,v=x-.919*s,y+.866
            p=(.919*s+u*math.cos(angle)+s*v*math.sin(angle),-.866+v*math.cos(angle)-s*u*math.sin(angle),z)
        else:
            p=[(1-t)*x+t*y for x,y in zip(start,end)]
            p[2]+=arch*math.sin(math.pi*t)
        values.append(round(math.dist(p,fixed)/rest,7))
    beam(a,b,stiffness,155,limit*.8,limit,eldActuator=mode,eldStroke=values,breakGroup=groupof_drive(a,mode))

def groupof_drive(key,mode):
    return (key.split('_')[0] if mode=='windows' else mode)+'Drive'

# -------------------------------------------------------- doors and glass
door_s=sk('door_L','door_R')
ys=(-.87,-.40,.05,.47)
zs=(.38,.58,.78,.94)
for side,s in sides.items():
    g='door'+side
    outer=[[door_s.side(y,z,s) for y in ys] for z in zs]
    inner=[[door_s.cast((s*.3,y,z),(s,0,0),.8) if o is not None else None for y,o in zip(ys,row)] for z,row in zip(zs,outer)]
    for i,row in enumerate(inner):
        for c,p in enumerate(row):
            if p is not None and abs(abs(p[0])-abs(outer[i][c][0]))<.05:row[c]=(outer[i][c][0]-s*.07,p[1],p[2])
    tup=lambda rows:[[None if p is None else tuple(p) for p in row] for row in rows]
    r=grid(g,tup(outer),30,1800000,95,13900,1e9,drag=4)
    ri=grid(g,tup(inner),20,1500000,85,12500,38000,tri=False,prefix=g+'in')
    for c in (0,len(ys)-1):
        for i in range(len(zs)-1):
            edge=(r[i][c],ri[i][c],ri[i+1][c],r[i+1][c])
            if all(edge):quad(*edge,flip=(s>0)==(c==0))
    for i in range(len(zs)):
        for c in range(len(ys)):
            a,b=r[i][c],ri[i][c]
            if a and b:
                beam(a,b,2000000,100,15600,42700)
                for di,dc in ((1,0),(0,1),(-1,0),(0,-1)):
                    q=gk(ri,i+di,c+dc) if 0<=i+di and 0<=c+dc else None
                    if q:beam(a,q,1300000,85,13000,38000)
    for row_i,z in [(0,447),(2,890)]:
        key=pin('hinge'+str(row_i)+side,(s*919,-866,z),'cabin')
        for a in (r[row_i][0],r[row_i+1][0],ri[row_i][0],ri[row_i+1][0]):
            if a:beam(a,key,2890000,144,23000,38600,breakGroup=key+'Pin')
    # Separate striker and motor mounts; break away together if forced open.
    for i in (1,3):
        latch=pin(g+'check'+str(i),(s*593,459,[0,536,0,804][i]),'cabin')
        a=next(k for k in reversed(r[i]) if k)
        drive(a,latch,g,(0,0,0),stiffness=314000,limit=18400)
    # Striker: the closed door rests on the lock pillar. Pulled along on opening.
    rear=[next(k for k in reversed(row) if k) for row in r]
    rear_in=[next((k for k in reversed(row) if k),None) for row in ri]
    for a in [rear[1],rear[2],rear[3],rear_in[2]]:
        for b in (f'c7P1{side}',f'c7P3{side}'):
            if a:drive(a,b,g,(0,0,0),stiffness=520000,limit=15500)
    for piece in ('door_inlay_'+side,'door_jamb_'+side):
        parts['eld76_'+piece]=parts['eld76_door_'+side].copy()
    skin(f'door_{side} door_reveal_{side} mirror_{side} door_inlay_{side} door_jamb_{side}',g)
    glass_s=sk('door_glass_'+side)
    q_s=sk('quarter_glass_'+side)
    for quarter in (False,True):
        pane=('quarterWindow' if quarter else 'window')+side
        pane_skin=q_s if quarter else glass_s
        # Follow the sloping A-pillar/sail instead of losing the leading and
        # trailing rows to empty ray samples at the window corners.
        spans=((.58,.99),(.58,.86),(.58,.69)) if quarter else ((-.62,.48),(-.46,.48),(-.31,.48))
        pts=[[pane_skin.side(y,z,s) for y in np.linspace(lo,hi,2 if quarter else 4)]
             for (lo,hi),z in zip(spans,(1.05 if quarter else 1.01,1.17,1.31))]
        assert all(p is not None for row in pts for p in row),pane
        rows=grid(pane,tup(pts),8 if quarter else 13,1160000,65,4600,12100,drag=4,glass=pane+'Crack')
        support=node(pane+'_guide',(s*714,775 if quarter else -40,1110),pane,2,False)
        for a in flat(rows):beam(a,support,451000,65,6200,13600,deformGroup=pane+'Crack',deformationTriggerRatio=.013)
        anchors=[f'c{n}{role}{side}' for n in (7,9) for role in ('S0','P4')]+['back'] if quarter else \
                [r[0][0],r[0][-1],r[-1][1],r[-1][-1],ri[2][3]]
        for a in groups[pane]:
            x,y,z=xyz[a]
            for b in anchors:
                if b:drive(a,b,'windows',None,stiffness=84000,limit=5800)
        glass_skin(('quarter_glass_' if quarter else 'door_glass_')+side,pane,pane+'Crack')

# -------------------------------------------------------------- powered top
# Sections 0 to 2 are rigid frames; section 3 is a grid of nodes on the cloth
# that follows folding.deform(). Every link is driven: anchors to the body,
# links inside the grid and links across the seams, so that the sections stay
# aligned at rest. 81 stroke samples over the smoothed travel.
import folding
import meshwork
STEPS=80
# Keep the bow hardpoints on the original canopy, independent of the last
# exported hem. Sampling the wider rendered sail at fixed X lifted the outer
# drive nodes by 21 mm and changed the response over the 50 km/h bump.
def bow_surface():
    master=src/'vehicles'/car/(car+'.dae')
    assert not any(parts['eld76_convertible_top']['pivot'])
    _,v,t,_=next(meshwork.meshes(master,{'convertible_top'}))
    return Skin({'cloth':v[t].round(8),'glass':tris['backlight']},['cloth','glass'])
roof_top=bow_surface()
def roof_path(i,p):
    return [folding.pose(i,p,h/STEPS) for h in range(STEPS+1)]
def roof_link(a,b,k,d,y,f,**kw):
    start=math.dist(xyz[a],xyz[b])
    ratios=[round(math.dist(p,q)/start,7) for p,q in zip(path[a],path[b])]
    beam(a,b,k,d,y,f,eldActuator='roof',eldStroke=ratios,**kw)
path={}
for b in ('origin','c9F0','c12D0L','c12D0R','c1P4L','c1P4R','c9S0L','c9S0R'):
    path[b]=[xyz[b]]*(STEPS+1)
roof_nodes=[]
for i,(y0,z0,y1,z1) in enumerate([(-.35,1.38,-.07,1.40),(-.025,1.40,.28,1.41),(.32,1.41,.62,1.40)]):
    g='roof'+str(i)
    frame=[]
    for y,z in ((y0,z0),(y1,z1)):
        for x in (-.69,0,.69):
            a=node(f'bow{i}_{len(frame)}',(1000*x,1000*y,1000*z-(40 if x else 0)),g,14.7/6)
            frame.append(a)
            path[a]=roof_path(i,xyz[a])
    roof_nodes.append(frame)
    truss(frame,680000,75,9900,21100)
    # The windshield header was catching on the cloth when reclosing. Let
    # the metal bows take impacts and use the canvas triangles for drag only.
    for c in (0,1):quad(frame[c],frame[c+1],frame[c+4],frame[c+3],drag=6,triangleType='NONCOLLIDABLE')
# Rear section: rows across the rear bow, the sails, the backlight and the
# tack band, sampled on the cloth and the glass.
grid3=[]
for r,(y,xs) in enumerate([(.68,(-.69,-.35,0,.35,.69)),(.95,(-.80,-.45,0,.45,.80)),(1.25,(-.84,-.55,0,.55,.84)),
                           (1.55,(-.80,-.55,0,.55,.80)),(1.71,(-.45,0,.45))]):
    row=[]
    for c,x in enumerate(xs):
        hit=roof_top.top(x,y)
        assert hit is not None,(x,y)
        a=node(f'bow3_{r}_{c}',mm(hit),'roof3',14.7/23)
        row.append(a)
        path[a]=roof_path(3,xyz[a])
    grid3.append(row)
roof_nodes.append([k for row in grid3 for k in row])
for frame in roof_nodes:
    for a in frame:
        side='L' if xyz[a][0]>=0 else 'R'
        for b in ('origin','c9F0','c12D0L','c12D0R',f'c1P4{side}',f'c9S0{side}'):
            roof_link(a,b,94000,170,7900,11200,breakGroup='roofDrive')
for r,row in enumerate(grid3):
    for c,a in enumerate(row):
        near=[row[c+1]] if c+1<len(row) else []
        if r+1<len(grid3):near+=nearest(a,grid3[r+1],3)
        for b in near:
            glass=all(abs(xyz[q][0])<.6 and .9<xyz[q][1]<1.6 for q in (a,b))
            roof_link(a,b,520000,70,9900,21100,**({'deformGroup':'backCrack','deformationTriggerRatio':.014} if glass else {}))
    if r:
        for c in range(len(row)-1):
            pa,pb=nearest(row[c],grid3[r-1],1)[0],nearest(row[c+1],grid3[r-1],1)[0]
            if pa!=pb:quad(pa,pb,row[c+1],row[c],drag=6,triangleType='NONCOLLIDABLE')
# Links across the seams keep neighbouring sections flush when closed.
for i in range(3):
    front=roof_nodes[i][3:]
    rear=roof_nodes[i+1][:3] if i<2 else grid3[0][::2]
    for a in front:
        for b in nearest(a,rear,2):roof_link(a,b,300000,60,9900,21100,breakGroup='roofSeam')
for i in range(4):
    g='roof'+str(i)
    parts['eld76_gusset_'+str(i)]=parts['eld76_convertible_top'].copy()
    skin('gusset_'+str(i),g)
    for stem in ('convertible_top','roof_binding'):
        part=stem+('_'+str(i) if i else '')
        if i:parts['eld76_'+part]=parts['eld76_'+stem].copy()
        skin(part,g)
# The rear glass cracks with its own stiff links. They span the glass
# corners, which move together with the cloth around them.
glass_skin('backlight','roof3','backCrack')
skin('top_well_cover top_well_piping','cabin')
actions={}
bindings=[]
for i,(key,label,button) in enumerate([('doorL','Driver door','alt+1'),('doorR','Passenger door','alt+2'),('roof','Convertible top','alt+3')]):
    name='eld76_'+key
    actions[name]=dict(cat='vehicle',order=201+i,ctx='vlua',title=label,
                       desc=label+' open or close',onDown=f"controller.getControllerSafe('eld76Motion').toggle('{key}')")
    bindings.append(dict(control=button,action=name))
write(out/'input_actions.json',actions)
(out/'inputmaps').mkdir(exist_ok=True)
write(out/'inputmaps/keyboard.json',{'bindings':bindings})
