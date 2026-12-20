"""Compare the built master against the fingerprint of Alex' live scene (live_fingerprint.json)."""
import bpy,json
from pathlib import Path
root=Path(__file__).parent
live=json.loads((root/'live_fingerprint.json').read_text())
sc=bpy.context.scene
mine={}
for o in sc.objects:
    if o.type=='MESH' and o.name.startswith('eld76_'):
        vs=o.data.vertices
        mine[o.name]=[len(vs),round(sum(v.co.x+2*v.co.y+3*v.co.z for v in vs),3),[round(q,4) for q in o.location],[round(q,4) for q in o.rotation_euler],[round(q,4) for q in o.scale],len(o.data.polygons)]
print('only live',sorted(set(live)-set(mine)))
print('only master',sorted(set(mine)-set(live)))
for n in sorted(set(live)&set(mine)):
    a,b=live[n],mine[n]
    if a[0]!=b[0] or a[5]!=b[5] or abs(a[1]-b[1])>.01 or a[2:5]!=b[2:5]:print('differs',n,a,b)
