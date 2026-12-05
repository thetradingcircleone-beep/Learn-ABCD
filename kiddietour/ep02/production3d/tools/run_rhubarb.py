#!/usr/bin/env python3
"""Run Rhubarb Lip Sync on every placed voice recording.

    python3 tools/run_rhubarb.py --rhubarb "C:/Tools/Rhubarb-Lip-Sync-1.13.0-Windows/rhubarb.exe" \
        --placement audio_out/placement.csv --out mouth/

For every row of placement.csv this runs:

    rhubarb -r <recognizer> -f json --extendedShapes GHX \
            -d generated/dialogue_txt/L###_<who>.txt -o mouth/L###_<name>.json L###_<name>.wav

The dialogue text (-d) helps Rhubarb choose the right mouth shapes. Use
`--recognizer phonetic` for takes where pocketSphinx gives poor results (very
squeaky or heavily pitched cartoon voices, giggles and sound effects).
Files that already have a .json are skipped unless you pass --force.
"""
import argparse, csv, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
TXT = os.path.join(HERE, '..', 'generated', 'dialogue_txt')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--rhubarb', default='rhubarb', help='path to the rhubarb executable')
    ap.add_argument('--placement', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--recognizer', default='pocketSphinx', choices=['pocketSphinx', 'phonetic'])
    ap.add_argument('--force', action='store_true')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)

    done = set()
    rows = list(csv.DictReader(open(a.placement, newline='')))
    fails = 0
    for r in rows:
        wav = r['wav']
        if wav in done:   # a single mixed chorus file drives every mouth: analyse it once
            continue
        done.add(wav)
        lid = int(r['line'])
        txt_who = 'all' if r['chorus'] == '1' else r['who']
        dialog = os.path.join(TXT, f'L{lid:03d}_{txt_who}.txt')
        out = os.path.join(a.out, os.path.splitext(os.path.basename(wav))[0] + '.json')
        if os.path.exists(out) and not a.force:
            continue
        cmd = [a.rhubarb, '-r', a.recognizer, '-f', 'json', '--extendedShapes', 'GHX', '-d', dialog, '-o', out, wav]
        print(' '.join(f'"{c}"' if ' ' in c else c for c in cmd))
        if subprocess.run(cmd).returncode != 0:
            fails += 1
            print(f'  FAILED: {wav}')
    print(f'done, {fails} failures')
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
