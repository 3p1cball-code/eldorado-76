import bpy,sys,math
from pathlib import Path
from mathutils import Vector,Matrix
root=Path(__file__).resolve().parent
def enum(obj,prop,key):
    return next(i.identifier for i in obj.bl_rna.properties[prop].enum_items if i.identifier==key)
def add_cams(scene):
    coll=bpy.data.collections.new('Orthos')
    scene.collection.children.link(coll)
    cams={}
    for label,eye,top in [('Links',(10,0,0),(0,0,1)),('Rechts',(-10,0,0),(0,0,1)),('Top',(0,0,10),(-1,0,0)),('Frontansicht',(0,-10,0),(0,0,1)),('Heckansicht',(0,10,0),(0,0,1))]:
        data=bpy.data.cameras.new(label)
        data.type=enum(data,'type','ORTHO')
        data.ortho_scale=6.18 if eye[1]==0 else 2.45
        cam=bpy.data.objects.new(label,data)
        cam.location=Vector((0,0,.687))+Vector(eye)
        n=Vector(eye).normalized()
        cam.rotation_euler=Matrix((Vector(top).cross(n),top,n)).transposed().to_euler()
        coll.objects.link(cam)
        cams[label]=cam
    coll.hide_viewport=True
    return cams
def ortho(scene,prefix,labels,px=1500):
    cams=add_cams(scene)
    try:scene.render.engine='BLENDER_WORKBENCH'
    except TypeError:raise
    sh=scene.display.shading
    sh.color_type=enum(sh,'color_type','MATERIAL')
    sh.show_cavity=True
    sh.show_specular_highlight=True
    sh.show_object_outline=False
    sh.show_shadows=True
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format=enum(scene.render.image_settings,'file_format','PNG')
    for name in labels:
        scene.camera=cams[name]
        scene.render.resolution_x=px
        scene.render.resolution_y=int(px*(.425 if name=='Top' else .30 if name in ('Links','Rechts') else .68))
        scene.render.filepath=str(root/(prefix+'_'+name+'.png'))
        bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    ortho(bpy.context.scene,sys.argv[-1],['Links','Rechts','Top','Frontansicht','Heckansicht'])
