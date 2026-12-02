"""Synthesize all dialogue with Kokoro TTS and build build/timeline.json + subtitles.

Usage: python build_timeline.py --model kokoro.onnx --voices voices.bin
"""
import argparse, hashlib, json, os, re, subprocess
import numpy as np
import soundfile as sf

from script import steps

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.environ.get("KT_BUILD", os.path.join(HERE, "build"))
VOICE_DIR = os.path.join(BUILD, "voice")
SR = 48000

# Kokoro voice + pitch factor (rubberband, formants shift with pitch -> younger timbre)
VOICES = {
    "rio": {"voice": "af_sky", "pitch": 1.42, "speed": 0.86},
    "mia": {"voice": "af_heart", "pitch": 1.36, "speed": 0.86},
}
LETTER_A = re.compile(r"\bA(?=\s+(?:for|to)\b|[!,.?])")


def phonemes(k, text):
    """Phonemize text, forcing the letter name 'ay' for standalone letter A
    (otherwise TTS reads 'A for' as the article 'uh')."""
    out, pos = [], 0
    for m in LETTER_A.finditer(text):
        if m.start() > pos:
            out.append(k.tokenizer.phonemize(text[pos:m.start()], "en-us"))
        out.append("ˈeɪ")
        pos = m.end()
    if pos < len(text):
        out.append(k.tokenizer.phonemize(text[pos:], "en-us"))
    ph = " ".join(p.strip() for p in out if p.strip())
    return re.sub(r"\s+([!,.?])", r"\1", ph)


def synth(k, who, text):
    cfg = VOICES[who]
    key = hashlib.md5(json.dumps([who, text, cfg]).encode()).hexdigest()[:12]
    path = os.path.join(VOICE_DIR, f"{who}_{key}.wav")
    if not os.path.exists(path):
        ph = phonemes(k, text)
        audio, sr = k.create(ph, voice=cfg["voice"], speed=cfg["speed"], is_phonemes=True)
        raw = path + ".raw.wav"
        sf.write(raw, audio, sr)
        subprocess.run(
            ["ffmpeg", "-loglevel", "error", "-y", "-i", raw, "-af",
             f"aresample={SR},rubberband=pitch={cfg['pitch']}:transients=smooth,"
             "highpass=f=90,loudnorm=I=-16:TP=-1.5:LRA=7", "-ar", str(SR), "-ac", "1", path],
            check=True)
        os.remove(raw)
        print(f"  tts {who}: {text}")
    a, _ = sf.read(path, dtype="float32")
    # trim leading/trailing near-silence
    nz = np.where(np.abs(a) > 0.01)[0]
    if len(nz):
        a = a[max(0, nz[0] - 480): nz[-1] + 2400]
    return a


def fmt_srt(t):
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--voices", required=True)
    args = ap.parse_args()
    from kokoro_onnx import Kokoro
    k = Kokoro(args.model, args.voices)
    os.makedirs(VOICE_DIR, exist_ok=True)

    t = 0.0
    segments, events, lines = [], [], []
    voice_tracks = {"rio": [], "mia": []}  # (start, audio)
    for st in steps():
        kind = st[0]
        if kind == "seg":
            if segments:
                segments[-1]["end"] = t
            segments.append({"kind": st[1], "data": st[2], "start": t})
        elif kind == "act":
            events.append({"t": round(t, 3), "type": "act", "name": st[1], "seg": len(segments) - 1})
        elif kind == "wait":
            t += st[1]
        elif kind == "say":
            _, who, text, gap = st
            speakers = ["rio", "mia"] if who == "both" else [who]
            dur = 0.0
            for sp in speakers:
                a = synth(k, sp, text)
                voice_tracks[sp].append((t, a))
                dur = max(dur, len(a) / SR)
            events.append({"t": round(t, 3), "type": "say", "who": who, "text": text,
                           "dur": round(dur, 3), "seg": len(segments) - 1})
            lines.append((t, t + dur, who, text))
            t += dur + gap
    segments[-1]["end"] = t
    total = t

    # Per-speaker voice stems (used for mixing and for mouth/body "talk" animation)
    n = int(total * SR) + SR
    for sp, clips in voice_tracks.items():
        buf = np.zeros(n, dtype=np.float32)
        for start, a in clips:
            i = int(start * SR)
            buf[i:i + len(a)] += a
        sf.write(os.path.join(BUILD, f"stem_{sp}.wav"), buf, SR)

    with open(os.path.join(BUILD, "timeline.json"), "w") as f:
        json.dump({"total": total, "segments": segments, "events": events}, f, indent=1)

    names = {"rio": "Rio", "mia": "Mia", "both": "Rio & Mia"}
    with open(os.path.join(BUILD, "subtitles_en.srt"), "w") as f:
        for i, (a, b, who, text) in enumerate(lines, 1):
            f.write(f"{i}\n{fmt_srt(a)} --> {fmt_srt(b + 0.4)}\n{names[who]}: {text}\n\n")
    print(f"total duration {total:.1f}s ({total / 60:.1f} min), {len(lines)} lines")


if __name__ == "__main__":
    main()
