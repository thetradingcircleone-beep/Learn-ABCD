"""Elly's Rainbow Morning: voice, original music, SFX, mix, lip-sync envelope, subtitles.

Elly has a NEW voice for this scene (not the Episode 2 one): Piper LibriTTS-high,
speaker 396, slowed a little and lifted with formant-preserving pitch shift so she
sounds soft, warm and young rather than chipmunk-bright.
"""
import json, math, os, subprocess, wave, warnings
import numpy as np
import soundfile as sf

warnings.filterwarnings('ignore')
SR = 48000
FPS = 30
DUR = 33.0
HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(HERE, 'build')
VOICE = os.path.join(os.environ.get('KT_VOICES', os.path.join(BUILD, 'voices')), 'en-us-libritts-high.onnx')
SPEAKER = 396
PITCH = 1.22
TEMPO = 0.9

# (start seconds, text, subtitle)  - the scene animation in scene.html is timed to these
LINES = [
    (7.85, 'Mmmm... aaah!', '(Elly stretches) Mmmm… aaah!'),
    (10.0, 'Good morning, everyone! What a beautiful day!', 'Good morning, everyone! What a beautiful day!'),
    (14.9, 'Ooh!', 'Ooh!'),
    (16.0, 'Wow! A beautiful rainbow! I want to see its colours!', 'Wow! A beautiful rainbow! I want to see its colours!'),
]

rng = np.random.default_rng(7)


def tts(text, i):
    from piper import PiperVoice, SynthesisConfig
    out = os.path.join(BUILD, f'line{i}.wav')
    raw = out + '.raw.wav'
    v = tts.v = getattr(tts, 'v', None) or PiperVoice.load(VOICE)
    with wave.open(raw, 'wb') as w:
        v.synthesize_wav(text, w, syn_config=SynthesisConfig(speaker_id=SPEAKER, length_scale=1.08,
                                                             noise_scale=0.6, noise_w_scale=0.8))
    af = (f'rubberband=pitch={PITCH}:tempo={TEMPO}:formant=preserved,highpass=f=110,'
          'equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3500:t=q:w=1.2:g=3,'
          'silenceremove=start_periods=1:start_threshold=-45dB:stop_periods=-1:stop_threshold=-45dB:stop_duration=0.3,'
          f'aresample={SR}')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', raw, '-af', af, '-ac', '1', out], check=True)
    os.remove(raw)
    a, _ = sf.read(out, dtype='float32')
    return a / (np.abs(a).max() + 1e-6) * 0.85


def env(n, a=0.005, r=None):
    t = np.arange(n) / SR
    e = np.minimum(1, t / a)
    return e * np.exp(-t / r) if r else e


def tone(f, d, r=0.6, harm=(1, .5, .25), vib=0):
    n = int(d * SR); t = np.arange(n) / SR
    ph = 2 * np.pi * f * t + (vib * np.sin(2 * np.pi * 5 * t) if vib else 0)
    s = sum(h * np.sin(ph * (k + 1)) for k, h in enumerate(harm))
    return (s * env(n, 0.004, r)).astype(np.float32)


def kalimba(f, d=1.2):
    n = int(d * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t) * np.exp(-t / 0.5) + 0.35 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t / 0.06)
    return (s * env(n, 0.002)).astype(np.float32)


def pad(freqs, d):
    n = int(d * SR); t = np.arange(n) / SR
    s = np.zeros(n)
    for f in freqs:
        for det in (-0.6, 0, 0.7):
            s += np.sin(2 * np.pi * (f + det) * t + rng.uniform(0, 6))
            s += 0.3 * np.sin(4 * np.pi * (f + det) * t)
    e = np.minimum(1, t / 0.8) * np.minimum(1, (d - t) / 0.8)
    return (s * e / (len(freqs) * 3)).astype(np.float32)


def noise(d, lo=None, hi=None):
    from scipy.signal import butter, sosfilt
    n = int(d * SR); x = rng.standard_normal(n)
    if lo and hi:
        x = sosfilt(butter(2, [lo, hi], 'band', fs=SR, output='sos'), x)
    elif hi:
        x = sosfilt(butter(2, hi, 'low', fs=SR, output='sos'), x)
    return x.astype(np.float32)


def add(buf, x, t, g=1.0):
    i = int(t * SR); j = min(len(buf), i + len(x))
    if j > i:
        buf[i:j] += x[:j - i] * g


def midi(m):
    return 440 * 2 ** ((m - 69) / 12)


def music():
    m = np.zeros(int(DUR * SR), np.float32)
    bpm = 92; beat = 60 / bpm; bar = 4 * beat
    chords = [[60, 64, 67], [57, 60, 64], [53, 57, 60], [55, 59, 62]]   # C Am F G
    arp = [0, 1, 2, 1, 2, 1, 0, 2]
    t, k = 0.6, 0
    while t < DUR - 2.5:
        ch = chords[k % 4]
        add(m, pad([midi(n - 12) for n in ch], bar + 0.8), t, 0.10)
        add(m, tone(midi(ch[0] - 24), bar * 0.9, r=1.2, harm=(1, .3)), t, 0.12)
        for j in range(8):
            if t < 3.5 and j % 2:
                continue
            note = ch[arp[j]] + 12 + (12 if (k % 2 and j == 6) else 0)
            add(m, kalimba(midi(note)), t + j * beat / 2, 0.11)
        if t > 9:  # soft shaker once Elly is up
            for j in range(8):
                add(m, noise(0.05, 5000, 11000) * env(int(0.05 * SR), 0.002, 0.015), t + j * beat / 2, 0.05 if j % 2 else 0.03)
        t += bar; k += 1
    # final warm chord + glock tag
    add(m, pad([midi(n) for n in (60, 64, 67, 72)], 3.5), DUR - 3.4, 0.14)
    for j, n in enumerate((72, 76, 79, 84)):
        add(m, kalimba(midi(n), 1.6), DUR - 3.2 + j * 0.13, 0.16)
    return m


def sfx():
    s = np.zeros(int(DUR * SR), np.float32)
    # birdsong throughout (FM chirps), denser at sunrise
    t = 0.2
    while t < DUR - 1:
        base = rng.uniform(2600, 4200)
        for c in range(rng.integers(2, 6)):
            d = rng.uniform(0.05, 0.12); n = int(d * SR); tt = np.arange(n) / SR
            f = base * (1 + 0.35 * np.sin(np.pi * tt / d) * rng.choice([-1, 1]))
            ch = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / d) ** 2
            add(s, ch.astype(np.float32), t + c * rng.uniform(0.09, 0.16), rng.uniform(0.025, 0.06))
        t += rng.uniform(0.5, 1.6) if t < 9 else rng.uniform(1.2, 2.8)
    # jungle air
    add(s, noise(DUR, hi=900) * 0.012, 0)
    # door creak 4.2 + knock-open thunk
    n = int(0.8 * SR); tt = np.arange(n) / SR
    f = 380 + 240 * tt / 0.8 + 30 * np.sin(2 * np.pi * 14 * tt)
    creak = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * env(n, 0.05, 0.5) * (0.5 + 0.5 * np.sin(2 * np.pi * 9 * tt))
    add(s, creak.astype(np.float32), 4.2, 0.03)
    # soft footsteps (walk out, walk away)
    for t0, t1, step in ((5.0, 7.6, 0.36), (23.3, 30.0, 0.36)):
        t = t0
        while t < t1:
            add(s, noise(0.09, hi=500) * env(int(0.09 * SR), 0.003, 0.025), t, 0.16)
            t += step
    # stretch: rising whoosh
    w = noise(1.6, 300, 2500) * np.sin(np.pi * np.arange(int(1.6 * SR)) / (1.6 * SR)); add(s, w, 7.8, 0.03)
    # rainbow reveal: harp-ish glissando + sparkles
    for j, n in enumerate([60, 62, 64, 67, 69, 72, 74, 76, 79, 81, 84, 86, 88, 91]):
        add(s, tone(midi(n), 1.4, r=0.5, harm=(1, .2, .1)), 13.9 + j * 0.07, 0.07)
    for j in range(16):
        add(s, tone(rng.uniform(2500, 5000), 0.3, r=0.08, harm=(1,)), 14.2 + rng.uniform(0, 1.6), 0.04)
    # jumps: boing up + landing pat
    for tj in (20.55, 21.75):
        n = int(0.45 * SR); tt = np.arange(n) / SR
        f = 180 + 520 * tt / 0.45 + 40 * np.sin(2 * np.pi * 22 * tt)
        add(s, (np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.005, 0.25)).astype(np.float32), tj, 0.10)
        add(s, noise(0.12, hi=400) * env(int(0.12 * SR), 0.003, 0.04), tj + 0.62, 0.25)
    return s


def main():
    os.makedirs(BUILD, exist_ok=True)
    voice = np.zeros(int(DUR * SR), np.float32)
    timeline = []
    for i, (t, text, sub) in enumerate(LINES):
        a = tts(text, i)
        add(voice, a, t)
        timeline.append({'t': t, 'dur': round(len(a) / SR, 3), 'text': sub})
        print(f'line {i}: {t:5.2f}s +{len(a) / SR:.2f}s  {text}')
    mus, fx = music(), sfx()
    # duck music under dialogue
    from scipy.ndimage import uniform_filter1d, maximum_filter1d
    lvl = maximum_filter1d(np.abs(voice), int(0.3 * SR))
    lvl = uniform_filter1d((lvl > 0.02).astype(np.float32), int(0.25 * SR))
    mix = voice * 1.0 + mus * (1 - 0.55 * lvl) + fx
    fade = np.minimum(1, np.arange(len(mix)) / (0.8 * SR)) * np.minimum(1, (len(mix) - np.arange(len(mix))) / (1.2 * SR))
    mix *= fade
    mix = np.tanh(mix / np.abs(mix).max() * 1.2) * 0.9
    sf.write(os.path.join(BUILD, 'mix.wav'), mix, SR)
    sf.write(os.path.join(BUILD, 'stem_dialogue.wav'), voice, SR)
    sf.write(os.path.join(BUILD, 'stem_music.wav'), mus, SR)
    sf.write(os.path.join(BUILD, 'stem_sfx.wav'), fx, SR)
    # per-frame mouth envelope for lip sync
    hop = SR // FPS
    nfr = int(DUR * FPS)
    e = np.array([np.sqrt(np.mean(voice[i * hop:(i + 1) * hop] ** 2)) for i in range(nfr)])
    e = np.clip(e / (np.percentile(e[e > 0.01], 90) + 1e-6), 0, 1)
    with open(os.path.join(BUILD, 'timeline.json'), 'w') as f:
        json.dump({'fps': FPS, 'dur': DUR, 'lines': timeline, 'mouth': [round(float(x), 3) for x in e]}, f)
    # subtitles
    def tc(x):
        ms = int(round(x * 1000)); return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'
    with open(os.path.join(HERE, 'elly_rainbow_morning.en.srt'), 'w') as f:
        for i, l in enumerate(timeline):
            f.write(f"{i + 1}\n{tc(l['t'])} --> {tc(l['t'] + l['dur'] + 0.4)}\n{l['text']}\n\n")
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', os.path.join(BUILD, 'mix.wav'),
                    '-b:a', '96k', os.path.join(BUILD, 'mix.mp3')], check=True)


if __name__ == '__main__':
    main()
