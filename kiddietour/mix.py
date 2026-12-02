"""Synthesize background music + sound effects, mix with voices, and mux the final MP4."""
import json, math, os, subprocess
import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.environ.get("KT_BUILD", os.path.join(HERE, "build"))
SR = 48000
rng = np.random.default_rng(42)


def tvec(d):
    return np.arange(int(d * SR)) / SR


def note_hz(n):  # MIDI -> Hz
    return 440.0 * 2 ** ((n - 69) / 12)


def env(t, a=0.005, dcy=4.0):
    return np.minimum(t / a, 1.0) * np.exp(-dcy * t)


def add(buf, sig, at):
    i = int(at * SR)
    if i >= len(buf):
        return
    j = min(len(buf), i + len(sig))
    buf[i:j] += sig[: j - i]


def lowpass(x, cutoff):
    from scipy.signal import lfilter
    a = math.exp(-2 * math.pi * cutoff / SR)
    return lfilter([1 - a], [1, -a], x)


def moving_avg(x, n):
    c = np.cumsum(np.concatenate([[0.0], x]))
    y = (c[n:] - c[:-n]) / n
    pad = n // 2
    return np.concatenate([np.full(pad, y[0]), y, np.full(len(x) - len(y) - pad, y[-1])])


# ---------------------------------------------------------------- instruments
def marimba(f, d=0.5, v=1.0):
    t = tvec(d)
    return v * (np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * 4 * f * t) * np.exp(-30 * t)) * env(t, 0.002, 7)


def bell(f, d=1.2, v=1.0):
    t = tvec(d)
    return v * (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * 2.76 * f * t) * np.exp(-6 * t)
                + 0.25 * np.sin(2 * np.pi * 5.4 * f * t) * np.exp(-12 * t)) * env(t, 0.002, 3.5)


def pluck(f, d=0.6, v=1.0):
    t = tvec(d)
    s = sum((0.6 ** k) * np.sin(2 * np.pi * f * (k + 1) * t) * np.exp(-(4 + 3 * k) * t) for k in range(5))
    return v * s * env(t, 0.003, 3)


def bass(f, d=0.45, v=1.0):
    t = tvec(d)
    return v * (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2 * f * t)) * env(t, 0.004, 5)


def kick(v=1.0):
    t = tvec(0.25)
    f = 50 + 90 * np.exp(-25 * t)
    return v * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-14 * t)


def shaker(v=1.0):
    t = tvec(0.06)
    n = rng.standard_normal(len(t))
    n = n - lowpass(n, 5000)
    return v * n * np.exp(-60 * t)


def clap(v=1.0):
    t = tvec(0.15)
    n = rng.standard_normal(len(t))
    n = lowpass(n, 3000) - lowpass(n, 900)
    return v * n * (np.exp(-30 * t) + 0.5 * np.exp(-30 * np.maximum(0, t - 0.012)))


# ---------------------------------------------------------------- music
def music(total):
    bpm = 112
    beat = 60 / bpm
    bar = 4 * beat
    prog = [(60, [0, 4, 7]), (67, [0, 4, 7]), (69, [0, 3, 7]), (65, [0, 4, 7]),
            (60, [0, 4, 7]), (65, [0, 4, 7]), (67, [0, 4, 7]), (60, [0, 4, 7])]
    loop_len = bar * len(prog)
    loops = []
    for variant in range(2):
        L = np.zeros(int(loop_len * SR) + SR)
        mrng = np.random.default_rng(10 + variant)
        for b, (root, chord) in enumerate(prog):
            t0 = b * bar
            add(L, bass(note_hz(root - 24), v=0.55), t0)
            add(L, bass(note_hz(root - 24 + 7), v=0.4), t0 + 2 * beat)
            add(L, bass(note_hz(root - 12), v=0.3), t0 + 3.5 * beat)
            for k in (1, 3):  # offbeat ukulele strums
                for j, c in enumerate(chord):
                    add(L, pluck(note_hz(root + c), v=0.16), t0 + k * beat + j * 0.012)
            for k in (0, 2):
                add(L, kick(0.45), t0 + k * beat)
            for k in (1, 3):
                add(L, clap(0.12), t0 + k * beat)
            for k in range(8):
                add(L, shaker(0.05 if k % 2 else 0.03), t0 + k * beat / 2)
            # cheerful marimba melody from chord tones (C major pentatonic flavour)
            tones = [root + 12 + c for c in chord] + [root + 24]
            for k in range(8):
                if mrng.random() < (0.75 if variant == 0 else 0.6):
                    n = tones[mrng.integers(len(tones))]
                    add(L, marimba(note_hz(n), v=0.22), t0 + k * beat / 2)
            if b % 2 == 1:
                add(L, bell(note_hz(root + 31), v=0.05), t0 + 3 * beat)
        loops.append(L[: int(loop_len * SR)])
    out = np.zeros(int(total * SR) + SR)
    pos, k = 0, 0
    while pos < len(out):
        L = loops[k % 2]
        j = min(len(out), pos + len(L))
        out[pos:j] += L[: j - pos]
        pos += len(L); k += 1
    return out


# ---------------------------------------------------------------- sfx
def sfx_pop():
    t = tvec(0.12)
    f = 400 + 900 * t / 0.12
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(t, 0.002, 30) * 0.6


def sfx_sparkle(seed=0, n=7, spread=0.6):
    r = np.random.default_rng(seed)
    out = np.zeros(int((spread + 0.8) * SR))
    for i in range(n):
        add(out, bell(r.uniform(1800, 4200), d=0.6, v=0.12), r.uniform(0, spread))
    return out


def sfx_boing():
    t = tvec(0.55)
    f = 180 + 260 * (1 - np.exp(-6 * t)) + 40 * np.sin(2 * np.pi * 14 * t) * np.exp(-4 * t)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(t, 0.005, 5) * 0.45


def sfx_hop():
    t = tvec(0.25)
    f = 300 + 700 * t / 0.25
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(t, 0.004, 10) * 0.3


def sfx_whoosh():
    d = 0.7
    t = tvec(d)
    n = rng.standard_normal(len(t))
    n = lowpass(n, 2500) - lowpass(n, 300)
    return n * np.sin(np.pi * t / d) ** 2 * 0.5


def sfx_ding():
    return bell(note_hz(88), d=1.4, v=0.35) + bell(note_hz(95), d=1.4, v=0.15)


def sfx_praise():
    out = np.zeros(int(1.6 * SR))
    for i, n in enumerate([84, 88, 91, 96]):
        add(out, bell(note_hz(n), d=1.0, v=0.28), i * 0.08)
    add(out, sfx_sparkle(5, 8, 0.6), 0.25)
    return out


def brass(f, d, v):
    t = tvec(d)
    s = sum(np.sin(2 * np.pi * f * k * t) / k for k in range(1, 8))
    return v * lowpass(s, 2200) * np.minimum(t / 0.03, 1) * np.exp(-1.8 * t)


def sfx_fanfare():
    out = np.zeros(int(2.4 * SR))
    for n in (60, 64, 67):
        add(out, brass(note_hz(n), 0.22, 0.10), 0.0)
        add(out, brass(note_hz(n), 0.22, 0.10), 0.22)
        add(out, brass(note_hz(n + 5 if n != 67 else n + 5), 1.6, 0.13), 0.46)
    add(out, sfx_sparkle(9, 12, 1.0), 0.45)
    return out


def sfx_chime():
    out = np.zeros(int(2.5 * SR))
    for i, n in enumerate([72, 76, 79, 84, 88, 91]):
        add(out, bell(note_hz(n), d=1.4, v=0.22), i * 0.09)
    add(out, sfx_sparkle(3, 10, 1.2), 0.3)
    return out


def sfx_click():
    t = tvec(0.03)
    return rng.standard_normal(len(t)) * np.exp(-200 * t) * 0.4


def main():
    with open(os.path.join(BUILD, "timeline.json")) as f:
        tl = json.load(f)
    total = tl["total"]
    n = int(total * SR) + SR
    rio, _ = sf.read(os.path.join(BUILD, "stem_rio.wav"), dtype="float32")
    mia, _ = sf.read(os.path.join(BUILD, "stem_mia.wav"), dtype="float32")
    voice = np.zeros(n)
    voice[: len(rio)] += rio[:n] * 0.85
    voice[: len(mia)] += mia[:n] * 0.85

    sfx = np.zeros(n)
    letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    for e in tl["events"]:
        if e["type"] != "act":
            continue
        t, name = e["t"], e["name"]
        if name == "whoosh":
            add(sfx, sfx_whoosh() * 0.6, t)
            add(sfx, sfx_sparkle(int(t * 10), 6, 0.6) * 0.8, t + 0.1)
        elif name == "letter_in":
            add(sfx, sfx_pop(), t); add(sfx, sfx_sparkle(int(t), 6, 0.4), t + 0.05)
        elif name == "object_in":
            add(sfx, sfx_boing(), t)
        elif name == "jump":
            add(sfx, sfx_hop(), t)
        elif name == "your_turn":
            add(sfx, sfx_ding() * 0.7, t)
        elif name == "praise":
            add(sfx, sfx_praise(), t)
        elif name in ("fanfare",):
            add(sfx, sfx_fanfare(), t)
        elif name == "chime":
            add(sfx, sfx_chime(), t + 0.2)
        elif name == "enter":
            add(sfx, sfx_whoosh() * 0.5, t); add(sfx, sfx_hop(), t + 0.5); add(sfx, sfx_hop(), t + 1.0)
        elif name == "blocks_in":
            for i in range(26):
                add(sfx, sfx_pop() * 0.35, t + i * 0.05)
        elif name.startswith("hl:"):
            key = name[3:]
            if len(key) == 1:
                i = letters.index(key)
                scale = [0, 2, 4, 5, 7, 9, 11]
                add(sfx, marimba(note_hz(72 + 12 * (i // 7) % 24 + scale[i % 7]), v=0.25), t)
            elif key in ("ABC", "all"):
                add(sfx, sfx_sparkle(len(key), 10, 0.8), t)
        elif name == "subscribe":
            add(sfx, sfx_pop(), t); add(sfx, sfx_click(), t + 1.25); add(sfx, sfx_ding() * 0.6, t + 1.3)
        elif name == "wave":
            add(sfx, sfx_sparkle(77, 10, 1.0), t)

    mus = music(total)[:n]
    # duck music under voices
    vabs = np.abs(voice)
    win = int(0.05 * SR)
    venv = moving_avg(vabs, win)
    venv = np.clip(venv / 0.05, 0, 1)
    k = int(0.25 * SR)
    venv = moving_avg(venv, k)
    gain = 0.30 * (1 - 0.5 * venv)
    fade = np.ones(n)
    fade[-int(2.5 * SR):] = np.linspace(1, 0, int(2.5 * SR))
    fade[: int(0.8 * SR)] = np.linspace(0, 1, int(0.8 * SR))
    mixd = voice + sfx * 0.7 + mus * gain * fade
    mixd = np.tanh(mixd * 1.1) / 1.1
    mixd /= max(1e-6, np.max(np.abs(mixd))) / 0.95
    sf.write(os.path.join(BUILD, "mix.wav"), mixd.astype(np.float32), SR)
    sf.write(os.path.join(BUILD, "music_only.wav"), (mus * 0.3 * fade).astype(np.float32), SR)
    print("audio mixed")

    video = os.path.join(BUILD, "video_only.mp4")
    if os.path.exists(video):
        out = os.path.join(HERE, "output", "KiddieTour_Rio_and_Mia_Learn_A_to_Z.mp4")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", video, "-i", os.path.join(BUILD, "mix.wav"),
                        "-af", "loudnorm=I=-14:TP=-1.0:LRA=9", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                        "-ar", "48000", "-shortest", "-movflags", "+faststart", out], check=True)
        print("wrote", out)


if __name__ == "__main__":
    main()
