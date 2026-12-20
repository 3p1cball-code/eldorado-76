"""Position-index connected components of the L67 exporter, independent of UV seams."""
from collections import defaultdict, Counter
import numpy as np
import folding

def decode(lines):
    arrays=[]
    result={}
    for l in lines:
        if l.startswith('<source '):
            dim=3 if len(arrays)<2 else 2
            arrays.append(np.fromstring(l.split('>',2)[2].split('<')[0],sep=' ').reshape(-1,dim))
        if l.startswith('<triangles '):
            mat=l.split('material="')[1].split('-material')[0].removeprefix('eld76_')
        if l.startswith('<p>'):
            ix=np.fromstring(l[3:].split('<')[0],dtype=int,sep=' ').reshape(-1,3,len(arrays))
            result[mat]=np.concatenate([a[ix[:,:,i]] for i,a in enumerate(arrays)],axis=2)
    return result

def encode(name,mesh,parts):
    """Reindex vertices after cutting. Keep hard edges by indexing normals per corner."""
    data=np.concatenate(list(mesh.values())).reshape(-1,next(iter(mesh.values())).shape[-1])
    assert np.isfinite(data).all()
    p,ids=np.unique(data[:,:3].round(8),axis=0,return_inverse=True)
    ids=ids.ravel()
    a,b,c=ids.reshape(-1,3).T
    assert not np.any((a==b)|(a==c)|(b==c)),name
    parts[name].update(vertices=len(p),triangles=len(ids)//3,materials=['eld76_'+m for m in mesh])
    root=name+'-mesh'
    yield f'<geometry id="{root}" name="{name}"><mesh>\n'
    sources=[('positions',p),('normals',data[:,3:6])]
    sources.extend(('uv'+str((i-6)//2),data[:,i:i+2]) for i in range(6,data.shape[1],2))
    for stem,a in sources:
        key=root+'-'+stem
        attrs='XYZ' if a.shape[1]==3 else 'ST'
        values=' '.join('%.8g'%v for v in a.ravel())
        yield f'<source id="{key}"><float_array id="{key}-array" count="{a.size}">{values}</float_array>\n'
        params=''.join(f'<param name="{c}" type="float"/>' for c in attrs)
        yield f'<technique_common><accessor source="#{key}-array" count="{len(a)}" stride="{len(attrs)}">{params}</accessor></technique_common></source>\n'
    yield f'<vertices id="{root}-verts"><input semantic="POSITION" source="#{root}-positions"/></vertices>\n'
    start=0
    for mat,t in mesh.items():
        yield f'<triangles material="eld76_{mat}-material" count="{len(t)}"><input semantic="VERTEX" source="#{root}-verts" offset="0"/><input semantic="NORMAL" source="#{root}-normals" offset="1"/>\n'
        for i in range(len(sources)-2):
            yield f'<input semantic="TEXCOORD" source="#{root}-uv{i}" offset="{i+2}" set="{i}"/>\n'
        stop=start+3*len(t)
        ix=np.column_stack([ids[start:stop]]+[np.arange(start,stop)]*(len(sources)-1))
        yield '<p>'+' '.join(map(str,ix.ravel()))+'</p></triangles>\n'
        start=stop
    yield '</mesh></geometry>\n'

def clip(t,cut,sign):
    """Clip both sides of a folding seam at exactly the same Y, including UVs."""
    # The source bow at -47 mm is offset by float rounding, and its inner
    # skin is 0.4 mm further back. Snap the complete row before intersecting
    # edges, or DAE quantisation collapses slivers into zero-area triangles.
    t=t.copy()
    y=t[:,:,1]
    y[abs(y-cut)<.0005]=cut
    d=sign*(t[:,:,1]-cut)
    result=list(t[d.min(1)>=0])
    for tri in t[(d.min(1)<0)&(d.max(1)>0)]:
        poly=[]
        for a,b in zip(tri[[2,0,1]],tri):
            if (a[1]-cut)*(b[1]-cut)<0:
                v=a+(b-a)*((cut-a[1])/(b[1]-a[1]))
                v[1]=cut
                v[3:6]/=max(1e-10,np.linalg.norm(v[3:6]))
                poly.append(v)
            if sign*(b[1]-cut)>=0:poly.append(b)
        for k in range(2,len(poly)):result.append(np.array([poly[0],poly[k-1],poly[k]]))
    return np.array(result).reshape(-1,3,t.shape[2])

def gusset(t,i):
    """Fold returns from both canvas skins to their common hinge line.
    Each half stays in its own frame, even when the rails reverse direction.
    """
    tris=[]
    for j,(y,z) in enumerate(folding.seams):
        if j not in (i-1,i):continue
        inset=.006 if i>j else -.006
        for tri in t[np.sum(t[:,:,1]==y,axis=1)==2]:
            a,b=tri[tri[:,1]==y,:3]
            if abs(a[0]-b[0])<1e-7:continue
            c,d=np.array([a[0],y,z]),np.array([b[0],y,z])
            # A shallow V keeps the two returns from lying on the same plane.
            m,n=(a+c)*.5,(b+d)*.5
            m[1]+=inset
            n[1]+=inset
            tris.extend([(a,b,m),(m,b,n),(m,n,c),(c,n,d)])
    p=np.asarray(tris)
    p=np.concatenate([p,p[:,::-1]])
    normal=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
    length=np.linalg.norm(normal,axis=1)
    normal/=np.maximum(length,1e-12)[:,None]
    return np.concatenate([p,np.repeat(normal[:,None,:],3,1),p[:,:,[0,2]]],axis=2)[length>1e-10]

def loft(rows):
    """Closed solid through horizontal contour rings, counterclockwise from above."""
    rows=np.asarray(rows,float)*.001
    n=rows.shape[1]
    tris=[]
    for a,b in zip(rows,rows[1:]):
        for j in range(n):tris.extend([(a[j-1],a[j],b[j]),(a[j-1],b[j],b[j-1])])
    for j in range(2,n):
        tris.extend([(rows[0,0],rows[0,j],rows[0,j-1]),(rows[-1,0],rows[-1,j-1],rows[-1,j])])
    t=np.array(tris)
    normals=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
    lengths=np.linalg.norm(normals,axis=1)
    normals/=np.maximum(lengths,1e-12)[:,None]
    return np.concatenate([t,np.repeat(normals[:,None,:],3,1),t[:,:,[0,2]]],2)[lengths>1e-10]

def oval(rows,exponent=.45):
    angles=np.arange(40)*np.pi/20
    def power(x):return np.sign(x)*abs(x)**exponent
    return loft([np.column_stack([x+w*power(np.cos(angles)),y+d*power(np.sin(angles)),np.full(40,z)])
                 for z,x,y,w,d in rows])

def jamb(s):
    # Closed rear end of the door between the inner card and the skin. Only
    # the last 68 mm: a slab through the whole door showed through the
    # window slot along the top edge (round 8). The glass runs inside it.
    stations=[(354,904,865,965),(380,890,858,975),(400,882,854,982),(420,874,850,989),
              (480,856,838,997),(560,840,823,999),(660,825,810,999),(760,821,804,997),
              (850,823,803,991),(910,838,806,981),(935,848,810,972)]
    rows=[];seals=[]
    for z,a,lip,b in stations:
        rows.append([(a,460,z),(b-12,460,z),(b-10,505,z),(b-3,523,z),(b-8,528,z),(lip+12,528,z),(lip,520,z),(a,503,z)])
        seals.append([(lip+11,522,z),(lip+20,522,z),(lip+20,530,z),(lip+11,530,z)])
    def box(a,b,c,d,e,f):
        return loft([[(a,c,z),(b,c,z),(b,d,z),(a,d,z)] for z in (e,f)])
    body=loft(rows)
    # Top face below the window slot in the dark of the channel.
    cap=np.all(np.abs(body[:,:,2]-.935)<1e-6,axis=1)
    pieces={'leather':body[~cap],'reveal':np.concatenate([loft(seals),body[cap],box(912,956,528,531,672,707)]),
            'satin':np.concatenate([box(899,966,527,530,650,672),box(899,966,527,530,707,730),
                                    box(899,912,527,530,672,707),box(936,963,531,533,680,694)])}
    if s<0:
        for key,t in pieces.items():
            t[:,:,[0,3]]*=-1
            pieces[key]=t[:,::-1]
    return pieces

def pillar(s):
    """Painted hinge pillar between the kick panel and the fender, in front of
    the swept path of the door (its front corner reaches y=-0.958 at 63°).
    Missing in the source model: with the door open the wheelhouse and the
    engine bay showed below the windshield post."""
    # Folded return of the firewall. The old 185 mm deep block protruded
    # through the lower and upper radii of the fender (x=967 and 962 mm).
    rows=[]
    for z,x in [(360,899),(420,925),(600,942),(810,938),(910,917),(992,881)]:
        # Fan the end caps from the inside bend. Taper the top below the
        # hood, closing the last sightline over the return at z=975 mm.
        ring=[(849,-964),(844,-920),(808,-920),(800,-960),(700,-982),
              (700,-995),(x-22,-993),(x,-985),(x,-972)]
        rows.append([(a,b,z-(max(a-830,0)*.45 if z==992 else 0)) for a,b in ring])
    t=loft(rows)
    t=np.concatenate([t,np.zeros(t.shape[:2]+(2,))],axis=2)
    t[:,:,8:10]=(.022,.636)   # paint palette slot of the body (eld76_main UV1)
    if s<0:
        t[:,:,[0,3]]*=-1
        t=t[:,::-1]
    return t

def smooth(t,limit=.55):
    # Average unit normals across the position seam, keeping sharp creases
    # and the reverse shell separate. Do not mix in the thin return triangles.
    p=t[:,:,:3]
    n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
    n/=np.maximum(np.linalg.norm(n,axis=1)[:,None],1e-12)
    _,ids=np.unique(p.reshape(-1,3),axis=0,return_inverse=True)
    ids=ids.ravel()
    neighbours=defaultdict(list)
    for i,k in enumerate(ids):neighbours[k].append(i//3)
    for i,k in enumerate(ids):
        v=n[neighbours[k]]
        keep=v[(v@n[i//3])>limit]
        if len(keep):
            normal=keep.sum(0)
            t[i//3,i%3,3:6]=normal/np.linalg.norm(normal)
    return t

def upholstery(name,mesh):
    t=mesh['leather']
    if name in ('seat_FL','seat_FR'):
        # Keep the two discrete release fittings, without cutting arbitrary
        # material lines through the upholstered back.
        chrome=mesh['chrome']
        p,ix=np.unique(chrome[:,:,:3].reshape(-1,3),axis=0,return_inverse=True)
        mask=np.zeros(len(chrome),bool)
        for island in islands(len(p),ix.reshape(-1,3)):
            if len(island)>40 and chrome[island,:,2].min()>.90:mask[island]=True
        assert 100<mask.sum()<150
        t=np.concatenate([t,chrome[~mask]])
        mesh['chrome']=chrome[mask]
        s=1 if name.endswith('L') else -1
        core=oval([(z,s*398,y,w,d) for z,y,w,d in [
            (482,269,270,24),(540,250,302,54),(575,237,303,77),(610,248,303,78),(730,264,303,78),
            (820,304,305,85),(895,346,305,79),(955,381,304,60),(990,394,288,42),(1014,400,251,26)]])
    elif name=='seat_F':
        core=oval([(442,0,-58,654,182),(450,0,-56,681,192),(462,0,-51,694,195),(510,0,-42,701,209),
                   (545,0,-46,698,205),(568,0,-55,667,168)])
    else:
        core=np.concatenate([oval([(427,0,702,676,140),(460,0,706,716,182),(512,0,719,717,186),
                                   (555,0,732,680,165)]),
                             oval([(545,0,927,633,49),(578,0,926,651,55),(610,0,959,656,44),
                                   (651,0,996,662,36),(802,0,1064,661,44),
                                   (914,0,1144,651,49),(961,0,1186,608,34)])])
    if t.shape[2]>8:core=np.pad(core,((0,0),(0,0),(0,t.shape[2]-8)))
    mesh['leather']=smooth(np.concatenate([t,core]))

def tack_fit(canvas,body):
    """Measure the well at the outer hem stations of atelier/softtop.py.
    Follow the rolled edge around each corner rather than extending a skirt
    vertically into the hole. The same displacement field fits the binding.
    """
    v=np.unique(canvas[:,:,:3].reshape(-1,3),axis=0)
    x,y,_=v.T
    u=x/.836
    back=v[abs(y-1.780+.120*u**2+.076*u**8)<1e-6]
    side=v[(abs(abs(x)-.862+.026*(y-1.082)/.502)<1e-6)&(y<1.583)&(y>1.081)]
    assert len(back)==41 and len(side)==38
    # np.unique sorted the stations by X, from the left of the array to the right.
    hem=np.concatenate([side[side[:,0]<0],back,side[side[:,0]>0]])
    offsets=[]
    for p in hem:
        direction=np.maximum(np.abs(p[:2])-[.675,1.51],0)
        direction[0]*=np.sign(p[0])
        direction/=np.linalg.norm(direction)
        def surface(d):
            return body.top(*(p[:2]+d*direction),1.08,.17)
        lo,hi=-.035,.070
        assert surface(lo) is None and surface(hi) is not None,p
        for _ in range(11):
            mid=(lo+hi)/2
            if surface(mid) is None:lo=mid
            else:hi=mid
        # 12 mm of purchase, chrome centre 2 mm above the body. Blend out
        # at the quarter window, whose forward seam must stay fixed.
        delta=surface(hi+.012)-p
        delta[2]+=.002
        offsets.append(delta*folding.ease((p[1]-1.082)/.12))
    offsets=np.array(offsets)
    # Check between stations too: the straight chord at a convex corner
    # must still land on the deck, inside the 5 mm radius of the moulding.
    edge=hem+offsets
    for a,b in zip(edge,edge[1:]):
        for f in (.25,.5,.75):
            x,y,z=a+f*(b-a)
            if y<1.202:continue
            hit=body.top(x,y,1.08,.17)
            assert hit is not None and 0<z-hit[2]<.005,(x,y,z,hit)
    return hem,offsets

def fit_hem(t,fit):
    hem,offsets=fit
    p,ids=np.unique(t[:,:,:3].reshape(-1,3),axis=0,return_inverse=True)
    # Closest point on the edge polyline, shared by inner and outer cloth,
    # piping, welt and cap. Fade out before reaching the rear glass.
    dist=np.full(len(p),1.)
    shift=np.zeros_like(p)
    for i,(a,b) in enumerate(zip(hem,hem[1:])):
        d=b-a
        u=np.clip(((p-a)@d)/(d@d),0,1)[:,None]
        r=np.linalg.norm(p-a-u*d,axis=1)
        m=r<dist
        shift[m]=offsets[i]+u[m]*(offsets[i+1]-offsets[i])
        dist[m]=r[m]
    w=np.clip((.158-dist)/.14,0,1)
    p+=shift*(w*w*(3-2*w))[:,None]
    t[:,:,:3]=p[ids.ravel()].reshape(-1,3,3)

def true_grip(t):
    """Measure the outside at a common depth, not the uneven vertex sampling."""
    from skin import Skin
    x,y,z=t[:,:,:3].transpose(2,0,1)
    r=np.hypot(x,y)
    grip=Skin({'grip':t[r.max(1)>.15,:,:3]},['grip'])
    angles=np.arange(180)*np.pi/90
    measured=[]
    for angle in angles:
        d=np.array([np.cos(angle),np.sin(angle),0])
        hit=grip.cast(.18*d+[0,0,-.001],-d,.02)
        assert hit is not None
        measured.append(hit@d)
    # Bring this section to a circle without squashing the finger grooves.
    w=np.clip((r-.075)/.07,0,1)
    offset=.1735-np.interp(np.arctan2(y,x),angles,measured,period=2*np.pi)
    t[:,:,:2]*=(1+w*w*(3-2*w)*offset/np.maximum(r,.001))[:,:,None]

def steering(mesh,axis):
    """Split at the bearing in shaft coordinates, before the prop conversion."""
    basis=np.array([[1.,0,0],np.cross(axis,[1,0,0]),axis])
    wheel={};case={}
    for mat,t in mesh.items():
        t[:,:,:3]=t[:,:,:3]@basis.T
        t[:,:,3:6]=t[:,:,3:6]@basis.T
        # The old Max selector duplicates the separate shift_lever assembly.
        if mat in ('dashboard','wood'):
            p,ids=np.unique(t[:,:,:3].reshape(-1,3),axis=0,return_inverse=True)
            keep=np.ones(len(t),bool)
            for ix in islands(len(p),ids.reshape(-1,3)):
                q=t[ix,:,:3]
                if q[:,:,0].min()<-.10 and q[:,:,2].max()<-.05:keep[ix]=False
            t=t[keep]
        moving=t[:,:,2].mean(1)>-.034
        if moving.any():
            a=t[moving]
            if mat=='dashboard':
                # The outer grip was an inclined ellipse, centred 5.5 mm
                # below the hub. Blend back to the original spokes at 50 mm.
                x,y,z=a[:,:,:3].transpose(2,0,1)
                w=np.clip((np.hypot(x,y)-.05)/.08,0,1)
                w=w*w*(3-2*w)
                x-=.00033
                z+=w*.0185*y
                y+=w*((y-.00550)*(.1735/.16283)-y)
                nx,ny,nz=a[:,:,3:6].transpose(2,0,1)
                ny[:]=(ny-w*.0185*nz)/(1+w*(.1735/.16283-1))
                a[:,:,3:6]/=np.linalg.norm(a[:,:,3:6],axis=2,keepdims=True)
                true_grip(a)
            wheel[mat]=a
        if (~moving).any():case[mat]=t[~moving]
    assert set(wheel)=={'dashboard','chrome','crest'} and set(case)=={'dashboard','chrome','grille'}
    # A stationary bearing collar overlaps the two cut edges at all angles.
    collar=oval([(-39,0,0,33,33),(-37,0,0,35,35),(-32,0,0,35,35),(-31,0,0,33,33)],1)
    case['dashboard']=np.concatenate([case['dashboard'],collar])
    for chunk in (wheel,case):
        for t in chunk.values():
            t[:,:,:3]=t[:,:,:3]@basis
            t[:,:,3:6]=t[:,:,3:6]@basis
    return wheel,case

def block(x0,x1,y0,y1,z0,z1):
    return loft([[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)] for z in (z0,z1)])

# ------------------------------------------------------------- speedometer
# Round 13. The round-12 cluster followed the plan curve of the dash: yawed
# 6.4 deg and rolled 0.8 deg. From the driver's eye the scale fell 2.5 to
# 2.9 deg towards the left. It is now level and square to the car, in its
# own frame. Front face corners after the round-12 scaling (metres):
# passenger top, passenger bottom, driver bottom, driver top, with UVs.
DIAL=np.array([[.29521,-.644283,1.010587],[.2965,-.650673,.973085],
               [.508192,-.627112,.97108],[.508196,-.620825,1.006643]])
DIAL_UV=np.array([[.998688,.999981],[.992641,.809641],[.000226,.811649],[.000205,.992109]])
# Local dial coordinates in mm: X towards the driver's door, F up the face,
# N towards the driver. The printed scale (atlas) is a sweep: all nine major
# ticks point to one pivot 24.6 mm below the window (residuals below
# 0.16 mm, see cockpit.py). Angles from F, positive towards higher speeds.
PIVOT=(1.123,-43.115)
SPEEDO=[(0,-63.99),(10,-57.87),(20,-42.59),(30,-26.22),(40,-8.99),(50,8.52),
        (60,25.57),(70,41.70),(80,56.77),(85,63.57)]
SPLIT=-9.04      # just below the inner ends of the major ticks (row 290.5)
WINDOW=16.7      # the black lip of the bezel covers the face from here out
NEEDLE=(25.5,80.,-1.5)   # inner and outer radius, plane N
STRIP=-32.5      # lower edge of the PRNDL band below the window
# The recessed dash panel behind the cluster keeps the plan curve: from
# N=-22 mm at the passenger end to +1.9 mm at the driver end. Move the
# levelled cluster 6 mm towards the driver so that all layers stay in front.
NOFF=6.

@__import__('functools').lru_cache(None)
def dial_frame():
    pt,pb,db,dt=DIAL
    across=(db-pb+dt-pt)/2
    n=np.cross((pt-pb+dt-db)/2,across)
    n/=np.linalg.norm(n)
    e=across-(across@n)*n
    e/=np.linalg.norm(e)
    old=np.array([e,np.cross(e,n),n])
    # Same rake, no yaw, no roll.
    n1=np.array([0,np.sqrt(1-n[2]**2),n[2]])
    new=np.array([[1.,0,0],np.cross([1.,0,0],n1),n1])
    local=(DIAL-DIAL.mean(0))@old.T
    uv=np.linalg.lstsq(np.c_[local[:,:2]*1000,np.ones(4)],DIAL_UV,rcond=None)[0]
    return DIAL.mean(0)+.001*NOFF*n1,old,new,uv

def level(t):
    """Round-12 cluster mesh to the levelled frame, shifted by NOFF."""
    o,old,new,_=dial_frame()
    centre=DIAL.mean(0)
    t[:,:,:3]=o+((t[:,:,:3]-centre)@old.T)@new
    t[:,:,3:6]=(t[:,:,3:6]@old.T)@new

def to_dial(p):
    """World (metres) to the levelled dial frame (mm)."""
    o,_,new,_=dial_frame()
    return (np.asarray(p)-o)@new.T*1000

def from_dial(q):
    o,_,new,_=dial_frame()
    return o+np.asarray(q,float)*.001@new

def speedo_angle(mph):
    s=np.array(SPEEDO)
    return np.interp(mph,s[:,0],s[:,1])

def needle_pivot():
    """World position and the global pitch of the needle prop (local Z = N)."""
    _,_,new,_=dial_frame()
    n=new[2]
    return from_dial((*PIVOT,NEEDLE[2])),np.degrees(np.arctan2(n[1],n[2]))

def oriented(quads,outward,local=True):
    """Two triangles per quad, wound and lit towards outward. Local dial mm
    or world metres."""
    _,_,new,_=dial_frame()
    tris=[]
    for q,o in zip(quads,outward):
        q=from_dial(q) if local else np.asarray(q,float)
        o=np.asarray(o,float)@new if local else np.asarray(o,float)
        for a,b,c in ((q[0],q[1],q[2]),(q[0],q[2],q[3])):
            n=np.cross(b-a,c-a)
            if np.linalg.norm(n)<1e-12:continue
            if n@o<0:b,c,n=c,b,-n
            n/=np.linalg.norm(n)
            tris.append([np.r_[p,n,p[0],p[2]] for p in (a,b,c)])
    return np.array(tris)

def prism(xs,lo,hi,back,front):
    """Closed solid between two N planes. Outline: F from lo to hi over xs."""
    quads=[];out=[]
    for i in range(len(xs)-1):
        a,b=xs[i],xs[i+1]
        for n,s in ((front,1),(back,-1)):
            quads.append([(a,lo[i],n),(b,lo[i+1],n),(b,hi[i+1],n),(a,hi[i],n)]);out.append((0,0,s))
        for f,s in ((lo,-1),(hi,1)):
            quads.append([(a,f[i],back),(b,f[i+1],back),(b,f[i+1],front),(a,f[i],front)])
            out.append((-s*(f[i+1]-f[i]),s*(b-a),0))
    for i,s in ((0,-1),(-1,1)):
        x=xs[i]
        quads.append([(x,lo[i],back),(x,hi[i],back),(x,hi[i],front),(x,lo[i],front)]);out.append((s,0,0))
    return oriented(np.array(quads,float),out)

def hexahedron(corners):
    """Convex block from 8 world corners: bottom ring, then top ring."""
    c=np.asarray(corners,float)
    mid=c.mean(0)
    faces=[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    return oriented([c[list(f)] for f in faces],[c[list(f)].mean(0)-mid for f in faces],local=False)

# Column jacket and the sleeve at the dash, steering shaft coordinates (mm
# across the shaft: along X, and along SIDE = axis x X). The sleeve (bore
# 63.2 mm, outer 89 mm) sat 5.0 mm outboard and 4.6 mm high of the jacket
# (diameter 63.2 mm) where the jacket enters it, so the jacket stood in its
# wall on one side. Centre it on the jacket: (0.3, -8.5) mm at s=-230 mm.
COLUMN_PIVOT=(.403,-.394,.9555454)
COLUMN_AXIS=(0.,.9796273708343506,.2008236050605774)
SLEEVE_SHIFT=(-5.0,4.6)
SLEEVE_CENTRE=(0.3,-8.5)

def column_frame():
    axis=np.array(COLUMN_AXIS)
    return axis,np.array([1.,0,0]),np.cross(axis,[1.,0,0])

def sleeve_top(xs,depths):
    """Highest F of the column sleeve (moved, outer radius 45 mm) per X,
    over the N planes given."""
    axis,across,side=column_frame()
    centre=np.array(COLUMN_PIVOT)+.001*(SLEEVE_CENTRE[0]*across+SLEEVE_CENTRE[1]*side)
    top=np.full(len(xs),-1e9)
    for i,x in enumerate(xs):
        for n in depths:
            f=np.arange(-60,0,.1)
            p=from_dial(np.c_[np.full(len(f),x),f,np.full(len(f),n)])
            d=p-centre
            s=d@axis
            r=np.linalg.norm(d-np.outer(s,axis),axis=1)
            inside=(r<.0451)&(s>-.2953)&(s<-.2227)
            if inside.any():top[i]=max(top[i],f[inside].max())
    return top

def dial_plates():
    """Printed scale in front, the odometer band 3 mm behind it. The needle
    prop runs between the two, visible only in the band (as in the car)."""
    _,_,_,uv=dial_frame()
    def plate(f0,f1,n):
        q=[(-106.5,f0,n),(106.5,f0,n),(106.5,f1,n),(-106.5,f1,n)]
        t=oriented([q],[(0,0,1)])
        # UVs from the original face. Below the printed area repeat its last row.
        for tri in t:
            for k,p in enumerate(tri):
                x,f,_=to_dial(p[:3])
                tri[k,6:8]=np.r_[x,max(f,-18.),1]@uv
        return t
    return np.concatenate([plate(SPLIT,18.,0),plate(-21.,SPLIT+2.5,-3.)])

def needle():
    """Needle in the prop frame: X along the car, -Y up the face, Z = N."""
    r1,r2,_=NEEDLE
    q=np.array([[-.75,-r1,0],[.75,-r1,0],[.55,-r2,0],[-.55,-r2,0]])*.001
    tris=[]
    for a,b,c in ((q[0],q[1],q[2]),(q[0],q[2],q[3])):
        n=np.cross(b-a,c-a)
        if n[2]<0:b,c=c,b
        tris.append([np.r_[p,0,0,1,p[0],p[1]] for p in (a,b,c)])
    return np.array(tris)

def strip_outline(xs):
    """PRNDL band: down to STRIP, cut back 1.5 mm around the column sleeve.
    The needle sweeps that corner only beyond 21 mm from the pivot."""
    lo=np.maximum(STRIP,sleeve_top(xs,(-35.,-20.,-4.5,.3))+1.5)
    r1=NEEDLE[0]
    for x,f in zip(xs,lo):
        # Lowest point of the needle at X over the whole sweep.
        dx=abs(x-PIVOT[0])
        a=np.radians(np.abs(np.array(SPEEDO)[:,1]).max())
        need=PIVOT[1]+(np.sqrt(max(r1*r1-dx*dx,0)) if dx<r1*np.sin(a) else dx/np.tan(a))
        assert f<need-.5,(x,f,need)
    return lo

def instruments(name,mesh):
    # Keep the atlas and bright reveal together. The original upper chrome
    # edge reached through the pad. Fit between the column and the dash lip.
    for t in mesh.values():
        x,y,z=t[:,:,:3].transpose(2,0,1)
        x[:]=.402+(x-.405)*.83
        y+=.022
        z[:]=.991+(z-1.037)*.84
        t[:,:,3:6]/=[.83,1,.84]
        t[:,:,3:6]/=np.linalg.norm(t[:,:,3:6],axis=2,keepdims=True)
        level(t)
    if name=='eld76_gauges':
        # The old slab and its painted needle are replaced. Its glass sides
        # were never visible.
        return {'r13dial':dial_plates()}
    xs=np.arange(-110.,110.1,2.)
    lo=strip_outline(xs)
    # Brow below the padded lip. The top stays where round 12 put it,
    # 37 mm deep, following the pad at -15 mm/m. Its front is square to the
    # dial behind the bezel lip and up to F=42 mm, in front of the needle
    # tip (36.9 mm at 45 mph), then leans back to that top.
    front=prism(np.array([-119.5,119.5]),np.full(2,17.5),np.full(2,42.),-37.,.5)
    bottom=[from_dial((x,42.,n)) for x,n in [(-119.5,-37.),(119.5,-37.),(119.5,.5),(-119.5,.5)]]
    top=[(x,y+.12*(z-1.01),z) for x,y,z in
         [(x,y,1.0545-.015*(x-.402)) for x,y in [(.2825,-.679),(.5215,-.679),(.5215,-.642),(.2825,-.642)]]]
    brow=np.concatenate([front,hexahedron(bottom+top)])
    mesh['dashboard']=np.concatenate([mesh['dashboard'],brow]) if 'dashboard' in mesh else brow
    inner=abs(xs)<=108
    recess=prism(xs,lo,np.full(len(xs),22.),-35.,-4.5)
    prndl=prism(xs[inner],lo[inner],np.full(inner.sum(),-20.),-4.5,.3)
    mesh['black']=np.concatenate([mesh['black'],recess,prndl])
    return mesh

def rearview(mesh):
    # One flat pane was split arbitrarily over the chrome and black batches.
    # Use the actual face plane; the stem and the curved back are all black.
    t=np.concatenate([mesh['black'],mesh['chrome']])
    centre=np.array([0,-.381759,1.29882])
    face=np.max(abs(t[:,:,1]-centre[1]),axis=1)<.00001
    assert face.sum()==80
    t[face,:,3:6]=[0,1,0]
    t[face,:,6]=.5-t[face,:,0]/.192
    t[face,:,7]=.5+(t[face,:,2]-centre[2])/.0466
    # Bisect the driver's sightline and the view through the backlight.
    # Blend back to the existing mount above the frame.
    w=np.clip((1.355-t[:,:,2])/.03,0,1)
    for i,k,angle in [(1,2,-5.5),(0,1,-19.8)]:
        a=w*np.radians(angle)
        c,s=np.cos(a),np.sin(a)
        for offset,origin in [(0,centre),(3,np.zeros(3))]:
            u=t[:,:,offset+i]-origin[i]
            v=t[:,:,offset+k]-origin[k]
            t[:,:,offset+i]=origin[i]+u*c-v*s
            t[:,:,offset+k]=origin[k]+u*s+v*c
    return {'black':t[~face],'mirror_F':t[face]}

def well():
    """Liner of the top well (round 13). The well was open to the trunk:
    from behind the rear seat one looked down at the spare, the tank and the
    frame. The trunk trim already forms the front wall (y=1.33 m) and most
    of the side walls (|x|=0.82 m). Floor 27 mm below the folded package
    (folding.py: z>=0.897 m, |x|<0.837 m, y 1.369..1.766 m below the deck)
    and above the rear wheelhouses (z<=0.857 m), rear wall under the deck
    lip, side walls behind the trim. Black vinyl, both faces."""
    z0=.87
    rear=[(0,1.79),(.2,1.785),(.35,1.775),(.45,1.765),(.55,1.75),(.65,1.735),(.75,1.71),(.845,1.68)]
    xs=np.linspace(-.845,.845,35)
    yr=np.interp(abs(xs),*zip(*rear))
    front=1.32
    def top(x,y,nominal):
        # Keep the upper edge 10 mm under the body. A fixed edge stood 12 mm
        # above the quarter at the rear corner (seen in the game, round 13).
        hit=BODY.top(x,y,1.2,.4) if BODY is not None else None
        return min(nominal,hit[2]-.010) if hit is not None else nominal
    quads=[]
    for i in range(len(xs)-1):
        a,b=xs[i],xs[i+1]
        quads.append(([(a,front,z0),(b,front,z0),(b,yr[i+1],z0),(a,yr[i],z0)],(0,0,1)))
        quads.append(([(a,yr[i],z0),(b,yr[i+1],z0),(b,yr[i+1],top(b,yr[i+1],.955)),(a,yr[i],top(a,yr[i],.955))],(0,-1,0)))
    for s in (-1,1):
        x=s*.845
        ys=np.linspace(front,yr[-1],25)
        for a,b in zip(ys,ys[1:]):
            quads.append(([(x,a,z0),(x,b,z0),(x,b,top(x,b,.935)),(x,a,top(x,a,.935))],(-s,0,0)))
    one=oriented(quads=[q for q,_ in quads],outward=[o for _,o in quads],local=False)
    back=one[:,::-1].copy()
    back[:,:,3:6]*=-1
    return np.concatenate([one,back])

BODY=None
MASTER=__import__('pathlib').Path(__file__).resolve().parent.parent/'modell'/'vehicles'/'eld76_cadillac'/'eld76_cadillac.dae'
_boot=[]
def boot_inset(xy,cell=.004):
    """Plan distance (m) from the outline of the parade boot of the source
    model, 0 outside. Raster of the projected triangles."""
    if not _boot:
        _,v,t,_=next(meshes(MASTER,{'top_well_cover'}))
        p=v[t][:,:,:2]
        lo=p.min((0,1))-.02
        size=np.ceil((p.max((0,1))+.02-lo)/cell).astype(int)+1
        filled=np.zeros(size,bool)
        for a,b,c in p:
            i0,j0=np.floor((np.minimum(np.minimum(a,b),c)-lo)/cell).astype(int)
            i1,j1=np.ceil((np.maximum(np.maximum(a,b),c)-lo)/cell).astype(int)
            gx,gy=np.meshgrid(lo[0]+cell*np.arange(i0,i1+1),lo[1]+cell*np.arange(j0,j1+1),indexing='ij')
            q=np.stack([gx,gy],-1)
            d=lambda u,v,w:(u[...,0]-w[0])*(v[1]-w[1])-(v[0]-w[0])*(u[...,1]-w[1])
            s1,s2,s3=d(q,a,b),d(q,b,c),d(q,c,a)
            inside=((s1>=0)&(s2>=0)&(s3>=0))|((s1<=0)&(s2<=0)&(s3<=0))
            filled[i0:i1+1,j0:j1+1]|=inside
        edge=filled&~(np.roll(filled,1,0)&np.roll(filled,-1,0)&np.roll(filled,1,1)&np.roll(filled,-1,1))
        _boot.extend([lo,filled,lo+cell*np.argwhere(edge)])
    lo,filled,edge=_boot
    xy=np.asarray(xy,float)
    ij=np.clip(np.round((xy-lo)/cell).astype(int),0,np.array(filled.shape)-1)
    out=np.zeros(len(xy))
    inside=filled[ij[:,0],ij[:,1]]
    for k in np.array_split(np.flatnonzero(inside),max(1,inside.sum()//2000)):
        out[k]=np.sqrt(((xy[k,None,:]-edge[None])**2).sum(-1)).min(1)
    return out

def rework(name,mesh,fit):
    if name in ('eld76_convertible_top','eld76_roof_binding'):
        for t in mesh.values():fit_hem(t,fit)
        if name=='eld76_convertible_top':smooth(mesh['canvas'])
        for i in range(4):
            piece={}
            for mat,t in mesh.items():
                if i:t=clip(t,folding.seams[i-1][0],1)
                if i<3:t=clip(t,folding.seams[i][0],-1)
                if len(t):piece[mat]=t
            yield name+('_'+str(i) if i else ''),piece
            if name=='eld76_convertible_top':
                yield 'eld76_gusset_'+str(i),{'canvas':gusset(piece['canvas'],i)}
        return
    if name=='eld76_mirror_center':
        mesh=rearview(mesh)
    elif name in ('eld76_gauges','eld76_instrument_bezel'):
        mesh=instruments(name,mesh)
        if name=='eld76_gauges':yield 'eld76_r13needle',{'amber':needle()}
    elif name=='eld76_column':
        _,across,side=column_frame()
        for t in mesh.values():t[:,:,:3]+=.001*(SLEEVE_SHIFT[0]*across+SLEEVE_SHIFT[1]*side)
    elif name=='eld76_plate_F':
        # Brackets to the two bumper guards, behind the US plate.
        mesh={'satin':block(-197,197,-2741,-2731,294,350)}
    elif name=='eld76_fuel_door':
        mesh={'satin':block(-149,149,2693,2722,497,644)}
    elif name=='eld76_plate_surround':
        # Narrow polished margins. Both supports sit 3 mm behind the face.
        mesh={'chrome':np.concatenate([block(-157,157,-2747,-2739,242,402),
                                       block(-157,157,2720,2728,493,648)])}
    elif name=='eld76_interior':
        t=mesh['satin']
        for side,s in [('L',1),('R',-1)]:
            p=t[:,:,:3].mean(1)
            mask=(s*p[:,0]>.80)&(p[:,2]>.53)&(p[:,2]<.57)&(p[:,1]<.47)
            assert 95<=mask.sum()<=115
            yield 'eld76_door_inlay_'+side,{'satin':t[mask]}
            yield 'eld76_door_jamb_'+side,jamb(s)
            yield 'eld76_hinge_pillar_'+side,{'main':pillar(s)}
            t=t[~mask]
        yield 'eld76_r13well',{'vinyl':well()}
        mesh['satin']=t
        # The top roll of the rear quarter trim reached under the quarter
        # glass and showed as a light strip outside it. Turn its outer
        # 70 mm down below the belt moulding.
        for mat in ('leather','dashboard','carpet','satin'):
            q=mesh[mat]
            ax=np.abs(q[:,:,0])
            w=np.clip((ax-.80)/.07,0,1)*(q[:,:,1]>.50)*(q[:,:,1]<1.15)*(q[:,:,2]>.975)
            q[:,:,2]-=.028*w
    elif name.startswith('eld76_seat_'):
        upholstery(name[6:],mesh)
    elif name in GLASS:
        # Corner normals of the 4 mm glass solid were averaged with its rim:
        # strong wavy reflections across the large panes. Smooth each shell
        # on its own, up to 25 degrees.
        mesh['glass']=smooth(mesh['glass'],.9)
    elif name=='eld76_enginebay':
        # The brake booster carried the whitewall material and its rear cap
        # stood 25 mm through the firewall into the footwell (y=-0.954): a
        # white patch under the end of the dash. Metal, behind the firewall.
        t=mesh.pop('whitewall')
        assert len(t)==108 and t[:,:,0].min()>.5
        t[:,:,1]=np.minimum(t[:,:,1],-.988)
        mesh['mechanical']=np.concatenate([mesh['mechanical'],t])
    elif name in ('eld76_top_well_cover','eld76_top_well_piping'):
        # The parade boot is 60 % higher than in the source (round 8), up to
        # 1.08 m. Round 13: only away from its edge. Stretching the rolled
        # rim as well lifted it 14 to 35 mm off the belt line beside the rear
        # seat. Within 10 mm of the outline it keeps the source height, full
        # height 210 mm inside. The narrow wings beside the rear seat stay
        # close to the source; the hump rises smoothly behind the seat back.
        for t in mesh.values():
            z=t[:,:,2]
            w=np.clip((boot_inset(t[:,:,:2].reshape(-1,2)).reshape(z.shape)-.010)/.200,0,1)
            t[:,:,2]=z+.6*np.maximum(z-.95,0)*w*w*(3-2*w)
    elif name.startswith('eld76_tire_lr78_15_'):
        # One continuous rubber skin. Use a planar radial print, not the
        # irregular material border of the triangulated source sidewall.
        t=np.concatenate([mesh['whitewall'],mesh['tire']])
        s=1 if name.endswith('L') else -1
        outer=t[:,:,0].mean(1)*s>0
        # The inside maps into the black centre; avoid collapsed UVs.
        t[:,:,6:8]=.5+t[:,:,1:3]*.4
        t[outer,:,6:8]=.5+t[outer,:,1:3]/.76
        mesh={'lr78':t}
    yield name,mesh

GLASS={'eld76_windshield','eld76_backlight','eld76_door_glass_L','eld76_door_glass_R',
       'eld76_quarter_glass_L','eld76_quarter_glass_R'}
REWORK={'eld76_interior','eld76_enginebay','eld76_convertible_top','eld76_roof_binding','eld76_top_well_cover','eld76_top_well_piping',
        'eld76_steeringwheel','eld76_gauges','eld76_instrument_bezel','eld76_mirror_center',
        'eld76_plate_F','eld76_fuel_door','eld76_plate_surround','eld76_column'}|GLASS

def adapt(fp,parts,body):
    global BODY
    BODY=body
    bindings={}
    fit=None
    for line in fp:
        if line.startswith(('<geometry ','<node ')):
            name=line.split('name="')[1].split('"')[0]
            if line.startswith('<geometry ') and (name in REWORK or name.startswith(('eld76_tire_lr78_15_','eld76_seat_'))):
                block=[line]
                for l in fp:
                    block.append(l)
                    if l.startswith('</mesh></geometry>'):break
                bindings[name]={}
                source=decode(block)
                if name=='eld76_convertible_top':
                    fit=tack_fit(source['canvas'],body)
                if name=='eld76_steeringwheel':
                    pieces=zip((name,'eld76_column_case'),steering(source,parts[name]['axis']))
                else:pieces=rework(name,source,fit)
                for label,mesh in pieces:
                    bindings[name][label]=list(mesh)
                    yield from encode(label,mesh,parts)
                continue
            if line.startswith('<node ') and name in bindings:
                for label,mats in bindings[name].items():
                    node=line.replace(name,label)
                    targets=''.join(f'<instance_material symbol="eld76_{m}-material" target="#eld76_{m}-material"/>' for m in mats)
                    yield node.split('<technique_common>')[0]+'<technique_common>'+targets+'</technique_common>'+node.split('</technique_common>')[1]
                continue
        yield line

def islands(n,faces):
    p=list(range(n))
    def root(x):
        while x!=p[x]:
            p[x]=p[p[x]]
            x=p[x]
        return x
    for a,b,c in faces:p[root(a)]=p[root(b)]=root(c)
    groups=defaultdict(list)
    for i,f in enumerate(faces):groups[root(f[0])].append(i)
    return sorted(groups.values(),key=len,reverse=True)

def meshes(path,wanted):
    name=None
    for l in open(path):
        if l.startswith('<geometry '):
            name=l.split('name="eld76_')[1].split('"')[0]
            mats=[];t=[]
        if name not in wanted:continue
        if l.startswith('<source ') and 'positions' in l[:110]:
            v=np.array(l.split('>',2)[2].split('<')[0].split(),float).reshape(-1,3)
        if l.startswith('<triangles '):
            mat=l.split('material="')[1].split('-material')[0].removeprefix('eld76_')
            stride=l.count('<input ')
        if l.startswith('<input '):stride+=1
        if l.startswith('<p>'):
            f=np.array(l[3:].split('<')[0].split(),int).reshape(-1,3,stride)[:,:,0]
            t.extend(f);mats.extend([mat]*len(f))
        if l.startswith('</mesh>'):yield name,v,np.array(t),np.array(mats)

if __name__=='__main__':
    import sys
    for name,v,t,mats in meshes('../modell/vehicles/eld76_cadillac/eld76_cadillac.dae',sys.argv[1:]):
        groups=islands(len(v),t)
        print(name,len(groups))
        for ix in groups:
            if len(ix)<12:continue
            q=v[t[ix]]
            lo=q.min((0,1));hi=q.max((0,1))
            if name in ('body','dashboard') and (hi[1]<-.88 or lo[1]>.51 or hi[0]<.65 or hi[2]<.34):continue
            if hi[0]<0 or name.startswith('tire'):continue
            print(len(ix),'/'.join(Counter(mats[ix])),np.round(lo*1000).astype(int),np.round(hi*1000).astype(int))
        if name.startswith('tire'):
            for mat in set(mats):
                vs=v[t[mats==mat]].reshape(-1,3)*1000
                r=np.linalg.norm(vs[:,1:],axis=1)
                print(mat,vs.min(0),vs.max(0),r.min(),r.max(),Counter(np.round(r,1).tolist()).most_common(10))
