import bpy,bmesh
from pathlib import Path
from collections import Counter
def cycles(bm):
    free={e for e in bm.edges if e.is_boundary};rings=[]
    while free:
        e=free.pop();v=e.verts[0];path=[v];cur=e.other_vert(v)
        while cur!=v:
            path.append(cur)
            nxt=next((k for k in cur.link_edges if k in free),None)
            if not nxt:break
            free.remove(nxt);cur=nxt.other_vert(cur)
        rings.append(path)
    return sorted(rings,key=len,reverse=True)
if __name__=='__main__':
    for o in bpy.data.collections['vehicles/eld76_cadillac/eld76_cadillac.dae'].all_objects:
        if o.name.endswith(('_R','FR','RL','RR')) or o.modifiers[0].type=='SOLIDIFY':continue
        bm=bmesh.new();bm.from_mesh(o.data)
        rings=cycles(bm)
        if rings:
            print(o.name[6:],len(rings),[(len(r),*[round(fn(v.co[i] for v in r)*1000) for fn in (min,max) for i in range(3)]) for r in rings[:3]])
        bm.free()
