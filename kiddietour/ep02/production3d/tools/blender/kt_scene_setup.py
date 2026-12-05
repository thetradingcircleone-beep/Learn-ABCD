"""KiddieTour: set up a Blender scene for the episode (Blender 4.2 LTS or newer).

What it does
  * Render settings: 1920x1080, 24 fps, EEVEE, AgX colour, PNG output.
  * Adds a timeline marker for every shot (name "03-02") and every dialogue line ("L017 Elly").
  * Creates one camera per shot (CAM_03-02) if it does not exist and binds it to the shot marker,
    so Blender switches cameras automatically during playback and rendering.
  * Loads the dialogue stem into the Video Sequencer so you can scrub and hear the voices.
  * Optionally limits the timeline to one scene (e.g. only shots 03-xx) for a lighter file.
  * Optionally renders shots, each into its own folder: render/03-02/0001.png ...

Run it inside Blender: Scripting tab > Open > this file > set CONFIG below > Run Script.
Or from a terminal (the part after "--" goes to this script):
  blender ep02_scene03.blend --python kt_scene_setup.py -- --scene 03 --audio audio_out/stem_dialogue.wav
  blender -b ep02_scene03.blend --python kt_scene_setup.py -- --scene 03 --render 03-01,03-02
"""
import argparse, csv, os, sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
GEN = os.path.normpath(os.path.join(HERE, '..', '..', 'generated'))

CONFIG = dict(
    shots=os.path.join(GEN, 'shots.csv'),
    lines=os.path.join(GEN, 'lines.csv'),
    audio='',            # path to stem_dialogue.wav ('' = skip)
    scene='',            # '03' = only Scene 3 shots, '' = whole episode
    render='',           # '03-01,03-02' or 'all' ('' = do not render)
    engine='EEVEE',      # EEVEE (fast) | CYCLES (slower, nicer) | WORKBENCH (preview)
    samples=32,
    output='//render',   # '//' = next to the .blend file
    preview=False,       # True = 50% resolution for quick test renders
)

NAMES = {'elly': 'Elly', 'rio': 'Rio', 'mia': 'Mia', 'leo': 'Leo', 'gigi': 'Gigi', 'all': 'Everyone'}


def args():
    cfg = dict(CONFIG)
    if '--' in sys.argv:
        ap = argparse.ArgumentParser()
        for k, v in CONFIG.items():
            if isinstance(v, bool):
                ap.add_argument('--' + k, action='store_true')
            else:
                ap.add_argument('--' + k, type=type(v), default=v)
        cfg.update(vars(ap.parse_args(sys.argv[sys.argv.index('--') + 1:])))
    return cfg


def render_settings(sc, cfg):
    r = sc.render
    r.resolution_x, r.resolution_y = 1920, 1080
    r.resolution_percentage = 50 if cfg['preview'] else 100
    r.fps, r.fps_base = 24, 1.0
    r.image_settings.file_format = 'PNG'
    r.image_settings.color_mode = 'RGB'
    r.image_settings.color_depth = '8'
    r.use_motion_blur = True
    engines = {e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items}
    want = {'EEVEE': 'BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in engines else 'BLENDER_EEVEE',
            'CYCLES': 'CYCLES', 'WORKBENCH': 'BLENDER_WORKBENCH'}[cfg['engine'].upper()]
    r.engine = want
    if want.startswith('BLENDER_EEVEE'):
        sc.eevee.taa_render_samples = cfg['samples']
    elif want == 'CYCLES':
        sc.cycles.samples = cfg['samples']
        sc.cycles.use_denoising = True
    vs = sc.view_settings
    try:
        vs.view_transform = 'AgX'
        vs.look = 'AgX - Punchy'   # rich toy-like colour; switch to 'Standard' if colours look too dark
    except TypeError:
        vs.view_transform = 'Filmic'


def frame_of(t, fps):
    return int(round(float(t) * fps)) + 1


def main():
    cfg = args()
    sc = bpy.context.scene
    render_settings(sc, cfg)
    fps = sc.render.fps

    shots = list(csv.DictReader(open(cfg['shots'], newline='')))
    lines = list(csv.DictReader(open(cfg['lines'], newline='')))
    if cfg['scene']:
        shots = [s for s in shots if s['scene'] == cfg['scene']]
        ids = {s['shot'] for s in shots}
        lines = [L for L in lines if L['shot'] in ids]
    if not shots:
        raise SystemExit('no shots selected')

    # markers: remove the ones this script made before, then add fresh ones
    for m in list(sc.timeline_markers):
        if m.name[:2].isdigit() or m.name.startswith('L'):
            sc.timeline_markers.remove(m)

    coll = bpy.data.collections.get('KT_Cameras') or bpy.data.collections.new('KT_Cameras')
    if coll.name not in sc.collection.children:
        sc.collection.children.link(coll)

    for s in shots:
        f0 = int(s['frame_start'])
        m = sc.timeline_markers.new(s['shot'], frame=f0)
        name = f'CAM_{s["shot"]}'
        cam = bpy.data.objects.get(name)
        if cam is None:
            data = bpy.data.cameras.new(name)
            data.lens = 35
            data.dof.use_dof = True
            data.dof.aperture_fstop = 2.8
            cam = bpy.data.objects.new(name, data)
            cam.location = (0.0, -9.0, 1.2)
            cam.rotation_euler = (1.5184, 0.0, 0.0)  # 87 degrees: looking forward at character height
            coll.objects.link(cam)
            cam['kt_notes'] = s['camera']
        m.camera = cam

    for L in lines:
        sc.timeline_markers.new(f'L{int(L["line"]):03d} {NAMES[L["who"]]}', frame=int(L['frame_start']))

    sc.frame_start = int(shots[0]['frame_start'])
    sc.frame_end = int(shots[-1]['frame_end'])
    sc.camera = bpy.data.objects[f'CAM_{shots[0]["shot"]}']

    if cfg['audio']:
        path = bpy.path.abspath(cfg['audio'])
        if not sc.sequence_editor:
            sc.sequence_editor_create()
        seqs = sc.sequence_editor.sequences
        old = seqs.get('KT_dialogue')
        if old:
            seqs.remove(old)
        try:
            snd = seqs.new_sound('KT_dialogue', path, channel=1, frame_start=1)  # stem starts at 0:00 = frame 1
            snd.show_waveform = True
            sc.sync_mode = 'AUDIO_SYNC'   # playback drops frames instead of drifting from the audio
        except RuntimeError as e:         # e.g. the pip "bpy" module, which has no audio support
            print(f'KT setup: could not load audio ({e}); add it by hand in the Video Sequencer')

    print(f'KT setup: {len(shots)} shots ({shots[0]["shot"]}..{shots[-1]["shot"]}), {len(lines)} line markers, '
          f'frames {sc.frame_start}-{sc.frame_end}, engine {sc.render.engine}')

    if cfg['render']:
        want = None if cfg['render'] == 'all' else set(cfg['render'].split(','))
        for s in shots:
            if want is not None and s['shot'] not in want:
                continue
            sc.frame_start, sc.frame_end = int(s['frame_start']), int(s['frame_end'])
            sc.camera = bpy.data.objects[f'CAM_{s["shot"]}']
            sc.render.filepath = f'{cfg["output"]}/{s["shot"]}/'
            sc.render.use_overwrite = False      # resume: frames already on disk are skipped
            sc.render.use_placeholder = True     # lets several Blender instances share the work
            print(f'KT render {s["shot"]}: frames {sc.frame_start}-{sc.frame_end} -> {sc.render.filepath}')
            bpy.ops.render.render(animation=True)


main()
