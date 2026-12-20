"""Sample actual evaluated geometry over the top fold and a complete steering sweep.
The closed top rests on the belt line, so frame 30 is the contact baseline for the roof."""
import bpy,json
from pathlib import Path
from mathutils.bvhtree import BVHTree
sc=bpy.context.scene
assert 'Bewegungsstudie' in sc.name
def tree(n):
    dg=bpy.context.evaluated_depsgraph_get()
    o=bpy.data.objects['eld76_'+n].evaluated_get(dg)
    pts=[o.matrix_world@v.co for v in o.data.vertices]
    return BVHTree.FromPolygons(pts,[tuple(f.vertices) for f in o.data.polygons]),pts,o
def check(frame,part,fixed):
    moving,pts,o=tree(part)
    for k,(t,_,_) in fixed.items():
        hits=moving.overlap(t)
        if hits:
            c=[sum((pts[v] for v in o.data.polygons[i].vertices),pts[0]*0)/len(o.data.polygons[i].vertices) for i,j in hits]
            box=[[round(f(p[q] for p in c)*1000) for q in range(3)] for f in (min,max)]
            results.setdefault(part+':'+k,{})[frame]=[len(hits),box]
results={}
roof=['seat_R','trunklid','body','interior','trunk_trim','spare','quarter_RL','quarter_RR']
static={k:tree(k) for k in roof}
for f in range(30,126):
    sc.frame_set(f)
    for name in ('backlight','convertible_top'):check(f,name,static)
side_parts={}
for side in ('L','R'):
    keys=['wheelhouse_F'+side,'fender_F'+side,'body','bay_liners','frame','swaybar_F','controlarm_F_upper_'+side,'controlarm_F_lower_'+side,'damper_F'+side]
    side_parts[side]={n:tree(n) for n in keys}
for f in range(157,214):
    sc.frame_set(f)
    for side,fixed in side_parts.items():
        check(f,'tire_lr78_15_F'+side,fixed)
        check(f,'tierod_'+side,fixed)
report={'roof_frames':[30,125],'roof_parts':['backlight','convertible_top'],'roof_against':roof,
        'steering_frames':[157,213],'steering_parts':['tire_lr78_15_F','tierod_'],
        'steering_against':{s:list(parts) for s,parts in side_parts.items()},'overlaps':results}
Path(__file__).with_name('clearance.json').write_text(json.dumps(report,indent=1))
for k,v in results.items():
    base=v.get(30,[0])[0]
    worse={f:q for f,q in v.items() if q[0]>base*1.15+4}
    print(k,'baseline',base,'frames over baseline',len(worse),sorted(worse)[:1],sorted(worse)[-1:],[worse[f] for f in sorted(worse)[::12]])
