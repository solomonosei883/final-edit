import re, sys
h = open(sys.argv[1]).read(); bad = 0
for m in re.finditer(r'<div class="cap[^"]*"[^>]*data-on="([\d.]+)" data-off="([\d.]+)"', h):
    on, off = float(m.group(1)), float(m.group(2))
    txt = ' '.join(re.findall(r'>([^<>]{2,})<', h[m.end():m.end() + 500]))[:50]
    if off - on < 0.3: bad += 1; print(f"  SHORT {on:.3f}-{off:.3f} {txt}")
print(sys.argv[2], "short caption pages:", bad)
sys.exit(1 if bad else 0)
