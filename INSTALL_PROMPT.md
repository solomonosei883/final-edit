# Install prompt for Claude Code

Open Claude Code in any folder and paste everything inside the box below. It installs the Final Edit skill and every tool it
needs, one step at a time, and asks before anything that needs a password, a download or a choice from you.

````text
You are setting up the "Final Edit" skill on this computer. Final Edit edits a short vertical video (a talking head, a
podcast clip, a voice-over) by combining three things: the Arthur Brooks house-style skill, the Skylight editing skill,
and the HyperFrames renderer. Work through the steps below in order.

RULES
- Read what a command does before you run it. Never run a script or an installer you have not read.
- Ask me before: installing anything, downloading anything, using sudo or an admin password, and creating accounts.
- Download each thing into its own new, empty folder. Never run code from inside a downloaded folder: copy what is needed
  to its final place after you have read it.
- Do not read, print or send my personal files, keys or tokens. Do not put my name, email or paths into any web request.
- After each step, say in one line what you did and whether it worked. If a step fails, show the error and stop to ask me.

STEP 1 - Look around
Tell me my operating system and which package manager I have (macOS: Homebrew; Windows: winget; Linux: apt).
If Homebrew is missing on macOS, tell me and ask before installing it (it comes from https://brew.sh; show me its install
command and wait for my yes).

STEP 2 - Get this repository and run the checker
Ask me where to put it (default: ~/final-edit). Clone https://github.com/solomonosei883/final-edit.git there (or, if I already have the
folder, use it). Then run:  python3 skills/final-edit/scripts/doctor.py --offline
It prints every required and optional item and the exact command to fix each missing one. Use it as your checklist and run
it again after every step.

STEP 3 - System tools
Install what the checker says is missing, asking first:
  ffmpeg (it includes ffprobe), Node.js 18 or newer, Python 3.10 or newer (3.12 recommended), git, and uv (optional but
  recommended; it installs Python tools cleanly).
macOS:   brew install ffmpeg node python@3.12 git uv
Windows: winget install Gyan.FFmpeg OpenJS.NodeJS Python.Python.3.12 Git.Git astral-sh.uv
Linux:   sudo apt install ffmpeg nodejs npm python3 python3-venv git     (then uv: see https://docs.astral.sh/uv/)

STEP 4 - HyperFrames (the renderer)
Run:  npx --yes hyperframes --version        (it downloads HyperFrames on first use; tell me before you let it)
Then install its skills:  npx hyperframes skills update
Check that ~/.claude/skills/hyperframes/SKILL.md exists.

STEP 5 - The Skylight skill (free, by its creator)
Skylight turns a podcast or a talking video into a vertical edit and does the rendering and transcription. I must download
it myself: ask me to open https://drive.google.com/drive/folders/1eoeFQKOTJ8IDDCpgtKWhz9ExG622jLaZ and save
"skylight-skill.zip" to my Downloads folder, then tell you.
  a. Unzip it into a NEW empty folder (for example ~/skylight-unzipped), not into Downloads.
  b. Read its README.md, SKILL.md and every script in scripts/. Search the scripts for network calls and shell commands
     (urllib, requests, fetch, subprocess, spawnSync, curl) and tell me what you find: where it connects and what it runs.
  c. Wait for my yes, then copy the folder named "skylight" to ~/.claude/skills/skylight.
  d. Ask me, then run:  node ~/.claude/skills/skylight/scripts/pc.mjs setup
     It must print "All set". It creates a private Python in ~/.cache/skylight and downloads about 1 GB the first time.
  e. If a later transcription fails with "open() got an unexpected keyword argument 'metadata_errors'", run this (it only
     touches Skylight's own private Python):
       ~/.cache/skylight/venv/bin/python -m pip install "av>=15,<16"        (Windows: ...\venv\Scripts\python.exe)

STEP 6 - The Arthur Brooks skill
Final Edit uses the "arthurcbrooks" skill for its house style and its edit workflow. It is made by @ond.finds
(https://www.instagram.com/ond.finds/). I will tell you where my copy is. Ask me for its folder, check that it contains a
SKILL.md, and copy it to ~/.claude/skills/arthurcbrooks. If I do not have it, tell me to ask its creator and continue with
the rest.

STEP 7 - The Final Edit skill
Copy the folder skills/final-edit from this repository to ~/.claude/skills/final-edit (replace an older copy only after
asking me).

STEP 8 - Optional add-ons (ask me about each, skip any I do not want)
  a. Sound effects (earshot, https://github.com/Leonxlnx/earshot, MIT). About 350 MB. Read its README first, then:
       uv tool install "earshot @ git+https://github.com/Leonxlnx/earshot"
       npx skills add Leonxlnx/earshot
  b. Brand font for video captions: Poppins, an open-source font. Get the files poppins-latin-<weight>-normal.woff2 from the
     npm package @fontsource/poppins (folder "files"), put them in a new folder, and set that folder in
     ~/.claude/skills/final-edit/brand/brand.json under font.files_dir.
  c. YouTube links: yt-dlp (macOS: brew install yt-dlp; Windows: winget install yt-dlp.yt-dlp).
  d. Kinetic UI sections (a website or app animating on the voice): a skill named voice-synced-kinetic-ui-motion. If I have
     it, copy it to ~/.claude/skills/voice-synced-kinetic-ui-motion.

STEP 9 - Verify and finish
Run:  python3 ~/.claude/skills/final-edit/scripts/doctor.py
Show me the result. Every REQUIRED line must say [ok]. Then tell me, in plain words:
  - what is installed and what is still missing,
  - that I must restart Claude Code so it loads the new skills,
  - how to start: say  "final edit this video: <path to my video>"
````

## Notes

- `solomonosei883/final-edit` in step 2 is the address of this repository.
- The checker never installs anything; the prompt tells Claude to ask before each install.
- Nothing in this prompt sends your files or personal details anywhere. The only network access is the downloads you approve
  (package managers, HyperFrames, Skylight's setup, optional earshot) and the Google Fonts the plan board loads.
