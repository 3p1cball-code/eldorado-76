"""Measure the actual wheel profile and lip in side projection, in millimetres."""
import bpy,math,sys,json
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Vector as V
root=Path(bpy.data.filepath).parent
sc=bpy.context.scene
if '--unloaded' in sys.argv or '--loaded' in sys.argv:
    sys.path.insert(0,str(Path(__file__).parent))
    from stand import stand
    stand(sc,'--loaded' in sys.argv)
dg=bpy.context.evaluated_depsgraph_get()
def obj(name):return sc.objects['eld76_'+name].evaluated_get(dg)
def tree(o):return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(f.vertices) for f in o.data.polygons])
report={}
for code in ('FL','FR','RL','RR'):
    s=1 if code[-1]=='L' else -1
    tyre=obj('tire_lr78_15_'+code)
    c=tyre.location*1000
    lip=obj(('fender_' if code[0]=='F' else 'quarter_')+code)
    me=tyre.data
    ring={j for f in me.polygons if me.materials[f.material_index].name.endswith('whitewall') for j in f.vertices}
    rr=[1000*math.hypot(me.vertices[j].co.y,me.vertices[j].co.z) for j in ring]
    widths=[v.co.x*1000 for v in me.vertices]
    heights=[v.co.z*1000+c.z for v in me.vertices]
    def edge(deg):
        a=math.radians(deg)
        for r in range(220,560):
            hit,p,_,_=lip.ray_cast((1.2*s,.001*(c.y+r*math.sin(a)),.001*(c.z+r*math.cos(a))),(-s,0,0))
            if hit and abs(p.x)>.84:return r
    rad={deg:edge(deg) for deg in range(-90,91,5)}
    body=tree(tyre)
    hits={other:len(body.overlap(tree(obj(other)))) for other in ['wheelhouse_'+code,lip.name[6:],'body','frame']}
    row=dict(width=round(max(widths)-min(widths),2),outboard=round(max(s*x for x in widths)+abs(c.x),2),
             floor=round(sc.objects['Slate'].location.z*1000,2),bottom=round(min(heights),2),top=round(max(heights),2),
             whitewall=[round(min(rr),2),round(max(rr),2)],lip_radius=rad,hits=hits)
    print('RAD',code,{k:v for k,v in row.items() if k!='lip_radius'},[rad[a] for a in (-90,-45,0,45,90)])
    report[code]=row
if (root/'pipe_live.json').exists():
    o=obj('downpipe_L')
    src=json.loads((root/'pipe_live.json').read_text())
    delta=max((o.matrix_world@v.co-V(q)).length for v,q in zip(o.data.vertices,src,strict=True))
    print('PIPE',delta*1000,'mm max. diff, lowest z',min((o.matrix_world@v.co).z for v in o.data.vertices)*1000)
(root/sys.argv[-1]).write_text(json.dumps(report,indent=2))
