"""Builds every generated production file from shots.py + the episode subtitles.

    python3 build_docs.py

Writes into generated/:
  SHOTLIST.md         complete shot-by-shot production cards (with lip-sync notes and prompts)
  AI_PROMPTS.md       just the image-to-video prompts, ready to copy
  shots.csv           shot table read by tools/blender/kt_scene_setup.py
  lines.csv           every dialogue line with time, frames, shot and voice direction
  dialogue_txt/       one .txt per line for Rhubarb Lip Sync's --dialogFile option
  voice_scripts/      one recording script per character
"""
import csv, os, re, shutil, sys

from shots import SHOTS, SETS, SET_COLOUR, NAMES, CAST, FPS, LINE_DIRECTION
from characters import STYLE, NEGATIVE, LOCK

HERE = os.path.dirname(os.path.abspath(__file__))
SRT = os.path.join(HERE, '..', 'output', 'episode02.en.srt')
OUT = os.path.join(HERE, 'generated')

SCENE_TITLES = {
    '01': 'Scene 1 - Magical Introduction', '02': 'Scene 2 - The Mysterious Rainbow', '03': 'Scene 3 - Red Colour',
    '04': 'Scene 4 - Blue Colour', '05': 'Scene 5 - Yellow Colour', '06': 'Scene 6 - Green Colour',
    '07': 'Scene 7 - Colour Learning Game', '07b': 'Scene 7b - Colour Rhyme Time (sing-along extension)',
    '08': 'Scene 8 - Grand Colourful Finale'}

WHO_KEY = {v: k for k, v in NAMES.items()}

# Rhubarb mouth shapes, for the per-line notes
SHAPE = {'A': 'A closed (M/B/P)', 'B': 'B teeth slightly open (EE, K, S, T)', 'C': 'C open (EH, AE)',
         'D': 'D wide open (AA)', 'E': 'E slightly rounded (AO, ER)', 'F': 'F puckered (OO, W)',
         'G': 'G lower lip under top teeth (F, V)', 'H': 'H tongue up (L)', 'X': 'X rest'}
LETTER_SHAPES = {'R': 'D>E', 'E': 'B', 'D': 'B>B', 'B': 'A>B', 'L': 'C>H', 'U': 'B>F', 'Y': 'F>D>B',
                 'O': 'E>F', 'W': 'A>C>H>B>F', 'G': 'B>B', 'N': 'C>B'}


def tc(x):
    m = int(x // 60)
    return f'{m}:{x - 60 * m:05.2f}'


def fr(x):
    return int(round(x * FPS)) + 1  # Blender frames start at 1


def parse_srt(path):
    def t(s):
        h, m, r = s.split(':')
        sec, ms = r.split(',')
        return int(h) * 3600 + int(m) * 60 + int(sec) + int(ms) / 1000
    lines = []
    for block in open(path, encoding='utf-8').read().strip().split('\n\n'):
        rows = block.strip().split('\n')
        a, b = rows[1].split(' --> ')
        who, text = ' '.join(rows[2:]).split(': ', 1)
        lines.append(dict(id=int(rows[0]), t0=t(a), t1=t(b), who=WHO_KEY[who], text=text))
    return lines


def direction(L):
    if L['id'] in LINE_DIRECTION:
        return LINE_DIRECTION[L['id']]
    txt = L['text']
    if L['who'] == 'all':
        return 'chorus, all five together, energetic and in rhythm'
    if re.fullmatch(r'(One|Two|Three)!', txt):
        return 'counting, punchy'
    if re.search(r'\b[A-Z], [A-Z]', txt):
        return 'spelling: each letter clear and separate, then the word with a happy lift'
    if txt.endswith('?'):
        return 'bright question, rising at the end'
    if txt.isupper() or re.search(r'\b[A-Z]{3,}\b', txt):
        return 'excited, stress the capitalised colour word'
    return 'happy, excited' if txt.endswith('!') else 'friendly'


def lip_notes(L):
    """Key mouth shapes to check by hand after Rhubarb has run."""
    txt = L['text']
    notes = []
    spelled = re.findall(r'\b([A-Z])(?=,)|\b([A-Z])(?=\. )', txt)
    letters = [a or b for a, b in spelled]
    if letters:
        notes.append('spelled letters, hold each mouth shape 6-8 frames: ' +
                     ', '.join(f'{c} = {LETTER_SHAPES.get(c, "?")}' for c in letters))
    for w in re.findall(r"[A-Za-z']+", txt):
        lw = w.lower()
        if len(w) == 1 and w in letters:
            continue
        if lw[0] in 'bmp':
            notes.append(f'"{w}": lips fully CLOSED (A) on the first frame of the word')
        elif lw[0] in 'fv':
            notes.append(f'"{w}": lower lip under top teeth (G)')
        elif lw[0] == 'w' or lw.startswith('oo') or lw in ('you', 'too', 'blue', 'roar'):
            notes.append(f'"{w}": puckered/rounded (F)')
        elif lw in ('wow', 'yaaaaay', 'yay', 'hooray', 'wheee', 'ooh'):
            notes.append(f'"{w}": big held vowel, widest open (D) with a head lift')
    seen, out = set(), []
    for n in notes:  # de-duplicate, keep order
        if n not in seen:
            seen.add(n)
            out.append(n)
    return out[:6]


def char_mouth(who):
    return {
        'elly': 'mouth under the trunk: drive MOUTH_* shape keys and lift the trunk tip 5-10 degrees on open '
                'vowels (D/C) so the mouth stays readable',
        'rio': 'full human viseme set, jaw bone rotation on D/C, slight head nod on stressed words',
        'mia': 'full human viseme set, softer amplitude (80%), cheeks lift on smiles',
        'leo': 'muzzle visemes plus jaw; whiskers and cheeks follow the jaw (corrective shape key)',
        'gigi': 'small soft visemes (70% amplitude), slow blinks, neck carries the rhythm',
    }[who]


def main():
    lines = parse_srt(SRT)
    assert len(lines) == 101, f'expected 101 lines, found {len(lines)}'

    # continuity checks
    for a, b in zip(SHOTS, SHOTS[1:]):
        if abs(a['t1'] - b['t0']) > 1e-6:
            sys.exit(f'gap/overlap between {a["id"]} ({a["t1"]}) and {b["id"]} ({b["t0"]})')
    for s in SHOTS:
        for c in s['cast']:
            if c not in s['body'] or c not in s['face']:
                sys.exit(f'{s["id"]}: {c} has no body/face animation (no frozen characters!)')

    # assign each line to the shot it starts in
    for L in lines:
        sh = [s for s in SHOTS if s['t0'] <= L['t0'] < s['t1']]
        if len(sh) != 1:
            sys.exit(f'line {L["id"]} not assigned to exactly one shot')
        s = sh[0]
        L['shot'] = s['id']
        L['dir'] = direction(L)
        if L['t1'] > s['t1'] + 0.05:
            sys.exit(f'line {L["id"]} runs past the end of shot {s["id"]}')
        speakers = CAST if L['who'] == 'all' else [L['who']]
        missing = [c for c in speakers if c not in s['cast']]
        if missing:
            sys.exit(f'line {L["id"]}: speaker(s) {missing} not in shot {s["id"]} cast')
        s.setdefault('lines', []).append(L)

    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(os.path.join(OUT, 'dialogue_txt'))
    os.makedirs(os.path.join(OUT, 'voice_scripts'))

    # ---------------------------------------------------------------- lines.csv + Rhubarb dialog files
    with open(os.path.join(OUT, 'lines.csv'), 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['line', 'shot', 'who', 't0', 't1', 'frame_start', 'frame_end', 'max_seconds', 'text',
                    'direction', 'wav_file'])
        shot_end = {s['id']: s['t1'] for s in SHOTS}
        for i, L in enumerate(lines):
            nxt = lines[i + 1]['t0'] if i + 1 < len(lines) else L['t1'] + 3
            # the most audio that fits before the next line and inside the shot
            L['slot'] = round(min(nxt, shot_end[L['shot']]) - L['t0'] - 0.15, 2)
            L['wav'] = f'L{L["id"]:03d}_{L["who"]}.wav'
            w.writerow([L['id'], L['shot'], L['who'], f'{L["t0"]:.3f}', f'{L["t1"]:.3f}', fr(L['t0']),
                        fr(L['t1']), L['slot'], L['text'], L['dir'], L['wav']])
            spoken = L['text']
            open(os.path.join(OUT, 'dialogue_txt', L['wav'][:-4] + '.txt'), 'w').write(spoken + '\n')

    # ---------------------------------------------------------------- shots.csv
    with open(os.path.join(OUT, 'shots.csv'), 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['shot', 'scene', 't0', 't1', 'frame_start', 'frame_end', 'seconds', 'set', 'cast', 'camera',
                    'transition'])
        for s in SHOTS:
            w.writerow([s['id'], s['id'].split('-')[0], s['t0'], s['t1'], fr(s['t0']), fr(s['t1']) - 1,
                        round(s['t1'] - s['t0'], 2), s['set'], ' '.join(s['cast']), s['cam'], s['trans']])

    # ---------------------------------------------------------------- voice scripts
    for who in CAST + ['all']:
        mine = [L for L in lines if L['who'] == who]
        out = [f'# Voice recording script: {NAMES[who]}', '',
               'Record each line as its own WAV file named exactly as shown (48 kHz, mono, 24-bit). Leave '
               '0.3 s of silence before and after. Record 3 takes and keep the best one. **Max** is the most '
               'time the line may take before the next line starts. If a take is longer, re-record it faster '
               'or let `tools/place_voice_lines.py --fit` speed it up slightly (max 12%).', '',
               '| File | Shot | Line | Direction | Max |', '|---|---|---|---|---|']
        if who == 'all':
            out[2] = ('Chorus lines: record EACH character saying the chorus line separately, using the '
                      'character name in place of `all` (for example `L007_elly.wav` ... `L007_gigi.wav`). '
                      '`place_voice_lines.py` mixes them into the chorus and every mouth is lip-synced to that '
                      'character\'s own take. ' + out[2])
        for L in mine:
            fname = f'L{L["id"]:03d}_<name>.wav` x5' if who == 'all' else L['wav'] + '`'
            out.append(f'| `{fname} | {L["shot"]} | "{L["text"]}" | {L["dir"]} | {L["slot"]:.1f}s |')
        open(os.path.join(OUT, 'voice_scripts', f'{who}.md'), 'w').write('\n'.join(out) + '\n')

    # ---------------------------------------------------------------- SHOTLIST.md + AI_PROMPTS.md
    md = ['# KiddieTour Ep. 2 - "Elly\'s Colourful Adventure" - 3D Shot List', '',
          f'**{len(SHOTS)} shots | {len(lines)} dialogue lines | runtime {tc(SHOTS[-1]["t1"])} | '
          f'{FPS} fps | 1920x1080 16:9**', '',
          'Generated by `build_docs.py` from `shots.py` and `../output/episode02.en.srt`. Do not edit by hand. '
          'Change `shots.py` and rebuild. The 2D animatic (`../output/*.mp4`) has exactly the same timing, so '
          'use it as your reference while animating.', '',
          'Times are episode timecodes (m:ss.ss). Frames are Blender frame numbers at 24 fps. Frame 1 = 0:00.',
          '', '## Scene index', '']
    scenes = []
    for s in SHOTS:
        sc = s['id'].split('-')[0]
        if not scenes or scenes[-1][0] != sc:
            scenes.append([sc, s['t0'], s['t1'], 0])
        scenes[-1][2] = s['t1']
        scenes[-1][3] += 1
    md += ['| Scene | Time | Shots |', '|---|---|---|']
    for sc, a, b, n in scenes:
        md.append(f'| {SCENE_TITLES[sc]} | {tc(a)} - {tc(b)} ({b - a:.1f}s) | {n} |')
    md.append('')

    prompts = ['# KiddieTour Ep. 2 - AI image-to-video prompts (one per shot)', '',
               'Use these **only** for the AI-assisted route or for non-dialogue inserts. Read README.md, step 7. '
               'Always attach the character reference images and paste the prompt unchanged. Negative prompt for '
               'every shot:', '', f'> {NEGATIVE}', '']
    cur = None
    for s in SHOTS:
        sc = s['id'].split('-')[0]
        if sc != cur:
            cur = sc
            md += [f'## {SCENE_TITLES[sc]}', '']
            prompts += [f'## {SCENE_TITLES[sc]}', '']
        dur = s['t1'] - s['t0']
        cast = ', '.join(NAMES[c] for c in s['cast']) or 'none (environment and graphics only)'
        md += [f'### Shot {s["id"]}  `{tc(s["t0"])} - {tc(s["t1"])}`  ({dur:.2f} s, frames '
               f'{fr(s["t0"])}-{fr(s["t1"]) - 1})', '',
               f'- **Set:** {SETS[s["set"]]}',
               f'- **Characters:** {cast}',
               f'- **Camera:** {s["cam"]}']
        if s['body']:
            md.append('- **Body animation:**')
            md += [f'  - *{NAMES[c]}*: {s["body"][c]}' for c in s['cast']]
            md.append('- **Facial expression:**')
            md += [f'  - *{NAMES[c]}*: {s["face"][c]}' for c in s['cast']]
        sl = s.get('lines', [])
        if sl:
            md.append('- **Dialogue and lip-sync:**')
            for L in sl:
                speakers = CAST if L['who'] == 'all' else [L['who']]
                md.append(f'  - **L{L["id"]:03d} {NAMES[L["who"]]}** `{tc(L["t0"])}-{tc(L["t1"])}` frames '
                          f'{fr(L["t0"])}-{fr(L["t1"])}: "{L["text"]}"  *({L["dir"]})*')
                src = (f'each character\'s own chorus take `L{L["id"]:03d}_<name>.wav` (offset 0-2 frames '
                       'between characters so the chorus does not look robotic)' if L['who'] == 'all'
                       else f'`{L["wav"]}`')
                md.append(f'    - Mouth: Rhubarb on {src} with `dialogue_txt/{L["wav"][:-4]}.txt`; '
                          + '; '.join(f'{NAMES[c]}: {char_mouth(c)}' for c in speakers) + '.')
                for n in lip_notes(L):
                    md.append(f'    - Check: {n}')
            listeners = [c for c in s['cast'] if not any(L['who'] in (c, 'all') for L in sl)]
            if listeners:
                md.append(f'  - Non-speakers ({", ".join(NAMES[c] for c in listeners)}): mouth at rest (X) in '
                          'a soft smile, eyes on the speaker, blink when heads turn, small nod on the speaker\'s '
                          'stressed word. Never let them freeze.')
        else:
            md.append('- **Dialogue and lip-sync:** none. All mouths at rest (X) or smiling; ' +
                      ('during the answer pause, characters look into the lens with a listening face. Do not '
                       'move their mouths.' if 'countdown' in s['gfx'] else 'no lip-sync keys in this shot.'))
        if 'countdown' in s['gfx'] and sl:
            md.append('  - Answer pause in this shot: after the question, mouths stay closed (X) with a smile; '
                      'animate listening (lean in, hand/trunk/paw to ear, slow blink, nod).')
        md += [f'- **Background animation:** {s["bg"]}',
               f'- **Motion graphics (edit stage):** {s["gfx"]}',
               f'- **Sound effects:** {s["sfx"]}',
               f'- **Transition:** {s["trans"]}', '']

        # AI prompt
        tint = SET_COLOUR.get(s['set'])
        who_txt = ' '.join(LOCK[c] + '.' for c in s['cast'])
        acts = ' '.join(f'{NAMES[c]}: {s["body"][c]}' for c in s['cast'])
        talk = ''
        if sl:
            talk = ' Talking: ' + ' '.join(
                f'{NAMES[L["who"]]} speaks "{L["text"]}" with natural mouth movement.' for L in sl)
        p = (f'{STYLE}. Shot duration {dur:.0f} seconds. Setting: {SETS[s["set"]]}'
             + (f', everything colour-themed {tint}' if tint else '') + '. '
             + (f'Characters (match the attached reference images exactly, do not redesign): {who_txt} '
                if s['cast'] else '')
             + (f'Action: {acts}' if acts else '') + talk
             + f' Background: {s["bg"]} Camera: {s["cam"]} No on-screen text.')
        p = re.sub(r'\s+', ' ', p).strip()
        md += ['<details><summary>Image-to-video prompt</summary>', '', '```text', p, '```', '', '</details>', '']
        prompts += [f'### Shot {s["id"]} ({dur:.1f}s)', '', '```text', p, '```', '']

    open(os.path.join(OUT, 'SHOTLIST.md'), 'w').write('\n'.join(md))
    open(os.path.join(OUT, 'AI_PROMPTS.md'), 'w').write('\n'.join(prompts))

    durs = [s['t1'] - s['t0'] for s in SHOTS]
    print(f'{len(SHOTS)} shots, {len(lines)} lines, all lines assigned; shot length '
          f'{min(durs):.1f}-{max(durs):.1f}s (mean {sum(durs) / len(durs):.1f}s); runtime {tc(SHOTS[-1]["t1"])}')


if __name__ == '__main__':
    main()
