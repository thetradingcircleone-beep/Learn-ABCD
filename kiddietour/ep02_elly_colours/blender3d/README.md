# Elly – real 3D pilot (Blender / Cycles)

`elly3d.py` builds Elly fully in 3D with code: her body, cap, eyes, trunk and ears, the apple-tree set, the lights and the camera. It then animates the **RED apple** beat of Episode 02 (28.4 s – 40.2 s) and renders it with Cycles.

Lip-sync and the timing of each beat come from `../build/timeline.json`, the same voice track as the 2.5D episode.

## Requirements
- Blender 4.x/5.x **or** `pip install bpy` (Python 3.13)
- First run `python ../audio.py` once, so that `build/timeline.json` and `build/mix.wav` exist

## Render
```bash
# START END FPS W H SAMPLES OUTDIR [specific frames…]
EXPO=-1.5 python elly3d.py -- 28.4 40.2 12 960 540 16 frames
# Blender app:  blender -b -P elly3d.py -- 28.4 40.2 24 1920 1080 64 frames

# Mux with the episode audio (12 fps animated "on twos", output 24 fps)
ffmpeg -framerate 12 -i frames/%05d.jpg -ss 28.4 -t 11.8 -i ../build/mix.wav \
  -vf "fps=24,format=yuv420p" -c:v libx264 -crf 18 -c:a aac -shortest pilot.mp4
```

## Speed
On a CPU with 4 cores and no GPU, a 960×540 frame at 16 samples takes about 25 seconds. With a GPU, enable `cycles.device='GPU'`; 1080p at 64+ samples then becomes practical.

## Extending it to the full episode
Add new beats and camera keys in the `pose(t)` and `CAMK` blocks, and swap in the set for each scene (sunflowers, river and so on). Keep Elly's model block as it is, so her design stays locked.
