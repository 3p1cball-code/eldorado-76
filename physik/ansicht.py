"""Workbench preview of the test DAE in Blender (background, no BeamNG renderer).
Moving parts follow the planned paths (folding.py, door and window hinges), not
the simulated nodes. Back faces are culled as in the game.
flatpak run org.blender.Blender -b -P ansicht.py -- <dae> <materials.json> <mapping.json> <views.json> <outdir>
"""
import bpy, sys, json, math
import numpy as np
from pathlib import Path
from mathutils import Vector, Matrix

args = sys.argv[sys.argv.index('--') + 1:]
dae, matfile, mapfile, viewfile, outdir = map(Path, args[:5])
sys.path.insert(0, str(Path(__file__).resolve().parent))
import folding

materials = json.loads(matfile.read_text())
mapping = json.loads(mapfile.read_text())['flexbodies']
jbeam = json.loads(dae.with_suffix('.jbeam').read_text())['eld76_cadillac']
steering = {p[1]:p[-1] for p in jbeam['props'][1:] if p[0]=='steering'}
needles = {p[1]:p for p in jbeam['props'][1:] if p[0]=='eld76_speedo'}
import meshwork
views = json.loads(viewfile.read_text())
outdir.mkdir(parents=True, exist_ok=True)

for o in list(bpy.data.objects): bpy.data.objects.remove(o)
scene = bpy.context.scene

def colour(name):
    m = materials.get(name, {})
    st = (m.get('Stages') or [{}])[0]
    c = list(st.get('baseColorFactor', [.5, .5, .5, 1]))
    if 'baseColorMap' in st:
        c = [.45, .45, .45, 1]
    if name.endswith('lr78'): c = [.03, .03, .03, 1]
    if name == 'mirror_F': c = [.55,.61,.65,1]
    if 'glass' in name or 'glas' in name or name in ('eld76_lens', 'eld76_headlamp_lens', 'eld76_highlamp_lens'): c[3] = .35
    if name.startswith('eld76_main'): c = [.45, .05, .04, 1]
    return c

mats = {}
def material(name):
    if name not in mats:
        m = bpy.data.materials.new(name)
        m.diffuse_color = colour(name)
        m.roughness = .35
        m.metallic = .8 if ('chrome' in name or 'glass' in name) else 0
        if name in ('eld76_gauges', 'eld76_r13gauges'):
            m.use_nodes = True
            tex = m.node_tree.nodes.new('ShaderNodeTexImage')
            png = 'eld76_r13dial.color.png' if name == 'eld76_r13gauges' else 'eld76_atlas.color.png'
            tex.image = bpy.data.images.load(str(dae.with_name(png)))
            m.node_tree.nodes.active = tex
        mats[name] = m
    return mats[name]

meshes = {}
name = None
with dae.open() as fp:
    for line in fp:
        if line.startswith('<geometry '):
            name = line.split('name="')[1].split('"')[0]
            arrays, tris, stride = [], [], 0
        elif line.startswith('<source '):
            dim = 3 if len(arrays) < 2 else 2
            arrays.append(np.fromstring(line.split('>', 2)[2].split('<')[0], sep=' ').reshape(-1, dim))
        elif line.startswith('<triangles '):
            mat = line.split('material="')[1].split('-material')[0]
            stride = line.count('<input ')
        elif line.startswith('<input ') and name:
            stride += 1
        elif line.startswith('<p>'):
            ix = np.fromstring(line[3:].split('<')[0], dtype=np.int64, sep=' ').reshape(-1, 3, stride)
            tris.append((mat, ix))
        elif line.startswith('</mesh>'):
            meshes[name] = (arrays[0], arrays[1], tris, arrays[2] if name=='eld76_gauges' else None)
            name = None

def build(key):
    pos, nrm, tris, uv = meshes[key]
    me = bpy.data.meshes.new(key)
    faces = np.concatenate([ix[:, :, 0] for _, ix in tris])
    me.vertices.add(len(pos)); me.vertices.foreach_set('co', pos.ravel())
    me.loops.add(faces.size); me.loops.foreach_set('vertex_index', faces.ravel())
    me.polygons.add(len(faces))
    me.polygons.foreach_set('loop_start', np.arange(0, faces.size, 3))
    me.polygons.foreach_set('loop_total', np.full(len(faces), 3))
    idx = []
    for k, (m, ix) in enumerate(tris):
        me.materials.append(material(m))
        idx.append(np.full(len(ix), k))
    me.polygons.foreach_set('material_index', np.concatenate(idx))
    me.update()
    before = len(me.polygons)
    me.validate(clean_customdata=False)
    if len(me.polygons) != before: print('VALIDATE', key, before, len(me.polygons), flush=True)
    corner = np.concatenate([nrm[ix[:, :, 1]].reshape(-1, 3) for _, ix in tris])
    if len(corner) == len(me.loops):
        me.normals_split_custom_set([tuple(v) for v in corner])
        if uv is not None:
            layer = me.uv_layers.new()
            layer.data.foreach_set('uv',np.concatenate([uv[ix[:,:,2]].ravel() for _, ix in tris]))
    ob = bpy.data.objects.new(key, me)
    scene.collection.objects.link(ob)
    return ob

objects = {}
rest = {}
for key in meshes:
    short = key[6:]
    if short not in mapping: continue
    objects[short] = build(key)
    rest[short] = meshes[key][0].copy()

def group(short):
    return (mapping.get(short) or ['?'])[0]

def window_path(p, t):
    s = 1 if p[0] > 0 else -1
    a = math.radians(-21 * t); c, sn = math.cos(a), math.sin(a)
    bx, bz = .897 + .033 * t, .970 - .490 * t
    dx, dz = s * p[0] - .897, p[2] - .970
    return (s * (bx + c * dx - sn * dz), p[1], bz + sn * dx + c * dz)

def door_path(p, s, angle):
    x, y, z = p
    u, v = x - .919 * s, y + .866
    return (.919 * s + u * math.cos(angle) + s * v * math.sin(angle), -.866 + v * math.cos(angle) - s * u * math.sin(angle), z)

def fitted(src, dst):
    """Rigid transform taking three or more points src onto dst (Kabsch)."""
    p, q = np.array(src), np.array(dst)
    u, _, vt = np.linalg.svd((p - p.mean(0)).T @ (q - q.mean(0)))
    r = u @ np.diag([1, 1, np.linalg.det(u @ vt)]) @ vt
    m = Matrix.Identity(4)
    for i in range(3):
        for j in range(3): m[i][j] = r[j][i]
    t = q.mean(0) - p.mean(0) @ r
    for i in range(3): m[i][3] = t[i]
    return m

probe = [(-.7, 0, 0), (.7, 0, 0), (0, .5, .2), (0, -.4, -.3), (.3, .2, .5)]
def motion(roof, doors, windows, angle=0, mph=0):
    for short, ob in objects.items():
        g = group(short)
        ob.matrix_world = Matrix.Identity(4)
        ob.hide_render = False
        if ob.name in needles:
            # As in the game: prop rotation z times the value, right-handed
            # about the local Z (round 13, see extras.py).
            p = needles[ob.name]
            mount = p[-1]
            loc = [mount['baseTranslationGlobal'][k] for k in 'xyz']
            pitch = math.radians(mount['baseRotationGlobal']['x'])
            value = float(meshwork.speedo_angle(mph))
            ob.matrix_world = Matrix.Translation(loc) @ Matrix.Rotation(-pitch,4,'X') @ Matrix.Rotation(math.radians(p[6]['z']*value),4,'Z')
        elif g == 'prop':
            mount = steering[ob.name]
            loc = [mount['baseTranslationGlobal'][k] for k in 'xyz']
            pitch = math.radians(mount['baseRotationGlobal']['x'])
            ob.matrix_world = Matrix.Translation(loc) @ Matrix.Rotation(-pitch,4,'X') @ Matrix.Rotation(math.radians(-angle),4,'Z')
        elif g == 'roof3':
            ob.data.vertices.foreach_set('co', folding.deform_many(rest[short], roof).ravel())
            ob.data.update()
        elif g.startswith('roof'):
            i = int(g[4:])
            ref = [Vector(c) + Vector((0, folding.seams[min(i, 2)][0], 1.3)) for c in probe]
            ob.matrix_world = fitted([tuple(c) for c in ref], [folding.pose(i, tuple(c), roof) for c in ref])
        elif g.startswith('door') and doors:
            s = 1 if g.endswith('L') else -1
            ref = [Vector((.9 * s, -.5, .6)) + Vector(c) for c in probe]
            ob.matrix_world = fitted([tuple(c) for c in ref], [door_path(tuple(c), s, doors) for c in ref])
        elif g.startswith(('window', 'quarterWindow')) and (windows or doors):
            s = 1 if g.endswith('L') else -1
            ref = [Vector((.85 * s, .2, 1.1)) + Vector(c) * .3 for c in probe]
            m = fitted([tuple(c) for c in ref], [window_path(tuple(c), windows) for c in ref]) if windows else Matrix.Identity(4)
            if g.startswith('window') and doors:
                ref2 = [m @ c for c in ref]
                m = fitted([tuple(c) for c in ref2], [door_path(tuple(c), s, doors) for c in ref2]) @ m
            ob.matrix_world = m
    # Visibility as in eld76Motion.lua.
    state = 2 if roof >= .995 else 1 if roof > .005 else 0
    for short, ob in objects.items():
        g = group(short)
        if short.startswith(('top_well_cover', 'top_well_piping')): ob.hide_render = state != 2
        elif g.startswith('roof'): ob.hide_render = state == 2 or (short.startswith('gusset') and state == 0)

scene.render.engine = 'BLENDER_WORKBENCH'
sh = scene.display.shading
sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'
sh.show_backface_culling = True
sh.show_cavity = True; sh.show_specular_highlight = True
scene.display.render_aa = '8'
scene.render.resolution_x, scene.render.resolution_y = 1280, 860
world = bpy.data.worlds.new('w'); scene.world = world
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); scene.collection.objects.link(cam); scene.camera = cam
from mathutils.bvhtree import BVHTree
def tree(names):
    verts, polys, owner = [], [], []
    for short in names:
        ob = objects[short]
        m = ob.matrix_world
        base = len(verts)
        verts.extend(m @ v.co for v in ob.data.vertices)
        polys.extend([base + i for i in p.vertices] for p in ob.data.polygons)
        owner.extend([short] * len(ob.data.polygons))
    centre = [sum((verts[i] for i in q), Vector()) / 3 for q in polys]
    return BVHTree.FromPolygons(verts, polys, all_triangles=True), owner, centre

def collide(times):
    sections = {i: [k for k in objects if group(k) == 'roof' + str(i)] for i in range(4)}
    for t in times:
        motion(t, 0, 1)
        static = [k for k, ob in objects.items() if not group(k).startswith('roof') and not ob.hide_render
                  and not group(k).startswith(('rim', 'tyre', 'hub', 'upright')) and not k.startswith('tire')]
        s_tree, s_owner, _ = tree(static)
        report = []
        trees = {i: tree([k for k in names if not objects[k].hide_render]) for i, names in sections.items()}
        for i, (tr, own, cen) in trees.items():
            hits = {}
            for a, b in tr.overlap(s_tree):
                key = own[a] + '>' + s_owner[b]
                h = hits.setdefault(key, [0, Vector(), Vector((9, 9, 9)), Vector((-9, -9, -9))])
                h[0] += 1; h[1] += cen[a]
                for c in range(3): h[2][c] = min(h[2][c], cen[a][c]); h[3][c] = max(h[3][c], cen[a][c])
            for k, h in sorted(hits.items(), key=lambda kv: -kv[1][0]):
                m = h[1] / h[0]
                report.append(f'{k}:{h[0]}@({m.x*1000:.0f},{m.y*1000:.0f},{m.z*1000:.0f})x{h[2].x*1000:.0f}..{h[3].x*1000:.0f}y{h[2].y*1000:.0f}..{h[3].y*1000:.0f}z{h[2].z*1000:.0f}..{h[3].z*1000:.0f}')
        for i in range(4):
            for j in range(i + 2, 4):
                n = len(trees[i][0].overlap(trees[j][0]))
                if n: report.append(f'roof{i}>roof{j}:{n}')
        print('COLLIDE %.3f %s' % (t, '\n  '.join(report) if report else '-'), flush=True)

def pick(view, cols=64, rows=36):
    """Character map of the first front face per pixel, as the game culls
    back faces. '.' marks rays that leave the car."""
    dg = bpy.context.evaluated_depsgraph_get()
    origin = Vector(view['cam'])
    fwd = (Vector(view['target']) - origin).normalized()
    right = fwd.cross(Vector((0, 0, 1))).normalized(); up = right.cross(fwd)
    half = 18 / view.get('lens', 35)
    legend, lines, hole = {}, [], []
    for r in range(rows):
        line = ''
        for c in range(cols):
            d = (fwd + right * half * (2 * (c + .5) / cols - 1) + up * half * rows / cols * (1 - 2 * (r + .5) / rows) * 1.5).normalized()
            o, name, back, passed = origin.copy(), None, 0, []
            for _ in range(8):
                hit, loc, nrm, idx, ob, mtx = scene.ray_cast(dg, o, d)
                if not hit: break
                # Geometric normal from the winding, as the GPU culls.
                nrm = (ob.matrix_world.to_3x3() @ ob.data.polygons[idx].normal).normalized()
                if nrm.dot(d) > 0 and not ob.hide_render:
                    back += 1; passed.append((ob.name, loc.copy())); o = loc + d * 1e-4; continue
                if ob.hide_render: o = loc + d * 1e-4; continue
                name = ob.name; break
            if name is None: line += '.'; continue
            if name in view.get('locate', []):
                hole.append((loc, o, d))
                print('THROUGH %s at (%.0f,%.0f,%.0f) past %s' % (name[6:], loc.x*1000, loc.y*1000, loc.z*1000,
                      ' '.join('%s(%.0f,%.0f,%.0f)' % (n[6:], q.x*1000, q.y*1000, q.z*1000) for n, q in passed) or '-'))
            key = legend.setdefault(name, 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789'[len(legend) % 62])
            line += key.lower() if back else key
        lines.append(line)
    print('PICK', view['name'])
    for l in lines: print('  ' + l)
    print('  ' + ' '.join(f'{v}={k}' for k, v in legend.items()), flush=True)
    for plane in view.get('planes', []):
        pts = []
        for loc, o, d in hole:
            ax = view.get('axis', 0)
            t = (plane - origin[ax]) / d[ax] if abs(d[ax]) > 1e-6 else -1
            if t > 0: pts.append(origin + d * t)
        if pts:
            u = 1 if view.get('axis', 0) != 1 else 0
            us = sorted(q[u] for q in pts); zs = sorted(q.z for q in pts)
            print('HOLE %s=%.3f n=%d %s %.3f..%.3f z %.3f..%.3f' % ('xyz'[view.get('axis', 0)], plane, len(pts), 'xyz'[u], us[0], us[-1], zs[0], zs[-1]))
            for zz in [round(.45 + .05 * k, 2) for k in range(13)]:
                band = [q[u] for q in pts if abs(q.z - zz) < .025]
                if band: print('   z %.2f %s %.3f..%.3f' % (zz, 'xyz'[u], min(band), max(band)))

for view in views:
    for key,mat in mats.items():
        option=key+'.skin_interior.trim'+view.get('trim','642')
        if option in materials:mat.diffuse_color=colour(option)
    if 'check' in view:
        collide(view['check'])
        continue
    if view.get('pick'):
        motion(view.get('roof', 0), view.get('doors', 0), 0)
        for short in view.get('hide', []):
            if short in objects: objects[short].hide_render = True
        pick(view)
        continue
    motion(view.get('roof', 0), view.get('doors', 0), view.get('windows', 1 if view.get('roof', 0) > 0 else 0),view.get('steer',0),view.get('mph',0))
    for short in view.get('hide', []):
        if short in objects: objects[short].hide_render = True
    cam.location = view['cam']
    cam.rotation_euler = (Vector(view['target']) - Vector(view['cam'])).to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = view.get('lens', 35)
    cam.data.clip_start = .01
    sh.light = view.get('light', 'STUDIO')
    if view.get('highlight'):
        sh.color_type = 'OBJECT'
        for short, ob in objects.items():
            ob.color = (1, 0, 1, 1) if short in view['highlight'] else tuple(ob.data.materials[0].diffuse_color)
    else:
        sh.color_type = 'TEXTURE' if view.get('texture') else 'MATERIAL'
    if sh.light == 'MATCAP': sh.studio_light = 'metal_carpaint.exr'
    scene.render.filepath = str(outdir / (view['name'] + '.png'))
    bpy.ops.render.render(write_still=True)
    print('RENDERED', view['name'], flush=True)
