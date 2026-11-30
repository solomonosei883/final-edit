# Plan format (beats.py / final.py)

Both templates build Skylight `plan.json` timelines from short Python lists. Times come from word indices in
`work/words.json`, never typed by hand.

## Helpers

```python
t(i)        # onset of word i (seconds)
c(i)        # cut point: one frame before word i (Arthur Brooks rule 2). Beat starts and scene changes use it.
S(type, upto=None, **kw)   # a scene that runs until c(upto); None = to the end of the beat. Last scene always ends the beat.
C(i, text, **kw)           # a caption page starting on word i (or at a float time)
DARK = pos top, ink dark   # captions on light paper / graphs
MID  = pos mid             # centred captions (paintings, cards, worlds)
MIDD = pos mid, ink dark   # centred on light paper
```

`beats.py`: `BEATS = [(first_word, last_word, note, camera, [optionA, optionB, optionC]), ...]`, each option
`(title, category number, kind, description, ref id, [S(...)], [C(...)])`. A is your pick. Every option is rendered on the
beat's own audio, so the description must say exactly what is on screen.

`final.py`: `FINAL = [dict(pick, scenes=[S(...)], caps=[C(...)], note), ...]`, one per beat, and `FIRST` = each beat's
first word. `note` becomes the Revised clip's "what changed" text: say what changed, in the user's words.

## Captions (Skylight syntax)

- Tiers split by ` / `: plain = thin lead-in; `!` bold; `!!` bold special (one per page); a third plain tier prints small.
- Entrances on the special: `!!g` glitch, `!!w` writes out, `!p` pops. Default: blur in.
- Inline: `[words]` red highlight box wiping in; `{words}` rounded pill.
- `pos`: default A-roll (left, ~65% down), `tl tr bl br low top mid bottom`, and `chest` (fe_build: centred at 0.68, below a face-to-camera speaker's face; use it for every caption over the user's own face). `ink: dark` on light backgrounds.
- `e`: force the page off at a time (use `c(i)` of the next scene to stop a spill). `on`: force the page on.
- `free: step` (fe_build): unspoken words, one every `step` s from the page start; give it `e` too.
- Words align to the voice by text: caption words must be the spoken words, in order. Don't put the next sentence's
  first word on this page.

## Brand font

Plan key `font: {family: 'poppins', dir: '<folder of poppins-latin-<weight>-normal.woff2>'}` swaps Skylight's caption font
(DM Sans) for the brand font in every caption and label (fe_build). Brand colour: put it first in `work/palette.json`.

## Scene types

| Skylight / fe_build type | Key fields | Arthur Brooks category it serves |
|---|---|---|
| `aroll` | `punch` 1.3-1.4 (static punch-in), `drift [0.10,0,0]` (slow zoom-in, only when asked) | 1 On-Screen Caption |
| `broll` | `img`, `drift`, `box [x,y,w,h,t]` selector box, `arrow {from,to,t,bend}` | 2 B-Roll + Text, 9 Object + Text |
| `painting` (fe_build) | `img` = a `paint.py` file; rough paper added in the scene | 3 Painting |
| `card` (fe_build) | `bg: red / paper / dark` + captions `MID`/`MIDD` | 6 Text-Centric |
| `line` | `pts`, `t`, `dur`, `threshold [v, label, t]` | 10 Graphs + Statistics, 4 Line + Text |
| `bars` | `bars [{label, keys [[t, h, grey?]]}]` | 10 Graphs + Statistics |
| `days` | `n` + `keys [[t, lit, secs]]` (calendar) or `labels` + `cols` (named tiles) | 10 / 12 Light-paper animation |
| `orbs` | `labels`, `pos`, `c`, `merge` | 12 Light-paper animation |
| `world` | `plate sky/sunset/night/studio/space/paper`, `objects [{img,x,y,w,r,spin,bob,enter,glow}]`, `sparkle` | 11 World (Skylight signature: use 2-4 per edit) |

Transitions are set for you: A-roll after a cut-away `return`, cut-aways `pan`, the first scene `focus`.

## Board data (plan-data.json)

`{title, page_title?, clip, length (seconds, a number), source, style, cats, beats: [{n, start, end, first, last, script, note, camera,
options: [{letter, title, cat, catn, kind, desc, ref, refTitle, thumb}], rev?: {v, dur, what}}]}`.
Picks live in the board's `db` collection `beats`, docs `bNN`: `{beat, pick, note, own, refs, ownRefs, approved}`.
