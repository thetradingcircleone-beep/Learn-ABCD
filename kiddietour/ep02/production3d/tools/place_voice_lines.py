#!/usr/bin/env python3
"""Place recorded voice lines on the episode timeline.

Each recording is placed so that its first word starts exactly at the line's
time in generated/lines.csv. This keeps the timing of the 6:54 animatic, so the
shot list, the Blender markers and the subtitles all stay valid.

Inputs : a folder of recordings named L###_<name>.wav  (e.g. L001_elly.wav).
         Chorus lines ("Everyone") are recorded once per character
         (L007_elly.wav ... L007_gigi.wav). A single mixed L007_all.wav also works.
Outputs: <out>/stem_dialogue.wav          all voices (for the edit)
         <out>/stem_<name>.wav            one stem per character
         <out>/placement.csv              where every file was placed (read by kt_lipsync.py)
         <out>/episode02.en.srt           subtitles timed to the real speech
         a report of missing files and lines that are too long

Usage:
    python3 tools/place_voice_lines.py --voices voices/ --out audio_out/
    python3 tools/place_voice_lines.py --voices voices/ --out audio_out/ --fit   # speed up long takes (max 12%)

Needs: Python 3.9+, numpy, and ffmpeg on the PATH.
"""
import argparse, csv, os, subprocess, sys, wave

import numpy as np

SR = 48000
CAST = ['elly', 'rio', 'mia', 'leo', 'gigi']
NAMES = {'elly': 'Elly', 'rio': 'Rio', 'mia': 'Mia', 'leo': 'Leo', 'gigi': 'Gigi', 'all': 'Everyone'}
HERE = os.path.dirname(os.path.abspath(__file__))
LINES = os.path.join(HERE, '..', 'generated', 'lines.csv')
EPISODE_SECONDS = 414.0
GATE_DB = -38.0      # level that counts as "speech has started"
MAX_SPEEDUP = 1.12


def load(path, tempo=1.0):
    """Decode any audio file to mono float32 at 48 kHz with ffmpeg."""
    af = ['-af', f'atempo={tempo:.4f}'] if abs(tempo - 1) > 1e-3 else []
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, *af, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()


def speech_bounds(x):
    """First and last sample above the gate (10 ms windows)."""
    win = SR // 100
    n = len(x) // win
    if n == 0:
        return 0, len(x)
    rms = np.sqrt((x[:n * win].reshape(n, win) ** 2).mean(axis=1) + 1e-12)
    on = np.nonzero(20 * np.log10(rms) > GATE_DB)[0]
    if len(on) == 0:
        return 0, len(x)
    return on[0] * win, min(len(x), (on[-1] + 1) * win)


def write_wav(path, x):
    x = np.clip(x, -1, 1)
    with wave.open(path, 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((x * 32767).astype('<i2').tobytes())


def srt_time(t):
    ms = int(round(t * 1000))
    return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--voices', required=True, help='folder with L###_<name>.wav recordings')
    ap.add_argument('--out', required=True, help='output folder')
    ap.add_argument('--lines', default=LINES)
    ap.add_argument('--fit', action='store_true', help=f'speed up takes that are too long (up to {MAX_SPEEDUP}x)')
    ap.add_argument('--no-speaker-labels', action='store_true', help='subtitles without "Elly: " prefixes')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)

    lines = list(csv.DictReader(open(a.lines, newline='')))
    total = int(EPISODE_SECONDS * SR)
    stems = {c: np.zeros(total, np.float32) for c in CAST}
    placement, subs, missing, long_ = [], [], [], []

    for L in lines:
        lid, who, t0, slot = int(L['line']), L['who'], float(L['t0']), float(L['max_seconds'])
        if who == 'all':
            takes = [(c, os.path.join(a.voices, f'L{lid:03d}_{c}.wav')) for c in CAST]
            takes = [(c, p) for c, p in takes if os.path.exists(p)]
            mixed = os.path.join(a.voices, f'L{lid:03d}_all.wav')
            if not takes and os.path.exists(mixed):
                takes = [(c, mixed) for c in CAST]  # one mixed take drives every mouth
        else:
            p = os.path.join(a.voices, f'L{lid:03d}_{who}.wav')
            takes = [(who, p)] if os.path.exists(p) else []
        if not takes:
            missing.append(f'L{lid:03d}_{who}')
            continue
        ends = []
        shared_mix = who == 'all' and len({p for _, p in takes}) == 1
        for i, (c, path) in enumerate(takes):
            x = load(path)
            s0, s1 = speech_bounds(x)
            tempo = 1.0
            dur = (s1 - s0) / SR
            if dur > slot:
                if a.fit and dur / slot <= MAX_SPEEDUP:
                    tempo = dur / slot
                    x = load(path, tempo)
                    s0, s1 = speech_bounds(x)
                    # save the sped-up take so Rhubarb analyses exactly what is heard
                    os.makedirs(os.path.join(a.out, 'fitted'), exist_ok=True)
                    path = os.path.join(a.out, 'fitted', os.path.basename(path))
                    write_wav(path, x)
                else:
                    long_.append(f'{os.path.basename(path)}: speech {dur:.2f}s, fits {slot:.2f}s '
                                 f'({dur / slot:.0%} of the slot)')
            offset = t0 - s0 / SR  # where sample 0 of the file lands on the episode timeline
            i0 = int(round(offset * SR))
            seg = x[max(0, -i0):]
            i0 = max(0, i0)
            seg = seg[:max(0, total - i0)]
            gain = (1.0 / len(takes)) ** 0.5 if who == 'all' else 1.0  # keep the chorus at a similar loudness
            if not (shared_mix and i > 0):
                stems[c][i0:i0 + len(seg)] += seg * gain
            placement.append(dict(line=lid, who=c, chorus=int(who == 'all'), wav=os.path.abspath(path),
                                  offset_seconds=f'{offset:.4f}', tempo=f'{tempo:.4f}'))
            ends.append(t0 + (s1 - s0) / SR)
        text = L['text'] if a.no_speaker_labels else f'{NAMES[who]}: {L["text"]}'
        subs.append((t0, max(ends) + 0.25, text))

    for c in CAST:
        write_wav(os.path.join(a.out, f'stem_{c}.wav'), stems[c])
    mix = sum(stems.values())
    peak = float(np.abs(mix).max()) or 1.0
    write_wav(os.path.join(a.out, 'stem_dialogue.wav'), mix * min(1.0, 0.89 / peak))

    with open(os.path.join(a.out, 'placement.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['line', 'who', 'chorus', 'wav', 'offset_seconds', 'tempo'])
        w.writeheader()
        w.writerows(placement)

    with open(os.path.join(a.out, 'episode02.en.srt'), 'w', encoding='utf-8') as f:
        for i, (b, e, t) in enumerate(subs, 1):
            nxt = subs[i][0] - 0.05 if i < len(subs) else e
            f.write(f'{i}\n{srt_time(b)} --> {srt_time(min(e, nxt))}\n{t}\n\n')

    print(f'placed {len(placement)} recordings for {len(subs)}/{len(lines)} lines -> {a.out}')
    if missing:
        more = f' ... and {len(missing) - 12} more' if len(missing) > 12 else ''
        print(f'MISSING ({len(missing)}): ' + ', '.join(missing[:12]) + more)
    if long_:
        print('TOO LONG (re-record faster, or run with --fit if within 12%):')
        for m in long_:
            print('  ' + m)
    return 1 if long_ else 0


if __name__ == '__main__':
    sys.exit(main())
