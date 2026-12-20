"""Rebuild Alex's L67 from the evaluated #47 surfaces and #44 steering cage.
Run with the previous master loaded in a separate Blender process.
"""
import bpy,bmesh,sys,math,json,re
from pathlib import Path
from mathutils import Vector as V,Matrix
from collections import Counter,defaultdict
from math import sin,cos,pi,sqrt,tau
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root))
from ortho import enum,add_cams,ortho
from survey import comps
assert bpy.app.background
sc=bpy.context.scene
sc.name='Eldorado | Riedel 47 | L67'
bpy.context.preferences.filepaths.save_version=0
car=bpy.data.collections['vehicles/eld76_cadillac/eld76_cadillac.dae']
groups={int(c.name[:2]):c for c in car.children}
for c in groups.values(): c.hide_viewport=False
def run(stem):
    p=root/(stem+'.py')
    exec(compile(p.read_text(),str(p),'exec'),globals())
def readlib(path,keys=None):
    with bpy.data.libraries.load(str(root/path),link=False) as (src,dst):
        names=[n for n in src.objects if not keys or n in keys]
        dst.objects=names.copy()
    result={n:o for n,o in zip(names,dst.objects) if o and o.type=='MESH'}
    for ob in result.values():sc.collection.objects.link(ob)
    bpy.context.view_layer.update()
    return result
def mat(k):return bpy.data.materials['eld76_'+k]
def bs(m):return next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
def recol(k,c,rough=None):
    m=mat(k)
    m.diffuse_color=(*c,m.diffuse_color[3]);bs(m).inputs['Base Color'].default_value=(*c,1)
    if rough is not None:
        m.roughness=rough;bs(m).inputs['Roughness'].default_value=rough
def texture(key,src,base,wh):
    m=mat(base).copy();m.name='eld76_'+key
    tree=m.node_tree;tex=tree.nodes.new('ShaderNodeTexImage')
    im=bpy.data.images.load(str(root/src))
    im.scale(*wh)
    im.filepath_raw=str(out/('eld76_'+key+'.color.png'))
    im.file_format=enum(im,'file_format','PNG')
    im.save();im.pack()
    tex.image=im
    tree.links.new(tex.outputs[0],bs(m).inputs['Base Color'])
    m['beamng_map']='/vehicles/eld76_cadillac/'+Path(im.filepath_raw).name
    return m
out=root/'vehicles'/'eld76_cadillac'
out.mkdir(exist_ok=True,parents=True)
P='main';C='chrome';B='mechanical';K='black';G='grille';T='tire';L='leather';S='satin'
U='wood';N='carpet';D='dashboard';R='tail';J='glass';A='amber';W='whitewall';O='canvas'
recol(P,(.865,.784,.515),.22);recol(D,(.285,.193,.085));recol(L,(.75,.603,.355),.46)
recol(C,(.795,.82,.86),.155)
texture('atlas','texturen.jpg','gauges',(2048,2048))
texture('crest','cadillac.jpg','satin',(1024,1024))
texture('walnut','wood-015_chestnut-sweet-1_d.jpg','wood',(1024,1024))
def leather():
    m=mat(L);nt=m.node_tree
    noise=nt.nodes.new('ShaderNodeTexNoise');xyz=nt.nodes.new('ShaderNodeTexCoord')
    nt.links.new(xyz.outputs['Object'],noise.inputs['Vector'])
    noise.inputs['Scale'].default_value=520
    bump=nt.nodes.new('ShaderNodeBump')
    bump.inputs['Distance'].default_value=.00023;bump.inputs['Strength'].default_value=.33
    nt.links.new(noise.outputs['Fac'],bump.inputs['Height']);nt.links.new(bump.outputs['Normal'],bs(m).inputs['Normal'])
leather()
def mod(ob,typ,label):
    return ob.modifiers.new(label,enum(bpy.types.Modifier,'type',typ))
def subd(ob,n):
    m=mod(ob,'SUBSURF','Catmull-Clark | control cage')
    m.levels=m.render_levels=n
    return m
def hem(ob,depth):
    m=mod(ob,'SOLIDIFY','Inside return')
    m.thickness=depth;m.offset=-1;m.use_even_offset=False
    m=mod(ob,'BEVEL','Fold radius')
    m.width=min(abs(depth)*.37,.0017);m.segments=2;m.angle_limit=1.09
def seq(a,b,n):return [a+i*(b-a)/n for i in range(n+1)]
def blend(t):
    t=max(0,min(t,1))
    return t*t*(3-2*t)
def xyz(p):
    # All panels share the same continuous map; leave wheel travel at both arches.
    x,y,z=p
    front=math.exp(-((y+1.73)/.69)**4)
    rear=math.exp(-((y-1.515)/.72)**4)
    f=blend((abs(x)-.54)/.38)
    local=f*(.047*front+.021*rear)*math.exp(-((z-.74)/.234)**2)
    z1=z*.93-.022+local
    z1-=.046*blend((-y-2.04)/.5)*blend((z-.22)/.43)
    y1=(y+.1055)*3.208/3.242- .107
    return V((x*.982,y1,z1))
def prune():
    for o in list(car.all_objects):
        group=int(o.users_collection[0].name[:2])
        if group in (4,5,6):
            # Place the existing technical model at the new axle datum.
            if o['beamng_role']=='prop': o.location.y-=.051
            else: o.data.transform(Matrix.Translation((0,-.051,0)))
            o['source']='L67 mechanical study'
            for m in list(o.modifiers):o.modifiers.remove(m)
        else:bpy.data.objects.remove(o,do_unlink=True)
    for m in list(bpy.data.meshes):
        if not m.users:bpy.data.meshes.remove(m)
prune()
original=readlib('oriented.blend')
old=readlib('raw_44.blend',{'Torus01','Linie02','Objekt19','Objekt20','Objekt21','Zylinder19','Rechteck06','Objekt22','Objekt23','Ebene12','Motorhaube','Object','Objekt04','Heck','Kotflügel','Tür'})
indices=json.loads((root/'islands.json').read_text())
assert 5<max(original['Heck'].dimensions)<6.1,original['Heck'].dimensions
assert .9<abs((original['Motorhaube'].matrix_world@original['Motorhaube'].data.vertices[0].co).z)<1.17 or max(original['Motorhaube'].dimensions)<2.1
world={o:o.matrix_world.copy() for o in [*original.values(),*old.values()]}
cache={}
def components(key):
    if key not in cache:
        o=original[key]
        islands=comps(o.data)
        assert [len(i) for i in islands]==[line[1] for line in indices[key]],key
        cache[key]=islands
    return cache[key]
def create(name,group,verts,faces,keys,uvs=None,pivot=None,citation='47',axis=None,sharp=55):
    nm='eld76_'+name
    assert not bpy.data.objects.get(nm),nm
    me=bpy.data.meshes.new(nm)
    pv=V((0,0,0)) if pivot is None else V(pivot)
    me.from_pydata([v-pv for v in verts],[],faces)
    materials=list(dict.fromkeys(keys))
    for k in materials:me.materials.append(mat(k))
    me.polygons.foreach_set('material_index',[materials.index(k) for k in keys])
    if uvs:
        uv=me.uv_layers.new(name='UV0');uv.data.foreach_set('uv',uvs)
    me.update();me.validate()
    bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.dissolve_degenerate(bm,edges=list(bm.edges),dist=.0000001)
    if len(bm.faces):
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    loose=[v for v in bm.verts if not v.link_faces]
    if loose:bmesh.ops.delete(bm,geom=loose,context='VERTS')
    bm.normal_update()
    for f in bm.faces:f.smooth=True
    for e in bm.edges:e.smooth=e.is_manifold and e.calc_face_angle(0)<math.radians(sharp)
    bm.to_mesh(me);bm.free();me.update()
    ob=bpy.data.objects.new(nm,me);groups[group].objects.link(ob)
    ob.location=pv
    ob['beamng_role']='wheel' if group==7 else ('prop' if axis else 'flexbody')
    if axis:ob['axis']=axis
    ob['source']=citation
    return ob
def take(name,group,items,transform=xyz,pivot=None,axis=None,sharp=55):
    """Keep island topology and UV corners; split only on original element boundaries."""
    verts=[];faces=[];keys=[];uvs=[];citation=[]
    for key,nums,paint in items:
        src44=key.startswith('44:')
        key=key.removeprefix('44:')
        ob=(old if src44 else original)[key];me=ob.data
        citation.append(('44:' if src44 else '47:')+key+' '+str(nums))
        remap={}
        uv=me.uv_layers.active
        for island in nums if nums is not None else [None]:
            ff=components(key)[island] if island is not None else range(len(me.polygons))
            for j in ff:
                f=me.polygons[j];face=[]
                for idx in f.vertices:
                    if idx not in remap:
                        w=world[ob]@me.vertices[idx].co
                        if src44:w=V(((w.x-.4143)*.01,w.y*.01+.017,w.z*.01+.016))
                        remap[idx]=len(verts);verts.append(transform(w))
                    face.append(remap[idx])
                faces.append(face)
                keys.append(paint if isinstance(paint,str) else paint.get(f.material_index,paint.get(-1,C)))
                if uv:
                    for li in f.loop_indices:uvs.extend(uv.data[li].uv)
                else:uvs.extend([0.,0.]*len(face))
    return create(name,group,verts,faces,keys,uvs,pivot,'; '.join(citation),axis,sharp)
def h(name,g,*pieces,**kw):
    return take(name,g,[('Heck',[idx] if type(idx)==int else idx,key) for idx,key in pieces],**kw)
def halves(name,key,g,paint,depth,n,transform=xyz):
    ob=take(name,g,[(key,None,paint)],transform,sharp=175)
    for v in ob.data.vertices:
        if abs(v.co.x)<.0017:v.co.x=0
    mirror=mod(ob,'MIRROR','Symmetry | original half')
    mirror.use_clip=True;mirror.merge_threshold=.0002
    subd(ob,n)
    hem(ob,depth)
    return ob
halves('hood','Motorhaube',1,P,.0035,2)
halves('trunklid','Object',1,P,.0035,2)
halves('top_well_cover','Objekt04',8,L,.012,3)
h('body',1,(8,P),([35,36],{0:P,5:K}),([168,171],C))
h('windscreen_frame',1,(67,{4:C,0:P}),(29,K))
h('windshield',2,(82,J))
h('interior',3,(47,N),(43,N),([52,53],D),([33,34,77,78],L),([83,84],D),([85,86,151,152,155,156],S))
h('seat_F',3,(19,L),(51,L))
h('seat_R',3,([15,18],L))
h('trunk_trim',3,(66,N))
h('spare',3,(2,{21:W,-1:T}),(7,C),(50,C),(57,{19:'crest',-1:C}),(63,P))
h('dashboard',3,(24,D),([99,164,165],D),([56,58],U),(201,C),([145,146],L))
h('mirror_center',3,(130,{8:K,4:C}))
h('column',3,(106,D))
h('vents',3,([25,26,27,28],{7:S,0:K}),([111,112,113,114,120,121,122,123,134,196,213,236],C))
h('radio',3,([103,104,105,136,137,140,141,142,157,207,208,209,210,211,212,228,229],{5:K,7:G,-1:C}))
h('gauges',3,([237,242],{16:'atlas',6:'glass',8:'atlas'}))
h('bumper_F',2,(30,C))
h('grille',2,(1,S),(61,C),(0,G),(107,K))
h('bumper_R',2,(102,C))
h('rear_panel',1,(44,{0:P,4:C}),(98,C),(133,C))
h('plate_F',2,(143,G))
h('fuel_door',2,(144,G))
take('trunk_crest',2,[('Rechteck07',None,{0:'crest',1:C}),('Zylinder20',None,C)])
take('hood_spear',1,[('Quader07',None,C)])
take('emblem_hood',2,[('Object003',None,{19:'crest',-1:C})],lambda v:xyz(v+V((0,.241,.001))))
for k,ss in enumerate(['R','L']):
    s=2*k-1
    h('fender_F'+ss,1,([45+k,115+k,71+k],P),(75+k,C),(96+k,P),(149+k*4,C),([169+3*k,170+3*k],C))
    h('quarter_R'+ss,1,(48+k,P),(69+k,C),(150+k*4,C))
    h('wheelhouse_F'+ss,1,(39+k,B))
    h('wheelhouse_R'+ss,1,(118+k,B))
    h('seat_F'+ss,3,(37+k,L),(16+k,{18:L,4:C,3:K}),(41+k,L),(92+k,L))
    h('headlight_'+ss,2,(20+k,C),([158+2*k,159+2*k],'lights'))
    h('headlight_glass_'+ss,2,([3+2*k,4+2*k],'lens'))
    h('turnsignal_'+ss,2,(31+k,A))
    h('corner_'+ss,2,(79+k,{4:C,0:P}),(162+k,'lights'))
    h('taillight_'+ss,2,(100+k,C),([109+k,147+k,59+k,194+k],R))
    h('sidemarker_'+ss,2,(138+k,C),(176+k,'atlas'))
    letters=[i for i,f,a,b,m in indices['Heck'] if min(s*a[0],s*b[0])>990 and a[1]>1700 and b[1]<1900]
    h('script_'+ss,2,(letters,C))
    key='linke_tür' if s>0 else next(n for n in original if n.startswith('rechte'))
    panels=defaultdict(list);mirror=defaultdict(list)
    for i,f,a,b,origmat in indices[key]:
        if i==8 or min(abs(a[0]),abs(b[0]))>1025:
            mirror['lights' if f==2 else C].append(i);continue
        c={0:L,1:U,2:P,3:L,4:U,5:U,6:U,7:U,9:C,10:C,11:C,12:C,13:C}.get(i,C)
        if b[2]<875 and a[2]>730 and max(abs(a[0]),abs(b[0]))<830:c=S
        panels[c].append(i)
    take('door_'+ss,1,[(key,v,m) for m,v in panels.items()])
    take('mirror_'+ss,2,[(key,v,m) for m,v in mirror.items()])
for nm,tag in [('Ebene041','RL'),('Ebene042','FL'),('Ebene040','RR'),('Ebene01','FR')]:
    front=tag[0]=='F';s=1 if tag[1]=='L' else -1
    pivot=V((s*(.809 if front else .8075),-1.711 if front else 1.497,.365))
    a,b=[V(q)*.001 for q in indices[nm][0][2:4]]
    center=(a+b)*.5
    def tire(p):
        return pivot+V([(p[i]-center[i])*val/(b[i]-a[i]) for i,val in enumerate([.215,.730,.730])])
    for name,pieces in [('tire_lr78_15',[(nm,[0],{2:T,3:W})]),('wheel_15x6jk',[(nm,[1],C)]),('hubcap',[(nm,[2],C),(nm,[3],{4:'crest',-1:C}),(nm,[4],P)])]:
        take(name+'_'+tag,7,pieces,tire,pivot,(1.,0.,0.))
steer=xyz(V((.411,-.51,.961)))
take('steeringwheel',3,[('44:'+key,None,k) for key,k in [('Torus01',D),('Linie02',U),('Objekt19',C),('Objekt20',G),('Objekt21',C),('Rechteck06',{0:'crest',1:C}),('Zylinder19',C)]],xyz,steer,(0,.91,.415))
for i,what in [(174,'gas'),(175,'brake'),(206,'parking')]:
    a,b=[V(q)*.001 for q in indices['Heck'][i][2:4]]
    h('pedal_'+what,3,(i,T),pivot=xyz(V(((a.x+b.x)*.5,a.y,b.z))),axis=(1.,0.,0.))
cache.clear()
for ob in [*original.values(),*old.values()]:
    bpy.data.objects.remove(ob,do_unlink=True)
bpy.context.view_layer.update()
sc.camera=bpy.data.objects['Front']
bpy.ops.wm.save_as_mainfile(filepath=str(root/'assembled.blend'),compress=True)
ortho(sc,'Kontrolle',['Links','Top','Heckansicht','Frontansicht'])
