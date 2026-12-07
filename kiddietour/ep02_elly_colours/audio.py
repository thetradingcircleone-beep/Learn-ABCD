"""KiddieTour Episode 02 - Elly's Rainbow of Colours: voice, original music, SFX, mix,
lip-sync envelope, scene timeline and subtitles.

Everything is timed from SCENES (durations) and LINES (scene-local start times).
scene.js reads build/timeline.json, so the animation always matches the audio.

Elly's voice: Piper LibriTTS-high speaker 396, slowed a little and lifted with
formant-preserving pitch shift (the same voice identity in every scene).
Capitalised words are spoken letter by letter by the TTS front end, so the spoken
text is lower-case; only subtitles and on-screen words use capitals.
"""
import json, os, subprocess, wave, warnings
import numpy as np
import soundfile as sf

warnings.filterwarnings('ignore')
SR = 48000
FPS = 30
BPM = 104
BEAT = 60 / BPM
HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(HERE, 'build')
VOICE = os.path.join(os.environ.get('KT_VOICES', os.path.join(BUILD, 'voices')), 'en-us-libritts-high.onnx')
SPEAKER, PITCH, TEMPO = 396, 1.22, 0.9

# (id, duration seconds, title)
SCENES = [
    ('morning', 25, 'Good Morning, Rainbow!'),
    ('red', 27, 'RED - the apple'),
    ('yellow', 21, 'YELLOW - the sunflowers'),
    ('blue', 19, 'BLUE - the butterfly'),
    ('green', 19, 'GREEN - the forest'),
    ('orange', 13, 'ORANGE - the orange'),
    ('purple', 12, 'PURPLE - the lavender'),
    ('pink', 11, 'PINK - the butterflies'),
    ('rainbow', 31, 'All the colours!'),
    ('bye', 24, 'Bye-bye!'),
]
START = {}
_t = 0.0
for sid, d, _ in SCENES:
    START[sid] = _t; _t += d
DUR = _t

# (scene, local start, spoken text, subtitle, pitch multiplier)
LINES = [
    ('morning', 7.8, 'Mmmm... aaah!', '(stretch) Mmmm… aaah!', 1),
    ('morning', 9.8, 'Good morning, everyone! What a beautiful day!', 'Good morning, everyone! What a beautiful day!', 1),
    ('morning', 14.2, 'Ooh!', 'Ooh!', 1),
    ('morning', 15.3, 'Wow! A beautiful rainbow! I want to see its colours!', 'Wow! A beautiful rainbow! I want to see its colours!', 1),
    ('morning', 19.9, 'Yippee!', 'Yippee!', 1),

    ('red', 3.9, 'Look!', 'Look!', 1),
    ('red', 4.7, 'What is this?', 'What is this?', 1),
    ('red', 8.2, 'It is an apple!', 'It is an APPLE!', 1),
    ('red', 9.7, 'And its colour is red!', 'And its colour is RED!', 1),
    ('red', 11.9, 'R!', 'R…', 1),
    ('red', 12.7, 'E!', 'E…', 1),
    ('red', 13.5, 'D!', 'D…', 1),
    ('red', 14.3, 'Red!', 'RED!', 1),
    ('red', 20.6, 'Can you say red?', 'Can you say RED?', 1),
    ('red', 25.4, 'Yay! Red!', 'Yay! RED!', 1),

    ('yellow', 1.8, 'Wow! Beautiful flowers!', 'Wow! Beautiful flowers!', 1),
    ('yellow', 4.2, 'Yellow! Yellow is the colour of the sunflower!', 'Yellow! Yellow is the colour of the sunflower!', 1),
    ('yellow', 14.0, 'Everybody say yellow!', 'Everybody say YELLOW!', 1),
    ('yellow', 19.0, 'Yellow!', 'YELLOW!', 1),

    ('blue', 2.6, 'Hello, little butterfly!', 'Hello, little butterfly!', 1),
    ('blue', 4.8, 'You are blue! Just like me!', 'You are BLUE! Just like me!', 1),
    ('blue', 8.6, 'Hee hee hee!', 'Hee hee hee!', 1),
    # sung: each word pitched to a little tune (E G A C)
    ('blue', 10.4, 'Blue,', '♪ Blue, blue, beautiful blue! ♪', 1.0),
    ('blue', 11.1, 'blue,', None, 1.122),
    ('blue', 11.8, 'beautiful', None, 1.26),
    ('blue', 12.9, 'blue!', None, 1.335),

    ('green', 2.6, 'Look at the trees!', 'Look at the trees!', 1),
    ('green', 4.4, 'The grass is green!', 'The grass is GREEN!', 1),
    ('green', 6.3, 'Green leaves, green grass, green trees!', 'Green leaves, green grass, green trees!', 1),
    ('green', 9.8, 'Wheee!', 'Wheee!', 1),

    ('orange', 4.4, 'Wow! An orange!', 'Wow! An ORANGE!', 1),
    ('orange', 6.8, 'Its colour is orange!', 'Its colour is ORANGE!', 1),

    ('purple', 1.8, 'Mmmm!', 'Mmmm!', 1),
    ('purple', 3.8, 'Look at these beautiful purple flowers!', 'Look at these beautiful PURPLE flowers!', 1),

    ('pink', 3.0, 'And these pretty pink butterflies!', 'And these pretty PINK butterflies!', 1),

    ('rainbow', 3.6, 'Wow! I found all the colours!', 'Wow! I found all the colours!', 1),
    ('rainbow', 6.4, "Let's say all the colours together!", "Let's say all the colours together!", 1),
    ('rainbow', 9.6, 'Red!', 'RED!', 1),
    ('rainbow', 11.3, 'Orange!', 'ORANGE!', 1),
    ('rainbow', 13.0, 'Yellow!', 'YELLOW!', 1),
    ('rainbow', 14.7, 'Green!', 'GREEN!', 1),
    ('rainbow', 16.4, 'Blue!', 'BLUE!', 1),
    ('rainbow', 18.1, 'Purple!', 'PURPLE!', 1),
    ('rainbow', 19.8, 'Pink!', 'PINK!', 1),
    ('rainbow', 22.0, 'Amazing! You are all superstars!', 'Amazing! You are all superstars!', 1),

    ('bye', 1.5, 'Today we learned so many beautiful colours!', 'Today we learned so many beautiful colours!', 1),
    ('bye', 5.2, 'Learning is fun when we learn together!', 'Learning is fun when we learn together!', 1),
    ('bye', 9.4, 'Bye-bye, my little friends!', 'Bye-bye, my little friends!', 1),
    ('bye', 11.7, 'See you in the next Kiddie Tour adventure!', 'See you in the next KiddieTour adventure!', 1),
]

# drum/dance sections (scene, local start, local end) and quiet "your turn" waits
DANCE = [('red', 15.2, 20.2), ('yellow', 8.2, 13.6), ('green', 9.6, 15.4), ('rainbow', 21.6, 29.0), ('bye', 0.0, 9.0)]
QUIET = [('red', 21.9, 25.4), ('yellow', 15.7, 19.0)]
G = lambda s, t: START[s] + t

rng = np.random.default_rng(9)


def tts(text, i, pitch=1.0):
    from piper import PiperVoice, SynthesisConfig
    out = os.path.join(BUILD, f'line{i:02d}.wav')
    raw = out + '.raw.wav'
    v = tts.v = getattr(tts, 'v', None) or PiperVoice.load(VOICE)
    with wave.open(raw, 'wb') as w:
        v.synthesize_wav(text, w, syn_config=SynthesisConfig(speaker_id=SPEAKER, length_scale=1.08,
                                                             noise_scale=0.6, noise_w_scale=0.8))
    tempo = TEMPO * (0.85 if pitch != 1 else 1)     # sung words are held a little longer
    af = (f'rubberband=pitch={PITCH * pitch}:tempo={tempo}:formant=preserved,highpass=f=110,'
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


def tone(f, d, r=0.6, harm=(1, .5, .25)):
    n = int(d * SR); t = np.arange(n) / SR
    ph = 2 * np.pi * f * t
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
    if j > i and i >= 0:
        buf[i:j] += x[:j - i] * g


def midi(m):
    return 440 * 2 ** ((m - 69) / 12)


def kick():
    n = int(0.25 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * (50 + 90 * np.exp(-t / 0.03)) * t) * np.exp(-t / 0.12)).astype(np.float32)


def ding(f, d=0.9):
    return tone(f, d, r=0.35, harm=(1, .25, .12))


def inside(t, spans):
    return any(G(s, a) <= t < G(s, b) for s, a, b in spans)


def music():
    m = np.zeros(int(DUR * SR), np.float32)
    bar = 4 * BEAT
    prog = [[60, 64, 67], [65, 69, 72], [57, 60, 64], [55, 59, 62]]   # C F Am G
    melody = [[76, 79, 81, 79], [77, 81, 84, 81], [76, 72, 76, 79], [74, 79, 77, 74]]
    t, k = 0.0, 0
    while t < DUR - 1.0:
        ch = prog[k % 4]
        dance = inside(t + 0.1, DANCE)
        quiet = inside(t + bar / 2, QUIET)
        g = 0.5 if quiet else 1.0
        add(m, pad([midi(n - 12) for n in ch], bar + 0.6), t, 0.08 * g)
        for j in range(4):
            add(m, tone(midi(ch[0] - 24 + (7 if j % 2 else 0)), BEAT * 0.8, r=0.25, harm=(1, .4)), t + j * BEAT, (0.16 if dance else 0.10) * g)
        for j in range(8):
            add(m, kalimba(midi(ch[[0, 1, 2, 1, 0, 2, 1, 2][j]] + 12)), t + j * BEAT / 2, (0.12 if dance else 0.085) * g)
        if dance:
            for j in range(4):
                add(m, kick(), t + j * BEAT, 0.35)
                if j % 2:
                    add(m, noise(0.15, 1200, 6000) * env(int(0.15 * SR), 0.002, 0.06), t + j * BEAT, 0.12)
                for h in range(2):
                    add(m, noise(0.04, 7000, 12000) * env(int(0.04 * SR), 0.001, 0.012), t + j * BEAT + h * BEAT / 2, 0.05)
            for j, n in enumerate(melody[k % 4]):
                add(m, kalimba(midi(n), 0.8), t + j * BEAT + BEAT / 2, 0.10)
        elif not quiet:
            for j in range(8):
                add(m, noise(0.05, 5000, 11000) * env(int(0.05 * SR), 0.002, 0.015), t + j * BEAT / 2, 0.025)
        t += bar; k += 1
    add(m, pad([midi(n) for n in (60, 64, 67, 72)], 4.0), DUR - 4.2, 0.12)
    return m


def birds(s, t0, t1, dense=1.0):
    t = t0
    while t < t1:
        base = rng.uniform(2600, 4200)
        for c in range(rng.integers(2, 5)):
            d = rng.uniform(0.05, 0.12); n = int(d * SR); tt = np.arange(n) / SR
            f = base * (1 + 0.35 * np.sin(np.pi * tt / d) * rng.choice([-1, 1]))
            add(s, (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / d) ** 2).astype(np.float32),
                t + c * rng.uniform(0.09, 0.16), rng.uniform(0.02, 0.045))
        t += rng.uniform(0.7, 2.6) / dense


def steps(s, t0, t1, step=0.36):
    t = t0
    while t < t1:
        add(s, noise(0.09, hi=500) * env(int(0.09 * SR), 0.003, 0.025), t, 0.15); t += step


def boing(s, t, land=0.6):
    n = int(0.45 * SR); tt = np.arange(n) / SR
    f = 180 + 520 * tt / 0.45 + 40 * np.sin(2 * np.pi * 22 * tt)
    add(s, (np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.005, 0.25)).astype(np.float32), t, 0.09)
    add(s, noise(0.12, hi=400) * env(int(0.12 * SR), 0.003, 0.04), t + land, 0.22)


def gliss(s, t, g=0.07):
    for j, n in enumerate([60, 62, 64, 67, 69, 72, 74, 76, 79, 81, 84, 86, 88, 91]):
        add(s, tone(midi(n), 1.4, r=0.5, harm=(1, .2, .1)), t + j * 0.07, g)
    for j in range(16):
        add(s, tone(rng.uniform(2500, 5000), 0.3, r=0.08, harm=(1,)), t + 0.3 + rng.uniform(0, 1.6), 0.04)


def word_pop(s, t, notes=(79, 84, 88)):
    for j, n in enumerate(notes):
        add(s, ding(midi(n), 1.2), t + j * 0.07, 0.07)
    add(s, noise(0.06, 800, 4000) * env(int(0.06 * SR), 0.001, 0.02), t, 0.08)


def bloop(s, t):
    n = int(0.25 * SR); tt = np.arange(n) / SR
    add(s, (np.sin(2 * np.pi * np.cumsum(300 + 900 * tt / 0.25) / SR) * env(n, 0.003, 0.09)).astype(np.float32), t, 0.18)


def whoosh(s, t, d=0.9, g=0.05):
    add(s, noise(d, 400, 3000) * np.sin(np.pi * np.arange(int(d * SR)) / (d * SR)), t, g)


def clap(s, t):
    add(s, noise(0.08, 900, 5000) * env(int(0.08 * SR), 0.001, 0.02), t, 0.22)


def ticktock(s, t0, t1):
    t = t0
    while t < t1:
        add(s, tone(1800 if int((t - t0) / 0.5) % 2 else 1400, 0.05, r=0.012, harm=(1,)), t, 0.06); t += 0.5


def shimmer(s, t0, t1, g=0.03):
    t = t0
    while t < t1:
        add(s, tone(rng.uniform(3000, 5600), 0.3, r=0.07, harm=(1,)), t, g); t += rng.uniform(0.15, 0.4)


def sfx():
    s = np.zeros(int(DUR * SR), np.float32)
    add(s, noise(DUR, hi=900) * 0.008, 0)                    # soft outdoor air bed
    # transitions: whoosh + sparkle into every scene
    for sid, _, _ in SCENES[1:]:
        whoosh(s, G(sid, -0.35), 1.0, 0.05); shimmer(s, G(sid, -0.2), G(sid, 0.7), 0.03)
    # 1 morning
    birds(s, G('morning', 0.3), G('morning', 25), 1.6)
    n = int(0.8 * SR); tt = np.arange(n) / SR
    f = 380 + 240 * tt / 0.8 + 30 * np.sin(2 * np.pi * 14 * tt)
    add(s, (np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * env(n, 0.05, 0.5) * (0.5 + 0.5 * np.sin(2 * np.pi * 9 * tt))).astype(np.float32), G('morning', 4.0), 0.03)
    steps(s, G('morning', 5.0), G('morning', 7.4)); whoosh(s, G('morning', 7.6), 1.6, 0.03)
    gliss(s, G('morning', 13.5))
    boing(s, G('morning', 19.9)); boing(s, G('morning', 21.0))
    steps(s, G('morning', 21.8), G('morning', 25))
    # 2 red
    birds(s, G('red', 0), G('red', 27))
    steps(s, G('red', 0.1), G('red', 3.5)); shimmer(s, G('red', 2.4), G('red', 5.8), 0.03)
    bloop(s, G('red', 6.9)); whoosh(s, G('red', 7.0), 0.8, 0.04); word_pop(s, G('red', 8.4), (79,))
    for tt0, nn in ((11.95, 72), (12.75, 76), (13.55, 79)):
        add(s, ding(midi(nn)), G('red', tt0), 0.12)
    word_pop(s, G('red', 14.35), (72, 76, 79, 84))
    word_pop(s, G('red', 21.9)); ticktock(s, G('red', 22.6), G('red', 25.2)); word_pop(s, G('red', 25.4), (84, 88, 91))
    # 3 yellow
    birds(s, G('yellow', 0), G('yellow', 21), 0.8); word_pop(s, G('yellow', 6.0), (79,))
    for b in range(6):
        whoosh(s, G('yellow', 8.4 + b * 0.9), 0.4, 0.03)                        # ear flaps
    word_pop(s, G('yellow', 15.7)); ticktock(s, G('yellow', 16.4), G('yellow', 18.8)); word_pop(s, G('yellow', 19.0), (84, 88, 91))
    # 4 blue: river babble, butterfly shimmer, landing chime, sung tune backing
    from scipy.signal import butter, sosfilt
    river = noise(19, 300, 2500) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.7 * np.arange(int(19 * SR)) / SR))
    for j in range(40):
        add(river, tone(rng.uniform(600, 1400), 0.08, r=0.03, harm=(1,)), rng.uniform(0, 18.8), 0.25)
    add(s, river, G('blue', 0), 0.028)
    shimmer(s, G('blue', 0.2), G('blue', 7.2), 0.02); word_pop(s, G('blue', 7.9), (84, 88)); word_pop(s, G('blue', 10.4), (76, 79, 84))
    for tt0, nn in ((10.4, 64), (11.1, 67), (11.8, 69), (12.9, 72)):
        add(s, kalimba(midi(nn + 12), 1.0), G('blue', tt0), 0.08)
    shimmer(s, G('blue', 14.0), G('blue', 16.5), 0.03)
    # 5 green
    birds(s, G('green', 0), G('green', 19)); steps(s, G('green', 0.1), G('green', 2.4))
    for b in range(5):
        add(s, noise(0.6, 1500, 7000) * np.sin(np.pi * np.arange(int(0.6 * SR)) / (0.6 * SR)), G('green', 0.5 + b * 3.6), 0.02)  # leaves rustle
    word_pop(s, G('green', 9.1)); whoosh(s, G('green', 9.7), 1.4, 0.06)
    for r in range(4):
        add(s, noise(0.5, 1200, 6000) * np.sin(np.pi * np.arange(int(0.5 * SR)) / (0.5 * SR)), G('green', 11.7 + r * 0.95), 0.05)  # rolling in grass
    boing(s, G('green', 15.5), 0.5)
    # 6 orange
    birds(s, G('orange', 0), G('orange', 13)); steps(s, G('orange', 0.1), G('orange', 2.0))
    bloop(s, G('orange', 3.4)); word_pop(s, G('orange', 8.5)); boing(s, G('orange', 9.2), 0.5)
    # 7 purple
    birds(s, G('purple', 0), G('purple', 12), 0.6)
    add(s, noise(1.0, 2000, 6000) * np.sin(np.pi * np.arange(int(1.0 * SR)) / SR), G('purple', 1.3), 0.03)   # sniff
    word_pop(s, G('purple', 7.0))
    # 8 pink
    shimmer(s, G('pink', 0.0), G('pink', 3.0), 0.03)
    for b in range(8):
        clap(s, G('pink', 2.6 + b * BEAT / 1.5))
    word_pop(s, G('pink', 5.4))
    # 9 rainbow finale
    gliss(s, G('rainbow', 0.2), 0.09); shimmer(s, G('rainbow', 0.5), G('rainbow', 9.0), 0.03)
    boing(s, G('rainbow', 3.2))
    for i, tt0 in enumerate([9.6, 11.3, 13.0, 14.7, 16.4, 18.1, 19.8]):
        add(s, ding(midi([72, 74, 76, 77, 79, 81, 84][i]), 1.2), G('rainbow', tt0), 0.12)
    for b in range(10):
        clap(s, G('rainbow', 21.6 + b * BEAT / 1.5))
    for j, nn in enumerate([72, 76, 79, 84, 88]):
        add(s, ding(midi(nn), 1.6), G('rainbow', 24.9) + j * 0.06, 0.09)                   # ta-da
    shimmer(s, G('rainbow', 24.9), G('rainbow', 29.5), 0.035)
    # 10 bye
    birds(s, G('bye', 0), G('bye', 24)); shimmer(s, G('bye', 18.4), G('bye', 21.0), 0.03); word_pop(s, G('bye', 18.6), (72, 76, 79, 84))
    return s


def main():
    os.makedirs(BUILD, exist_ok=True)
    voice = np.zeros(int(DUR * SR), np.float32)
    lines, subs = [], []
    for i, (sid, lt, text, sub, pitch) in enumerate(LINES):
        a = tts(text, i, pitch)
        t = G(sid, lt)
        add(voice, a, t)
        lines.append({'scene': sid, 't': round(t, 3), 'local': lt, 'dur': round(len(a) / SR, 3), 'text': sub or ''})
        if sub:
            subs.append([t, t + len(a) / SR, sub])
        else:
            subs[-1][1] = t + len(a) / SR
        print(f'{sid:8s} {lt:5.2f}s +{len(a) / SR:.2f}s  {text}')
    # overlap check within a scene
    for a, b in zip(lines, lines[1:]):
        if a['scene'] == b['scene'] and a['t'] + a['dur'] > b['t'] + 0.02:
            print(f"!! overlap: '{a['text']}' runs into '{b['text']}' by {a['t'] + a['dur'] - b['t']:.2f}s")
    mus, fx = music(), sfx()
    from scipy.ndimage import uniform_filter1d, maximum_filter1d
    lvl = maximum_filter1d(np.abs(voice), int(0.3 * SR))
    lvl = uniform_filter1d((lvl > 0.02).astype(np.float32), int(0.25 * SR))
    mix = voice * 1.0 + mus * (1 - 0.55 * lvl) + fx
    idx = np.arange(len(mix))
    mix *= np.minimum(1, idx / (0.8 * SR)) * np.minimum(1, (len(mix) - idx) / (1.5 * SR))
    mix = np.tanh(mix / np.abs(mix).max() * 1.2) * 0.9
    sf.write(os.path.join(BUILD, 'mix.wav'), mix, SR)
    sf.write(os.path.join(BUILD, 'stem_dialogue.wav'), voice, SR)
    sf.write(os.path.join(BUILD, 'stem_music.wav'), mus, SR)
    sf.write(os.path.join(BUILD, 'stem_sfx.wav'), fx, SR)
    hop = SR // FPS
    nfr = int(DUR * FPS)
    e = np.array([np.sqrt(np.mean(voice[i * hop:(i + 1) * hop] ** 2)) for i in range(nfr)])
    e = np.clip(e / (np.percentile(e[e > 0.01], 90) + 1e-6), 0, 1)
    with open(os.path.join(BUILD, 'timeline.json'), 'w') as f:
        json.dump({'fps': FPS, 'dur': DUR, 'bpm': BPM,
                   'scenes': [{'id': sid, 'start': START[sid], 'dur': d, 'title': ti} for sid, d, ti in SCENES],
                   'lines': lines, 'mouth': [round(float(x), 3) for x in e]}, f)

    def tc(x):
        ms = int(round(x * 1000)); return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'
    with open(os.path.join(HERE, 'output', 'kiddietour_ep02.en.srt'), 'w') as f:
        for i, (a, b, txt) in enumerate(subs):
            f.write(f"{i + 1}\n{tc(a)} --> {tc(b + 0.4)}\n{txt}\n\n")
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', os.path.join(BUILD, 'mix.wav'),
                    '-b:a', '128k', os.path.join(BUILD, 'mix.mp3')], check=True)
    print(f'total {DUR:.1f}s')


if __name__ == '__main__':
    main()
