"""Render KiddieTour Ep 02: inline timeline, scripts, font (and audio) into scene.html, capture every
frame in headless Chromium (Playwright, capture.js), encode H.264 + AAC with a soft English subtitle track.

  python3 audio.py                       # first: voice, music, sfx, lip-sync, timeline, subtitles
  python3 render.py stills 5 40 70 ...   # preview frames (global seconds) -> build/stills/
  python3 render.py video                # -> output/KiddieTour_Ep02_Ellys_Rainbow_of_Colours.mp4
  python3 render.py html                 # -> output/kiddietour_ep02.html (single-file player)
"""
import base64, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(HERE, 'build')
OUT = os.path.join(HERE, 'output')
FPS = 30
WORKERS = int(os.environ.get('WORKERS', '4'))
NAME = 'KiddieTour_Ep02_Ellys_Rainbow_of_Colours'


def b64(path):
    return base64.b64encode(open(path, 'rb').read()).decode()


def build_html(embed_audio):
    s = open(os.path.join(HERE, 'scene.html')).read()
    s = s.replace('const TL = /*TIMELINE*/null;', 'const TL = ' + open(os.path.join(BUILD, 'timeline.json')).read() + ';')
    for js in ('elly.js', 'scenes_a.js', 'scenes_b.js'):
        s = s.replace(f'<script src="{js}"></script>', '<script>\n' + open(os.path.join(HERE, js)).read() + '\n</script>')
    s = s.replace("url('Fredoka.ttf')", f"url(data:font/ttf;base64,{b64(os.path.join(HERE, 'Fredoka.ttf'))})")
    if embed_audio:
        s = s.replace('src="build/mix.mp3"', f'src="data:audio/mpeg;base64,{b64(os.path.join(BUILD, "mix.mp3"))}"')
    return s


def capture(frames, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    html_path = os.path.join(BUILD, 'scene_render.html')
    open(html_path, 'w').write(build_html(False))
    lst = os.path.join(BUILD, 'frames.txt')
    open(lst, 'w').write(','.join(map(str, frames)))
    subprocess.run(['node', os.path.join(HERE, 'capture.js'), html_path, out_dir, str(FPS), str(WORKERS), '@' + lst], check=True)


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'video'
    os.makedirs(OUT, exist_ok=True)
    dur = json.load(open(os.path.join(BUILD, 'timeline.json')))['dur']
    if cmd == 'stills':
        ts = [float(x) for x in sys.argv[2:]]
        capture([int(t * FPS) for t in ts], os.path.join(BUILD, 'stills'))
        print('\n'.join(os.path.join(BUILD, 'stills', f'{int(t * FPS):05d}.jpg') for t in ts))
    elif cmd == 'html':
        open(os.path.join(OUT, 'kiddietour_ep02.html'), 'w').write(build_html(True))
    elif cmd == 'video':
        fd = os.path.join(BUILD, 'frames')
        a, b = (int(x) for x in os.environ.get('RANGE', f'0,{int(dur * FPS)}').split(','))
        capture(list(range(a, b)), fd)
        if 'RANGE' in os.environ:
            return
        mp4 = os.path.join(OUT, NAME + '.mp4')
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', os.path.join(fd, '%05d.jpg'),
                        '-i', os.path.join(BUILD, 'mix.wav'), '-i', os.path.join(OUT, 'kiddietour_ep02.en.srt'),
                        '-map', '0:v', '-map', '1:a', '-map', '2:s', '-c:v', 'libx264', '-preset', 'slow', '-crf', os.environ.get('CRF', '24'),
                        '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-c:s', 'mov_text', '-metadata:s:s:0', 'language=eng',
                        '-movflags', '+faststart', '-t', str(dur), mp4], check=True)
        print(mp4, os.path.getsize(mp4) // 1e6, 'MB')


if __name__ == '__main__':
    main()
