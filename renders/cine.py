"""Cinematic renders of the 1976 Eldorado master in Blender 5.3 (Cycles, OptiX).

    flatpak run org.blender.Blender -b eld76_cadillac.blend -noaudio \
        -P cine.py -- <outdir> <shots,comma,separated|all> [preview]

The scene replaces the studio set of the master with a procedural set: wet
asphalt, a physical sky with a low sun, and per-shot lamps, paint and camera.
Coordinates as in the master: -Y is the front, +X the driver's side, +Z up.
"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
outdir = Path(args[0] if args else '.')
which = args[1] if len(args) > 1 else 'all'
preview = len(args) > 2 and args[2] == 'preview'
outdir.mkdir(parents=True, exist_ok=True)

scene = bpy.context.scene
mats = bpy.data.materials


def principled(name):
    return next(n for n in mats[name].node_tree.nodes if n.type == 'BSDF_PRINCIPLED')


# ---------------------------------------------------------------- render setup
prefs = bpy.context.preferences.addons['cycles'].preferences
for kind in ('OPTIX', 'CUDA'):
    try:
        prefs.compute_device_type = kind
        prefs.get_devices()
        if any(d.type == kind for d in prefs.devices):
            for d in prefs.devices:
                d.use = d.type == kind
            break
    except Exception as exc:  # device type not available
        print('CINE device', kind, exc)
scene.render.engine = 'CYCLES'
scene.cycles.device = 'GPU'
scene.cycles.samples = 48 if preview else 420
scene.cycles.use_adaptive_sampling = True
scene.cycles.adaptive_threshold = 0.02 if preview else 0.012
scene.cycles.use_denoising = True
try:
    scene.cycles.denoiser = 'OPENIMAGEDENOISE'
    scene.cycles.denoising_use_gpu = True
except Exception as exc:
    print('CINE denoiser', exc)
scene.cycles.max_bounces = 10
scene.cycles.diffuse_bounces = 4
scene.cycles.glossy_bounces = 6
scene.cycles.transmission_bounces = 10
scene.cycles.transparent_max_bounces = 16
scene.cycles.volume_bounces = 0
scene.cycles.caustics_reflective = False
scene.cycles.caustics_refractive = False
scene.render.resolution_x = 960 if preview else 2560
scene.render.resolution_y = 540 if preview else 1440
scene.render.resolution_percentage = 100
scene.render.film_transparent = False
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGB'
scene.render.image_settings.color_depth = '8'
scene.render.image_settings.compression = 35
scene.render.use_persistent_data = True
scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = 'AgX - Medium High Contrast'
scene.view_settings.gamma = 1.0

# ------------------------------------------------------------- strip the studio
for ob in list(bpy.data.objects):
    if ob.type == 'LIGHT' or ob.name == 'Slate':
        bpy.data.objects.remove(ob)
for name in ('05 Chassis',):
    pass
col = bpy.data.collections


def configure(top='open', skirts=False):
    col['08 Open'].hide_render = top != 'open'
    col['09 Closed'].hide_render = top != 'closed'
    col['10 Skirts'].hide_render = not skirts


# ------------------------------------------------------------------- materials
ORIG = principled('eld76_main')
IVORY = (0.87, 0.78, 0.51)
PAINTS = {
    # name: (base colour, metallic, roughness)
    'green': ((0.045, 0.125, 0.08), 0.62, 0.27),    # Dunbarton Green, deep
    'ivory': (IVORY, 0.05, 0.24),
    'claret': ((0.32, 0.045, 0.07), 0.65, 0.28),
    'blue': ((0.055, 0.115, 0.26), 0.75, 0.26),
    'ember': ((0.42, 0.085, 0.045), 0.85, 0.28),
    'black': ((0.012, 0.012, 0.015), 0.1, 0.2),
}


def paint(key):
    rgb, met, rough = PAINTS[key]
    bs = principled('eld76_main')
    bs.inputs['Base Color'].default_value = (*rgb, 1.0)
    bs.inputs['Metallic'].default_value = met
    bs.inputs['Roughness'].default_value = rough
    bs.inputs['Coat Weight'].default_value = 0.7
    bs.inputs['Coat Roughness'].default_value = 0.035


def interior():
    """Black dashboard, carpet and soft top; light beige leather and welt."""
    def setp(matname, rgb, rough=None):
        bs = principled(matname)
        bs.inputs['Base Color'].default_value = (*rgb, 1.0)
        if rough is not None:
            bs.inputs['Roughness'].default_value = rough
    setp('eld76_dashboard', (0.012, 0.012, 0.014), 0.50)
    setp('eld76_carpet', (0.018, 0.018, 0.020), 0.95)
    setp('eld76_leather', (0.84, 0.75, 0.58), 0.47)
    setp('eld76_welt', (0.58, 0.50, 0.36), 0.43)
    setp('eld76_canvas', (0.032, 0.034, 0.034), 0.82)


def emission(matname, rgb, strength):
    bs = principled(matname)
    bs.inputs['Emission Color'].default_value = (*rgb, 1.0)
    bs.inputs['Emission Strength'].default_value = strength


def lamps_on(rear=0.0, front=0.0, front_rgb=(1.0, 0.86, 0.66)):
    emission('eld76_tail', (1.0, 0.035, 0.02), rear)
    emission('eld76_lens', front_rgb, front)
    # amber parking lamps and side markers share the atlas texture, leave them


def make_floor(name, wet=True):
    me = bpy.data.meshes.new(name)
    s = 600.0
    me.from_pydata([(-s, -s, 0), (s, -s, 0), (s, s, 0), (-s, s, 0)], [], [(0, 1, 2, 3)])
    me.update()
    ob = bpy.data.objects.new(name, me)
    scene.collection.objects.link(ob)
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    bs = nt.nodes.new('ShaderNodeBsdfPrincipled')
    nt.links.new(bs.outputs[0], out.inputs['Surface'])
    bs.inputs['Specular IOR Level'].default_value = 0.6
    if not wet:
        bs.inputs['Base Color'].default_value = (0.012, 0.012, 0.014, 1)
        bs.inputs['Roughness'].default_value = 0.14
        me.materials.append(mat)
        return ob
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    mapn = nt.nodes.new('ShaderNodeMapping')
    mapn.inputs['Scale'].default_value = (0.055, 0.032, 1.0)
    nt.links.new(geo.outputs['Position'], mapn.inputs['Vector'])
    coarse = nt.nodes.new('ShaderNodeTexNoise')
    coarse.inputs['Scale'].default_value = 1.0
    coarse.inputs['Detail'].default_value = 4.0
    coarse.inputs['Roughness'].default_value = 0.55
    coarse.inputs['Distortion'].default_value = 0.4
    nt.links.new(mapn.outputs['Vector'], coarse.inputs['Vector'])
    rr = nt.nodes.new('ShaderNodeValToRGB')
    rr.color_ramp.elements[0].position = 0.42
    rr.color_ramp.elements[0].color = (0.045, 0.045, 0.045, 1)   # wet film
    rr.color_ramp.elements[1].position = 0.60
    rr.color_ramp.elements[1].color = (0.34, 0.34, 0.34, 1)     # damp asphalt
    nt.links.new(coarse.outputs['Fac'], rr.inputs['Fac'])
    nt.links.new(rr.outputs['Color'], bs.inputs['Roughness'])
    cr = nt.nodes.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].position = 0.42
    cr.color_ramp.elements[0].color = (0.010, 0.010, 0.012, 1)
    cr.color_ramp.elements[1].position = 0.60
    cr.color_ramp.elements[1].color = (0.030, 0.029, 0.028, 1)
    nt.links.new(coarse.outputs['Fac'], cr.inputs['Fac'])
    nt.links.new(cr.outputs['Color'], bs.inputs['Base Color'])
    grain = nt.nodes.new('ShaderNodeTexNoise')
    grain.inputs['Scale'].default_value = 90.0
    grain.inputs['Detail'].default_value = 3.0
    nt.links.new(geo.outputs['Position'], grain.inputs['Vector'])
    bump = nt.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.18
    bump.inputs['Distance'].default_value = 0.004
    nt.links.new(grain.outputs['Fac'], bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], bs.inputs['Normal'])
    me.materials.append(mat)
    return ob


# ------------------------------------------------------------------ sky & lamps
def make_world():
    w = bpy.data.worlds.new('CineSky')
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputWorld')
    bg = nt.nodes.new('ShaderNodeBackground')
    sky = nt.nodes.new('ShaderNodeTexSky')
    sky.sky_type = 'MULTIPLE_SCATTERING'
    nt.links.new(sky.outputs[0], bg.inputs[0])
    nt.links.new(bg.outputs[0], out.inputs[0])
    scene.world = w
    return w, bg, sky


def sky(rot_deg, elev_deg, strength=0.5, aerosol=2.5, sun=1.0, alt=0.0, air=1.0, ozone=1.0):
    """Physical sky. rot_deg counts clockwise from +Y (the car's rear); the sun
    stands at azimuth rot_deg, elevation elev_deg."""
    rot = math.radians(rot_deg)
    elev = math.radians(elev_deg)
    sky_node.sky_type = 'MULTIPLE_SCATTERING'
    sky_node.sun_disc = True
    sky_node.sun_size = math.radians(1.1)
    sky_node.sun_intensity = sun
    sky_node.sun_elevation = elev
    sky_node.sun_rotation = rot
    sky_node.altitude = alt
    sky_node.air_density = air
    sky_node.aerosol_density = aerosol
    sky_node.ozone_density = ozone
    bg_node.inputs['Strength'].default_value = strength
    return Vector((math.sin(rot) * math.cos(elev), math.cos(rot) * math.cos(elev), math.sin(elev)))


def plain_world(rgb, strength):
    sky_node.sky_type = 'MULTIPLE_SCATTERING'
    bg_node.inputs['Strength'].default_value = 0.0
    scene.world.use_nodes = True
    nt = scene.world.node_tree
    # insert a flat colour instead of the sky
    for l in list(bg_node.inputs['Color'].links):
        nt.links.remove(l)
    bg_node.inputs['Color'].default_value = (*rgb, 1.0)
    bg_node.inputs['Strength'].default_value = strength


def area(name, loc, target, size, energy, rgb=(1, 1, 1), size_y=None, shape='RECTANGLE', spread=180.0):
    li = bpy.data.lights.new(name, 'AREA')
    li.shape = shape
    li.size = size
    if size_y is not None:
        li.size_y = size_y
    li.energy = energy
    li.color = rgb
    li.spread = math.radians(spread)
    ob = bpy.data.objects.new(name, li)
    scene.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = (Vector(loc) - Vector(target)).to_track_quat('Z', 'Y').to_euler()
    return ob


def sun_lamp(to_sun, energy, rgb=(1.0, 0.62, 0.36), angle_deg=2.0):
    li = bpy.data.lights.new('SunLamp', 'SUN')
    li.energy = energy
    li.color = rgb
    li.angle = math.radians(angle_deg)
    ob = bpy.data.objects.new('SunLamp', li)
    scene.collection.objects.link(ob)
    ob.rotation_euler = Vector(to_sun).normalized().to_track_quat('Z', 'Y').to_euler()
    return ob


def camera(loc, target, lens, fstop=None, focus=None, sensor=36.0):
    cam = bpy.data.objects.get('CineCam')
    if cam is None:
        cam = bpy.data.objects.new('CineCam', bpy.data.cameras.new('CineCam'))
        scene.collection.objects.link(cam)
    cam.location = loc
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = lens
    cam.data.sensor_width = sensor
    cam.data.clip_start = 0.05
    cam.data.clip_end = 1500.0
    if fstop:
        cam.data.dof.use_dof = True
        cam.data.dof.focus_distance = focus if focus else (Vector(target) - Vector(loc)).length
        cam.data.dof.aperture_fstop = fstop
    else:
        cam.data.dof.use_dof = False
    scene.camera = cam
    return cam


# ------------------------------------------------------------- scene scaffolding
world, bg_node, sky_node = make_world()
floor = make_floor('WetAsphalt', wet=True)
studio_floor = make_floor('StudioFloor', wet=False)
studio_floor.hide_render = True


def reset():
    for ob in list(bpy.data.objects):
        if ob.name in ('CineCam',) or ob.type == 'LIGHT':
            bpy.data.objects.remove(ob)
    while len(scene.world.node_tree.nodes) > 0:
        break
    for l in list(bg_node.inputs['Color'].links):
        scene.world.node_tree.links.remove(l)
    scene.world.node_tree.links.new(sky_node.outputs[0], bg_node.inputs[0])
    floor.hide_render = False
    studio_floor.hide_render = True
    configure('open', False)
    paint('green')
    interior()
    lamps_on()
    scene.view_settings.exposure = 0.0


# ----------------------------------------------------------------------- shots
def shot_01():
    """Golden hour, front three-quarter, open top, Dunbarton Green."""
    configure('open', False)
    paint('green')
    to_sun = sky(rot_deg=151, elev_deg=3.0, strength=0.40, aerosol=2.8, sun=1.2)
    sun_lamp(to_sun, 1.7, (1.0, 0.60, 0.34), 2.5)
    area('Fill', (5.8, -5.6, 5.2), (0.0, -0.3, 0.6), 9.0, 360, (0.86, 0.90, 1.0), 6.0)
    camera((4.65, -7.65, 1.00), (0.02, -0.42, 0.60), 43)
    scene.view_settings.exposure = -0.35


def shot_02():
    """Twilight, rear three-quarter, closed top with skirts, tail lamps on."""
    configure('closed', True)
    paint('green')
    to_sun = sky(rot_deg=-23, elev_deg=1.3, strength=0.55, aerosol=4.4, sun=1.1)
    sun_lamp(to_sun, 1.5, (1.0, 0.48, 0.24), 2.0)
    lamps_on(rear=9.0, front=0.0)
    area('Fill', (-5.0, 5.5, 4.5), (0.0, 0.5, 0.6), 8.0, 340, (0.70, 0.79, 1.0), 5.0)
    camera((-4.35, 7.55, 0.92), (0.0, 0.38, 0.65), 46)
    scene.view_settings.exposure = 0.32


def shot_03():
    """Warm low sun, side profile, closed top with skirts."""
    configure('closed', True)
    paint('green')
    to_sun = sky(rot_deg=24, elev_deg=3.2, strength=0.42, aerosol=3.2, sun=1.2)
    sun_lamp(to_sun, 2.5, (1.0, 0.60, 0.34), 2.2)
    area('Fill', (7.0, -4.5, 4.2), (0.0, 0.0, 0.6), 9.0, 300, (0.86, 0.90, 1.0), 6.0)
    camera((9.6, 0.05, 0.86), (0.0, 0.06, 0.65), 50)
    scene.view_settings.exposure = -0.25


def shot_04():
    """Detail: grille, driver-side headlamp and hood ornament, shallow focus."""
    configure('open', False)
    paint('green')
    to_sun = sky(rot_deg=154, elev_deg=5.0, strength=0.42, aerosol=2.4, sun=1.0)
    sun_lamp(to_sun, 2.0, (1.0, 0.64, 0.38), 2.0)
    lamps_on(front=2.5)
    area('Fill', (4.2, -5.2, 3.2), (0.2, -2.8, 0.8), 5.0, 170, (0.92, 0.94, 1.0), 3.5)
    camera((1.72, -5.25, 0.80), (0.18, -2.80, 0.74), 78, fstop=3.5, focus=2.55)
    scene.view_settings.exposure = -0.55


def shot_05():
    """Cabin from the open driver's side, sunset through the windscreen."""
    configure('open', False)
    paint('green')
    to_sun = sky(rot_deg=-170, elev_deg=3.0, strength=0.32, aerosol=3.4, sun=1.0)
    sun_lamp(to_sun, 0.8, (1.0, 0.56, 0.32), 2.4)
    area('Cabin', (0.15, 0.10, 1.85), (0.25, -0.65, 0.95), 1.2, 60, (1.0, 0.86, 0.70), 0.9)
    area('Side', (2.4, 0.8, 1.9), (0.3, -0.4, 1.0), 1.5, 30, (0.82, 0.88, 1.0), 1.0)
    camera((1.15, 0.12, 1.33), (0.15, -0.60, 0.96), 36, fstop=4.5, focus=1.45)
    scene.view_settings.exposure = -0.4


def shot_06():
    """Dark studio, front three-quarter, closed top, green metallic."""
    configure('closed', False)
    paint('green')
    plain_world((0.010, 0.012, 0.018), 0.35)
    floor.hide_render = True
    studio_floor.hide_render = False
    area('Top', (0.0, 0.1, 4.6), (0.0, 0.0, 0.6), 7.0, 620, (1.0, 0.95, 0.88), 3.2)
    area('Left', (5.2, -1.0, 2.2), (0.4, 0.0, 0.7), 0.5, 300, (1.0, 0.90, 0.80), 5.5)
    area('Front', (2.5, -6.5, 1.6), (0.0, -1.8, 0.7), 5.0, 280, (0.95, 0.96, 1.0), 1.2)
    area('Rim', (-4.5, 4.8, 3.4), (0.0, 0.6, 0.8), 2.0, 520, (0.55, 0.72, 1.0), 2.0)
    camera((5.05, -7.45, 1.18), (0.0, -0.12, 0.66), 50)
    scene.view_settings.exposure = 0.0


SHOTS = {
    '01': ('01-golden-hour-front', shot_01),
    '02': ('02-twilight-rear', shot_02),
    '03': ('03-golden-hour-profile', shot_03),
    '04': ('04-grille-detail', shot_04),
    '05': ('05-cockpit-sunset', shot_05),
    '06': ('06-studio-innsbruck-blue', shot_06),
}
wanted = list(SHOTS) if which == 'all' else [k.strip() for k in which.split(',')]

for key in wanted:
    name, fn = SHOTS[key]
    reset()
    fn()
    scene.render.filepath = str(outdir / (name + ('.preview.png' if preview else '.png')))
    bpy.ops.render.render(write_still=True)
    print('CINE done', name)
