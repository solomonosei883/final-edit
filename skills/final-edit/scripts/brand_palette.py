"""Put the brand first in a Skylight project's work/palette.json, from brand/brand.json.
Usage: python3 brand_palette.py <project dir> [brand.json]
Keeps whatever palette options the project already has (from `pc palette`) after the brand one, and picks the brand."""
import json, os, sys
d = os.path.abspath(sys.argv[1])
bp = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'brand', 'brand.json')
b = json.load(open(bp)); c = b['colors']; m = b['video_palette']
opt = {'name': 'brand', 'hue': 25.0, 'bright': c[m['bright']], 'dark': c[m['dark']], 'pale': c[m['pale']],
       'white': c[m['white']], 'black': c[m['black']], 'ring': '#E9EDF3'}
p = os.path.join(d, 'work', 'palette.json')
try: pal = json.load(open(p))
except Exception: pal = {'pick': 0, 'options': []}
pal['options'] = [opt] + [o for o in pal.get('options', []) if o.get('name') != 'brand']
pal['pick'] = 0
json.dump(pal, open(p, 'w'), indent=1)
print('brand palette first in', p, '->', {k: opt[k] for k in ('bright', 'dark', 'pale')})
