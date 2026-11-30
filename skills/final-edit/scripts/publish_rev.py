"""Cut Revised vN clips per beat from a render and write a new board page with rev: {v, dur, what} per beat.
Usage: python3 publish_rev.py <project dir> <render.mp4> <v> <live board html> <out html>
Reads <project>/final/work/beats_final.json (from your final.py). Clips go to <project>/plan/rev/bNN-vN.mp4 + .jpg (540x960, end-frame poster)."""
import json, os, re, subprocess, sys
P, render, v, live, out = os.path.abspath(sys.argv[1]), sys.argv[2], int(sys.argv[3]), sys.argv[4], sys.argv[5]
notes = {b['n']: b for b in json.load(open(os.path.join(P, 'final', 'work', 'beats_final.json')))}
W = json.load(open(os.path.join(P, 'work', 'words.json')))['words']
rev = os.path.join(P, 'plan', 'rev'); os.makedirs(rev, exist_ok=True)
h = open(live).read()
m = re.search(r'(<script id="plan-data" type="application/json">)(.*?)(</script>)', h, re.S)
D = json.loads(m.group(2))
ff = lambda *a: subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', *a], check=True)
for b in D['beats']:
    n, s, e = b['n'], b['start'], b['end']; nb = notes[n]
    assert abs(nb['start'] - s) < 0.002 and abs(nb['end'] - e) < 0.002, (n, nb, s, e)
    base = os.path.join(rev, f'b{n:02d}-v{v}')
    ff('-ss', f'{s:.3f}', '-i', render, '-t', f'{e - s:.3f}', '-vf', 'scale=540:960:flags=lanczos', '-c:v', 'libx264', '-preset', 'slow',
       '-crf', '26', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '96k', '-movflags', '+faststart', base + '.mp4')
    pt = min(e - 0.1, max(s + 0.1, W[b['last']]['e'] + 0.3))
    ff('-ss', f'{pt:.3f}', '-i', render, '-frames:v', '1', '-vf', 'scale=270:480:flags=lanczos', '-q:v', '4', base + '.jpg')
    b['rev'] = {'v': v, 'dur': round(e - s, 2), 'what': f"Your pick: {nb['pick']}. " + nb['note']}
blob = json.dumps(D, ensure_ascii=True).replace('</', '<\\/')
open(out, 'w').write(h[:m.start(2)] + blob + h[m.end(2):])
print('revised clips:', len(D['beats']), '->', out)
