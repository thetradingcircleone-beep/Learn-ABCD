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

"""Elly Finds RED (the apple scene): voice, original music, SFX, mix, lip-sync envelope, subtitles.

Elly keeps the NEW voice introduced in "Elly's Rainbow Morning" (not the Episode 2 voice):
Piper LibriTTS-high speaker 396, slowed a little, formant-preserving pitch lift.
Note: capitalised words such as "RED" are spoken as letters by the TTS front end, so the
spoken text is lower-case and only the subtitles/on-screen text use capitals.
"""
import json, math, os, subprocess, wave, warnings
import numpy as np
import soundfile as sf

warnings.filterwarnings('ignore')
SR = 48000
FPS = 30
DUR = 31.5
BPM = 112
HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(HERE, 'build')
VOICE = os.path.join(os.environ.get('KT_VOICES', os.path.join(BUILD, 'voices')), 'en-us-libritts-high.onnx')
SPEAKER = 396
PITCH = 1.22
TEMPO = 0.9

# (start seconds, spoken text, subtitle) - scene.html is timed to these starts
LINES = [
    (4.7, 'Look!', 'Look!'),
    (5.6, 'What is this?', 'What is this?'),
    (9.5, 'It is an apple!', 'It is an APPLE!'),
    (11.1, 'And its colour is red!', 'And its colour is RED!'),
    (13.9, 'R!', 'R…'),
    (14.8, 'E!', 'E…'),
    (15.7, 'D!', 'D…'),
    (16.5, 'Red!', 'RED!'),
    (23.6, 'Can you say red?', 'Can you say RED?'),
]

rng = np.random.default_rng(9)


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


def drum_kick():
    n = int(0.25 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * (50 + 90 * np.exp(-t / 0.03)) * t) * np.exp(-t / 0.12)).astype(np.float32)


def music():
    m = np.zeros(int(DUR * SR), np.float32)
    beat = 60 / BPM; bar = 4 * beat
    chords = [[60, 64, 67], [65, 69, 72], [57, 60, 64], [55, 59, 62]]   # C F Am G
    arp = [0, 1, 2, 1, 0, 2, 1, 2]
    t, k = 0.4, 0
    while t < DUR - 2.0:
        ch = chords[k % 4]
        dance = 17.4 <= t < 23.3
        quiet = 25.9 <= t
        g = 0.55 if quiet else 1.0
        add(m, pad([midi(n - 12) for n in ch], bar + 0.6), t, 0.08 * g)
        for j in range(4):   # bouncy bass
            add(m, tone(midi(ch[0] - 24 + (7 if j % 2 else 0)), beat * 0.8, r=0.25, harm=(1, .4)), t + j * beat, (0.16 if dance else 0.10) * g)
        for j in range(8):
            if not dance and j % 2 and t < 4.5:
                continue
            add(m, kalimba(midi(ch[arp[j]] + 12)), t + j * beat / 2, (0.12 if dance else 0.09) * g)
        if dance:
            for j in range(4):
                add(m, drum_kick(), t + j * beat, 0.35)
                if j % 2:
                    add(m, noise(0.15, 1200, 6000) * env(int(0.15 * SR), 0.002, 0.06), t + j * beat, 0.12)  # snare
                for h in range(2):
                    add(m, noise(0.04, 7000, 12000) * env(int(0.04 * SR), 0.001, 0.012), t + j * beat + h * beat / 2, 0.05)
            # tiny xylophone melody on top
            mel = [ch[2] + 12, ch[1] + 12, ch[2] + 12, ch[0] + 24]
            for j, n in enumerate(mel):
                add(m, kalimba(midi(n), 0.8), t + j * beat + beat / 2, 0.10)
        elif t > 4.5 and not quiet:
            for j in range(8):
                add(m, noise(0.05, 5000, 11000) * env(int(0.05 * SR), 0.002, 0.015), t + j * beat / 2, 0.03)
        t += bar; k += 1
    add(m, pad([midi(n) for n in (60, 64, 67, 72)], 2.5), DUR - 2.6, 0.12)
    return m


def ding(f, d=0.9, g=1.0):
    return tone(f, d, r=0.35, harm=(1, .25, .12)) * g


def sfx():
    s = np.zeros(int(DUR * SR), np.float32)
    t = 0.3
    while t < DUR - 1:   # birds
        base = rng.uniform(2600, 4200)
        for c in range(rng.integers(2, 5)):
            d = rng.uniform(0.05, 0.12); n = int(d * SR); tt = np.arange(n) / SR
            f = base * (1 + 0.35 * np.sin(np.pi * tt / d) * rng.choice([-1, 1]))
            add(s, (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / d) ** 2).astype(np.float32), t + c * rng.uniform(0.09, 0.16), rng.uniform(0.02, 0.045))
        t += rng.uniform(1.4, 3.2)
    add(s, noise(DUR, hi=900) * 0.010, 0)
    # footsteps walking in
    t = 0.3
    while t < 4.5:
        add(s, noise(0.09, hi=500) * env(int(0.09 * SR), 0.003, 0.025), t, 0.15); t += 0.36
    # shiny apple twinkles
    for j in range(10):
        add(s, tone(rng.uniform(3000, 5200), 0.3, r=0.07, harm=(1,)), 3.2 + j * 0.33 + rng.uniform(0, 0.1), 0.035)
    # pick-up: bloop + lift whoosh + sparkle
    n = int(0.25 * SR); tt = np.arange(n) / SR
    add(s, (np.sin(2 * np.pi * np.cumsum(300 + 900 * tt / 0.25) / SR) * env(n, 0.003, 0.09)).astype(np.float32), 7.75, 0.18)
    w = noise(0.9, 400, 3000) * np.sin(np.pi * np.arange(int(0.9 * SR)) / (0.9 * SR)); add(s, w, 7.9, 0.04)
    for j, nn in enumerate([84, 88, 91, 96]):
        add(s, ding(midi(nn), 0.6), 8.9 + j * 0.06, 0.05)
    # APPLE label pop
    add(s, ding(midi(79)), 10.0, 0.09)
    # R - E - D letter pops (rising), then RED! ta-da
    for tt0, nn in ((13.95, 72), (14.85, 76), (15.75, 79)):
        add(s, ding(midi(nn)), tt0, 0.12)
        add(s, noise(0.06, 800, 4000) * env(int(0.06 * SR), 0.001, 0.02), tt0, 0.10)
    for j, nn in enumerate([72, 76, 79, 84]):
        add(s, ding(midi(nn), 1.4), 16.55 + j * 0.05, 0.08)
    # big RED reveal on the question
    for j, nn in enumerate([79, 84, 88]):
        add(s, ding(midi(nn), 1.2), 24.95 + j * 0.07, 0.07)
    # waiting: soft tick-tock
    t = 26.3
    while t < 30.0:
        n = int(0.03 * SR)
        add(s, tone(1800 if int((t - 26.3) / 0.5) % 2 else 1400, 0.05, r=0.012, harm=(1,)), t, 0.06); t += 0.5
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
    with open(os.path.join(HERE, 'elly_finds_red.en.srt'), 'w') as f:
        for i, l in enumerate(timeline):
            f.write(f"{i + 1}\n{tc(l['t'])} --> {tc(l['t'] + l['dur'] + 0.4)}\n{l['text']}\n\n")
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', os.path.join(BUILD, 'mix.wav'),
                    '-b:a', '96k', os.path.join(BUILD, 'mix.mp3')], check=True)


if __name__ == '__main__':
    main()
