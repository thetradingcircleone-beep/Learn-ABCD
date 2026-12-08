# KiddieTour Ep 02 – AI 3D prompt pack

Generate each shot with an image-to-video tool, attaching **the Elly character reference image** to every shot. Save each clip as `clips/shot_XX.mp4`, for example `clips/shot_07.mp4`, then run `python3 shots.py assemble`.

## Settings for every shot

- **Character (paste into every prompt, already included below):** Elly, a cute baby elephant girl: soft sky-blue skin, very large floppy ears with pink insides, big sparkling blue eyes with long eyelashes, rosy pink cheeks, a small happy mouth with a pink tongue, a short soft trunk, chubby round body and legs, white toenails, a small tail with a dark navy tuft. She wears a baseball cap with a yellow front panel, blue side panels, a blue star on the front and a blue brim, and a yellow triangle bandana with blue dashed stitching and a blue star. Exactly the same design, colours and proportions as the attached Elly reference image.
- **Style (already included below):** Premium 3D animated preschool cartoon, high-end CGI feature-film style, soft global illumination, warm cinematic lighting, gentle rim light, shallow depth of field, vibrant saturated colours, smooth cinematic camera movement, expressive eyes, natural blinking, natural trunk and ear movement, joyful child-friendly acting, 16:9.
- **Negative prompt:** text, letters, words, subtitles, watermark, logo, extra characters, extra limbs, deformed trunk, different hat, missing cap, grey skin, realistic elephant, scary, dark, blurry, flicker, redesign of the character.
- **Format:** 16:9, 1080p if the tool offers it. Generate 5 s or 10 s clips. The assembler trims each clip to the shot length, slowing short clips down slightly where needed.
- **Lip-sync:** for shots with dialogue, upload `audio/shot_XX.wav` to the tool's lip-sync feature, if it has one. Otherwise just prompt "talking", because the assembler always uses the episode's own voice track.
- **Keep text out of the video.** The colour words, such as RED, are added by the assembler.

## Shots

### Shot 01 · MORNING · 0.0–4.0s (4.0s)

```
Sunrise in a magical green jungle, golden light rays through the trees, birds flying, colourful butterflies. A small cute mushroom-shaped house with a red cap with white spots, a round wooden door and a glowing round window, flower pots by the door. No character yet. Camera: slow push-in toward the house. Elly, a cute baby elephant girl: soft sky-blue skin, very large floppy ears with pink insides, big sparkling blue eyes with long eyelashes, rosy pink cheeks, a small happy mouth with a pink tongue, a short soft trunk, chubby round body and legs, white toenails, a small tail with a dark navy tuft. She wears a baseball cap with a yellow front panel, blue side panels, a blue star on the front and a blue brim, and a yellow triangle bandana with blue dashed stitching and a blue star. Exactly the same design, colours and proportions as the attached Elly reference image. Premium 3D animated preschool cartoon, high-end CGI feature-film style, soft global illumination, warm cinematic lighting, gentle rim light, shallow depth of field, vibrant saturated colours, smooth cinematic camera movement, expressive eyes, natural blinking, natural trunk and ear movement, joyful child-friendly acting, 16:9.
```

### Shot 02 · MORNING · 4.0–9.5s (5.5s)

```
The round door of the mushroom house opens and Elly walks out happily onto the path, then stretches big: trunk up, ears spread wide, eyes closed with a cute yawn. Camera: medium shot, gentle follow. Elly, a cute baby elephant girl: soft sky-blue skin, very large floppy ears with pink insides, big sparkling blue eyes with long eyelashes, rosy pink cheeks, a small happy mouth with a pink tongue, a short soft trunk, chubby round body and legs, white toenails, a small tail with a dark navy tuft. She wears a baseball cap with a yellow front panel, blue side panels, a blue star on the front and a blue brim, and a yellow triangle bandana with blue dashed stitching and a blue star. Exactly the same design, colours and proportions as the attached Elly reference image. Premium 3D animated preschool cartoon, high-end CGI feature-film style, soft global illumination, warm cinematic lighting, gentle rim light, shallow depth of field, vibrant saturated colours, smooth cinematic camera movement, expressive eyes, natural blinking, natural trunk and ear movement, joyful child-friendly acting, 16:9.
```
**Elly says:** “(stretch) Mmmm… aaah!” (lip-sync audio: `audio/shot_02.wav`)

### Shot 03 · MORNING · 9.5–14.0s (4.5s)

```
Elly waves happily at the camera with one front foot, swinging her trunk, big smile, talking to the camera. Camera: medium close-up, eye level. Elly, a cute baby elephant girl: soft sky-blue skin, very large floppy ears with pink insides, big sparkling blue eyes with long eyelashes, rosy pink cheeks, a small happy mouth with a pink tongue, a short soft trunk, chubby round body and legs, white toenails, a small tail with a dark navy tuft. She wears a baseball cap with a yellow front panel, blue side panels, a blue star on the front and a blue brim, and a yellow triangle bandana with blue dashed stitching and a blue star. Exactly the same design, colours and proportions as the attached Elly reference image. Premium 3D animated preschool cartoon, high-end CGI feature-film style, soft global illumination, warm cinematic lighting, gentle rim light, shallow depth of field, vibrant saturated colours, smooth cinematic camera movement, expressive eyes, natural blinking, natural trunk and ear movement, joyful child-friendly acting, 16:9.
```
**Elly says:** “Good morning, everyone! What a beautiful day!” (lip-sync audio: `audio/shot_03.wav`)

### Shot 04 · MORNING · 14.0–20.6s (6.6s)

```
Elly looks up at the sky and sees a shining rainbow appear, she gasps with wonder (mouth in an O, eyes wide, ears perked), then points her trunk at the rainbow and talks excitedly. Camera: slow tilt up from Elly to the rainbow and back. Elly, a cute baby elephant girl: soft sky-blue skin, very large floppy ears with pink insides, big sparkling blue eyes with long eyelashes, rosy pink cheeks, a small happy mouth with a pink tongue, a short soft trunk, chubby round body and legs, white toenails, a small tail with a dark navy tuft. She wears a baseball cap with a yellow front panel, blue side panels, a blue star on the front and a blue brim, and a yellow triangle bandana with blue dashed stitching and a blue star. Exactly the same design, colours and proportions as the attached Elly reference image. Premium 3D animated preschool cartoon, high-end CGI feature-film style, soft global illumination, warm cinematic lighting, gentle rim light, shallow depth of field, vibrant saturated colours, smooth cinematic camera movement, expressive eyes, natural blinking, natural trunk and ear movement, joyful child-friendly acting, 16:9.
```
**Elly says:** “Ooh!” / “Wow! A beautiful rainbow! I want to see its colours!” / “Yippee!” (lip-sync audio: `audio/shot_04.wav`)

### Shot 05 · MORNING · 20.6–25.0s (4.4s)

```
Elly jumps twice with joy, ears flapping, then walks happily along the path toward the rainbow, glancing back at the camera with a smile. Camera: wide shot, camera pans after her. Elly, a cute baby elephant girl: soft sky-blue skin, very large floppy ears with pink insides, big sparkling blue eyes with long eyelashes, rosy pink cheeks, a small happy mouth with a pink tongue, a short soft trunk, chubby round body and legs, white toenails, a small tail with a dark navy tuft. She wears a baseball cap with a yellow front panel, blue side panels, a blue star on the front and a blue brim, and a yellow triangle bandana with blue dashed stitching and a blue star. Exactly the same design, colours and proportions as the attached Elly reference image. Premium 3D animated preschool cartoon, high-end CGI feature-film style, soft global illumination, warm cinematic lighting, gentle rim light, shallow depth of field, vibrant saturated colours, smooth cinematic camera movement, expressive eyes, natural blinking, natural trunk and ear movement, joyful child-friendly acting, 16:9.
```

### Shot 06 · RED · 25.0–31.0s (6.0s)

```
Elly walks under a big apple tree full of red apples and finds one shiny red apple sparkling on the grass. She stops, looks down with wide curious eyes and tilts her head. Camera: low angle, slow dolly in. Elly, a cute baby elephant girl: soft sky-blue skin, very large floppy ears with pink insides, big sparkling blue eyes with long eyelashes, rosy pink cheeks, a small happy mouth with a pink tongue, a short soft trunk, chubby round body and legs, white toenails, a small tail with a dark navy tuft. She wears a baseball cap with a yellow front panel, blue side panels, a blue star on the front and a blue brim, and a yellow triangle bandana with blue dashed stitching and a blue star. Exactly the same design, colours and proportions as the attached Elly reference image. Premium 3D animated preschool cartoon, high-end CGI feature-film style, soft global illumination, warm cinematic lighting, gentle rim light, shallow depth of field, vibrant saturated colours, smooth cinematic camera movement, expressive eyes, natural blinking, natural trunk and ear movement, joyful child-friendly acting, 16:9.
```
**Elly says:** “Look!” / “What is this?” (lip-sync audio: `audio/shot_06.wav`)

### Shot 07 · RED · 31.0–36.5s (5.5s)

```
Elly gently picks up the shiny red apple with the tip of her trunk, lifts it beside her face and talks happily to the camera, showing the apple. Camera: medium close-up. Elly, a cute baby elephant girl: soft sky-blue skin, very large floppy ears with pink insides, big sparkling blue eyes with long eyelashes, rosy pink cheeks, a small happy mouth with a pink tongue, a short soft trunk, chubby round body and legs, white toenails, a small tail with a dark navy tuft. She wears a baseball cap with a yellow front panel, blue side panels, a blue star on the front and a blue brim, and a yellow triangle bandana with blue dashed stitching and a blue star. Exactly the same design, colours and proportions as the attached Elly reference image. Premium 3D animated preschool cartoon, high-end CGI feature-film style, soft global illumination, warm cinematic lighting, gentle rim light, shallow depth of field, vibrant saturated colours, smooth cinematic camera movement, expressive eyes, natural blinking, natural trunk and ear movement, joyful child-friendly acting, 16:9.
```
**Elly says:** “It is an APPLE!” / “And its colour is RED!” (lip-sync audio: `audio/shot_07.wav`)

### Shot 08 · RED · 36.5–40.2s (3.7s)

```
Elly holds the red apple in her trunk and bounces happily three times, then a big happy hop, sparkles around the apple. Camera: medium shot. Elly, a cute baby elephant girl: soft sky-blue skin, very large floppy ears with pink insides, big sparkling blue eyes with long eyelashes, rosy pink cheeks, a small happy mouth with a pink tongue, a short soft trunk, chubby round body and legs, white toenails, a small tail with a dark navy tuft. She wears a baseball cap with a yellow front panel, blue side panels, a blue star on the front and a blue brim, and a yellow triangle bandana with blue dashed stitching and a blue star. Exactly the same design, colours and proportions as the attached Elly reference image. Premium 3D animated preschool cartoon, high-end CGI feature-film style, soft global illumination, warm cinematic lighting, gentle rim light, shallow depth of field, vibrant saturated colours, smooth cinematic camera movement, expressive eyes, natural blinking, natural trunk and ear movement, joyful child-friendly acting, 16:9.
```
**Elly says:** “R…” / “E…” / “D…” / “RED!” (lip-sync audio: `audio/shot_08.wav`)

### Shot 09 · RED · 40.2–45.2s (5.0s)

```
Elly dances happily holding the red apple in her trunk: swaying, little hops, ears bouncing, eyes squeezed in joy. Camera: medium wide, slight orbit. Elly, a cute baby elephant girl: soft sky-blue skin, very large floppy ears with pink insides, big sparkling blue eyes with long eyelashes, rosy pink cheeks, a small happy mouth with a pink tongue, a short soft trunk, chubby round body and legs, white toenails, a small tail with a dark navy tuft. She wears a baseball cap with a yellow front panel, blue side panels, a blue star on the front and a blue brim, and a yellow triangle bandana with blue dashed stitching and a blue star. Exactly the same design, colours and proportions as the attached Elly reference image. Premium 3D animated preschool cartoon, high-end CGI feature-film style, soft global illumination, warm cinematic lighting, gentle rim light, shallow depth of field, vibrant saturated colours, smooth cinematic camera movement, expressive eyes, natural blinking, natural trunk and ear movement, joyful child-friendly acting, 16:9.
```

### Shot 10 · RED · 45.2–50.2s (5.0s)

```
Elly leans toward the camera holding the red apple, asks a question with raised eyebrows, then waits patiently with a sweet smile, gently nodding. Camera: push-in to close-up. Elly, a cute baby elephant girl: soft sky-blue skin, very large floppy ears with pink insides, big sparkling blue eyes with long eyelashes, rosy pink cheeks, a small happy mouth with a pink tongue, a short soft trunk, chubby round body and legs, white toenails, a small tail with a dark navy tuft. She wears a baseball cap with a yellow front panel, blue side panels, a blue star on the front and a blue brim, and a yellow triangle bandana with blue dashed stitching and a blue star. Exactly the same design, colours and proportions as the attached Elly reference image. Premium 3D animated preschool cartoon, high-end CGI feature-film style, soft global illumination, warm cinematic lighting, gentle rim light, shallow depth of field, vibrant saturated colours, smooth cinematic camera movement, expressive eyes, natural blinking, natural trunk and ear movement, joyful child-friendly acting, 16:9.
```
**Elly says:** “Can you say RED?” (lip-sync audio: `audio/shot_10.wav`)

### Shot 11 · RED · 50.2–52.0s (1.8s)

```
Elly does a happy jump with the red apple, celebrating, confetti sparkles. Camera: medium shot. Elly, a cute baby elephant girl: soft sky-blue skin, very large floppy ears with pink insides, big sparkling blue eyes with long eyelashes, rosy pink cheeks, a small happy mouth with a pink tongue, a short soft trunk, chubby round body and legs, white toenails, a small tail with a dark navy tuft. She wears a baseball cap with a yellow front panel, blue side panels, a blue star on the front and a blue brim, and a yellow triangle bandana with blue dashed stitching and a blue star. Exactly the same design, colours and proportions as the attached Elly reference image. Premium 3D animated preschool cartoon, high-end CGI feature-film style, soft global illumination, warm cinematic lighting, gentle rim light, shallow depth of field, vibrant saturated colours, smooth cinematic camera movement, expressive eyes, natural blinking, natural trunk and ear movement, joyful child-friendly acting, 16:9.
```
**Elly says:** “Yay! RED!” (lip-sync audio: `audio/shot_11.wav`)

### Shot 12 · YELLOW · 52.0–56.0s (4.0s)

```
A beautiful garden full of tall bright yellow sunflowers swaying in the breeze under a blue sky. Elly stands among them, looks around amazed with wide eyes and a big smile. Camera: slow crane down through the sunflowers. Elly, a cute baby elephant girl: soft sky-blue skin, very large floppy ears with pink insides, big sparkling blue eyes with long eyelashes, rosy pink cheeks, a small happy mouth with a pink tongue, a short soft trunk, chubby round body and legs, white toenails, a small tail with a dark navy tuft. She wears a baseball cap with a yellow front panel, blue side panels, a blue star on the front and a blue brim, and a yellow triangle bandana with blue dashed stitching and a blue star. Exactly the same design, colours and proportions as the attached Elly reference image. Premium 3D animated preschool cartoon, high-end CGI feature-film style, soft global illumination, warm cinematic lighting, gentle rim light, shallow depth of field, vibrant saturated colours, smooth cinematic camera movement, expressive eyes, natural blinking, natural trunk and ear movement, joyful child-friendly acting, 16:9.
```
**Elly says:** “Wow! Beautiful flowers!” (lip-sync audio: `audio/shot_12.wav`)

### Shot 13 · YELLOW · 56.0–60.0s (4.0s)

```
Elly points her trunk at a big yellow sunflower and talks happily to the camera. Camera: medium close-up, sunflower in frame. Elly, a cute baby elephant girl: soft sky-blue skin, very large floppy ears with pink insides, big sparkling blue eyes with long eyelashes, rosy pink cheeks, a small happy mouth with a pink tongue, a short soft trunk, chubby round body and legs, white toenails, a small tail with a dark navy tuft. She wears a baseball cap with a yellow front panel, blue side panels, a blue star on the front and a blue brim, and a yellow triangle bandana with blue dashed stitching and a blue star. Exactly the same design, colours and proportions as the attached Elly reference image. Premium 3D animated preschool cartoon, high-end CGI feature-film style, soft global illumination, warm cinematic lighting, gentle rim light, shallow depth of field, vibrant saturated colours, smooth cinematic camera movement, expressive eyes, natural blinking, natural trunk and ear movement, joyful child-friendly acting, 16:9.
```
**Elly says:** “Yellow! Yellow is the colour of the sunflower!” (lip-sync audio: `audio/shot_13.wav`)

### Shot 14 · YELLOW · 60.0–65.6s (5.6s)

```
Elly flaps her big ears and dances happily with the swaying sunflowers, little hops on the beat. Camera: medium wide, gentle orbit. Elly, a cute baby elephant girl: soft sky-blue skin, very large floppy ears with pink insides, big sparkling blue eyes with long eyelashes, rosy pink cheeks, a small happy mouth with a pink tongue, a short soft trunk, chubby round body and legs, white toenails, a small tail with a dark navy tuft. She wears a baseball cap with a yellow front panel, blue side panels, a blue star on the front and a blue brim, and a yellow triangle bandana with blue dashed stitching and a blue star. Exactly the same design, colours and proportions as the attached Elly reference image. Premium 3D animated preschool cartoon, high-end CGI feature-film style, soft global illumination, warm cinematic lighting, gentle rim light, shallow depth of field, vibrant saturated colours, smooth cinematic camera movement, expressive eyes, natural blinking, natural trunk and ear movement, joyful child-friendly acting, 16:9.
```

### Shot 15 · YELLOW · 65.6–70.6s (5.0s)

```
Elly leans toward the camera, raises her trunk and cheerfully invites the viewer to say a word, then waits with a smile, head tilting. Camera: push-in to close-up. Elly, a cute baby elephant girl: soft sky-blue skin, very large floppy ears with pink insides, big sparkling blue eyes with long eyelashes, rosy pink cheeks, a small happy mouth with a pink tongue, a short soft trunk, chubby round body and legs, white toenails, a small tail with a dark navy tuft. She wears a baseball cap with a yellow front panel, blue side panels, a blue star on the front and a blue brim, and a yellow triangle bandana with blue dashed stitching and a blue star. Exactly the same design, colours and proportions as the attached Elly reference image. Premium 3D animated preschool cartoon, high-end CGI feature-film style, soft global illumination, warm cinematic lighting, gentle rim light, shallow depth of field, vibrant saturated colours, smooth cinematic camera movement, expressive eyes, natural blinking, natural trunk and ear movement, joyful child-friendly acting, 16:9.
```
**Elly says:** “Everybody say YELLOW!” (lip-sync audio: `audio/shot_15.wav`)

### Shot 16 · YELLOW · 70.6–73.0s (2.4s)

```
Elly jumps with joy among the sunflowers, celebrating. Camera: medium shot. Elly, a cute baby elephant girl: soft sky-blue skin, very large floppy ears with pink insides, big sparkling blue eyes with long eyelashes, rosy pink cheeks, a small happy mouth with a pink tongue, a short soft trunk, chubby round body and legs, white toenails, a small tail with a dark navy tuft. She wears a baseball cap with a yellow front panel, blue side panels, a blue star on the front and a blue brim, and a yellow triangle bandana with blue dashed stitching and a blue star. Exactly the same design, colours and proportions as the attached Elly reference image. Premium 3D animated preschool cartoon, high-end CGI feature-film style, soft global illumination, warm cinematic lighting, gentle rim light, shallow depth of field, vibrant saturated colours, smooth cinematic camera movement, expressive eyes, natural blinking, natural trunk and ear movement, joyful child-friendly acting, 16:9.
```
**Elly says:** “YELLOW!” (lip-sync audio: `audio/shot_16.wav`)

### Shot 17 · BLUE · 73.0–77.6s (4.6s)

```
A sparkling little river with lily pads and reeds, soft light. A glowing blue butterfly flutters around Elly; she watches it and greets it softly. Camera: medium shot, slow drift. Elly, a cute baby elephant girl: soft sky-blue skin, very large floppy ears with pink insides, big sparkling blue eyes with long eyelashes, rosy pink cheeks, a small happy mouth with a pink tongue, a short soft trunk, chubby round body and legs, white toenails, a small tail with a dark navy tuft. She wears a baseball cap with a yellow front panel, blue side panels, a blue star on the front and a blue brim, and a yellow triangle bandana with blue dashed stitching and a blue star. Exactly the same design, colours and proportions as the attached Elly reference image. Premium 3D animated preschool cartoon, high-end CGI feature-film style, soft global illumination, warm cinematic lighting, gentle rim light, shallow depth of field, vibrant saturated colours, smooth cinematic camera movement, expressive eyes, natural blinking, natural trunk and ear movement, joyful child-friendly acting, 16:9.
```
**Elly says:** “Hello, little butterfly!” (lip-sync audio: `audio/shot_17.wav`)

### Shot 18 · BLUE · 77.6–81.4s (3.8s)

```
Elly talks softly to the glowing blue butterfly, then the butterfly lands gently on the tip of her trunk. Camera: close-up on Elly and the butterfly. Elly, a cute baby elephant girl: soft sky-blue skin, very large floppy ears with pink insides, big sparkling blue eyes with long eyelashes, rosy pink cheeks, a small happy mouth with a pink tongue, a short soft trunk, chubby round body and legs, white toenails, a small tail with a dark navy tuft. She wears a baseball cap with a yellow front panel, blue side panels, a blue star on the front and a blue brim, and a yellow triangle bandana with blue dashed stitching and a blue star. Exactly the same design, colours and proportions as the attached Elly reference image. Premium 3D animated preschool cartoon, high-end CGI feature-film style, soft global illumination, warm cinematic lighting, gentle rim light, shallow depth of field, vibrant saturated colours, smooth cinematic camera movement, expressive eyes, natural blinking, natural trunk and ear movement, joyful child-friendly acting, 16:9.
```
**Elly says:** “You are BLUE! Just like me!” (lip-sync audio: `audio/shot_18.wav`)

### Shot 19 · BLUE · 81.4–87.0s (5.6s)

```
Elly giggles with the blue butterfly sitting on her trunk, then sways and sings sweetly, eyes closing happily. Camera: close-up, gentle sway. Elly, a cute baby elephant girl: soft sky-blue skin, very large floppy ears with pink insides, big sparkling blue eyes with long eyelashes, rosy pink cheeks, a small happy mouth with a pink tongue, a short soft trunk, chubby round body and legs, white toenails, a small tail with a dark navy tuft. She wears a baseball cap with a yellow front panel, blue side panels, a blue star on the front and a blue brim, and a yellow triangle bandana with blue dashed stitching and a blue star. Exactly the same design, colours and proportions as the attached Elly reference image. Premium 3D animated preschool cartoon, high-end CGI feature-film style, soft global illumination, warm cinematic lighting, gentle rim light, shallow depth of field, vibrant saturated colours, smooth cinematic camera movement, expressive eyes, natural blinking, natural trunk and ear movement, joyful child-friendly acting, 16:9.
```
**Elly says:** “Hee hee hee!” / “♪ Blue, blue, beautiful blue! ♪” (lip-sync audio: `audio/shot_19.wav`)

### Shot 20 · BLUE · 87.0–92.0s (5.0s)

```
The glowing blue butterfly flies up off Elly's trunk and away over the river; Elly waves her trunk goodbye to it, smiling. Camera: medium shot, tilt up following the butterfly. Elly, a cute baby elephant girl: soft sky-blue skin, very large floppy ears with pink insides, big sparkling blue eyes with long eyelashes, rosy pink cheeks, a small happy mouth with a pink tongue, a short soft trunk, chubby round body and legs, white toenails, a small tail with a dark navy tuft. She wears a baseball cap with a yellow front panel, blue side panels, a blue star on the front and a blue brim, and a yellow triangle bandana with blue dashed stitching and a blue star. Exactly the same design, colours and proportions as the attached Elly reference image. Premium 3D animated preschool cartoon, high-end CGI feature-film style, soft global illumination, warm cinematic lighting, gentle rim light, shallow depth of field, vibrant saturated colours, smooth cinematic camera movement, expressive eyes, natural blinking, natural trunk and ear movement, joyful child-friendly acting, 16:9.
```

### Shot 21 · GREEN · 92.0–97.8s (5.8s)

```
Elly walks into a lush green forest with tall trees, green leaves and soft green grass, light shafts through the canopy. She looks up at the trees, then down at the grass, talking happily. Camera: wide to medium, slow dolly. Elly, a cute baby elephant girl: soft sky-blue skin, very large floppy ears with pink insides, big sparkling blue eyes with long eyelashes, rosy pink cheeks, a small happy mouth with a pink tongue, a short soft trunk, chubby round body and legs, white toenails, a small tail with a dark navy tuft. She wears a baseball cap with a yellow front panel, blue side panels, a blue star on the front and a blue brim, and a yellow triangle bandana with blue dashed stitching and a blue star. Exactly the same design, colours and proportions as the attached Elly reference image. Premium 3D animated preschool cartoon, high-end CGI feature-film style, soft global illumination, warm cinematic lighting, gentle rim light, shallow depth of field, vibrant saturated colours, smooth cinematic camera movement, expressive eyes, natural blinking, natural trunk and ear movement, joyful child-friendly acting, 16:9.
```
**Elly says:** “Look at the trees!” / “The grass is GREEN!” (lip-sync audio: `audio/shot_21.wav`)

### Shot 22 · GREEN · 97.8–101.6s (3.8s)

```
Elly points her trunk up at the green leaves, down at the green grass and up at the green trees, talking cheerfully. Camera: medium shot. Elly, a cute baby elephant girl: soft sky-blue skin, very large floppy ears with pink insides, big sparkling blue eyes with long eyelashes, rosy pink cheeks, a small happy mouth with a pink tongue, a short soft trunk, chubby round body and legs, white toenails, a small tail with a dark navy tuft. She wears a baseball cap with a yellow front panel, blue side panels, a blue star on the front and a blue brim, and a yellow triangle bandana with blue dashed stitching and a blue star. Exactly the same design, colours and proportions as the attached Elly reference image. Premium 3D animated preschool cartoon, high-end CGI feature-film style, soft global illumination, warm cinematic lighting, gentle rim light, shallow depth of field, vibrant saturated colours, smooth cinematic camera movement, expressive eyes, natural blinking, natural trunk and ear movement, joyful child-friendly acting, 16:9.
```
**Elly says:** “Green leaves, green grass, green trees!” (lip-sync audio: `audio/shot_22.wav`)

### Shot 23 · GREEN · 101.6–106.0s (4.4s)

```
Elly happily spins around twice on the green grass, ears flying out, giggling. Camera: medium wide. Elly, a cute baby elephant girl: soft sky-blue skin, very large floppy ears with pink insides, big sparkling blue eyes with long eyelashes, rosy pink cheeks, a small happy mouth with a pink tongue, a short soft trunk, chubby round body and legs, white toenails, a small tail with a dark navy tuft. She wears a baseball cap with a yellow front panel, blue side panels, a blue star on the front and a blue brim, and a yellow triangle bandana with blue dashed stitching and a blue star. Exactly the same design, colours and proportions as the attached Elly reference image. Premium 3D animated preschool cartoon, high-end CGI feature-film style, soft global illumination, warm cinematic lighting, gentle rim light, shallow depth of field, vibrant saturated colours, smooth cinematic camera movement, expressive eyes, natural blinking, natural trunk and ear movement, joyful child-friendly acting, 16:9.
```
**Elly says:** “Wheee!” (lip-sync audio: `audio/shot_23.wav`)

### Shot 24 · GREEN · 106.0–111.0s (5.0s)

```
Elly rolls happily on the soft green grass, then hops back up, giggling. Camera: wide shot, low angle. Elly, a cute baby elephant girl: soft sky-blue skin, very large floppy ears with pink insides, big sparkling blue eyes with long eyelashes, rosy pink cheeks, a small happy mouth with a pink tongue, a short soft trunk, chubby round body and legs, white toenails, a small tail with a dark navy tuft. She wears a baseball cap with a yellow front panel, blue side panels, a blue star on the front and a blue brim, and a yellow triangle bandana with blue dashed stitching and a blue star. Exactly the same design, colours and proportions as the attached Elly reference image. Premium 3D animated preschool cartoon, high-end CGI feature-film style, soft global illumination, warm cinematic lighting, gentle rim light, shallow depth of field, vibrant saturated colours, smooth cinematic camera movement, expressive eyes, natural blinking, natural trunk and ear movement, joyful child-friendly acting, 16:9.
```

### Shot 25 · ORANGE · 111.0–115.3s (4.3s)

```
Elly walks to a small tree with round orange fruit, stretches up on tiptoes and picks a bright orange with her trunk. Camera: medium shot. Elly, a cute baby elephant girl: soft sky-blue skin, very large floppy ears with pink insides, big sparkling blue eyes with long eyelashes, rosy pink cheeks, a small happy mouth with a pink tongue, a short soft trunk, chubby round body and legs, white toenails, a small tail with a dark navy tuft. She wears a baseball cap with a yellow front panel, blue side panels, a blue star on the front and a blue brim, and a yellow triangle bandana with blue dashed stitching and a blue star. Exactly the same design, colours and proportions as the attached Elly reference image. Premium 3D animated preschool cartoon, high-end CGI feature-film style, soft global illumination, warm cinematic lighting, gentle rim light, shallow depth of field, vibrant saturated colours, smooth cinematic camera movement, expressive eyes, natural blinking, natural trunk and ear movement, joyful child-friendly acting, 16:9.
```

### Shot 26 · ORANGE · 115.3–120.3s (5.0s)

```
Elly holds the bright round orange up high in her trunk and talks excitedly to the camera. Camera: medium close-up. Elly, a cute baby elephant girl: soft sky-blue skin, very large floppy ears with pink insides, big sparkling blue eyes with long eyelashes, rosy pink cheeks, a small happy mouth with a pink tongue, a short soft trunk, chubby round body and legs, white toenails, a small tail with a dark navy tuft. She wears a baseball cap with a yellow front panel, blue side panels, a blue star on the front and a blue brim, and a yellow triangle bandana with blue dashed stitching and a blue star. Exactly the same design, colours and proportions as the attached Elly reference image. Premium 3D animated preschool cartoon, high-end CGI feature-film style, soft global illumination, warm cinematic lighting, gentle rim light, shallow depth of field, vibrant saturated colours, smooth cinematic camera movement, expressive eyes, natural blinking, natural trunk and ear movement, joyful child-friendly acting, 16:9.
```
**Elly says:** “Wow! An ORANGE!” / “Its colour is ORANGE!” (lip-sync audio: `audio/shot_26.wav`)

### Shot 27 · ORANGE · 120.3–124.0s (3.7s)

```
Elly hops happily holding the orange, big smile. Camera: medium shot. Elly, a cute baby elephant girl: soft sky-blue skin, very large floppy ears with pink insides, big sparkling blue eyes with long eyelashes, rosy pink cheeks, a small happy mouth with a pink tongue, a short soft trunk, chubby round body and legs, white toenails, a small tail with a dark navy tuft. She wears a baseball cap with a yellow front panel, blue side panels, a blue star on the front and a blue brim, and a yellow triangle bandana with blue dashed stitching and a blue star. Exactly the same design, colours and proportions as the attached Elly reference image. Premium 3D animated preschool cartoon, high-end CGI feature-film style, soft global illumination, warm cinematic lighting, gentle rim light, shallow depth of field, vibrant saturated colours, smooth cinematic camera movement, expressive eyes, natural blinking, natural trunk and ear movement, joyful child-friendly acting, 16:9.
```

### Shot 28 · PURPLE · 124.0–127.6s (3.6s)

```
Elly stands in a beautiful field of purple lavender flowers, reaches her trunk down and smells the flowers with eyes closed in delight. Camera: medium close-up, soft pastel sky. Elly, a cute baby elephant girl: soft sky-blue skin, very large floppy ears with pink insides, big sparkling blue eyes with long eyelashes, rosy pink cheeks, a small happy mouth with a pink tongue, a short soft trunk, chubby round body and legs, white toenails, a small tail with a dark navy tuft. She wears a baseball cap with a yellow front panel, blue side panels, a blue star on the front and a blue brim, and a yellow triangle bandana with blue dashed stitching and a blue star. Exactly the same design, colours and proportions as the attached Elly reference image. Premium 3D animated preschool cartoon, high-end CGI feature-film style, soft global illumination, warm cinematic lighting, gentle rim light, shallow depth of field, vibrant saturated colours, smooth cinematic camera movement, expressive eyes, natural blinking, natural trunk and ear movement, joyful child-friendly acting, 16:9.
```
**Elly says:** “Mmmm!” (lip-sync audio: `audio/shot_28.wav`)

### Shot 29 · PURPLE · 127.6–132.6s (5.0s)

```
Elly looks at the camera and sweeps her trunk across the purple lavender field, talking happily. Camera: medium shot, slow push. Elly, a cute baby elephant girl: soft sky-blue skin, very large floppy ears with pink insides, big sparkling blue eyes with long eyelashes, rosy pink cheeks, a small happy mouth with a pink tongue, a short soft trunk, chubby round body and legs, white toenails, a small tail with a dark navy tuft. She wears a baseball cap with a yellow front panel, blue side panels, a blue star on the front and a blue brim, and a yellow triangle bandana with blue dashed stitching and a blue star. Exactly the same design, colours and proportions as the attached Elly reference image. Premium 3D animated preschool cartoon, high-end CGI feature-film style, soft global illumination, warm cinematic lighting, gentle rim light, shallow depth of field, vibrant saturated colours, smooth cinematic camera movement, expressive eyes, natural blinking, natural trunk and ear movement, joyful child-friendly acting, 16:9.
```
**Elly says:** “Look at these beautiful PURPLE flowers!” (lip-sync audio: `audio/shot_29.wav`)

### Shot 30 · PURPLE · 132.6–136.0s (3.4s)

```
Elly sways gently in the lavender field as purple petals float in the air. Camera: wide, slow drift. Elly, a cute baby elephant girl: soft sky-blue skin, very large floppy ears with pink insides, big sparkling blue eyes with long eyelashes, rosy pink cheeks, a small happy mouth with a pink tongue, a short soft trunk, chubby round body and legs, white toenails, a small tail with a dark navy tuft. She wears a baseball cap with a yellow front panel, blue side panels, a blue star on the front and a blue brim, and a yellow triangle bandana with blue dashed stitching and a blue star. Exactly the same design, colours and proportions as the attached Elly reference image. Premium 3D animated preschool cartoon, high-end CGI feature-film style, soft global illumination, warm cinematic lighting, gentle rim light, shallow depth of field, vibrant saturated colours, smooth cinematic camera movement, expressive eyes, natural blinking, natural trunk and ear movement, joyful child-friendly acting, 16:9.
```

### Shot 31 · PINK · 136.0–141.6s (5.6s)

```
A group of pretty glowing pink butterflies flies in and circles around Elly in a flower meadow with pink blossom trees. She claps her front feet happily and talks. Camera: medium shot, slow orbit. Elly, a cute baby elephant girl: soft sky-blue skin, very large floppy ears with pink insides, big sparkling blue eyes with long eyelashes, rosy pink cheeks, a small happy mouth with a pink tongue, a short soft trunk, chubby round body and legs, white toenails, a small tail with a dark navy tuft. She wears a baseball cap with a yellow front panel, blue side panels, a blue star on the front and a blue brim, and a yellow triangle bandana with blue dashed stitching and a blue star. Exactly the same design, colours and proportions as the attached Elly reference image. Premium 3D animated preschool cartoon, high-end CGI feature-film style, soft global illumination, warm cinematic lighting, gentle rim light, shallow depth of field, vibrant saturated colours, smooth cinematic camera movement, expressive eyes, natural blinking, natural trunk and ear movement, joyful child-friendly acting, 16:9.
```
**Elly says:** “And these pretty PINK butterflies!” (lip-sync audio: `audio/shot_31.wav`)

### Shot 32 · PINK · 141.6–147.0s (5.4s)

```
Elly bounces happily as pink butterflies circle around her. Camera: medium wide. Elly, a cute baby elephant girl: soft sky-blue skin, very large floppy ears with pink insides, big sparkling blue eyes with long eyelashes, rosy pink cheeks, a small happy mouth with a pink tongue, a short soft trunk, chubby round body and legs, white toenails, a small tail with a dark navy tuft. She wears a baseball cap with a yellow front panel, blue side panels, a blue star on the front and a blue brim, and a yellow triangle bandana with blue dashed stitching and a blue star. Exactly the same design, colours and proportions as the attached Elly reference image. Premium 3D animated preschool cartoon, high-end CGI feature-film style, soft global illumination, warm cinematic lighting, gentle rim light, shallow depth of field, vibrant saturated colours, smooth cinematic camera movement, expressive eyes, natural blinking, natural trunk and ear movement, joyful child-friendly acting, 16:9.
```

### Shot 33 · RAINBOW · 147.0–150.4s (3.4s)

```
A huge glowing rainbow appears across a dreamy sky, magical sparkles and light rays fall. Elly stands on a little grassy hill looking up in awe. Camera: wide shot, slow push-in. Elly, a cute baby elephant girl: soft sky-blue skin, very large floppy ears with pink insides, big sparkling blue eyes with long eyelashes, rosy pink cheeks, a small happy mouth with a pink tongue, a short soft trunk, chubby round body and legs, white toenails, a small tail with a dark navy tuft. She wears a baseball cap with a yellow front panel, blue side panels, a blue star on the front and a blue brim, and a yellow triangle bandana with blue dashed stitching and a blue star. Exactly the same design, colours and proportions as the attached Elly reference image. Premium 3D animated preschool cartoon, high-end CGI feature-film style, soft global illumination, warm cinematic lighting, gentle rim light, shallow depth of field, vibrant saturated colours, smooth cinematic camera movement, expressive eyes, natural blinking, natural trunk and ear movement, joyful child-friendly acting, 16:9.
```

### Shot 34 · RAINBOW · 150.4–155.9s (5.5s)

```
Elly jumps with joy under the huge rainbow and talks excitedly to the camera. Camera: medium wide. Elly, a cute baby elephant girl: soft sky-blue skin, very large floppy ears with pink insides, big sparkling blue eyes with long eyelashes, rosy pink cheeks, a small happy mouth with a pink tongue, a short soft trunk, chubby round body and legs, white toenails, a small tail with a dark navy tuft. She wears a baseball cap with a yellow front panel, blue side panels, a blue star on the front and a blue brim, and a yellow triangle bandana with blue dashed stitching and a blue star. Exactly the same design, colours and proportions as the attached Elly reference image. Premium 3D animated preschool cartoon, high-end CGI feature-film style, soft global illumination, warm cinematic lighting, gentle rim light, shallow depth of field, vibrant saturated colours, smooth cinematic camera movement, expressive eyes, natural blinking, natural trunk and ear movement, joyful child-friendly acting, 16:9.
```
**Elly says:** “Wow! I found all the colours!” / “Let's say all the colours together!” (lip-sync audio: `audio/shot_34.wav`)

### Shot 35 · RAINBOW · 155.9–161.4s (5.5s)

```
Elly points her trunk at the rainbow colours one by one, the red band then orange band then yellow band glowing in turn as she names them. Camera: wide, rainbow and Elly in frame. Elly, a cute baby elephant girl: soft sky-blue skin, very large floppy ears with pink insides, big sparkling blue eyes with long eyelashes, rosy pink cheeks, a small happy mouth with a pink tongue, a short soft trunk, chubby round body and legs, white toenails, a small tail with a dark navy tuft. She wears a baseball cap with a yellow front panel, blue side panels, a blue star on the front and a blue brim, and a yellow triangle bandana with blue dashed stitching and a blue star. Exactly the same design, colours and proportions as the attached Elly reference image. Premium 3D animated preschool cartoon, high-end CGI feature-film style, soft global illumination, warm cinematic lighting, gentle rim light, shallow depth of field, vibrant saturated colours, smooth cinematic camera movement, expressive eyes, natural blinking, natural trunk and ear movement, joyful child-friendly acting, 16:9.
```
**Elly says:** “RED!” / “ORANGE!” / “YELLOW!” (lip-sync audio: `audio/shot_35.wav`)

### Shot 36 · RAINBOW · 161.4–166.6s (5.2s)

```
Elly points her trunk at the rainbow colours one by one, the green band then blue band then purple band glowing in turn as she names them. Camera: wide, rainbow and Elly in frame. Elly, a cute baby elephant girl: soft sky-blue skin, very large floppy ears with pink insides, big sparkling blue eyes with long eyelashes, rosy pink cheeks, a small happy mouth with a pink tongue, a short soft trunk, chubby round body and legs, white toenails, a small tail with a dark navy tuft. She wears a baseball cap with a yellow front panel, blue side panels, a blue star on the front and a blue brim, and a yellow triangle bandana with blue dashed stitching and a blue star. Exactly the same design, colours and proportions as the attached Elly reference image. Premium 3D animated preschool cartoon, high-end CGI feature-film style, soft global illumination, warm cinematic lighting, gentle rim light, shallow depth of field, vibrant saturated colours, smooth cinematic camera movement, expressive eyes, natural blinking, natural trunk and ear movement, joyful child-friendly acting, 16:9.
```
**Elly says:** “GREEN!” / “BLUE!” / “PURPLE!” (lip-sync audio: `audio/shot_36.wav`)

### Shot 37 · RAINBOW · 166.6–172.0s (5.4s)

```
Elly points at the pink band glowing, then claps her front feet happily and praises the viewer with a big smile. Camera: medium shot. Elly, a cute baby elephant girl: soft sky-blue skin, very large floppy ears with pink insides, big sparkling blue eyes with long eyelashes, rosy pink cheeks, a small happy mouth with a pink tongue, a short soft trunk, chubby round body and legs, white toenails, a small tail with a dark navy tuft. She wears a baseball cap with a yellow front panel, blue side panels, a blue star on the front and a blue brim, and a yellow triangle bandana with blue dashed stitching and a blue star. Exactly the same design, colours and proportions as the attached Elly reference image. Premium 3D animated preschool cartoon, high-end CGI feature-film style, soft global illumination, warm cinematic lighting, gentle rim light, shallow depth of field, vibrant saturated colours, smooth cinematic camera movement, expressive eyes, natural blinking, natural trunk and ear movement, joyful child-friendly acting, 16:9.
```
**Elly says:** “PINK!” / “Amazing! You are all superstars!” (lip-sync audio: `audio/shot_37.wav`)

### Shot 38 · RAINBOW · 172.0–178.0s (6.0s)

```
Magical stars and sparkles shower down, Elly jumps joyfully three times under the glowing rainbow. Dreamy, cinematic. Camera: wide shot. Elly, a cute baby elephant girl: soft sky-blue skin, very large floppy ears with pink insides, big sparkling blue eyes with long eyelashes, rosy pink cheeks, a small happy mouth with a pink tongue, a short soft trunk, chubby round body and legs, white toenails, a small tail with a dark navy tuft. She wears a baseball cap with a yellow front panel, blue side panels, a blue star on the front and a blue brim, and a yellow triangle bandana with blue dashed stitching and a blue star. Exactly the same design, colours and proportions as the attached Elly reference image. Premium 3D animated preschool cartoon, high-end CGI feature-film style, soft global illumination, warm cinematic lighting, gentle rim light, shallow depth of field, vibrant saturated colours, smooth cinematic camera movement, expressive eyes, natural blinking, natural trunk and ear movement, joyful child-friendly acting, 16:9.
```

### Shot 39 · BYE · 178.0–183.0s (5.0s)

```
Elly dances happily in a sunny flower meadow, colourful butterflies circling her, rainbow in the background, talking to the camera. Camera: medium shot. Elly, a cute baby elephant girl: soft sky-blue skin, very large floppy ears with pink insides, big sparkling blue eyes with long eyelashes, rosy pink cheeks, a small happy mouth with a pink tongue, a short soft trunk, chubby round body and legs, white toenails, a small tail with a dark navy tuft. She wears a baseball cap with a yellow front panel, blue side panels, a blue star on the front and a blue brim, and a yellow triangle bandana with blue dashed stitching and a blue star. Exactly the same design, colours and proportions as the attached Elly reference image. Premium 3D animated preschool cartoon, high-end CGI feature-film style, soft global illumination, warm cinematic lighting, gentle rim light, shallow depth of field, vibrant saturated colours, smooth cinematic camera movement, expressive eyes, natural blinking, natural trunk and ear movement, joyful child-friendly acting, 16:9.
```
**Elly says:** “Today we learned so many beautiful colours!” (lip-sync audio: `audio/shot_39.wav`)

### Shot 40 · BYE · 183.0–187.2s (4.2s)

```
Elly keeps dancing happily, ears bouncing, talking cheerfully. Camera: medium shot. Elly, a cute baby elephant girl: soft sky-blue skin, very large floppy ears with pink insides, big sparkling blue eyes with long eyelashes, rosy pink cheeks, a small happy mouth with a pink tongue, a short soft trunk, chubby round body and legs, white toenails, a small tail with a dark navy tuft. She wears a baseball cap with a yellow front panel, blue side panels, a blue star on the front and a blue brim, and a yellow triangle bandana with blue dashed stitching and a blue star. Exactly the same design, colours and proportions as the attached Elly reference image. Premium 3D animated preschool cartoon, high-end CGI feature-film style, soft global illumination, warm cinematic lighting, gentle rim light, shallow depth of field, vibrant saturated colours, smooth cinematic camera movement, expressive eyes, natural blinking, natural trunk and ear movement, joyful child-friendly acting, 16:9.
```
**Elly says:** “Learning is fun when we learn together!” (lip-sync audio: `audio/shot_40.wav`)

### Shot 41 · BYE · 187.2–192.5s (5.3s)

```
Elly waves goodbye to the camera with her front foot and trunk, sweet smile. Camera: medium close-up. Elly, a cute baby elephant girl: soft sky-blue skin, very large floppy ears with pink insides, big sparkling blue eyes with long eyelashes, rosy pink cheeks, a small happy mouth with a pink tongue, a short soft trunk, chubby round body and legs, white toenails, a small tail with a dark navy tuft. She wears a baseball cap with a yellow front panel, blue side panels, a blue star on the front and a blue brim, and a yellow triangle bandana with blue dashed stitching and a blue star. Exactly the same design, colours and proportions as the attached Elly reference image. Premium 3D animated preschool cartoon, high-end CGI feature-film style, soft global illumination, warm cinematic lighting, gentle rim light, shallow depth of field, vibrant saturated colours, smooth cinematic camera movement, expressive eyes, natural blinking, natural trunk and ear movement, joyful child-friendly acting, 16:9.
```
**Elly says:** “Bye-bye, my little friends!” / “See you in the next KiddieTour adventure!” (lip-sync audio: `audio/shot_41.wav`)

### Shot 42 · BYE · 192.5–202.0s (9.5s)

```
Elly keeps waving in the sunny meadow with the rainbow behind her as the camera slowly zooms out, butterflies around. Camera: slow zoom out to a wide shot. Elly, a cute baby elephant girl: soft sky-blue skin, very large floppy ears with pink insides, big sparkling blue eyes with long eyelashes, rosy pink cheeks, a small happy mouth with a pink tongue, a short soft trunk, chubby round body and legs, white toenails, a small tail with a dark navy tuft. She wears a baseball cap with a yellow front panel, blue side panels, a blue star on the front and a blue brim, and a yellow triangle bandana with blue dashed stitching and a blue star. Exactly the same design, colours and proportions as the attached Elly reference image. Premium 3D animated preschool cartoon, high-end CGI feature-film style, soft global illumination, warm cinematic lighting, gentle rim light, shallow depth of field, vibrant saturated colours, smooth cinematic camera movement, expressive eyes, natural blinking, natural trunk and ear movement, joyful child-friendly acting, 16:9.
```
