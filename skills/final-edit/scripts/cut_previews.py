"""Cut the plan board's media from the three option renders.

Usage: python3 cut_previews.py <project dir>
Reads plan/plan-data.json and sets/{A,B,C}/work/set_X.mp4. Writes plan/opts/bNNx.mp4 + .jpg (540x960, poster = final frame),
plan/posters/bNN.jpg and plan/media/clip.mp4 (the cut A-roll with sound, for the side player).
"""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

P = os.path.abspath(sys.argv[1])
plan = os.path.join(P, 'plan')
D = json.load(open(os.path.join(plan, 'plan-data.json')))
for sub in ('opts', 'posters', 'media'):
    os.makedirs(os.path.join(plan, sub), exist_ok=True)


def ff(*a):
    subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', *a], check=True)


WORDS = json.load(open(os.path.join(P, 'work', 'words.json')))['words']


def cut(src, t0, dur, name, poster_at=None):
    mp4, jpg = os.path.join(plan, 'opts', name + '.mp4'), os.path.join(plan, 'opts', name + '.jpg')
    ff('-ss', f'{t0:.3f}', '-i', src, '-t', f'{dur:.3f}', '-vf', 'scale=540:960:flags=lanczos', '-c:v', 'libx264', '-preset', 'slow',
       '-crf', '27', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '96k', '-movflags', '+faststart', mp4)
    pa = dur - 0.15 if poster_at is None else poster_at      # just after the last word: captions still up
    ff('-ss', f'{t0 + max(0.05, min(dur - 0.1, pa)):.3f}', '-i', src, '-frames:v', '1', '-vf', 'scale=270:480:flags=lanczos', '-q:v', '4', jpg)


jobs = []
for b in D['beats']:
    st, en = b['start'], b['end']
    for L in 'ABC':
        jobs.append((os.path.join(P, 'sets', L, 'work', f'set_{L}.mp4'), st, en - st, f"b{b['n']:02d}{L.lower()}",
                     WORDS[b['last']]['e'] + 0.3 - st))
with ThreadPoolExecutor(6) as ex:
    list(ex.map(lambda j: cut(*j), jobs))
aroll = os.path.join(P, 'work', 'clip.mp4')
for b in D['beats']:
    ff('-ss', f"{b['start'] + 0.3:.3f}", '-i', aroll, '-frames:v', '1', '-vf', 'scale=270:480', '-q:v', '4',
       os.path.join(plan, 'posters', f"b{b['n']:02d}.jpg"))
ff('-i', aroll, '-vf', 'scale=540:960', '-c:v', 'libx264', '-crf', '27', '-preset', 'slow', '-c:a', 'aac', '-b:a', '96k',
   '-movflags', '+faststart', os.path.join(plan, 'media', 'clip.mp4'))
print('cut', len(jobs), 'option clips +', len(D['beats']), 'posters + media/clip.mp4')
