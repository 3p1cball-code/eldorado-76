"""Seat the ribs of the front corner lamps on the lens.
In plan view the lens of eld76_corner_L/R is a prow: two facets meet at x = ±0.92 m.
details.py lays the eleven ribs out in a straight row at y = -2.782 m, so the inner ribs
float up to 18 mm in front of the lens and the ribs at the tip sink 4 mm into it.
Each rib is moved along y onto the facet behind it, top and bottom separately.
Runs in refine.py after fit, standalone (blender -b FILE -P optics.py) or in a live session.
"""
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

EMBED=.0015  # rib back 1.5 mm inside the lens: hides the facet slope across a 3 mm rib

def islands(me):
    parent=list(range(len(me.vertices)))
    def find(a):
        while parent[a]!=a:
            parent[a]=parent[parent[a]];a=parent[a]
        return a
    for e in me.edges:
        a,b=find(e.vertices[0]),find(e.vertices[1])
        if a!=b:parent[a]=b
    out={}
    for i in range(len(me.vertices)):out.setdefault(find(i),[]).append(i)
    return list(out.values())

def seat(scene):
    dg=bpy.context.evaluated_depsgraph_get()
    report=[]
    for o in scene.objects:
        base=o.name.split('.')[0]
        if not base.startswith('eld76_parking_optics_'):continue
        side=base[-1]
        corner=next(c for c in scene.objects if c.name.split('.')[0]=='eld76_corner_'+side)
        ce=corner.evaluated_get(dg)
        tree=BVHTree.FromPolygons([ce.matrix_world@v.co for v in ce.data.vertices],[tuple(p.vertices) for p in ce.data.polygons])
        me=o.data;mw=o.matrix_world.copy();inv=mw.inverted()
        for idx in islands(me):
            P=[mw@me.vertices[i].co for i in idx]
            lo,hi=min(p.z for p in P),max(p.z for p in P)
            if lo<.5:continue  # brass ribs of the parking lamp in the bumper sit correctly
            cx=sum(p.x for p in P)/len(P)
            zs=(lo+.006,hi-.006)
            shift=[]
            for z in zs:
                back=max(p.y for p in P if abs(p.z-z)<.02)
                hit=tree.ray_cast(Vector((cx,-3.5,z)),Vector((0,1,0)),2.)[0]
                assert hit is not None,(o.name,cx,z)
                shift.append(hit.y+EMBED-back)
            for i,p in zip(idx,P):
                t=(p.z-zs[0])/(zs[1]-zs[0])
                me.vertices[i].co=inv@(p+Vector((0,shift[0]+(shift[1]-shift[0])*t,0)))
            report.append((o.name,round(cx*1000),[round(s*1000,1) for s in shift]))
        me.update()
    return report

if __name__=='__main__':
    for row in seat(bpy.context.scene):print('OPTICS',*row)
