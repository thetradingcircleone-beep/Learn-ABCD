# KiddieTour Ep. 2 – "Elly's Colourful Adventure": 3D production pipeline

This folder turns the finished 2D animatic (`../output/`) into a plan and a toolkit for a **fully rigged, lip-synced 3D episode**. You can make it on a laptop with mostly free software.

| You want… | Open |
|---|---|
| The whole plan, step by step (this page) | `README.md` |
| Every shot (66) with timing, camera, acting, lip-sync, SFX, transitions and an AI prompt | [`generated/SHOTLIST.md`](generated/SHOTLIST.md) |
| Character bible: looks, 3D model and rig spec, animation prompts, voice prompts, consistency rules | [`CHARACTERS.md`](CHARACTERS.md) |
| Audio-driven lip-sync: mouth shapes, Rhubarb, Blender import, polish | [`LIPSYNC.md`](LIPSYNC.md) |
| Recording scripts for each voice (file names, direction, max length) | [`generated/voice_scripts/`](generated/voice_scripts/) |
| Just the image-to-video prompts | [`generated/AI_PROMPTS.md`](generated/AI_PROMPTS.md) |
| Spreadsheets for tracking (open them in Excel or Google Sheets) | `generated/shots.csv`, `generated/lines.csv` |

---

## 0. Read this first: what is realistic

- **Text-to-video alone will NOT give you consistent characters or real lip-sync.** AI video tools (Runway, Kling, Veo, Luma and others) redraw the characters in every clip. Faces, hats, spots and outfits drift between shots. Mouths "talk" but do not match your audio phoneme by phoneme. Elephant, lion and giraffe mouths are the worst cases. These tools are useful for concept art, backgrounds and a few non-dialogue inserts, not for the main animation.
- **The professional method is the one this pipeline uses:**
  1. Build one 3D model per character.
  2. Rig it with a skeleton plus facial shape keys.
  3. Record the voices first.
  4. Generate mouth animation from the audio (Rhubarb Lip Sync).
  5. Animate the body by hand or with motion libraries.
  6. Render in Blender.

  The characters are then identical in every shot *by construction*, because every shot uses the same model file.
- **The hardest part is the 3D models, not the animation.** As a beginner you have two realistic options:
  - **(A) Commission the five models:** rigged, with the shape keys listed in `CHARACTERS.md`, from a freelance 3D character artist. This gives the best quality and is the fastest option.
  - **(B) Make them yourself:** generate a base mesh with an image-to-3D tool, clean it up in Blender and rig it. This is cheaper, but expect several weeks of learning.
- **Timing is already locked.** The 6:54 animatic has the final timing for every line and beat. All the files here follow that timing, so you can swap in new voices and 3D shots without re-planning anything.
- **Expect** 2–4 months of part-time work for a beginner on route B, or about 3–6 weeks if the models are commissioned. Rendering takes roughly 5–20 hours on a laptop. Run it overnight, one scene at a time.

## 1. Pipeline at a glance

```
 reference images ──► turnaround sheets ──► 3D models ──► rigs + face shape keys ─┐
        (step 2)          (step 2)          (step 3)          (step 4)             │
                                                                                    ▼
 script ──► voice recording ──► place_voice_lines.py ──► run_rhubarb.py ──► Blender scene per scene
 (done)       (step 5)            (step 6)                 (step 6)          layout ▸ body animation ▸
                                                                             kt_lipsync.py ▸ face polish ▸
                                                                             kt_life.py ▸ light ▸ render (steps 7-10)
                                                                                    │
                       music + SFX stems ──► DaVinci Resolve (or assemble_episode.py) ◄┘
                                               motion graphics, mix, subtitles ──► YouTube 1080p (steps 11-12)
```

### Software

| Job | Tool (free unless marked) | Notes |
|---|---|---|
| 3D modelling, rigging, animation, rendering | **Blender 4.2 LTS** or newer | Use the same version all the way through |
| Body rig, humans (Rio, Mia) | Blender **Rigify** (built in), or **Mixamo** auto-rig (free, Adobe account), or **AccuRIG** (free, Reallusion) | Mixamo also gives walk/run/jump/dance/clap/wave motions |
| Body rig, animals (Elly, Leo, Gigi) | **Rigify** with the *Wolf* or *Horse* meta-rig, plus a *tentacle* chain for Elly's trunk. Easier: **Auto-Rig Pro** (paid add-on, about $40) | |
| Facial shape keys | Sculpt them in Blender (guide in `LIPSYNC.md`), or **Faceit** (paid add-on) | |
| Lip-sync from audio | **Rhubarb Lip Sync 1.13** (free, command line) + `tools/blender/kt_lipsync.py` | |
| Image-to-3D base meshes (route B) | **Meshy**, **Tripo**, **Hunyuan3D**, **Rodin** (free tiers or paid) | |
| Turnaround / reference sheets | **ChatGPT image generation**, **Google Gemini image**, **Midjourney**, **Flux Kontext**: any tool that accepts a reference image | |
| Voices | Voice actors (best), or **ElevenLabs** (Voice Design + Text to Speech or Voice Changer) (paid), and **Audacity** (free) for cleanup | |
| Edit, motion graphics, mix, subtitles, export | **DaVinci Resolve** (free) | Or `tools/assemble_episode.py` with ffmpeg |
| Scripts in this folder | **Python 3.9+**, `pip install numpy`, **ffmpeg** | |

**Laptop:** 16 GB RAM, and ideally an NVIDIA RTX GPU (3050 or better) or an Apple M1/M2/M3. EEVEE also runs on integrated graphics, just slower. Keep about 100 GB free for renders.

### Project folders on your laptop

```
KiddieTour_Ep02/
  repo/                 <- this git repository (scripts, shot list)
  refs/                 <- reference images + turnaround sheets (step 2)
  characters/           <- elly.blend rio.blend mia.blend leo.blend gigi.blend (steps 3-4)
  sets/                 <- intro.blend meadow.blend red.blend ocean.blend ... (step 7)
  voices/               <- L001_elly.wav ... (step 5)
  audio_out/  mouth/    <- produced by the scripts (step 6)
  scenes/               <- ep02_s01.blend ... ep02_s08.blend (one file per scene, step 7)
  render/               <- render/03-02/2119.png ... (step 10)
  edit/                 <- Resolve project, music, SFX, final export (steps 11-12)
```

---

## 2. Character references and turnaround sheets

**Tool:** ChatGPT (image generation) or Google Gemini, or any image model that accepts a reference image.

**What to do:**
1. Put the four supplied images in `refs/` (they are also in `../assets/`).
2. For each character, upload the image and use the turnaround prompt from `CHARACTERS.md`. Generate front, ¾, side, back and expression sheets.
3. **Gigi has no reference image yet.** Generate her design sheet first (prompt in `CHARACTERS.md > Gigi`), pick one, and from then on treat it as her reference exactly like the others.
4. Check every sheet against the original image using the "lock" description. Reject any sheet where a colour, accessory or proportion changed.

**Prompt (example, Rio):**
```text
Using the attached image as the exact character design, create a clean character turnaround sheet for a 3D
modeller: front view, three-quarter view, side view and back view, full body, neutral A-pose, arms slightly away
from the body, same scale in every view, plain light-grey background, even flat lighting, no shadows, no text.
Keep the face, hair, proportions, colours, clothing and accessories identical to the reference. Do not redesign.
```
**Settings:** landscape (16:9 or 3:2), highest quality. Generate 3–4 versions and pick the most faithful one.
**Output:** `refs/rio_turnaround.png`, `refs/rio_expressions.png` and the same for every character (Gigi: `refs/gigi_design.png` first).
**Next:** step 3.

## 3. 3D character models

**Route A, commission (recommended for broadcast quality).** Send the artist:
- the turnaround sheets;
- the "3D model and rig spec" section of `CHARACTERS.md`;
- the shape-key list in `LIPSYNC.md`.

Ask for `.blend` files with the rig, the facial shape keys and the eye controls. Ask also for a short test animation of each character saying "Hello, little explorers!".

**Route B, do it yourself:**
1. **Tool:** Meshy / Tripo / Hunyuan3D. **Do:** Image-to-3D with the *front* turnaround view.
   - **Settings:** highest quality; quad or "remesh" topology if offered; about 20–50k polygons; with texture; A-pose.
   - **Output:** `.glb` or `.fbx`.
2. **Tool:** Blender. **Do:** File > Import > glTF 2.0. Then:
   - Apply scale (Ctrl+A > Scale) and set the height to real-world size. Rio and Mia are about 1.0 m, Elly 0.9 m, Leo 0.6 m and Gigi 1.4 m tall.
   - Retopologise the head for animation. Use *Remesh* (voxel) followed by *Quad Remesher* (paid), or the free *Instant Meshes*. You need clean loops around the eyes and mouth.
   - Separate the eyes into their own spheres. Model a mouth interior: dark-pink mouth bag, teeth row and tongue.
   - Recreate the materials as simple *Principled BSDF* colours that match the reference: saturated base colour, roughness 0.45, slight subsurface on skin and fur. Leo's fur, Gigi's mane and Elly's cap tip can use the *Hair Curves* system or sculpted clumps. Clumps are cheaper and look more "toy".
3. **Check against the reference:**
   - Put the turnaround image behind the model (Add > Image > Reference) in front and side views.
   - Compare silhouette, eye size and position, and colours.
   - Fix the model until both match.

**Output:** `characters/elly.blend` … `gigi.blend`, one collection each (`ELLY`, `RIO`…). Name the face mesh as in `CHARACTERS.md` (for example `Elly_Body`, `Rio_Head`).
**Next:** step 4.

## 4. Rigging and facial shape keys

**Tool:** Blender (Rigify, built in), or Mixamo / AccuRIG for Rio and Mia.

1. **Humans (Rio, Mia):**
   - *Fast route:* export FBX and upload it to **Mixamo**. Place the chin, wrist, elbow, knee and groin markers. Set *Skeleton LOD: Standard*. Download as **FBX, With Skin**, then import into Blender. Big-headed toddler proportions sometimes confuse the auto-rigger. If the arms twist, use AccuRIG or Rigify instead.
   - *Rigify route:* Add > Armature > Human (Meta-Rig). Fit the bones to the body, then press **Generate Rig**. Parent with *Automatic Weights* (Ctrl+P).
2. **Animals:**
   - *Rigify:* Add > Armature > Animals > **Wolf** for Leo. Use **Horse** for Elly and Gigi: lengthen Gigi's neck chain to 5–6 bones; give Elly heavier, shorter legs.
   - **Elly's trunk:** a 6-bone chain with the Rigify rig type `limbs.simple_tentacle`.
   - **Ears:** 2-bone chains (`ear.L`, `ear.R`).
   - **Tails:** 4-bone `spines.basic_tail`.
   - **Leo's mane tuft:** a 2-bone chain named `mane_tuft`.
   - Press **Generate Rig** and parent with Automatic Weights.
3. **Face (all five):**
   - Sculpt the shape keys listed in `LIPSYNC.md`: `MOUTH_A`–`MOUTH_H`, `JAW_OPEN`, `BLINK`, `BREATH`, plus brow and smile keys.
   - Eyes: add an `eye_target` bone with *Damped Track* constraints on both eyeballs, so the eyes can look at other characters.
4. **Test:**
   - Pose each character in a walk, a jump and a big smile.
   - Fix bad weights with Weight Paint mode.
   - Run the 5-second "Hello" lip-sync test from `LIPSYNC.md`.

**Output:** rigged `characters/*.blend` files with consistent names. The scripts expect `Elly_Rig`, `Elly_Body`, `Rio_Rig`, `Rio_Head`… Change `CHAR_OBJECTS` at the top of the scripts if your names differ.
**Next:** step 5. Voices can be recorded while the rigs are being built.

## 5. Voices

**Tool:** voice actors (record at home or hire through Fiverr or Voices.com), or **ElevenLabs**.

1. Give each performer their file from `generated/voice_scripts/` (`elly.md`, `rio.md`, `mia.md`, `leo.md`, `gigi.md`, and `all.md` for the chorus lines).
2. **ElevenLabs route:**
   - Create each voice with **Voice Design**, using the voice prompt in `CHARACTERS.md`. Save the voice under the character's name.
   - Generate each line in **Text to Speech** with that voice. Use the direction column as performance guidance.
   - Even better for natural acting: perform each line yourself in the right rhythm, then convert it with the **Voice Changer** (speech-to-speech) into the character voice. That keeps your timing, giggles and excitement.
   - Settings to start from: Stability 35–45 % (expressive), Similarity 75 %, Style exaggeration 20–40 %, Speaker boost on. With the Eleven v3 model, audio tags such as `[giggles]`, `[excited]` or `[gasps]` can be added before a phrase.
3. **Chorus lines** ("Everyone"): record each character separately: `L007_elly.wav`, `L007_rio.wav`… The script mixes them, and every mouth is synced to its own voice.
4. **Clean up in Audacity:**
   - Effect > Noise Reduction (only for home recordings).
   - Effect > Normalize to −3 dB peak.
   - Export as WAV, 48000 Hz, mono, 24-bit.
   - Keep about 0.3 s of silence at the start and end.

**Output:** `voices/L001_elly.wav` … one file per line (chorus: one per character).
**Next:** step 6.

## 6. Place the voices and generate mouth animation

**Tools:** Python, ffmpeg, Rhubarb Lip Sync. Download Rhubarb from its GitHub releases page (`DanielSWolf/rhubarb-lip-sync`) and unzip it, for example to `C:\Tools\Rhubarb`.

```bash
cd repo/kiddietour/ep02/production3d
pip install numpy
python3 tools/place_voice_lines.py --voices ../../../../voices --out ../../../../audio_out --fit
python3 tools/run_rhubarb.py --rhubarb "C:/Tools/Rhubarb/rhubarb.exe" \
        --placement ../../../../audio_out/placement.csv --out ../../../../mouth
```

`place_voice_lines.py` puts the first word of every recording exactly on its cue from the animatic. It writes:
- the dialogue stem and one stem per character;
- `placement.csv`;
- `episode02.en.srt`, with subtitles re-timed to the real speech.

It lists missing files and lines that are too long. `--fit` speeds up takes that are up to 12 % too long. Anything longer must be re-recorded faster.

`run_rhubarb.py` makes one mouth-shape `.json` file per recording. It uses the line's text (`generated/dialogue_txt/`) for accuracy. For giggly or heavily pitched takes, add `--recognizer phonetic`.

**Output:** `audio_out/stem_dialogue.wav`, `audio_out/placement.csv`, `audio_out/episode02.en.srt`, `mouth/*.json`.
**Next:** step 7.

## 7. Build the scenes (layout)

**Tool:** Blender. Work in **one .blend per scene** (`ep02_s03.blend` …). That keeps files light on a laptop.

1. **Link the characters:** File > Link > `characters/elly.blend` > Collection > `ELLY`, then right-click > *Library Override > Make*. Linking, not copying, is what keeps every character identical in every scene (see `CHARACTERS.md > Consistency`).
2. **Build or link the set** (`sets/red.blend` …). Use simple shapes, bevels and bright materials. Free assets are available from **Poly Haven** (CC0) and **Kenney** (CC0). The set descriptions are at the top of every shot in `SHOTLIST.md`.
3. **Run the setup script:** Scripting tab > Open `tools/blender/kt_scene_setup.py`. Set `scene='03'` and `audio=` the path to `stem_dialogue.wav`, then click **Run Script**. It does the following:
   - sets 1920×1080, 24 fps, EEVEE and AgX colour;
   - adds a marker for every shot and every line;
   - creates and binds one camera per shot (`CAM_03-01` …);
   - loads the dialogue into the timeline.
4. For each shot, position its camera to match the **Camera** notes in `SHOTLIST.md`. The full note is also stored on the camera as the custom property `kt_notes`.
5. Load the animatic as a reference movie. In the Video Sequencer, Add > Movie > `../output/KiddieTour_Ep02_Ellys_Colourful_Adventure.mp4` (or a cut of it), so you can compare timing.

**Output:** `scenes/ep02_s01.blend` … with cameras, markers and audio.
**Next:** step 8.

## 8. Body animation

**Tool:** Blender (Pose mode, Dope Sheet, Graph Editor, NLA); Mixamo motions for Rio and Mia.

Use the **Body animation** lines of each shot in `SHOTLIST.md` and the movement rules in `CHARACTERS.md`. Work in this order:

1. **Blocking:**
   - Key the main poses only, with *Constant* interpolation.
   - Key every pose on the shot's markers and the stressed words of each line.
   - Check with Spacebar playback. The timing must feel right with the voice.
2. **Cycles:**
   - Walk, run and dance come from Mixamo for Rio and Mia. Download them *In Place* and add them as NLA strips. Use the NLA *Repeat* setting for the number of cycles.
   - Animals: animate one walk and one run cycle per character (Elly 12-frame step, Leo 8-frame bound, Gigi 14-frame trot). Store each as an Action and reuse it.
3. **Splining:**
   - Switch to *Bezier* interpolation.
   - Add anticipation before every jump and arm swing, overshoot and settle after.
   - Add squash and stretch: use a squash bone or scale the root, never more than about 15 %.
4. **Eyelines and reactions:**
   - Every character looks at whoever is speaking. Animate the `eye_target` and head aim.
   - Listeners react: nods, small laughs, leaning in.
5. **Never frozen.** Every visible character moves in every frame. Add the life layer in step 9.

**Output:** body animation for every shot.
**Next:** step 9.

## 9. Facial animation and lip-sync

**Tool:** Blender, with `tools/blender/kt_lipsync.py` and `tools/blender/kt_life.py`. The full method is in `LIPSYNC.md`.

1. Open `kt_lipsync.py` in the Scripting tab. Set `placement` and `mouth` to your `audio_out/placement.csv` and `mouth/` folder, then click **Run Script**.
   - Each character's mouth shape keys are keyed from its own audio. The mouth leads the sound by 1 frame and cross-fades over 2 frames; lips close fully on M/B/P.
   - It is safe to re-run after a new take.
2. **Polish** in Dope Sheet > *Shape Key Editor* (checklist in `LIPSYNC.md`):
   - accents on stressed words;
   - brows and cheeks;
   - head nods on beats;
   - mouths closed during the answer pauses.
3. Run `kt_life.py` last. It adds:
   - blinks (random, plus one after every cut);
   - breathing;
   - noise-based secondary motion on ears, trunk, tails, mane and hair.

**Output:** fully animated scenes.
**Next:** step 10.

## 10. Lighting and rendering

**Tool:** Blender EEVEE.

1. **Lighting** (save it as a template and link it into every scene):
   - a soft key light (Area, large, warm, 45° to one side);
   - a fill light (Area, cool, 30 % strength);
   - a rim light (Spot behind the characters) to separate them from the background;
   - a sky texture or HDRI for the ambient light.
2. **Render settings** (already set by `kt_scene_setup.py`):

   | Setting | Value |
   |---|---|
   | Resolution | 1920×1080 |
   | Frame rate | 24 fps |
   | Render engine | EEVEE |
   | Render samples | 32 (64 for close-ups) |
   | Motion blur | on |
   | Colour management | View *AgX*, Look *Punchy*. If colours look dull, try View *Standard*. |
   | Output | PNG RGB 8-bit |

3. **Test** at half resolution first. Set `preview=True` in CONFIG, or pass `--preview` from the terminal.
4. **Render shot by shot:**
   ```bash
   blender -b scenes/ep02_s03.blend --python repo/kiddietour/ep02/production3d/tools/blender/kt_scene_setup.py -- --scene 03 --render all
   ```
   - Frames land in `render/03-01/1851.png` …, numbered by episode frame.
   - Rendering resumes where it stopped, because existing frames are skipped.
   - If the laptop overheats, render one scene per night.

**Output:** PNG sequences for all 66 shots.
**Next:** step 11.

## 11. Edit, motion graphics, music, SFX and subtitles

**Tool:** DaVinci Resolve (free). There is also a quick ffmpeg route at the end of this step.

1. **New project.** Open Project Settings and set:
   - Timeline resolution 1920×1080, frame rate **24**;
   - Playback frame rate 24.
2. **Media page:** import the `render/` folders. Each shot shows up as one image-sequence clip. Also import `audio_out/stem_dialogue.wav`, the music and the SFX.
3. **Edit page:**
   - Put the shots end to end on V1 from 00:00:00:00, and `stem_dialogue.wav` on A1 from 00:00:00:00. Both follow the animatic timing, so they line up automatically.
   - Add the transitions from `SHOTLIST.md`. For the rainbow iris wipe, use an *Iris* transition with a rainbow-gradient border, about 1 s long. Everything else is a cut.
4. **Motion graphics** (Fusion page or Edit > Titles > *Text+*). Build these from the **Motion graphics** line of each shot, at the times given:
   - the bouncing colour words, pop-up labels, counting badges and spelling letters;
   - the countdown;
   - the title cards and the logo.

   Make one Fusion template of each graphic type and reuse it. Use the Fredoka font from `../assets/Fredoka.ttf`, which is under the Open Font License.
5. **Music:** use original or royalty-free music.
   - The synthesized music bed from the animatic is original. `python3 ../audio.py` regenerates it as `build/stem_music.wav`, along with the SFX stem `build/stem_sfx.wav`. It needs the Piper setup described in `../README.md > Rebuild`.
   - Other options: the YouTube Audio Library, or a commercial-licence music service.
6. **Mix** (Fairlight page). Levels to aim for:

   | Track | Level |
   |---|---|
   | Dialogue | −12 to −6 dBFS peaks |
   | Music | about −18 dB under the dialogue, ducked further while anyone speaks. Use Fairlight's *Dynamics > Compressor* with a sidechain from the dialogue track. |
   | SFX | −12 dB |

   The whole mix should be about **−14 LUFS integrated**, which is YouTube's playback level, with true peak ≤ −1 dBTP.
7. **Subtitles:** File > Import > Subtitle > `audio_out/episode02.en.srt`. It lands on a subtitle track, already in sync with the real speech.

**Quick alternative without Resolve:**
```bash
python3 tools/assemble_episode.py --renders ../../../../render --dialogue ../../../../audio_out/stem_dialogue.wav \
   --music ../build/stem_music.wav --sfx ../build/stem_sfx.wav --srt ../../../../audio_out/episode02.en.srt \
   --out ../../../../edit/KiddieTour_Ep02_3D.mp4
```
- Shots that are not rendered yet use the matching part of the 2D animatic, so you can review the episode at any stage.
- `--scene 03` builds just one scene.
- `--burn` burns the subtitles into the picture.
- The music is ducked under the voices automatically, and the mix is normalised to −14 LUFS.

Note that this route does not add the motion graphics. Those still need Resolve or Blender text objects.

**Next:** step 12.

## 12. Export and upload (1920×1080, 16:9, English subtitles)

**DaVinci Resolve > Deliver page:**

| Setting | Value |
|---|---|
| Preset | *YouTube 1080p* |
| Format | MP4 |
| Codec | H.264 |
| Resolution | 1920×1080 |
| Frame rate | 24 |
| Quality | Restrict to 16 000 Kb/s, or *Best* |
| Audio | AAC 320 kb/s, 48 kHz, stereo |
| Subtitle settings | Tick **Export Subtitle**. Choose **As a separate file**, format **SRT**, for YouTube's selectable CC. Or choose *Burn into video* if you want them always visible. |

**Output:** `KiddieTour_Ep02_Ellys_Colourful_Adventure.mp4` + `.srt`.

To add a soft subtitle track to an MP4 with ffmpeg (no re-encode):
```bash
ffmpeg -i episode.mp4 -i episode02.en.srt -map 0 -map 1 -c copy -c:s mov_text -metadata:s:s:0 language=eng episode_subs.mp4
```

**YouTube Studio:**
1. Upload the MP4.
2. Under *Audience*, choose **"Yes, it's made for kids"**. This is required by COPPA for preschool content.
3. Go to *Subtitles* > *Add language* > English > **Upload file** > *With timing* > choose the `.srt`.
4. Add the thumbnail (a 1280×720 frame of all five friends with the rainbow), the title and the chapters. Chapter timecodes:

   | Time | Chapter |
   |---|---|
   | 0:00 | Intro |
   | 0:48 | Rainbow |
   | 1:17 | Red |
   | 2:04 | Blue |
   | 2:52 | Yellow |
   | 3:37 | Green |
   | 4:21 | Colour Game |
   | 5:20 | Rhyme Time |
   | 6:16 | Goodbye |

---

## A. Scene breakdown (6:54)

| # | Scene | Time | Shots | Story beats (every original line is kept) |
|---|---|---|---|---|
| 1 | Magical Introduction | 0:00–0:48 | 7 | Rainbow sky, logo entrance. Elly walks in: "Hello, little explorers! Are you ready for a colourful adventure?" Rio, Mia, Leo and Gigi enter one by one and introduce themselves. Everyone: "Yaaaaay!" Confetti. Elly says what they will learn today. Title card. |
| 2 | The Mysterious Rainbow | 0:48–1:17 | 5 | The rainbow appears. Elly points her trunk: "Wow! Look at that beautiful rainbow!" Mia: "Let's discover all the colours!" Rio: "Come on, friends! Let's go!" Tracking shot as they run. |
| 3 | Red | 1:17–2:04 | 8 | Red garden: apples, balloons, flowers, toy car. Elly touches a balloon: "Red! Red! This is RED!" Leo jumps: "Red like an apple!" Count the balloons, spell R-E-D, "Can you say red?" with a 3 s pause, then everyone: "RED!" |
| 4 | Blue | 2:04–2:52 | 7 | Ocean: fish, butterflies, clouds, toys. Mia: "Look! Everything is BLUE!" Elly splashes with her trunk. Rio: "Blue like the ocean!" Count the fish, spell B-L-U-E, pause, "BLUE!" |
| 5 | Yellow | 2:52–3:37 | 7 | Sunny garden: sunflowers, stars, bananas, balloons. Gigi jumps and points to the sun: "Yellow like the sunshine!" Elly: "Yay! YELLOW!" Count the stars, spell, pause, "YELLOW!" |
| 6 | Green | 3:37–4:21 | 7 | Forest: trees, leaves, frogs, grass. Leo jumps on the grass. Elly: "Green! Green! Green!" Mia: "Green like the trees!" Count the frogs, spell, pause, "GREEN!" |
| 7 | Colour Learning Game | 4:21–5:20 | 10 | Four objects on screen. Rio: "Can you find something RED?" 3 s pause. Mia: "That's right! The apple is RED!" The same for BLUE, YELLOW and GREEN, with clapping and a celebration after each answer. "You are a colour superstar!" |
| 7b | Colour Rhyme Time | 5:20–6:16 | 9 | Sing-along colour rhyme, said by the characters and then repeated with the viewer. This was added in the animatic to reach the 6–8 minute target. |
| 8 | Grand Finale | 6:16–6:54 | 6 | Giant rainbow, dancing. Elly: "We learned so many beautiful colours today!" Colour recap. Everyone: "Learning is FUN!" Elly: "See you next time, little explorers!" Waving, logo, confetti. |

The extra lines (introductions, counting, spelling, rhyme) were added in the animatic to reach the 6–8 minute length. No original line was removed or shortened. Every one of the 101 lines has a shot, which `build_docs.py` checks automatically.

## B–C, G. Shot list and prompts

See [`generated/SHOTLIST.md`](generated/SHOTLIST.md). It has 66 shots of 4.7–9.6 s, each with:
- exact duration and frames;
- characters, camera, body animation and facial expression per character;
- dialogue with speaker, timecode and frames;
- lip-sync requirements, with the mouth shapes to check;
- background animation, motion graphics, SFX and the transition;
- an image-to-video prompt.

To change anything, edit `shots.py` and run `python3 build_docs.py`. Every generated file updates and the coverage checks run again.

## D, E, H. Characters, voices, consistency

See [`CHARACTERS.md`](CHARACTERS.md).

## F. Lip-sync

See [`LIPSYNC.md`](LIPSYNC.md).

## Where AI video tools fit (honestly)

| Use | Good? | How |
|---|---|---|
| Concept art, turnaround sheets, set paintings | ✅ Yes | Image tools with a reference image (step 2) |
| Image-to-3D base meshes | ✅ Yes, with cleanup | Step 3, route B |
| Background plates, skies, establishing shots with no characters (01-01, inserts) | ✅ Usually | Image-to-video from a Blender render or a painted frame. Prompts are in `AI_PROMPTS.md`. |
| Short non-dialogue character inserts (a run, a jump) | ⚠️ Sometimes | Start from a **Blender render of the real model** as the first frame (image-to-video, 5 s). Reject clips where the design drifts. |
| Dialogue shots with exact lip-sync | ❌ No | Facial animation driven by your audio (step 9). AI "lip-sync" features are built for human faces and do not keep your rig's design. |

If you still want an all-AI rough version before the 3D models exist:
1. Make the start frame of each shot with an image tool, using the reference images. Paste the character lock text from `CHARACTERS.md` unchanged.
2. Animate that frame with an image-to-video tool, using `AI_PROMPTS.md`, 5–10 s per shot.
3. Apply the tool's lip-sync feature only on the human characters' close-ups.

Treat the result as a pitch or animatic, not the final episode.

## Rebuild the generated files

```bash
cd kiddietour/ep02/production3d
python3 build_docs.py          # SHOTLIST.md, AI_PROMPTS.md, shots.csv, lines.csv, dialogue_txt/, voice_scripts/
```

The scripts in `tools/` were tested on a stand-in scene:
- `place_voice_lines.py` with ffmpeg;
- `kt_scene_setup.py`, `kt_lipsync.py` and `kt_life.py` in Blender 4.2's Python module, including re-runs and a test render of shot 03-07;
- `assemble_episode.py` on Scene 3.

Rhubarb itself was not run in that test. The lip-sync import was checked with sample files in Rhubarb's documented JSON format.
