"""Composite the 3D Red Garden frames: upscale to 1080p, add Episode 2's motion
graphics (labels, colour word, counting, spelling, countdown, confetti, iris
wipes), then encode with the scene's slice of the episode audio + subtitles."""
import glob, json, os, subprocess, sys
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
EP2 = os.path.join(HERE, '..', 'ep02')
sys.path.insert(0, EP2)
os.chdir(EP2)
import render as R2  # noqa: E402

FPS = 24
B = os.path.join(HERE, 'build')
OUTV = os.path.join(HERE, 'output', 'KiddieTour_Ep02_3D_Pilot_Red_Garden.mp4')


class Ep3D(R2.Episode):
    def iris(self, fr, p, closing):  # rainbow rings only (no 2D cut-out inside the wipe)
        if p <= 0.001:
            return
        R = 1150 * p; d = ImageDraw.Draw(fr)
        for i, c in enumerate(R2.RAINBOW[::-1] + ['#ffffff']):
            r = R - i * 70
            if r > 0:
                d.ellipse((R2.W / 2 - r, R2.H / 2 - r, R2.W / 2 + r, R2.H / 2 + r), fill=c)


# label offset (px, 1080p) from each prop's projected base point, and label text
LABELS = {'apple': (60, 'apple'), 'car': (62, 'toy car'), 'flower': (-330, 'flower'), 'balloon': (-150, 'balloon')}


def main():
    ep = Ep3D(); ep.q_pos = (1480, 165)
    sc = next(s for s in ep.TL['scenes'] if s['id'] == 'red')
    labels = {}
    for p in glob.glob(os.path.join(B, 'labels_*.json')):
        labels.update({int(k): v for k, v in json.load(open(p)).items()})
    frames = sorted(glob.glob(os.path.join(B, 'frames3d', 'f*.png')))
    nf = len(frames)
    os.makedirs(os.path.dirname(OUTV), exist_ok=True)
    # audio + subtitle slice of the episode
    t0, t1 = sc['t0'], sc['t0'] + nf / FPS
    wav = os.path.join(B, 'red.wav')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', f'{t0:.3f}', '-t', f'{t1 - t0:.3f}', '-i', os.path.join(EP2, 'build', 'mix.wav'),
                    '-af', f'afade=t=in:d=0.3,afade=t=out:st={t1 - t0 - 0.9:.3f}:d=0.9', wav], check=True)
    srt = os.path.join(HERE, 'output', 'red_garden_3d.en.srt')

    def ts(x):
        x = max(0.0, x); return f'{int(x // 3600):02d}:{int(x % 3600 // 60):02d}:{int(x % 60):02d},{int(round((x % 1) * 1000)) % 1000:03d}'
    with open(srt, 'w') as f:
        i = 0
        for L in ep.TL['lines']:
            if L['scene'] == 'red':
                i += 1
                f.write(f"{i}\n{ts(L['t0'] - t0)} --> {ts(L['t1'] - t0 + 0.25)}\n{R2.__dict__.get('NAMES', {}).get(L['who'], L['who'].capitalize() if L['who'] != 'all' else 'Everyone')}: {L['text']}\n\n")
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', str(FPS), '-i', '-',
                          '-i', wav, '-i', srt, '-map', '0:v', '-map', '1:a', '-map', '2:s',
                          '-c:v', 'libx264', '-preset', 'slow', '-crf', '19', '-tune', 'animation', '-pix_fmt', 'yuv420p',
                          '-c:a', 'aac', '-b:a', '192k', '-c:s', 'mov_text', '-metadata:s:s:0', 'language=eng',
                          '-movflags', '+faststart', '-t', f'{t1 - t0:.3f}', OUTV], stdin=subprocess.PIPE)
    for f, path in enumerate(frames):
        fi = int(os.path.basename(path)[1:6]); t = sc['t0'] + fi / FPS
        fr = Image.open(path).convert('RGB').resize((1920, 1080), Image.LANCZOS)
        pos = labels.get(fi, {})
        for key, (dy, text) in LABELS.items():
            if key in pos:
                x, y = pos[key]
                ep.item_draw(fr, sc, t, key, None, x, y, 1.0, label_dy=dy, label=text, draw=False)
        ep.hud(fr, sc, t)
        ep.transition(fr, sc, t)
        p.stdin.write(fr.tobytes())
    p.stdin.close(); p.wait()
    print('wrote', OUTV, nf, 'frames')


if __name__ == '__main__':
    main()
