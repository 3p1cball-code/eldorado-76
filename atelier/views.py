"""Orthographic views in true metres for overlays: blender -b FILE -P views.py -- OUTDIR ours|max
Every view is written as <view>_<mode>.png (flat silhouette, transparent) and <view>_<mode>_shade.png.
views.json maps image px to model metres: px = W/2 + (a-AC)/S, py = H/2 - (b-BC)/S,
where (a,b) are the model axes listed under 'axes' (right, up) for each view.
"""
import bpy,sys,json,os
from mathutils import Vector,Matrix
args=sys.argv[sys.argv.index('--')+1:];outdir,mode=args[0],args[1]
S=.002
VIEWS={ # eye direction, up vector, image size, centre (right,up), axes as (index,sign)
 'links':((1,0,0),(0,0,1),(3400,1000),(-.1,.75),((1,1),(2,1))),
 'rechts':((-1,0,0),(0,0,1),(3400,1000),(.1,.75),((1,-1),(2,1))),
 'front':((0,-1,0),(0,0,1),(1300,1000),(0,.75),((0,1),(2,1))),
 'heck':((0,1,0),(0,0,1),(1300,1000),(0,.75),((0,-1),(2,1))),
 'top':((0,0,1),(-1,0,0),(3400,1300),(-.1,0),((1,1),(0,-1))),
 'unten':((0,0,-1),(-1,0,0),(3400,1300),(.1,0),((1,-1),(0,-1))),
}
sc=bpy.context.scene
def enum(o,p,k):return next(i.identifier for i in o.bl_rna.properties[p].enum_items if i.identifier==k)
wheels=[]
for o in sc.objects:
    if o.type!='MESH':continue
    n=o.name
    if mode=='ours':
        grp=o.users_collection[0].name[:2] if o.users_collection else ''
        if not n.startswith('eld76_') or grp in ('09','10'):o.hide_render=True
        if n.startswith('eld76_tire_lr78_15_'):wheels.append(n)
    elif n in ('Ebene041','Ebene042','Ebene040','Ebene01'):wheels.append(n)
for c in bpy.data.collections:
    if mode=='ours' and c.name[:2] in ('09','10'):c.hide_render=True
cam_data=bpy.data.cameras.new('view');cam_data.type=enum(cam_data,'type','ORTHO');cam_data.clip_end=60
cam=bpy.data.objects.new('view',cam_data);sc.collection.objects.link(cam);sc.camera=cam
sc.render.engine='BLENDER_WORKBENCH'
sh=sc.display.shading
sh.color_type=enum(sh,'color_type','SINGLE');sh.single_color=(1,1,1)
sc.render.film_transparent=True;sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
meta={}
for name,(eye,up,(W,H),(ac,bc),axes) in VIEWS.items():
    n=Vector(eye);top=Vector(up);right=top.cross(n)
    centre=Vector((0,0,0))
    for (i,s),v in zip(axes,(ac,bc)):centre[i]=v
    cam.location=centre+n*20
    cam.rotation_euler=Matrix((right,top,n)).transposed().to_euler()
    cam_data.ortho_scale=max(W,H)*S
    sc.render.resolution_x=W;sc.render.resolution_y=H
    for shade,light in (('',('FLAT',False,False)),('_shade',('STUDIO',True,True))):
        sh.light=enum(sh,'light',light[0]);sh.show_cavity=light[1];sh.show_object_outline=light[2]
        if light[1]:sh.cavity_type=enum(sh,'cavity_type','BOTH')
        sc.render.filepath=os.path.join(outdir,'%s_%s%s.png'%(name,mode,shade))
        bpy.ops.render.render(write_still=True)
    meta[name]=dict(W=W,H=H,S=S,AC=ac,BC=bc,axes=axes)
dg=bpy.context.evaluated_depsgraph_get()
info={}
for n in wheels:
    o=bpy.data.objects[n].evaluated_get(dg);pts=[o.matrix_world@v.co for v in o.data.vertices]
    # A loaded tyre's bounding box centre is below the hub.
    center=o.matrix_world.translation if mode=='ours' else [(min(p[k] for p in pts)+max(p[k] for p in pts))/2 for k in range(3)]
    info[n]=[round(t,4) for t in center]+[round(max(p.z for p in pts)-min(p.z for p in pts),4)]
json.dump({'views':meta,'wheels':info},open(os.path.join(outdir,'views_%s.json'%mode),'w'),indent=1)
print('VIEWS',mode,info)
