"""Linear static check of the JBeam truss under gravity, hubs fixed.
Shows soft spots and mechanisms (near-zero stiffness) without running the game.
uv run --with numpy --with scipy python -I statics.py [group ...]
"""
import json,sys
from pathlib import Path
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve

root=Path(__file__).resolve().parent
jb=json.loads((root/'testprofil/vehicles/eld76_cadillac/eld76_cadillac.jbeam').read_text())['eld76_cadillac']
rows=[r for r in jb['nodes'][1:] if isinstance(r,list)]
idx={r[0]:i for i,r in enumerate(rows)}
P=np.array([r[1:4] for r in rows])
m=np.array([r[4]['nodeWeight'] for r in rows])
group=[r[4]['group'] for r in rows]
I=[];J=[];V=[]
for a,b,o in [r for r in jb['beams'][1:] if isinstance(r,list)]:
    if o.get('eldActuator') is None and o.get('beamType')=='|BOUNDED' and o['beamSpring']==0:continue
    i,k=idx[a],idx[b]
    u=P[k]-P[i];L=np.linalg.norm(u);u/=L
    B=np.outer(u,u)*o['beamSpring']
    for (p,q,s) in ((i,i,1),(k,k,1),(i,k,-1),(k,i,-1)):
        for x in range(3):
            for y in range(3):I.append(3*p+x);J.append(3*q+y);V.append(s*B[x,y])
for a,b,*_ in [r for r in jb['hydros'][1:] if isinstance(r,list)]:
    i,k=idx[a],idx[b];u=P[k]-P[i];u/=np.linalg.norm(u);B=np.outer(u,u)*2.7e6
    for (p,q,s) in ((i,i,1),(k,k,1),(i,k,-1),(k,i,-1)):
        for x in range(3):
            for y in range(3):I.append(3*p+x);J.append(3*q+y);V.append(s*B[x,y])
n=len(rows)
if '--modes' in sys.argv:
    # Free truss. No tyre nodes, preload or contact; not a measured vehicle
    # specification. Apply balanced couples so no fixture stiffens the shell.
    from scipy.sparse import diags
    from scipy.sparse.linalg import eigsh
    K=coo_matrix((V,(I,J)),shape=(3*n,3*n)).tocsr()
    M=diags(m.repeat(3))
    torque=np.zeros((n,3))
    for pair,sign in [(('towerL','towerR'),1),(('rstL','rstR'),-1)]:
        l,r=map(idx.get,pair)
        torque[l,2]=sign*1000/(P[l,0]-P[r,0])
        torque[r,2]=-torque[l,2]
    bend=np.zeros((n,3))
    for side in ('L','R'):
        a,b,c=[idx[k+side+'1'] for k in ('r2','r6','r10')]
        bend[b,2]=-1000
        bend[a,2]=1000*P[c,1]/(P[c,1]-P[a,1])
        bend[c,2]=1000-bend[a,2]
    def compliance(f):
        return f.ravel()@spsolve(K+.001*M,f.ravel())
    print('twist %.3f deg/1000Nm, bending %.3f mm/2000N' %
          (np.degrees(compliance(torque)/1000),compliance(bend)/2))
    vals,shapes=eigsh(K,k=26,M=M,sigma=-1,which='LM')
    for lam,mode in zip(vals,shapes.T):
        if lam<.01:continue
        q=np.linalg.norm(mode.reshape(n,3),axis=1)
        hot=np.argsort(-q)[:4]
        print('%6.2f Hz %5.1f%% rail %s' % (np.sqrt(lam)/(2*np.pi),
               100*sum(q[i]**2*m[i] for i,g in enumerate(group) if g=='rail'),
               ' '.join(rows[i][0] for i in hot)))
    sys.exit()
fixed=[idx[k] for k in ('FLo','FLi','FRo','FRi','RLo','RLi','RRo','RRi')] if '--hubs' in sys.argv else [i for i,g in enumerate(group) if g=='rail']
for f in fixed:
    for x in range(3):I.append(3*f+x);J.append(3*f+x);V.append(1e12)
# Weak ground spring on every DOF, so that mechanisms show as large finite motion.
for d in range(3*n):I.append(d);J.append(d);V.append(50.)
K=coo_matrix((V,(I,J)),shape=(3*n,3*n)).tocsr()
F=np.zeros(3*n);F[2::3]=-9.81*m
u=spsolve(K,F).reshape(-1,3)
mag=np.linalg.norm(u,axis=1)
want=[a for a in sys.argv[1:] if not a.startswith('--')]
worst={}
for i,r in enumerate(rows):
    g=group[i]
    if want and g not in want:continue
    if g not in worst or mag[i]>mag[worst[g]]:worst[g]=i
for g,i in sorted(worst.items(),key=lambda kv:-mag[kv[1]])[:25]:
    print(f'{g:16} {mag[i]*1000:8.1f} mm  at {rows[i][0]:18} ({u[i,0]*1000:6.1f} {u[i,1]*1000:6.1f} {u[i,2]*1000:6.1f})')
