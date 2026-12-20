"""Fit the coachwork, hardware and soft trim on the assembled L67 in metres."""
import bpy,bmesh,sys,math,json
from pathlib import Path
from mathutils import Vector as V,Matrix
from math import sin,cos,tau,pi,sqrt,exp
from collections import defaultdict, Counter
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root))
from ortho import enum,add_cams,ortho
from survey import comps
from preview import render
assert bpy.app.background
bpy.context.preferences.filepaths.save_version=0
sc=bpy.context.scene
car=bpy.data.collections['vehicles/eld76_cadillac/eld76_cadillac.dae']
groups={int(c.name[:2]):c for c in car.children}
def obj(n):return bpy.data.objects['eld76_'+n]
def mat(n):return bpy.data.materials['eld76_'+n]
def bs(m):return next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
def run(stem):
    p=root/(stem+'.py')
    exec(compile(p.read_text(),str(p),'exec'),globals())
def mod(ob,typ,label):return ob.modifiers.new(label,enum(bpy.types.Modifier,'type',typ))
def seq(a,b,n):return [a+i*(b-a)/n for i in range(n+1)]
def mix(t):return max(0,min(1,t))
def smooth(t):
    t=mix(t)
    return t*t*(3-2*t)
def mm(q):return V(q)*.001
def fmt(v):return tuple(round(x*1000,3) for x in v)
def shade(name,base,c,r,metal=0):
    m=mat(base).copy();m.name='eld76_'+name
    m.diffuse_color=(*c,1);m.roughness=r;m.metallic=metal
    p=bs(m);p.inputs['Base Color'].default_value=(*c,1)
    p.inputs['Roughness'].default_value=r;p.inputs['Metallic'].default_value=metal
    return m
P='main';C='chrome';S='satin';B='mechanical';K='black';G='grille';T='tire';L='leather';N='carpet'
D='dashboard';R='tail';J='glass';A='amber';W='whitewall';O='canvas';U='wood';E='engine'
shade(O,L,(.77,.711,.56),.81)
shade('welt',L,(.54,.386,.216),.43)
shade('brass',S,(.63,.425,.174),.28,.71)
shade('vinyl',K,(.012,.013,.017),.5)
shade('enamel',K,(.009,.01,.012),.21,.36)
shade('reveal',G,(.05,.038,.023),.55)
shade('reflector',S,(.52,.60,.67),.095,.95)
for key in ('atlas','crest'):
    m=mat(key);m.metallic=.18;bs(m).inputs['Metallic'].default_value=.18
    m.diffuse_color=(.54,.56,.58,1)
    bs(m).inputs['Roughness'].default_value=.26
def slot(me,k):
    m=mat(k)
    if m.name not in me.materials:me.materials.append(m)
    return me.materials.find(m.name)
def colour(n,k):
    o=obj(n)
    for i in range(len(o.data.materials)):o.data.materials[i]=mat(k)
def geo(name,g,pivot=None,axis=None):
    global cur
    cur=[name,g,[],[],[],pivot,axis]
def grid(m,rows,wrap=False,around=False,caps=False):
    rows=[list(row) for row in rows];count=len(rows);n=len(rows[0]);base=len(cur[2])
    assert all(len(row)==n for row in rows)
    cur[2].extend(mm(p) for row in rows for p in row)
    def at(i,j):return base+(i%count)*n+(j%n)
    for i in range(count if around else count-1):
        for j in range(n if wrap else n-1):
            cur[3].append((at(i,j),at(i,j+1),at(i+1,j+1),at(i+1,j)))
            cur[4].append(m(i,j) if callable(m) else m)
    if caps:
        for i in [0,count-1]:
            cur[3].append(tuple(at(i,j) for j in range(n)));cur[4].append(m)
def loft(m,rows):grid(m,rows,True,False,True)
def spline(points,steps=5):
    pts=list(map(V,points));a=[pts[0]]+pts+[pts[-1]]
    out=[]
    for i in range(len(pts)-1):
        p,q,r,s=a[i:i+4]
        for t in seq(0,1,steps)[:-1]:
            out.append(.5*(2*q+(r-p)*t+(2*p-5*q+4*r-s)*t*t+(-p+3*q-3*r+s)*t**3))
    return out+[pts[-1]]
def tube(m,points,r,n=8,loop=False):
    pts=list(map(V,points));rings=[];u=None
    for i,p in enumerate(pts):
        t=(pts[(i+1)%len(pts)]-pts[i-1] if loop or 0<i<len(pts)-1 else pts[1]-pts[0] if not i else pts[-1]-pts[-2]).normalized()
        if u is None:u=t.orthogonal()
        u=(u-t*u.dot(t)).normalized();v=t.cross(u)
        rad=r[i] if isinstance(r,list) else r
        rings.append([p+rad*(cos(a)*u+sin(a)*v) for a in seq(0,tau,n)[:-1]])
    grid(m,rings,True,loop,not loop)
def lathe(m,c,axis,profile,n=32):
    t=V(axis).normalized();u=t.orthogonal().normalized();v=t.cross(u)
    grid(m,[[V(c)+a*t+r*(cos(w)*u+sin(w)*v) for a,r in profile] for w in seq(0,tau,n)[:-1]],True,True)
def finish(depth=0,sharp=49):
    name,g,verts,faces,keys,pv,axis=cur
    nm='eld76_'+name;assert nm not in bpy.data.objects
    me=bpy.data.meshes.new(nm);ob=bpy.data.objects.new(nm,me)
    groups[g].objects.link(ob);ob.location=V(pv or (0,0,0))
    me.from_pydata([v-ob.location for v in verts],[],faces);me.update()
    slots={k:slot(me,k) for k in dict.fromkeys(keys)}
    me.polygons.foreach_set('material_index',[slots[k] for k in keys])
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.normal_update()
    for e in bm.edges:e.smooth=e.is_manifold and e.calc_face_angle(0)<math.radians(sharp)
    for f in bm.faces:f.smooth=True
    bm.to_mesh(me);bm.free();me.update()
    ob['beamng_role']='wheel' if g==7 else 'prop' if axis else 'flexbody'
    ob['source']='L67 | fitted detail'
    if axis:ob['axis']=axis
    if depth:
        so=mod(ob,'SOLIDIFY','Fold / lining');so.thickness=depth*.001;so.offset=-1
    return ob
def raise_mesh(n,fn):
    me=obj(n).data
    for v in me.vertices:v.co=mm(fn(*(v.co*1000)))
    me.update()
def top(n,x,y):
    ok,p,_,_=obj(n).ray_cast(mm((x,y,1800)),(0,0,-1))
    return p.z*1000 if ok else None
def remap(n,k,fn):
    me=obj(n).data;uv=me.uv_layers[0]
    for f in me.polygons:
        if me.materials[f.material_index]!=mat(k):continue
        for i in f.loop_indices:
            p=me.vertices[me.loops[i].vertex_index].co+obj(n).location
            uv.data[i].uv=fn(*(p*1000))
def split(n,fn):
    me=obj(n).data
    for i,faces in enumerate(comps(me)):
        verts={j for f in faces for j in me.polygons[f].vertices}
        fn(i,me,faces,verts)
    me.update()
def normal_uv(o,layer):
    me=o.data
    for f in me.polygons:
        d=max(range(3),key=lambda j:abs(f.normal[j]));s=1 if f.normal[d]>0 else -1
        for i in f.loop_indices:
            x,y,z=me.vertices[me.loops[i].vertex_index].co+o.location
            layer.data[i].uv=((.5+y*.154,.5+s*(.169+(1.08-z)*.15)),(.5+s*(.44+(1.1-z)*.05),.5+x*.144),(.5+y*.154,.5+x*.144))[d]
def fair_front(x,y,z):
    # Undo the two competing displacements in restore.xyz on the original cage.
    # Recover native Max z before applying a single gradual rise towards the nose.
    if y>-755:return x,y,z
    yy=(y+107)*3.242/3.208-105.5
    shoulder=smooth((abs(x)/.982-540)/380)
    bump=47*shoulder*exp(-((yy+1730)/690)**4)
    drop=46*smooth((-yy-2040)/500)
    h=(z+22)/.93
    for _ in range(7):
        h=(z+22+drop*smooth((h-220)/430)-bump*exp(-((h-740)/234)**2))/.93
    t=mix((-y-790)/1880)
    lift=84*t**1.72
    return x,y,.93*h-22+lift*smooth((h-284)/435)
for ob in car.all_objects:
    if ob.name[6:] in ('bumper_F','emblem_hood'):continue
    if ob.get('source','').startswith('47:') and not ob.location.length and ob.bound_box[0][1]<-1.11:
        raise_mesh(ob.name[6:],fair_front)
bpy.context.view_layer.update()
def fit():
    for side in ('L','R'):
        def arch(x,y,z):
            pocket=smooth((720-abs(x))/85)*smooth((abs(y+1711)-82)/160)*smooth((753-z)/110)
            return x-math.copysign(61*pocket,x),y,z
        raise_mesh('wheelhouse_F'+side,arch)
    # Shorten the two crush members inside the guards and tuck the tail silencer up.
    raise_mesh('frame',lambda x,y,z:(x,y+.86*max(0,-y-2390)-.56*max(0,y-2400),z+43*smooth((abs(y)-2060)/380)-23*smooth((abs(x)-675)/72)*smooth((z-290)/38)))
    raise_mesh('exhaust',lambda x,y,z:(x,y,z+86*smooth((y-1620)/430)+36*(1-smooth((z-170)/105))))
    raise_mesh('radiator',lambda x,y,z:(x,y,342+(z-348)*.793))
    raise_mesh('aircleaner',lambda x,y,z:(x-.37*max(0,x-412),y,z-.29*max(0,x-420)))
    raise_mesh('fueltank',lambda x,y,z:(x,y,260+(z-250)*.68))
    for n in ('wheelhouse_RL','wheelhouse_RR'):
        def inner_arch(x,y,z):
            inboard=smooth((779-abs(x))/75)
            clearance=318*smooth((420-abs(y-1500))/191)
            return (x-math.copysign(18*inboard,x),y,z+inboard*clearance*mix((751-z)/506))
        raise_mesh(n,inner_arch)
    raise_mesh('trunk_trim',lambda x,y,z:(x*(.985-.065*exp(-((y-1895)/228)**4)),y-12*smooth((y-2350)/320),z-24*smooth((z-513)/163)))
    # Recess door handles without moving the metal skins or mirrors.
    for side in ('L','R'):
        n='door_'+side
        peak=max(abs(v.co.x)*1000 for v in obj(n).data.vertices)
        raise_mesh(n,lambda x,y,z:(math.copysign(997+(abs(x)-997)*16.5/(peak-997),x) if abs(x)>997 else x,y,z))
    for n in ('bumper_F','bumper_R'):
        sign=-1 if n.endswith('F') else 1
        peak=max(sign*v.co.y*1000 for v in obj(n).data.vertices)
        raise_mesh(n,lambda x,y,z:(x,y+sign*(2846-peak)*smooth((abs(y)-2700)/135),z))
    for n in ('windscreen_frame','windshield','dashboard','mirror_center'):
        raise_mesh(n,lambda x,y,z:(x,y,z+8*smooth((z-1060)/220)))
    # Smooth front joining line: keep the front marker parallel to the rocker moulding.
    for s,side in ((1,'L'),(-1,'R')):
        n='sidemarker_'+side
        # Splash aprons at the front of the rear tubs removed by Alex (19.12.2026).
        raise_mesh(n,lambda x,y,z:(x,y,620+(z-671)*.94+.079*(y+2360)))
        verts=obj(n).data.vertices
        zlow,zhigh=[f(v.co.z*1000 for v in verts) for f in (min,max)]
        remap(n,'atlas',lambda x,y,z:((y+2512)/306*.75 if s==1 else (1-(y+2512)/306)*.75,.137+.11*mix((z-zlow-5)/(zhigh-zlow-10))))
        for tag in ('F','R'):
            code=tag+side
            tyre=obj('tire_lr78_15_'+code)
            for idx,span in ((1,.730),(2,.730)):
                vs=tyre.data.vertices
                lo=min(v.co[idx] for v in vs);hi=max(v.co[idx] for v in vs)
                for v in vs:v.co[idx]=(v.co[idx]-(lo+hi)*.5)*span/(hi-lo)
            tyre.data.update()
            geo('rim_barrel_'+code,7,tyre.location,(1,0,0))
            c=tyre.location*1000
            lathe(G,c,(s,0,0),[(-85,195),(-84,201),(-78,202),(-74,192),(-62,190),(-53,186),(-40,173),(18,173),(34,184),(54,184),(64,191),(71,189),(66,181),(39,178),(21,167),(-42,167),(-57,180),(-74,182),(-83,186)],64)
            lathe(B,c,(s,0,0),[(16,47),(17,82),(8,106),(9,127),(26,157),(42,169),(50,169),(47,157),(24,128),(21,110),(26,82),(25,47)],48)
            for a in seq(0,tau,5)[:-1]:
                base=c+V((s*18,63.5*cos(a),63.5*sin(a)))
                tube(S,[base,base+V((s*15,0,0)),base+V((s*18,0,0))],[11,11,8],6)
            finish()
            geo('wheel_reveal_'+code,7,tyre.location,(1,0,0))
            lathe(K,c,(s,0,0),[(48,127),(62,130),(59,184),(54,184)],96)
            lathe(C,c,(s,0,0),[(61,186),(76,186),(79,187),(79,189),(77,190),
                               (77,194),(81,196),(82,199),(81,202),(78,204),
                               (72,204),(69,199),(65,193)],128)
            # Stepped chrome surround between painted centre and louvres.
            lathe(C,c,(s,0,0),[(73,125),(80,125),(82,126),(82,128),(81,129),
                               (80,132),(80,137),(79,141),(77,146),(75,149),
                               (76,151),(76,153),(74,155),(68,155)],128)
            finish()
    remap('trunk_crest','crest',lambda x,y,z:(.5-x*.0077,.28+(z-697)*.0096))
    remap('steeringwheel','crest',lambda x,y,z:(.5-(x-403)*.019,.28+(z-880)*.021))
    remap('gauges','atlas',lambda x,y,z:((533-x)/257,.81+(z-952+.012*(x-276))*.00413))
    m=mod(obj('steeringwheel'),'SUBSURF','Restore smoothing');m.levels=m.render_levels=2
    # The new spear is built after the final bonnet cage has been positioned.
    bpy.data.objects.remove(obj('hood_spear'),do_unlink=True)
    raise_mesh('emblem_hood',lambda x,y,z:(x,y,z-4))
    sw=obj('steeringwheel');pv=mm((403,-394,890))
    sw.data.transform(Matrix.Translation(sw.location-pv));sw.location=pv
    sw['axis']=list(V((0,1,.205)).normalized())
    geo('steering_trim',3,pv,sw['axis'])
    up=V((0,-.205,1)).normalized();axis=V(sw['axis']);center=pv*1000
    lathe(C,center,axis,[(11,41),(13,42),(14,45),(12,47),(8,45)],48)
    lathe(U,center,axis,[(9,19),(13,20),(13,41),(9,42)],48)
    for side in (-1,1):
        for dz,k,r in ((0,U,5),(6,C,1.3),(-6,C,1.3)):
            tube(k,[center+V((side*v,0,0))+up*(dz+.14*v)+axis*(11-v*.04) for v in (43,70,105,141,152)],r)
    finish()
    geo('shift_lever',3)
    pts=spline([(382,-503,863),(340,-491,880),(305,-479,919),(247,-466,959),(206,-458,970)])
    tube(C,pts,6,12);tube(U,[(218,-460,967),(209,-458,970),(190,-454,976),(176,-451,980),(173,-451,981)],[8,12,15,12,6],12)
    tube(C,[(425,-494,866),(480,-490,873),(571,-478,885)],4)
    tube(K,[(556,-480,883),(566,-479,884),(610,-474,890),(613,-474,891)],[6,9,10,7],10)
    finish()
    geo('scuttle_wipers',2)
    for s in (-1,1):
        path=[]
        for xx in seq(32,646,37):
            y=-898+(.00034*xx**2)
            z=top('windshield',s*xx,y)
            if z:path.append(V((s*xx,y,z+3)))
        tube('vinyl',path,3.8,7)
        tube(S,[p+V((0,-2,5+5*sin(pi*i/(len(path)-1)))) for i,p in enumerate(path)],2.8)
        tube(B,spline([(s*605,-828,973),(s*500,-849,995),path[len(path)//2]+V((0,-2,13))]),4.6)
    finish()
def hood_spear():
    bpy.context.view_layer.update()
    geo('hood_spear',1)
    rows=[]
    for y in seq(-2694,-1325,100):
        z=top('hood',0,y);t=(y+2694)/1369
        w=(10.7-8*t)*(.32+.68*smooth(t*20))*(1-.83*smooth((t-.97)/.03))
        rows.append([(w*a,y,z+b) for a,b in [(-1,-1.7),(-1,.5),(-.74,2.4),(0,3.8),(.74,2.4),(1,.5),(1,-1.7)]])
    loft(C,rows);finish()
fit()
run('details')
run('softtop')
run('returns')
run('moulding')
raise_mesh('bumper_F',fair_front)
raise_mesh('emblem_hood',lambda x,y,z:(x,y,z+126))
run('pinstripe')
run('manual')
run('fit')
hood_spear()
run('optics')
run('upp')
run('wheels')
run('deliver')
