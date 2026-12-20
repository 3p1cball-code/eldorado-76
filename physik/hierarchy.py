"""Which moving assembly does each flexbody follow?

BeamNG ties every mesh vertex to nearby nodes of the listed groups. When those
nodes belong to assemblies that move against each other (door and body, bumper
and body, frame and body), the mesh stretches between them. This check
approximates the binding with the three nearest nodes per vertex.
uv run --with numpy --with scipy python -I hierarchy.py [--all]
"""
import json
import re
import sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree

root=Path(__file__).resolve().parent
folder=root/'testprofil'/'vehicles'/'eld76_cadillac'
jb=json.loads((folder/'eld76_cadillac.jbeam').read_text())['eld76_cadillac']
pos={};grp={}
for r in jb['nodes'][1:]:
    pos[r[0]]=np.array(r[1:4]);grp[r[0]]=r[-1]['group']
# Rigidly joined groups form one assembly.
ASSEMBLY=[('frame',r'^rail'),('body',r'^(cabin|apron|columnSupport)'),('engine',r'^engine$'),
          ('seat',r'^seat'),('rear axle',r'^(axle|hubR)'),('front L',r'^(uprightFL|hubFL)$'),
          ('front R',r'^(uprightFR|hubFR)$')]
def assembly(g):
    for name,rx in ASSEMBLY:
        if re.match(rx,g):return name
    return g
verts={}
with (folder/'eld76_cadillac.dae').open() as fp:
    for line in fp:
        if line.startswith('<source ') and '-mesh-positions"' in line[:120]:
            name=line.split('id="')[1].split('-mesh-positions')[0]
            verts[name]=np.array(line.split('>',2)[2].split('<',1)[0].split(),float).reshape(-1,3)
rows=[]
for entry in jb['flexbodies'][1:]:
    mesh,groups=entry[0],entry[1]
    if any(g.startswith(('rim','tyre')) for g in groups):continue
    keys=[k for k in pos if grp[k] in groups]
    P=np.array([pos[k] for k in keys])
    V=verts[mesh]
    d,i=cKDTree(P).query(V,k=min(3,len(P)))
    owners=np.array([[assembly(grp[keys[q]]) for q in row] for row in i])
    mixed=(owners!=owners[:,:1]).any(axis=1)
    share={}
    for a in owners[:,0]:share[a]=share.get(a,0)+1
    size=float(np.linalg.norm(V.max(0)-V.min(0)))
    rows.append(dict(mesh=mesh[6:],groups=' '.join(groups),size=size,mixed=float(mixed.mean()),
                     follow={k:round(v/len(V),2) for k,v in sorted(share.items(),key=lambda kv:-kv[1])},
                     reach=float(np.percentile(d[:,0],95))))
flag=lambda r:r['mixed']>.02 or len(r['follow'])>1
show=rows if '--all' in sys.argv else [r for r in rows if flag(r)]
print(f"{'mesh':26} {'groups':30} size  mixed  reach  follows")
for r in sorted(show,key=lambda r:(-r['mixed'],r['size'])):
    print(f"{r['mesh']:26} {r['groups'][:30]:30} {r['size']:4.2f} {100*r['mixed']:5.0f}% {1000*r['reach']:5.0f}mm  {r['follow']}")
(root/'hierarchy.json').write_text(json.dumps(rows,indent=1))
