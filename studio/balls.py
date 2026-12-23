"""Six project balls. Each one hops on a contribution square, turns in the air and shows logo, then label.
blender -b -P balls.py -- [--only risker,clozi] [--frames 0,50] [--spp 48] [--out balls]"""
import bpy, sys, math, pathlib, argparse
from mathutils import Vector, Quaternion
R = pathlib.Path(__file__).parent; sys.path.insert(0, str(R))
from ball import ball_mesh, cover, srgb
ap = argparse.ArgumentParser(); ap.add_argument('--only', default=''); ap.add_argument('--frames', default='')
ap.add_argument('--spp', type=int, default=48); ap.add_argument('--out', default='balls'); ap.add_argument('--w', type=int, default=440); ap.add_argument('--h', type=int, default=530)
A = ap.parse_args(sys.argv[sys.argv.index('--') + 1:])
FPS, DUR = 20, 5.0; NF = int(FPS * DUR); HALF = DUR / 2

# body colour, front texture, width of the front print (ball diameter is 2)
# EduWealth and TapFredi logos were cut from these exact grounds, so the body has to match them
SPEC = {
  'risker':     ('#1C428B', 'risker', 1.62),
  'clozi':      ('#ED3814', 'clozi', 1.80),
  'tapfredi':   ('#6E9452', 'tapfredi', 1.72),
  'eduwealth':  ('#F7F3EC', 'eduwealth', 1.60),
  'lcs':        ('#665852', 'lcs-primary', 1.50),
  'routepulse': ('#FFFFFF', 'routepulse', 1.56),
}

# ---------- motion: rest on the logo, hop with a half turn, rest on the label, hop back ----------
AIR, RISE = .62, .42; G = 8 * RISE / AIR ** 2; T0 = HALF / 2 - AIR / 2; T1 = T0 + AIR   # airborne from T0 to T1 in each half
PRESS, DIP = .24, .13
def smoother(a, b, x):
    t = min(1, max(0, (x - a) / (b - a))); return t*t*t*(t*(t*6 - 15) + 10)
def tile_z(s):
    if s < T0 - PRESS: return 0.
    if s < T0: u = (s - (T0 - PRESS)) / PRESS; return -DIP * math.sin(math.pi * u) ** 2 * 1.0      # it crouches, then throws
    if s < T1: a = s - T0; return .10 * math.exp(-a * 9) * math.sin(a * 24)
    a = s - T1; return -.21 * math.exp(-a * 6.2) * math.sin(a * 17)
def pose(t):
    t %= DUR; n = int(t // HALF); s = t - n * HALF
    tz = tile_z(s); air = max(0, s - T0) if T0 < s < T1 else 0
    z = tz if not air else .5 * G * air * (AIR - air)
    turn = .09 * (s / HALF) + .91 * smoother(T0 - .10, T1 + .22, s)
    hit = s - T1 if s > T1 else s + HALF - T1
    return z, tz, math.pi * (n + turn), math.exp(-hit * 2.1)

TILT = Quaternion((0, 1, 0), -math.radians(12))      # lean the axis to the camera, so both prints face it

# ---------- scene ----------
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
bo = ball_mesh(7); bo.rotation_mode = 'QUATERNION'
S = .98
bpy.ops.mesh.primitive_cube_add(size=1); ti = bpy.context.object; ti.scale = (2*S, 2*S, .36); bpy.ops.object.transform_apply(scale=True)
bv = ti.modifiers.new('b', 'BEVEL'); bv.width = .16; bv.segments = 6; bpy.ops.object.modifier_apply(modifier='b'); bpy.ops.object.shade_auto_smooth(angle=math.radians(35))
tm = bpy.data.materials.new('tile'); tm.use_nodes = True; nt = tm.node_tree; b = nt.nodes['Principled BSDF']
oi = nt.nodes.new('ShaderNodeObjectInfo'); nt.links.new(oi.outputs['Color'], b.inputs['Base Color']); nt.links.new(oi.outputs['Color'], b.inputs['Emission Color'])
b.inputs['Emission Strength'].default_value = .16; b.inputs['Roughness'].default_value = .5; b.inputs['Coat Weight'].default_value = .16; b.inputs['Coat Roughness'].default_value = .25; b.inputs['Specular IOR Level'].default_value = .3
ti.data.materials.append(tm)
OLIVE, LIME = Vector(srgb('#66742F')[:3]), Vector(srgb('#C7EF5F')[:3])

wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True; wd.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); wd.node_tree.nodes['Background'].inputs[1].default_value = .38
def area(loc, size, power, sy=None, look=(0, 0, 0)):
    l = bpy.data.lights.new('l', 'AREA'); l.energy = power; l.size = size
    if sy: l.shape = 'RECTANGLE'; l.size_y = sy
    o = bpy.data.objects.new('l', l); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
area((5.5, -4.2, 6.2), 4.2, 560)             # key, upper left, in front
area((-3.4, -4.6, 2.2), 1.2, 300, 5)         # two rims behind the ball, so dark covers read on a dark page
area((-3.4, 4.6, 2.2), 1.2, 380, 5)
cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co
cam.type = 'PERSP'; cam.lens = 90; cam.sensor_fit = 'HORIZONTAL'
tgt = Vector((0, 0, -.185)); el = math.radians(13); dist = 6.95
co.location = tgt + Vector((math.cos(el) * dist, 0, math.sin(el) * dist)); co.rotation_euler = (tgt - co.location).to_track_quat('-Z', 'Y').to_euler()

sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.samples = A.spp; cy.use_denoising = True; cy.use_adaptive_sampling = True; cy.max_bounces = 5
pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'METAL'; pr.get_devices()
for d in pr.devices: d.use = d.type == 'METAL'
cy.device = 'GPU'; cy.denoiser = 'OPENIMAGEDENOISE'; cy.denoising_use_gpu = True
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = A.w, A.h, 100
sc.render.film_transparent = True; sc.render.use_persistent_data = True; sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .4
sc.view_settings.view_transform = 'Khronos PBR Neutral'; sc.render.fps = FPS; sc.frame_start, sc.frame_end = 0, NF - 1
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'

names = A.only.split(',') if A.only else list(SPEC)
for name in names:
    body, front, fw = SPEC[name]; shift = (list(SPEC).index(name) - 2.5) * .09        # the hops run through the set like a wave
    bo.data.materials.clear(); bo.data.materials.append(cover(name, body, R/f'tex/{front}.png', R/f'tex/{name}-back.png', front_w=fw, back_w=2.0, coat=.5))
    bo.animation_data_clear(); ti.animation_data_clear(); lit = {}
    for f in range(-1, NF + 2):
        z, tz, a, lit[f] = pose(f / FPS - shift + DUR)
        q = TILT @ Quaternion((0, 0, 1), a + 2 * math.pi * ((f / FPS - shift) // DUR))      # keep the angle growing across the loop seam
        bo.location = (0, 0, z); bo.rotation_quaternion = q; ti.location = (0, 0, tz - 1.18)
        bo.keyframe_insert('location', frame=f); bo.keyframe_insert('rotation_quaternion', frame=f); ti.keyframe_insert('location', frame=f)
    out = pathlib.Path(A.out); out = (out if out.is_absolute() else R / out) / name; out.mkdir(parents=True, exist_ok=True)
    for f in ([int(x) for x in A.frames.split(',')] if A.frames else range(NF)):
        if (out / f'{f:04d}.png').exists() and not A.frames: continue
        sc.frame_set(f); ti.color = (*OLIVE.lerp(LIME, lit[f]), 1)
        sc.render.filepath = str(out / f'{f:04d}.png'); bpy.ops.render.render(write_still=True)
print('TIMES balls done', names)
