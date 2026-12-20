import bpy,sys
from pathlib import Path
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
root=Path(__file__).parent
sc=bpy.context.scene
allparts={o.name[6:]:o for o in sc.objects if 'beamng_role' in o}
mechanics={k:o for k,o in allparts.items() if o.get('source')=='L67 | UPP study'}
if 'audit' in sys.argv:
    candidates={k:o for k,o in allparts.items() if o.users_collection[0].name[:2] in ('04','05','06') or k.startswith('wheelhouse_F')}
    dg=bpy.context.evaluated_depsgraph_get()
    def tree(o):
        ev=o.evaluated_get(dg)
        return BVHTree.FromPolygons([ev.matrix_world@v.co for v in ev.data.vertices],[tuple(f.vertices) for f in ev.data.polygons])
    trees={k:tree(o) for k,o in candidates.items()}
    for k in sorted(mechanics):
        print(k,[(n,len(h)) for n,t in trees.items() if (n not in mechanics or n<k) and (h:=trees[k].overlap(t))])
    for n,x in [('hood',0),('fender_FL',950)]:
        print(n,[round(allparts[n].ray_cast((x/1000,y/1000,1.3),(0,0,-1))[1].z*1000) for y in range(-2600,-879,100)])
def aim(o,p,t):
    o.location=p;o.rotation_euler=(V(t)-V(p)).to_track_quat('-Z','Y').to_euler()
cam=sc.camera
for o in sc.objects:
    if o.type=='MESH' and 'beamng_role' not in o:o.hide_render=True
for label,eye,target,lens in [
    ('Antrieb',(.77,.03,-1.86),(.02,-1.6,.373),44),
    ('Lenkung',(.11,-3.29,-1.33),(0,-1.73,.376),35),
    ('Kette',(.73,-.21,.88),(.122,-1.34,.398),37)]:
    if label not in sys.argv:continue
    for k,o in allparts.items():
        show=k in mechanics
        if label=='Antrieb':show=show and k not in ('ps_plumbing','steering_shaft','downpipe_L') and not k.startswith('steering_segment_')
        if label=='Lenkung':
            show=show and o.users_collection[0].name.startswith('06')
        if label=='Kette':show=k.startswith(('morse','sprocket','torque','transaxle','thm425','final_drive'))
        o.hide_render=not show
    aim(cam,eye,target);cam.data.lens=lens
    for name,power,pos,size in [('Silk',92,(-1,-1.65,-.65),1.6),('Edge',150,(1.2,-1.38,.95),1.8),('Rear',62,(.45,-.12,-.33),1.1),('Grille',78,(-.15,-3,.03),1.23),('Strip',58,(-.7,-1,1.36),1.6)]:
        light=bpy.data.objects[name]
        aim(light,pos,target);light.data.energy=power;light.data.size=size
    sc.render.resolution_x=1650;sc.render.resolution_y=920
    sc.cycles.samples=16
    sc.render.filepath=str(root/('L67_'+label+'.png'))
    bpy.ops.render.render(write_still=True)
