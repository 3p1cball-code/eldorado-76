import bpy,sys,json
from mathutils import Matrix,Vector
from pathlib import Path
from collections import Counter
root=Path(__file__).parent
sys.path.insert(0,str(root))
from io_scene_max import import_max
assert bpy.app.background
bpy.ops.wm.read_factory_settings(use_empty=True)
tag=sys.argv[-1]
path=root/f'eldorado_{tag}.max'
import_max.read(bpy.context,str(path),Matrix.Identity(4),{'MATERIAL','UV','EMPTY','PRIMITIVE'},False,True)
bpy.context.view_layer.update()
obs={}
for o in bpy.context.scene.objects:
    if o.type!='MESH' or not len(o.data.vertices):continue
    me=o.data
    pts=[o.matrix_world@Vector(b) for b in o.bound_box]
    ext=[[round(f(p[i] for p in pts),4) for i in range(3)] for f in (min,max)]
    obs[o.name]=[len(me.vertices),len(me.polygons),*ext,[m.name if m else '-' for m in me.materials],sum(len(f.vertices)==4 for f in me.polygons)]
print('Mesh count',len(obs),'verts',sum(v[0] for v in obs.values()),'faces',sum(v[1] for v in obs.values()))
for name in sorted(obs,key=lambda n:-obs[n][0])[:16]:print(name,str(obs[name])[:220])
(root/(tag+'.json')).write_text(json.dumps(obs,ensure_ascii=False))
bpy.ops.wm.save_as_mainfile(filepath=str(root/('raw_'+tag+'.blend')),compress=True)
