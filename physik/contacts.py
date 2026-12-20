"""Inter-panel contacts. Do not start a self-colliding node inside another panel."""
# Rest flanges under the hood and lid edges: the inner fender flanges, the
# radiator support, the cowl and the trunk gutters. Without them a released hood
# fell 190 mm on average into the engine bay and the lid 230 mm into the trunk
# (loose.lua, round 6): the fender crowns sit higher than the hood edge and the
# trunk opening is open. Strips lie 50 mm below the edge nodes, outside the
# 25 mm triangle thickness at spawn.
ledge_mass=[0.0]
def ledge(tag,edge,g,anchors,across,width=.10,gap=.05,kg=.25):
    anchors=[q for q in anchors if "Ledge" not in q]
    rows=[]
    for n,k in enumerate(edge):
        x,y,z=xyz[k]
        if across=='x':
            s=1 if x>0 else -1
            pts=[(x-s*width/2,y,z-gap),(x+s*width/2,y,z-gap)]
        else:
            pts=[(x,y-width/2,z-gap),(x,y+width/2,z-gap)]
        row=[node(f'{tag}{n}_{i}',tuple(q*1000 for q in pt),g,kg) for i,pt in enumerate(pts)]
        ledge_mass[0]+=2*kg
        for a in row:tie(a,anchors,3,1000000,60,15000,30000)
        beam(row[0],row[1],1000000,60,15000,30000)
        rows.append(row)
    for r0,r1 in zip(rows,rows[1:]):
        for a,b in ((r0[0],r1[0]),(r0[1],r1[1]),(r0[0],r1[1])):beam(a,b,1000000,60,15000,30000)
        face(r0[0],r0[1],r1[1]);face(r0[0],r1[1],r1[0])
body_c=[q for q in groups['cabin'] if re.match(r'c\d',q)]
for side,c in (() if '--noledge' in sys.argv else (('L',4),('R',0))):
    ledge('hoodLedge'+side,[row[c] for row in hood],'wing'+side,
          [q for q in groups['wing'+side] if 'rib' not in q],'x')
    ledge('lidLedge'+side,[row[c] for row in lid[:4]],'cabin',body_c,'x',width=.11)
if '--noledge' not in sys.argv:
  ledge('hoodLedgeF',[hood[0][c] for c in (1,2,3)],'apron',groups['apron'],'y')
  ledge('hoodLedgeB',[hood[-1][c] for c in (1,2,3)],'cabin',[q for q in body_c if q.startswith(('c0','c1'))],'y')
  # Carry the loose lid at both ends of the opening. Leave the downturned
  # corners clear of the horizontal strip at the tail.
  ledge('lidLedgeF',lid[0][1:4],'cabin',[q for q in body_c if q.startswith(('c12','c13'))],'y',width=.14)
  ledge('lidLedgeB',lid[3][1:4],'cabin',[q for q in body_c if q.startswith(('c15','c16'))],'y',width=.12)
  ledge('lidLedgeLatch',[lid[5][1],lid[5][3]],'cabin',[q for q in body_c if q.startswith(('c15','c16'))],'y',width=.15)
for q in body_c:mass[q]-=ledge_mass[0]/len(body_c)
groupof={k:g for g,keys in groups.items() for k in keys}
surfaces=[r[:3] for r in j['triangles'][1:]]
tri=np.array([[xyz[q] for q in t] for t in surfaces])
lower,upper=tri.min(axis=1)-.036,tri.max(axis=1)+.036
def close_to_face(k):
    p=np.array(xyz[k])
    for i in np.where(((lower<p)&(p<upper)).all(axis=1))[0]:
        if any(groupof[a]==groupof[k] for a in surfaces[i]):continue
        a,b,c=tri[i]
        n=np.cross(b-a,c-a)
        n/=np.linalg.norm(n)
        if abs(n.dot(p-a))>=.036:continue
        inside=True
        for x,y in ((a,b),(b,c),(c,a)):
            d=y-x
            nearest_pt=x+d*min(1,max(0,(p-x).dot(d)/d.dot(d)))
            if np.linalg.norm(nearest_pt-p)<.036:return True
            if n.dot(np.cross(d,p-x))<0:inside=False
        if inside:return True
    return False
enabled={}
for row in j['nodes'][1:]:
    k,opts=row[0],row[-1]
    g=groupof[k]
    if not opts['collision'] or not SELF:continue
    # Retracting glass travels through the door skin. Its faces can still
    # receive impacts. Keep the folding bows clear of the stowage well.
    if g.startswith('roof') or g in ('windowL','windowR','quarterWindowL','quarterWindowR','rail','apron'):continue
    if k.startswith(('doorLin_','doorRin_')):continue # window channel
    if g=='cabin' and not re.match(r'c\d+[PS]|apillar|header',k):continue
    if close_to_face(k):continue
    opts['selfCollision']=True
    enabled[g]=enabled.get(g,0)+1
print('self collision nodes',enabled)
