"""Triangle cache of the test DAE (world space, metres) and ray sampling of the skin.
Nodes placed with these helpers follow later corrections of the Blender master.
"""
from pathlib import Path
import numpy as np

root=Path(__file__).resolve().parent
dae=root/'testprofil'/'vehicles'/'eld76_cadillac'/'eld76_cadillac.dae'
cache=root/'skin_cache.npz'

def load():
    """{mesh name without prefix: (N,3,3) triangle corners}."""
    if cache.exists() and cache.stat().st_mtime>dae.stat().st_mtime:
        data=np.load(cache)
        return {k:data[k] for k in data.files}
    tris={};pos=None;name=None;stride=0;parts=[]
    with dae.open() as fp:
        for line in fp:
            if line.startswith('<geometry '):
                if name:tris[name]=np.concatenate(parts)
                name=line.split('name="')[1].split('"')[0][6:];parts=[]
            elif line.startswith('<source ') and '-mesh-positions"' in line[:120]:
                pos=np.array(line.split('>',2)[2].split('<',1)[0].split(),float).reshape(-1,3)
            elif line.startswith('<triangles '):
                stride=line.count('<input ')
            elif line.startswith('<input '):
                stride+=1
            elif line.startswith('<p>'):
                idx=np.array(line[3:].split('<',1)[0].split(),int)[::stride].reshape(-1,3)
                parts.append(pos[idx])
    tris[name]=np.concatenate(parts)
    np.savez(cache,**tris)
    return tris

class Skin:
    """Ray casts against the triangles of a set of meshes (Moeller-Trumbore)."""
    def __init__(self,tris,names):
        self.t=np.concatenate([tris[n] for n in names])
        self.lo=self.t.min(axis=1);self.hi=self.t.max(axis=1)
    def cast(self,o,d,reach=4.,last=False):
        o=np.asarray(o,float);d=np.asarray(d,float);d=d/np.linalg.norm(d)
        # Coarse filter: triangle boxes that touch the ray segment's box.
        end=o+d*reach
        lo=np.minimum(o,end)-1e-3;hi=np.maximum(o,end)+1e-3
        m=np.all((self.hi>=lo)&(self.lo<=hi),axis=1)
        t=self.t[m]
        if not len(t):return None
        e1=t[:,1]-t[:,0];e2=t[:,2]-t[:,0]
        p=np.cross(d,e2);det=(e1*p).sum(1)
        ok=abs(det)>1e-12
        inv=np.where(ok,1/np.where(ok,det,1),0)
        s=o-t[:,0];u=(s*p).sum(1)*inv
        q=np.cross(s,e1);v=(q*d).sum(1)*inv
        dist=(e2*q).sum(1)*inv
        hit=ok&(u>=0)&(v>=0)&(u+v<=1)&(dist>0)&(dist<reach)
        if not hit.any():return None
        k=dist[hit].max() if last else dist[hit].min()
        return o+d*k
    def side(self,y,z,s,start=1.3):
        """Outer skin point on side s (+1 driver) at station y, height z."""
        return self.cast((s*start,y,z),(-s,0,0),start)
    def top(self,x,y,start=1.7,reach=1.6):
        return self.cast((x,y,start),(0,0,-1),reach)
    def bottom(self,x,y,start=0.,reach=1.5):
        return self.cast((x,y,start),(0,0,1),reach)
    def end(self,x,z,sign,start=3.2):
        """Outermost point at the front (sign -1) or the rear (sign +1)."""
        return self.cast((x,sign*start,z),(0,-sign,0),start)
