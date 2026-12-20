"""Torsion, bending and lowest structural modes of two resolved trusses
(dump_*.json from stockdump.lua), with identical load cases.

Loads act on the frame nodes near each axle line, so suspension, tyres and
anti-roll bars do not enter. Free-free solve with a tiny mass shift.
Linear, no preload and no contact: a relative comparison, not a vehicle spec.
uv run --with numpy --with scipy python -I compare.py
"""
import json
from pathlib import Path
import numpy as np
from scipy.sparse import coo_matrix,diags
from scipy.sparse.linalg import spsolve,eigsh

root=Path(__file__).resolve().parent/'vergleich_stock'
cases={'fullsize':dict(frame=lambda n:n['part']=='fullsize_frame',
                       shell=lambda n:n['part'] in ('fullsize_frame','fullsize_body')),
       'eld76_cadillac':dict(frame=lambda n:n['group'] in ('rail','railMount'),
                             shell=lambda n:n['group'] in ('rail','railMount','cabin','cabinMount','apron'))}

jb=json.loads((root.parent/'testprofil/vehicles/eld76_cadillac/eld76_cadillac.jbeam').read_text())['eld76_cadillac']
groupof={r[0]:r[-1]['group'] for r in jb['nodes'][1:]}

def analyse(name):
    d=json.loads((root/f'dump_{name}.json').read_text())
    nodes=sorted(d['nodes'],key=lambda n:n['cid'])
    if name=='eld76_cadillac':
        # The resolved node table carries no group; take it from the JBeam.
        for nd in nodes:nd['group']=groupof.get(nd['name'],'wheel')
    idx={n['cid']:i for i,n in enumerate(nodes)}
    P=np.array([[n['x'],n['y'],n['z']] for n in nodes])
    m=np.array([n['m'] for n in nodes])
    n=len(nodes)
    I=[];J=[];V=[]
    for b in d['beams']:
        if b['k']<=0 or b['k']>=1e8:continue
        i,k=idx[b['a']],idx[b['b']]
        u=P[k]-P[i];L=np.linalg.norm(u)
        if L<1e-4:continue
        B=np.outer(u,u)/L**2*b['k']
        for p,q,s in ((i,i,1),(k,k,1),(i,k,-1),(k,i,-1)):
            for x in range(3):
                for y in range(3):I.append(3*p+x);J.append(3*q+y);V.append(s*B[x,y])
    K=coo_matrix((V,(I,J)),shape=(3*n,3*n)).tocsr()
    M=diags(m.repeat(3))
    wheel=np.array([nd['wheel'] for nd in nodes])
    ys=P[wheel,1]
    yF,yR=ys.min()+(ys.max()-ys.min())*.0,ys.max()
    # Axle lines from the wheel node clusters.
    yF=np.median(ys[ys<np.median(ys)]);yR=np.median(ys[ys>np.median(ys)])
    frame=np.array([cases[name]['frame'](nd) for nd in nodes])
    shell=np.array([cases[name]['shell'](nd) for nd in nodes])
    def window(y,w=.3):return frame&(abs(P[:,1]-y)<w)&(abs(P[:,0])>.15)
    A=K+M*1e-3
    def solve(F):return spsolve(A,F.ravel()).reshape(n,3)
    # Twist: +1000 Nm about the long axis at the front axle, -1000 Nm at the rear.
    F=np.zeros((n,3))
    for y,sign in ((yF,1),(yR,-1)):
        sel=np.where(window(y))[0]
        x=P[sel,0];arm=(x*x).sum()
        F[sel,2]=sign*1000*x/arm
    u=solve(F)
    twist=np.degrees((F*u).sum()/1000)
    if name=='eld76_cadillac':
        # Where the twist energy goes: the weak links of the shell.
        cname={nd['cid']:nd['name'] for nd in nodes}
        def tag(k):
            import re
            k=re.sub(r'(?<=[A-Za-z])\d+','#',k)
            return re.sub(r'[LR](?=\d|$|#)','',k)
        share={}
        single=[]
        total=0
        for b in d['beams']:
            if b['k']<=0 or b['k']>=1e8:continue
            i,k=idx[b['a']],idx[b['b']]
            e=P[k]-P[i];L=np.linalg.norm(e)
            if L<1e-4:continue
            dl=(u[k]-u[i]).dot(e)/L
            w=.5*b['k']*dl*dl
            key=' - '.join(sorted((tag(cname[b['a']]),tag(cname[b['b']]))))
            single.append((w,cname[b['a']],cname[b['b']],b['k']))
            share[key]=share.get(key,0)+w;total+=w
        for key,w in sorted(share.items(),key=lambda t:-t[1])[:8]:
            print(f'  twist energy {100*w/total:5.1f}%  {key}')
        for w,a,b_,k in sorted(single,reverse=True)[:30]:
            print(f'    {100*w/total:4.1f}% {a}-{b_} k={k:.0f}')
    # Bending: 2000 N down mid-wheelbase, reacted at both axle windows in
    # moment balance (the windows are not symmetric about the middle).
    F=np.zeros((n,3))
    mid=np.where(window((yF+yR)/2,.35))[0]
    ends=[np.where(window(y,.35))[0] for y in (yF,yR)]
    ym=P[mid,1].mean();y1,y2=(P[s,1].mean() for s in ends)
    f2=2000*(ym-y1)/(y2-y1);f1=2000-f2
    for sel,f in ((mid,-2000),(ends[0],f1),(ends[1],f2)):F[sel,2]+=f/len(sel)
    u=solve(F)
    bend=(F*u).sum()/2000*1000
    # Bare frame and body shell, own node masses only (a body-in-white proxy).
    keep=np.where(shell)[0]
    dofs=np.concatenate([3*keep+q for q in range(3)])
    dofs.sort()
    Ks=K[dofs][:,dofs];Ms=diags(m[keep].repeat(3))
    vals,shapes=eigsh(Ks,k=14,M=Ms,sigma=-1,which='LM')
    modes=[(np.sqrt(l)/(2*np.pi),1.0) for l in sorted(vals) if l>1]
    return dict(mass=m.sum(),wheelbase=yR-yF,twist=twist,bend=bend,modes=modes[:4],
                nodes=int(frame.sum()),k_twist=1/twist*1000,shellmass=m[shell].sum())

for name in cases:
    r=analyse(name)
    print(f"{name:15} mass {r['mass']:6.0f} kg  wheelbase {r['wheelbase']:.2f} m  "
          f"twist {r['twist']:.3f} deg/kNm ({r['k_twist']:.0f} Nm/deg)  bend {r['bend']:.2f} mm/2kN  "
          f"shell {r['shellmass']:.0f} kg, modes "+' '.join(f'{f:.1f}' for f,p in r['modes'])+' Hz')
