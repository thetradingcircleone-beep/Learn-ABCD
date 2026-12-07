"""Render Elly's Rainbow Morning: inject timeline/font/audio into scene.html, capture every
frame in headless Chromium (Playwright, capture.js), encode H.264 + AAC with a soft English subtitle track.

  python3 audio.py              # first: voice, music, sfx, timeline
  python3 render.py stills 2 12 15 21 27   # preview frames -> build/still_*.png
  python3 render.py video       # -> output/Elly_Rainbow_Morning.mp4
  python3 render.py html        # -> output/elly_rainbow_morning.html (single-file player)
"""
import base64, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(HERE, 'build')
OUT = os.path.join(HERE, 'output')
FPS, DUR = 30, 33.0
WORKERS = int(os.environ.get('WORKERS', '4'))


def b64(path):
    return base64.b64encode(open(path, 'rb').read()).decode()


def build_html(embed_audio):
    s = open(os.path.join(HERE, 'scene.html')).read()
    tl = open(os.path.join(BUILD, 'timeline.json')).read()
    s = s.replace('const TL = /*TIMELINE*/null;', f'const TL = {tl};')
    s = s.replace("url('Fredoka.ttf')", f"url(data:font/ttf;base64,{b64(os.path.join(HERE, 'Fredoka.ttf'))})")
    if embed_audio:
        s = s.replace('src="build/mix.mp3"', f'src="data:audio/mpeg;base64,{b64(os.path.join(BUILD, "mix.mp3"))}"')
    return s


def capture(frames, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    html_path = os.path.join(BUILD, 'scene_render.html')
    open(html_path, 'w').write(build_html(False))
    subprocess.run(['node', os.path.join(HERE, 'capture.js'), html_path, out_dir, str(FPS), str(WORKERS),
                    ','.join(map(str, frames))], check=True)


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'video'
    os.makedirs(OUT, exist_ok=True)
    if cmd == 'stills':
        ts = [float(x) for x in sys.argv[2:]] or [2, 6, 8.5, 11, 15, 18, 21, 27, 32]
        capture([int(t * FPS) for t in ts], os.path.join(BUILD, 'stills'))
        print('\n'.join(os.path.join(BUILD, 'stills', f'{int(t * FPS):05d}.jpg') for t in ts))
    elif cmd == 'html':
        open(os.path.join(OUT, 'elly_rainbow_morning.html'), 'w').write(build_html(True))
    elif cmd == 'video':
        fd = os.path.join(BUILD, 'frames')
        capture(list(range(int(DUR * FPS))), fd)
        mp4 = os.path.join(OUT, 'Elly_Rainbow_Morning.mp4')
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', os.path.join(fd, '%05d.jpg'),
                        '-i', os.path.join(BUILD, 'mix.wav'), '-i', os.path.join(HERE, 'elly_rainbow_morning.en.srt'),
                        '-map', '0:v', '-map', '1:a', '-map', '2:s', '-c:v', 'libx264', '-preset', 'slow', '-crf', '18',
                        '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-c:s', 'mov_text', '-metadata:s:s:0', 'language=eng',
                        '-movflags', '+faststart', '-t', str(DUR), mp4], check=True)
        print(mp4)


if __name__ == '__main__':
    main()
