# KiddieTour – Elly Finds RED 🍎🐘

A 31.5-second preschool colour scene in 16:9 at **1920×1080 and 30 fps**, with English subtitles. It follows on from [Elly's Rainbow Morning](../ep03_elly_morning/): the rainbow still glows faintly in the sky.

| Deliverable | File |
|---|---|
| Finished scene (H.264 + AAC, soft English subtitle track) | [`output/Elly_Finds_RED.mp4`](output/Elly_Finds_RED.mp4) |
| Single-file interactive player (open in a browser, press Play) | [`output/elly_finds_red.html`](output/elly_finds_red.html) |
| Subtitles | [`elly_finds_red.en.srt`](elly_finds_red.en.srt) |
| Poster frame | [`output/poster.jpg`](output/poster.jpg) |

## Beat sheet

| Time | Beat |
|---|---|
| 0:00–4.5 | Elly walks in along the path under a big apple tree full of hanging, swaying apples. A shiny red apple twinkles on the grass. |
| 4.7–6.6 | **"Look! What is this?"** She looks down with wide eyes, raised brows and a little hop, then tilts her head, curious. |
| 6.7–8.8 | She reaches her trunk down, picks up the apple (with a bloop) and lifts it beside her face. |
| 9.5–13.4 | **"It is an APPLE! And its colour is RED!"** An "APPLE" label pops up and she gives an excited hop on "red". |
| 13.9–17 | **"R… E… D… RED!"** Big red letters R, E and D pop in one at a time, each with its own rising ding. On "RED!" they bounce together and a confetti burst goes off. |
| 17.3–23.3 | Happy dance holding the apple: an upbeat drum section at 112 BPM. She sways, hops on the beat, and her ears, trunk and hat tip all bounce. R-E-D stays as a badge in the top corner. |
| 23.3–24.6 | She leans toward the camera: **"Can you say RED?"** |
| 24.9–30 | A big glowing **RED** pops up on screen with a "Your turn!" bubble and waiting dots. Elly waits with a smile while a soft tick-tock plays, nodding and tilting her head. |
| 30–31.5 | End card: "RED", an apple and "Elly found RED!" |

## Notes

- **Elly's look** matches the reference image: grey skin and a striped party hat. The rig is the same as in Elly's Rainbow Morning.
- **Elly's voice** is the new voice from Elly's Rainbow Morning (Piper LibriTTS speaker 396), not the Episode 2 one. The TTS spells out words written in capitals ("RED" becomes "R-E-D"), so the spoken text is lower-case. Only the subtitles and on-screen letters use capitals.
- **Trunk pick-up:** the trunk blends toward the apple's exact position (`worldToHead` and `P.reach`). After the grab, the apple rides in the trunk tip (`P.hold`).
- **Where to change things:** acting is in `pose(t)`, camera moves in `CAMK`, on-screen text in `title(t)` and dialogue timing in `LINES` in `audio.py`.

## Rebuild

```bash
export KT_VOICES=/path/to/voices        # contains en-us-libritts-high.onnx (Piper v0.0.2 release)
python3 audio.py
python3 render.py stills 5 8 14.5 19 26
python3 render.py video                 # -> output/Elly_Finds_RED.mp4
python3 render.py html                  # -> output/elly_finds_red.html
```
