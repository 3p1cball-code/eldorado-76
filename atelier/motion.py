"""Separate playback scene. Never apply animation to the interchange model."""
import bpy,sys,math,json
from mathutils import Vector as V,Quaternion
from math import sin,cos,pi,atan2,acos,radians,degrees
from pathlib import Path
root=Path(__file__).parent
sys.path.insert(0,str(root))
from ortho import enum
assert bpy.app.background
sc=bpy.context.scene
from stand import stand
stand(sc,False)
sc.name='Eldorado | UPP | Bewegungsstudie'
sc.frame_start=1;sc.frame_end=241
sc.render.fps=24
for f,title in [(1,'Geschlossen'),(30,'Entriegelt'),(78,'Falten'),(126,'Offen'),(157,'Links'),(185,'Mitte'),(213,'Rechts'),(241,'Geradeaus')]:
    sc.timeline_markers.new(title,frame=f)
X,Y,Z=V((1,0,0)),V((0,1,0)),V((0,0,1))
def obj(n):return bpy.data.objects['eld76_'+n]
def ease(t):
    t=max(0,min(1,t))
    return t*t*(3-2*t)
def pose(o,q,p,d,f):
    o.rotation_mode=enum(o,'rotation_mode','QUATERNION')
    o.rotation_quaternion=q
    o.location=p+q@(home[o]-p)+d
    for k in ('rotation_quaternion','location'):o.keyframe_insert(data_path=k,frame=f)
home={o:o.location.copy() for o in sc.objects}
def hide(o,f,state):
    for k in ('hide_viewport','hide_render'):
        setattr(o,k,state);o.keyframe_insert(data_path=k,frame=f)
from datum import rise
field=json.loads((root/'fit_side.json').read_text())['field']
def fitted(y,z):
    return y,z+float(rise(y,z,field))
def softtop():
    for g in bpy.data.collections:
        if g.name[:2] in ('08','09'):g.hide_viewport=g.hide_render=False
    for o in sc.objects:
        if o.name.startswith('eld76_top_well_'):
            hide(o,1,True);hide(o,126,False)
        if o.name.startswith(('eld76_door_glass','eld76_quarter_glass','eld76_window_binding')):
            side=1 if o.name.endswith('L') else -1
            hide(o,1,False);hide(o,30,True)
            for f,t in [(1,0),(29,1)]:
                o.location=(side*.108*t,0,-.466*t);o.keyframe_insert(data_path='location',frame=f)
    # Side view: rear rail, front side rail and header section as rigid segments.
    # Sequence after videos/02 (reversed closing, 29-39 s): the knee rises to a tent,
    # the rails stand as a near vertical bundle behind the rear seat, then tip into the well.
    # Hinge and joint stations are estimated, see GM Fisher Body Fig. 8-83.
    # Roof side line and hinge stations of the unfitted top; fit.py moved the body, so move them along.
    line=[(-397,1349),(-317,1354),(-174,1359),(50,1366),(260,1371),(450,1374),(634,1371),(730,1364),(801,1354),(858,1337),(952,1303),(1190,1198),(1430,1095),(1630,1017),(1748,987)]
    line=[tuple(v*1000 for v in fitted(a/1000,b/1000)) for a,b in line]
    def roofline(y):
        y*=1000
        for (a,b),(c,d) in zip(line,line[1:]):
            if y<=c:return (b+(d-b)*max(0,min(1,(y-a)/(c-a))))/1000
        return line[-1][1]/1000
    def wrap(a):return (a+pi)%(2*pi)-pi
    hinge=fitted(1.36,.955);rail=fitted(1.748,.987)
    joints=[hinge]+[(y,roofline(y)) for y in (.75,.05,-.397)]
    nseg=len(joints)-1
    length=[math.hypot(b[0]-a[0],b[1]-a[1]) for a,b in zip(joints,joints[1:])]
    th0=[atan2(b[1]-a[1],b[0]-a[0]) for a,b in zip(joints,joints[1:])]
    rel0=[th0[0]]+[wrap(th0[i]-th0[i-1]) for i in range(1,nseg)]
    # Relative joint angles in degrees: closed, tent, vertical bundle, stowed.
    keys=[(0,[degrees(a) for a in rel0]),(.3,[110,85,-40]),(.45,[102,133,-175]),(.6,[95,187,-182]),(1,[-15,205,-205])]
    def angles(t):
        tt=[k[0] for k in keys];vv=[k[1] for k in keys]
        def slope(k,j):
            if k in (0,len(keys)-1):return 0
            return (vv[k+1][j]-vv[k-1][j])/(tt[k+1]-tt[k-1])
        for k in range(len(keys)-1):
            if t<=tt[k+1]:break
        h=tt[k+1]-tt[k];u=max(0,min(1,(t-tt[k])/h))
        h00,h10,h01,h11=2*u**3-3*u*u+1,u**3-2*u*u+u,-2*u**3+3*u*u,u**3-u*u
        return [radians(h00*vv[k][j]+h10*h*slope(k,j)+h01*vv[k+1][j]+h11*h*slope(k+1,j)) for j in range(nseg)]
    def chain(t):
        pc=.85*ease((t-.5)/.4);s=1-.06*ease((t-.4)/.2)-.47*ease((t-.6)/.22)
        th=0;p=joints[0];out=[]
        for i,a in enumerate(angles(t)):
            th+=a
            out.append((p,th))
            p=(p[0]+length[i]*s*cos(th),p[1]+length[i]*s*sin(th))
        return out,pc,s,t
    def seg(i,y,z,state):
        out,pc,s,t=state
        jy,jz=joints[i];c,d=cos(th0[i]),sin(th0[i])
        a=((y-jy)*c+(z-jz)*d)*s
        b=(-(y-jy)*d+(z-jz)*c)*(1-pc)
        (py,pz),th=out[i]
        return py+a*cos(th)-b*sin(th),pz+a*sin(th)+b*cos(th)
    def fold(p,state):
        x,y,z=p
        if y>=joints[0][0]:
            # Behind the hinge the cover drops about the rear belt rail into the well.
            r=seg(0,y,z,state)
            pb=ease((state[3]-.5)/.4);ang=radians(64)*pb;k=1-.2*pb
            dy,dz=y-rail[0],z-rail[1]
            b=(rail[0]+k*(dy*cos(ang)-dz*sin(ang)),rail[1]+k*(dy*sin(ang)+dz*cos(ang)))
            w=ease((y-hinge[0])/.3)
            yy,zz=r[0]+(b[0]-r[0])*w,r[1]+(b[1]-r[1])*w
        else:
            i=next((k for k in range(nseg) if y>=joints[k+1][0]),nseg-1)
            yy,zz=seg(i,y,z,state)
            for k in range(1,nseg):
                jy=joints[k][0]
                if abs(y-jy)<.06:
                    w=ease((jy+.06-y)/.12)
                    a=seg(k-1,y,z,state);b=seg(k,y,z,state)
                    yy,zz=a[0]+(b[0]-a[0])*w,a[1]+(b[1]-a[1])*w
        return V((x*(1-.15*ease((state[3]-.2)/.5)),yy,zz))
    states=[chain(i/16) for i in range(17)]
    for n in ('convertible_top','roof_binding','roof_well_seal','backlight'):
        o=obj(n);o.shape_key_add(name='Basis',from_mix=False)
        for i in range(1,17):
            key=o.shape_key_add(name='Faltung %02d'%i,from_mix=False)
            for v,pt in zip(o.data.vertices,key.data):pt.co=fold(v.co,states[i])
            for j in (i-1,i,i+1):
                if j>16:continue
                key.value=float(i==j);key.keyframe_insert(data_path='value',frame=30+j*6)
        hide(o,1,False);hide(o,126,True)
    for t in (.3,.6,.8,1):print('Verdeck',t,[(round(p[0],3),round(p[1],3),round(degrees(th))) for p,th in chain(t)[0]])
softtop()
P={k:V(p)/1000 for k,p in json.loads((root/'hardpoints.json').read_text())['points'].items()}
def steering():
    report=[]
    for f in range(129,242):
        t=(f-129)/112
        theta=-radians(22)*sin(t*pi*2)**3
        pit=Quaternion(Z,theta)
        lever=P['drag_L']-P['sector_L']
        d=pit@lever-lever
        # Interpolate the differential steering ratio, then integrate wrt sector angle.
        hand=-(20-4/3*(theta/radians(30))**2)*theta
        for n in ('steeringwheel','steering_trim','steering_shaft','steering_segment_0','steering_segment_1','steering_segment_2'):
            o=obj(n);pose(o,Quaternion(V(o['axis']),hand),home[o],V(),f)
        pose(obj('drag_link'),Quaternion(),V(),d,f)
        for n,a,b in [('steering_damper','damper_fixed','damper_moving'),('steering_damper_rod','damper_moving','damper_fixed')]:
            axis=P[b]-P[a];fixed=a=='damper_fixed'
            pose(obj(n),axis.rotation_difference(axis+(d if fixed else -d)),P[a],V() if fixed else d,f)
        sample={'frame':f,'sector_deg':degrees(theta),'steering_wheel_deg':degrees(hand)}
        for s,side in [(1,'L'),(-1,'R')]:
            pose(obj('pitman_arm' if s>0 else 'idler_arm'),pit,P['sector_'+side],V(),f)
            a=P['tie_in_'+side];b=P['tie_out_'+side]
            c=P['cv_'+side]
            c.z=b.z
            arm=b-c;delta=a+d-c
            k=(arm.length_squared+delta.length_squared-(b-a).length_squared)/(2*arm.length*delta.length)
            assert abs(k)<=1
            phi=atan2(delta.y,delta.x)+s*acos(k)-atan2(arm.y,arm.x)
            q=Quaternion(Z,phi)
            to=c+q@arm
            assert abs((to-a-d).length-(b-a).length)<1e-6
            pose(obj('tierod_'+side),(b-a).rotation_difference(to-a-d),a,d,f)
            for n in ['knuckle_F','rotor_F','caliper_F','wheel_15x6jk_F','hubcap_F','tire_lr78_15_F','rim_barrel_F','wheel_reveal_F','steering_arm_','cv_outer_']:
                pose(obj(n+side),q,c,V(),f)
            pose(obj('boot_outer_'+side),Quaternion(Z,phi*.45),c,V(),f)
            sample[side+'_deg']=degrees(phi)
        report.append(sample)
    (root/'steering_sweep.json').write_text(json.dumps(report,indent=2))
    print('Steering',report[28],report[84])
steering()
sc.frame_set(1)
bpy.context.view_layer.update()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'eld76_bewegung.blend'),compress=True)
