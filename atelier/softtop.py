def interpolate(a,pairs):
    for (x,y),(xx,yy) in zip(pairs,pairs[1:]):
        if a<=xx:return y+(yy-y)*mix((a-x)/(xx-x))
    return pairs[-1][1]
def roof(u,y):
    h=interpolate(y,[(-397,1349),(-317,1354),(-174,1359),(50,1366),(260,1371),(450,1374),(634,1371),(730,1364),(801,1354),(858,1337),(952,1303),(1190,1198),(1430,1095),(1630,1017),(1748,987)])
    w=interpolate(y,[(-397,676),(-200,690),(400,709),(700,718),(1050,746),(1400,790),(1748,836)])
    k=smooth((y-978)/770);j=smooth((-y-98)/299)
    return V((u*w,y+104*j*u**2+k*(32-120*u**2-76*u**8),h+5*k-(17+10*j+24*k)*u*u-(40-26*j-38*k)*u**10))
def sail(s,t,k):
    return roof(s,650+1098*t).lerp(V((s*(862-26*t),1082+502*t,973-24*t+7*sin(pi*t))),k)
geo('convertible_top',9)
ys=[-397,-371,-317,-240,-174,-47,50,157,260,353,450,528,634,650,730,801,858,903,952,1000,1040,1115,1190,1270,1350,1430,1510,1540,1580,1630,1695,1727,1748]
us=seq(-1,-.70,6)[:-1]+seq(-.70,.70,28)[:-1]+seq(.70,1,6)
grid(O,[[roof(u,y) for u in us] for y in ys])
# Cut the light out of a single continuous canopy.
keep=[(f,k) for f,k in zip(cur[3],cur[4]) if not (ys.index(1040)<=f[0]//len(us)<ys.index(1540) and 6<=f[0]%len(us)<34)]
cur[3]=[f for f,k in keep];cur[4]=[k for f,k in keep]
for s in (-1,1):
    grid(O,[[sail(s,(y-650)/1098,k) for k in seq(0,1,6)] for y in ys if y>=650])
ob=finish(11)
bm=bmesh.new();bm.from_mesh(ob.data)
bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.0001)
bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
bm.normal_update()
if sum(f.normal.z for f in bm.faces if f.calc_center_median().z>1.34)<0:
    bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
bm.to_mesh(ob.data);bm.free()
geo('backlight',9)
glass_y=[y for y in ys if 1040<=y<=1540]
grid(J,[[roof(u,y) for u in us[6:-6]] for y in glass_y])
finish(4)
geo('roof_binding',9)
for y in (1040,1540):tube('vinyl',[roof(u,y) for u in us[6:-6]],6)
for s in (-1,1):
    tube('vinyl',[roof(s*.70,y) for y in glass_y],6)
    tube('welt',[roof(s*.914,y) for y in ys],2.7,7)
    tube('vinyl',[roof(s,y) for y in ys if y<=650]+[sail(s,0,k) for k in seq(.06,1,14)],8.5)
    tube(C,[sail(s,t,1) for t in seq(0,1,19)],5)
tube(C,[roof(u,1748) for u in us],5)
tube('vinyl',[roof(u,-397) for u in us],8)
finish()
geo('roof_well_seal',9)
grid(O,[[roof(u,1748)+V((0,y,z)) for u in us] for y,z in ((-6,0),(1,-4),(6,-13),(12,-34),(15,-67))])
for s in (-1,1):
    grid(O,[[sail(s,t,1)+V((s*x,0,z)) for t in seq(0,1,24)] for x,z in ((0,0),(8,-8),(20,-34),(21,-69))])
finish(3)
for s,side in ((1,'L'),(-1,'R')):
    def pane(k,t):
        hi=roof(s,-397+925*t)
        lo=V((s*897,-675+1205*t,943-35*t))
        p=lo.lerp(hi,k)
        p.x+=s*13*sin(k*pi)
        return p
    geo('door_glass_'+side,9)
    grid(J,[[pane(k,t) for t in seq(0,1,18)] for k in seq(0,1,10)])
    finish(4)
    geo('quarter_glass_'+side,9)
    grid(J,[[pane(k,1).lerp(sail(s,0,1-k),t) for t in seq(0,1,8)] for k in seq(0,1,10)])
    finish(4)
    geo('window_binding_'+side,9)
    for u in (0,1):
        tube(C,[pane(k,u) for k in seq(0,1,12)],6.5)
    tube('vinyl',[pane(0,t) for t in seq(0,1,18)]+[V((s*892,611,914)),V((s*875,796,950)),sail(s,0,1)],6)
    finish()
    # Optional skirts follow the original arch; leave a reveal along the lip.
    def skirt(u,k):
        y=1502+u*(427+25*(1-k))
        z=318+(1-abs(u)**4.8)**.38*316*k+10*(u+1)
        return V((s*(981+23*k+6*sin(pi*k)-5*u*u),y,z))
    geo('skirt_R'+side,10)
    grid(P,[[skirt(u,k) for u in seq(-.999,.999,40)] for k in seq(0,1,7)])
    finish(5)
    geo('skirt_moulding_R'+side,10)
    tube(C,[skirt(u,0) for u in seq(-.999,.999,40)],6)
    finish()
