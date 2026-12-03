"""Voices (Piper neural TTS + cartoon pitch/formant styling), synthesized SFX,
an original music bed, the master timeline and the final mix."""
import json, os, subprocess, hashlib, math
import numpy as np
import soundfile as sf
from script import SCENES, CAST

SR = 48000
FPS = 30
HERE = os.path.dirname(os.path.abspath(__file__))
VOICE_DIR = os.environ.get('KT_VOICES', os.path.join(HERE, 'build', 'voices'))
BUILD = os.path.join(HERE, 'build')

# model, piper length_scale, pitch factor, gain
VOICES = {
    'elly': ('en-us-amy-low', 1.12, 1.38, 1.0),
    'rio':  ('en-us-ryan-medium', 1.02, 1.50, 1.0),
    'mia':  ('en-us-kathleen-low', 1.08, 1.50, 1.0),
    'leo':  ('en-gb-alan-low', 1.0, 1.55, 1.05),
    'gigi': ('en-us-lessac-medium', 1.15, 1.58, 0.95),
}
GAP = 0.7


def _tts(who, text):
    model, ls, pitch, gain = VOICES[who]
    key = hashlib.md5(f'{who}|{text}|{VOICES[who]}'.encode()).hexdigest()[:12]
    out = os.path.join(BUILD, 'lines', f'{who}_{key}.wav')
    if not os.path.exists(out):
        os.makedirs(os.path.dirname(out), exist_ok=True)
        raw = out + '.raw.wav'
        subprocess.run(['piper', '-m', os.path.join(VOICE_DIR, model + '.onnx'), '-f', raw,
                        '--length_scale', str(ls), '--noise_scale', '0.75', '--noise_w', '0.9'],
                       input=text.encode(), check=True, capture_output=True)
        af = (f'rubberband=pitch={pitch}:tempo=1:formant=shifted,'
              f'highpass=f=90,equalizer=f=3000:t=q:w=1:g=3,'
              f'silenceremove=start_periods=1:start_threshold=-45dB:stop_periods=-1:stop_threshold=-45dB:stop_duration=0.25,'
              f'aresample={SR}')
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', raw, '-af', af, '-ac', '1', out], check=True)
        os.remove(raw)
    a, sr = sf.read(out, dtype='float32')
    a = a / (np.abs(a).max() + 1e-6) * 0.8 * gain
    return a


def voice(who, text):
    if who != 'all':
        return _tts(who, text)
    parts = [_tts(w, text) for w in CAST]
    n = max(len(p) for p in parts) + int(0.08 * SR)
    mix = np.zeros(n, np.float32)
    for i, p in enumerate(parts):
        o = int(i * 0.012 * SR)
        mix[o:o + len(p)] += p * 0.42
    return mix / (np.abs(mix).max() + 1e-6) * 0.85


# ---------------------------------------------------------------- SFX
def _env(n, a=0.005, r=None):
    t = np.arange(n) / SR
    e = np.minimum(1, t / a)
    if r:
        e *= np.exp(-t / r)
    return e


def _noise(n, seed=0):
    return np.random.default_rng(seed).standard_normal(n).astype(np.float32)


def _lp(x, k):
    k = max(1, int(k)); c = np.cumsum(np.insert(x, 0, 0)); y = (c[k:] - c[:-k]) / k
    return np.pad(y, (0, len(x) - len(y)))


def _sweep(f0, f1, dur, shape='sine', curve=1.0):
    n = int(dur * SR); t = np.linspace(0, 1, n)
    f = f0 + (f1 - f0) * t ** curve
    ph = 2 * np.pi * np.cumsum(f) / SR
    if shape == 'saw':
        return (2 * ((ph / (2 * np.pi)) % 1) - 1).astype(np.float32)
    return np.sin(ph).astype(np.float32)


def sfx_bank():
    B = {}
    # Elly trumpet: bright saw with glide + vibrato, nasal band
    n = int(0.95 * SR); t = np.arange(n) / SR
    f = 330 + 230 * np.minimum(1, t / 0.18) + 12 * np.sin(2 * np.pi * 6.5 * t)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = sum(np.sin(k * ph) / k ** 0.8 for k in range(1, 12))
    x = x * np.minimum(1, t / 0.04) * np.clip((0.95 - t) / 0.25, 0, 1)
    B['trumpet'] = (x / np.abs(x).max() * 0.6).astype(np.float32)
    # Leo little roar
    n = int(0.9 * SR); t = np.arange(n) / SR
    g = _sweep(170, 110, 0.9, 'saw') * (0.6 + 0.4 * np.sin(2 * np.pi * 28 * t))
    x = _lp(g + 0.6 * _noise(n, 1), 6) * np.minimum(1, t / 0.08) * np.clip((0.9 - t) / 0.4, 0, 1)
    B['roar'] = (x / np.abs(x).max() * 0.55).astype(np.float32)
    # sparkle / magic
    def ping(freqs, step, dec=0.25, vol=0.25):
        n = int((len(freqs) * step + 0.6) * SR); out = np.zeros(n, np.float32)
        for i, fr in enumerate(freqs):
            m = int(0.6 * SR); tt = np.arange(m) / SR
            s = (np.sin(2 * np.pi * fr * tt) + 0.3 * np.sin(2 * np.pi * fr * 2.01 * tt)) * np.exp(-tt / dec)
            o = int(i * step * SR); out[o:o + m] += s * vol
        return out
    B['sparkle'] = ping([2093, 2637, 3136, 4186, 3520, 4699], 0.045, 0.18)
    B['magic'] = ping([1047, 1319, 1568, 2093, 2637, 3136, 4186, 3136, 4186, 5274], 0.09, 0.4, 0.2)
    B['chime'] = ping([784, 988, 1175, 1568], 0.12, 0.5, 0.3)
    B['logo'] = ping([523, 659, 784, 1047, 1319, 1568, 2093], 0.07, 0.5, 0.25)
    B['ding'] = ping([1568, 2093], 0.06, 0.35, 0.35)
    # pop
    n = int(0.12 * SR)
    B['pop'] = (_sweep(900, 250, 0.12) * _env(n, 0.001, 0.03) * 0.6 + _noise(n, 2) * _env(n, 0.0005, 0.008) * 0.3).astype(np.float32)
    # boing
    n = int(0.5 * SR); t = np.arange(n) / SR
    f = 180 + 420 * (1 - np.exp(-t / 0.08)) + 40 * np.sin(2 * np.pi * 14 * t) * np.exp(-t / 0.2)
    B['boing'] = (np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(n, 0.003, 0.18) * 0.5).astype(np.float32)
    # whoosh
    n = int(0.7 * SR); t = np.arange(n) / SR
    w = _noise(n, 3); w = _lp(w, 3) - _lp(w, 25)
    B['whoosh'] = (w * np.sin(np.pi * t / 0.7) ** 2 * 0.9).astype(np.float32)
    # splash
    n = int(0.9 * SR); x = _lp(_noise(n, 4), 2) * _env(n, 0.005, 0.25) * 0.5
    rng = np.random.default_rng(5)
    for _ in range(9):
        o = rng.integers(0, int(0.6 * SR)); b = _sweep(rng.uniform(600, 1200), rng.uniform(1500, 2500), 0.05) * 0.2
        x[o:o + len(b)] += b * _env(len(b), 0.002, 0.02)
    B['splash'] = x.astype(np.float32)
    # birds
    n = int(1.6 * SR); x = np.zeros(n, np.float32)
    for i, o in enumerate([0.0, 0.18, 0.32, 0.8, 0.95]):
        c = _sweep(2800 + 200 * i, 4200, 0.09, curve=0.5) * _env(int(0.09 * SR), 0.005, 0.05) * 0.18
        s = int(o * SR); x[s:s + len(c)] += c
    B['birds'] = x
    # ribbit
    n = int(0.22 * SR); t = np.arange(n) / SR
    r = _sweep(240, 160, 0.22, 'saw') * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 45 * t))) * _env(n, 0.005, 0.1)
    r = _lp(r, 5) * 0.45; x = np.zeros(int(0.6 * SR), np.float32); x[:n] += r; x[int(0.3 * SR):int(0.3 * SR) + n] += r
    B['ribbit'] = x
    # vroom
    n = int(1.2 * SR); t = np.arange(n) / SR
    f = 70 + 90 * np.sin(np.pi * t / 1.2)
    x = _lp(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.3 + 0.2 * _noise(n, 6), 12)
    B['vroom'] = (x * np.sin(np.pi * t / 1.2) * 0.8).astype(np.float32)
    # cheer: claps + ta-da chord
    n = int(1.8 * SR); x = np.zeros(n, np.float32); rng = np.random.default_rng(7)
    for _ in range(40):
        o = rng.integers(0, int(1.5 * SR)); m = int(0.03 * SR)
        x[o:o + m] += (_lp(_noise(m, int(o)), 2) * _env(m, 0.0005, 0.006) * 0.35)[:len(x[o:o + m])]
    t = np.arange(n) / SR
    for fr in (523, 659, 784, 1047):
        x += np.sin(2 * np.pi * fr * t) * np.exp(-t / 0.6) * 0.07 * np.minimum(1, t / 0.01)
    B['cheer'] = x
    # tick for countdown
    n = int(0.06 * SR); B['tick'] = (np.sin(2 * np.pi * 1400 * np.arange(n) / SR) * _env(n, 0.001, 0.012) * 0.35).astype(np.float32)
    return B


# ---------------------------------------------------------------- music
NOTE = lambda m: 440 * 2 ** ((m - 69) / 12)


def music(total, bpm=116):
    beat = 60 / bpm; bar = 4 * beat
    n = int(total * SR) + SR; out = np.zeros(n, np.float32)
    prog = [(60, [0, 4, 7]), (67, [0, 4, 7]), (69, [0, 3, 7]), (65, [0, 4, 7])]  # C G Am F
    mel_patterns = [
        [76, None, 79, 76, 74, None, 72, None], [74, None, 74, 76, 79, None, 74, None],
        [72, None, 76, 72, 69, None, 72, None], [72, 74, 76, None, 77, 76, 74, None],
        [79, None, 81, 79, 76, None, 74, None], [74, 76, 79, None, 83, None, 79, None],
        [81, None, 79, 76, 72, None, 76, None], [77, 76, 74, 72, 74, None, None, None]]

    def tone(f, dur, kind, vol):
        m = int(dur * SR); t = np.arange(m) / SR
        if kind == 'pluck':
            s = sum(np.sin(2 * np.pi * f * k * t) * (0.5 ** (k - 1)) for k in (1, 2, 3)) * np.exp(-t / 0.35)
        elif kind == 'marimba':
            s = (np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t / 0.05)) * np.exp(-t / 0.28)
        elif kind == 'bass':
            s = (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 2 * t)) * np.exp(-t / 0.5)
        else:
            s = np.sin(2 * np.pi * f * t)
        return (s * np.minimum(1, t / 0.004) * vol).astype(np.float32)

    def put(s, t0):
        o = int(t0 * SR)
        if o >= n:
            return
        m = min(len(s), n - o); out[o:o + m] += s[:m]

    kick = tone(1, 0.25, 'x', 0)
    kt = np.arange(int(0.25 * SR)) / SR
    kick = (np.sin(2 * np.pi * (55 + 90 * np.exp(-kt / 0.03)) * kt) * np.exp(-kt / 0.12) * 0.35).astype(np.float32)
    ht = int(0.05 * SR)
    hat = (_noise(ht, 9) - _lp(_noise(ht, 9), 3)) * np.exp(-np.arange(ht) / SR / 0.012) * 0.06
    shaker = (_noise(int(0.08 * SR), 10) - _lp(_noise(int(0.08 * SR), 10), 2)) * 0.025

    nb = int(total / bar) + 2
    for b in range(nb):
        t0 = b * bar; root, ch = prog[b % 4]
        put(tone(NOTE(root - 24), bar * 0.45, 'bass', 0.22), t0)
        put(tone(NOTE(root - 24 + 7), bar * 0.45, 'bass', 0.16), t0 + 2 * beat)
        for k in range(4):
            for iv in ch:
                put(tone(NOTE(root + iv), beat * 0.9, 'pluck', 0.045), t0 + k * beat + (beat / 2 if k % 2 else 0))
            put(kick, t0 + k * beat) if k in (0, 2) else None
            put(hat, t0 + k * beat + beat / 2)
            put(shaker, t0 + k * beat + beat * 0.75)
        if b % 16 >= 4:  # melody enters after intro bars
            pat = mel_patterns[(b // 1) % 8]
            for i, m in enumerate(pat):
                if m is not None:
                    put(tone(NOTE(m), beat * 0.9, 'marimba', 0.11), t0 + i * beat / 2)
    return out


# ---------------------------------------------------------------- timeline
def build_timeline():
    sfx = sfx_bank()
    t = 1.0
    lines, events, sfx_ev, scenes, pauses = [], [], [], [], []
    clips = []
    for sc in SCENES:
        s0 = t
        for b in sc['beats']:
            k = b[0]
            if k == 'L':
                who, text = b[1], b[2]
                tts = b[3] if len(b) > 3 else text
                a = voice(who, tts)
                d = len(a) / SR
                env = []
                for f in range(int(math.ceil(d * FPS))):
                    seg = a[int(f * SR / FPS):int((f + 1) * SR / FPS)]
                    env.append(float(np.sqrt(np.mean(seg ** 2))) if len(seg) else 0.0)
                mx = max(env) or 1
                lines.append(dict(who=who, text=text, t0=round(t, 3), t1=round(t + d, 3), scene=sc['id'],
                                  env=[round(e / mx, 3) for e in env]))
                clips.append((t, a))
                t += d + GAP
            elif k == 'W':
                t += b[1]
            elif k == 'Q':
                pauses.append(dict(t0=round(t, 3), t1=round(t + b[1], 3), scene=sc['id']))
                for i in range(int(b[1])):
                    sfx_ev.append(dict(t=round(t + i, 3), name='tick'))
                t += b[1] + 0.2
            elif k == 'E':
                events.append(dict(t=round(t, 3), name=b[1], args=list(b[2:]), scene=sc['id']))
            elif k == 'S':
                sfx_ev.append(dict(t=round(t, 3), name=b[1]))
        scenes.append(dict(id=sc['id'], bg=sc['bg'], t0=round(s0, 3), t1=round(t, 3)))
    total = t + 0.5
    scenes[0]['t0'] = 0.0
    scenes[-1]['t1'] = round(total, 3)
    TL = dict(total=round(total, 3), fps=FPS, lines=lines, events=events, sfx=sfx_ev, scenes=scenes, pauses=pauses)
    os.makedirs(BUILD, exist_ok=True)
    json.dump(TL, open(os.path.join(BUILD, 'timeline.json'), 'w'), indent=1)

    # ---- mix
    n = int(total * SR) + SR
    dia = np.zeros(n, np.float32)
    for t0, a in clips:
        o = int(t0 * SR); dia[o:o + len(a)] += a
    fx = np.zeros(n, np.float32)
    for e in sfx_ev:
        s = sfx[e['name']]; o = int(e['t'] * SR); m = min(len(s), n - o); fx[o:o + m] += s[:m] * 0.7
    mus = music(total)[:n]
    # duck the music under dialogue (smoothed envelope)
    act = _lp(np.abs(dia), 2400)
    duck = np.clip(act * 25, 0, 1)
    duck = _lp(duck, 9600)
    gain = 0.42 - 0.26 * np.clip(duck * 1.6, 0, 1)
    fade = np.ones(n, np.float32); fo = int(4 * SR); fade[-fo:] = np.linspace(1, 0, fo)
    fade[:int(0.5 * SR)] = np.linspace(0, 1, int(0.5 * SR))
    mixd = dia * 1.0 + fx * 0.8 + mus * gain * fade
    mixd = np.tanh(mixd * 1.1) * 0.92
    wav = os.path.join(BUILD, 'mix.wav')
    sf.write(wav, mixd, SR, subtype='PCM_16')
    sf.write(os.path.join(BUILD, 'stem_dialogue.wav'), dia, SR, subtype='PCM_16')
    sf.write(os.path.join(BUILD, 'stem_music.wav'), mus * 0.5, SR, subtype='PCM_16')
    sf.write(os.path.join(BUILD, 'stem_sfx.wav'), fx * 0.7, SR, subtype='PCM_16')
    return TL


def srt(TL, path):
    def ts(x):
        h = int(x // 3600); m = int(x % 3600 // 60); s = x % 60
        return f'{h:02d}:{m:02d}:{int(s):02d},{int(round((s - int(s)) * 1000)):03d}'.replace(',1000', ',999')
    from script import NAMES
    with open(path, 'w') as f:
        for i, L in enumerate(TL['lines'], 1):
            f.write(f"{i}\n{ts(L['t0'])} --> {ts(L['t1'] + 0.25)}\n{NAMES[L['who']]}: {L['text']}\n\n")


if __name__ == '__main__':
    TL = build_timeline()
    srt(TL, os.path.join(BUILD, 'episode02.en.srt'))
    print('total %.1fs  lines %d' % (TL['total'], len(TL['lines'])))
    for s in TL['scenes']:
        print(s['id'], s['t0'], s['t1'], round(s['t1'] - s['t0'], 1))
