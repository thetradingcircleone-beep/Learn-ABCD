# KiddieTour character bible: Elly, Rio, Mia, Leo, Gigi

For each character this page covers:
1. the **lock text** (paste it unchanged into every prompt);
2. the reference image and turnaround prompt;
3. the 3D model and rig spec (for you or the artist you hire);
4. the animation prompt and movement rules (the "how this character moves" bible);
5. the voice prompt.

The lock text also lives in `characters.py`, which builds every shot prompt.

**Global style line** (start of every image or video prompt):
> Premium 3D animated preschool TV series style, soft rounded shapes, toy-like glossy materials, soft global illumination, gentle rim light, vibrant saturated colours, shallow depth of field, smooth natural cartoon motion with squash and stretch, 16:9 widescreen, 1920x1080

**Global negative prompt:**
> different character design, redesigned face, changed clothing, changed colours, extra limbs, extra fingers, missing limbs, fused characters, distorted face, melting features, asymmetrical eyes, realistic human skin, scary, dark, horror, text, watermark, logo, subtitles, blurry, flicker, morphing, sudden camera cuts

**Shared animation rules (all characters):**
- Never frozen: breathing, weight shifts and blinks at all times (`kt_life.py` adds the base layer).
- Anticipation before every action; overshoot and settle after.
- Squash and stretch on jumps and landings, at most about 15 %. Keep the volume.
- Look at the speaker. Listeners react with nods, smiles and small laughs.
- Gestures land on the **stressed word**, not at the start of a line.
- Arcs, not straight lines, for heads, hands, trunk and tails.
- Offset timing: never move two body parts on the same frame. Head first, then body, then ears, tail or hair (follow-through).
- Hold a clear pose for at least 6–8 frames on every key idea so a 2-year-old can read it.

---

## ELLY: main character, baby elephant

**Lock text:**
> ELLY: a baby elephant, soft grey with a slight blue tint, chubby round body, very large rounded ears with pink insides, big glossy dark-brown eyes with white sparkle highlights and small lashes, rosy pink cheeks, short curled trunk with soft wrinkle rings, white toenails, thin tail; wears a cone-shaped party cap with yellow and orange diagonal stripes, a curled tip, and a light-blue ruffled brim

**Reference:** `../assets/elly.png`. The episode brief says "baby blue elephant, yellow-and-blue cap". The supplied image is the master: a grey-blue elephant and a yellow/orange striped cap with a blue brim. Do not "correct" her to a bright blue colour.

**Turnaround prompt:**
```text
Using the attached image as the exact character design, create a character turnaround sheet of this baby
elephant for a 3D modeller: front, three-quarter, side and back views, standing on four legs, same scale,
plain light-grey background, flat even lighting, no text. Keep the face, eye shape, ear shape, trunk, cap
(yellow and orange stripes, curled tip, light-blue ruffled brim), colours and proportions identical. Do not
redesign.
```
**Expression sheet prompt:**
```text
Same character as the attached image, expression sheet with 8 heads in a grid: happy smile, big laugh, surprised
(eyes wide, mouth open), curious (head tilt), excited (eyes sparkling, trunk up), listening (eyes to the side,
gentle smile), proud, giggling with eyes closed. Identical design in every head, plain background, no text.
```

**3D model and rig spec:**
- About 0.9 m tall at the top of the cap. The head is about 45 % of the body height.
- Objects: `Elly_Body` (face shape keys live here), `Elly_Eye.L/R`, `Elly_Cap`, `Elly_Rig`.
- Bones: spine (3), neck (1), head, jaw, `trunk_01`–`trunk_06` (tentacle chain with an IK/spline control), `ear.L`/`ear.R` (2 each), 4 legs (Rigify horse-type limbs), `tail` (4), `cap` (follows head, with a 2-bone tip chain for jiggle), `eye_target`.
- Shape keys: `MOUTH_A`–`MOUTH_H`, `JAW_OPEN`, `BLINK`, `BLINK.L`, `BLINK.R`, `BROW_UP`, `BROW_DOWN`, `BROW_SAD`, `SMILE`, `CHEEK_PUFF`, `BREATH`.
- The mouth sits under the trunk. Make the lower lip clearly visible, and the mouth interior pink with a little tongue.

**Animation prompt / movement bible:**
```text
Elly, a cute baby elephant, moves like a happy toddler: bouncy, slightly clumsy, very expressive. Walk: 12-frame
steps, big up-and-down body bob, head bobs a frame after the body, ears flap softly on every step, trunk swings
in a loose figure-8, tail wiggles. Run: gallop with ears flapping like wings. Idle: breathing, slow ear fans,
trunk tip curls and uncurls, occasional weight shift from foot to foot. Talking: trunk is her hand: it waves
hello, points, sweeps wide on big ideas and curls to her ear when listening; small head nods on stressed words.
Happy: little stomps and hops, trunk up like a trumpet. Surprised: anticipation lean back, eyes pop wide, ears
flare forward. Laughing: shoulders bounce, eyes squeeze shut, trunk curls.
```
**Signature moves:** trunk wave, trunk point, trunk boop (balloon), water spray, trumpet toot with the trunk up, ear flap.
**Avoid:** stiff straight trunk, ears that never move, adult elephant weight, a cap that floats off the head.

**Voice prompt (ElevenLabs Voice Design or a casting brief):**
```text
A cute, sweet, soft cartoon voice for a baby elephant character in a preschool TV show. Bright and playful,
slightly breathy, warm and friendly, with a gentle giggle. Clear, slow English pronunciation for toddlers,
expressive and musical, rising with excitement and wonder. Not shrill, not robotic.
```
**Sample text:** "Hello, little explorers! Are you ready for a colourful adventure? Wow! Look at that beautiful rainbow!"
**Performance notes:** smiles audibly; "Wow!" is a held, gasping vowel; questions to the viewer are slow and clear; adds a tiny trumpet "toot" in excitement.

---

## RIO: little boy, adventurer

**Lock text:**
> RIO: a little boy about 4 years old, fluffy messy auburn-brown hair, big round brown eyes, rosy cheeks, open red zip hoodie with white drawstrings, plain white T-shirt, blue jeans rolled up at the ankles, red high-top sneakers with a white star and white laces, blue backpack with green trim

**Reference:** `../assets/rio.png`.

**Turnaround prompt:**
```text
Using the attached image as the exact character design, create a 3D-model turnaround sheet of this little boy:
front, three-quarter, side and back views, full body, A-pose with arms slightly out, same scale, plain light-grey
background, flat lighting, no text. Keep his fluffy auburn-brown hair, big brown eyes, red open hoodie with white
drawstrings, white T-shirt, rolled blue jeans, red star sneakers and blue-green backpack identical. Render him as
a soft 3D cartoon character, same proportions. Do not redesign.
```

**3D model and rig spec:**
- About 1.0 m tall, with a big head (about 1/3 of the height).
- Objects: `Rio_Head` (face shape keys), `Rio_Body`, `Rio_Hair`, `Rio_Backpack`, `Rio_Rig`.
- Rig: Rigify human or Mixamo skeleton, plus a `jaw` bone, `eye_target`, `hair_tuft` (2-bone chain), `backpack` (bone with a damped jiggle) and drawstring bones (2 each).
- Shape keys: `MOUTH_A`–`MOUTH_H`, `JAW_OPEN`, `BLINK` (+ L/R), brows (up, down, sad, determined), `SMILE`, `SMILE_WIDE`, `CHEEK_PUFF` (for "Vroom"), `BREATH`.

**Animation prompt / movement bible:**
```text
Rio, an energetic 4-year-old explorer, moves fast and bouncy, always ready for adventure. Walk: springy steps,
arms swing wide, backpack bounces with follow-through. Run: 8-frame stride, arms pumping, leaning forward. Idle:
rocks heel to toe, thumbs in backpack straps, looks around curiously. Talking: big open gestures, points with his
whole arm, fist pumps on "Let's go!", thumb to chest when introducing himself, crouches to look at small things.
Happy: jumps with both fists up. Thinking: taps chin. Playful: "drives" toy car with puffed cheeks, hops like a frog.
```
**Mixamo motions to use:** *Walking* (child, In Place), *Running*, *Jump*, *Happy Idle*, *Waving*, *Clapping*, *Silly Dancing*, *Victory*, *Pointing*. Download with Skin: off, Frames per Second: 24, In Place: on. Retarget in the NLA.
**Avoid:** adult proportions, teen faces, jeans changing to shorts, losing the backpack.

**Voice prompt:**
```text
A cheerful, energetic young boy cartoon voice for a preschool TV show: bright, curious, adventurous and friendly,
with quick excited energy and clear, simple English pronunciation. Playful and warm, with natural laughs.
Not whiny, not robotic.
```
**Sample text:** "Hi! I'm Rio! Come on, friends! Let's go! And a red toy car! Vroom, vroom!"
**Note:** if a voice tool will not create a child's voice, cast an adult voice actor who performs young cartoon boys. Most animated children's voices are performed this way. Alternatively, design an "adult performer doing a young cartoon boy" voice.

---

## MIA: little girl, the clever one

**Lock text:**
> MIA: a little girl about 4 years old, long wavy auburn-brown hair with side-swept bangs, pink headband with a big pink bow on her left side, big round brown eyes, rosy cheeks, pink short-sleeve shirt with a small white flower at the collar, purple overall dress with two yellow buttons and a white daisy on the bib pocket, white ankle socks, pink high-top sneakers with a white star

**Reference:** `../assets/mia.png`.

**Turnaround prompt:**
```text
Using the attached image as the exact character design, create a 3D-model turnaround sheet of this little girl:
front, three-quarter, side and back views, full body, A-pose, same scale, plain light-grey background, flat
lighting, no text. Keep her long wavy auburn-brown hair, pink headband and bow (on her left side), pink shirt
with white collar flower, purple overall dress with yellow buttons and white daisy pocket, white socks and pink
star sneakers identical. Render as a soft 3D cartoon character. Do not redesign.
```

**3D model and rig spec:**
- About 1.0 m tall.
- Objects: `Mia_Head` (face shape keys), `Mia_Body`, `Mia_Hair`, `Mia_Bow`, `Mia_Rig`.
- Rig: Rigify human or Mixamo skeleton, plus `jaw`, `eye_target`, hair chains `hair.L`/`hair.R`/`hair.back` (3 bones each, for follow-through), a `bow` bone and skirt bones (6 radial 2-bone chains), or use a cloth simulation baked per shot.
- Shape keys: as for Rio, plus `EYES_HAPPY_CLOSED` (her closed-eye smile) and `BROW_THINK`.

**Animation prompt / movement bible:**
```text
Mia, a sweet and clever 4-year-old girl, moves gracefully and happily: skips instead of walking, twirls when
excited so her skirt flares and her long wavy hair follows through. Idle: hands on hips or clasped under her chin,
gentle sway. Talking: clear teacher-like gestures, counts on her fingers, points to objects, spreads arms wide on
"everywhere", game-show host gestures to the cards, hand cupped to ear when asking the viewer. Happy: claps fast
and bounces on her toes. Listening: head tilt, warm smile, nods.
```
**Mixamo motions to use:** *Skipping*, *Happy Idle*, *Clapping*, *Spin* or *Twirl*, *Waving*, *Pointing*, *Hip Hop Dancing* (slowed down), *Jump*.
**Avoid:** bow moving to the other side, hair turning straight, dress colour shifting to pink.

**Voice prompt:**
```text
A sweet little girl cartoon voice for a preschool TV show: clear, friendly, gentle and enthusiastic, smart and
kind, with a smile in the voice and crisp, simple English pronunciation, like a friendly little teacher. Light
natural giggles. Not shrill, not robotic.
```
**Sample text:** "Hello! I'm Mia! Let's discover all the colours! That's right! The apple is RED!"

---

## LEO: baby lion cub, the funny one

**Lock text:**
> LEO: a baby lion cub, golden-orange fur, cream muzzle, cheeks and chest, a fluffy reddish-brown tuft of mane on top of his head, big round amber-brown eyes, small brown triangular nose, white whiskers, rounded ears, big soft paws, tail with a reddish-brown tuft

**Reference:** `../assets/leo.png`. Keep him distinctly KiddieTour's own cub: soft fur, big amber eyes, a tuft (not a full adult mane). Do not drift toward any well-known film lion.

**Turnaround prompt:**
```text
Using the attached image as the exact character design, create a turnaround sheet of this baby lion cub for a 3D
modeller: front, three-quarter, side and back views, standing on four paws and also sitting, same scale, plain
light-grey background, flat lighting, no text. Keep the golden fur, cream muzzle, fluffy reddish-brown mane tuft,
big amber eyes, whiskers, paws and tail tuft identical. Do not redesign.
```

**3D model and rig spec:**
- About 0.6 m tall sitting.
- Objects: `Leo_Body` (face shape keys), `Leo_Eye.L/R`, `Leo_Rig`.
- Rig: Rigify Wolf meta-rig, plus `jaw`, `mane_tuft` (2 bones), `ear.L`/`ear.R`, `tail` (5 bones with a tuft), whisker bones (optional) and `eye_target`.
- Shape keys: `MOUTH_A`–`MOUTH_H`, `JAW_OPEN`, `ROAR` (wide, teeth visible but tiny and cute), `BLINK` (+ L/R), brows, `SMILE`, `NOSE_CRINKLE`, `CHEEK_PUFF`, `TONGUE_LICK`, `BREATH`.
- Fur: the hair-curves fur look is lovely but slow on a laptop. Prefer a fur texture with sculpted clumps, plus hair curves only on the mane tuft and tail tuft.

**Animation prompt / movement bible:**
```text
Leo, a playful baby lion cub, moves like a bouncy kitten: pounces, bounds with front paws together then back paws
together, rolls on his back and wriggles with joy. Idle: sits, tail swishes and curls, ears twitch, paws knead.
Talking: paw gestures (raised claw on "Roar!", paw on tummy on "Yum!", swatting letters), head bobs, mischievous
grin. Little roars: anticipation inhale, chest puffs, mouth opens wide, whole body shakes slightly, then a proud
grin. Happy: jumps and spins. Funny: gets a butterfly on his nose and goes cross-eyed.
```
**Avoid:** scary roars, adult lion mane, sharp teeth, stiff tail.

**Voice prompt:**
```text
A funny, playful baby lion cub cartoon voice for a preschool TV show: slightly deeper and husky for a cub but still
young and cute, cheeky and energetic, with lots of giggles and small adorable roars ("rawr!") that are never scary.
Clear simple English pronunciation. Not robotic.
```
**Sample text:** "I'm Leo! Roar! Red like an apple! Yum! Wheee! Soft green grass!"

---

## GIGI: baby giraffe, gentle and curious

**Lock text:**
> GIGI: a baby giraffe, buttery yellow fur with soft rounded light-brown spots, long neck, two short ossicones with fuzzy brown tips, big glossy dark-brown eyes with long lashes, rosy cheeks, cream muzzle, short brown mane along the back of the neck, small brown hooves, thin tail with a brown tuft

**Reference:** none was supplied. Gigi must be designed **once**, before any other step, and that design then becomes her permanent reference.

**Design prompt** (attach `elly.png` and `leo.png` as style references so she matches the 3D style):
```text
Design a new character in exactly the same 3D animated style, lighting and level of cuteness as the attached
reference characters: GIGI, a cute baby giraffe for a preschool TV show. Buttery yellow fur with soft rounded
light-brown spots, long neck, two short ossicones with fuzzy brown tips, big glossy dark-brown eyes with long
lashes, rosy cheeks, cream muzzle, short brown mane along the back of the neck, small brown hooves, thin tail with a
brown tuft. Gentle, shy, sweet smile. Full body, standing, three-quarter view, plain light background, no text.
```
**What to do:**
1. Generate 8–12 options and pick one.
2. Make her turnaround sheet from that image, with the same prompt as the other animals.
3. Save the files as `refs/gigi_design.png` and `refs/gigi_turnaround.png`.
4. If her final colours differ from the lock text above, update the lock text in `characters.py` and run `python3 build_docs.py` so every prompt changes together.

**3D model and rig spec:**
- About 1.4 m tall to the ossicones.
- Objects: `Gigi_Body` (face shape keys), `Gigi_Eye.L/R`, `Gigi_Rig`.
- Rig: Rigify Horse meta-rig with a neck chain of 5–6 bones (`neck_01`…`neck_06`) controlled by a spline IK or a "neck bend" control, plus `jaw`, `ear.L`/`ear.R`, `tail` and `eye_target`.
- Shape keys: the mouth set (sculpt it small and gentle), `BLINK` (slow, with long lashes), `SMILE_SHY`, brows, `BREATH`.

**Animation prompt / movement bible:**
```text
Gigi, a gentle and curious baby giraffe, moves softly and a little wobbly on long legs: dainty trotting steps,
her long neck leads every movement with slow S-curves and follow-through, head tilts when curious, slow long
blinks with long lashes. Idle: neck sways gently, ears flick, tail swishes. Talking: nods and head bobs carry the
rhythm, nose points at things, lowers her head to the friends' level when speaking to them. Happy: little hops
with all four legs, neck stretched up. Shy: peeks from behind bushes, lifts one front hoof.
```
**Avoid:** fast jerky neck moves, adult giraffe proportions, spots changing pattern between shots. Bake the spot pattern into one texture, so it is always the same.

**Voice prompt:**
```text
A soft, innocent, adorable baby giraffe cartoon voice for a preschool TV show: gentle and sweet, a little shy,
with breathy wonder and soft excitement, tiny giggles ("hee hee"), clear slow English pronunciation. Light and
airy, the softest voice of the group. Not robotic.
```
**Sample text:** "And I'm Gigi! Hee hee! Ooh! It's so pretty! Yellow like the sunshine!"

---

## H. Keeping all five characters identical in every shot

**In the 3D pipeline:**
1. **One master file per character** (`characters/elly.blend` …). Every scene **links** the character, using File > Link + Library Override. It never appends a copy. When you fix the hat in the master file, every scene updates.
2. **Lock the masters:** after approval, set them read-only, or keep them in a `characters/approved/` folder. Change them only through a versioned save (`elly_v002.blend`).
3. **Materials:** use fixed colours. Write the RGB values in each material's name, e.g. `Elly_Skin_#A9B4C2`. No random or procedural colour noise that could change per scene.
4. **Same lighting template** linked into every scene, and the same colour management (AgX / Punchy) everywhere.
5. **Spots, stripes and patterns** are image textures painted once, not procedural textures.
6. **Accessory parenting:** the cap, bow and backpack are bone-parented. Run a turnaround check render after every rig change.
7. **Model sheet check:** render one lineup frame (all five, front view) from each scene file. Put the frames side by side before rendering the scene.

**In AI images and video** (concept, inserts):
1. Always attach the **same** reference images: the turnaround sheet plus the original image.
2. Paste the **lock text** unchanged, with the same words in the same order every time.
3. Use the tool's character or reference feature, where available. Examples:
   - Runway *References*
   - Kling *Elements* / multi-image reference
   - Midjourney character/omni reference
   - Gemini / ChatGPT image editing with the reference attached
4. Prefer **image-to-video** from an approved start frame (ideally a Blender render) over text-to-video.
5. Keep clips at 5–10 s. Drift grows with length.
6. Reject and regenerate any clip with a changed face, colour, accessory or proportion. Do not try to "fix it in the edit".
7. Keep a log of the seed, model version and settings for every approved clip.
