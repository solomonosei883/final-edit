"""Final Edit builder: Skylight's builder (unchanged, imported) + two Arthur Brooks scene types.

  painting  {img, tex: true}      a painting pre-painted by paint.py, rough paper on top (house standard section 2);
                                  the slide-in comes from "in": "pan" and the slow push from the drift.
  card      {bg: red|paper|dark}  a text card on rough paper (Arthur Brooks Text-Centric); its words are captions
                                  with "pos": "mid" (and "ink": "dark" on paper).

Usage: python -I fe_build.py <set dir>     (set dir = a Skylight project: work/plan.json, words.json, palette.json, aroll.mp4)
"""
import os, shutil, subprocess, sys

SK = os.path.expanduser('~/.claude/skills/skylight/scripts')
AB = os.path.expanduser('~/.claude/skills/arthurcbrooks/assets/textures')
sys.path.insert(0, SK)
import build as sky  # noqa: E402

# Extra caption spot: centred at chest height, below a face-to-camera speaker's face and above the app UI band
# (the zone just under a talking head's face, ~0.66-0.76 of the frame). Use "pos": "chest".
sky.POS.setdefault('chest', dict(center=True, top=0.68, align='center', maxw=960))


class HybridWords(sky.Words):
    """Spoken pages align to the voice as usual. A page with "free": step (a hook line nobody says) pops its words
    every `step` seconds from the page's "s", without moving the spoken-word cursor."""
    def __init__(self, words, free):
        super().__init__(words)
        self.free, self.mode = free, None

    def seek(self, t):
        key = round(t, 3)
        if key in self.free:
            self.mode = [t, self.free[key], 0]
            return
        self.mode = None
        super().seek(t)

    def take(self, token, fallback):
        if self.mode:
            base, step, n = self.mode
            self.mode[2] += 1
            return base + n * step, base + (n + 1) * step
        return super().take(token, fallback)


class FinalBuild(sky.Build):
    def __init__(self, d):
        super().__init__(d)
        free = {round(float(p['s']), 3): float(p['free']) for p in self.plan['captions'] if p.get('free')}
        self.words = HybridWords(self.words.w, free)

    def sc_painting(self, s, on, off):
        out = f'<img class="fill" src="{sky.esc(s["img"])}">'
        if s.get('tex', True):
            out += ('<img class="fill" src="assets/tex/ab/cloth-grey.jpg" style="mix-blend-mode:overlay;opacity:0.6;object-fit:cover">'
                    '<img class="fill" src="assets/tex/ab/paper-white-rough.jpg" style="mix-blend-mode:multiply;opacity:0.75;object-fit:cover">')
        if s.get('grad', True):
            out += '<div class="lowgrad soft"></div>'
        return out

    def sc_card(self, s, on, off):
        p = self.pal
        bg = s.get('bg', 'red')
        col = {'red': p['bright'], 'paper': p['white'], 'dark': p['black']}[bg]
        return (f'<div class="fill" style="background:{col}"></div>'
                f'<img class="fill" src="assets/tex/ab/paper-white-rough.jpg" style="mix-blend-mode:multiply;opacity:{0.55 if bg == "paper" else 0.8};object-fit:cover">'
                '<img class="fill" src="assets/tex/ab/cloth-grey.jpg" style="mix-blend-mode:overlay;opacity:0.35;object-fit:cover">')


def main():
    d = os.path.abspath(sys.argv[1])
    a = os.path.join(d, 'scenes', 'assets')
    os.makedirs(os.path.join(a, 'tex', 'ab'), exist_ok=True)
    shutil.copy(os.path.join(d, 'work', 'aroll.mp4'), os.path.join(a, 'aroll.mp4'))
    if not os.path.exists(os.path.join(a, 'tex', 'paper.png')):
        subprocess.run([sys.executable, '-X', 'utf8', os.path.join(SK, 'gen_assets.py'), d], check=True)
    for f in ('cloth-grey.jpg', 'paper-white-rough.jpg'):
        shutil.copy(os.path.join(AB, f), os.path.join(a, 'tex', 'ab', f))
    FinalBuild(d).write()
    swap_font(d)


def swap_font(d):
    """plan "font": {"family": "poppins", "dir": "<folder with poppins-latin-<weight>-normal.woff2>"}:
    the caption/label font (Skylight's 'PCSans', DM Sans) becomes the brand font, one face per weight file."""
    import json, re, glob
    plan = json.load(open(os.path.join(d, 'work', 'plan.json')))
    f = plan.get('font')
    if not f:
        return
    fam, src = f['family'].lower(), os.path.expanduser(f['dir'])
    files = sorted(glob.glob(os.path.join(src, f'{fam}-latin-*-normal.woff2')))
    assert files, f'no {fam} woff2 files in {src}'
    fd = os.path.join(d, 'scenes', 'assets', 'fonts'); os.makedirs(fd, exist_ok=True)
    faces, weights = [], []
    for p in files:
        w = int(re.search(r'-(\d{3})-normal', p).group(1)); weights.append(w)
        shutil.copy(p, os.path.join(fd, os.path.basename(p)))
    lo = min(weights)
    for p, w in sorted(zip(files, weights), key=lambda x: x[1]):
        rng = f'100 {w}' if w == lo else (f'{w} 1000' if w == max(weights) else f'{w}')
        faces.append(f"@font-face {{ font-family: 'PCSans'; src: url('assets/fonts/{os.path.basename(p)}') format('woff2'); "
                     f"font-weight: {rng}; font-display: block; }}")
    idx = os.path.join(d, 'scenes', 'index.html'); h = open(idx).read()
    old = re.search(r"@font-face \{ font-family: 'PCSans';[^}]*\}", h)
    assert old, 'PCSans @font-face not found in the built page'
    open(idx, 'w').write(h[:old.start()] + '\n'.join(faces) + h[old.end():])
    print(f'font: PCSans -> {fam} ({", ".join(map(str, sorted(weights)))})')


if __name__ == '__main__':
    main()
