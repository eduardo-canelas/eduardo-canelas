"""One year of real GitHub contributions as a fairway. A CETECH ball crosses it and drops into today.
blender -b -P hero.py -- [--frames a,b,c | --all] [--w 1280 --h 640] [--spp 48] [--out dir] [--tall]"""
import bpy, sys, json, math, pathlib, argparse
import numpy as np
from mathutils import Vector, Quaternion, Matrix
R = pathlib.Path(__file__).parent; sys.path.insert(0, str(R))
from ball import ball_mesh, cover, srgb
ap = argparse.ArgumentParser(); ap.add_argument('--frames', default=''); ap.add_argument('--all', action='store_true')
ap.add_argument('--w', type=int, default=1280); ap.add_argument('--h', type=int, default=640)
ap.add_argument('--spp', type=int, default=48); ap.add_argument('--out', default='frames'); ap.add_argument('--tall', action='store_true')
ap.add_argument('--range', default='')
A = ap.parse_args(sys.argv[sys.argv.index('--') + 1:])
FPS, DUR = 24, 13.0; NF = int(FPS * DUR)

# ---------- data ----------
cal = json.loads((R / 'calendar.json').read_text())['data']['user']['contributionsCollection']['contributionCalendar']
days = [(w, d['weekday'], d['contributionCount'], d['date']) for w, k in enumerate(cal['weeks']) for d in k['contributionDays']]
W = np.array([d[0] for d in days], float); Y = 3 - np.array([d[1] for d in days], float); CNT = np.array([d[2] for d in days])
TODAY = len(days) - 1; TX, TY = W[TODAY], Y[TODAY]
level = np.select([CNT == 0, CNT <= 5, CNT <= 25, CNT <= 80], [0, 1, 2, 3], 4)
H = np.where(CNT == 0, 0, .10 + 1.35 * np.log1p(CNT) / np.log1p(CNT.max()))
RAMP = np.array([srgb(h)[:3] for h in ('#23281F', '#4E5728', '#7F8C3A', '#AAC24E', '#CDEB62')])
FULL = RAMP[level]; INK = np.array(srgb('#23281F')[:3]); LIME = np.array(srgb('#C7EF5F')[:3])
DIM = INK + (FULL - INK) * .16

# ---------- helpers ----------
def ss(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t*t*(3 - 2*t)
def ease(a, b, x):
    t = float(np.clip((x - a) / (b - a), 0, 1)); return t*t*t*(t*(t*6 - 15) + 10)

# ---------- ball path ----------
r = .40; G = 80.0; FLUSH = .03
LAND = [(5., 3.42), (16.5, 4.06), (27., 4.64), (35.5, 5.14), (41.5, 5.54), (45.2, 5.82)]
STOP_X = TX - .62; ROLL0 = LAND[-1][1]; ROLL1 = ROLL0 + 1.75; HANG = ROLL1 + .72; DROP = HANG + .42
def ball_at(t):
    """x, z, roll angle about +Y"""
    x0, t0 = LAND[0]
    if t < t0:
        d = t0 - t; x = x0 - 19 * d; z = FLUSH + r + 9.2 * d - .5 * G * d * d * .25
        z = FLUSH + r + 11 * d - .5 * 14 * d * d
    elif t < ROLL0:
        for (xa, ta), (xb, tb) in zip(LAND, LAND[1:]):
            if ta <= t < tb:
                u = (t - ta); T = tb - ta; x = xa + (xb - xa) * u / T; z = FLUSH + r + .5 * G * u * (T - u); break
    elif t < ROLL1:
        u = (t - ROLL0) / (ROLL1 - ROLL0); x = LAND[-1][0] + (STOP_X - LAND[-1][0]) * (1 - (1 - u) ** 2.15); z = FLUSH + r
    elif t < HANG:
        u = (t - ROLL1) / (HANG - ROLL1); x = STOP_X + .05 * u ** 3; z = FLUSH + r
    else:
        u = (t - HANG) / (DROP - HANG); u = min(u, 1.6)
        x = STOP_X + .05 + .60 * min(1, u ** 1.3); z = max(-.98 + r, FLUSH + r - 1.75 * max(0, u - .12) ** 2)
    return x, z, (x - STOP_X) / r - math.radians(33)

# ---------- tiles over time ----------
rng = np.random.default_rng(7); JIT = rng.uniform(-.04, .04, len(days))
DIST = np.hypot(W - TX, (Y - TY) * 1.3)
WAVE0 = DROP + .34; WSPEED = 19.0
def state(t):
    """height and colour of every tile"""
    x, z, _ = ball_at(min(t, DROP)); on = ss(1.9, 2.8, t)       # lights go down as we dive
    lit = np.zeros(len(days)); lift = np.zeros(len(days)); bow = np.zeros(len(days))
    # the ground bows ahead of the ball, and springs back behind it
    ahead = W - x; lane = 1 - ss(.6, 2.6, np.abs(Y - TY))
    if t > 2.2:
        near = ss(8.5, 3.0, ahead) * ss(-5.5, -1.5, ahead) if False else (1 - ss(3.0, 8.5, ahead)) * ss(-5.0, -1.2, ahead)
        bow = np.maximum(bow, lane * near * ss(2.4, 3.0, t))
        green = ss(43.5, 45.5, W) * ss(4.3, 5.1, t); bow = np.maximum(bow, green)
    # every landing sends a ring through the tiles
    for xb, tb in LAND:
        a = t - tb
        if 0 <= a < 1.6:
            d = np.hypot(W - xb, Y - TY); ring = np.exp(-((d - a * 11) / 1.0) ** 2) * math.exp(-a * 2.6)
            lift += .42 * ring; lit = np.maximum(lit, np.exp(-(d / (1.3 + a * 5)) ** 2) * math.exp(-a * 2.2))
    if ROLL0 < t < WAVE0 + 1:
        d = np.hypot(W - x, Y - TY); lit = np.maximum(lit, .55 * np.exp(-(d / 1.25) ** 2) * (1 - ss(WAVE0, WAVE0 + .4, t)))
    # colour the ball has already woken up stays a little warmer
    woken = ss(-.5, 2.5, x - W) * on * .30
    base = DIM + (FULL - DIM) * np.clip((1 - on) + woken, 0, 1)[:, None]
    # the drop: one wave runs back through the whole year
    a = t - WAVE0 - DIST / WSPEED
    done = ss(-.02, .22, a); hit = np.where(a > 0, np.exp(-a * 3.0), 0) * ss(-.03, .05, a)
    base = base + (FULL - base) * done[:, None]; lit = np.maximum(lit, hit)
    spring = np.where(a > 0, np.exp(-a * 4.2) * np.sin(a * 11), 0)
    bow = bow * (1 - done)
    h = (H + JIT * 0) * (1 - bow) + FLUSH + lift * (1 - .75 * bow) + .75 * spring
    col = base + (LIME * 1.06 - base) * np.clip(lit, 0, 1)[:, None]
    # today's tile is the cup: it opens for the ball and closes under the wave
    opened = ss(4.6, 5.3, t) * (1 - ss(DROP + 1.15, DROP + 1.75, t))
    h[TODAY] = h[TODAY] * (1 - opened) - .98 * opened; col[TODAY] = LIME
    return h, col

# ---------- scene ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; col0 = sc.collection
def add(o): col0.objects.link(o); return o
def mat(name, hexc, rough=.5, spec=.5, coat=0., emit=0.):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = srgb(hexc); b.inputs['Roughness'].default_value = rough
    b.inputs['Specular IOR Level'].default_value = spec; b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .15
    if emit: b.inputs['Emission Color'].default_value = srgb(hexc); b.inputs['Emission Strength'].default_value = emit
    return m
# tiles
S = .43
bpy.ops.mesh.primitive_cube_add(size=1); cu = bpy.context.object; cu.scale = (2*S, 2*S, 2.2); cu.location = (0, 0, -1.1)
bpy.ops.object.transform_apply(location=True, scale=True)
bv = cu.modifiers.new('b', 'BEVEL'); bv.width = .085; bv.segments = 5; bpy.ops.object.modifier_apply(modifier='b')
bpy.ops.object.shade_auto_smooth(angle=math.radians(35)) if hasattr(bpy.ops.object, 'shade_auto_smooth') else bpy.ops.object.shade_smooth()
tm = bpy.data.materials.new('tile'); tm.use_nodes = True; nt = tm.node_tree; b = nt.nodes['Principled BSDF']
oi = nt.nodes.new('ShaderNodeObjectInfo'); nt.links.new(oi.outputs['Color'], b.inputs['Base Color']); nt.links.new(oi.outputs['Color'], b.inputs['Emission Color'])
b.inputs['Emission Strength'].default_value = .16; b.inputs['Roughness'].default_value = .5; b.inputs['Coat Weight'].default_value = .16; b.inputs['Coat Roughness'].default_value = .25; b.inputs['Specular IOR Level'].default_value = .3
cu.data.materials.clear(); cu.data.materials.append(tm)
tiles = []
for i in range(len(days)):
    o = cu.copy(); add(o); o.location = (W[i], Y[i], 0); tiles.append(o)
bpy.data.objects.remove(cu)
# ground with a real hole under today
gm = mat('ground', '#141614', .55, .35); q = .47; B = 160
def quad(name, x0, x1, y0, y1, m):
    me = bpy.data.meshes.new(name); me.from_pydata([(x0,y0,0),(x1,y0,0),(x1,y1,0),(x0,y1,0)], [], [(0,1,2,3)]); me.materials.append(m); add(bpy.data.objects.new(name, me))
quad('g1', -B, TX-q, -B, B, gm); quad('g2', TX+q, B, -B, B, gm); quad('g3', TX-q, TX+q, -B, TY-q, gm); quad('g4', TX-q, TX+q, TY+q, B, gm)
me = bpy.data.meshes.new('cup'); z = -2.6; c = [(TX-q,TY-q),(TX+q,TY-q),(TX+q,TY+q),(TX-q,TY+q)]
me.from_pydata([(*p, 0) for p in c] + [(*p, z) for p in c], [], [(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]); me.materials.append(mat('cup', '#A9C74F', .6, .2, 0, .05)); add(bpy.data.objects.new('cup', me))
# type, lying on the ground like paint with a little body
fB = bpy.data.fonts.load(str(R/'fonts/Bricolage-600.ttf')); fM = bpy.data.fonts.load(str(R/'fonts/JBMono-600.ttf'))
paper = mat('paper', '#F4F2EA', .6, .3, 0, .30); grey = mat('grey', '#A9AFA0', .7, .2, 0, .30); limeM = mat('limeM', '#C7EF5F', .5, .3, 0, .25)
def text(s, size, x, y, m, font=fB, align='LEFT', ext=.05, track=1.0, z=.0):
    cu = bpy.data.curves.new(s, 'FONT'); cu.body = s; cu.font = font; cu.size = size; cu.align_x = align; cu.extrude = ext; cu.space_character = track
    cu.materials.append(m); o = add(bpy.data.objects.new(s, cu)); o.location = (x, y, z + ext); return o
def width(o): bpy.context.view_layer.update(); return o.dimensions.x
def fit(s, target, x, y, m, track=.955, ext=.16):
    o = text(s, 1, x, y, m, track=track, ext=ext); k = target / width(o); o.data.size = k
    bpy.context.view_layer.update(); xs = [c[0] for c in o.bound_box]; o.location.x = x - min(xs); return o, k
L, Rr = -.45, 52.45
names = []
if not A.tall:
    o, k = fit('Eduardo Canelas Eterovic', Rr - L, L, 5.75, paper); names.append(o)
else:
    # phone: the name on three lines, so it stays large at 340 px wide
    for word, y in (('Eterovic', 6.2), ('Canelas', 18.0), ('Eduardo', 29.8)):
        o = text(word, 13.4, 0, y, paper, track=.955, ext=.2); bpy.context.view_layer.update(); o.location.x = L - min(c[0] for c in o.bound_box); names.append(o)
MON = ['JAN','FEB','MAR','APR','MAY','JUN','JUL','AUG','SEP','OCT','NOV','DEC']; seen = None
for w, k in enumerate(cal['weeks']):
    m = int(k['firstDay'][5:7])
    if m != seen and w < 52: text(MON[m-1], 1.0, w - .43, -5.05, grey, fM, ext=.02, track=1.05)
    seen = m
total = f"{cal['totalContributions']:,}"
if not A.tall:
    text(f'{total} contributions in one year. Every square is a day.', 1.72, L, -8.35, paper, ext=.04, track=.985)
    text('Software engineer · AI engineer', 1.72, Rr, 12.55, paper, align='RIGHT', ext=.04, track=.985)
else:
    text(f'{total} contributions in one year.', 2.9, L, -9.6, paper, ext=.04, track=.985)
    text('Every square is a day.', 2.9, L, -12.9, paper, ext=.04, track=.985)
    text('Software engineer', 2.6, Rr, 44.9, paper, align='RIGHT', ext=.04, track=.985); text('AI engineer', 2.6, Rr, 41.9, paper, align='RIGHT', ext=.04, track=.985)
# the CETECH mark, imported as curves
from mark import mark, CLIP
def import_mark(x, y, h):
    import tempfile
    # the open C is drawn as an explicit path here, since the SVG importer drops clip paths
    ao, ai = math.asin(17 / 51), math.asin(17 / 32); arc = lambda a0, a1, rx, ry: [(39 + rx * math.cos(a), 50 + ry * math.sin(a)) for a in np.linspace(a0, a1, 72)]
    pc = arc(ao, 2 * math.pi - ao, 39, 51) + arc(2 * math.pi - ai, ai, 18, 32)
    Cc = 'M' + ' L'.join(f'{a:.3f} {b:.3f}' for a, b in pc) + ' Z'
    from mark import L as LL
    paths = [(Cc, 0, paper), (LL[0], 0, paper), (LL[1], 0, paper), (Cc, 285, paper), (LL[2], 0, paper), ('M422 0h30v100h-30Z', 0, limeM)]
    svg = '<svg xmlns="http://www.w3.org/2000/svg" width="452" height="104" viewBox="0 -2 452 104">' + ''.join(f'<path transform="translate({dx})" d="{d}"/>' for d, dx, _ in paths) + '</svg>'
    p = pathlib.Path(tempfile.mkdtemp()) / 'm.svg'; p.write_text(svg)
    before = set(bpy.data.objects); bpy.ops.import_curve.svg(filepath=str(p)); new = [o for o in bpy.data.objects if o not in before]
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in new for c in o.bound_box]; mn = Vector((min(p.x for p in pts), min(p.y for p in pts), 0)); hh = max(p.y for p in pts) - mn.y; k = h / hh
    for o, (_, _, m) in zip(new, paths):
        o.data.materials.clear(); o.data.materials.append(m); o.data.dimensions = '2D'; o.data.fill_mode = 'BOTH'
        o.matrix_world = Matrix.Translation((x, y, .06)) @ Matrix.Scale(k, 4) @ Matrix.Translation(-mn) @ o.matrix_world
        o.data.extrude = .02 / k
import_mark(L, 43.4, 3.6) if A.tall else import_mark(L, 12.5, 1.75)
# split the name into letters, so the wave can lift them
letters = []
for o in names:
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.convert(target='MESH'); bpy.ops.mesh.separate(type='LOOSE')
    for p_ in list(bpy.context.selected_objects):
        xs = [(p_.matrix_world @ v.co).x for v in p_.data.vertices]; letters.append((p_, (min(xs) + max(xs)) / 2, p_.location.z))
def hop(t, x):
    a = t - WAVE0 - math.hypot(x - TX, 6.5) / WSPEED
    return 1.5 * math.exp(-a * 3.4) * abs(math.sin(a * 6.2)) if 0 < a < 2 else 0.
# ball
only = bpy.data.collections.new('ball only')
bo = ball_mesh(7); bo.data.materials.clear(); bo.data.materials.append(cover('white', '#F4F2EA', R/'tex/stamp.png', R/'tex/line.png', front_w=1.32, coat=.45))
only.objects.link(bo); bo.scale = (r,)*3; bo.rotation_mode = 'QUATERNION'
# light: one big soft key from upper left, a long rim at the far end of the year, a whisper of fill
wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True; wd.node_tree.nodes['Background'].inputs[0].default_value = srgb('#1B1F1B'); wd.node_tree.nodes['Background'].inputs[1].default_value = .55
def area(name, loc, look, size, power, color=(1,1,1), sy=None):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = power; l.size = size; l.color = color
    if sy: l.shape = 'RECTANGLE'; l.size_y = sy
    o = add(bpy.data.objects.new(name, l)); o.location = loc; o.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
area('key', (18, 26, 34), (28, 0, 0), 34, 15000)
area('rim', (-34, 0, 15), (30, 0, 0), 30, 9000, (.93, 1, .86), 10)
# a softbox that only the ball sees, so it stays white from the first bounce to the cup
bl = area('ball key', (50.2, -6.0, 8.6), (51.3, 0, .4), 3.0, 900); bs = bpy.data.lights.new('ball sun', 'SUN'); bs.energy = 1.5; bs.angle = .6
bso = add(bpy.data.objects.new('ball sun', bs)); bso.rotation_euler = Vector((-1, .5, -.8)).to_track_quat('-Z', 'Y').to_euler()
for q_ in (bl, bso): q_.light_linking.receiver_collection = only
cupc = bpy.data.collections.new('cup only'); cupc.objects.link(bpy.data.objects['cup']); cupc.objects.link(tiles[TODAY])
area('cup lamp', (TX, TY, 1.6), (TX, TY, -1), .8, 26).light_linking.receiver_collection = cupc

# camera
cam = bpy.data.cameras.new('cam'); co = add(bpy.data.objects.new('cam', cam)); sc.camera = co; co.rotation_mode = 'QUATERNION'; cam.clip_end = 400; cam.lens = 30; cam.sensor_fit = 'HORIZONTAL'
def look(p, q_, up): 
    f = (Vector(q_) - Vector(p)).normalized(); rt = f.cross(Vector(up)).normalized(); u = rt.cross(f)
    return Matrix((rt, u, -f)).transposed().to_quaternion()
ASP = A.w / A.h
CY = 17.2 if A.tall else 2.55; SPAN = 60.0
TOPZ = SPAN / (36 / cam.lens)
Q_TOP = Quaternion((1, 0, 0, 0)); P_TOP = Vector((26, CY, TOPZ))
def camera_at(t):
    # low camera: waits past today, looking back down the year; closes in for the lip
    push = ease(4.9, ROLL1 + .1, t); sink = ease(HANG + .05, DROP + .1, t)
    V = Vector
    if A.tall: P0, P1, P2, T0, T1, T2 = V((57.3, -.7, 3.7)), V((53.3, -.36, 1.4)), V((53.5, -.32, 1.95)), V((44.5, 0, .0)), V((STOP_X + .1, .02, .30)), V((TX - .02, 0, .02))
    else: P0, P1, P2, T0, T1, T2 = V((58.6, -.9, 3.3)), V((54.35, -.55, 1.38)), V((54.6, -.5, 1.75)), V((42, 0, .7)), V((STOP_X, .02, .50)), V((TX - .1, 0, .12))
    p = P0.lerp(P1, push).lerp(P2, sink); tgt = T0.lerp(T1, push).lerp(T2, sink)
    q_low = look(p, tgt, (0, 0, 1))
    dive = ease(1.15, 3.05, t); rise = ease(DROP - .04, DROP + 2.45, t); s = dive * (1 - rise)
    if s <= 0: return P_TOP, Q_TOP
    pos = P_TOP.lerp(p, s); pos.z = P_TOP.z + (p.z - P_TOP.z) * (1 - (1 - s) ** 1.35)
    q0 = Q_TOP.copy(); q1 = q_low.copy()
    if q0.dot(q1) < 0: q1.negate()
    return pos, q0.slerp(q1, s ** 1.15)
cam.dof.use_dof = True; cam.dof.aperture_blades = 0
# bake camera and ball so motion blur sees them move
for f in range(-1, NF + 2):
    t = (f % NF) / FPS if 0 <= f < NF else f / FPS
    p, q = camera_at(t); co.location = p; co.rotation_quaternion = q
    co.keyframe_insert('location', frame=f); co.keyframe_insert('rotation_quaternion', frame=f)
    x, z, a = ball_at(t); bo.location = (x, TY, z); bo.rotation_quaternion = Quaternion((0, 1, 0), a) @ Quaternion((1, 0, 0), 0)
    bo.keyframe_insert('location', frame=f); bo.keyframe_insert('rotation_quaternion', frame=f)
    low = 1 - min(1, abs(p.z - 1.3) / 12)
    cam.dof.focus_distance = max(.5, (Vector((min(x, TX), 0, .4)) - p).length); cam.dof.aperture_fstop = 1.1 if p.z < 6 else 16
    cam.dof.keyframe_insert('focus_distance', frame=f); cam.dof.keyframe_insert('aperture_fstop', frame=f)
# render settings
sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.samples = A.spp; cy.use_denoising = True; cy.use_adaptive_sampling = True; cy.max_bounces = 5
pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'METAL'; pr.get_devices()
for d in pr.devices: d.use = d.type == 'METAL'
cy.device = 'GPU'
try: cy.denoiser = 'OPENIMAGEDENOISE'; cy.denoising_use_gpu = True
except Exception as e: print(e)
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = A.w, A.h, 100
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .4; sc.render.use_persistent_data = True
sc.view_settings.view_transform = 'Khronos PBR Neutral'; sc.render.fps = FPS; sc.frame_start, sc.frame_end = 0, NF - 1
sc.render.image_settings.file_format = 'PNG'
out = pathlib.Path(A.out); out = out if out.is_absolute() else R / out; out.mkdir(parents=True, exist_ok=True)
fr = range(NF) if A.all else [int(x) for x in A.frames.split(',')] if A.frames else []
if A.range: a_, b_ = A.range.split('-'); fr = [f for f in range(int(a_), min(int(b_), NF - 1) + 1) if not 0 < f < 27]  # 1 to 26 hold frame 0
print('TIMES roll', ROLL0, ROLL1, 'hang', HANG, 'drop', DROP, 'wave', WAVE0, 'end', WAVE0 + DIST.max() / WSPEED)
for f in fr:
    if (out / f'{f:04d}.png').exists() and not A.frames: continue  # resume a stopped render
    sc.frame_set(f); h, c = state(f / FPS)
    for i, o in enumerate(tiles): o.location.z = h[i]; o.color = (*c[i], 1)
    for o, x, z0 in letters: o.location.z = z0 + hop(f / FPS, x)
    bo.hide_render = f / FPS > DROP + 1.0 or f / FPS < 2.2
    sc.render.filepath = str(out / f'{f:04d}.png'); bpy.ops.render.render(write_still=True)
