"""Quick side views of the movement study: blender -b eld76_bewegung.blend -P frames.py -- Links 42 54 ..."""
import bpy,sys
from pathlib import Path
root=Path(__file__).parent
sc=bpy.context.scene
args=sys.argv[sys.argv.index('--')+1:]
cam=args[0]
sc.camera=bpy.data.objects[cam]
sc.render.resolution_x=1440;sc.render.resolution_y=480 if cam in ('Links','Rechts') else 810
sc.cycles.samples=6
for f in map(int,args[1:]):
    sc.frame_set(f)
    sc.render.filepath=str(root/('Probe_%s_%d.png'%(cam,f)))
    bpy.ops.render.render(write_still=True)
