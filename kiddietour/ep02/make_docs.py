"""Writes SCRIPT.md (timecoded shooting script) from build/timeline.json."""
import json, os
from script import NAMES

HERE = os.path.dirname(os.path.abspath(__file__))
TL = json.load(open(os.path.join(HERE, 'build', 'timeline.json')))

TITLES = {
    'intro': 'Scene 1 - Magical Introduction', 'rainbow': 'Scene 2 - The Mysterious Rainbow',
    'red': 'Scene 3 - Red Garden', 'blue': 'Scene 4 - Blue Ocean', 'yellow': 'Scene 5 - Yellow Sunny Garden',
    'green': 'Scene 6 - Green Forest', 'game': 'Scene 7 - Colour Learning Game',
    'rhyme': 'Scene 7b - Colour Rhyme Time (sing-along)', 'finale': 'Scene 8 - Grand Colourful Finale'}
ACTION = {
    'logo_in': 'KiddieTour logo letters bounce in, sparkle chime', 'logo_out': 'Logo flies up and away',
    'enter': 'enters with name pop-up label', 'confetti': 'Confetti cannons burst', 'jump': 'happy jump',
    'title': 'Title card: "Elly\'s Colourful Adventure!"', 'transition': 'Rainbow iris wipe to next scene',
    'rainbow': 'Rainbow sweeps across the sky', 'point': 'leans and points toward it',
    'run': 'Friends run; camera tracks, background scrolls', 'arrive': 'Friends walk into the scene',
    'pop': 'pops in with sparkles and a label', 'touch': 'boops the balloon with her trunk',
    'word': 'Giant bouncing colour word', 'car_go': 'Toy car drives forward and back',
    'count': 'Counting badge appears', 'spell': 'Letters appear one by one',
    'splash': 'splashes water droplets', 'fish_jump': 'A fish leaps out of the sea',
    'hops': 'hops on the grass', 'frog_hop': 'Frog hops three times', 'cards': 'Four picture cards pop up',
    'answer': 'Correct card glows, arrow points, colour label', 'shuffle': 'Cards shuffle',
    'stars': 'SUPERSTAR! with spinning stars', 'dance': 'Everyone dances to the beat',
    'rhyme': 'Rhyme picture card', 'recap': 'Colour word flies up into the recap row',
    'fun': '"Learning is FUN!" title', 'wave': 'Everyone waves goodbye', 'logo_end': 'End logo + "See you next time"'}


def tc(x):
    x = round(x, 1)
    return f'{int(x // 60)}:{x - 60 * int(x // 60):04.1f}'


out = ['# KiddieTour Ep. 2 - Timecoded Script', '',
       f'Runtime **{tc(TL["total"])}** - generated from `build/timeline.json` (the same timeline that drives the render).', '']
for sc in TL['scenes']:
    out += [f'## {TITLES[sc["id"]]}  `{tc(sc["t0"])} - {tc(sc["t1"])}`', '', '| Time | Who | Line / Action |', '|---|---|---|']
    rows = []
    for L in TL['lines']:
        if L['scene'] == sc['id']:
            rows.append((L['t0'], f'**{NAMES[L["who"]]}**', f'"{L["text"]}"'))
    for e in TL['events']:
        if e['scene'] == sc['id']:
            arg = ' '.join(map(str, e['args']))
            who = arg.capitalize() if arg in NAMES else ''
            txt = ACTION.get(e['name'], e['name'])
            if e['name'] in ('pop', 'word', 'recap', 'rhyme', 'answer', 'count'):
                txt = f'{txt} ({arg})'
            rows.append((e['t'] - 0.001, who or '-', f'*{txt}*'))
    for p in TL['pauses']:
        if p['scene'] == sc['id']:
            rows.append((p['t0'], '-', f'*Pause {p["t1"] - p["t0"]:.0f}s for viewers to answer (countdown timer)*'))
    for t, w, x in sorted(rows):
        out.append(f'| {tc(max(0, t))} | {w} | {x} |')
    out.append('')
open(os.path.join(HERE, 'SCRIPT.md'), 'w').write('\n'.join(out))
print('SCRIPT.md written')
