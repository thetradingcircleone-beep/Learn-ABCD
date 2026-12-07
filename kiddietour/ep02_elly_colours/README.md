# KiddieTour – Episode 2: Elly's Rainbow of Colours 🌈🐘

This is a preschool colour episode for ages 2–6. It runs **3:22** in 16:9 at **1920×1080, 30 fps**, with English subtitles. It follows the 10-scene script exactly, and Elly is the only character.

| Deliverable | File |
|---|---|
| Finished episode (H.264 + AAC, soft English subtitle track) | [`output/KiddieTour_Ep02_Ellys_Rainbow_of_Colours.mp4`](output/KiddieTour_Ep02_Ellys_Rainbow_of_Colours.mp4) |
| Subtitles for YouTube upload | [`output/kiddietour_ep02.en.srt`](output/kiddietour_ep02.en.srt) |
| Single-file interactive player (open in a browser, press Play) | [`output/kiddietour_ep02.html`](output/kiddietour_ep02.html) |
| Poster / thumbnail frame | [`output/poster.jpg`](output/poster.jpg) |
| Source | `audio.py` (voice, music, SFX, lip-sync, timing), `elly.js` (Elly's rig and shared effects), `scenes_a.js` + `scenes_b.js` (the 10 scenes), `scene.html`, `render.py` + `capture.js` |

## Beat sheet

| Time | Scene | What happens |
|---|---|---|
| 0:00 | **1. Good morning** | Sunrise over the magical jungle, with golden god-rays, birds and butterflies. The KiddieTour title card appears. The round door of Elly's mushroom house swings open and she walks out down the path. She stretches and yawns, waves at the camera and says **"Good morning, everyone! What a beautiful day!"** She looks up as a rainbow sweeps across the sky (harp glissando), gasps "Ooh!" and says **"Wow! A beautiful rainbow! I want to see its colours!"** She jumps twice for joy ("Yippee!") and walks off toward the rainbow. |
| 0:25 | **2. RED** | Elly walks under a big apple tree and spots a shiny apple on the grass: **"Look! What is this?"** She picks it up with her trunk: **"It is an APPLE! And its colour is RED!"** An APPLE label pops up and big red letters spell **R… E… D… RED!** She dances with the apple, then leans toward the camera: **"Can you say RED?"** Big glowing **RED** and a "Your turn!" bubble appear, with a soft tick-tock while she waits and smiles, then "Yay! RED!" |
| 0:52 | **3. YELLOW** | Tall smiling sunflowers sway in the breeze. **"Wow! Beautiful flowers! Yellow! Yellow is the colour of the sunflower!"** A SUNFLOWER label pops up. Elly flaps her big ears and dances with the sunflowers, which sway on the beat. **"Everybody say YELLOW!"** Big **YELLOW** pops up with a "Your turn!" pause, then she answers "Yellow!" |
| 1:13 | **4. BLUE** | A sparkling river with lily pads and reeds. A glowing blue butterfly flutters around her. **"Hello, little butterfly! You are BLUE! Just like me!"** It lands gently on the tip of her trunk and she giggles "Hee hee hee!" Then she sings **"♪ Blue, blue, beautiful blue! ♪"** (a pitched four-note tune, with music notes floating up) while big **BLUE** bounces on every word. The butterfly flies away. |
| 1:32 | **5. GREEN** | A lush forest with light shafts and falling leaves. **"Look at the trees! The grass is GREEN! Green leaves, green grass, green trees!"** She looks up and down at each one, with TREES and GRASS labels. Big **GREEN** appears, she spins ("Wheee!"), rolls across the grass and back, and hops up giggling. |
| 1:51 | **6. ORANGE** | Elly walks to a little orange tree, hops, picks a bright orange with her trunk and holds it up: **"Wow! An ORANGE! Its colour is ORANGE!"** Big **ORANGE** appears and she does a happy hop. |
| 2:04 | **7. PURPLE** | A lavender field stretches to the horizon. She sniffs the flowers with her trunk ("Mmmm!") and says **"Look at these beautiful PURPLE flowers!"** Big **PURPLE** appears and lavender petals float by. |
| 2:16 | **8. PINK** | A flock of glowing pink butterflies swirls in and circles her. She claps on the beat: **"And these pretty PINK butterflies!"** Big **PINK** appears. |
| 2:27 | **9. All the colours** | A huge glowing rainbow grows across a dreamy sky, with light rays and falling sparkles. **"Wow! I found all the colours! Let's say all the colours together!"** She turns to each colour band in turn as it glows and sparkles: **RED! ORANGE! YELLOW! GREEN! BLUE! PURPLE! PINK!** Each word pops up, then lines up along the bottom. She claps: **"Amazing! You are all superstars!"** **SUPERSTARS!** appears with a star shower, confetti and three joyful jumps. |
| 2:58 | **10. Bye-bye** | She dances in a sunny meadow with the rainbow behind her and butterflies circling. **"Today we learned so many beautiful colours! Learning is fun when we learn together!"** She waves: **"Bye-bye, my little friends! See you in the next KiddieTour adventure!"** The camera slowly zooms out to the KiddieTour logo and "See you next time!". |

The scenes are joined by rainbow-ring iris wipes with a sparkle whoosh.

## How Elly is built (matched to the character sheet)

Elly is a **fully procedural, rigged character** drawn in `elly.js` (`drawElly`). She is not a cut-out image, so she can blink, lip-sync and move every part. Her look follows the uploaded reference sheet:
- soft sky-blue skin with big floppy ears lined in pink, and pink cheeks
- big sparkling **blue eyes** with white highlights, dark lash line, outer lashes and expressive brows
- a **baseball cap with a yellow front panel and blue side panels, a blue star**, blue button and stitched blue brim
- a **yellow bandana with blue stitching and a blue star**
- chubby legs with white toenails, a little tail with a navy tuft, and a jointed wrinkled trunk

Her palette is in `SK` and `CAP` at the top of `elly.js`. Her design, cap, face and proportions are the same in every scene; only the pose changes.

**What the rig does:**
- **Lip-sync:** the mouth is driven frame by frame by the loudness of her voice track (`build/timeline.json → mouth`).
- **Blinking:** natural blinks run on one shared schedule. They pause during happy closed-eye smiles and wide-eyed "wow" moments.
- **Trunk:** 20 segments that raise, curl, wave and point. It can reach to a target (apple, orange, lavender) and hold props. A butterfly can land on the tip.
- **Ears:** they flap, perk, spread in the stretch and flap big in the sunflower dance.
- **Body:** walk cycle, squash and stretch, jumps with crouch and landing, dance on the music beat, wave, clap, spin and roll.

## Voice, music and sound

- **Elly's voice:** a single consistent voice throughout: Piper LibriTTS-high speaker 396, slowed to 0.9× and lifted ×1.22 with formant-preserving pitch shift for a sweet, young cartoon voice. "Blue, blue, beautiful blue" is sung: each word is pitched to a little four-note tune.
- **Music:** original and fully synthesized, so it is royalty-free: kalimba, pad and bass in C major at 104 BPM. A drum groove and melody come in for the dances, and the music drops back for the "Your turn!" pauses. It is ducked under every line.
- **SFX:** all synthesized: birdsong, a door creak, footsteps, a stretch whoosh, a rainbow harp glissando with sparkles, jump boings and pick-up bloops. There are also word-reveal chimes, the R-E-D letter dings, a tick-tock waiting timer, river babble, butterfly shimmer, leaf rustles, a sniff, claps, a ta-da and transition whooshes.
- Separate stems are written to `build/stem_dialogue.wav`, `build/stem_music.wav` and `build/stem_sfx.wav`.

## Honest limits

This is a stylised **2.5D procedural animation** (soft "clay-3D" shading, parallax layers, camera moves). It is not a true 3D render from a rigged 3D model, and the voice is neural TTS, not a voice actor. To make a fully modelled 3D version, use this package as the **animatic and timing master**:
1. **Timing and lines:** use `build/timeline.json` and the `.srt` for timing and dialogue.
2. **Voice:** replace `build/stem_dialogue.wav` with a recorded voice actor, line by line.
3. **Animation:** build each scene in a 3D tool, or in an image-to-video tool with character-reference locking, using the beat sheet above.

## Rebuild

```bash
pip install piper-tts soundfile scipy numpy      # plus ffmpeg with librubberband, and Node with Playwright
# voice model from github.com/rhasspy/piper releases v0.0.2: voice-en-us-libritts-high.tar.gz
export KT_VOICES=/path/to/voices
python3 audio.py                          # voice, music, SFX, mix, lip-sync envelope, timeline, .srt
python3 render.py stills 10 34 62 85 162  # preview frames (episode seconds) -> build/stills/
python3 render.py video                   # -> output/KiddieTour_Ep02_Ellys_Rainbow_of_Colours.mp4
python3 render.py html                    # -> output/kiddietour_ep02.html
```

**Where to change things:**
- **Scene timing and dialogue:** `SCENES` and `LINES` in `audio.py`. Every scene's animation uses scene-local times that match those lines.
- **Each scene's acting, camera (`cam`) and on-screen words:** its `SCN.<id>` block in `scenes_a.js` / `scenes_b.js`.
- **Elly's look:** `drawElly` in `elly.js`.
