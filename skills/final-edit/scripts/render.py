"""Build one timeline, gate it on the caption checks, render it, add the voice.

Usage: python3 render.py <set dir> <voice.wav> <out.mp4> [--check-only]
  <set dir>  a Skylight project: work/plan.json, words.json, palette.json, aroll.mp4, scenes/assets/img/
The gate (any failure = no render):
  check_caps   no caption page shorter than 0.3 s (a page opening on a cut dies with the previous scene)
  check_spill  no caption page still on screen after a cut into a different kind of scene
  check_sync   every caption word comes on at the onset of the spoken word, within 1 frame
"""
import os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
def _skylight_python():   # Skylight's private Python: bin/python on macOS and Linux, Scripts/python.exe on Windows
    base = os.path.expanduser('~/.cache/skylight/venv')
    for rel in ('bin/python', 'Scripts/python.exe'):
        if os.path.exists(os.path.join(base, rel)):
            return os.path.join(base, rel)
    sys.exit('Skylight is not set up: run  node ~/.claude/skills/skylight/scripts/pc.mjs setup  (or scripts/doctor.py)')


PY = _skylight_python()
PC = os.path.expanduser('~/.claude/skills/skylight/scripts/pc.mjs')
d, voice, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3])
check_only = '--check-only' in sys.argv


def run(*a, **kw):
    return subprocess.run(list(a), check=True, **kw)


run(PY, '-I', os.path.join(HERE, 'fe_build.py'), d, stdout=subprocess.DEVNULL)
fails = []
for name, args in (('check_caps', [os.path.join(d, 'scenes', 'index.html'), os.path.basename(d)]),
                   ('check_spill', [d]), ('check_sync', [d])):
    r = subprocess.run([sys.executable, os.path.join(HERE, name + '.py'), *args], capture_output=True, text=True)
    print(r.stdout.strip())
    if r.returncode:            # each check exits 1 when it finds a problem
        fails.append(name)
if fails:
    sys.exit(f'GATE FAILED: {", ".join(fails)}. Fix the plan (see SKILL.md "Caption checks") and run again. Nothing rendered.')
print('gate passed')
if check_only:
    sys.exit(0)
run('node', PC, 'render', d)
os.makedirs(os.path.dirname(out), exist_ok=True)
run('ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', os.path.join(d, 'work', 'scenes.mp4'), '-i', voice,
    '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', out)
print('wrote', out)
