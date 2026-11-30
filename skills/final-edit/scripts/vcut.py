"""Silence cut for an already-vertical source. Writes work/clip.json, clip.mp4 (1080x1920, 30 fps, -g 24),
voice.wav (48k mono), words.json (clip timeline, Skylight format) and transcript.json (Arthur Brooks format, ms onsets)."""
import json, os, subprocess, sys
d = os.path.expanduser(sys.argv[1]); w = os.path.join(d, 'work')
W = json.load(open(os.path.join(w, 'podcast_words.json')))['words']
SRC_END = round(float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', os.path.join(d, 'raw', 'podcast.mp4')], capture_output=True, text=True, check=True).stdout), 3)
AIR, MIN_GAP = 0.10, 0.35
segs, a = [], 0.0
for x, y in zip(W, W[1:]):
    if y['s'] - x['e'] > MIN_GAP:
        segs.append([round(a, 3), round(x['e'] + AIR, 3)]); a = y['s'] - AIR
segs.append([round(a, 3), SRC_END])
# snap to frame grid so video and audio cut on the same frame
segs = [[round(s * 30) / 30, round(e * 30) / 30] for s, e in segs]
json.dump({"title": os.path.basename(d), "src": "raw/podcast.mp4", "why": "already-vertical source; pauses trimmed", "segments": segs},
          open(os.path.join(w, 'clip.json'), 'w'), indent=1)
fc, cat = [], ''
for k, (s, e) in enumerate(segs):
    fc.append(f'[0:v]trim=start={s:.4f}:end={e:.4f},setpts=PTS-STARTPTS,fps=30,scale=1080:1920:flags=lanczos,setsar=1[v{k}]')
    fc.append(f'[0:a]atrim=start={s:.4f}:end={e:.4f},asetpts=PTS-STARTPTS,aresample=48000,afade=t=in:d=0.012,'
              f'afade=t=out:st={max(0, e - s - 0.012):.4f}:d=0.012[a{k}]')
    cat += f'[v{k}][a{k}]'
fc.append(cat + f'concat=n={len(segs)}:v=1:a=1[v][a]')
out = os.path.join(w, 'clip.mp4')
subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', os.path.join(d, 'raw/podcast.mp4'),
                '-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '15', '-g', '24',
                '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', out], check=True)
subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', out, '-vn', '-ac', '1', '-ar', '48000',
                os.path.join(w, 'voice.wav')], check=True)
# remap words onto the clip timeline
def m(t):
    acc = 0.0
    for s, e in segs:
        if t < s: return acc
        if t <= e: return acc + t - s
        acc += e - s
    return acc
words = [{"w": x['w'], "s": round(m(x['s']), 3), "e": round(m(x['e']), 3)} for x in W]
dur = sum(e - s for s, e in segs)
json.dump({"words": words}, open(os.path.join(w, 'words.json'), 'w'), indent=0)
json.dump({"duration": round(dur, 3), "words": [{"i": i, "w": x['w'], "start": int(x['s'] * 1000), "end": int(x['e'] * 1000)}
          for i, x in enumerate(words)]}, open(os.path.join(d, 'transcript.json'), 'w'), indent=0)
json.dump({"segments": segs}, open(os.path.join(d, 'cut_list.json'), 'w'))
open(os.path.join(w, 'transcript.txt'), 'w').write(' '.join(x['w'] for x in words))
print(f'{len(segs)} pieces, {dur:.2f} s (was {SRC_END:.2f} s)')
