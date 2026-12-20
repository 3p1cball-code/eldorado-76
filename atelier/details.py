def extension():
    # Keep the cushion contours without separate seat piping.
    for seat in ('seat_F','seat_R'):
        shift=774 if seat.endswith('R') else 0
        me=obj(seat).data
        for v in me.vertices:
            x,y,z=v.co*1000;y-=shift
            k=smooth((abs(x)-100)/70)*smooth((676-abs(x))/78)*smooth((z-485)/33)
            if -225<y<143 and z<570:
                v.co.z+=k*(.0028*sin(.071*y+.7)-.0045*sum(exp(-((y-t)/9)**2) for t in (-158,-70,18,106)))
        me.update()
    bpy.context.view_layer.update()
    for s,side in ((1,'L'),(-1,'R')):
        geo('carpet_mat_'+side,3)
        edge=[]
        for x,y,a in [(615,-697,-90),(615,-377,0),(181,-377,90),(181,-697,180)]:
            for angle in seq(a,a+90,6):
                w=math.radians(angle)
                edge.append(V((s*(x+42*cos(w)),y+42*sin(w),329+max(0,-y-645)*.1)))
        loft(N,[[p+V((0,0,z)) for p in edge] for z in (-6,0)])
        tube(D,edge,2.4,6,True)
        for i in range(13):
            x=s*(196+33*i);tube(N,[(x,-666,334),(x,-596,332),(x,-409,331)],2.3,5)
        finish()
    geo('top_well_piping',8)
    for y0 in (1280,1620):
        path=[]
        for x in seq(-770,770,84):
            y=y0-63*(x/770)**6
            z=top('top_well_cover',x,y)
            if z:path.append((x,y,z+.6))
        tube('welt',path,2.1,7)
    edge=[]
    for x in seq(-735,735,64):
        y=1748-117*(x/735)**4
        z=top('top_well_cover',x,y)
        if z:edge.append(V((x,y,z+.7)))
    tube(C,edge,4,8)
    for p in edge[2::5]:
        tube(C,[p,p+V((0,0,3)),p+V((0,0,4.4))],[7,7,5],12)
    finish()
    # Original side scripts have no surviving symmetry / shell modifier.
    for s,side in ((1,'L'),(-1,'R')):
        n='script_'+side
        for v in obj(n).data.vertices:
            x,y,z=v.co
            ok,p,_,_=obj('body').ray_cast((1.1*s,y,z),(-s,0,0))
            if ok:v.co.x=p.x+s*(.0018+.10*(abs(x)-.994))
        obj(n).data.update()
        # Rocker chrome: built by fit.py on the fitted body (photo 30: ribbed strip ~70 mm high).
        # Fluted headlamp and marker glass with inset reflector faces.
        me=obj('headlight_'+side).data
        def lamp(i,me,faces,verts):
            if i:
                for f in faces:me.polygons[f].material_index=slot(me,'atlas')
        split('headlight_'+side,lamp)
        def lensuv(x,y,z):
            a=abs(x);inner=a<673
            u=(a-(492 if inner else 679))/172
            low=fair_front(x,y,511)[2];high=fair_front(x,y,628)[2]
            return ((.036 if inner else .53)+.433*(u if s>0 else 1-u),.29+.235*mix((z-low)/(high-low)))
        remap('headlight_'+side,'atlas',lensuv)
        lensname='headlight_glass_'+side
        me=obj(lensname).data
        for f in me.polygons:
            if f.normal.y<-.50:f.material_index=slot(me,'atlas')
        remap(lensname,'atlas',lensuv)
        geo('lamp_seals_'+side,2)
        for c in (578,765):
            tube('vinyl',[(s*(c+x),-2588,568+z) for x,z in [(-84,-48),(-78,-56),(78,-56),(85,-48),(85,48),(78,57),(-78,57),(-84,48)]],3,6,True)
        finish()
        geo('parking_optics_'+side,2)
        for x in seq(576,792,31):
            tube('brass',[(s*x,-2608.5,307),(s*x,-2608.6,344)],1.2,5)
        for x in seq(893,953,10):
            tube('reflector',[(s*x,-2782,492),(s*x,-2782,635),(s*x,-2781,688)],1.6,6)
        finish()
        for n in ('lamp_seals_','parking_optics_'):raise_mesh(n+side,fair_front)
    # Restore a dark grille recess and separate the grille surround from the louvres.
    def grille(i,me,ff,vv):
        if i not in (0,1):return
        for f in ff:
            face=me.polygons[f]
            face.material_index=slot(me,C if face.normal.y<-.81 else G)
    split('grille',grille)
    # Black reveal around the MPH scale, with a bright edge.
    geo('instrument_bezel',3)
    def ip(x,z,d):return (x,-672+(x-278)*.093+.14*(z-951)+d,z-.014*(x-278))
    for loc,r,k in [(0,3,K),(2,1.25,C)]:
        tube(k,[ip(x,z,loc) for x,z in [(278,951),(530,951),(533,954),(533,995),(530,998),(279,998),(276,995),(276,954)]],r,7,True)
    finish()
    for k in ('plate_F','fuel_door'):colour(k,K)
    geo('plate_surround',2)
    for y,z in ((-2750,294),(2730,571)):
        tube(C,[(x,y,z+h) for x,h in [(-147,-60),(-143,-64),(143,-64),(147,-60),(147,60),(143,64),(-143,64),(-147,60)]],2.7,8,True)
        for x in [-86,86]:
            tube(S,[(x,y-3,z+49),(x,y+3,z+49)],5,8)
    finish()
    raise_mesh('plate_surround',fair_front)
extension()
def mechanical():
    # Re-route wires behind the wheel tubs and form the front cradle to the radiator.
    def relocate(i,me,ff,verts):
        for j in verts:
            v=me.vertices[j];x,y,z=v.co*1000
            if i==2:z-=117*smooth((-y-2150)/178)
            if i in (0,1):z-=27
            if i in (9,33):x-=103;y+=76
            if i in (10,16,17,34,35):
                y=-2370+(y+2250)*.59;z-=71;x+=64
            if i in (12,13,14,15):z-=48;y=-1120+(y+1241)*.52
            v.co=mm((x,y,z))
    split('enginebay',relocate)
    for n in ('engine_500','enginebay'):
        me=obj(n).data
        for f in me.polygons:
            if n=='enginebay' and me.materials[f.material_index]==mat(P):f.material_index=slot(me,B)
    geo('bay_liners',4)
    def firewall(u,k):
        return (u*(816-65*k),-1064+127*u*u-57*k-11*sin(5*pi*u)**4,319+622*k-49*u*u)
    grid('vinyl',[[firewall(u,k) for u in seq(-1,1,60)] for k in seq(0,1,7)])
    for s in (-1,1):
        # The imported wheelhouse already closes the arch. Leave the steered tyre envelope clear.
        for ya,yb in [(-2467,-2275),(-1167,-985)]:
            grid(B,[[(s*(840+53*t),y,375+t*(346+105*smooth((y+2230)/630))) for t in seq(0,1,5)] for y in seq(ya,yb,5)])
        grid(B,[[(s*x,-2465+30*(x/845)**2,318+412*k-28*(x/845)**2) for x in seq(0,846,16)] for k in seq(0,1,6)])
        grid('vinyl',[[(s*x,-1167+132*t,352+min(441,427*(x/746)**2)+29*t) for x in seq(430,850,12)] for t in seq(0,1,10)])
    finish(3)
    geo('core_support',4)
    loft('enamel',[[(x,-2449,674),(x,-2449,735),(x,-2442,741),(x,-2400,751),(x,-2344,750),(x,-2335,743),(x,-2335,725),(x,-2420,718)] for x in seq(-777,777,18)])
    for s in (-1,1):
        for x in (267,408,531,720):
            tube(S,[(s*x,-2391,749),(s*x,-2391,753)],10,12)
            tube(B,[(s*x,-2391,751),(s*x,-2391,758)],6,6)
        # Pressed reliefs and latch brackets track the inner fender contours.
        for x in (673,777):
            pts=[]
            for y in seq(-2050,-1400,23):
                z=top('wheelhouse_F'+('L' if s>0 else 'R'),x*s,y)
                if z:pts.append((x*s,y,z-2))
            if len(pts)>3:tube(B,pts,[3+5*sin(pi*t)**.5 for t in seq(0,1,len(pts)-1)])
        path=spline([(s*736,-1290,806),(s*746,-1185,829),(s*738,-1145,870),(s*738,-1060,895)])
        tube(B,path,10,9)
        tube(S,[(s*(737+13*cos(t)),-1293+t*2.7,843+13*sin(t)) for t in seq(0,tau*11,99)],2.7,5)
    finish()
    geo('accessories',4)
    lathe('enamel',(0,-1711,898),(0,0,1),[(2,48),(9,53),(10,75),(7,161),(4,174),(2,202),(-1,201),(-1,47)],64)
    lathe(S,(0,-1711,898),(0,0,1),[(5,171),(6,176),(3,178),(2,172)],56)
    for x,z,r in ((0,513,99),(-321,664,65),(293,550,72),(-171,748,55)):
        lathe('enamel',(x,-2183,z),(0,-1,0),[(0,r),(3,r+5),(7,r+5),(8,r-6),(3,r-11),(3,r*.4),(-3,r*.4)],32)
        for t in seq(0,tau,5)[:-1]:
            a=x+r*.59*cos(t);b=z+r*.59*sin(t)
            tube(S,[(a,-2183,b),(a,-2190,b)],4.7,6)
    for x in seq(-858,-663,5):
        tube(B,[(x+60,-2410,702),(x+60,-2410,711)],13,10)
    for s in (-1,1):
        for j in range(4):
            x=294*s;y=-1949+j*155
            tube(S,[(x,y,735),(x+11*s,y,752)],8,6)
        for i in range(3):
            pts=spline([(s*(233+56*i),-1100,809),(s*(334+i*39),-1194,829),(s*(443+24*i),-1390,741),(s*(471+20*i),-1738,698),(s*364,-1931-i*26,633)])
            tube('vinyl' if i!=1 else G,pts,7.2,8)
            for j in (5,9,16):tube(S,[pts[j].lerp(pts[j+1],f) for f in (0,.23)],9,9)
    tube(S,[(474+36*cos(t),-1460+36*sin(t),681+4.4*t) for t in seq(0,6*pi,57)],3.3,6)
    tube(S,spline([(510,-1460,764),(507,-1347,782),(449,-1216,801),(405,-1204,794)]),3.3)
    tube('vinyl',spline([(-705,-2390,706),(-619,-2348,736),(-505,-2189,785),(-436,-2127,814),(-224,-2111,810),(-173,-2081,785)]),11,10)
    for i in range(3):
        tube(G,spline([(-563,-1068,835+12*i),(-412,-1101,843+12*i),(-125,-1134,812+13*i),(195,-1129,850+10*i),(351,-1112,788+12*i)]),4.4)
    finish()
    geo('underpan',5)
    for s in (-1,1):
        grid(B,[[(s*x,y,265+26*(x/776)**2-7*(sin(x*.039)**4)+9*sin(y*.007)+52*smooth((abs(y)-794)/295)) for x in seq(0,777-199*smooth((y-722)/201),52)] for y in seq(-1052,1180,38)])
    finish(4)
    geo('tailpipe_lip',5)
    lathe(S,(-538,2689,291),(0,1,-.14),[(-48,31),(6,34),(11,34),(12,30),(10,28),(-30,27)],36)
    finish()
mechanical()
