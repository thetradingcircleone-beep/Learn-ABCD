# KiddieTour – Elly's Rainbow Morning 🌈🐘

A 33-second preschool scene in 16:9 at **1920×1080 and 30 fps**, with English subtitles.

| Deliverable | File |
|---|---|
| Finished scene (H.264 + AAC, soft English subtitle track) | [`output/Elly_Rainbow_Morning.mp4`](output/Elly_Rainbow_Morning.mp4) |
| Single-file interactive player (open in any browser, press Play) | [`output/elly_rainbow_morning.html`](output/elly_rainbow_morning.html) |
| Subtitles | [`elly_rainbow_morning.en.srt`](elly_rainbow_morning.en.srt) |
| Poster frame | [`output/poster.jpg`](output/poster.jpg) |
| Source | `scene.html` (rig, scene and animation), `audio.py` (voice, music, SFX, lip-sync), `render.py` + `capture.js` (frames to MP4) |

## Beat sheet

| Time | Beat |
|---|---|
| 0:00–0:04 | Sunrise over the magical jungle. Golden god-rays, birds fly across, butterflies flutter and morning mist lies on the hills. The camera pushes slowly toward the mushroom house. |
| 0:04–0:07.6 | The round door creaks open, and Elly steps out of the warm glowing doorway and walks down the path. |
| 0:07.6–0:09.7 | Big stretch: squash and stretch, trunk up, ears spread and happy closed eyes, with a yawn ("Mmmm… aaah!") and a little head shake. |
| 0:09.8–0:13.7 | She waves at the camera with her front foot and swings her trunk: **"Good morning, everyone! What a beautiful day!"** The camera is on a close-up. |
| 0:13.9–0:16 | She looks up, and the rainbow sweeps across the sky with sparkles and a harp glissando. She gasps **"Ooh!"** with wide eyes and perked ears. The camera tilts up to the sky. |
| 0:16–0:20.5 | **"Wow! A beautiful rainbow! I want to see its colours!"** She points her trunk toward the rainbow. |
| 0:20.5–0:23 | Two joyful jumps with crouch, stretch, airtime and squashy landings. Her ears flap and the shadow shrinks while she is in the air. |
| 0:23–0:30.5 | She walks along the path toward the rainbow, glances back to smile at the camera, and the camera pans after her. |
| 0:30.5–0:33 | Title card: "Elly's Rainbow Morning". Next time: Elly discovers the colours of the rainbow! |

## How Elly is built

Elly is a **fully procedural, rigged character** drawn in `scene.html`. She is not a cut-out image, so this scene can do what Episode 2 could not:
- **Blinking:** natural blinks and happy closed eyes. Eyebrows react, and her eyes widen when she gasps.
- **Lip-sync:** her mouth is driven frame-by-frame by the loudness of her voice track.
- **Trunk:** a jointed trunk (20 segments) that bends, raises, curls and waves, with wrinkles and nostrils.
- **Ears:** they flap, perk up and spread out. The ear further from the camera gets smaller when she turns her head.
- **Body:** legs lift in a walk cycle and the waving foot shows her sole. Her head tilts and bobs, she breathes, her tail wags, and she squashes and stretches.
- **Look:** soft "clay-3D" shading with radial key light, golden rim light and contact shadows.

She follows the written design: **sky-blue skin, big sparkling brown eyes, pink cheeks, big floppy pink-lined ears, curly trunk, chubby legs with white toenails, a little tail and a yellow-and-blue baseball cap**. The cap has a blue brim, a blue button and a star badge.

> The supplied reference photo shows a grey elephant in a striped party hat. The text brief asked for sky-blue skin and a baseball cap, so the brief was followed. The face, eyes, cheeks and ears follow the photo. To switch her colours or hat, change `SK` and `CAP` at the top of the palette section in `scene.html`.

## Elly's voice (new for this scene)

Elly does **not** use the Episode 2 voice. Episode 2 used Piper `en-us-amy-low` with a ×1.38 formant-shifted pitch.

This scene uses Piper **`en-us-libritts-high`, speaker 396**. It is slowed to 0.9× and lifted ×1.22 with formants preserved, which gives a softer, warmer young voice. To audition other speakers, change `SPEAKER`, `PITCH` and `TEMPO` in `audio.py`.

The music is an original, synthesized kalimba, pad and bass piece in C major at 92 BPM, ducked under the dialogue. The SFX are synthesized: birdsong, a door creak, footsteps, a stretch whoosh, a harp glissando with sparkles for the rainbow, and jump boings.

## Rebuild

```bash
pip install piper-tts soundfile scipy numpy      # plus ffmpeg with librubberband, and Node with Playwright
# voice model from github.com/rhasspy/piper releases v0.0.2: voice-en-us-libritts-high.tar.gz
export KT_VOICES=/path/to/voices
python3 audio.py                         # voice, music, SFX, mix, lip-sync envelope, .srt
python3 render.py stills 2 11 15 21 27   # preview frames -> build/stills/
python3 render.py video                  # -> output/Elly_Rainbow_Morning.mp4
python3 render.py html                   # -> output/elly_rainbow_morning.html
```

All of Elly's acting lives in `pose(t)` in `scene.html`, and the camera moves are set in `CAMK`. Dialogue timing is set in `LINES` in `audio.py`.
