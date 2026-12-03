"""KiddieTour Ep.2 - 3D pilot (Scene 3, Red Garden) built and rendered with Blender (bpy).

Usage:
  python3 build3d.py still <t> [<t> ...]   render single frames (episode time, seconds)
  python3 build3d.py render                render every frame of the scene to frames3d/
Body motion (walk-ins, jumps, squash/stretch, leaning) reuses the 2D episode's
animation model so timing matches the original edit exactly; 3D adds head turns,
blinking, talking mouths, Elly's trunk, ears and tails.
"""
import math, os, sys, json
import bpy, bmesh
from mathutils import Vector, Quaternion, Euler
from bpy_extras.object_utils import world_to_camera_view

HERE = os.path.dirname(os.path.abspath(__file__))
EP2 = os.path.join(HERE, '..', 'ep02')
sys.path.insert(0, EP2)
os.chdir(EP2)
import render as R2  # noqa: E402

FPS = 24
SCENE_ID = 'red'
RES = (int(os.environ.get('KT_W', 1280)), int(os.environ.get('KT_H', 720)))
SAMPLES = int(os.environ.get('KT_SAMPLES', 16))
OUT = os.path.join(HERE, 'build', 'frames3d')
UNIT = 200.0  # 2D pixels per 3D unit


def srgb(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92 for v in c) + (1.0,)


# ---------------------------------------------------------------- materials
_M = {}


def mat(name, col, rough=0.45, coat=0.15, sss=0.0, emit=0.0, spec=0.5):
    if name in _M:
        return _M[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = srgb(col)
    p.inputs['Roughness'].default_value = rough
    for k, v in (('Coat Weight', coat), ('Subsurface Weight', sss), ('Specular IOR Level', spec)):
        if k in p.inputs:
            p.inputs[k].default_value = v
    if sss and 'Subsurface Radius' in p.inputs:
        p.inputs['Subsurface Radius'].default_value = (0.5, 0.25, 0.15)
    if emit:
        p.inputs['Emission Color'].default_value = srgb(col); p.inputs['Emission Strength'].default_value = emit
    _M[name] = m
    return m


def stripe_mat(name, c1, c2, scale=9.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    p = nt.nodes['Principled BSDF']; p.inputs['Roughness'].default_value = 0.4
    tc = nt.nodes.new('ShaderNodeTexCoord'); wv = nt.nodes.new('ShaderNodeTexWave')
    wv.wave_type = 'BANDS'; wv.bands_direction = 'Z'; wv.inputs['Scale'].default_value = scale
    wv.inputs['Distortion'].default_value = 0.0
    cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.interpolation = 'CONSTANT'
    cr.color_ramp.elements[0].color = srgb(c1); cr.color_ramp.elements[1].position = 0.5; cr.color_ramp.elements[1].color = srgb(c2)
    nt.links.new(tc.outputs['Object'], wv.inputs['Vector']); nt.links.new(wv.outputs['Fac'], cr.inputs['Fac'])
    nt.links.new(cr.outputs['Color'], p.inputs['Base Color'])
    return m


# ---------------------------------------------------------------- meshes / objects
_MESH = {}


def base_mesh(kind):
    if kind in _MESH:
        return _MESH[kind]
    me = bpy.data.meshes.new(kind); bm = bmesh.new()
    if kind == 'sph':
        bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=24, radius=1.0)
    elif kind == 'cyl':
        bmesh.ops.create_cone(bm, cap_ends=True, segments=40, radius1=1, radius2=1, depth=2)
    elif kind == 'cone':
        bmesh.ops.create_cone(bm, cap_ends=True, segments=40, radius1=1, radius2=0.12, depth=2)
    elif kind == 'skirt':
        bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=1, radius2=0.62, depth=2)
    elif kind == 'torus':
        R, r, nu, nv = 1.0, 0.25, 48, 16
        verts = [[bm.verts.new(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b)))
                  for b in [j * 2 * math.pi / nv for j in range(nv)]] for a in [i * 2 * math.pi / nu for i in range(nu)]]
        for i in range(nu):
            for j in range(nv):
                bm.faces.new((verts[i][j], verts[(i + 1) % nu][j], verts[(i + 1) % nu][(j + 1) % nv], verts[i][(j + 1) % nv]))
    elif kind == 'rbox':
        bmesh.ops.create_cube(bm, size=2.0)
        bmesh.ops.bevel(bm, geom=bm.verts[:] + bm.edges[:], offset=0.35, segments=5, affect='EDGES')
    bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(mat('_default', '#ffffff'))
    _MESH[kind] = me
    return me


COLL = None


def obj(name, kind, loc, scale, m, parent=None, rot=(0, 0, 0)):
    o = bpy.data.objects.new(name, base_mesh(kind))
    COLL.objects.link(o)
    o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = m
    o.parent = parent; o.location = loc
    o.scale = scale if hasattr(scale, '__len__') else (scale, scale, scale)
    o.rotation_euler = rot
    return o


def pivot(name, loc, parent=None):
    e = bpy.data.objects.new(name, None); COLL.objects.link(e)
    e.parent = parent; e.location = loc; e.empty_display_size = 0.1
    return e


def spot_on(name, center, radii, direction, size, m, parent, flat=0.25):
    d = Vector(direction).normalized()
    p = Vector(center) + Vector((radii[0] * d.x, radii[1] * d.y, radii[2] * d.z))
    n = Vector((d.x / radii[0], d.y / radii[1], d.z / radii[2])).normalized()
    o = obj(name, 'sph', p, (size, size, size * flat), m, parent)
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(n)
    return o


def eyes(prefix, parent, xs, y, z, r, iris='#5a3418', look=0.0):
    """Big cartoon eyes. Returns the pivots so blinks can squash them."""
    piv = []
    for i, x in enumerate(xs):
        e = pivot(f'{prefix}_eye{i}', (x, y, z), parent)
        obj(f'{prefix}_ew{i}', 'sph', (0, 0, 0), (r, r * 0.55, r * 1.15), mat('eyewhite', '#ffffff', 0.25, 0.4), e)
        obj(f'{prefix}_ei{i}', 'sph', (look * r, -r * 0.42, -r * 0.05), (r * 0.72, r * 0.25, r * 0.86), mat(prefix + 'iris', iris, 0.2, 0.6), e)
        obj(f'{prefix}_ep{i}', 'sph', (look * r, -r * 0.58, -r * 0.05), (r * 0.42, r * 0.14, r * 0.5), mat('pupil', '#120804', 0.15, 0.8), e)
        obj(f'{prefix}_eh{i}', 'sph', (-r * 0.25, -r * 0.7, r * 0.35), (r * 0.2, r * 0.08, r * 0.2), mat('glint', '#ffffff', 0.1, 0, emit=2.5), e)
        obj(f'{prefix}_eh2{i}', 'sph', (r * 0.3, -r * 0.68, -r * 0.3), (r * 0.09, r * 0.05, r * 0.09), mat('glint', '#ffffff'), e)
        piv.append(e)
    return piv


# ---------------------------------------------------------------- characters
class Char:
    def __init__(self, name):
        self.name = name; self.root = pivot(name, (0, 0, 0)); self.parts = {}


def build_elly():
    c = Char('elly'); r = c.root
    G, GD, P = mat('elly_skin', '#9aa5b6', 0.55, 0.05, sss=0.05), mat('elly_dark', '#8792a4', 0.6, 0.05), mat('pink', '#f59bb0', 0.5, 0.05)
    obj('e_body', 'sph', (0, 0.08, 0.6), (0.46, 0.42, 0.42), G, r)
    for i, (x, y) in enumerate([(-0.21, -0.16), (0.21, -0.16), (-0.24, 0.3), (0.24, 0.3)]):
        obj(f'e_leg{i}', 'sph', (x, y, 0.24), (0.15, 0.15, 0.26), G if y < 0 else GD, r)
        if y < 0:
            for k in (-1, 0, 1):
                obj(f'e_nail{i}{k}', 'sph', (x + k * 0.065, y - 0.135, 0.05), (0.035, 0.025, 0.03), mat('nail', '#f4f1ea', 0.35), r)
    tail = pivot('e_tailp', (0, 0.5, 0.65), r); c.parts['tail'] = tail
    obj('e_tail', 'sph', (0, 0.08, -0.08), (0.03, 0.12, 0.03), G, tail, rot=(0.7, 0, 0))
    head = pivot('e_head', (0, -0.18, 0.92), r); c.parts['head'] = head
    obj('e_skull', 'sph', (0, 0, 0.25), (0.42, 0.38, 0.38), G, head)
    for s in (-1, 1):
        ep = pivot(f'e_earp{s}', (s * 0.3, 0.06, 0.28), head); c.parts[f'ear{s}'] = ep
        obj(f'e_ear{s}', 'sph', (s * 0.26, 0, 0), (0.3, 0.05, 0.31), G, ep)
        obj(f'e_eari{s}', 'sph', (s * 0.27, -0.03, -0.01), (0.22, 0.035, 0.23), P, ep)
        obj(f'e_cheek{s}', 'sph', (s * 0.25, -0.27, 0.14), (0.1, 0.05, 0.075), mat('blush', '#f28aa0', 0.6), head)
    c.parts['eyes'] = eyes('e', head, (-0.14, 0.14), -0.31, 0.3, 0.085, '#3a160c')
    for s in (-1, 1):
        obj(f'e_brow{s}', 'sph', (s * 0.14, -0.34, 0.44), (0.06, 0.02, 0.014), mat('browdk', '#4a4f5c'), head, rot=(0, s * 0.2, 0))
    mo = obj('e_mouth', 'sph', (0, -0.3, 0.05), (0.06, 0.03, 0.02), mat('mouth', '#7a2230', 0.4), head); c.parts['mouth'] = mo
    obj('e_lip', 'sph', (0, -0.312, 0.072), (0.075, 0.03, 0.022), G, head)
    # trunk: chain of pivots so it can swing and curl
    seg = []; parent = pivot('e_tr0', (0, -0.34, 0.2), head)
    for i in range(6):
        rr = 0.105 - i * 0.008
        obj(f'e_trs{i}', 'sph', (0, 0, -0.06), (rr, rr, 0.1), G, parent)
        seg.append(parent)
        parent = pivot(f'e_tr{i + 1}', (0, 0, -0.11), parent)
    obj('e_trtip', 'sph', (0, 0, -0.01), (0.07, 0.07, 0.05), GD, parent)
    c.parts['trunk'] = seg
    # cap: blue brim + striped cone with a floppy tip
    capp = pivot('e_cap', (0, 0.02, 0.56), head); capp.rotation_euler = (0.12, -0.08, 0)
    obj('e_brim', 'torus', (0, 0, 0), (0.36, 0.36, 0.5), mat('capblue', '#3ab8e8', 0.35, 0.3), capp)
    obj('e_capband', 'cyl', (0, 0, 0.06), (0.34, 0.34, 0.1), mat('capblue2', '#4cc6f0', 0.35, 0.3), capp)
    for k in range(6):
        r0 = 0.33 * (1 - k / 6.6); zc = 0.12 + k * 0.085
        obj(f'e_cone{k}', 'cyl', (0, 0, zc), (r0 - 0.012, r0 - 0.012, 0.045), mat('capy' if k % 2 == 0 else 'capo', '#ffd23a' if k % 2 == 0 else '#ff8a2a', 0.4, 0.3), capp)
    tip = pivot('e_tipp', (0, 0, 0.6), capp); tip.rotation_euler = (0, -1.0, 0); c.parts['tip'] = tip
    obj('e_tip', 'sph', (0, 0, 0.1), (0.06, 0.06, 0.16), stripe_mat('capstripe2', '#ffd23a', '#ff8a2a', 14), tip)
    obj('e_tipball', 'sph', (0, 0, 0.26), (0.065, 0.065, 0.065), mat('capyel', '#ffd23a', 0.4, 0.3), tip)
    c.height = 1.65
    return c


def human(name, skin, hair, top, outfit):
    c = Char(name); r = c.root
    S = mat(name + 'skin', skin, 0.5, 0.05, sss=0.12); Hm = mat(name + 'hair', hair, 0.6, 0.1)
    head = pivot(name + '_head', (0, 0, 1.42), r); c.parts['head'] = head
    obj(name + '_skull', 'sph', (0, 0, 0.4), (0.43, 0.39, 0.42), S, head)
    obj(name + '_neck', 'cyl', (0, 0, 0.0), (0.09, 0.09, 0.08), S, head)
    for s in (-1, 1):
        obj(f'{name}_ear{s}', 'sph', (s * 0.42, 0.02, 0.37), (0.06, 0.05, 0.09), S, head)
        obj(f'{name}_cheek{s}', 'sph', (s * 0.24, -0.31, 0.28), (0.085, 0.04, 0.06), mat('blushh', '#f49a9a', 0.6), head)
        obj(f'{name}_brow{s}', 'sph', (s * 0.15, -0.35, 0.6), (0.075, 0.02, 0.018), mat(name + 'brow', hair, 0.6), head, rot=(0, s * 0.2, 0))
    c.parts['eyes'] = eyes(name, head, (-0.15, 0.15), -0.33, 0.44, 0.1, '#4a2410')
    obj(name + '_nose', 'sph', (0, -0.41, 0.34), (0.04, 0.03, 0.03), S, head)
    mo = obj(name + '_mouth', 'sph', (0, -0.36, 0.22), (0.09, 0.04, 0.03), mat('mouthh', '#8a2a2a', 0.4), head); c.parts['mouth'] = mo
    obj(name + '_lip', 'sph', (0, -0.372, 0.245), (0.105, 0.035, 0.03), S, head)
    obj(name + '_teeth', 'sph', (0, -0.385, 0.222), (0.065, 0.02, 0.012), mat('teeth', '#ffffff', 0.3), head)
    obj(name + '_tongue', 'sph', (0, -0.37, 0.19), (0.05, 0.02, 0.015), mat('tongue', '#e0606e', 0.4), head)
    # hair: fluffy cluster over the top and back of the head
    import random
    rnd = random.Random(len(name))
    for i in range(46):
        th = rnd.uniform(0, 2 * math.pi); ph = rnd.uniform(0.0, 1.3)
        if math.sin(th) < -0.55 and ph > 0.55:  # keep the face clear
            continue
        d = Vector((math.sin(ph) * math.cos(th), math.sin(ph) * math.sin(th), math.cos(ph)))
        p = Vector((0, 0, 0.42)) + Vector((0.42 * d.x, 0.39 * d.y, 0.43 * d.z))
        s = rnd.uniform(0.16, 0.23)
        obj(f'{name}_hair{i}', 'sph', p, (s, s, s * 0.8), Hm, head)
    # fringe
    for i, x in enumerate((-0.27, -0.13, 0.0, 0.13, 0.27)):
        obj(f'{name}_fr{i}', 'sph', (x, -0.3, 0.67 - 0.04 * abs(x) / 0.27), (0.13, 0.1, 0.1), Hm, head, rot=(0.5, x, 0))
    if outfit == 'rio':
        Rd = mat('hoodie', '#e5222b', 0.75, 0.0); J = mat('jeans', '#2f5fc8', 0.8)
        obj('rio_torso', 'sph', (0, 0, 1.05), (0.33, 0.25, 0.37), Rd, r)
        obj('rio_tee', 'sph', (0, -0.16, 1.07), (0.16, 0.12, 0.3), mat('tee', '#ffffff', 0.7), r)
        obj('rio_hood', 'torus', (0, 0.05, 1.36), (0.26, 0.24, 0.5), Rd, r)
        for s in (-1, 1):
            obj(f'rio_string{s}', 'cyl', (s * 0.07, -0.22, 1.2), (0.012, 0.012, 0.09), mat('tee', '#ffffff'), r)
            obj(f'rio_arm{s}', 'sph', (s * 0.37, 0, 1.03), (0.1, 0.1, 0.28), Rd, r, rot=(0, s * 0.25, 0))
            obj(f'rio_hand{s}', 'sph', (s * 0.3, -0.1, 0.76), (0.07, 0.06, 0.06), S, r)
            obj(f'rio_leg{s}', 'sph', (s * 0.14, 0, 0.45), (0.13, 0.13, 0.37), J, r)
            obj(f'rio_cuff{s}', 'cyl', (s * 0.14, 0, 0.16), (0.14, 0.14, 0.04), mat('cuff', '#7ea6e8', 0.8), r)
            obj(f'rio_shoe{s}', 'sph', (s * 0.15, -0.06, 0.08), (0.13, 0.21, 0.09), mat('shoered', '#e5222b', 0.4, 0.3), r)
            obj(f'rio_sole{s}', 'sph', (s * 0.15, -0.06, 0.035), (0.14, 0.22, 0.04), mat('sole', '#ffffff', 0.5), r)
        obj('rio_pack', 'rbox', (0, 0.3, 1.08), (0.27, 0.13, 0.3), mat('pack', '#2a9df0', 0.4, 0.3), r)
        obj('rio_pocket', 'rbox', (0, 0.43, 0.98), (0.18, 0.05, 0.13), mat('packg', '#5ad24a', 0.4, 0.3), r)
        for s in (-1, 1):
            obj(f'rio_strap{s}', 'sph', (s * 0.2, -0.1, 1.2), (0.035, 0.2, 0.22), mat('pack', '#2a9df0'), r)
        c.height = 2.35
    else:
        Pk = mat('mia_top', '#ff9ccf', 0.7); Pu = mat('mia_dress', '#8a3ad8', 0.75)
        obj('mia_torso', 'sph', (0, 0, 1.08), (0.28, 0.22, 0.3), Pk, r)
        obj('mia_bib', 'rbox', (0, -0.12, 1.02), (0.19, 0.12, 0.17), Pu, r)
        obj('mia_skirt', 'skirt', (0, 0, 0.75), (0.48, 0.42, 0.18), Pu, r)
        for k in range(5):
            a = k * 2 * math.pi / 5
            obj(f'mia_fl{k}', 'sph', (0.05 * math.cos(a), -0.25, 1.03 + 0.05 * math.sin(a)), (0.04, 0.02, 0.04), mat('white', '#ffffff', 0.5), r)
        obj('mia_flc', 'sph', (0, -0.26, 1.03), (0.025, 0.02, 0.025), mat('flc', '#ffd23a', 0.4), r)
        for s in (-1, 1):
            obj(f'mia_strap{s}', 'sph', (s * 0.15, -0.12, 1.22), (0.04, 0.12, 0.14), Pu, r)
            obj(f'mia_btn{s}', 'sph', (s * 0.14, -0.23, 1.16), (0.03, 0.02, 0.03), mat('flc', '#ffd23a'), r)
            obj(f'mia_arm{s}', 'sph', (s * 0.33, 0, 1.0), (0.08, 0.08, 0.24), S, r, rot=(0, s * 0.55, 0))
            obj(f'mia_sleeve{s}', 'sph', (s * 0.3, 0, 1.18), (0.11, 0.11, 0.1), Pk, r)
            obj(f'mia_leg{s}', 'sph', (s * 0.13, 0, 0.42), (0.08, 0.08, 0.32), S, r)
            obj(f'mia_sock{s}', 'cyl', (s * 0.13, 0, 0.18), (0.085, 0.085, 0.08), mat('white', '#ffffff'), r)
            obj(f'mia_shoe{s}', 'sph', (s * 0.14, -0.06, 0.08), (0.12, 0.2, 0.09), mat('shoepink', '#ff3d9a', 0.4, 0.3), r)
            obj(f'mia_sole{s}', 'sph', (s * 0.14, -0.06, 0.035), (0.13, 0.21, 0.04), mat('sole', '#ffffff'), r)
        # long wavy hair down the back + curls at the sides
        obj('mia_back', 'sph', (0, 0.18, 0.15), (0.5, 0.28, 0.6), Hm, head)
        for s in (-1, 1):
            for k in range(4):
                obj(f'mia_curl{s}{k}', 'sph', (s * (0.42 + 0.03 * (k % 2)), 0.02, 0.32 - k * 0.17), (0.14, 0.14, 0.13), Hm, head)
            bow = pivot('mia_bowp', (0.22, -0.12, 0.84), head); bow.rotation_euler = (0.3, 0.3, 0)
        for s in (-1, 1):
            obj(f'mia_bow{s}', 'sph', (s * 0.12, 0, 0), (0.12, 0.05, 0.08), mat('bow', '#ff3d9a'), bow, rot=(0, s * 0.3, 0))
        obj('mia_bowc', 'sph', (0, -0.02, 0), (0.05, 0.05, 0.05), mat('bow', '#ff3d9a'), bow)
        c.height = 2.3
    return c


def build_leo():
    c = Char('leo'); r = c.root
    Gd, Cr, Mn = mat('leo_fur', '#d9962e', 0.75, 0.0, sss=0.05), mat('leo_cream', '#f3d7a3', 0.75), mat('leo_mane', '#8a3f16', 0.8)
    obj('l_body', 'sph', (0, 0.08, 0.5), (0.38, 0.36, 0.45), Gd, r)
    obj('l_belly', 'sph', (0, -0.18, 0.45), (0.24, 0.16, 0.34), Cr, r)
    for s in (-1, 1):
        obj(f'l_haunch{s}', 'sph', (s * 0.3, 0.1, 0.25), (0.2, 0.3, 0.22), Gd, r)
        obj(f'l_leg{s}', 'sph', (s * 0.16, -0.22, 0.28), (0.1, 0.1, 0.25), Gd, r)
        obj(f'l_paw{s}', 'sph', (s * 0.18, -0.34, 0.08), (0.14, 0.17, 0.09), Cr, r)
        for k in (-1, 0, 1):
            obj(f'l_toe{s}{k}', 'sph', (s * 0.18 + k * 0.06, -0.48, 0.07), (0.035, 0.03, 0.04), Cr, r)
    tail = pivot('l_tailp', (0.25, 0.4, 0.2), r); c.parts['tail'] = tail
    obj('l_tail', 'sph', (0.2, 0.1, 0.2), (0.04, 0.04, 0.3), Gd, tail, rot=(0, 0.9, 0))
    obj('l_tuft', 'sph', (0.42, 0.15, 0.4), (0.08, 0.08, 0.1), Mn, tail)
    head = pivot('l_head', (0, -0.05, 0.86), r); c.parts['head'] = head
    obj('l_skull', 'sph', (0, 0, 0.3), (0.44, 0.38, 0.38), Gd, head)
    obj('l_muzzle', 'sph', (0, -0.28, 0.18), (0.22, 0.13, 0.14), Cr, head)
    obj('l_chin', 'sph', (0, -0.22, 0.06), (0.16, 0.12, 0.08), Cr, head)
    obj('l_nose', 'sph', (0, -0.4, 0.27), (0.08, 0.05, 0.05), mat('leo_nose', '#5a2a1a', 0.3, 0.4), head)
    mo = obj('l_mouth', 'sph', (0, -0.36, 0.13), (0.09, 0.04, 0.025), mat('mouth', '#7a2230'), head); c.parts['mouth'] = mo
    obj('l_lip', 'sph', (0, -0.375, 0.152), (0.105, 0.035, 0.028), Cr, head)
    for s in (-1, 1):
        obj(f'l_ear{s}', 'sph', (s * 0.33, 0.05, 0.6), (0.13, 0.06, 0.13), Gd, head)
        obj(f'l_eari{s}', 'sph', (s * 0.33, 0.0, 0.59), (0.08, 0.04, 0.08), Cr, head)
        obj(f'l_brow{s}', 'sph', (s * 0.15, -0.33, 0.52), (0.08, 0.02, 0.02), Mn, head, rot=(0, s * 0.3, 0))
        for k in range(3):
            obj(f'l_whisk{s}{k}', 'cyl', (s * 0.3, -0.33, 0.2 - k * 0.04), (0.006, 0.006, 0.13), mat('whisk', '#fff4dd'), head, rot=(0, s * (1.4 + k * 0.12), 0))
    c.parts['eyes'] = eyes('l', head, (-0.15, 0.15), -0.3, 0.38, 0.1, '#7a3a10')
    # mane tuft standing up on top
    import random
    rnd = random.Random(7)
    for i in range(16):
        a = rnd.uniform(-0.6, 0.6); b = rnd.uniform(-0.4, 0.4)
        obj(f'l_mane{i}', 'sph', (a * 0.35, b * 0.3 + 0.05, 0.62 + 0.06 * (1 - abs(a))), (0.07, 0.07, 0.2), Mn, head, rot=(b * 0.8, a * 0.8, 0))
    c.height = 1.5
    return c


def build_gigi():
    c = Char('gigi'); r = c.root
    Y, Sp, Hf, Cr = mat('gigi_y', '#f6c93a', 0.6, 0.05, sss=0.04), mat('gigi_spot', '#b5651d', 0.6), mat('hoof', '#6b3a17', 0.4, 0.2), mat('gigi_cr', '#ffe7a6', 0.6)
    body_c, body_r = (0, 0.05, 0.98), (0.42, 0.48, 0.36)
    obj('g_body', 'sph', body_c, body_r, Y, r)
    for i, (x, y) in enumerate([(-0.22, -0.22), (0.22, -0.22), (-0.24, 0.32), (0.24, 0.32)]):
        obj(f'g_leg{i}', 'sph', (x, y, 0.42), (0.11, 0.11, 0.42), Y, r)
        obj(f'g_hoof{i}', 'sph', (x, y - 0.02, 0.06), (0.12, 0.13, 0.07), Hf, r)
    for i, d in enumerate([(1, -0.2, 0.3), (-1, -0.1, 0.4), (0.6, 0.5, 0.5), (-0.7, 0.6, 0.3), (0.2, -0.9, 0.2), (-0.4, -0.85, -0.1), (0.9, 0.3, -0.2), (0, 0.4, 1)]):
        spot_on(f'g_spot{i}', body_c, body_r, d, 0.11, Sp, r)
    tail = pivot('g_tailp', (0, 0.5, 1.0), r); c.parts['tail'] = tail
    obj('g_tail', 'cyl', (0, 0.06, -0.2), (0.02, 0.02, 0.2), Y, tail, rot=(0.3, 0, 0))
    obj('g_tuft', 'sph', (0, 0.12, -0.42), (0.05, 0.05, 0.08), Hf, tail)
    neck = pivot('g_neck', (0, -0.22, 1.12), r); c.parts['neck'] = neck
    neck_c, neck_r = (0, 0, 0.5), (0.15, 0.15, 0.58)
    obj('g_neckm', 'sph', neck_c, neck_r, Y, neck)
    for i, d in enumerate([(0.9, -0.4, 0.3), (-0.9, -0.3, -0.1), (0.5, -0.8, -0.5), (-0.4, -0.9, 0.5)]):
        spot_on(f'g_nspot{i}', neck_c, neck_r, d, 0.07, Sp, neck)
    head = pivot('g_head', (0, -0.04, 1.02), neck); c.parts['head'] = head
    obj('g_skull', 'sph', (0, 0, 0.12), (0.36, 0.33, 0.32), Y, head)
    obj('g_muzzle', 'sph', (0, -0.27, 0.0), (0.24, 0.14, 0.15), Cr, head)
    mo = obj('g_mouth', 'sph', (0, -0.38, -0.05), (0.07, 0.03, 0.02), mat('mouth', '#7a2230'), head); c.parts['mouth'] = mo
    obj('g_lip', 'sph', (0, -0.392, -0.03), (0.082, 0.03, 0.022), Cr, head)
    for s in (-1, 1):
        obj(f'g_nost{s}', 'sph', (s * 0.07, -0.4, 0.04), (0.025, 0.015, 0.018), Hf, head)
        obj(f'g_oss{s}', 'cyl', (s * 0.12, 0.05, 0.48), (0.035, 0.035, 0.12), Y, head)
        obj(f'g_ossb{s}', 'sph', (s * 0.12, 0.05, 0.62), (0.06, 0.06, 0.06), Hf, head)
        ep = pivot(f'g_earp{s}', (s * 0.32, 0.05, 0.25), head); c.parts[f'ear{s}'] = ep
        obj(f'g_ear{s}', 'sph', (s * 0.1, 0, 0), (0.14, 0.05, 0.065), Y, ep, rot=(0, -s * 0.3, 0))
        obj(f'g_eari{s}', 'sph', (s * 0.1, -0.03, 0), (0.1, 0.03, 0.04), mat('pink', '#f59bb0'), ep, rot=(0, -s * 0.3, 0))
        obj(f'g_cheek{s}', 'sph', (s * 0.24, -0.24, 0.02), (0.08, 0.04, 0.05), mat('blush', '#f28aa0'), head)
    obj('g_tuft2', 'sph', (0, -0.05, 0.42), (0.08, 0.06, 0.05), Sp, head)
    c.parts['eyes'] = eyes('g', head, (-0.13, 0.13), -0.27, 0.2, 0.085, '#4a2410')
    c.height = 2.6
    return c


# ---------------------------------------------------------------- props + set
def build_flower(name, petal='#e3262e', scale=1.0, loc=(0, 0, 0)):
    root = pivot(name, loc)
    root.scale = (scale, scale, scale)
    obj(name + '_stem', 'cyl', (0, 0, 0.35), (0.025, 0.025, 0.35), mat('stem', '#3a9a35', 0.6), root)
    obj(name + '_leaf', 'sph', (0.1, 0, 0.3), (0.12, 0.03, 0.05), mat('stem', '#3a9a35'), root, rot=(0, -0.5, 0))
    for k in range(6):
        a = k * math.pi / 3
        obj(f'{name}_p{k}', 'sph', (0.12 * math.cos(a), -0.02, 0.78 + 0.12 * math.sin(a)), (0.1, 0.04, 0.08), mat('petal' + petal, petal, 0.45, 0.2), root, rot=(0, -a, 0))
    obj(name + '_c', 'sph', (0, -0.05, 0.78), (0.07, 0.05, 0.07), mat('flc', '#ffd23a'), root)
    return root


def build_set():
    S = {}
    Gm = mat('grass', '#78c95a', 0.85, 0.0)
    obj('ground', 'sph', (0, 6, -40), (80, 60, 40), Gm)
    for i, (x, y, rx, h, col) in enumerate([(-14, 22, 12, 5, '#9fe07f'), (2, 26, 14, 6, '#8fd873'), (16, 22, 12, 5, '#9fe07f'),
                                             (-8, 14, 9, 2.6, '#79cc63'), (9, 15, 10, 2.8, '#6fc25a')]):
        obj(f'hill{i}', 'sph', (x, y, -0.5), (rx, rx * 0.5, h), mat('hill' + col, col, 0.85), None)
    # sky backdrop with soft pink gradient
    me = bpy.data.meshes.new('skyplane'); bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=1); bm.to_mesh(me); bm.free()
    sky = bpy.data.objects.new('sky', me); COLL.objects.link(sky)
    sky.location = (0, 45, 14); sky.rotation_euler = (math.pi / 2, 0, 0); sky.scale = (60, 26, 1)
    m = bpy.data.materials.new('skym'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission'); tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ'); cr = nt.nodes.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].position = 0.45; cr.color_ramp.elements[0].color = srgb('#fff0f2')
    cr.color_ramp.elements[1].position = 0.95; cr.color_ramp.elements[1].color = srgb('#ff8fa8')
    nt.links.new(tc.outputs['Generated'], sep.inputs[0]); nt.links.new(sep.outputs['Y'], cr.inputs['Fac'])
    nt.links.new(cr.outputs['Color'], em.inputs['Color']); em.inputs['Strength'].default_value = 1.0
    nt.links.new(em.outputs['Emission'], out.inputs['Surface']); me.materials.append(m)
    sky.visible_shadow = False
    # clouds
    for i, (x, z, s) in enumerate([(-8, 11, 1.6), (6, 12.5, 2.0), (15, 10, 1.3)]):
        cp = pivot(f'cloud{i}', (x, 38, z)); cp.scale = (s, s, s); S[f'cloud{i}'] = cp
        for k, (dx, dz, rr) in enumerate([(-1.2, 0, 0.9), (0, 0.4, 1.2), (1.2, 0, 0.95), (-0.5, -0.3, 0.8), (0.6, -0.3, 0.8)]):
            obj(f'cl{i}{k}', 'sph', (dx, 0, dz), (rr, rr * 0.8, rr * 0.8), mat('cloud', '#ffffff', 0.9, 0, emit=0.25), cp)
    # red flower field
    import random
    rnd = random.Random(3)
    for i in range(34):
        x = rnd.uniform(-13, 13); y = rnd.uniform(3, 11)
        build_flower(f'fl{i}', rnd.choice(['#e3262e', '#ff4a5a', '#d81e3a']), rnd.uniform(0.6, 1.0), (x, y, 0))
    # props (on the left, matching the 2D layout)
    ap = pivot('apple', (-3.95, -0.7, 0.0)); S['apple'] = ap
    A = mat('apple', '#d8121c', 0.3, 0.6)
    obj('ap0', 'sph', (0, 0, 0.36), (0.38, 0.38, 0.35), A, ap)
    obj('ap_dent', 'sph', (0, 0, 0.7), (0.1, 0.1, 0.04), mat('apdk', '#9a0c12', 0.4), ap)
    obj('ap_stem', 'cyl', (0.02, 0, 0.75), (0.025, 0.025, 0.09), mat('wood', '#6b3a12'), ap, rot=(0, 0.2, 0))
    obj('ap_leaf', 'sph', (0.15, 0, 0.78), (0.14, 0.03, 0.06), mat('stem', '#3a9a35'), ap, rot=(0, -0.5, 0))
    car = pivot('car', (-2.5, -1.2, 0.0)); S['car'] = car
    Cm = mat('carred', '#e01b24', 0.25, 0.8)
    obj('car_body', 'rbox', (0, 0, 0.36), (0.85, 0.4, 0.2), Cm, car)
    obj('car_cab', 'sph', (-0.05, 0, 0.6), (0.5, 0.36, 0.3), Cm, car)
    for s in (-1, 1):
        obj(f'car_win{s}', 'sph', (-0.05 + s * 0.22, -0.3, 0.68), (0.17, 0.08, 0.13), mat('glass', '#bfe8ff', 0.05, 0.9), car)
        for y in (-1, 1):
            obj(f'car_wh{s}{y}', 'cyl', (s * 0.52, y * 0.38, 0.2), (0.2, 0.2, 0.07), mat('tyre', '#26262e', 0.6), car, rot=(math.pi / 2, 0, 0))
            obj(f'car_hub{s}{y}', 'cyl', (s * 0.52, y * 0.45, 0.2), (0.09, 0.09, 0.02), mat('hub', '#d9d9e0', 0.2, 0.6), car, rot=(math.pi / 2, 0, 0))
    obj('car_light', 'sph', (0.86, -0.2, 0.42), (0.05, 0.08, 0.06), mat('lamp', '#fff3a0', 0.2, 0, emit=3), car)
    S['flower'] = build_flower('bigflower', '#e3262e', 1.9, (-1.4, 0.6, 0))
    bal = pivot('balloon', (1.5, 0.2, 3.0)); S['balloon'] = bal
    obj('bal', 'sph', (0, 0, 0), (0.42, 0.42, 0.52), mat('balloon', '#e3262e', 0.15, 1.0), bal)
    obj('bal_knot', 'cone', (0, 0, -0.55), (0.06, 0.06, 0.05), mat('balloon', '#e3262e'), bal, rot=(math.pi, 0, 0))
    obj('bal_str', 'cyl', (0, 0, -1.15), (0.008, 0.008, 0.58), mat('string', '#eeeeee'), bal)
    return S


def build_world():
    sc = bpy.context.scene
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = srgb('#ffe3ea'); w.node_tree.nodes['Background'].inputs[1].default_value = 0.7
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); COLL.objects.link(sun)
    sun.data.energy = 2.4; sun.data.angle = math.radians(12); sun.data.color = (1, 0.96, 0.9)
    sun.rotation_euler = (math.radians(50), math.radians(-25), math.radians(-35))
    fill = bpy.data.objects.new('fill', bpy.data.lights.new('fill', 'AREA')); COLL.objects.link(fill)
    fill.data.energy = 500; fill.data.size = 10; fill.data.color = (1, 0.92, 0.95)
    fill.location = (2, -12, 6); fill.rotation_euler = (math.radians(65), 0, 0)
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); COLL.objects.link(cam)
    cam.data.lens = 35; cam.data.sensor_width = 36
    cam.data.dof.use_dof = False; cam.data.dof.aperture_fstop = 5.6; cam.data.dof.focus_distance = 12
    sc.camera = cam
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = SAMPLES
    sc.cycles.use_denoising = True; sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 2; sc.cycles.use_adaptive_sampling = True
    sc.render.resolution_x, sc.render.resolution_y = RES; sc.render.resolution_percentage = 100
    sc.render.use_persistent_data = True
    sc.view_settings.view_transform = 'Standard'
    sc.cycles.adaptive_threshold = 0.04
    sc.render.film_transparent = False
    return cam


# ---------------------------------------------------------------- animation
def smooth(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def elastic(x):
    return R2.elastic(x)


class Anim:
    def __init__(self):
        self.ep = R2.Episode()
        self.sc = next(s for s in self.ep.TL['scenes'] if s['id'] == SCENE_ID)
        self.F = R2.F_RIGHT

    X3 = {'gigi': -0.35, 'rio': 0.85, 'elly': 2.1, 'mia': 3.25, 'leo': 4.4}

    def to3d(self, n, st):
        x = self.X3[n] + (st['x'] - self.F[n][0]) / UNIT
        y = -0.45 if n == 'elly' else (-0.2 if n == 'leo' else 0.3 if n == 'gigi' else 0.1)
        z = -st['y'] / UNIT
        return x, y, z

    def apply(self, chars, props, cam, t):
        ep, sc = self.ep, self.sc
        L = ep.line_at(t)
        spk = None
        if L and L['who'] in self.F:
            spk = self.X3[L['who']]
        for n, c in chars.items():
            st = ep.char_state(n, t, sc)
            x, y, z = self.to3d(n, st)
            r = c.root; r.location = (x, y, max(0.0, z))
            r.rotation_euler = (0, math.radians(-st['rot']) * 0.8, 0)
            r.scale = (st['sx'], st['sx'], st['sy'])
            ph = sum(map(ord, n))
            # head turns toward the speaker (or the viewer) - smoothed by line ramps
            head = c.parts['head']
            turn = 0.0; nod = 0.0
            if spk is not None and L['who'] != n:
                w = smooth((t - L['t0']) / 0.35) * smooth((L['t1'] - t) / 0.35)
                turn = max(-0.6, min(0.6, (spk - x) * 0.25)) * w
            en = ep.env(n, t)
            if en > 0:
                nod = 0.12 * en * math.sin(t * 13 + ph)
            head.rotation_euler = (nod + 0.04 * math.sin(t * 1.7 + ph), 0.05 * math.sin(t * 1.1 + ph), turn + 0.06 * math.sin(t * 0.9 + ph))
            if n == 'gigi':
                c.parts['neck'].rotation_euler = (0.05 * math.sin(t * 1.3), 0.08 * math.sin(t * 0.8), turn * 0.4)
            # blink
            bc = (t + (ph % 37) / 10.0) % 3.6
            bl = 0.1 if bc < 0.07 else (0.4 if bc < 0.13 else 1.0)
            for e in c.parts['eyes']:
                e.scale = (1, 1, bl)
            # talking mouth
            m = c.parts['mouth']; base = {'elly': (0.06, 0.03), 'leo': (0.09, 0.04), 'gigi': (0.07, 0.03)}.get(n, (0.09, 0.04))
            m.scale = (base[0] * (1 + 0.25 * en), base[1], 0.03 + 0.07 * en)
            # tails and ears
            if 'tail' in c.parts:
                c.parts['tail'].rotation_euler = (0, 0, 0.35 * math.sin(t * 4 + ph))
            for s in (-1, 1):
                if f'ear{s}' in c.parts:
                    c.parts[f'ear{s}'].rotation_euler = (0, 0, s * 0.18 * math.sin(t * 2.6 + ph) + s * 0.1 * en)
            if n == 'elly':
                self.trunk(c, t, en)
                c.parts['tip'].rotation_euler = (0.1 * math.sin(t * 2), -1.0 + 0.15 * math.sin(t * 3), 0)
        self.props(props, t)
        # camera: gentle push-in and drift toward whoever is speaking (same track as the 2D edit)
        T = t - sc['t0']
        cx = (self.ep.cam[min(int(t * self.ep.fps), len(self.ep.cam) - 1)] - 960) / UNIT
        z = 1.0 + 0.05 * smooth(T / 8.0)
        cam.location = (-0.05 + cx * 0.45, -10.4 / z, 1.15)
        cam.rotation_euler = (math.radians(92.5), 0, 0)

    def trunk(self, c, t, en):
        ep, sc = self.ep, self.sc
        lift = 0.0; side = 0.0
        tch = ep.last(SCENE_ID, 'touch', t, 'elly')
        if tch and t - tch['t'] < 1.8:
            k = t - tch['t']; w = smooth(k / 0.35) * smooth((1.8 - k) / 0.5)
            lift += 0.55 * w; side += 0.25 * w
        lift += 0.25 * en
        # a happy toot-curl whenever the trumpet sound plays
        for s in ep.TL['sfx']:
            if s['name'] == 'trumpet' and 0 <= t - s['t'] < 1.0:
                lift += 0.5 * math.sin(math.pi * (t - s['t']))
        for i, seg in enumerate(c.parts['trunk']):
            curl = -(0.12 + 0.05 * i) - lift * (0.15 + 0.06 * i)
            sw = 0.08 * math.sin(t * 2.2 - i * 0.5) + side * 0.15
            seg.rotation_euler = (curl, sw, 0)

    def props(self, P, t):
        ep = self.ep
        for name, key in (('apple', 'apple'), ('car', 'car'), ('flower', 'flower'), ('balloon', 'balloon')):
            e = ep.last(SCENE_ID, 'pop', t, key)
            s = elastic((t - e['t']) / 0.7) if e else 0.0
            o = P[name]; base = 1.9 if name == 'flower' else 1.0
            o.scale = (base * s + 1e-4,) * 3
        ce = ep.last(SCENE_ID, 'car_go', t); dx = 0
        if ce and t - ce['t'] < 3:
            dx = 0.8 * math.sin(math.pi * (t - ce['t']) / 3)
        P['car'].location.x = -2.5 + dx
        for k in range(2):
            pass
        bz = 3.0 + 0.09 * math.sin(t * 1.6); te = ep.last(SCENE_ID, 'touch', t)
        if te and 0.3 < t - te['t'] < 2.5:
            k = t - te['t'] - 0.3; bz += 0.35 * math.exp(-k * 2) * abs(math.cos(k * 7))
        P['balloon'].location = (1.5 + 0.06 * math.sin(t), 0.2, bz)
        P['balloon'].rotation_euler = (0, 0.08 * math.sin(t * 1.3), 0)
        for i in range(3):
            P[f'cloud{i}'].location.x += 0  # static clouds keep the frame calm


def build():
    global COLL
    bpy.ops.wm.read_factory_settings(use_empty=True)
    COLL = bpy.context.scene.collection
    chars = {'elly': build_elly(), 'rio': human('rio', '#f7caa8', '#7a3214', '#e5222b', 'rio'),
             'mia': human('mia', '#f7caa8', '#7a3214', '#ff9ccf', 'mia'), 'leo': build_leo(), 'gigi': build_gigi()}
    props = build_set()
    cam = build_world()
    return chars, props, cam


def label_positions(props, cam):
    sc = bpy.context.scene; out = {}
    for name, dz in (('apple', 0.0), ('car', 0.0), ('flower', 0.0), ('balloon', 0.0)):
        p = props[name].matrix_world.translation
        v = world_to_camera_view(sc, cam, p)
        out[name] = (v.x * 1920, (1 - v.y) * 1080)
    return out


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else 'still'
    chars, props, cam = build()
    an = Anim()
    sc = bpy.context.scene
    os.makedirs(OUT, exist_ok=True)
    if mode == 'still':
        import time
        for ts in sys.argv[2:]:
            t = float(ts); an.apply(chars, props, cam, t)
            sc.render.filepath = os.path.join(OUT, f'still_{ts}.png')
            t0 = time.time(); bpy.ops.render.render(write_still=True); print('RENDERED', ts, round(time.time() - t0, 1), flush=True)
        return
    t0, t1 = an.sc['t0'], an.sc['t1']
    nf = int((t1 - t0) * FPS)
    start = int(os.environ.get('KT_START', 0)); step = int(os.environ.get('KT_STEP', 1))
    labels = {}
    for f in range(start, nf, step):
        t = t0 + f / FPS
        path = os.path.join(OUT, f'f{f:05d}.png')
        an.apply(chars, props, cam, t)
        bpy.context.view_layer.update()
        labels[f] = label_positions(props, cam)
        if os.path.exists(path):
            continue
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
        if f % 24 == 0:
            print(f'frame {f}/{nf}', flush=True)
    json.dump(labels, open(os.path.join(HERE, 'build', f'labels_{start}.json'), 'w'))


if __name__ == '__main__':
    main()
