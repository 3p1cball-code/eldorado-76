import bpy,bmesh
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
dg=bpy.context.evaluated_depsgraph_get()
def obj(n):return bpy.data.objects['eld76_'+n].evaluated_get(dg)
for n in ('gauges','mirror_L','trunk_crest','sidemarker_L','hubcap_FL','emblem_hood','steeringwheel','hood','trunklid','body','door_L','bumper_F','bumper_R','windscreen_frame','top_well_cover','interior'):
    o=obj(n);me=o.data
    bm=bmesh.new();bm.from_mesh(me)
    print(n,len([e for e in bm.edges if e.is_boundary]),'open',len([e for e in bm.edges if len(e.link_faces)>2]),'multi')
    if n in ('gauges','mirror_L','trunk_crest','sidemarker_L','hubcap_FL','emblem_hood','steeringwheel'):
        for k,m in enumerate(me.materials):
            ff=[f for f in me.polygons if f.material_index==k]
            pts=[me.vertices[i].co+o.location for f in ff for i in f.vertices]
            uv=[me.uv_layers[0].data[i].uv for f in ff for i in f.loop_indices]
            print(m.name[6:],len(ff),[round(fn(p[i] for p in pts)*1000) for fn in (min,max) for i in range(3)],[round(fn(p[i] for p in uv),3) for fn in (min,max) for i in range(2)])
    bm.free()
for n in ('hood','trunklid','top_well_cover','windshield','body'):
    o=obj(n)
    for y in {'hood':[-2690,-2590,-2410,-2250,-1050,-960,-890],'trunklid':[1860,1970,2510,2710],'top_well_cover':[1050,1280,1480,1650,1750],'windshield':[-920,-840,-730,-560,-400,-350,-310],'body':[1080,1210,1460,1720,1830,1930]}[n]:
        print(n,y,[round(o.ray_cast((x*.001,y*.001,2),(0,0,-1))[1].z*1000) for x in (0,250,450,560,630,700,780,810,840,870,910)])
for name in ['hood','bumper_F','bumper_R','trunklid','wheelhouse_FL','wheelhouse_RL']:
    t=BVHTree.FromObject(obj(name),dg)
    for o in bpy.context.scene.objects:
        if o.name.startswith('eld76_') and o.users_collection[0].name[:2] in ('04','05','06') and o.location.length==0:
            hits=t.overlap(BVHTree.FromObject(o,dg))
            if hits: print('INTERSECTION',name,o.name,len(hits))
