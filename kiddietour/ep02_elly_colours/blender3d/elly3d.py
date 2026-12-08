"""KiddieTour Ep 02 - true 3D pilot (Blender / Cycles): Elly finds RED.

Elly is modelled procedurally from the character sheet (blue skin, big pink-lined ears,
blue eyes, yellow/blue star cap, yellow star bandana, navy tail tuft) and animated frame by
frame from Python: walk-free acting, look, blink, ear flaps, a bezier trunk that reaches,
picks up and holds the apple, and lip-sync driven by the episode voice track.

  python elly3d.py -- START END FPS WIDTH HEIGHT SAMPLES OUTDIR [frame ...]
  e.g. python elly3d.py -- 28.4 40.2 24 1280 720 24 frames
Needs the `bpy` module (pip install bpy) and ../build/timeline.json from ../audio.py.
"""
import bpy, bmesh, json, math, os, sys
from mathutils import Vector, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
TL = json.load(open(os.path.join(HERE, '..', 'build', 'timeline.json')))
MOUTH = TL['mouth']
args = sys.argv[sys.argv.index('--') + 1:]
T0, T1, FPS, RX, RY, SPP, OUT = float(args[0]), float(args[1]), int(args[2]), int(args[3]), int(args[4]), int(args[5]), args[6]
ONLY = [int(a) for a in args[7:]]
OUT = os.path.abspath(OUT); os.makedirs(OUT, exist_ok=True)

clamp = lambda x, a=0.0, b=1.0: max(a, min(b, x))
sm = lambda x: (lambda y: y * y * (3 - 2 * y))(clamp(x))
seg = lambda t, a, b: sm((t - a) / (b - a))
bell = lambda t, a, b, e=0.25: seg(t, a, a + (b - a) * e) * (1 - seg(t, b - (b - a) * e, b))
hop = lambda t, t0, d=0.4: math.sin(clamp((t - t0) / d) * math.pi)
lerp = lambda a, b, k: a + (b - a) * k
def vlerp(a, b, k): return Vector(a).lerp(Vector(b), k)
def mouth_at(t):
    f = t * 30; i = int(f); k = f - i
    return lerp(MOUTH[min(i, len(MOUTH) - 1)], MOUTH[min(i + 1, len(MOUTH) - 1)], k)

bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene

# ------------------------------------------------------------------ materials
def mat(name, col, rough=0.5, sss=0.0, emit=0.0, coat=0.0, sheen=0.0, metal=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if sss: b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (0.4, 0.3, 0.3); b.inputs['Subsurface Scale'].default_value = 0.08
    if coat: b.inputs['Coat Weight'].default_value = coat
    if sheen: b.inputs['Sheen Weight'].default_value = sheen; b.inputs['Sheen Tint'].default_value = (1, 1, 1, 1)
    if emit: b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = emit
    return m
def srgb(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)
M = {
    'skin': mat('skin', srgb('#86b3ec'), 0.55, sss=0.25, sheen=0.35), 'skinD': mat('skinD', srgb('#6f9fe0'), 0.6, sss=0.2, sheen=0.3),
    'pink': mat('pink', srgb('#ff9fbb'), 0.6, sss=0.2, sheen=0.2), 'cheek': mat('cheek', srgb('#ff8fb0'), 0.7, sss=0.3),
    'white': mat('white', srgb('#ffffff'), 0.15, coat=0.6), 'iris': mat('iris', srgb('#2f7fe0'), 0.1, coat=1.0), 'pupil': mat('pupil', srgb('#0a1230'), 0.05, coat=1.0),
    'spark': mat('spark', (1, 1, 1), 0.0, emit=6.0), 'dark': mat('dark', srgb('#1d2244'), 0.5), 'mouth': mat('mouth', srgb('#6a1530'), 0.5),
    'tongue': mat('tongue', srgb('#ff7f9c'), 0.4, sss=0.3), 'nail': mat('nail', srgb('#f6fafd'), 0.3, coat=0.4), 'navy': mat('navy', srgb('#26306a'), 0.8, sheen=0.5),
    'yellow': mat('yellow', srgb('#ffd62e'), 0.65, sheen=0.4), 'blue': mat('blue', srgb('#2a6fe0'), 0.6, sheen=0.4), 'blueD': mat('blueD', srgb('#163f94'), 0.6),
    'apple': mat('apple', srgb('#e8141c'), 0.18, coat=0.8, sss=0.05), 'stem': mat('stem', srgb('#6b3d1f'), 0.7), 'leaf': mat('leaf', srgb('#4fb341'), 0.5, sss=0.2),
    'bark': mat('bark', srgb('#7e5130'), 0.8), 'canopy': mat('canopy', srgb('#5fb848'), 0.7, sss=0.15),
    'path': mat('path', srgb('#e6c793'), 0.9),
}
# cap crown: yellow front panel, blue sides (mask from object coordinates)
cap = bpy.data.materials.new('cap'); cap.use_nodes = True; nt = cap.node_tree; N = nt.nodes
bs = N['Principled BSDF']; bs.inputs['Roughness'].default_value = 0.65; bs.inputs['Sheen Weight'].default_value = 0.4
tc = N.new('ShaderNodeTexCoord'); sx = N.new('ShaderNodeSeparateXYZ'); ab = N.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'
cm = N.new('ShaderNodeMath'); cm.operation = 'LESS_THAN'; cm.inputs[1].default_value = 0.52
fr = N.new('ShaderNodeMath'); fr.operation = 'LESS_THAN'; fr.inputs[1].default_value = 0.0
mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'
mx.inputs['A'].default_value = (*srgb('#2a6fe0'), 1); mx.inputs['B'].default_value = (*srgb('#ffd62e'), 1)
L = nt.links.new
L(tc.outputs['Object'], sx.inputs[0]); L(sx.outputs['X'], ab.inputs[0]); L(ab.outputs[0], cm.inputs[0]); L(sx.outputs['Y'], fr.inputs[0])
L(cm.outputs[0], mu.inputs[0]); L(fr.outputs[0], mu.inputs[1]); L(mu.outputs[0], mx.inputs['Factor']); L(mx.outputs['Result'], bs.inputs['Base Color'])
M['cap'] = cap
# ground with soft variation
g = bpy.data.materials.new('ground'); g.use_nodes = True; nt = g.node_tree; N = nt.nodes
nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.2; ramp = N.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].color = (*srgb('#5aaa3e'), 1); ramp.color_ramp.elements[1].color = (*srgb('#9fd86a'), 1)
nt.links.new(nz.outputs['Fac'], ramp.inputs[0]); nt.links.new(ramp.outputs[0], N['Principled BSDF'].inputs['Base Color'])
N['Principled BSDF'].inputs['Roughness'].default_value = 0.9; N['Principled BSDF'].inputs['Sheen Weight'].default_value = 0.6
M['ground'] = g

# ------------------------------------------------------------------ helpers
def sphere(name, loc, scale, m, parent=None, seg=48, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.scale = scale; o.data.materials.append(m); bpy.ops.object.shade_smooth()
    if parent: setp(o, parent)
    return o
def setp(o, parent):
    bpy.context.view_layer.update(); mw = o.matrix_world.copy(); o.parent = parent; o.matrix_parent_inverse = parent.matrix_world.inverted(); o.matrix_world = mw
REST = {}
def empty(name, loc, parent=None):
    o = bpy.data.objects.new(name, None); S.collection.objects.link(o); o.location = loc
    bpy.context.view_layer.update()
    if parent: setp(o, parent)
    REST[name] = Vector(o.location)
    return o
def capsule(name, loc, r, h, m, parent=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=r, depth=h, location=(loc[0], loc[1], loc[2] + h / 2)); o = bpy.context.object; o.name = name
    o.data.materials.append(m); bpy.ops.object.shade_smooth()
    mod = o.modifiers.new('bev', 'BEVEL'); mod.width = r * 0.55; mod.segments = 6; mod.limit_method = 'NONE'
    if parent: setp(o, parent)
    return o
def star_mesh(name, r, depth, m, inner=0.45):
    bm = bmesh.new(); vs = []
    for i in range(10):
        a = math.pi / 2 + i * math.pi / 5; rr = r if i % 2 == 0 else r * inner; vs.append(bm.verts.new((math.cos(a) * rr, 0, math.sin(a) * rr)))
    f = bm.faces.new(vs); ext = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, verts=[v for v in ext['geom'] if isinstance(v, bmesh.types.BMVert)], vec=(0, depth, 0))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); o = bpy.data.objects.new(name, me); S.collection.objects.link(o); me.materials.append(m)
    mod = o.modifiers.new('bev', 'BEVEL'); mod.width = r * 0.08; mod.segments = 3
    return o

# ------------------------------------------------------------------ Elly
ROOT = empty('Elly', (0, 0, 0))
BODY = empty('body', (0, 0, 0), ROOT)
sphere('torso', (0, 0.05, 0.95), (0.8, 0.74, 0.72), M['skin'], BODY)
for sx_, sy_ in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
    lg = capsule(f'leg{sx_}{sy_}', (0.38 * sx_, -0.3 if sy_ < 0 else 0.5, 0.0), 0.27, 0.72, M['skin'] if sy_ < 0 else M['skinD'], BODY)
    if sy_ < 0:
        for k in (-1, 0, 1): sphere(f'nail{sx_}{k}', (0.38 * sx_ + k * 0.13, -0.56, 0.07), (0.065, 0.04, 0.055), M['nail'], BODY, 24)
# tail
bpy.ops.curve.primitive_bezier_curve_add(location=(0, 0, 0)); tail = bpy.context.object; tail.name = 'tail'
tp = tail.data.splines[0].bezier_points; tp[0].co = (0, 0.78, 1.0); tp[0].handle_left = (0, 0.7, 1.05); tp[0].handle_right = (0, 0.9, 0.98)
tp[1].co = (0.12, 1.0, 0.72); tp[1].handle_left = (0.08, 0.98, 0.85); tp[1].handle_right = (0.15, 1.0, 0.6)
tail.data.bevel_depth = 0.035; tail.data.materials.append(M['skinD']); setp(tail, BODY)
sphere('tuft', (0.13, 1.0, 0.66), (0.07, 0.07, 0.11), M['navy'], BODY, 24)
# bandana (curved triangle hugging the chest)
bm = bmesh.new(); rows = 6
for i in range(rows + 1):
    u = i / rows; z = lerp(1.38, 0.82, u); half = lerp(0.62, 0.0, u)
    for j in range(7):
        v = j / 6; x = lerp(-half, half, v); y = 0.05 - 0.74 * math.sqrt(max(0.05, 1 - (x / 0.8) ** 2 - ((z - 0.95) / 0.72) ** 2)) - 0.06
        bm.verts.new((x, y, z))
bm.verts.ensure_lookup_table()
for i in range(rows):
    for j in range(6):
        a, b2, c, d = i * 7 + j, i * 7 + j + 1, (i + 1) * 7 + j + 1, (i + 1) * 7 + j
        bm.faces.new([bm.verts[a], bm.verts[b2], bm.verts[c], bm.verts[d]])
me = bpy.data.meshes.new('bandana'); bm.to_mesh(me); band = bpy.data.objects.new('bandana', me); S.collection.objects.link(band)
me.materials.append(M['yellow']); band.modifiers.new('sol', 'SOLIDIFY').thickness = 0.025; band.modifiers.new('sub', 'SUBSURF').levels = 2
for p in me.polygons: p.use_smooth = True
setp(band, BODY)
bst = star_mesh('bandanaStar', 0.09, 0.02, M['blue']); bst.location = (0, -0.71, 1.0); bst.rotation_euler = (0.25, 0, 0); setp(bst, BODY)

HEAD = empty('head', (0, -0.05, 1.55), BODY)                 # pivot at the neck
def hp(x, y, z): return (x, y, z)                            # head-space helper (world coords at rest)
sphere('headball', (0, -0.15, 1.9), (0.78, 0.72, 0.72), M['skin'], HEAD)
EARS = []
for sd in (-1, 1):
    piv = empty(f'earpiv{sd}', (0.55 * sd, -0.05, 2.05), HEAD)
    sphere(f'ear{sd}', (1.05 * sd, 0.0, 1.95), (0.62, 0.07, 0.66), M['skin'], piv, rot=(0, sd * 0.25, 0))
    sphere(f'earIn{sd}', (1.07 * sd, -0.05, 1.93), (0.47, 0.05, 0.5), M['pink'], piv, rot=(0, sd * 0.25, 0))
    EARS.append((sd, piv))
for sd in (-1, 1):
    sphere(f'cheek{sd}', (0.47 * sd, -0.72, 1.7), (0.13, 0.05, 0.09), M['cheek'], HEAD, 32)
EYES = []
for sd in (-1, 1):
    eg = empty(f'eye{sd}', (0.29 * sd, -0.80, 2.0), HEAD); eg.rotation_euler = (0, 0, -sd * 0.32)
    sphere(f'eyeW{sd}', (0.29 * sd, -0.80, 2.0), (0.16, 0.07, 0.2), M['white'], eg, 40, rot=(0, 0, -sd * 0.32))
    iris = empty(f'irisP{sd}', (0.29 * sd, -0.80, 2.0), eg)
    sphere(f'iris{sd}', (0.29 * sd - sd * 0.01, -0.855, 1.99), (0.115, 0.035, 0.15), M['iris'], iris, 32, rot=(0, 0, -sd * 0.32))
    sphere(f'pupil{sd}', (0.29 * sd - sd * 0.015, -0.882, 1.99), (0.065, 0.02, 0.085), M['pupil'], iris, 24, rot=(0, 0, -sd * 0.32))
    sphere(f'spark{sd}', (0.29 * sd - sd * 0.05, -0.9, 2.05), (0.028, 0.01, 0.032), M['spark'], iris, 16)
    sphere(f'spark2{sd}', (0.29 * sd + sd * 0.02, -0.9, 1.94), (0.014, 0.01, 0.015), M['spark'], iris, 12)
    # upper lid (skin) that slides down for blinks / happy eyes, and the lash line
    lids = []
    for cut in (0.1, -1.1):
        lid = sphere(f'lid{sd}{cut}', (0.29 * sd, -0.80, 2.0), (0.175, 0.085, 0.215), M['skin'], eg, 40, rot=(0, 0, -sd * 0.32))
        bm = bmesh.new(); bm.from_mesh(lid.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < cut], context='VERTS'); bm.to_mesh(lid.data)
        lid.hide_render = True; lids.append(lid)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.13, minor_radius=0.02, location=(0.29 * sd, -0.9, 1.96), rotation=(math.pi / 2, 0, -sd * 0.32))
    arc = bpy.context.object; arc.data.materials.append(M['dark'])
    bm = bmesh.new(); bm.from_mesh(arc.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y < 0.0], context='VERTS'); bm.to_mesh(arc.data)
    arc.hide_render = True; setp(arc, eg)
    lash = sphere(f'lash{sd}', (0.29 * sd, -0.81, 2.0), (0.18, 0.09, 0.22), M['dark'], eg, 40, rot=(0, 0, -sd * 0.32))
    bm = bmesh.new(); bm.from_mesh(lash.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < 0.55 or v.co.y > -0.2], context='VERTS'); bm.to_mesh(lash.data)
    lash.modifiers.new('sol', 'SOLIDIFY').thickness = 0.04
    for k in range(3):   # outer lashes
        bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.018, depth=0.1, location=(0.29 * sd + sd * (0.13 + k * 0.03), -0.83, 2.13 - k * 0.05), rotation=(0, sd * (0.9 + k * 0.35), 0))
        lo = bpy.context.object; lo.data.materials.append(M['dark']); setp(lo, eg)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.12, minor_radius=0.018, location=(0.29 * sd, -0.86, 2.2), rotation=(math.pi / 2, 0, 0))
    br = bpy.context.object; br.name = f'brow{sd}'; br.data.materials.append(M['dark']); REST[br.name] = Vector(br.location)
    bm = bmesh.new(); bm.from_mesh(br.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y < 0.02], context='VERTS'); bm.to_mesh(br.data); setp(br, HEAD)
    EYES.append((sd, eg, iris, lids, br, arc, lash))
MOUTHO = sphere('mouth', (0.2, -0.76, 1.52), (0.15, 0.05, 0.03), M['mouth'], HEAD, 32)
TONGUE = sphere('tongue', (0.2, -0.77, 1.49), (0.09, 0.04, 0.02), M['tongue'], HEAD, 24)
# trunk: bezier with tapered radius
bpy.ops.curve.primitive_bezier_curve_add(location=(0, 0, 0)); TRUNK = bpy.context.object; TRUNK.name = 'trunk'
TRUNK.data.splines[0].bezier_points.add(2); TRUNK.data.bevel_depth = 0.15; TRUNK.data.bevel_resolution = 8; TRUNK.data.resolution_u = 24
TRUNK.data.use_fill_caps = True; TRUNK.data.materials.append(M['skin'])
for i, p in enumerate(TRUNK.data.splines[0].bezier_points): p.radius = [1.15, 0.9, 0.72, 0.6][i]; p.handle_left_type = p.handle_right_type = 'AUTO'
setp(TRUNK, HEAD)
TIP = sphere('tip', (0, -1.0, 1.0), (0.09, 0.09, 0.09), M['skinD'], HEAD, 24)
# cap
CAPG = empty('cap', (0, -0.12, 2.38), HEAD); CAPG.rotation_euler = (0.18, 0.06, 0.05)
crown = sphere('crown', (0, -0.12, 2.38), (0.74, 0.7, 0.6), M['cap'], CAPG, 64)
bm = bmesh.new(); bm.from_mesh(crown.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.02], context='VERTS'); bm.to_mesh(crown.data)
crown.modifiers.new('sol', 'SOLIDIFY').thickness = 0.03
sphere('button', (0, -0.12, 2.98), (0.07, 0.07, 0.04), M['blueD'], CAPG, 24)
cst = star_mesh('capStar', 0.17, 0.03, M['blue']); cst.location = (0, -0.82, 2.62); cst.rotation_euler = (-0.55, 0, 0); setp(cst, CAPG)
bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.62, depth=0.035, location=(0.12, -0.72, 2.4)); brim = bpy.context.object; brim.name = 'brim'
brim.scale = (1.0, 0.72, 1); brim.rotation_euler = (-0.12, 0, 0.15); brim.data.materials.append(M['blue'])
bm = bmesh.new(); bm.from_mesh(brim.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y > 0.05], context='VERTS'); bm.to_mesh(brim.data)
brim.modifiers.new('bev', 'BEVEL').width = 0.015; setp(brim, CAPG)

# ------------------------------------------------------------------ set: meadow, apple tree, hills, flowers, apple
bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 10, 0)); gp = bpy.context.object; gp.data.materials.append(M['ground'])
bpy.ops.mesh.primitive_plane_add(size=1, location=(2.5, 1.5, 0.005)); pa = bpy.context.object; pa.scale = (12, 1.3, 1); pa.rotation_euler = (0, 0, 0.35); pa.data.materials.append(M['path'])
for i, (x, y, r, col) in enumerate([(-14, 30, 9, '#7fb88a'), (4, 34, 12, '#8cc29b'), (20, 30, 10, '#79b07f'), (-4, 24, 6, '#6fae80'), (12, 22, 5, '#6fae80')]):
    sphere(f'hill{i}', (x, y, -r * 0.55), (r * 1.6, r, r), mat(f'hillm{i}', srgb(col), 0.9, sheen=0.4), seg=32)
TREE_C = Vector((-2.6, 2.4, 0))
bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.32, depth=3.4, location=(TREE_C.x, TREE_C.y, 1.7)); bpy.context.object.data.materials.append(M['bark'])
import random; R = random.Random(7)
for i in range(22):
    a = R.uniform(0, 6.28); d = R.uniform(0, 1.6); c = (TREE_C.x + math.cos(a) * d * 1.3, TREE_C.y + math.sin(a) * d * 0.8, 3.7 + R.uniform(-0.6, 0.8)); r = R.uniform(0.7, 1.1)
    sphere(f'canopy{i}', c, (r, r, r * 0.85), M['canopy'], seg=24)
for i in range(16):
    a = R.uniform(-0.6, 3.6); d = R.uniform(1.0, 2.0); c = (TREE_C.x + math.cos(a) * d * 1.3, TREE_C.y - 0.6 + math.sin(a) * d * 0.3 - 0.9, 3.0 + R.uniform(-0.5, 1.2))
    sphere(f'tapple{i}', c, (0.16, 0.16, 0.15), M['apple'], seg=20)
for i in range(4):
    x = [3.5, 5.0, -5.5, 6.5][i]; y = [6, 9, 8, 4][i]
    for k in range(8): r = R.uniform(0.6, 0.9); sphere(f'bush{i}{k}', (x + R.uniform(-1, 1), y + R.uniform(-0.5, 0.5), r * 0.6), (r, r, r * 0.8), M['canopy'], seg=20)
FC = [mat(f'f{i}', srgb(h), 0.5, sss=0.2) for i, h in enumerate(['#ff7aa8', '#ffd23f', '#b68cff', '#ffffff', '#ff9f4a', '#6fc3ff'])]
for i in range(140):
    x, y = R.uniform(-7, 7), R.uniform(-2.5, 9)
    if abs(x) < 1.3 and y < 1.2: continue
    s = R.uniform(0.05, 0.08)
    for p in range(5):
        a = p / 5 * 6.28; sphere(f'pet{i}_{p}', (x + math.cos(a) * s, y + math.sin(a) * s * 0.4, 0.08 + math.sin(a) * s * 0.6), (s * 0.8, s * 0.3, s * 0.8), FC[i % 6], seg=12)
    sphere(f'fc{i}', (x, y - 0.02, 0.08), (s * 0.5, s * 0.3, s * 0.5), M['yellow'], seg=12)
APPLE = empty('apple', (0.55, -1.05, 0.17))
sphere('appleBody', (0.55, -1.05, 0.17), (0.17, 0.17, 0.155), M['apple'], APPLE, 40)
bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.015, depth=0.1, location=(0.56, -1.05, 0.35), rotation=(0, 0.25, 0)); setp(bpy.context.object, APPLE); bpy.context.object.data.materials.append(M['stem'])
sphere('appleLeaf', (0.62, -1.05, 0.37), (0.07, 0.015, 0.035), M['leaf'], APPLE, 16, rot=(0, -0.5, 0))
APPLE_REST = Vector((0.55, -1.05, 0.17))

# ------------------------------------------------------------------ lights, world, camera
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; wn = w.node_tree.nodes
sky = wn.new('ShaderNodeTexSky'); sky.sun_elevation = 0.6; sky.sun_rotation = 2.4
w.node_tree.links.new(sky.outputs[0], wn['Background'].inputs[0]); wn['Background'].inputs[1].default_value = 0.3
bpy.ops.object.light_add(type='SUN', location=(0, 0, 10), rotation=(0.9, 0.2, -0.7)); sun = bpy.context.object.data; sun.energy = 2.6; sun.angle = 0.25; sun.color = (1, 0.93, 0.82)
bpy.ops.object.light_add(type='AREA', location=(-3, -4, 3)); fill = bpy.context.object; fill.data.energy = 120; fill.data.size = 4; fill.data.color = (0.85, 0.92, 1)
fill.rotation_euler = (Vector((0, 0, 1.5)) - fill.location).to_track_quat('-Z', 'Y').to_euler()
bpy.ops.object.light_add(type='AREA', location=(2.5, 3, 3.5)); rim = bpy.context.object; rim.data.energy = 220; rim.data.size = 2; rim.data.color = (1, 0.9, 0.7)
rim.rotation_euler = (Vector((0, 0, 1.8)) - rim.location).to_track_quat('-Z', 'Y').to_euler()
bpy.ops.object.camera_add(); CAM = bpy.context.object; S.camera = CAM; CAM.data.lens = 45
CAM.data.dof.use_dof = True; CAM.data.dof.aperture_fstop = 2.2
S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = SPP; S.cycles.use_denoising = True
S.cycles.max_bounces = 4; S.cycles.diffuse_bounces = 2; S.cycles.glossy_bounces = 2; S.cycles.transmission_bounces = 2; S.cycles.transparent_max_bounces = 4
S.render.use_persistent_data = True
S.render.resolution_x, S.render.resolution_y = RX, RY; S.render.image_settings.file_format = 'JPEG'; S.render.image_settings.quality = 92
S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Punchy'; S.view_settings.exposure = float(os.environ.get('EXPO', '-1.6'))

# ------------------------------------------------------------------ performance (episode seconds; lines from timeline.json)
BLINKS = [29.2, 31.0, 34.1, 37.2, 40.0]
LOOK, WHAT, APL, RED, LETTERS, REDW = 28.9, 29.7, 33.2, 34.7, (36.9, 37.7, 38.5), 39.3
GRAB = 31.95
def trunk_points(t, P):
    base = [Vector((0, -0.86, 1.72)), Vector((0, -1.02, 1.42)), Vector((0.02, -1.06, 1.14)), Vector((0.04, -1.0, 0.98))]
    sway = 0.03 * math.sin(t * 1.7)
    rest = [base[0], base[1] + Vector((sway, 0, 0)), base[2] + Vector((sway * 2, -0.02 * math.sin(t * 2.3), 0)), base[3] + Vector((sway * 3, -0.05, 0.04))]
    reach = [base[0], Vector((0.12, -1.12, 1.3)), Vector((0.4, -1.18, 0.7)), APPLE_REST + Vector((-0.02, 0.02, 0.17))]
    hold = [base[0], Vector((0.08, -1.12, 1.4)), Vector((0.42, -1.16, 1.36)), Vector((0.58, -1.08, 1.62))]
    talk = [base[0], Vector((0.08, -1.12, 1.4)), Vector((0.42, -1.16, 1.36 + 0.03 * math.sin(t * 5))), Vector((0.6, -1.08, 1.66 + 0.05 * math.sin(t * 5)))]
    pts = [rest[i].lerp(reach[i], P['reach']) for i in range(4)]
    pts = [pts[i].lerp(hold[i], P['hold']) for i in range(4)]
    return [pts[i].lerp(talk[i], P['wiggle']) for i in range(4)]

def pose(t):
    P = dict(z=0.0, sq=1.0 + 0.012 * math.sin(t * 2.4), lean=0.0, yaw=0.0, pitch=0.0, roll=0.0, lookx=0.0, looky=0.0, blink=0.0, happy=0.0, wide=0.0,
             ear=0.06 * math.sin(t * 1.8), reach=0.0, hold=0.0, wiggle=0.0, brow=0.0)
    see = seg(t, LOOK - 0.3, LOOK) * (1 - seg(t, GRAB + 0.2, GRAB + 0.9))
    P['pitch'] += 0.28 * see; P['looky'] -= 0.9 * see; P['lookx'] += 0.35 * see; P['wide'] = max(P['wide'], bell(t, LOOK - 0.1, WHAT + 1.2))
    P['z'] += 0.1 * hop(t, LOOK - 0.05, 0.3); P['ear'] += 0.25 * bell(t, LOOK - 0.1, LOOK + 0.8); P['brow'] = bell(t, LOOK - 0.1, WHAT + 1.4)
    P['roll'] += 0.13 * bell(t, WHAT - 0.1, WHAT + 1.3)
    P['reach'] = seg(t, 30.9, 31.9) * (1 - seg(t, GRAB + 0.05, 32.9)); P['hold'] = seg(t, GRAB + 0.05, 32.9)
    dip = bell(t, 30.8, 32.6, 0.4); P['pitch'] += 0.12 * dip; P['sq'] -= 0.05 * dip
    P['happy'] = 1.0 if bell(t, 32.8, 33.3) > 0.5 else 0.0
    P['wiggle'] = bell(t, APL, 36.2, 0.1)
    P['lookx'] += 0.25 * seg(t, 32.9, 33.3)
    P['z'] += 0.2 * hop(t, RED + 0.9, 0.35); P['wide'] = max(P['wide'], 0.6 * bell(t, RED + 0.8, RED + 1.6))
    for tl in LETTERS: b = hop(t, tl, 0.3); P['z'] += 0.06 * b; P['ear'] += 0.18 * b; P['pitch'] -= 0.05 * b
    r = clamp((t - REDW + 0.05) / 0.55); P['z'] += 0.35 * math.sin(r * math.pi); P['sq'] += 0.08 * math.sin(r * math.pi)
    if 0.05 < r < 0.95: P['happy'] = 1.0
    if REDW + 0.55 < t < REDW + 0.7: P['sq'] -= 0.08
    P['happy'] = max(P['happy'], 1.0 if t > REDW + 0.6 else 0.0)
    if P['happy'] < 0.5 and P['wide'] < 0.45:
        for b in BLINKS: P['blink'] = max(P['blink'], bell(t, b, b + 0.2, 0.5))
    P['mouth'] = mouth_at(t)
    return P

CAMK = [(28.4, (0.8, -8.2, 1.9), (0.15, 0, 1.45)), (30.6, (0.7, -7.2, 1.6), (0.25, -0.4, 1.25)), (32.8, (0.4, -6.4, 1.9), (0.15, -0.3, 1.7)),
        (36.2, (0.25, -5.9, 1.95), (0.1, -0.3, 1.75)), (40.2, (0.4, -7.0, 1.9), (0.1, 0, 1.6))]
def cam_at(t):
    for i in range(len(CAMK) - 1):
        if t < CAMK[i + 1][0]:
            k = sm((t - CAMK[i][0]) / (CAMK[i + 1][0] - CAMK[i][0])); return vlerp(CAMK[i][1], CAMK[i + 1][1], k), vlerp(CAMK[i][2], CAMK[i + 1][2], k)
    return Vector(CAMK[-1][1]), Vector(CAMK[-1][2])

def apply(t):
    P = pose(t)
    ROOT.location = (0, 0, P['z']); BODY.scale = (1 / math.sqrt(P['sq']), 1 / math.sqrt(P['sq']), P['sq'])
    HEAD.rotation_euler = Euler((-P['pitch'] + 0.03 * math.sin(t * 1.3), P['roll'] + 0.03 * math.sin(t * 0.9), P['lookx'] * 0.25 + P['yaw']))
    m = P['mouth']; HEAD.location = REST['head'] + Vector((0, 0, -0.02 * m))
    for sd, piv in EARS: piv.rotation_euler = (0, 0, sd * (0.05 + P['ear'] + 0.08 * m * math.sin(t * 9)))
    for sd, eg, iris, lids, br, arc, lash in EYES:
        ws = 1 + 0.12 * P['wide']; eg.scale = (ws, ws, ws)
        iris.location = REST[iris.name] + Vector((P['lookx'] * 0.035, 0, P['looky'] * 0.045))
        happy = P['happy'] > 0.5; b = P['blink']
        lids[0].hide_render = not (0.25 < b <= 0.65) or happy
        lids[1].hide_render = not (b > 0.65 or happy)
        arc.hide_render = not happy; lash.hide_render = happy or b > 0.65
        br.location = REST[br.name] + Vector((0, 0, 0.05 * P['brow']))
    o = clamp(m) ; MOUTHO.scale = (0.16 - 0.03 * o, 0.05, 0.03 + 0.12 * o); TONGUE.scale = (0.09, 0.04, 0.015 + 0.05 * o)
    pts = trunk_points(t, P); sp = TRUNK.data.splines[0].bezier_points
    for i, p in enumerate(pts): sp[i].co = p
    TIP.location = pts[3]
    if t >= GRAB:
        tipw = TRUNK.matrix_world @ (pts[3] + (pts[3] - pts[2]).normalized() * 0.16)
        APPLE.location = tipw
    else: APPLE.location = APPLE_REST
    cl, ct = cam_at(t); CAM.location = cl + Vector((0.03 * math.sin(t * 0.6), 0, 0.02 * math.sin(t * 0.47)))
    CAM.rotation_euler = (ct - CAM.location).to_track_quat('-Z', 'Y').to_euler(); CAM.data.dof.focus_distance = (Vector((0, -0.6, 1.3)) - CAM.location).length

# apple object children are placed in world coords at rest, so APPLE.location is an offset from the rest spot
n = int(round((T1 - T0) * FPS))
frames = ONLY or list(range(n))
for f in frames:
    t = T0 + f / FPS
    apply(t); bpy.context.view_layer.update()
    S.render.filepath = os.path.join(OUT, f'{f:05d}.jpg'); bpy.ops.render.render(write_still=True)
    print('frame', f, flush=True)
