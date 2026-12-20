"""Vehicle selector thumbnail in the style of the stock previews (3/4 front right,
dark studio). blender -b eld76_cadillac.blend -P thumbnail.py -- OUT.png R G B METALLIC ROUGHNESS
Colour in sRGB 0..1. Renders 1600 x 896, the caller scales to 800 x 448.
"""
import bpy,sys
from mathutils import Vector as V
args=sys.argv[sys.argv.index('--')+1:]
out=args[0];rgb=[float(q) for q in args[1:4]];metal,rough=float(args[4]),float(args[5])
sc=bpy.context.scene
def lin(c):return c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4
try:
    prefs=bpy.context.preferences.addons['cycles'].preferences
    for kind in ('OPTIX','CUDA'):
        try:
            prefs.compute_device_type=kind;prefs.get_devices()
            if any(d.type==kind for d in prefs.devices):
                for d in prefs.devices:d.use=d.type==kind
                sc.cycles.device='GPU';break
        except TypeError:continue
except KeyError:pass
mat=bpy.data.materials['eld76_main']
bsdf=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
for link in list(mat.node_tree.links):
    if link.to_node==bsdf and link.to_socket.identifier in ('Base Color','Metallic','Roughness'):mat.node_tree.links.remove(link)
bsdf.inputs['Base Color'].default_value=(*[lin(c) for c in rgb],1)
bsdf.inputs['Metallic'].default_value=metal
bsdf.inputs['Roughness'].default_value=rough
for name,val in (('Coat Weight',1.),('Coat Roughness',.04)):
    if name in bsdf.inputs:bsdf.inputs[name].default_value=val
for coll in bpy.data.collections:
    if coll.name.startswith('08 Open'):coll.hide_render=True
    if coll.name.startswith('09 Closed'):coll.hide_render=False
cam_data=bpy.data.cameras.new('Thumbnail');cam_data.lens=47
cam=bpy.data.objects.new('Thumbnail',cam_data);sc.collection.objects.link(cam)
cam.location=V((-5.35,-6.25,2.45))
target=V((.03,-.40,.50))
cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
sc.camera=cam
sc.render.resolution_x,sc.render.resolution_y,sc.render.resolution_percentage=1600,896,100
sc.cycles.samples=96;sc.cycles.use_denoising=True
sc.render.film_transparent=False
sc.render.image_settings.file_format='PNG'
sc.render.filepath=out
bpy.ops.render.render(write_still=True)
