"""Step across the top seams at rest: difference of the sag of the nodes on
both sides of each cut, from the FOLD log (PT start). A step there shows as a
kink in the welt and a crease in the cloth."""
import json
import sys
from pathlib import Path
import numpy as np

log=Path(sys.argv[1] if len(sys.argv)>1 else 'probe.log').read_text().splitlines()
j=json.loads(Path('testprofil/vehicles/eld76_cadillac/eld76_cadillac.jbeam').read_text())['eld76_cadillac']
rest={r[0]:np.array(r[1:4]) for r in j['nodes'][1:]}
now={}
for line in log:
    if line.startswith('PT start '):
        _,_,key,coords=line.split(' ',3)
        now[key]=np.fromstring(coords,sep=' ')
def sag(keys):return np.array([now[k]-rest[k] for k in keys])
pairs=[(['bow0_3','bow0_4','bow0_5'],['bow1_0','bow1_1','bow1_2']),
       (['bow1_3','bow1_4','bow1_5'],['bow2_0','bow2_1','bow2_2']),
       (['bow2_3','bow2_4','bow2_5'],['bow3_0_0','bow3_0_2','bow3_0_4'])]
for i,(a,b) in enumerate(pairs):
    d=sag(a)-sag(b)
    print('seam %d: step between the sections %.2f mm (largest node pair), sag %.1f / %.1f mm'%(
        i,1000*np.linalg.norm(d,axis=1).max(),1000*np.linalg.norm(sag(a),axis=1).max(),1000*np.linalg.norm(sag(b),axis=1).max()))
