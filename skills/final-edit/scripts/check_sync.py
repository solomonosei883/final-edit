"""Every caption word vs the voice. Exits 1 on any problem.

  OFF        a word comes on more than 1 frame away from the same spoken word
  NOT SPOKEN a word that is never said (only allowed on "free" pages)
  LATE       a word comes on after its page is already gone (a wrong word index: the next page cut it off)
  MOVED      a page opens > 0.35 s away from where the plan put it (a word was taken from another sentence)
Usage: python3 check_sync.py <set dir>"""
import json, os, re, sys, html
d = sys.argv[1]
h = open(os.path.join(d, 'scenes', 'index.html')).read()
W = json.load(open(os.path.join(d, 'work', 'words.json')))['words']
plan = json.load(open(os.path.join(d, 'work', 'plan.json')))
caps = plan['captions']
norm = lambda w: re.sub(r"[^a-z0-9']", '', w.lower().replace('’', "'"))
pages = list(re.finditer(r'<div class="cap[^"]*"[^>]*data-on="([\d.]+)" data-off="([\d.]+)"', h))
bad = n = 0
if len(pages) != len(caps):
    print(f"  page count {len(pages)} != plan captions {len(caps)}: cannot pair pages with the plan"); bad += 1
for k, m in enumerate(pages):
    on, off = float(m.group(1)), float(m.group(2))
    end = pages[k + 1].start() if k + 1 < len(pages) else len(h)
    cap = caps[k] if k < len(caps) else {}
    free = bool(cap.get('free'))
    if cap and not free and 'on' not in cap and abs(on - (float(cap['s']) - 0.04)) > 0.35:
        bad += 1; print(f"  MOVED page {k} opens {on:.2f}, plan says {cap['s']:.2f}: {cap['at']!r}")
    for w in re.finditer(r'<span class="(?:w|w lt|hl|pill)"[^>]*data-t="([\d.]+)"[^>]*>(.*?)</span>', h[m.end():end]):
        tt = float(w.group(1)); txt = html.unescape(re.sub(r'<[^>]+>', '', w.group(2)))
        if free:
            continue
        n += 1
        if tt > off + 0.01:
            bad += 1; print(f"  LATE  {txt!r} at {tt:.2f}, but its page is gone at {off:.2f}: {cap.get('at', '')!r}")
        first = norm(txt.split()[0])
        cands = [x['s'] for x in W if norm(x['w']) == first or (len(first) > 3 and norm(x['w']).startswith(first[:4]))]
        if not cands:
            bad += 1; print(f"  NOT SPOKEN {tt:6.2f} {txt!r}"); continue
        best = min(cands, key=lambda s: abs(s - tt))
        if abs(best - tt) > 0.04:
            bad += 1; print(f"  OFF {tt - best:+.2f}s shown {tt:6.2f}, said {best:6.2f} {txt!r}")
print(f"{n} caption words checked, {bad} out of sync")
sys.exit(1 if bad else 0)
