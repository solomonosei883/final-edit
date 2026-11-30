#!/usr/bin/env python3
"""Check that everything the Final Edit skill needs is installed, and say exactly how to fix what is not.

Usage: python3 doctor.py            checks tools, skills and Skylight's private Python (about 10 s; HyperFrames may be fetched by npx)
       python3 doctor.py --offline  skips the HyperFrames check that can touch the network
Exit code 0 = everything required is there, 1 = something required is missing.
Prints only ASCII. Nothing is installed or changed by this script."""
import json, os, platform, re, shutil, subprocess, sys

OS = {'Darwin': 'mac', 'Windows': 'win', 'Linux': 'linux'}.get(platform.system(), 'linux')
HOME = os.path.expanduser('~')
SK = os.path.join(HOME, '.claude', 'skills')
HERE = os.path.dirname(os.path.abspath(__file__))
OFFLINE = '--offline' in sys.argv
rows = []   # (required, name, ok, detail, fix)


def run(cmd, timeout=40):
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return p.returncode, (p.stdout + p.stderr).strip()
    except Exception as e:   # missing binary, timeout
        return 1, str(e)


def add(required, name, ok, detail='', fix=''):
    rows.append((required, name, ok, detail, fix))


def install_hint(mac, win, linux):
    return {'mac': mac, 'win': win, 'linux': linux}[OS]


def version_of(text):
    m = re.search(r'(\d+)\.(\d+)(?:\.(\d+))?', text)
    return tuple(int(x or 0) for x in m.groups()) if m else (0, 0, 0)


# ---------- system tools
for tool, req, mac, win, lin in (
        ('ffmpeg', True, 'brew install ffmpeg', 'winget install Gyan.FFmpeg', 'sudo apt install ffmpeg'),
        ('ffprobe', True, 'brew install ffmpeg', 'winget install Gyan.FFmpeg', 'sudo apt install ffmpeg')):
    path = shutil.which(tool)
    if path:
        code, out = run([path, '-version'])
        add(req, tool, code == 0, out.splitlines()[0][:60] if out else path)
    else:
        add(req, tool, False, 'not found on PATH', install_hint(mac, win, lin))

node = shutil.which('node')
if node:
    code, out = run([node, '--version'])
    v = version_of(out)
    add(True, 'node 18+', v[0] >= 18, out, 'install a current Node: ' + install_hint('brew install node', 'winget install OpenJS.NodeJS', 'sudo apt install nodejs npm'))
else:
    add(True, 'node 18+', False, 'not found', install_hint('brew install node', 'winget install OpenJS.NodeJS', 'sudo apt install nodejs npm'))

v = sys.version_info
add(True, 'python 3.10+', v >= (3, 10), f'{v.major}.{v.minor}.{v.micro} ({sys.executable})',
    install_hint('brew install python@3.12', 'winget install Python.Python.3.12', 'sudo apt install python3 python3-venv'))
add(False, 'uv (fast Python installer, used for earshot)', bool(shutil.which('uv')), shutil.which('uv') or 'not found',
    install_hint('brew install uv', 'winget install astral-sh.uv', 'curl -LsSf https://astral.sh/uv/install.sh | sh  (read it first)'))
add(False, 'git', bool(shutil.which('git')), shutil.which('git') or 'not found', install_hint('brew install git', 'winget install Git.Git', 'sudo apt install git'))
add(False, 'yt-dlp (only to clip a YouTube link)', bool(shutil.which('yt-dlp') or os.path.exists(os.path.join(HOME, '.cache', 'skylight', 'yt-dlp'))),
    '', install_hint('brew install yt-dlp', 'winget install yt-dlp.yt-dlp', 'pip install yt-dlp'))

# ---------- HyperFrames (the renderer)
if OFFLINE or not shutil.which('npx'):
    add(True, 'hyperframes CLI (npx)', None, 'not checked' + (' (offline)' if OFFLINE else ' (npx missing)'), 'npx --yes hyperframes --version')
else:
    code, out = run(['npx', '--yes', 'hyperframes', '--version'], timeout=120)
    add(True, 'hyperframes CLI (npx)', code == 0 and bool(re.search(r'\d+\.\d+', out)), out.splitlines()[-1][:60] if out else '', 'npx --yes hyperframes --version  (needs a network the first time)')

# ---------- skills
REQUIRED = [('final-edit', 'this skill: copy skills/final-edit from the repo to ~/.claude/skills/final-edit'),
            ('skylight', 'free podcast-clip skill: see INSTALL_PROMPT.md step 4 (download from its creator, then node ~/.claude/skills/skylight/scripts/pc.mjs setup)'),
            ('arthurcbrooks', 'the Arthur Brooks house-style skill by @ond.finds: see INSTALL_PROMPT.md step 5'),
            ('hyperframes', 'npx hyperframes skills update   (installs the HyperFrames skills)')]
OPTIONAL = [('voice-synced-kinetic-ui-motion', 'only for kinetic UI sections (e.g. a website or app animating on the voice)'),
            ('earshot', 'only for sound effects: npx skills add Leonxlnx/earshot'),
            ('hyperframes-cli', 'npx hyperframes skills update'), ('media-use', 'npx hyperframes skills update')]
for names, req in ((REQUIRED, True), (OPTIONAL, False)):
    for n, fix in names:
        ok = os.path.exists(os.path.join(SK, n, 'SKILL.md'))
        add(req, f'skill: {n}', ok, os.path.join('~/.claude/skills', n) if ok else 'not installed', fix)

# ---------- Skylight's private Python (made by `pc.mjs setup`)
venv = os.path.join(HOME, '.cache', 'skylight', 'venv')
vpy = next((os.path.join(venv, r) for r in ('bin/python', 'Scripts/python.exe') if os.path.exists(os.path.join(venv, r))), None)
SETUP = 'node ~/.claude/skills/skylight/scripts/pc.mjs setup   (prints "All set"; downloads about 1 GB the first time)'
if not vpy:
    add(True, "Skylight's private Python", False, 'not created yet', SETUP)
else:
    try:   # stdout only: some platforms print library warnings on stderr
        pr = subprocess.run([vpy, '-c', 'import numpy, cv2, soundfile, faster_whisper, PIL; import av; print(av.__version__)'], capture_output=True, text=True, timeout=60)
        code, out, err = pr.returncode, pr.stdout.strip().splitlines()[-1] if pr.stdout.strip() else '', pr.stderr.strip()
    except Exception as e:
        code, out, err = 1, '', str(e)
    if code != 0:
        add(True, "Skylight's packages", False, (err.splitlines()[-1][:90] if err else 'import failed'), SETUP)
    else:
        av = version_of(out)
        add(True, "Skylight's packages (numpy, opencv, faster-whisper)", True, f'PyAV {out}')
        add(True, 'PyAV below 16 (faster-whisper crashes on newer)', av[0] < 16, f'PyAV {out}',
            f'"{vpy}" -m pip install "av>=15,<16"')
    ready = os.path.exists(os.path.join(SK, 'skylight', 'assets', 'models', 'face_detection_yunet_2023mar.onnx'))
    add(True, 'Skylight face model and fonts', ready, '', 'reinstall the skylight skill folder (see INSTALL_PROMPT.md step 4)') if os.path.isdir(os.path.join(SK, 'skylight')) else None

# ---------- the skill's own files and brand
for rel in ('templates/board/board-template.html', 'scripts/render.py', 'scripts/make_board.py', 'brand/brand.json'):
    add(True, f'final-edit file: {rel}', os.path.exists(os.path.join(HERE, '..', rel)), '', 'reinstall the final-edit skill folder')
try:
    b = json.load(open(os.path.join(HERE, '..', 'brand', 'brand.json')))
    fonts = os.path.expanduser(b.get('font', {}).get('files_dir', '') or '')
    fam = b.get('font', {}).get('family', 'Poppins').lower()
    have = bool(fonts) and os.path.isdir(fonts) and any(f.startswith(f'{fam}-latin-') for f in os.listdir(fonts))
    add(False, f'brand font files ({fam}) for video captions', have, fonts or 'brand.json font.files_dir is empty',
        f'put {fam}-latin-<weight>-normal.woff2 files in a folder and set it in brand/brand.json (npm: @fontsource/{fam}, folder files/)')
except Exception as e:
    add(True, 'brand/brand.json readable', False, str(e)[:80], 'fix the JSON in brand/brand.json')
add(False, 'earshot command (sound effects)', bool(shutil.which('earshot')), shutil.which('earshot') or 'not found',
    'uv tool install "earshot @ git+https://github.com/Leonxlnx/earshot"   (read the repo first)')

# ---------- report
print(f'Final Edit doctor ({platform.system()}, python {v.major}.{v.minor})\n')
bad = 0
for group, label in ((True, 'REQUIRED'), (False, 'OPTIONAL')):
    print(label)
    for req, name, ok, detail, fix in rows:
        if req != group:
            continue
        tag = '[ok]     ' if ok else ('[skipped]' if ok is None else ('[MISSING]' if req else '[absent] '))
        print(f'  {tag} {name}' + (f'  ({detail})' if detail and (ok or ok is None) else ''))
        if not ok:
            print(f'            -> {detail + "; " if detail and ok is False and detail != "not found" else ""}fix: {fix}')
            bad += 1 if req and ok is False else 0
    print()
print('Everything required is installed.' if not bad else f'{bad} required item(s) missing: fix them, then run this again.')
sys.exit(1 if bad else 0)
