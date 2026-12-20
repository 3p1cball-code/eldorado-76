"""Put the side mouldings of front fender, door and rear quarter on one horizontal line.

The Max strips sit at 617-620 mm. The arch fitting in restore.xyz and the front lift in
refine.fair_front bent them (fender front +14 mm, quarter rear +15 mm, 5 mm step at the door).
Runs inside refine.py after returns.py, or standalone on any open scene with these meshes.
"""
import bpy
from collections import defaultdict
LINE=(.6186,0.)   # z at y=0 and slope; fit.py sets the photo line after the side fit
def _islands(me):
    p=list(range(len(me.vertices)))
    def find(i):
        while p[i]!=i:
            p[i]=p[p[i]];i=p[i]
        return i
    for e in me.edges:
        i,j=map(find,e.vertices)
        if i!=j:p[max(i,j)]=min(i,j)
    sets=defaultdict(list)
    for f in me.polygons:sets[find(f.vertices[0])].append(f.index)
    return list(sets.values())
def straighten(ob):
    assert ob.location.length<1e-6 and ob.rotation_euler.to_matrix().is_identity
    side=1 if ob.name.split('.')[0].endswith('L') else -1
    me=ob.data;done=[]
    for faces in _islands(me):
        m=me.materials[me.polygons[faces[0]].material_index]
        if not m or not m.name.startswith('eld76_chrome'):continue
        vs={v for f in faces for v in me.polygons[f].vertices}
        pts=[me.vertices[v].co for v in vs]
        ys=[q.y for q in pts];zs=[q.z for q in pts]
        if max(ys)-min(ys)<.4 or max(zs)-min(zs)>.09 or min(abs(q.x) for q in pts)<.95:continue
        zc=sum(zs)/len(zs)
        if not .6<zc<.72:continue
        my=sum(ys)/len(ys)
        b=sum((y-my)*(z-zc) for y,z in zip(ys,zs))/sum((y-my)**2 for y in ys);a=zc-b*my
        # Surface inclination of the panel just above and below the strip, sampled before editing.
        lean={}
        for y in {round(q.y,3) for q in pts}:
            xs=[]
            for z in (.59,.67):
                ok,hit,_,_=ob.ray_cast((side*1.3,y,z),(-side,0,0))
                xs.append(hit.x if ok else None)
            lean[y]=(xs[1]-xs[0])/.08 if None not in xs else 0
        before=(round((a+b*min(ys))*1000,1),round((a+b*max(ys))*1000,1))
        for v in vs:
            co=me.vertices[v].co
            dz=LINE[0]+LINE[1]*co.y-(a+b*co.y)
            co.z+=dz;co.x+=lean[round(co.y,3)]*dz
        done.append((round(min(ys)*1000),round(max(ys)*1000),before))
    me.update()
    return done
def run_all(scene):
    report={}
    for ob in scene.objects:
        base=ob.name.split('.')[0]
        if ob.type=='MESH' and base in ('eld76_fender_FL','eld76_fender_FR','eld76_door_L','eld76_door_R','eld76_quarter_RL','eld76_quarter_RR'):
            report[ob.name]=straighten(ob)
    return report
if 'sc' in globals() and 'car' in globals():
    print('Mouldings',run_all(sc),flush=True)
