"""KiddieTour: import Rhubarb Lip Sync results as shape-key animation (Blender 4.2+).

Every character mesh needs these shape keys (sculpted in Edit/Sculpt mode,
see LIPSYNC.md for what each one looks like):

    MOUTH_A  closed lips, pressed (M, B, P)
    MOUTH_B  slightly open, teeth together (EE, K, S, T)
    MOUTH_C  open (EH, AE)
    MOUTH_D  wide open (AA)
    MOUTH_E  slightly rounded (AO, ER)
    MOUTH_F  puckered (OO, W)
    MOUTH_G  lower lip under top teeth (F, V)
    MOUTH_H  tongue raised behind teeth (L)
    (X, the rest pose, is the Basis key, so nothing needs keying)
    JAW_OPEN (optional) the jaw drops; keyed automatically from the mouth shape

The script reads placement.csv (from tools/place_voice_lines.py), so the time of
every mouth shape is taken from the place the recording actually sits on the
episode timeline. Times are relative to frame 1 = 0:00, the same as kt_scene_setup.py.

Run: set CONFIG (or pass arguments after "--") and press Run Script, e.g.
  blender ep02_scene03.blend --python kt_lipsync.py -- --placement audio_out/placement.csv --mouth mouth/
Re-running replaces the earlier lip-sync keys, so it is safe to run again after
re-recording a line. Hand-polish afterwards in the Dope Sheet > Shape Key Editor.
"""
import argparse, csv, json, os, sys

import bpy

CONFIG = dict(
    placement='',      # audio_out/placement.csv
    mouth='',          # folder with the Rhubarb .json/.tsv files
    lead=1,            # frames the mouth leads the sound (1-2 looks most natural)
    blend=2,           # frames of cross-fade between mouth shapes (co-articulation)
    frame_min=0,       # only key frames inside this range (0 = no limit), e.g. one scene's frames
    frame_max=0,
)

# object name of each character's face/body mesh that carries the MOUTH_* shape keys
CHAR_OBJECTS = {'elly': 'Elly_Body', 'rio': 'Rio_Head', 'mia': 'Mia_Head', 'leo': 'Leo_Body', 'gigi': 'Gigi_Body'}
# how strongly each character's mouth moves (smaller = gentler, cuter)
AMPLITUDE = {'elly': 0.9, 'rio': 1.0, 'mia': 0.8, 'leo': 1.0, 'gigi': 0.7}
# jaw drop per Rhubarb shape (drives JAW_OPEN if it exists)
JAW = {'A': 0.0, 'B': 0.12, 'C': 0.45, 'D': 0.8, 'E': 0.4, 'F': 0.18, 'G': 0.08, 'H': 0.3, 'X': 0.0}
SHAPES = 'ABCDEFGH'
# chorus lines: a small per-character delay so five mouths do not move like one
CHORUS_OFFSET = {'elly': 0, 'rio': 1, 'mia': 0, 'leo': 2, 'gigi': 1}


def args():
    cfg = dict(CONFIG)
    if '--' in sys.argv:
        ap = argparse.ArgumentParser()
        for k, v in CONFIG.items():
            ap.add_argument('--' + k, type=type(v), default=v)
        cfg.update(vars(ap.parse_known_args(sys.argv[sys.argv.index('--') + 1:])[0]))
    return cfg


def read_cues(path):
    """Return [(start_seconds, end_seconds, shape)] from Rhubarb JSON or TSV output."""
    if path.endswith('.json'):
        data = json.load(open(path))
        return [(c['start'], c['end'], c['value']) for c in data['mouthCues']]
    rows = [r.split('\t') for r in open(path).read().split('\n') if r.strip()]
    rows = [(float(t), v.strip()) for t, v in rows]
    return [(t, rows[i + 1][0] if i + 1 < len(rows) else t + 0.2, v) for i, (t, v) in enumerate(rows)]


def cue_file(folder, wav):
    base = os.path.splitext(os.path.basename(wav))[0]
    for ext in ('.json', '.tsv'):
        p = os.path.join(folder, base + ext)
        if os.path.exists(p):
            return p
    return None


def build_track(events, fps, lead, blend):
    """events: [(frame_start, frame_end, shape)] -> {frame: {shape: weight}} with cross-fades."""
    active = {}
    for f0, f1, shp in events:
        for f in range(f0, max(f0 + 1, f1)):
            active[f] = shp   # later lines win if takes overlap
    if not active:
        return {}
    lo, hi = min(active) - blend - 1, max(active) + blend + 2
    track, prev, last, since = {}, 'X', 'X', 99
    for f in range(lo, hi):
        cur = active.get(f, 'X')
        if cur != prev:
            last, since = prev, 0
        else:
            since += 1
        # t goes 0..1 over `blend` frames; M/B/P (A) snaps shut so the lips really touch
        t = 1.0 if (blend <= 0 or cur == 'A') else min(1.0, (since + 1) / (blend + 1))
        w = {s: 0.0 for s in SHAPES}
        if cur in w:
            w[cur] = t
        if last in w and last != cur and t < 1.0:
            w[last] = max(w[last], 1.0 - t)
        track[f] = w
        prev = cur
    return track


def key_track(obj, track, amp, frame_min, frame_max):
    keys = obj.data.shape_keys
    if keys is None:
        print(f'  ! {obj.name} has no shape keys, skipped')
        return 0
    kb = keys.key_blocks
    names = [f'MOUTH_{s}' for s in SHAPES] + (['JAW_OPEN'] if 'JAW_OPEN' in kb else [])
    missing = [n for n in names if n not in kb]
    if missing:
        print(f'  ! {obj.name} is missing shape keys {missing}; those shapes are skipped')
    if keys.animation_data is None:
        keys.animation_data_create()
    act = keys.animation_data.action
    if act is None:
        act = bpy.data.actions.new(f'{obj.name}_ShapeKeys')
        keys.animation_data.action = act
    frames = sorted(f for f in track if (not frame_min or f >= frame_min) and (not frame_max or f <= frame_max))
    if not frames:
        return 0
    n = 0
    for name in names:
        if name not in kb:
            continue
        path = f'key_blocks["{name}"].value'
        fc = act.fcurves.find(path) or act.fcurves.new(path)
        # clear earlier keys inside this range so re-running is safe
        idx = [i for i, k in enumerate(fc.keyframe_points) if frames[0] <= k.co.x <= frames[-1]]
        for i in reversed(idx):   # remove from the end: earlier indices stay valid
            fc.keyframe_points.remove(fc.keyframe_points[i], fast=True)
        vals = []
        for f in frames:
            w = track[f]
            v = sum(w[s] * JAW[s] for s in SHAPES) if name == 'JAW_OPEN' else w[name[-1]]
            vals.append(v * amp)
        for i, (f, v) in enumerate(zip(frames, vals)):
            # keep only frames where the curve changes direction or starts/stops moving
            if 0 < i < len(vals) - 1 and abs(vals[i - 1] - v) < 1e-4 and abs(vals[i + 1] - v) < 1e-4:
                continue
            kp = fc.keyframe_points.insert(f, v, options={'FAST'})
            kp.interpolation = 'BEZIER'
            n += 1
        fc.update()
    return n


def main():
    cfg = args()
    if not cfg['placement'] or not cfg['mouth']:
        raise SystemExit('set placement and mouth in CONFIG or pass --placement and --mouth')
    fps = bpy.context.scene.render.fps / bpy.context.scene.render.fps_base
    rows = list(csv.DictReader(open(bpy.path.abspath(cfg['placement']), newline='')))
    events = {c: [] for c in CHAR_OBJECTS}
    missing = 0
    for r in rows:
        who = r['who']
        cues_path = cue_file(bpy.path.abspath(cfg['mouth']), r['wav'])
        if cues_path is None:
            missing += 1
            continue
        off = float(r['offset_seconds'])
        extra = CHORUS_OFFSET.get(who, 0) if r['chorus'] == '1' else 0
        for t0, t1, shp in read_cues(cues_path):
            if shp == 'X':
                continue
            f0 = int(round((off + t0) * fps)) + 1 - cfg['lead'] + extra
            f1 = int(round((off + t1) * fps)) + 1 - cfg['lead'] + extra
            events[who].append((f0, f1, shp))
    total = 0
    for who, ev in events.items():
        obj = bpy.data.objects.get(CHAR_OBJECTS[who])
        if obj is None:
            if ev:
                print(f'  ! no object named {CHAR_OBJECTS[who]} for {who}: edit CHAR_OBJECTS')
            continue
        track = build_track(sorted(ev), fps, cfg['lead'], cfg['blend'])
        n = key_track(obj, track, AMPLITUDE[who], cfg['frame_min'], cfg['frame_max'])
        print(f'KT lipsync {who}: {len(ev)} mouth cues -> {n} keys on {obj.name}')
        total += n
    if missing:
        print(f'KT lipsync: {missing} recordings have no Rhubarb file yet (run tools/run_rhubarb.py)')
    print(f'KT lipsync done: {total} keys')


main()
