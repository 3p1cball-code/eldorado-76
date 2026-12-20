"""Re-export the evaluated Export meshes with explicit corner normals and UVs.
Can also be run on an edited master: blender -b eld76_cadillac.blend -P collada.py
"""
import bpy,json
import sys
from pathlib import Path
from collections import defaultdict, Counter
from mathutils import Vector as V
from math import isfinite
root=Path(__file__).resolve().parent
out=root/'vehicles'/'eld76_cadillac'
out.mkdir(parents=True,exist_ok=True)
scene=bpy.context.scene
car=bpy.data.collections['vehicles/eld76_cadillac/eld76_cadillac.dae']
objects=sorted(car.all_objects,key=lambda o:o.name)
def xyz(values): return ' '.join('%.8g'%v for v in values)
def writejson(file,dat):file.write_text(json.dumps(dat,indent=2,ensure_ascii=False)+'\n')
def clean_folds(ob):
    # Some Max quads on the inner door pull and lamp back share a diagonal
    # with a neighbour. Drop BOTH opposite, coincident triangles before reduction.
    src=ob.data
    groups=defaultdict(list)
    for t in src.loop_triangles:groups[tuple(sorted(t.vertices))].append(t)
    paired=[v for v in groups.values() if len(v)>1]
    if not paired:return
    assert all(len(v)==2 and v[0].normal.dot(v[1].normal)<-.99 for v in paired)
    ts=[v[0] for v in groups.values() if len(v)==1]
    counts=Counter(e for t in ts for e in t.edge_keys)
    assert set(counts.values())=={2},ob.name
    clean=bpy.data.meshes.new(ob.name+'_export')
    clean.from_pydata([v.co for v in src.vertices],[],[tuple(t.vertices) for t in ts])
    for m in src.materials:clean.materials.append(m)
    clean.polygons.foreach_set('material_index',[t.material_index for t in ts])
    clean.polygons.foreach_set('use_smooth',[t.use_smooth for t in ts])
    sharp={e.key for e in src.edges if e.use_edge_sharp}
    for e in clean.edges:e.use_edge_sharp=e.key in sharp
    for uv in src.uv_layers:
        layer=clean.uv_layers.new(name=uv.name)
        layer.data.foreach_set('uv',[x for t in ts for i in t.loops for x in uv.data[i].uv])
    clean.update()
    ob.data=clean
def prepare_game():
    """Reduce only in the background export copy, before triangulation."""
    assert bpy.app.background
    settings={'tire_lr78':.072,'wheel_15':.138,'hubcap':.20,'grille':.111,
              'headlight_glass':.061,'headlight_':.24,'turnsignal':.19,
              'emblem_hood':.14,'trunk_crest':.27,'steeringwheel':.32,
              'seat_F':.205,'seat_R':.19,'spare':.056,'door_':.24,
              'interior':.225,'body':.44,'vents':.155,'dashboard':.29,
              'fender_':.39,'wheelhouse_F':.33,'quarter_':.39,
              'windscreen_frame':.42,'mirror_':.92,'taillight_':.42,
              'top_well_cover':.35,'hood':.42,'trunklid':.43,
              'core_support':.48,'accessories':.54,
              'radio':.42,'corner_':.55,'rear_panel':.36,'rim_barrel':.6}
    for ob in objects:
        nm=ob.name[6:]
        ratio=next((v for k,v in settings.items() if nm.startswith(k)),None)
        if ratio is None or nm=='hood_spear':continue
        typ=next(i.identifier for i in bpy.types.Modifier.bl_rna.properties['type'].enum_items if i.identifier=='DECIMATE')
        mod=ob.modifiers.new('Game mesh',typ)
        mod.ratio=ratio
        ob.modifiers.move(len(ob.modifiers)-1,len(ob.modifiers)-2)
    bpy.context.view_layer.update()
def fit_datum(me,nm):
    # Pin the bounding extrema after simplification, without scaling the vehicle.
    if nm.startswith('eld76_tire_lr78_15_'):
        for j in (1,2):
            low=min(v.co[j] for v in me.vertices);high=max(v.co[j] for v in me.vertices)
            for v in me.vertices:v.co[j]=(v.co[j]-(low+high)*.5)*.730/(high-low)
    elif nm in ('eld76_door_L','eld76_door_R'):
        high=max(abs(v.co.x) for v in me.vertices)
        for v in me.vertices:
            if abs(v.co.x)>.999:
                v.co.x=(1 if v.co.x>0 else -1)*(.999+(abs(v.co.x)-.999)*.0145/(high-.999))
    else:return
    me.update()
def dae():
    # Never bake the static studio footprint into a rotating game tyre.
    for ob in objects:
        if ob.name.startswith('eld76_tire_lr78_15_') and ob.data.shape_keys:
            ob.data.shape_keys.key_blocks['Stand | 323 mm'].value=0.
    visibility={c:c.hide_viewport for c in car.children}
    modifiers={m:m.show_viewport for o in objects for m in o.modifiers if m.type=='TRIANGULATE'}
    for c in visibility:c.hide_viewport=False
    for m in modifiers:m.show_viewport=True
    game=scene.name.startswith('Eldorado | Riedel 47') and 'fullres' not in sys.argv
    if scene.name.startswith('Eldorado | Riedel 47'):
        for ob in objects:
            if ob.name[6:] in ('door_L','door_R','sidemarker_L','sidemarker_R'):clean_folds(ob)
    if game:prepare_game()
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    mats={m.name:m for o in objects for m in o.data.materials}
    meta={};nodes=[];pbr={}
    palette=bpy.data.images.new('Palette 1',width=16,height=16,alpha=True)
    palette.pixels[:]=[1,0,0,1]*256
    palette.filepath_raw=str(out/'eld76_palette.color.png')
    palette.save()
    bpy.data.images.remove(palette)
    with (out/'eld76_cadillac.dae').open('w',encoding='utf-8') as fp:
        def line(s):fp.write(s+'\n')
        line('<?xml version="1.0" encoding="utf-8"?>')
        line('<COLLADA xmlns="http://www.collada.org/2005/11/COLLADASchema" version="1.4.1">')
        line('<asset><contributor><authoring_tool>Blender / L67</authoring_tool></contributor><created>2026-12-18T00:00:00Z</created><modified>2026-12-18T00:00:00Z</modified><unit meter="1" name="meter"/><up_axis>Z_UP</up_axis></asset>')
        line('<library_effects>')
        for nm,m in mats.items():
            c=list(m.diffuse_color)
            line(f'<effect id="{nm}-fx"><profile_COMMON><technique sid="common"><phong><diffuse><color>{xyz(c)}</color></diffuse><shininess><float>32</float></shininess></phong></technique></profile_COMMON></effect>')
            stage=dict(baseColorFactor=c,metallicFactor=m.metallic,roughnessFactor=m.roughness,pixelSpecular=True)
            if m.get('beamng_map'):
                stage.update(baseColorMap=m['beamng_map'],baseColorFactor=[1,1,1,1])
            if nm=='eld76_main':
                stage.update(instanceDiffuse=True,colorPaletteMap='/vehicles/eld76_cadillac/eld76_palette.color.png',
                             colorPaletteMapUseUV=1,baseColorFactor=[1,1,1,1],metallicFactor=1,roughnessFactor=1,
                             clearCoatFactor=1,clearCoatRoughnessFactor=1)
            pbr[nm]=dict(name=nm,mapTo=nm,**{'class':'Material'},version=1.5,Stages=[stage,{},{},{}],
                         dynamicCubemap=True,materialTag0='beamng',materialTag1='vehicle',
                         translucent=c[3]<.999,translucentBlendOp='LerpAlpha' if c[3]<.999 else 'None')
        line('</library_effects><library_materials>')
        for nm in mats:line(f'<material id="{nm}-material" name="{nm}"><instance_effect url="#{nm}-fx"/></material>')
        line('</library_materials><library_geometries>')
        for o in objects:
            ev=o.evaluated_get(dg)
            me=ev.to_mesh()
            name=o.name
            if game:fit_datum(me,name)
            assert name.startswith('eld76_') and name.replace('_','').isalnum()
            assert all(abs(q-1)<1e-6 for q in o.scale) and o.rotation_euler.to_matrix().is_identity and not o.parent
            assert o['beamng_role']!='flexbody' or o.location.length<1e-6
            assert me.uv_layers and len(me.polygons)>0
            geo=name+'-mesh'
            line(f'<geometry id="{geo}" name="{name}"><mesh>')
            def floats(key,values,params):
                sid=geo+'-'+key;count=len(values)
                line(f'<source id="{sid}"><float_array id="{sid}-array" count="{count*len(params)}">'+
                     ' '.join(xyz(v) for v in values)+'</float_array>')
                line(f'<technique_common><accessor source="#{sid}-array" count="{count}" stride="{len(params)}">'+
                     ''.join(f'<param name="{p}" type="float"/>' for p in params)+'</accessor></technique_common></source>')
            floats('positions',[v.co for v in me.vertices],'XYZ')
            floats('normals',[n.vector for n in me.corner_normals],'XYZ')
            for i,layer in enumerate(me.uv_layers):floats('uv'+str(i),[uv.uv for uv in layer.data],'ST')
            line(f'<vertices id="{geo}-verts"><input semantic="POSITION" source="#{geo}-positions"/></vertices>')
            indices=defaultdict(list)
            me.calc_loop_triangles()
            for tri in me.loop_triangles:
                assert isfinite(tri.area)
                if tri.area<=1e-13:continue
                dest=indices[me.materials[tri.material_index].name]
                for li in tri.loops:
                    dest.extend([me.loops[li].vertex_index,li]+[li]*len(me.uv_layers))
            binds='';nt=0
            for nm,idx in indices.items():
                count=len(idx)//(3*(2+len(me.uv_layers)));nt+=count
                line(f'<triangles material="{nm}-material" count="{count}"><input semantic="VERTEX" source="#{geo}-verts" offset="0"/><input semantic="NORMAL" source="#{geo}-normals" offset="1"/>')
                for i in range(len(me.uv_layers)):line(f'<input semantic="TEXCOORD" source="#{geo}-uv{i}" offset="{i+2}" set="{i}"/>')
                line('<p>'+' '.join(map(str,idx))+'</p></triangles>')
                binds+=f'<instance_material symbol="{nm}-material" target="#{nm}-material"/>'
            line('</mesh></geometry>')
            matrix=xyz([q for row in o.matrix_world for q in row])
            nodes.append(f'<node id="{name}" name="{name}" type="NODE"><matrix sid="transform">{matrix}</matrix><instance_geometry url="#{geo}"><bind_material><technique_common>{binds}</technique_common></bind_material></instance_geometry></node>')
            coords=[o.matrix_world@v.co for v in me.vertices]
            meta[name]=dict(role=o['beamng_role'],pivot=list(o.location),axis=list(o.get('axis',[])),triangles=nt,source=o.get('source',''),
                            vertices=len(me.vertices),materials=list(indices),collection=o.users_collection[0].name,
                            bounds=[[round(func(q[k] for q in coords),7) for k in range(3)] for func in [min,max]])
            ev.to_mesh_clear()
        line('</library_geometries><library_visual_scenes><visual_scene id="Scene" name="Scene">')
        line('\n'.join(nodes))
        line('</visual_scene></library_visual_scenes><scene><instance_visual_scene url="#Scene"/></scene></COLLADA>')
    for c,state in visibility.items():c.hide_viewport=state
    for m,state in modifiers.items():m.show_viewport=state
    bpy.context.view_layer.update()
    writejson(out/'main.materials.json',pbr)
    writejson(root/'parts.json',meta)
    print('DAE:',len(meta),'meshes',len(mats),'materials',sum(d['triangles'] for d in meta.values()),'triangles')
    for k in range(3):
        bounds=[(d['bounds'][i][k],n) for n,d in meta.items() if not n.startswith('eld76_mirror') for i in (0,1)]
        print('XYZ'[k],min(bounds),max(bounds))
dae()
