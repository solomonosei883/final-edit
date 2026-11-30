"""Fill the Final Edit board template with a project's plan data and make it safe to publish.

Usage: python3 make_board.py <plan-data.json> <out.html>
Template: ../templates/board/board-template.html (the glass board: composers, full view and downloads for every video).
Publish with capabilities {db: {}, assets: {}, downloads: true} and, next to the page:
  opts/bNNx.mp4 + .jpg   one preview + poster per option (cut_previews.py)
  posters/bNN.jpg + media/clip.mp4   your take (the side player, full view and download)
  rev/bNN-vN.mp4 + .jpg  revised scenes (publish_rev.py)
plan-data.json: {title, short_title?, clip, length (seconds, a number or "53.0 s"), source, style, credits?,
  beats: [{n, start, end, first, last, script, note, camera, options: [{letter, title, cat, catn, kind, desc, ref, refTitle, thumb}], rev?: {v, dur, what}}]}
The page <title> is page_title, else short_title (or the first three words of title) + " Plan"."""
import html, json, os, sys
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
from ascii_safe import ascii_safe
tpl = open(os.path.join(here, '..', 'templates', 'board', 'board-template.html'), encoding='utf-8').read()
data = json.load(open(sys.argv[1], encoding='utf-8'))
data['length'] = round(float(str(data.get('length', 0)).replace('s', '').strip() or 0), 3) or max(b['end'] for b in data['beats'])
title = data.get('page_title') or ((data.get('short_title') or ' '.join(str(data.get('title', 'Edit')).split()[:3])) + ' Plan')
blob = json.dumps(data, ensure_ascii=True).replace('</', '<\\/')
out = tpl.replace('__PLAN_DATA__', blob).replace('__TITLE__', html.escape(title))
out = ascii_safe(out)
os.makedirs(os.path.dirname(os.path.abspath(sys.argv[2])), exist_ok=True)
open(sys.argv[2], 'w', encoding='utf-8').write(out)
print('wrote', sys.argv[2], f'({len(out) // 1024} KB, title "{title}")')
