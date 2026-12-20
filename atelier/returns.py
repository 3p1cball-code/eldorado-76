"""Rebuild missing Max end faces. Keep the mouths of lights and wheel tubs open."""
from rims import cycles
def band(bm,a,b,material):
    p=a[0]
    i=min(range(len(b)),key=lambda j:(p.co-b[j].co).length_squared)
    if (b[(i+1)%len(b)].co-a[1].co).length>(b[i-1].co-a[1].co).length:
        b=list(reversed(b));i=len(b)-1-i
    b=b[i:]+b[:i]
    for j in range(len(a)):
        f=bm.faces.new((a[j-1],a[j],b[j],b[j-1]))
        f.material_index=material;f.smooth=True
    for loop in (a,b):
        for j in range(len(loop)):bm.edges.get((loop[j-1],loop[j])).smooth=False
def cover(bm,ring):
    edges=[bm.edges.get((ring[i-1],ring[i])) for i in range(len(ring))]
    material=Counter(e.link_faces[0].material_index for e in edges).most_common(1)[0][0]
    fill=bmesh.ops.triangle_fill(bm,edges=edges,use_beauty=True)
    for f in fill['geom']:
        if isinstance(f,bmesh.types.BMFace):f.material_index=material;f.smooth=False
    for e in edges:e.smooth=False
def returns(o):
    name=o.name[6:]
    if not o.get('source','').startswith(('47:','44:')) or any(m.type=='SOLIDIFY' for m in o.modifiers):return
    me=o.data;bm=bmesh.new();bm.from_mesh(me)
    rims=cycles(bm)
    if not rims:bm.free();return
    if name.startswith(('tire_lr','wheel_15')):
        band(bm,*rims,0)
    elif name.startswith(('script_','mirror_L','mirror_R')):
        # Letter strokes are extruded without caps. Group counters with their outer contours.
        pair=[[],[]]
        for ring in rims:
            if len(ring)<34:continue
            edge=bm.edges.get((ring[0],ring[1]))
            others=[v for v in edge.link_faces[0].verts if v not in ring]
            if not others:continue
            v=ring[0];w=min(others,key=lambda pt:(v.co-pt.co).length)
            direction=0 if abs(v.co.x)>abs(w.co.x) else 1
            pair[direction].extend(bm.edges.get((ring[j-1],ring[j])) for j in range(len(ring)))
        for edges in pair:
            if edges:bmesh.ops.triangle_fill(bm,edges=edges,normal=(1,0,0),use_beauty=True)
        if any(len(e.link_faces)>2 for e in bm.edges):
            bm.clear();bm.from_mesh(me)
    elif name.startswith(('plate_F','fuel_door','grille','hubcap','mirror_center','radio','pedal','turnsignal','sidemarker','emblem_hood','trunk_crest','rear_panel')):
        for ring in rims:cover(bm,ring)
    elif name.startswith('spare'):
        band(bm,rims[0],rims[1],slot(me,G));band(bm,rims[2],rims[3],slot(me,T))
        for ring in rims[4:]:cover(bm,ring)
    elif name.startswith('bumper_'):
        # Return the open chrome shell into a recessed mounting flange.
        for ring in rims:
            sign=1 if name.endswith('_F') else -1
            inner=[bm.verts.new(v.co+mm((0,sign*4,0))) for v in ring]
            band(bm,ring,inner,0)
            cover(bm,inner)
    # Give the remaining open skins a recessed second face. Never cap a lamp opening,
    # the cockpit aperture or a wheel arch with a spanning polygon.
    edges=[e for e in bm.edges if e.is_boundary]
    if edges:
        todo={e.link_faces[0] for e in edges};sheet=set(todo)
        while todo:
            f=todo.pop()
            for e in f.edges:
                for other in e.link_faces:
                    if other not in sheet:sheet.add(other);todo.add(other)
        bm.normal_update()
        depth=.0012 if name.startswith(('wheelhouse','fender','seat','trunk','interior','dashboard','door')) else .00032
        verts={v for f in sheet for v in f.verts}
        inside={v:bm.verts.new(v.co-v.normal*min(depth,.27*min(e.calc_length() for e in v.link_edges))) for v in verts}
        uv=bm.loops.layers.uv.active
        for face in sheet:
            loops=list(reversed(face.loops));f=bm.faces.new([inside[l.vert] for l in loops])
            f.material_index=face.material_index;f.smooth=face.smooth
            if uv:
                for dst,src in zip(f.loops,loops):dst[uv].uv=src[uv].uv
        for e in edges:
            a,b=e.verts;f=bm.faces.new([a,b,inside[b],inside[a]])
            e.smooth=False;f.material_index=e.link_faces[0].material_index
    if name.startswith('door_'):
        # A pinch in each door card shares one point across two independent face fans.
        for v in [v for v in bm.verts if not v.is_manifold]:
            pending=set(v.link_faces);fans=[]
            while pending:
                fan={pending.pop()};stack=list(fan)
                while stack:
                    for e in stack.pop().edges:
                        if v not in e.verts:continue
                        for f in e.link_faces:
                            if f in pending:
                                pending.remove(f);fan.add(f);stack.append(f)
                fans.append(fan)
            for fan in fans[1:]:
                new=bm.verts.new(v.co);oldedges=set(v.link_edges)
                for f in fan:
                    face=bm.faces.new([new if q==v else q for q in f.verts])
                    face.material_index=f.material_index;face.smooth=f.smooth
                    for dst,src in zip(face.loops,f.loops):
                        for layer in bm.loops.layers.uv.values():dst[layer].uv=src[layer].uv
                    bm.faces.remove(f)
                for e in oldedges:
                    if e.is_valid and not e.link_faces:bm.edges.remove(e)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bad=sum(not edge.is_manifold for edge in bm.edges)
    if bad:print('Return rejected:',name,bad,flush=True)
    else:bm.to_mesh(me);me.update()
    bm.free()
for ob in list(car.all_objects):returns(ob)
bpy.context.view_layer.update()
