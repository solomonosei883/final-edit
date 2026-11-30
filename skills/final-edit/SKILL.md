---
name: final-edit
description: Use when the user posts a talking-head, podcast or voice-over video and wants it edited with BOTH the arthurcbrooks skill (house playbook, plan board with 3 options per beat, picks, Revised clips, approvals) and the skylight skill (red/accent palette from the footage, two-tier captions, worlds, light-paper animations, B-roll arrows and selector boxes), or says "final edit", "use both skills", "Arthur Brooks + Skylight", "the board with Skylight scenes", or asks to cut, fix, re-render or export an edit made this way.
---

# Final Edit: Arthur Brooks playbook + Skylight engine

**The format is Arthur Brooks** (beats, 3 options each, the plan board, picks, Revised vN, approve, render).
**The engine and look are Skylight** (`pc build/snap/render/mix/final`, palette, captions, scene types).
This skill is the glue: the scripts in `scripts/`, the plan format in `references/plan-format.md`, and the gate that stops
bad captions reaching a render.

Load both skills first (`arthurcbrooks`, `skylight`) and read `references/plan-format.md` before writing any plan.
Never edit either installed skill: everything extra lives in this skill's scripts.

## Setup (once per machine)

First run `python3 ~/.claude/skills/final-edit/scripts/doctor.py`: it lists every tool and skill this needs and the exact
command to fix each missing one. A full guided install is in the repository's `INSTALL_PROMPT.md`.


`node ~/.claude/skills/skylight/scripts/pc.mjs setup` must print "All set". If transcription later fails with
`open() got an unexpected keyword argument 'metadata_errors'`, pin PyAV in Skylight's private Python only:
`~/.cache/skylight/venv/bin/python -m pip install "av>=15,<16"`.

## Pipeline

`$FE` = `~/.claude/skills/final-edit/scripts`, `$PC` = `node ~/.claude/skills/skylight/scripts/pc.mjs`, `$PY` = `~/.cache/skylight/venv/bin/python`.
One project folder `<P>`; **one session works in it at a time** (two sessions writing `plan/` mixes the previews).

| # | Step | Command / action |
|---|---|---|
| 1 | Import + transcript | `$PC new <P>` · `$PC get <P> <video>` · `$PC breakdown <P>` |
| 2 | Cut pauses + A-roll | **Source already 9:16:** `$PY -I $FE/vcut.py <P>`, then copy `work/clip.mp4` to `work/aroll.mp4` (the camera is already locked). **Source 16:9:** pick the clip with Skylight's rules, write `work/clip.json`, `$PC cut <P>`, then make the 9:16 A-roll with a **locked camera** (Arthur Brooks house standard: one fixed crop per stretch, reframe only at cuts) using arthurcbrooks `assets/edit-pipeline/recrop/`, saved as `work/aroll.mp4`. Use `$PC track` (moving face-tracking crop) only if the user asks for it. Then read `work/transcript.txt` and fix misheard words in `work/words.json` (and `transcript.json`) **before step 5**. |
| 3 | Colour | **User has a brand** (`brand/brand.json`: white base, orange accent, a little blue, Poppins): `python3 $FE/brand_palette.py <P>` puts it first in `work/palette.json` (orange = highlight boxes and orbs, blue = pills and bars) and set the plan's `font` to Poppins. **No brand:** `$PC palette <P>` and add the Arthur Brooks blue `#0844EA` as a 4th option, and let the user pick **from one real scene rendered in each colour** (build one short sample, `$PC snap`, tile the stills), not from swatches. |
| 4 | Pictures | `$PC images <P> slot="words" ...` → look at every `work/dl/sheet_*.png` → `$PC prep <P> name=slot_k:cover|white|...`. Paintings: `$PY -I $FE/paint.py in.jpg in_paint.jpg` + scene type `painting`. B-roll the user wants "paper texture, dark edges, blur edges": `$PY -I $FE/edgefx.py in.jpg in_fx.jpg`. |
| 5 | Beats + options | Copy `templates/beats_example.py` to `<P>/tools/beats.py`, rewrite `BEATS` for this script (format: `references/plan-format.md`), run `python3 <P>/tools/beats.py <P>` → `plan/plan-data.json` + `sets/A|B|C/work/plan.json`. |
| 6 | Previews | For L in A B C: `python3 $FE/render.py <P>/sets/L <P>/work/voice.wav <P>/sets/L/work/set_L.mp4`. Then `python3 $FE/cut_previews.py <P>`. |
| 7 | Board | `python3 $FE/make_board.py <P>/plan/plan-data.json <P>/plan/index.html` (the skill's own glass board, see "The board" below; it also makes the page ASCII-safe). Publish as an Artifact with `{db: {}, assets: {}, downloads: true}` and the `opts/ posters/ media/` files. |
| 8 | Picks | Read the user's **Copy Plan + files** zip (or `ArtifactData list beats`). Read every change note, open every file in `references/` (images: look; videos: grab frames with `ffmpeg -i f -vf fps=1,scale=360:-1,tile=6x1`), and grab a frame from each picked preview video to see what they actually watched. |
| 9 | Final timeline | Copy `templates/final_example.py` to `<P>/tools/final.py`, one dict per beat (pick + changes + a `note` saying what changed), run it → `<P>/final/`. `python3 $FE/render.py <P>/final <P>/work/voice.wav <P>/renders/final_vN_draft.mp4`. Snap every changed beat and look. |
| 10 | Review | `python3 $FE/publish_rev.py <P> <draft.mp4> N <live board html> <P>/plan/board_vN.html`; republish to the **same** board URL (read it first) with the `rev/` files. Repeat 8-10 until all approved. |
| 11 | Deliver | `$PC render <set>` · `$PC mix <set>` (voice only unless the user gives a music file) · `$PC final <set> <name>`. Verify: 1080x1920, frame count ≈ length x fps, loudness (`ffmpeg -af ebur128=peak=true`), 10 frames tiled. Write `IMAGE_CREDITS.md` from `work/dl/credits.json` (CC BY / BY-SA need the post caption). |

**Mixed with another skill or a finished clip** (e.g. a kinetic UI motion section, a showcase of an earlier edit): keep those
beats as face placeholders with no captions in the sets, leave them off the board, render the Final Edit part, then join the
parts with one ffmpeg trim + concat (10 ms audio fades at each join, one `loudnorm` over the whole). Cut points = `c(first word)`.

Cutting the start off an approved edit: `python3 $FE/trim_start.py <P>/final <P>/final_v2 <first word index>`, then step 11 on `final_v2`.

## The board

`templates/board/board-template.html` is the skill's own board (adapted from the Arthur Brooks plan page; the creator credit stays on it).

- **Look:** frosted glass on a soft blue-grey light, rounded cards, Poppins. White base, orange for the main actions and the chosen option, blue for approvals, links and the cut-away strip. Light and dark.
- **Chat-style boxes:** each beat has a "Changes" box and a "My own plan" box. Attachments sit above the text; a paperclip button, paste (Cmd/Ctrl+V) and drag-and-drop all add **images and videos** (PNG, JPG, GIF, WebP, MP4, MOV, WebM; 20 MB each, kept byte for byte). Thumbnails open in a full viewer (videos with controls) with a Download button.
- **Every video can be viewed full-size and downloaded:** option previews and Revised clips (corner buttons), your take (under the side player), and **Download all videos** (one zip) in the header.
- **Copy Plan + files** saves a zip with `plan.txt`, `plan.json`, `references/` (every uploaded image and video) and `videos/` (the clip each beat uses).
- `length` in plan-data is seconds (a number or "53.0 s"); the page parses either.
- Test locally with a static page only for layout; uploads, downloads and saving need the published page (they use the `assets`, `downloads` and `db` capabilities).

## Caption checks (the gate)

`render.py` runs all three and **renders nothing if one fails**. Run alone with `--check-only`.

| Check | Catches | Fix in the plan |
|---|---|---|
| `check_caps` | A page that lives < 0.3 s: it opened on a cut and died with the previous scene. | Start beats 1-2 frames before the phrase (`c(i)`), or give the page `on` just after the cut (the templates do this). |
| `check_spill` | An A-roll caption (and its dark gradient) still on screen over the next cut-away. Skylight clears a page 0.6 s after its last word. | Give that page `e=c(<first word of the next scene>)`. |
| `check_sync` | A caption word coming on earlier or later than the voice. Usually a wrong word index, or a caption word that also appears in the next sentence and steals it. | Fix the index; never repeat the next sentence's first word in a caption. |

Unspoken text (a hook card) uses `free=<step s>` and `e=<cut>` on the page: words pop at fixed steps from the page start instead of aligning to the voice.

## Common mistakes

| Mistake | What happens | Do instead |
|---|---|---|
| `pc cut` on a vertical source | It forces `scale=1920:1080`: the video is squashed. | `vcut.py` for 9:16 sources. |
| Trusting the face detector on 4K vertical | "no face" on every shot. | Not needed: a 9:16 source is already the locked camera. |
| Picking colour from swatches | The user can't judge it. | One scene in every colour, stills side by side. |
| Building from option titles without watching the picked preview | The user picked what they saw, which may differ from the card. | Grab a frame from each picked preview; follow what they saw and say so. |
| A change note that pastes another option's description | It reads like a contradiction. | Treat it as "add that element"; say how you merged it. |
| Posters taken at the very last frame | Captions already cleared: blank cards. | Poster just after the beat's last word (the scripts do this). |
| Rendering before looking | Mid-animation glitches, empty cards, moons under captions. | `$PC snap` the changed beats and look at every still first. |
| Two sessions in one project folder | Previews and plan data from both get mixed. | One session per folder; check `list_sessions` if files change under you. |

## Files

- `scripts/vcut.py` silence cut for 9:16 sources (writes Skylight + Arthur Brooks files)
- `scripts/fe_build.py` Skylight's builder + `painting`, `card` (red/paper/dark) scene types + `free` caption pages
- `scripts/render.py` build → gate → render → voice · `check_caps.py`, `check_spill.py`, `check_sync.py`
- `scripts/make_board.py` + `templates/board/board-template.html` the plan board; `scripts/ascii_safe.py`
- `brand/brand.json` + `scripts/brand_palette.py` the brand (white, orange, blue, Poppins) for the board and the videos
- `scripts/paint.py`, `scripts/edgefx.py` picture looks baked into files
- `scripts/cut_previews.py`, `scripts/publish_rev.py` board media (options, posters, Revised clips)
- `scripts/trim_start.py` cut the start off an approved edit, shifting every time
- `templates/beats_example.py`, `templates/final_example.py` a small working example to copy (the plan format in use)
- `references/plan-format.md` scene types, caption syntax, the S/C/c helpers, the Arthur Brooks ↔ Skylight map
