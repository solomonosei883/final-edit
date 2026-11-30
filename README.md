# Final Edit

A Claude Code skill that edits a short vertical video from a talking head, a podcast clip or a voice-over, the way a small
studio would: it proposes **three designs for every moment**, you watch them and pick on a **plan board**, it builds your picks,
checks every caption against your voice, and renders the finished video.

It joins three things:

- the **Arthur Brooks house style** and its edit workflow (beats, options, picks, revised scenes, approval),
- the **Skylight** editing engine (captions, face-aware reframing, animated scenes, mixing),
- the **HyperFrames** renderer (HTML to video).

## What you get

| Step | What happens |
|---|---|
| Prepare | Transcript with exact word times, pauses trimmed, vertical 9:16, a locked camera |
| Plan | Your script is split into beats; every beat gets three real designs, each rendered on your own audio |
| Board | A web page where you play every option, pick one, write changes and attach reference images and videos |
| Build | Your picks and changes become one timeline; Revised clips go back on the board to approve |
| Check | A gate refuses to render if a caption runs over a cut, is cut short or does not match your voice |
| Deliver | Final render, loudness measured, picture credits written |

### The plan board

- Frosted-glass look in a white, orange and blue brand (edit `skills/final-edit/brand/brand.json` for your own).
- Chat-style boxes for your changes: type, paste, drop or use the paperclip to add **images and videos** (up to 20 MB each,
  kept exactly as they are). Open any of them full-size; download any of them.
- Every video on the board (option previews, revised scenes, your own take) has **full view** and **download**, plus
  **Download all videos** in the header.
- **Copy Plan + files** saves your picks, notes and uploaded files as a zip that Claude reads back.
- Light and dark, phone width, saves as you type.

## Requirements

| Needed | For |
|---|---|
| Claude Code | running the skill |
| ffmpeg and ffprobe | every video and audio step |
| Node.js 18+ | HyperFrames and Skylight's command |
| Python 3.10+ | the skill's scripts (Skylight makes its own private Python for transcription and tracking) |
| HyperFrames (`npx hyperframes`) | rendering |
| The **Skylight** skill | the editing engine (free; see credits) |
| The **arthurcbrooks** skill | the house style and edit workflow (see credits) |
| uv, yt-dlp, earshot, Poppins files, a kinetic-UI skill | optional |

Skylight and arthurcbrooks are other people's skills and are **not included here**.

## Install

Paste **[INSTALL_PROMPT.md](INSTALL_PROMPT.md)** into Claude Code. It installs and checks everything step by step and asks
before each install. To check an existing setup at any time:

```bash
python3 ~/.claude/skills/final-edit/scripts/doctor.py
```

## Use

Restart Claude Code, then:

> final edit this video: ~/Videos/my-take.mp4

Claude loads the skill, asks only for what is missing (brand, music, pictures), and works through the steps in
[`skills/final-edit/SKILL.md`](skills/final-edit/SKILL.md). Start a new project by copying the two small examples in
`skills/final-edit/templates/` and `examples/`.

## What is in this repository

```
INSTALL_PROMPT.md           paste this into Claude Code
skills/final-edit/
  SKILL.md                  the pipeline, the caption gate, common mistakes
  brand/brand.json          your colours and font
  references/plan-format.md scene types and caption syntax
  scripts/                  doctor, cut, build, render gate, checks, board builder, helpers
  templates/                the board template and two small working examples
examples/plan-data.example.json   what the board reads
```

## Status and limits

- Built and used on **macOS**. The scripts look for Skylight's Python on Windows too, but Windows and Linux are untested.
- Not yet run from a clean machine end to end; `doctor.py` is the first thing to run if something fails.
- The board's uploads, downloads and saving use the Claude artifact runtime, so they work on the published page, not from a
  local file.
- The checks measure timing, not taste: you still watch the result.

## Credits

- **Arthur Brooks house style, edit workflow and plan page:** created by [@ond.finds](https://www.instagram.com/ond.finds/)
  ([TikTok](https://www.tiktok.com/@ond.finds)). The board here is adapted from that plan page and keeps the credit; the
  creator credit must stay on any page or zip made from it.
- **Skylight:** a free skill by its creator, built from a tutorial on premium podcast clips. Not redistributed here.
- **HyperFrames:** by HeyGen. **earshot** (optional sound effects): by Leon Lin, MIT.
- **Poppins:** Indian Type Foundry, SIL Open Font License. **JSZip:** MIT, loaded from cdnjs.

## Licence

MIT, see [LICENSE](LICENSE). That covers the files in this repository only; the skills and tools listed above keep their
own licences.
