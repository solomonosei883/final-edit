"""Caption pages that stay on screen past a cut into a different kind of scene (e.g. an A-roll caption over a cut-away).
Usage: python3 check_spill.py <set dir>"""
import json, os, re, sys, html as H
d = sys.argv[1]; h = open(os.path.join(d, 'scenes', 'index.html')).read()
plan = json.load(open(os.path.join(d, 'work', 'plan.json'))); sc = plan['scenes']
bad = 0
for m in re.finditer(r'<div class="cap[^"]*"[^>]*data-on="([\d.]+)" data-off="([\d.]+)"', h):
    on, off = float(m.group(1)), float(m.group(2))
    txt = H.unescape(' '.join(re.findall(r'>([^<>]{2,})<', h[m.end():m.end() + 600])))[:60]
    k = max(i for i, s in enumerate(sc) if s['s'] <= on + 0.02)
    cut = sc[k]['e']
    if off > cut + 0.02 and k + 1 < len(sc) and sc[k + 1]['type'] != sc[k]['type']:
        bad += 1; print(f"  SPILL {off - cut:.2f}s  page {on:.2f}-{off:.2f} over cut {cut:.2f} ({sc[k]['type']} -> {sc[k + 1]['type']})  {txt!r}")
print(f"{bad} caption pages spill into the next scene")
sys.exit(1 if bad else 0)
