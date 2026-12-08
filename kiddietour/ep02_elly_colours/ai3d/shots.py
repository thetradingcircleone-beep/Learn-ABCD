"""KiddieTour Ep 02 - AI 3D production kit.

Turns the episode timeline into a shot list for image-to-video AI tools (Kling, Google Veo,
Hailuo / MiniMax, Runway, Pika ...), then puts the generated clips back together with
Elly's voice, music, SFX, colour-word titles and subtitles.

  python3 shots.py prompts     # -> PROMPTS.md + shots.csv (one prompt per shot)
  python3 shots.py audio       # -> audio/shot_XX.wav (Elly's lines per shot, for lip-sync tools)
  python3 shots.py assemble    # clips/shot_XX.mp4 -> ../output/KiddieTour_Ep02_AI3D.mp4

Clips you have not generated yet are filled with the matching part of the 2.5D episode, so
you can assemble and watch at any point while you generate shots one by one.
Needs ../build/ from `python3 ../audio.py` (timeline + audio) for `audio` and `assemble`.
"""
import csv, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
EP = os.path.dirname(HERE)
BUILD = os.path.join(EP, 'build')
FONT = os.path.join(EP, 'Fredoka.ttf')
SR = 48000

ELLY = ("Elly, a cute baby elephant girl: soft sky-blue skin, very large floppy ears with pink insides, big sparkling blue eyes "
        "with long eyelashes, rosy pink cheeks, a small happy mouth with a pink tongue, a short soft trunk, chubby round body and "
        "legs, white toenails, a small tail with a dark navy tuft. She wears a baseball cap with a yellow front panel, blue side "
        "panels, a blue star on the front and a blue brim, and a yellow triangle bandana with blue dashed stitching and a blue star. "
        "Exactly the same design, colours and proportions as the attached Elly reference image")
STYLE = ("Premium 3D animated preschool cartoon, high-end CGI feature-film style, soft global illumination, warm cinematic "
         "lighting, gentle rim light, shallow depth of field, vibrant saturated colours, smooth cinematic camera movement, "
         "expressive eyes, natural blinking, natural trunk and ear movement, joyful child-friendly acting, 16:9")
NEG = ("text, letters, words, subtitles, watermark, logo, extra characters, extra limbs, deformed trunk, different hat, "
       "missing cap, grey skin, realistic elephant, scary, dark, blurry, flicker, redesign of the character")

# (id, start, end, scene, prompt, camera)  - start/end are episode seconds (they match build/timeline.json)
SHOTS = [
    (1, 0.0, 4.0, 'morning', "Sunrise in a magical green jungle, golden light rays through the trees, birds flying, colourful butterflies. A small cute mushroom-shaped house with a red cap with white spots, a round wooden door and a glowing round window, flower pots by the door. No character yet.", "slow push-in toward the house"),
    (2, 4.0, 9.5, 'morning', "The round door of the mushroom house opens and {E} walks out happily onto the path, then stretches big: trunk up, ears spread wide, eyes closed with a cute yawn.", "medium shot, gentle follow"),
    (3, 9.5, 14.0, 'morning', "{E} waves happily at the camera with one front foot, swinging her trunk, big smile, talking to the camera.", "medium close-up, eye level"),
    (4, 14.0, 20.6, 'morning', "{E} looks up at the sky and sees a shining rainbow appear, she gasps with wonder (mouth in an O, eyes wide, ears perked), then points her trunk at the rainbow and talks excitedly.", "slow tilt up from Elly to the rainbow and back"),
    (5, 20.6, 25.0, 'morning', "{E} jumps twice with joy, ears flapping, then walks happily along the path toward the rainbow, glancing back at the camera with a smile.", "wide shot, camera pans after her"),
    (6, 25.0, 31.0, 'red', "{E} walks under a big apple tree full of red apples and finds one shiny red apple sparkling on the grass. She stops, looks down with wide curious eyes and tilts her head.", "low angle, slow dolly in"),
    (7, 31.0, 36.5, 'red', "{E} gently picks up the shiny red apple with the tip of her trunk, lifts it beside her face and talks happily to the camera, showing the apple.", "medium close-up"),
    (8, 36.5, 40.2, 'red', "{E} holds the red apple in her trunk and bounces happily three times, then a big happy hop, sparkles around the apple.", "medium shot"),
    (9, 40.2, 45.2, 'red', "{E} dances happily holding the red apple in her trunk: swaying, little hops, ears bouncing, eyes squeezed in joy.", "medium wide, slight orbit"),
    (10, 45.2, 50.2, 'red', "{E} leans toward the camera holding the red apple, asks a question with raised eyebrows, then waits patiently with a sweet smile, gently nodding.", "push-in to close-up"),
    (11, 50.2, 52.0, 'red', "{E} does a happy jump with the red apple, celebrating, confetti sparkles.", "medium shot"),
    (12, 52.0, 56.0, 'yellow', "A beautiful garden full of tall bright yellow sunflowers swaying in the breeze under a blue sky. {E} stands among them, looks around amazed with wide eyes and a big smile.", "slow crane down through the sunflowers"),
    (13, 56.0, 60.0, 'yellow', "{E} points her trunk at a big yellow sunflower and talks happily to the camera.", "medium close-up, sunflower in frame"),
    (14, 60.0, 65.6, 'yellow', "{E} flaps her big ears and dances happily with the swaying sunflowers, little hops on the beat.", "medium wide, gentle orbit"),
    (15, 65.6, 70.6, 'yellow', "{E} leans toward the camera, raises her trunk and cheerfully invites the viewer to say a word, then waits with a smile, head tilting.", "push-in to close-up"),
    (16, 70.6, 73.0, 'yellow', "{E} jumps with joy among the sunflowers, celebrating.", "medium shot"),
    (17, 73.0, 77.6, 'blue', "A sparkling little river with lily pads and reeds, soft light. A glowing blue butterfly flutters around {E}; she watches it and greets it softly.", "medium shot, slow drift"),
    (18, 77.6, 81.4, 'blue', "{E} talks softly to the glowing blue butterfly, then the butterfly lands gently on the tip of her trunk.", "close-up on Elly and the butterfly"),
    (19, 81.4, 87.0, 'blue', "{E} giggles with the blue butterfly sitting on her trunk, then sways and sings sweetly, eyes closing happily.", "close-up, gentle sway"),
    (20, 87.0, 92.0, 'blue', "The glowing blue butterfly flies up off Elly's trunk and away over the river; {E} waves her trunk goodbye to it, smiling.", "medium shot, tilt up following the butterfly"),
    (21, 92.0, 97.8, 'green', "{E} walks into a lush green forest with tall trees, green leaves and soft green grass, light shafts through the canopy. She looks up at the trees, then down at the grass, talking happily.", "wide to medium, slow dolly"),
    (22, 97.8, 101.6, 'green', "{E} points her trunk up at the green leaves, down at the green grass and up at the green trees, talking cheerfully.", "medium shot"),
    (23, 101.6, 106.0, 'green', "{E} happily spins around twice on the green grass, ears flying out, giggling.", "medium wide"),
    (24, 106.0, 111.0, 'green', "{E} rolls happily on the soft green grass, then hops back up, giggling.", "wide shot, low angle"),
    (25, 111.0, 115.3, 'orange', "{E} walks to a small tree with round orange fruit, stretches up on tiptoes and picks a bright orange with her trunk.", "medium shot"),
    (26, 115.3, 120.3, 'orange', "{E} holds the bright round orange up high in her trunk and talks excitedly to the camera.", "medium close-up"),
    (27, 120.3, 124.0, 'orange', "{E} hops happily holding the orange, big smile.", "medium shot"),
    (28, 124.0, 127.6, 'purple', "{E} stands in a beautiful field of purple lavender flowers, reaches her trunk down and smells the flowers with eyes closed in delight.", "medium close-up, soft pastel sky"),
    (29, 127.6, 132.6, 'purple', "{E} looks at the camera and sweeps her trunk across the purple lavender field, talking happily.", "medium shot, slow push"),
    (30, 132.6, 136.0, 'purple', "{E} sways gently in the lavender field as purple petals float in the air.", "wide, slow drift"),
    (31, 136.0, 141.6, 'pink', "A group of pretty glowing pink butterflies flies in and circles around {E} in a flower meadow with pink blossom trees. She claps her front feet happily and talks.", "medium shot, slow orbit"),
    (32, 141.6, 147.0, 'pink', "{E} bounces happily as pink butterflies circle around her.", "medium wide"),
    (33, 147.0, 150.4, 'rainbow', "A huge glowing rainbow appears across a dreamy sky, magical sparkles and light rays fall. {E} stands on a little grassy hill looking up in awe.", "wide shot, slow push-in"),
    (34, 150.4, 155.9, 'rainbow', "{E} jumps with joy under the huge rainbow and talks excitedly to the camera.", "medium wide"),
    (35, 155.9, 161.4, 'rainbow', "{E} points her trunk at the rainbow colours one by one, the red band then orange band then yellow band glowing in turn as she names them.", "wide, rainbow and Elly in frame"),
    (36, 161.4, 166.6, 'rainbow', "{E} points her trunk at the rainbow colours one by one, the green band then blue band then purple band glowing in turn as she names them.", "wide, rainbow and Elly in frame"),
    (37, 166.6, 172.0, 'rainbow', "{E} points at the pink band glowing, then claps her front feet happily and praises the viewer with a big smile.", "medium shot"),
    (38, 172.0, 178.0, 'rainbow', "Magical stars and sparkles shower down, {E} jumps joyfully three times under the glowing rainbow. Dreamy, cinematic.", "wide shot"),
    (39, 178.0, 183.0, 'bye', "{E} dances happily in a sunny flower meadow, colourful butterflies circling her, rainbow in the background, talking to the camera.", "medium shot"),
    (40, 183.0, 187.2, 'bye', "{E} keeps dancing happily, ears bouncing, talking cheerfully.", "medium shot"),
    (41, 187.2, 192.5, 'bye', "{E} waves goodbye to the camera with her front foot and trunk, sweet smile.", "medium close-up"),
    (42, 192.5, 202.0, 'bye', "{E} keeps waving in the sunny meadow with the rainbow behind her as the camera slowly zooms out, butterflies around.", "slow zoom out to a wide shot"),
]

# on-screen colour words added at assembly time (AI video tools draw text badly)
WORDS = [(39.3, 44.5, 'RED', '#ef1d26', '#5a0710'), (46.9, 51.6, 'RED', '#ef1d26', '#5a0710'), (67.7, 72.6, 'YELLOW', '#ffd400', '#7a4b00'),
         (83.4, 88.5, 'BLUE', '#1f86f0', '#082c6a'), (101.1, 106.0, 'GREEN', '#2fbf3a', '#0b4a14'), (119.5, 124.0, 'ORANGE', '#ff8a00', '#6b2e00'),
         (131.0, 136.0, 'PURPLE', '#9b4dea', '#36105f'), (141.4, 147.0, 'PINK', '#ff5fa2', '#6e1040'),
         (156.6, 158.2, 'RED', '#ef1d26', '#5a0710'), (158.3, 159.9, 'ORANGE', '#ff8a00', '#6b2e00'), (160.0, 161.6, 'YELLOW', '#ffd400', '#7a4b00'),
         (161.7, 163.3, 'GREEN', '#2fbf3a', '#0b4a14'), (163.4, 165.0, 'BLUE', '#1f86f0', '#082c6a'), (165.1, 166.7, 'PURPLE', '#9b4dea', '#36105f'),
         (166.8, 168.8, 'PINK', '#ff5fa2', '#6e1040'), (171.9, 177.5, 'SUPERSTARS!', '#ffd400', '#7a2e8f')]


def timeline():
    return json.load(open(os.path.join(BUILD, 'timeline.json')))


def lines_in(tl, a, b):
    return [l for l in tl['lines'] if a <= l['t'] < b]


def check(tl):
    prev = 0.0
    for sid, a, b, *_ in SHOTS:
        assert abs(a - prev) < 1e-6, f'gap/overlap before shot {sid}'
        prev = b
        for l in lines_in(tl, a, b):
            if l['t'] + l['dur'] > b + 0.05:
                print(f'warning: shot {sid}: line "{l["text"]}" runs past the cut by {l["t"] + l["dur"] - b:.2f}s')
    assert abs(prev - tl['dur']) < 1e-6, 'shots do not cover the episode'


def prompts():
    tl = timeline() if os.path.exists(os.path.join(BUILD, 'timeline.json')) else None
    if tl:
        check(tl)
    rows, md = [], []
    md.append("# KiddieTour Ep 02 – AI 3D prompt pack\n")
    md.append("Generate each shot with an image-to-video tool, attaching **the Elly character reference image** to every shot. "
              "Save each clip as `clips/shot_XX.mp4`, for example `clips/shot_07.mp4`, then run `python3 shots.py assemble`.\n")
    md.append("## Settings for every shot\n")
    md.append(f"- **Character (paste into every prompt, already included below):** {ELLY}.")
    md.append(f"- **Style (already included below):** {STYLE}.")
    md.append(f"- **Negative prompt:** {NEG}.")
    md.append("- **Format:** 16:9, 1080p if the tool offers it. Generate 5 s or 10 s clips. The assembler trims each clip to the shot length, slowing short clips down slightly where needed.")
    md.append("- **Lip-sync:** for shots with dialogue, upload `audio/shot_XX.wav` to the tool's lip-sync feature, if it has one. Otherwise just prompt \"talking\", because the assembler always uses the episode's own voice track.")
    md.append("- **Keep text out of the video.** The colour words, such as RED, are added by the assembler.\n")
    md.append("## Shots\n")
    for sid, a, b, scene, p, cam in SHOTS:
        full = f"{p.replace('{E}', 'Elly')} Camera: {cam}. {ELLY}. {STYLE}."
        dlg = [l['text'] for l in lines_in(tl, a, b) if l['text']] if tl else []
        md.append(f"### Shot {sid:02d} · {scene.upper()} · {a:.1f}–{b:.1f}s ({b - a:.1f}s)\n")
        md.append(f"```\n{full}\n```")
        if dlg:
            md.append("**Elly says:** " + " / ".join(f"“{d}”" for d in dlg) + f" (lip-sync audio: `audio/shot_{sid:02d}.wav`)")
        md.append("")
        rows.append([f'{sid:02d}', scene, a, b, round(b - a, 2), full, NEG, ' / '.join(dlg)])
    open(os.path.join(HERE, 'PROMPTS.md'), 'w').write('\n'.join(md))
    with open(os.path.join(HERE, 'shots.csv'), 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['shot', 'scene', 'start', 'end', 'seconds', 'prompt', 'negative_prompt', 'dialogue']); w.writerows(rows)
    print(f'{len(SHOTS)} shots -> PROMPTS.md, shots.csv')


def audio():
    tl = timeline(); check(tl)
    d = os.path.join(HERE, 'audio'); os.makedirs(d, exist_ok=True)
    for sid, a, b, *_ in SHOTS:
        if lines_in(tl, a, b):
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', str(a), '-t', str(b - a), '-i', os.path.join(BUILD, 'stem_dialogue.wav'),
                            '-ac', '1', os.path.join(d, f'shot_{sid:02d}.wav')], check=True)
    print('lip-sync audio ->', d)


def assemble():
    tl = timeline(); check(tl)
    tmp = os.path.join(BUILD, 'ai3d'); os.makedirs(tmp, exist_ok=True)
    fallback = os.path.join(EP, 'output', 'KiddieTour_Ep02_Ellys_Rainbow_of_Colours.mp4')
    parts, used = [], 0
    norm = 'scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,fps=30,setsar=1,format=yuv420p'
    for sid, a, b, *_ in SHOTS:
        dur, out = b - a, os.path.join(tmp, f'part_{sid:02d}.mp4')
        clip = os.path.join(HERE, 'clips', f'shot_{sid:02d}.mp4')
        if os.path.exists(clip):
            used += 1
            cd = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', clip], capture_output=True, text=True).stdout)
            speed = min(1.0, cd / dur)          # stretch a clip that is too short (never speed up: just trim)
            vf = f'setpts=PTS/{speed:.5f},{norm}'
            src = ['-i', clip]
        else:
            vf, src = norm, ['-ss', str(a), '-i', fallback]
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', *src, '-t', f'{dur:.3f}', '-an', '-vf', vf, '-c:v', 'libx264', '-preset', 'fast', '-crf', '18', out], check=True)
        parts.append(out)
    lst = os.path.join(tmp, 'parts.txt'); open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
    draw = []
    have = {sid for sid, *_ in SHOTS if os.path.exists(os.path.join(HERE, 'clips', f'shot_{sid:02d}.mp4'))}
    for s, e, w, col, dark in WORDS:
        if not any(sid in have and a <= s < b for sid, a, b, *_ in SHOTS):
            continue                     # the 2.5D fill already shows this word
        alpha = f"if(lt(t,{s}+0.25),(t-{s})/0.25,if(gt(t,{e}-0.3),({e}-t)/0.3,1))"
        draw.append(f"drawtext=fontfile='{FONT}':text='{w}':fontsize=190:fontcolor={col}:borderw=16:bordercolor={dark}:shadowx=8:shadowy=12:shadowcolor=black@0.35"
                    f":x=(w-text_w)/2:y=110+12*sin(t*3):alpha='{alpha}':enable='between(t,{s},{e})'")
    out = os.path.join(EP, 'output', 'KiddieTour_Ep02_AI3D.mp4')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-i', os.path.join(BUILD, 'mix.wav'),
                    '-i', os.path.join(EP, 'output', 'kiddietour_ep02.en.srt'), '-filter_complex', '[0:v]' + (','.join(draw) or 'null') + '[v]',
                    '-map', '[v]', '-map', '1:a', '-map', '2:s', '-c:v', 'libx264', '-preset', 'slow', '-crf', '22', '-c:a', 'aac', '-b:a', '192k',
                    '-c:s', 'mov_text', '-metadata:s:s:0', 'language=eng', '-movflags', '+faststart', '-t', str(tl['dur']), out], check=True)
    print(f'{used}/{len(SHOTS)} AI clips used (the rest filled from the 2.5D episode) ->', out)


if __name__ == '__main__':
    {'prompts': prompts, 'audio': audio, 'assemble': assemble}[sys.argv[1] if len(sys.argv) > 1 else 'prompts']()
