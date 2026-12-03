# KiddieTour Ep. 2 – 3D Pilot: Red Garden 🍎🎈

A **real 3D** test render of Scene 3 of *Elly's Colourful Adventure*. Its purpose is to judge the 3D look before committing many hours to rendering the whole episode in 3D.

| | |
|---|---|
| Video | [`output/KiddieTour_Ep02_3D_Pilot_Red_Garden.mp4`](output/KiddieTour_Ep02_3D_Pilot_Red_Garden.mp4) |
| Subtitles | [`output/red_garden_3d.en.srt`](output/red_garden_3d.en.srt) |
| Length | ≈ 47.6 s (the whole Red Garden scene, in the same timing as the 2D episode) |
| Format | 1920×1080, 24 fps. Rendered at 960×540 in Blender Cycles and upscaled; the motion graphics are drawn at full 1080p. |

## What's 3D here
- **All five characters are modelled in 3D** from soft, toy-like shapes and lit with real shadows. Their colours, outfits and accessories follow the reference art. They are new 3D sculpts based on the reference art, so they are close to the 2D images but not identical. Gigi follows the clay design from the 2D episode.
- **Animation the 2D cutouts couldn't do:**
  - heads turn toward whoever is speaking
  - eyes blink
  - **mouths open and close with each line's voice**
  - **Elly's trunk** swings, curls up when she toots, and reaches up to boop the balloon
  - ears flap and tails wag
- Body motion re-uses the 2D episode's animation model: walk-ins, jumps, squash and stretch, and leaning. Timing therefore matches the existing voice track frame for frame.
- **Set and props:** rolling hills, a field of red flowers, clouds, the apple, the red toy car (it drives), a giant flower and the floating red balloon (it bounces when Elly boops it).
- **Unchanged from Episode 2:** the motion graphics, labels, counting, spelling, the countdown, confetti, the rainbow wipes, the voices, music and sound effects.

## Rebuild
```bash
pip install bpy              # Blender as a Python module (CPU Cycles; no GPU needed)
cd kiddietour/ep02 && python3 audio.py && python3 render.py prepare   # timeline, audio, sprites
cd ../ep02_3d
KT_W=960 KT_H=540 KT_SAMPLES=10 python3 build3d.py still 92.4   # preview a frame (episode time)
KT_W=960 KT_H=540 KT_SAMPLES=10 python3 build3d.py render       # all frames -> build/frames3d
python3 composite.py                                             # graphics + audio -> output/
```
Each frame takes about 6 s on a 4-core CPU at 960×540 with 10 samples. That works out to about 1.8 h for this scene. The full 6:54 episode would be about 16 h, or several times longer at native 1080p.

## Limits
- The characters are built from rounded primitives rather than sculpted, rigged production models. Arms and legs don't bend, and hands are simple.
- Mouth shapes are open/close only (no phoneme visemes).
- Voices are still styled neural TTS, not voice actors.
