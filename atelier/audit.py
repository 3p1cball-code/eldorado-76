import bpy,bmesh,json
from mathutils.bvhtree import BVHTree
from pathlib import Path
sc=bpy.context.scene
car=bpy.data.collections['vehicles/eld76_cadillac/eld76_cadillac.dae']
for g in car.children:g.hide_viewport=False
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
stats={};parts={};hits={}
for ob in car.all_objects:
    o=ob.evaluated_get(dg);parts[o.name[6:]]=o
    bm=bmesh.new();bm.from_mesh(o.data)
    stats[o.name]=[len(o.data.loop_triangles),sum(e.is_boundary for e in bm.edges),sum(len(e.link_faces)>2 for e in bm.edges),sum(not v.link_faces for v in bm.verts),sum(not v.is_manifold for v in bm.verts)]
    bm.free()
print(len(stats),[sum(q[i] for q in stats.values()) for i in range(5)])
print([(k,v) for k,v in stats.items() if any(v[1:])][:30])
for n in ('hood','trunklid','bumper_F','bumper_R','wheelhouse_FL','wheelhouse_RL','wheelhouse_FR','wheelhouse_RR'):
    tree=BVHTree.FromObject(parts[n],dg)
    for other,o in parts.items():
        if n.startswith('wheelhouse') and other=='tire_lr78_15_'+n[-2:]:
            tyre=BVHTree.FromPolygons([v.co+o.location for v in o.data.vertices],[tuple(f.vertices) for f in o.data.polygons])
            result=tree.overlap(tyre)
            if result:hits[n+':'+other]=len(result)
        if o.original.users_collection[0].name[:2] in ('04','05','06') and not o.location.length or (n=='trunklid' and other in ('spare','trunk_trim')):
            result=tree.overlap(BVHTree.FromObject(o,dg))
            if result:hits[n+':'+other]=len(result)
print(hits)
for i in range(3):
    print([fn(fn(v.co[i] for v in ob.data.vertices)+ob.location[i] for n,ob in parts.items() if not n.startswith('mirror')) for fn in (min,max)])
Path(__file__).with_name('topology.json').write_text(json.dumps(dict(columns=['triangles','boundary_edges','multi_face_edges','loose_vertices','non_manifold_vertices'],objects=stats,intersections=hits),indent=2))
