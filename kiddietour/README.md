# KiddieTour — Rio and Mia Learn A to Z

**ABC Alphabet Adventure for Kids!** A preschool alphabet episode (ages 2–6), 1920×1080 at 30 fps, about 9 minutes,
built entirely from code using the official Rio & Mia character art (`assets/rio_mia_reference.jpg`).

## What's in the episode

| Part | Content |
|------|---------|
| Title card | Rainbow 3D "KiddieTour" logo, episode title, magical chime |
| Intro | Rio & Mia hop into the magical garden (rainbow, alphabet tree, balloons, butterflies, clouds, twinkling stars) and say the scripted lines |
| A–Z | For every letter: a big glossy 3D uppercase letter → Rio says the letter → the object pops in → Mia says "X for Word!" → Rio adds a fun line → both repeat together → **"Your turn!"** with a 3-second pause (countdown dots) so children can repeat → praise + star burst |
| Revision game | 26 toy alphabet blocks. Each letter is highlighted as it's spoken, then "Can you say A, B, C?" (with a pause), then D–Z, then "We learned the whole alphabet, A to Z!" + confetti |
| Ending | Rio & Mia dance, Subscribe button, "Bye-bye!" + wave |

Burned-in subtitles appear on screen, and a separate `.srt` file is also produced for YouTube captions.

## Building

```bash
pip install -r requirements.txt     # also needs ffmpeg with librubberband
./build.sh                          # downloads Kokoro TTS model on first run
# -> output/KiddieTour_Rio_and_Mia_Learn_A_to_Z.mp4 (+ .en.srt)
```

Files:
- `script.py` — the whole episode script (dialogue, letters, objects, animations). Edit here to change lines.
- `build_timeline.py` — Kokoro TTS voices (Rio: `af_sky` pitched ×1.42, Mia: `af_heart` pitched ×1.36), timing, subtitles.
- `art.py` — 3D-style letters, objects, blocks, background garden, characters.
- `render.py` — frame animation and parallel H.264 encode. `python render.py --still 30 test.jpg` renders a single frame.
- `mix.py` — synthesized background music + sound effects, voice ducking, loudness normalisation (-14 LUFS), final mux.

## Credits / licences (put this in the YouTube description)

- Object and decoration art: **Twemoji** © Twitter/X and contributors, CC-BY 4.0 — https://github.com/jdecked/twemoji
- Font: **Baloo 2** (SIL Open Font License)
- Voices: **Kokoro-82M** TTS (Apache-2.0)
- Music & sound effects: synthesized procedurally in `mix.py` (original)
