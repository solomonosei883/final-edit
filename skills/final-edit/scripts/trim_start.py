"""Cut the start off an approved edit: drop everything before T0 and shift every time back by T0.

Usage: python3 trim_start.py <src set dir> <dst set dir> <first word index>
T0 = the last frame boundary before (onset of the first word - 30 ms). Shifts: scenes s/e, captions s/e/on,
arrow t, box t, days/bars keys, orbs merge, line t + threshold. A-roll and voice are trimmed at T0 (10 ms fade-in).
"""
import json, math, os, shutil, subprocess, sys

src, dst, first = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]), int(sys.argv[3])
FPS = 30
W = json.load(open(os.path.join(src, 'work', 'words.json')))['words']
T0 = math.floor((W[first]['s'] - 0.03) * FPS) / FPS
plan = json.load(open(os.path.join(src, 'work', 'plan.json')))
sh = lambda x: round(x - T0, 3)

scenes = []
for s in plan['scenes']:
    if s['e'] <= T0 + 0.05:
        continue                                   # wholly before the cut (beat 1)
    s = json.loads(json.dumps(s))
    s['s'], s['e'] = max(0.0, sh(s['s'])), sh(s['e'])
    if 'arrow' in s: s['arrow']['t'] = sh(s['arrow']['t'])
    if 'box' in s: s['box'][4] = sh(s['box'][4])
    for k in ('keys',):
        if k in s: s[k] = [[sh(x[0])] + x[1:] for x in s[k]]
    if 'bars' in s:
        for b in s['bars']: b['keys'] = [[sh(x[0])] + x[1:] for x in b['keys']]
    if 'merge' in s: s['merge'] = sh(s['merge'])
    if s['type'] == 'line':
        s['t'] = sh(s['t'])
        if 'threshold' in s: s['threshold'][2] = sh(s['threshold'][2])
    scenes.append(s)
scenes[0]['s'] = 0.0
scenes[0]['in'] = 'focus'                          # the new opening frame
caps = []
for c in plan['captions']:
    if c['s'] < T0 - 0.01:
        continue
    c = dict(c)
    for k in ('s', 'e', 'on'):
        if k in c: c[k] = max(0.0, sh(c[k]))
    caps.append(c)
dur = round(plan['duration'] - T0, 3)
plan.update(duration=dur, scenes=scenes, captions=caps, title=plan['title'] + ' (starts on "and his parents")')

os.makedirs(os.path.join(dst, 'work'), exist_ok=True)
json.dump(plan, open(os.path.join(dst, 'work', 'plan.json'), 'w'), indent=1)
json.dump({'words': [{'w': w['w'], 's': sh(w['s']), 'e': sh(w['e'])} for w in W[first:]]},
          open(os.path.join(dst, 'work', 'words.json'), 'w'))
shutil.copy(os.path.join(src, 'work', 'palette.json'), os.path.join(dst, 'work', 'palette.json'))
ff = lambda *a: subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', *a], check=True)
ff('-ss', f'{T0:.4f}', '-i', os.path.join(src, 'work', 'aroll.mp4'), '-t', f'{dur:.4f}', '-c:v', 'libx264', '-crf', '15', '-g', '24',
   '-pix_fmt', 'yuv420p', '-af', 'afade=t=in:d=0.01', '-c:a', 'aac', '-b:a', '256k', os.path.join(dst, 'work', 'aroll.mp4'))
ff('-ss', f'{T0:.4f}', '-i', os.path.join(src, 'work', 'voice.wav'), '-t', f'{dur:.4f}', '-af', 'afade=t=in:d=0.01',
   os.path.join(dst, 'work', 'voice.wav'))
shutil.copytree(os.path.join(src, 'scenes', 'assets', 'img'), os.path.join(dst, 'scenes', 'assets', 'img'), dirs_exist_ok=True)
bf = os.path.join(src, 'work', 'beats_final.json')
if os.path.exists(bf):
    beats = [dict(b, start=max(0.0, sh(b['start'])), end=sh(b['end'])) for b in json.load(open(bf)) if b['end'] > T0 + 0.05]
    json.dump(beats, open(os.path.join(dst, 'work', 'beats_final.json'), 'w'), indent=1)
print(f'T0 = {T0:.4f} s ({round(T0 * FPS)} frames); new length {dur:.3f} s; {len(scenes)} scenes, {len(caps)} caption pages')
