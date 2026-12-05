#!/usr/bin/env python3
"""Assemble the episode from rendered shots with ffmpeg (a free alternative to the DaVinci Resolve edit).

For every shot in generated/shots.csv:
  * if render/<shot>/ has a full PNG sequence (from kt_scene_setup.py --render), it is used;
  * otherwise that part of the 2D animatic (../output/*.mp4) is used as a stand-in.
So you can build a full-length review copy at any time and watch the 3D shots replace the
animatic one by one.

Then it mixes the audio (dialogue stem + optional music and SFX stems, with the music kept
well under the voices), and writes a 1920x1080 16:9 H.264/AAC MP4 with a soft English subtitle
track. With --burn, the subtitles are also burned into the picture.

    python3 tools/assemble_episode.py --renders render/ --dialogue audio_out/stem_dialogue.wav \
        --music music.wav --sfx sfx.wav --srt audio_out/episode02.en.srt --out KiddieTour_Ep02.mp4

Use --scene 03 to build just one scene (fast check). Needs ffmpeg on the PATH.
"""
import argparse, csv, glob, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SHOTS = os.path.join(HERE, '..', 'generated', 'shots.csv')
ANIMATIC = os.path.join(HERE, '..', '..', 'output', 'KiddieTour_Ep02_Ellys_Colourful_Adventure.mp4')
SRT = os.path.join(HERE, '..', '..', 'output', 'episode02.en.srt')
FPS = 24
V = ['-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-r', str(FPS)]
SCALE = 'scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,setsar=1'


def run(cmd):
    print('  $ ' + ' '.join(cmd[:6]) + (' ...' if len(cmd) > 6 else ''))
    subprocess.run(cmd, check=True)


def cut_srt(src, dst, t0, t1):
    def sec(x):
        h, m, r = x.strip().split(':')
        return int(h) * 3600 + int(m) * 60 + float(r.replace(',', '.'))

    def fmt(t):
        ms = int(round(t * 1000))
        return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'
    out = []
    for block in open(src, encoding='utf-8').read().strip().split('\n\n'):
        rows = block.strip().split('\n')
        b, e = (sec(x) for x in rows[1].split('-->'))
        if t0 <= b < t1:
            out.append(f'{len(out) + 1}\n{fmt(b - t0)} --> {fmt(min(e, t1) - t0)}\n' + '\n'.join(rows[2:]))
    open(dst, 'w', encoding='utf-8').write('\n\n'.join(out) + '\n')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--renders', default='render')
    ap.add_argument('--animatic', default=ANIMATIC)
    ap.add_argument('--dialogue', help='stem_dialogue.wav (default: the animatic soundtrack)')
    ap.add_argument('--music', help='music stem, placed from 0:00')
    ap.add_argument('--sfx', help='sound-effects stem, placed from 0:00')
    ap.add_argument('--music-db', type=float, default=-18.0, help='music level (dB) under the dialogue')
    ap.add_argument('--srt', default=SRT)
    ap.add_argument('--burn', action='store_true', help='also burn subtitles into the picture')
    ap.add_argument('--scene', default='', help='only this scene, e.g. 03')
    ap.add_argument('--out', default='KiddieTour_Ep02_3D.mp4')
    a = ap.parse_args()

    shots = list(csv.DictReader(open(SHOTS, newline='')))
    if a.scene:
        shots = [s for s in shots if s['scene'] == a.scene]
    t_start, t_end = float(shots[0]['t0']), float(shots[-1]['t1'])
    tmp = tempfile.mkdtemp(prefix='kt_')
    parts = []
    n3d = 0
    for s in shots:
        f0, f1 = int(s['frame_start']), int(s['frame_end'])
        folder = os.path.join(a.renders, s['shot'])
        pngs = glob.glob(os.path.join(folder, '[0-9]*.png'))
        part = os.path.join(tmp, f'{s["shot"]}.mp4')
        if len(pngs) >= f1 - f0 + 1:
            n3d += 1
            digits = len(os.path.basename(sorted(pngs)[0])) - 4
            print(f'{s["shot"]}: 3D render ({f1 - f0 + 1} frames)')
            run(['ffmpeg', '-y', '-v', 'error', '-framerate', str(FPS), '-start_number', str(f0),
                 '-i', os.path.join(folder, f'%0{digits}d.png'), '-frames:v', str(f1 - f0 + 1),
                 '-vf', SCALE, *V, '-an', part])
        else:
            print(f'{s["shot"]}: animatic stand-in')
            # frame-exact cut: frames f0..f1 of the 24 fps timeline
            run(['ffmpeg', '-y', '-v', 'error', '-ss', f'{(f0 - 1) / FPS:.4f}', '-i', a.animatic,
                 '-frames:v', str(f1 - f0 + 1), '-vf', SCALE + f',fps={FPS}', *V, '-an', part])
        parts.append(part)

    listfile = os.path.join(tmp, 'parts.txt')
    open(listfile, 'w').write(''.join(f"file '{p}'\n" for p in parts))
    picture = os.path.join(tmp, 'picture.mp4')
    run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', listfile, '-c', 'copy', picture])

    # audio: dialogue on top, music ducked under the voices (sidechain), SFX as is
    dur = t_end - t_start
    ins, filt, mix = [], [], []
    src = a.dialogue or a.animatic
    ins += ['-ss', f'{t_start:.3f}', '-t', f'{dur:.3f}', '-i', src]
    filt.append('[1:a]aresample=48000,aformat=channel_layouts=stereo,asplit=2[dlg][key]')
    mix.append('[dlg]')
    k = 2
    if a.music:
        ins += ['-ss', f'{t_start:.3f}', '-t', f'{dur:.3f}', '-i', a.music]
        filt.append(f'[{k}:a]aresample=48000,aformat=channel_layouts=stereo,volume={a.music_db}dB[mus0]')
        filt.append('[mus0][key]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[mus]')
        mix.append('[mus]')
        k += 1
    else:
        filt.append('[key]anullsink')
    if a.sfx:
        ins += ['-ss', f'{t_start:.3f}', '-t', f'{dur:.3f}', '-i', a.sfx]
        filt.append(f'[{k}:a]aresample=48000,aformat=channel_layouts=stereo,volume=-6dB[sfx]')
        mix.append('[sfx]')
        k += 1
    filt.append(f'{"".join(mix)}amix=inputs={len(mix)}:normalize=0,'
                'loudnorm=I=-14:TP=-1.5:LRA=11[aout]')   # YouTube plays at about -14 LUFS

    srt = a.srt
    if a.scene:   # keep only this scene's subtitles and move them to start at 0:00
        srt = os.path.join(tmp, 'scene.srt')
        cut_srt(a.srt, srt, t_start, t_end)
    vf = []
    if a.burn:
        esc = srt.replace('\\', '/').replace(':', '\\:')
        vf = ['-vf', f"subtitles='{esc}':force_style='FontName=Arial,FontSize=15,Outline=1.5,MarginV=22'"]
    cmd = ['ffmpeg', '-y', '-v', 'error', '-i', picture, *ins, '-i', srt,
           '-filter_complex', ';'.join(filt), '-map', '0:v', '-map', '[aout]', '-map', f'{k}:s',
           *(vf + V if a.burn else ['-c:v', 'copy']), '-c:a', 'aac', '-b:a', '320k', '-ar', '48000',
           '-c:s', 'mov_text', '-metadata:s:s:0', 'language=eng', '-metadata:s:s:0', 'title=English',
           '-shortest', '-movflags', '+faststart', a.out]
    run(cmd)
    print(f'wrote {a.out}: {len(shots)} shots ({n3d} in 3D, {len(shots) - n3d} animatic stand-ins), '
          f'{dur:.1f}s')


if __name__ == '__main__':
    sys.exit(main())
