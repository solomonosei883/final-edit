"""Your B-roll treatment, baked into the picture file: light paper texture, darkened edges, blurred edges.
Usage: python -I edgefx.py in.jpg out.jpg"""
import os, sys
from PIL import Image, ImageChops, ImageFilter, ImageDraw
TEX = os.path.expanduser('~/.claude/skills/arthurcbrooks/assets/textures')
src, dst = sys.argv[1], sys.argv[2]
im = Image.open(src).convert('RGB'); W, H = im.size

def tex(name):
    t = Image.open(os.path.join(TEX, name)).convert('RGB')
    s = max(W / t.width, H / t.height); t = t.resize((int(t.width * s) + 1, int(t.height * s) + 1))
    return t.crop((0, 0, W, H))

# radial mask: 0 in the middle, 1 at the edges
m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
for k in range(60):
    f = k / 60
    d.ellipse([W * (0.5 - 0.62 + 0.30 * f), H * (0.5 - 0.6 + 0.28 * f), W * (0.5 + 0.62 - 0.30 * f), H * (0.5 + 0.6 - 0.28 * f)], fill=int(255 * (1 - f)))
edge = m.filter(ImageFilter.GaussianBlur(60))
# 1) blurred edges
im = Image.composite(im.filter(ImageFilter.GaussianBlur(22)), im, edge)
# 2) light paper texture: speckle multiply + mottled overlay, kept light
paper = ImageChops.multiply(im, tex('paper-white-rough.jpg')); im = Image.blend(im, paper, 0.45)
soft = ImageChops.overlay(im, tex('cloth-grey.jpg')); im = Image.blend(im, soft, 0.3)
# 3) darkened edges
dark = Image.new('RGB', (W, H), (8, 6, 6)); im = Image.composite(dark, im, edge.point(lambda v: int(v * 0.85)))
im.save(dst, quality=93); print(dst)
