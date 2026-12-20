"""Verify service manual 3-2 in the actual mesh; check clearance under symmetric bump.
Run in a disposable copy with Blender -b eld76_cadillac.blend -P ridecheck.py.
The tyre sweep is a straight vertical envelope, not a dynamic suspension solve.
"""
import bpy,json,sys
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
root=Path(bpy.data.filepath).parent
sys.path.insert(0,str(Path(__file__).parent))
from stand import stand
sc=bpy.context.scene
assert bpy.app.background
stand(sc,False)
dg=bpy.context.evaluated_depsgraph_get()
def obj(n):return sc.objects['eld76_'+n].evaluated_get(dg)
def surface(n):
    o=obj(n)
    return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(f.vertices) for f in o.data.polygons])
def ray(t,x,y,z,d):
    p=t.ray_cast((x/1000,y/1000,z/1000),(0,0,d))[0]
    return round(p.z*1000,1) if p is not None else None
frame=surface('frame')
axle=surface('rearaxle')
report={}
for side,s in [('L',1),('R',-1)]:
    rear=[]
    for x in range(475,671,5):
        beam=ray(frame,x*s,1497,430,1)
        tube=ray(axle,x*s,1497,520,-1)
        if beam and tube:rear.append([x*s,beam,tube,round(beam-tube,1)])
    print('REAR',side,rear)
    report['rear_'+side]=rear
    for tag in 'FR':
        code=tag+side
        tire=obj('tire_lr78_15_'+code)
        # Sweep the true tread and both shoulders as a solid envelope of revolution.
        points=[tire.matrix_world@v.co for v in tire.data.vertices]
        c=tire.matrix_world.translation
        radius={}
        for p in points:
            dx=round((p.x-c.x)*1000)
            radius[dx]=max(radius.get(dx,0),((p.y-c.y)**2+(p.z-c.z)**2)**.5)
        hits={}
        for name in ['wheelhouse_'+code,'fender_'+code if tag=='F' else 'quarter_'+code,'frame','body','underpan','bay_liners' if tag=='F' else 'trunk_trim']:
            part=surface(name)
            best=[1000]
            for dx,r in radius.items():
                if r<.235:continue
                x=c.x+dx*.001
                for dy in range(-350,351,5):
                    if abs(dy)>=r*1000:continue
                    z=c.z+(r*r-(dy*.001)**2)**.5
                    p=part.ray_cast((x,c.y+dy*.001,z-.0001),(0,0,1),.2)[0]
                    if p and p.z-z<best[0]*.001:best=[round((p.z-z)*1000,1),[round(q*1000) for q in p]]
            if best[0]<200:hits[name]=best
        print('BUMP',code,hits,flush=True)
        report[code]=hits
if '--save-basis' in sys.argv:
    bpy.ops.wm.save_as_mainfile(filepath=str(root/'basis.blend'),compress=True)
(root/'ridecheck.json').write_text(json.dumps(report,indent=2))
