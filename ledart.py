"""Helpers for drawing LED panels in code: one pixel is one LED, black is unlit.

    from ledart import Panel, hexrgb, mix, grad, noise
    p = Panel(56, 56)
    p.sprite(ROWS, x, y, {'X': ['#FFD07A', '#E8435E'], 'E': '#FFFFFF'})   # a list is a gradient, light top-left
    p.sphere(cx, cy, r, ['#6E2406', '#A83A0A', '#DC5A0E', '#FF8418', '#FFA232', '#FFC060'])
    p.save('thing-panel.png', pad=5)                                       # also writes thing-panel-preview.png

The look depends on the panel following the rules in README.md: hard pixels, shading in bands, shadows above ~12%
brightness, saturated highlights.
"""
import math, os
from PIL import Image

OFF = 31            # the renderer treats a pixel whose brightest channel is at or under this as an unlit LED


def hexrgb(h):
    if isinstance(h, tuple): return h
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def mix(a, b, t):
    a, b = hexrgb(a), hexrgb(b)
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def grad(stops, t):
    """A colour along a list of stops, t in [0, 1]."""
    t = max(0., min(1., t)); n = len(stops) - 1; i = min(n - 1, int(t * n))
    return mix(stops[i], stops[i + 1], t * n - i)


def noise(x, y, seed=1):
    """A fixed value in [0, 1) per cell: texture that is the same on every run."""
    n = math.sin(x * 12.9898 + y * 78.233 + seed * 37.719) * 43758.5453
    return n - math.floor(n)


class Panel:
    def __init__(self, w, h):
        self.img = Image.new('RGB', (w, h)); self.px = self.img.load(); self.w, self.h = w, h

    def put(self, x, y, colour):
        x, y = round(x), round(y)
        if 0 <= x < self.w and 0 <= y < self.h: self.px[x, y] = hexrgb(colour)

    def get(self, x, y):
        return self.px[x, y]

    def sprite(self, rows, x0, y0, palette, mirror=False):
        """Pixel art from rows of letters ('.' is empty). A palette value is a colour, a list of colours for a
        diagonal gradient across the sprite (light top-left, deep bottom-right, as the agents are coloured), or a
        function of that gradient position t in [0, 1] returning a colour."""
        if isinstance(rows, str): rows = rows.strip('\n').split('\n')
        h = len(rows); w = max(len(r) for r in rows)
        for j, row in enumerate(rows):
            for i, c in enumerate(row):
                if c not in palette: continue
                v = palette[c]
                t = (i / max(1, w - 1)) * .45 + (j / max(1, h - 1)) * .55
                if isinstance(v, list): v = grad(v, t)
                elif callable(v): v = v(t)
                self.put(x0 + (w - 1 - i if mirror else i), y0 + j, v)
        return w, h

    def sphere(self, cx, cy, r, bands, light=(-.48, -.62, .62), texture=.11, glint=None, rim=None, seed=1,
               glint_at=(-.42, -.5), rim_dir=(.7, .7)):
        """A lit ball in flat bands (dark to light). texture moves cells up or down a band (peel, stone); glint is a
        colour for a few near-white LEDs at the highlight; rim is a colour for a back light on the shadow edge. glint_at is where the glint sits (in radii from
        the centre) and rim_dir the side the rim is on; both should agree with light."""
        ln = math.sqrt(sum(v * v for v in light)); L = tuple(v / ln for v in light)
        bands = [hexrgb(b) for b in bands]
        for y in range(self.h):
            for x in range(self.w):
                dx, dy = (x + .5 - cx) / r, (y + .5 - cy) / r
                d2 = dx * dx + dy * dy
                if d2 > 1: continue
                nz = math.sqrt(1 - d2)
                lam = max(0, dx * L[0] + dy * L[1] + nz * L[2])
                v = .1 + .9 * lam + (noise(x, y, seed) - .5) * texture
                c = bands[max(0, min(len(bands) - 1, int(v * len(bands))))]
                if glint and (dx - glint_at[0]) ** 2 + (dy - glint_at[1]) ** 2 < .018 and noise(x, y, seed + 1) > .2:
                    c = hexrgb(glint)
                if rim and d2 > .86 and dx * rim_dir[0] + dy * rim_dir[1] > .66:
                    c = mix(c, rim, .6)
                self.px[x, y] = c

    def save(self, path, pad=0, preview=True):
        img = self.img
        if pad:
            img = Image.new('RGB', (self.w + 2 * pad, self.h + 2 * pad)); img.paste(self.img, (pad, pad))
        img.save(path)
        if preview:
            root, ext = os.path.splitext(path)
            img.resize((img.width * 12, img.height * 12), Image.NEAREST).save(root + '-preview' + ext)
        return path
