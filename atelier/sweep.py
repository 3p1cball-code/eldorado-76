import bpy,sys
from pathlib import Path
from mathutils.bvhtree import BVHTree
root=Path(__file__).parent
sc=bpy.context.scene
def tree(n):
    dg=bpy.context.evaluated_depsgraph_get()
    o=bpy.data.objects['eld76_'+n].evaluated_get(dg)
    return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(f.vertices) for f in o.data.polygons])
def check(n,others):
    a=tree(n)
    return {k:len(h) for k in others if (h:=a.overlap(tree(k)))}
for f in [1,54,78,102,125,126,157,213,241]:
    sc.frame_set(f)
    if f<=126:
        print(f,[(n,bpy.data.objects['eld76_'+n].hide_viewport) for n in ['convertible_top','backlight','top_well_cover','door_glass_L']])
        if f<126:print('glass',check('backlight',['seat_R','trunklid','body','seat_FL','trunk_trim','interior','spare']))
    else:
        for s in ('L','R'):
            print(f,s,check('tire_lr78_15_F'+s,['wheelhouse_F'+s,'fender_F'+s,'body','tierod_'+s,'frame','swaybar_F','steering_arm_'+s,'controlarm_F_upper_'+s,'bay_liners']))
            print('tie',check('tierod_'+s,['frame','swaybar_F','controlarm_F_lower_'+s,'wheelhouse_F'+s,'boot_inner_'+s]))
    if str(f) in sys.argv[sys.argv.index('--')+1:]:
        sc.camera=bpy.data.objects['Links']
        sc.render.resolution_x=1440;sc.render.resolution_y=480
        sc.cycles.samples=6
        sc.render.filepath=str(root/('Probe_%d.png'%f))
        bpy.ops.render.render(write_still=True)
