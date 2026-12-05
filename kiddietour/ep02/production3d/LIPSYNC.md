# Audio-driven lip-sync: KiddieTour Ep. 2

**Method:**
1. Record the voice.
2. **Rhubarb Lip Sync** analyses each recording and outputs timed mouth shapes (visemes).
3. `kt_lipsync.py` keys those shapes onto each character's **facial shape keys** in Blender, at the exact place the line sits in the episode.
4. An animator polishes the result: accents, brows, head motion.

Lip-sync is then driven by the real audio, phoneme by phoneme, instead of guessed by a video model.

## 1. The 9 mouth shapes

Rhubarb outputs the 6 basic shapes A–F. Because the tools pass `--extendedShapes GHX`, it also outputs G, H and X. Sculpt one shape key for each on every character's face mesh. Use these exact names; the Blender script looks for them.

| Shape key | Sound | Human (Rio, Mia) | Elly (mouth under trunk) | Leo (muzzle) | Gigi (long muzzle) |
|---|---|---|---|---|---|
| *Basis* = **X** | rest / silence | lips together, relaxed soft smile | closed little smile | closed, whiskers relaxed | closed, gentle smile |
| `MOUTH_A` | **M, B, P** | lips pressed, slightly rolled in | lips pressed | lips pressed, cheeks slightly up | lips pressed |
| `MOUTH_B` | **K, S, T, EE**, most consonants | teeth together, lips apart a little, wide | lower lip drops a little, teeth visible | small opening, tiny teeth visible | small opening |
| `MOUTH_C` | **EH, AE** (as in "red", "yellow") | mouth open, relaxed | open, tongue visible | open | open, soft |
| `MOUTH_D` | **AA** (as in "wow", "yay") | wide open, jaw down | widest open, trunk tip lifts | wide open (not the roar) | open |
| `MOUTH_E` | **AO, ER** (as in "more", "her") | slightly rounded open | slightly rounded | rounded | rounded |
| `MOUTH_F` | **OO, W** (as in "blue", "you", "wow") | puckered, small round opening | puckered forward | puckered muzzle | puckered |
| `MOUTH_G` | **F, V** | upper teeth on lower lip | lower lip tucked up | lower lip tucked | lower lip tucked |
| `MOUTH_H` | **L** (long) | open, tongue tip behind upper teeth | open, tongue up | open, tongue up | open, tongue up |
| `JAW_OPEN` (optional) | jaw drop | lower jaw opens | lower jaw opens | jaw opens | jaw opens |

**Sculpting tips:**
- Turn on X-symmetry.
- Each shape key changes only the mouth area. Use a *Vertex Group* mask in the shape key settings to protect the rest of the face.
- Shapes should look good at 100 %. The script uses less for the gentler characters: Gigi 70 %, Mia 80 %, Elly 90 %.
- Model a mouth interior (dark pink), a teeth row and a tongue, so open shapes do not look empty.
- Animal mouths are small. Exaggerate the shapes slightly so they read at YouTube resolution on a phone.

Also make `BLINK` (both eyes closed), `BREATH` (a slight chest/belly swell) and brow keys. `kt_life.py` animates `BLINK` and `BREATH`.

## 2. Five-second test per character (do this before the real episode)

1. Record (or take from the animatic) "Hello, little explorers!" as `test_elly.wav`.
2. Run Rhubarb:
   ```bash
   rhubarb -f json --extendedShapes GHX -d hello.txt -o test_elly.json test_elly.wav
   ```
   `hello.txt` contains the text of the line.
3. Make a test `placement.csv`:
   ```text
   line,who,chorus,wav,offset_seconds,tempo
   1,elly,0,/full/path/test_elly.wav,0,1
   ```
4. In Blender, run `kt_lipsync.py` with `placement` = that CSV and `mouth` = the folder with `test_elly.json`.
5. Add the WAV in the Video Sequencer at frame 1, set Playback > Sync to *Sync to Audio*, and play.
6. Fix the shape keys until "H**e**llo" (C), "**l**ittle" (H), "ex**pl**orers" (A on P) all read clearly.

## 3. Production steps

| Step | Tool | Command / action | Settings | Output |
|---|---|---|---|---|
| 1 | Audacity | Clean every take; Normalize to −3 dB; Export | WAV 48 kHz mono 24-bit, 0.3 s silence at both ends | `voices/L###_<name>.wav` |
| 2 | Python + ffmpeg | `python3 tools/place_voice_lines.py --voices voices --out audio_out --fit` | `--fit` speeds up takes that are up to 12 % too long | stems, `placement.csv`, timed `.srt` |
| 3 | Rhubarb 1.13 | `python3 tools/run_rhubarb.py --rhubarb <path>/rhubarb --placement audio_out/placement.csv --out mouth` | Default recogniser `pocketSphinx` (English). Add `--recognizer phonetic` for giggles, roars, very high voices or sound-effect words ("Vroom", "Ribbit"). | `mouth/L###_<name>.json` |
| 4 | Blender | Scripting tab > open `tools/blender/kt_lipsync.py` > set `placement`, `mouth` > Run Script | `lead=1` (mouth 1 frame before the sound), `blend=2` (2-frame cross-fade). Use `frame_min`/`frame_max` to limit it to one scene. | Shape-key animation for all mouths |
| 5 | Blender | Polish: see the checklist below | Dope Sheet > Shape Key Editor; Graph Editor | Final mouths |
| 6 | Blender | `tools/blender/kt_life.py` > Run Script | `seed` changes the blink pattern | Blinks, breathing, secondary motion |

Every shot in `generated/SHOTLIST.md` lists:
- the lines in that shot, with exact frames;
- the WAV and dialogue-text file to use;
- the character-specific mouth notes;
- **"Check:"** lines naming the mouth shapes to verify by hand. Examples: closed lips on the B of "blue"; held letter shapes when spelling "R, E, D".

## 4. What the import script does

- Reads `placement.csv` to find where each recording sits on the episode timeline. The time of each mouth shape is: recording offset + Rhubarb time, converted to frames (frame 1 = 0:00).
- **Chorus lines** ("Everyone"): each character is driven by their own chorus take, with a 0–2 frame offset per character (`CHORUS_OFFSET`). That way five mouths do not open on the identical frame, which looks robotic. If you only have one mixed chorus file, it drives all five mouths.
- **Co-articulation:** shapes cross-fade over `blend` frames. **M/B/P (A) snaps shut** without a blend, because lips must really touch, or the sync looks wrong.
- **Amplitude per character** (`AMPLITUDE`): Gigi and Mia are gentler, Leo and Rio fuller.
- `JAW_OPEN` is keyed automatically from the shape (D = widest).
- **Re-running is safe.** Keys inside the re-imported range are replaced, so you can replace one take and run the script again.

## 5. Polish checklist (the difference between "OK" and "TV quality")

1. **Lead by 1–2 frames.** The mouth shape should appear slightly before the sound. The script does 1 frame; try 2 for hard consonants.
2. **M/B/P must close** for at least 2 frames: "**B**lue", "**M**ia", "a**pp**le", "**b**alloons".
3. **F/V** shows the teeth on the lower lip: "**f**riends", "**f**ish", "**v**room".
4. **Do not flap on every syllable.** Remove tiny 1-frame shapes in fast words; keep the vowels of the stressed words.
5. **Accents:**
   - On each stressed word, push `JAW_OPEN` +20 % and add a head nod and a brow lift 2 frames before the vowel.
   - Colour words (RED, BLUE, YELLOW, GREEN) always get the biggest accent.
6. **Spelled letters** ("R, E, D"): hold each letter's mouth for 6–8 frames, with a small head nod per letter. The exact shapes are listed per line in the shot list.
7. **Held vowels** ("Yaaaaay!", "Wheee!", "Wow!"): hold D or C with a slow 5 % jaw drift so the mouth does not freeze.
8. **Elly's trunk:** lift the trunk tip 5–10° on open vowels so the mouth stays visible. For Leo, keep the cheeks and whiskers following the jaw (a corrective shape key or a driver).
9. **Answer pauses** (3 s "Your turn!"): every mouth closed in a smile (X). The characters *listen* (lean in, paw, hand or trunk to the ear, slow blink, nods), but there are no mouth movements.
10. **Non-speakers:** mouths at rest, with small smiles and reactions. Never move a mouth that is not speaking.
11. **Brows and eyes carry the emotion.** Lip-sync alone looks dead. Match the shot's *Facial expression* notes.
12. **Check on a phone-sized screen.** Make a playblast: View > Viewport Render Animation, with Output set to FFmpeg MP4 and Audio AAC. Watch it on your phone. If a shape does not read, exaggerate it.

## 6. Alternatives

| Tool | When | Notes |
|---|---|---|
| **Faceit** (paid Blender add-on) | You want help creating the facial shape keys | Builds ARKit-style face shape keys on a mesh, with automatic lip-sync import. Rename or map its visemes to `MOUTH_A`–`H`, or adapt `CHAR_OBJECTS`/names in `kt_lipsync.py`. |
| **NVIDIA Audio2Face** | You have an RTX GPU and human-like faces | Gives realistic results for Rio and Mia. Less suited to the animal muzzles. |
| **Papagayo-NG** (free) | You prefer to place mouth shapes by hand on a waveform | Slower, but full control. |
| AI video lip-sync features | Only for rough previews of human faces | They do not use your rig and can change the character's design. |
