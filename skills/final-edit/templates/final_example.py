"""The final edit from the user's picks, built on the board's option definitions (tools/beats.py).

This file is a working EXAMPLE: copy it to <project>/tools/final.py and rewrite FINAL for the picks.

One dict per beat: the picked option's scenes + captions, with the user's changes applied. NOTES say what changed.
Writes <project>/final/work/plan.json (+ words, palette, aroll, images) -> build with tools/fe_build.py <project>/final
Usage: python3 tools/final.py <project dir>
"""
import json, os, shutil, sys

P = os.path.abspath(sys.argv[1])
W = json.load(open(os.path.join(P, 'work', 'words.json')))['words']
import subprocess
DUR = round(float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', os.path.join(P, 'work', 'aroll.mp4')], capture_output=True, text=True, check=True).stdout), 3)   # the cut A-roll's length
F = 1 / 30


def t(i):
    return W[i]['s']


def c(i):       # cut: one frame before word i
    return round(t(i) - F, 3)


def S(typ, upto=None, **kw):
    return dict(type=typ, upto=upto, **kw)


def C(i, text, **kw):
    return dict(s=t(i) if isinstance(i, int) else i, at=text, **kw)


DARK = dict(pos='top', ink='dark')
MID = dict(pos='mid')
MIDD = dict(pos='mid', ink='dark')

# beat first words (same beats as the board)
FIRST = [0, 8, 16]            # each beat's first word index: same numbers as BEATS in beats.py
CHEST = dict(pos='chest')       # centred under a face-to-camera speaker's face

# EXAMPLE: one dict per beat = the option the user picked + their changes applied.
# `note` becomes the Revised clip's "what changed" text on the board: say what changed, in the user's words.
FINAL = [
 dict(pick='A', scenes=[S('aroll')], caps=[C(0, "first few words / !!g the key phrase", **CHEST)],
      note="Built as picked. The caption sits under your face."),
 dict(pick='B', scenes=[S('aroll')], caps=[C(8, "your words / {key word}", **CHEST)],
      note="Built as picked (the key word in a pill)."),
 dict(pick='C', scenes=[S('card', bg='red')], caps=[C(16, "comment / !!keyword / below", **MID)],
      note="Built as picked (brand-colour card)."),
]


def main():
    starts = [0.0] + [c(f) for f in FIRST[1:]]
    ends = starts[1:] + [DUR]
    scenes, caps, beats = [], [], []
    for n, (b, st, en) in enumerate(zip(FINAL, starts, ends), 1):
        s0 = st
        for k, sc in enumerate(b['scenes']):
            sc = dict(sc)
            upto = sc.pop('upto')
            e = en if (upto is None or k == len(b['scenes']) - 1) else c(upto)
            sc['s'], sc['e'] = round(s0, 3), round(e, 3)
            scenes.append(sc)
            s0 = e
        for cp in b['caps']:
            cp = dict(cp)
            for sc in scenes:
                if 0 <= cp['s'] - sc['s'] < 0.12 and 'free' not in cp:
                    cp['on'] = round(sc['s'] + 0.01, 3)
            caps.append(cp)
        beats.append(dict(n=n, start=round(st, 3), end=round(en, 3), pick=b['pick'], note=b['note']))
    prev = None
    for sc in scenes:
        if 'in' not in sc:
            sc['in'] = ('focus' if (prev is None or prev['type'] == 'aroll') else 'return') if sc['type'] == 'aroll' else ('pan' if prev else 'focus')
        prev = sc
    for x, y in zip(scenes, scenes[1:]):
        assert abs(x['e'] - y['s']) < 1e-6, (x, y)
    assert scenes[0]['s'] == 0 and abs(scenes[-1]['e'] - DUR) < 1e-3
    d = os.path.join(P, 'final')
    os.makedirs(os.path.join(d, 'work'), exist_ok=True)
    json.dump(dict(title="my video (final)", duration=DUR, palette=0, special_font='sans', people={},
                   scenes=scenes, captions=caps), open(os.path.join(d, 'work', 'plan.json'), 'w'), indent=1)
    json.dump(beats, open(os.path.join(d, 'work', 'beats_final.json'), 'w'), indent=1)
    for f in ('words.json', 'palette.json', 'aroll.mp4', 'voice.wav'):
        shutil.copy(os.path.join(P, 'work', f), os.path.join(d, 'work', f))
    shutil.copytree(os.path.join(P, 'scenes', 'assets', 'img'), os.path.join(d, 'scenes', 'assets', 'img'), dirs_exist_ok=True)
    print(f"final: {len(scenes)} scenes, {len(caps)} caption pages")
    for b in beats:
        print(f"  b{b['n']:02d} {b['start']:6.2f}-{b['end']:6.2f} {b['pick']}")


main()
