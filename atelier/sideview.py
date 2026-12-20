"""Orthographic left side view in true metres for overlays.
blender -b FILE -P sideview.py -- OUT.png ours|max
Image mapping: px = W/2 + (y-YC)/S, py = H/2 - (z-ZC)/S, front to the left.
"""
import bpy,sys,json
from mathutils import Vector,Matrix
args=sys.argv[sys.argv.index('--')+1:];out,mode=args[0],args[1]
W,H,S,YC,ZC=3400,1000,.002,-.1,.75
sc=bpy.context.scene
def enum(o,p,k):return next(i.identifier for i in o.bl_rna.properties[p].enum_items if i.identifier==k)
wheels=[]
for o in sc.objects:
    if o.type!='MESH':continue
    n=o.name
    if mode=='ours':
        grp=o.users_collection[0].name[:2] if o.users_collection else ''
        if not n.startswith('eld76_') or grp in ('04','05','06','09','10'):o.hide_render=True
        if n.startswith('eld76_tire_lr78_15_'):wheels.append(n)
    else:
        if n in ('Ebene041','Ebene042','Ebene040','Ebene01'):wheels.append(n)
for c in bpy.data.collections:
    if mode=='ours' and c.name[:2] in ('09','10'):c.hide_render=True
cam_data=bpy.data.cameras.new('side');cam_data.type=enum(cam_data,'type','ORTHO');cam_data.ortho_scale=W*S
cam=bpy.data.objects.new('side',cam_data);sc.collection.objects.link(cam)
cam.location=(12,YC,ZC)
n=Vector((1,0,0));top=Vector((0,0,1))
cam.rotation_euler=Matrix((top.cross(n),top,n)).transposed().to_euler()
cam_data.clip_end=40
sc.camera=cam
sc.render.engine='BLENDER_WORKBENCH'
sh=sc.display.shading
sh.light=enum(sh,'light','FLAT');sh.color_type=enum(sh,'color_type','SINGLE');sh.single_color=(1,1,1)
sh.show_object_outline=False;sh.show_cavity=False
sc.render.film_transparent=True
sc.render.resolution_x=W;sc.render.resolution_y=H;sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
sc.render.filepath=out
bpy.ops.render.render(write_still=True)
# A second pass with lines: hidden-line style via cavity and outline for features like mouldings.
sh.light=enum(sh,'light','STUDIO');sh.show_cavity=True;sh.cavity_type=enum(sh,'cavity_type','BOTH');sh.show_object_outline=True
sc.render.filepath=out.replace('.png','_shade.png')
bpy.ops.render.render(write_still=True)
dg=bpy.context.evaluated_depsgraph_get()
info={}
for n in wheels:
    o=bpy.data.objects[n].evaluated_get(dg);pts=[o.matrix_world@v.co for v in o.data.vertices]
    info[n]=[round((min(p[k] for p in pts)+max(p[k] for p in pts))/2,4) for k in range(3)]+[round(max(p.z for p in pts)-min(p.z for p in pts),4)]
json.dump({'W':W,'H':H,'S':S,'YC':YC,'ZC':ZC,'wheels':info},open(out.replace('.png','.json'),'w'))
print('SIDE',out,info)
