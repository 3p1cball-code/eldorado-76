"""Side silhouette checks: arch openings against the wheels, chassis below the body line."""
import bpy,math
from collections import defaultdict
sc=bpy.context.scene
dg=bpy.context.evaluated_depsgraph_get()
skin=('body','fender_F','door_','quarter_R','bumper_F','bumper_R','rear_panel','corner_','rocker_bead')
def parts(pred):
    for o in sc.objects:
        if o.type=='MESH' and o.name.startswith('eld76_') and pred(o.name[6:]) and not o.hide_render and all(not c.hide_render for c in o.users_collection):
            ev=o.evaluated_get(dg);mw=ev.matrix_world
            yield o.name[6:],[mw@v.co for v in ev.data.vertices]
bins=defaultdict(lambda:9);owner={}
for n,pts in parts(lambda n:n.startswith(skin)):
    for p in pts:
        k=round(p.y*20)
        if p.z<bins[k]:bins[k]=p.z
low=defaultdict(list)
for n,pts in parts(lambda n:not n.startswith(skin) and not n.startswith(('tire','wheel','hubcap','rim_','skirt'))):
    for p in pts:
        k=round(p.y*20)
        if k in bins and p.z<bins[k]-.012:low[n].append((p.y,p.z,bins[k]))
print('Unter der Karosseriekante sichtbar (mm):')
for n,v in sorted(low.items(),key=lambda kv:-max(b-z for y,z,b in kv[1])):
    d=max(b-z for y,z,b in v);ys=[y for y,z,b in v]
    print(' %-24s bis %4.0f mm tiefer, y %5.0f..%5.0f'%(n,d*1000,min(ys)*1000,max(ys)*1000))
# Arch opening: lowest skin edge over each wheel, fitted with a circle.
for tag,yc in (('F',-1.711),('R',1.497)):
    pts=[(k/20,z) for k,z in bins.items() if abs(k/20-yc)<.55 and z>.40]
    # Kasa circle fit
    n=len(pts);sx=sum(p[0] for p in pts)/n;sz=sum(p[1] for p in pts)/n
    u=[p[0]-sx for p in pts];w=[p[1]-sz for p in pts]
    suu=sum(a*a for a in u);sww=sum(b*b for b in w);suw=sum(a*b for a,b in zip(u,w))
    suuu=sum(a**3 for a in u);swww=sum(b**3 for b in w);suww=sum(a*b*b for a,b in zip(u,w));swuu=sum(b*a*a for a,b in zip(u,w))
    det=suu*sww-suw*suw
    uc=(.5*(suuu+suww)*sww-.5*(swww+swuu)*suw)/det;wc=(.5*(swww+swuu)*suu-.5*(suuu+suww)*suw)/det
    cy,cz=uc+sx,wc+sz;r=math.sqrt(uc*uc+wc*wc+(suu+sww)/n)
    top=max(z for y,z in pts);front=min(y for y,z in pts);rear=max(y for y,z in pts)
    print('Radlauf %s: Mitte y %.0f z %.0f, Radius %.0f | Rad y %.0f z 365 | Versatz %+.0f / %+.0f mm | Scheitel %.0f, Luft über Reifen %.0f | Öffnung y %.0f..%.0f (Mitte %.0f)'%(
        tag,cy*1000,cz*1000,r*1000,yc*1000,(cy-yc)*1000,(cz-.365)*1000,top*1000,(top-.730)*1000,front*1000,rear*1000,(front+rear)*500))
