"""Compare the simulated top with the planned path (folding.py) and check the
mesh switching. The renderer is not available in console.x64; ansicht.py checks
the meshes against the body along the same path."""
from pathlib import Path
import json
import sys
import numpy as np
import folding
import skin

root=Path(__file__).resolve().parent
log=Path(sys.argv[1] if len(sys.argv)>1 else 'probe.log').read_text().splitlines()
poses={};roof={};eyes=[]
for line in log:
    if line.startswith('FRAME '):
        tag=line.split()[1]
        assert ' broken=0 ' in line and ' groups= ' in line,line
        roof[tag]=float(line.split('roof=')[1].split()[0])
        eyes.append(np.fromstring(line.split('eye=')[1],sep=' '))
    if line.startswith('PT '):
        _,tag,key,coords=line.split(' ',3)
        poses.setdefault(tag,{})[key]=np.fromstring(coords,sep=' ')
for expected in ['start 0 1 0','moving 0 1 1','late 0 1 1','down 1 0 0','end 0 1 0']:
    assert 'COVER '+expected in log,expected
assert len(eyes)==25 and np.max(np.abs(np.array(eyes)-[.403,.106,1.215]))<.005
j=json.loads(skin.dae.with_suffix('.jbeam').read_text())['eld76_cadillac']
rest={r[0]:np.array(r[1:4]) for r in j['nodes'][1:]}
worst=(0,'')
for tag,pts in poses.items():
    t=folding.ease(roof[tag])
    for key,q in pts.items():
        if not key.startswith('bow'):continue
        planned=np.array(folding.pose(int(key[3]),rest[key],t))
        d=np.linalg.norm(planned-q)
        if d>worst[0]:worst=(d,f'{key} at {tag} (stroke {t:.3f})')
reclose=max(np.linalg.norm(poses['start'][k]-q) for k,q in poses['end'].items() if k.startswith('bow'))
print('Largest deviation from the planned top path %.1f mm, %s; closing error %.2f mm'%(worst[0]*1000,worst[1],reclose*1000))
assert worst[0]<.020 and reclose<.003
def fit(tag,prefix):
    keys=[k for k in poses[tag] if k.startswith(prefix)]
    p=np.array([rest[k] for k in keys]);q=np.array([poses[tag][k] for k in keys])
    u,_,v=np.linalg.svd((p-p.mean(0)).T@(q-q.mean(0)))
    r=u@np.diag([1,1,np.linalg.det(u@v)])@v
    return lambda x:(x-p.mean(0))@r+q.mean(0)
mesh=skin.load()
mapping=json.loads((root/'mapping.json').read_text())['flexbodies']
for side in ('L','R'):
    transform=fit('open','door'+side+'_')
    for part in ('door_inlay_','door_jamb_','door_'):
        name=part+side
        assert mapping[name]==['door'+side]
        p=mesh[name].reshape(-1,3)
        assert np.linalg.norm(transform(p)-p,axis=1).max()>1.25
for angle in (-5,0,5):
    ray=(0,-1,np.tan(np.deg2rad(angle)))
    a,b=[skin.Skin(mesh,[k]).cast(eyes[0],ray) for k in ('windshield_int','windshield')]
    assert a[1]>b[1] and skin.Skin(mesh,['dashboard','seat_FL']).cast(eyes[0],ray,.95) is None
