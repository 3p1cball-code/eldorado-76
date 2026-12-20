"""Repeatable close views of the front wing, quarter and both door gaps. Run in background."""
import bpy,sys
from pathlib import Path
from mathutils import Vector as V,Quaternion
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root))
from ortho import enum
assert bpy.app.background
sc=bpy.context.scene
cam=sc.camera
try:sc.render.engine='BLENDER_WORKBENCH'
except TypeError:raise
sh=sc.display.shading
sh.color_type=enum(sh,'color_type','MATERIAL')
sh.light=enum(sh,'light','STUDIO')
sh.show_cavity=True
sh.show_specular_highlight=True
sh.show_object_outline=False
sc.render.resolution_percentage=100
sc.render.resolution_x=1600
sc.render.resolution_y=900
sc.render.image_settings.file_format=enum(sc.render.image_settings,'file_format','PNG')
def shot(name):
    sc.render.filepath=str(root/(sys.argv[-1]+'_'+name+'.png'))
    bpy.ops.render.render(write_still=True)
q=Quaternion((.428962886,.324663013,.508721352,.672151268))
cam.location=V((.388768,-1.375219,.688748))+q@V((0,0,2.422583))
cam.rotation_euler=q.to_euler()
cam.data.lens=25
shot('Kotfluegel')
cam.location=(3.05,.55,1.10)
cam.rotation_euler=(V((.96,1.32,.63))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.lens=34
shot('Seitenteil')
cam=bpy.data.objects['Links']
sc.camera=cam
cam.location=(10,-.1,.69)
cam.data.ortho_scale=5.96
sc.render.resolution_x=2400
sc.render.resolution_y=660
shot('Profil')
cam=bpy.data.objects['Front']
sc.camera=cam
sc.render.resolution_x=1600
sc.render.resolution_y=900
views=[('Haube',(1.67,-4.43,2.01),(0,-1.92,.94),55),
       ('Heck',(-1.82,4.4,1.98),(0,1.94,.85),52),
       ('Flanke',(-3.3,4.1,1.55),(-.78,.44,.69),35)]
for check in (False,True):
    if check:
        sh.light=enum(sh,'light','MATCAP')
        sh.studio_light=next(x.name for x in bpy.context.preferences.studio_lights if 'reflection_horizontal' in x.name)
        sh.color_type=enum(sh,'color_type','SINGLE')
        sh.single_color=(.8,.8,.8)
        sh.show_cavity=False
    for label,eye,aim,lens in views:
        cam.location=eye
        cam.rotation_euler=(V(aim)-V(eye)).to_track_quat('-Z','Y').to_euler()
        cam.data.lens=lens
        shot(label+('_Streifen' if check else ''))
