"""Beat plan: N beats x 3 design options (A = my pick), mixing Arthur Brooks and Skylight scene types.

This file is a working EXAMPLE: copy it to <project>/tools/beats.py and rewrite BEATS for your script.

Writes:
  <project>/plan/plan-data.json            the plan board data (Arthur Brooks template format)
  <project>/sets/{A,B,C}/work/plan.json    three full-length Skylight timelines: every beat's A, every B, every C
Usage: python3 beats.py <project dir>
"""
import json, os, shutil, sys

P = os.path.abspath(sys.argv[1])
W = json.load(open(os.path.join(P, 'work', 'words.json')))['words']
import subprocess
DUR = round(float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', os.path.join(P, 'work', 'aroll.mp4')], capture_output=True, text=True, check=True).stdout), 3)   # the cut A-roll's length
F = 1 / 30


def t(i):      # onset of word i
    return W[i]['s']


def c(i):      # cut point: one frame before word i (Arthur Brooks rule 2)
    return round(t(i) - F, 3)


CAT = {1: "On-Screen Caption", 2: "B-Roll + Text", 3: "Painting", 4: "Line + Text", 6: "Text-Centric",
       9: "Object + Text", 10: "Graphs + Statistics", 11: "World (Skylight)", 12: "Light-Paper Animation (Skylight)"}
AROLL, OVER, CUT = "A-roll + captions", "Overlay on A-roll", "Cut-away scene"


def S(typ, upto=None, **kw):        # a scene that runs until the cut before word `upto` (None = end of beat)
    return dict(type=typ, upto=upto, **kw)


def C(i, text, **kw):               # a caption page starting on word i (or at a time if i is a float)
    return dict(s=t(i) if isinstance(i, int) else i, at=text, **kw)


DARK = dict(pos='top', ink='dark')
MID = dict(pos='mid')
MIDD = dict(pos='mid', ink='dark')

# (first word, last word, note, camera, [ (title, cat, kind, desc, ref, scenes, captions) x3 ])
CHEST = dict(pos='chest')      # centred under a face-to-camera speaker's face (see references/plan-format.md)

# EXAMPLE SCRIPT (replace everything below with your own beats).
# A beat = (first word index, last word index, note for the viewer, camera line, [option A, option B, option C]).
# Word indices come from work/words.json: run  python3 scripts/words_index.py <project>  to print them.
# An option = (title, category number, kind, what is on screen, reference id, [scenes], [caption pages]).
# Caption words MUST be the spoken words, in order, or the gate (check_sync) refuses to render.
BEATS = [
 (0, 7, "The hook: the claim lands in the first second, before anything else.", "Face, locked.", [
   ("Face + glitch hook", 1, AROLL, "Your face; the key words glitch in letter by letter, under your face.", "V05-A09",
    [S('aroll')], [C(0, "first few words / !!g the key phrase", **CHEST)]),
   ("Card hook", 6, CUT, "Clean paper card: small lead-in, huge key phrase, in dark ink.", "V02-A07",
    [S('card', bg='paper')], [C(0, "first few words / !!the key phrase", **MIDD)]),
   ("Face + highlight box", 1, AROLL, "Face with a static punch-in; the key phrase sits in a highlight box.", "V06-A23",
    [S('aroll', punch=1.3)], [C(0, "first few words / [the key phrase]", **CHEST)]),
 ]),
 (8, 15, "The middle: two things said in one breath. Light-paper animations count them on the voice.", "Face, locked.", [
   ("Two orbs merge", 12, CUT, "Light paper: two labelled orbs drift, then merge into one on the second word.", "SKY-orbs",
    [S('orbs', labels=["first", "second"], pos=[[320, 1050], [760, 1050]], c=[540, 1050], merge=t(13))], [C(8, "your words / !!second", **DARK)]),
   ("Face + pill", 1, AROLL, "Face only; the key word pops in a rounded pill.", "V06-A24",
    [S('aroll')], [C(8, "your words / {key word}", **CHEST)]),
   ("Tiles light up", 12, CUT, "Light paper: four tiles light up one by one on the words.", "SKY-days",
    [S('days', labels=["one", "two", "three", "four"], cols=2, top=820, keys=[[t(9), 1, 0.2], [t(11), 2, 0.2], [t(13), 3, 0.2], [t(15), 4, 0.2]])],
    [C(8, "your words / !!key", **DARK)]),
 ]),
 (16, 23, "The call to action: the one word people should comment is the biggest thing on screen.", "Face, locked.", [
   ("Face + keyword box", 1, AROLL, "Face; the keyword in a highlight box.", "V06-A23",
    [S('aroll')], [C(16, "comment / ! [keyword] / below", **CHEST)]),
   ("Card keyword", 6, CUT, "Paper card: huge keyword, small words around it.", "V02-A07",
    [S('card', bg='paper')], [C(16, "comment / !!keyword / below", **MIDD)]),
   ("Brand card", 6, CUT, "Brand-colour card: keyword in white.", "V02-A46",
    [S('card', bg='red')], [C(16, "comment / !!keyword / below", **MID)]),
 ]),
]


def assemble():
    starts = [0.0] + [c(b[0]) for b in BEATS[1:]]
    ends = starts[1:] + [DUR]
    sets = {L: dict(scenes=[], captions=[]) for L in 'ABC'}
    beats = []
    for n, (b, st, en) in enumerate(zip(BEATS, starts, ends), 1):
        first, last, note, cam, opts = b
        script = ' '.join(w['w'] for w in W[first:last + 1])
        ob = []
        for L, (title, cat, kind, desc, ref, scenes, caps) in zip('ABC', opts):
            s0 = st
            for k, sc in enumerate(scenes):
                sc = dict(sc)
                upto = sc.pop('upto')
                e = en if (upto is None or k == len(scenes) - 1) else c(upto)
                sc['s'], sc['e'] = round(s0, 3), round(e, 3)
                sets[L]['scenes'].append(sc)
                s0 = e
            for cp in caps:        # a page that opens on a cut belongs to the new scene: start it just after the cut
                cp = dict(cp)
                for sc in sets[L]['scenes']:
                    if 0 <= cp['s'] - sc['s'] < 0.12 and 'free' not in cp:
                        cp['on'] = round(sc['s'] + 0.01, 3)
                sets[L]['captions'].append(cp)
            ob.append(dict(letter=L, title=title, cat=CAT[cat], catn=cat, kind=kind, desc=desc, ref=ref,
                           refTitle='Skylight scene type' if ref.startswith('SKY') else 'Arthur Brooks library', thumb=''))
        beats.append(dict(n=n, start=round(st, 3), end=round(en, 3), first=first, last=last, script=script, note=note,
                          camera=cam + ' Locked camera (no tracking needed: the source is already 9:16).', options=ob))
    for L, d in sets.items():   # how each scene starts
        prev = None
        for sc in d['scenes']:
            if 'in' not in sc:
                if sc['type'] == 'aroll':
                    sc['in'] = 'focus' if (prev is None or prev['type'] == 'aroll') else 'return'
                else:
                    sc['in'] = 'pan' if prev is not None else 'focus'
            prev = sc
        sd = os.path.join(P, 'sets', L, 'work')
        os.makedirs(sd, exist_ok=True)
        plan = dict(title=f"option set {L}", duration=DUR, palette=0, special_font='sans', people={},
                    scenes=d['scenes'], captions=d['captions'])
        json.dump(plan, open(os.path.join(sd, 'plan.json'), 'w'), indent=1)
        for f in ('words.json', 'palette.json', 'aroll.mp4'):   # always refresh: a transcript fix must reach every set
            shutil.copy(os.path.join(P, 'work', f), os.path.join(sd, f))
        img = os.path.join(P, 'sets', L, 'scenes', 'assets', 'img')
        shutil.copytree(os.path.join(P, 'scenes', 'assets', 'img'), img, dirs_exist_ok=True)
    os.makedirs(os.path.join(P, 'plan'), exist_ok=True)
    data = dict(title="My video", clip="my-video.mp4", length=round(DUR, 1), source="my video (vertical, 1080x1920, 30 fps)",
                style="Arthur Brooks playbook + Skylight scene types, red palette from the footage",
                cats=[CAT[k] for k in sorted(CAT)], beats=beats)
    json.dump(data, open(os.path.join(P, 'plan', 'plan-data.json'), 'w'), indent=1, ensure_ascii=True)
    print(f"{len(beats)} beats; scenes per set:", {L: len(d['scenes']) for L, d in sets.items()})
    for bt in beats:
        print(f"b{bt['n']:02d} {bt['start']:6.2f}-{bt['end']:6.2f}  " + ' | '.join(f"{o['letter']}: {o['title']}" for o in bt['options']))


assemble()
