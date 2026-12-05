"""KiddieTour: procedural "life" layer so no character is ever frozen (Blender 4.2+).

Adds, for every character:
  * Blinks on the BLINK shape key: every 2-5 s at random, 15% double blinks, plus a blink
    shortly after every shot cut (marker named like "03-02"), the way animators do.
  * Breathing on the BREATH shape key (a slow, gentle chest/belly swell).
  * Secondary motion: additive Noise modifiers on rotation channels of the bones in
    SECONDARY (ears, trunk tip, tail, mane, neck, hair). They add on top of your keyed
    animation, so a held pose still has gentle life.

Shape keys/bones that do not exist are skipped with a message, so you can run this
before your rigs are complete. Re-running replaces the previous blink/breath keys.
Keep it as the LAST pass: animate the acting first, then run this.

  blender ep02_scene03.blend --python kt_life.py -- --seed 3
"""
import argparse, random, sys

import bpy

CONFIG = dict(seed=2, frame_start=0, frame_end=0)  # 0 = scene range

CHAR_OBJECTS = {'elly': 'Elly_Body', 'rio': 'Rio_Head', 'mia': 'Mia_Head', 'leo': 'Leo_Body', 'gigi': 'Gigi_Body'}
ARMATURES = {'elly': 'Elly_Rig', 'rio': 'Rio_Rig', 'mia': 'Mia_Rig', 'leo': 'Leo_Rig', 'gigi': 'Gigi_Rig'}
# seconds between blinks (min, max): Gigi blinks slowly and rarely, Leo and Rio more often
BLINK_GAP = {'elly': (2.0, 4.5), 'rio': (1.8, 4.0), 'mia': (2.2, 4.8), 'leo': (1.6, 3.6), 'gigi': (3.0, 5.5)}
BLINK_FRAMES = {'elly': 5, 'rio': 4, 'mia': 5, 'leo': 4, 'gigi': 7}
BREATH_SECONDS = {'elly': 3.2, 'rio': 2.6, 'mia': 2.8, 'leo': 2.4, 'gigi': 3.6}
# bone name: (noise strength in radians, noise scale in frames)
SECONDARY = {
    'elly': {'ear.L': (0.06, 40), 'ear.R': (0.06, 44), 'trunk_tip': (0.08, 30), 'tail': (0.15, 25)},
    'rio': {'hair_tuft': (0.03, 30), 'head': (0.015, 60)},
    'mia': {'hair.L': (0.03, 50), 'hair.R': (0.03, 55), 'bow': (0.02, 40), 'head': (0.015, 60)},
    'leo': {'mane_tuft': (0.05, 28), 'tail': (0.2, 22), 'ear.L': (0.04, 35), 'ear.R': (0.04, 38)},
    'gigi': {'neck_02': (0.02, 70), 'ear.L': (0.06, 40), 'ear.R': (0.06, 42), 'tail': (0.15, 30)},
}


def args():
    cfg = dict(CONFIG)
    if '--' in sys.argv:
        ap = argparse.ArgumentParser()
        for k, v in CONFIG.items():
            ap.add_argument('--' + k, type=type(v), default=v)
        cfg.update(vars(ap.parse_known_args(sys.argv[sys.argv.index('--') + 1:])[0]))
    return cfg


def shape_fcurve(obj, name):
    keys = obj.data.shape_keys if obj and obj.type == 'MESH' else None
    if keys is None or name not in keys.key_blocks:
        return None
    if keys.animation_data is None:
        keys.animation_data_create()
    if keys.animation_data.action is None:
        keys.animation_data.action = bpy.data.actions.new(f'{obj.name}_ShapeKeys')
    act = keys.animation_data.action
    path = f'key_blocks["{name}"].value'
    return act.fcurves.find(path) or act.fcurves.new(path)


def clear(fc, f0, f1):
    idx = [i for i, k in enumerate(fc.keyframe_points) if f0 <= k.co.x <= f1]
    for i in reversed(idx):   # remove from the end: earlier indices stay valid
        fc.keyframe_points.remove(fc.keyframe_points[i], fast=True)
    fc.update()


def blinks(who, obj, f0, f1, fps, cuts, rng):
    fc = shape_fcurve(obj, 'BLINK')
    if fc is None:
        print(f'  - {who}: no BLINK shape key, blinks skipped')
        return 0
    clear(fc, f0, f1)
    lo, hi = BLINK_GAP[who]
    times, f = [], f0 + rng.uniform(0.5, hi) * fps
    while f < f1:
        times.append(f)
        if rng.random() < 0.15:
            times.append(f + BLINK_FRAMES[who] + 2)      # double blink
        f += rng.uniform(lo, hi) * fps
    times += [c + rng.randint(3, 8) for c in cuts if f0 <= c < f1]  # blink just after each cut
    times = sorted(times)
    d = BLINK_FRAMES[who]
    n, last_end = 0, -99
    for t in times:
        t = int(t)
        if t - 1 <= last_end or t + d > f1:   # never overlap two blinks
            continue
        # open -> closed fast (40%), short hold, slower open: reads as a natural blink
        for frame, v in ((t - 1, 0.0), (t + round(d * 0.4), 1.0), (t + round(d * 0.6), 1.0), (t + d, 0.0)):
            fc.keyframe_points.insert(frame, v, options={'FAST'})
        last_end = t + d
        n += 1
    fc.update()
    return n


def breathing(who, obj, f0, f1, fps):
    fc = shape_fcurve(obj, 'BREATH')
    if fc is None:
        return False
    clear(fc, f0, f1)
    period = BREATH_SECONDS[who] * fps
    f, up = f0, False
    while f <= f1:
        fc.keyframe_points.insert(f, 0.6 if up else 0.0, options={'FAST'})
        f += period / 2
        up = not up
    fc.update()
    return True


def secondary(who, rig, seed):
    if rig is None or rig.type != 'ARMATURE':
        print(f'  - {who}: no armature {ARMATURES[who]}, secondary motion skipped')
        return 0
    if rig.animation_data is None:
        rig.animation_data_create()
    if rig.animation_data.action is None:
        rig.animation_data.action = bpy.data.actions.new(f'{rig.name}_Action')
    act = rig.animation_data.action
    n = 0
    for bone, (strength, scale) in SECONDARY[who].items():
        pb = rig.pose.bones.get(bone)
        if pb is None:
            print(f'  - {who}: no bone "{bone}"')
            continue
        if pb.rotation_mode == 'QUATERNION':   # wobble the x and z parts of the quaternion
            prop, axes, cur = 'rotation_quaternion', (1, 3), pb.rotation_quaternion
            strength *= 0.5                    # quaternion parts are roughly half-angles
        else:
            prop, axes, cur = 'rotation_euler', (0, 2), pb.rotation_euler
        for axis in axes:
            path = f'pose.bones["{bone}"].{prop}'
            fc = act.fcurves.find(path, index=axis)
            if fc is None:
                fc = act.fcurves.new(path, index=axis, action_group=bone)
                fc.keyframe_points.insert(1, cur[axis])
            for m in [m for m in fc.modifiers if m.type == 'NOISE']:
                fc.modifiers.remove(m)
            m = fc.modifiers.new('NOISE')
            m.blend_type = 'ADD'
            m.strength = strength
            m.scale = scale
            m.phase = seed * 7.3 + axis * 3.1 + n
            n += 1
    return n


def main():
    cfg = args()
    sc = bpy.context.scene
    fps = sc.render.fps / sc.render.fps_base
    f0 = cfg['frame_start'] or sc.frame_start
    f1 = cfg['frame_end'] or sc.frame_end
    cuts = [m.frame for m in sc.timeline_markers if m.name[:2].isdigit()]
    for i, who in enumerate(CHAR_OBJECTS):
        rng = random.Random(cfg['seed'] * 100 + i)
        obj = bpy.data.objects.get(CHAR_OBJECTS[who])
        if obj is None:
            print(f'  - {who}: no object {CHAR_OBJECTS[who]}, skipped')
            continue
        nb = blinks(who, obj, f0, f1, fps, cuts, rng)
        br = breathing(who, obj, f0, f1, fps)
        ns = secondary(who, bpy.data.objects.get(ARMATURES[who]), cfg['seed'] + i)
        print(f'KT life {who}: {nb} blinks, breathing {"on" if br else "off (no BREATH key)"}, '
              f'{ns} noise channels')


main()
