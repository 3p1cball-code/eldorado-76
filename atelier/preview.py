import bpy,sys
from pathlib import Path
from mathutils import Vector as V
root=Path(__file__).resolve().parent
sc=bpy.context.scene
def obj(n):return bpy.data.objects['eld76_'+n]
def render(labels,quality):
    sc.cycles.samples=24 if quality else 5
    sc.cycles.use_denoising=True
    sc.render.resolution_percentage=100 if quality else 60
    sc.render.resolution_x=1920;sc.render.resolution_y=1080
    sc.render.film_transparent=False
    for label in labels:
        closed=label in ('Zu','Dach')
        for coll in bpy.data.collections:
            if coll.name.startswith('08 Open'):coll.hide_render=closed
            if coll.name.startswith('09 Closed'):coll.hide_render=not closed
        for ob in sc.objects:
            if ob.name.startswith(('eld76_hood','eld76_emblem_hood')):ob.hide_render=label=='V8'
        cam=bpy.data.objects[{'Zu':'Heck','Dach':'Links'}.get(label,label)]
        if label=='Cockpit':
            cam.location=(.265,.132,1.176)
            cam.rotation_euler=(V((.232,-.59,.827))-cam.location).to_track_quat('-Z','Y').to_euler()
            cam.data.lens=17
        sc.camera=cam
        sc.render.resolution_y={'Top':810,'Links':600,'Dach':600,'Rechts':600}.get(label,1080)
        sc.render.filepath=str(root/(('L67_' if quality else 'test_')+label+'.png'))
        bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    render(args[1:],args[0]=='final')
