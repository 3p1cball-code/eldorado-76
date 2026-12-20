groups[9].hide_render=groups[9].hide_viewport=True
groups[10].hide_render=groups[10].hide_viewport=True
cams=add_cams(sc)
for n,cam in cams.items():
    cam.data.ortho_scale=6.28 if n in ('Top','Links','Rechts') else 2.64
for label,p,target,lens in [('Front',(6.63,-8.66,2.57),(0,-.207,.64),62),
                            ('Heck',(6.28,8.52,2.58),(0,.164,.64),60),
                            ('Cockpit',(.265,.132,1.176),(.232,-.59,.827),17),
                            ('V8',(1.37,-3.6,3.01),(0,-1.7,.67),46)]:
    cam=bpy.data.objects[label];cam.location=p
    cam.rotation_euler=(V(target)-V(p)).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=lens
sc.camera=bpy.data.objects['Front']
sc.render.resolution_x=1920;sc.render.resolution_y=1080;sc.render.resolution_percentage=100
sc.render.filepath='//L67_Front.png'
sc.cycles.samples=32
sc.cycles.transparent_max_bounces=16
# A low horizon in the studio gives the curved chrome a legible reflection.
for label,energy in [('Silk',490),('Edge',660),('Strip',260),('Grille',310),('Rear',345)]:bpy.data.objects[label].data.energy=energy
sc.view_settings.exposure=-.25
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active;space.region_3d.view_distance=7.1
            space.region_3d.view_rotation=sc.camera.rotation_euler.to_quaternion()
            space.shading.show_cavity=True
            space.shading.show_object_outline=False
            space.overlay.show_overlays=False
bpy.context.view_layer.update()
print('Mesh count',len(car.all_objects),flush=True)
if 'master' in sys.argv:
    for o in car.all_objects:
        me=o.data
        if not me.uv_layers:normal_uv(o,me.uv_layers.new(name='UV0'))
        if mat(P).name in me.materials and len(me.uv_layers)<2:
            normal_uv(o,me.uv_layers.new(name='UV1'))
            me.uv_layers.active_index=0;me.uv_layers[0].active_render=True
        if mat(J).name in me.materials:o.show_transparent=True
        tr=mod(o,'TRIANGULATE','DAE | triangles')
        if hasattr(tr,'keep_custom_normals'):tr.keep_custom_normals=True
        tr.show_viewport=False
    for key,names in [('wheel_15x6jk',['wheel_15x6jk_FL','hubcap_FL','wheel_reveal_FL','rim_barrel_FL']),('tire_lr78_15',['tire_lr78_15_FL'])]:
        sub=bpy.data.scenes.new(key)
        sub.unit_settings.system=sc.unit_settings.system
        for nm in names:
            copy=obj(nm).copy();copy.location=(0,0,0)
            sub.collection.objects.link(copy)
        bpy.data.libraries.write(str(root/('eld76_'+key+'.blend')),{sub},fake_user=True,compress=True)
        bpy.data.scenes.remove(sub)
    from stand import stand
    stand(sc)  # Keep a reversible studio preview, disabled in the working file.
    stand(sc,False)
    bpy.ops.wm.save_as_mainfile(filepath=str(root/'eld76_cadillac.blend'),compress=True)
else:
    bpy.ops.wm.save_as_mainfile(filepath=str(root/'review.blend'),compress=True)
    ortho(sc,'Check',['Links','Rechts','Top','Heckansicht','Frontansicht'])
