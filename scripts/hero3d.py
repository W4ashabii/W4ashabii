"""Renders the 3D particle banner. python scripts/hero3d.py DEM_DIR OUT_DIR [first last | t ...]

DEM_DIR holds 3x3 zoom-11 Terrarium elevation tiles around Everest, named "dx.dy.png", from
https://registry.opendata.aws/terrain-tiles/. Needs numpy, scipy and Pillow with Raqm.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter, map_coordinates, zoom

W, H, FPS, SECONDS = 1100, 550, 20, 16
ROWS, COLS = 170, 540
N = ROWS * COLS
FRAMES = FPS * SECONDS
rng = np.random.default_rng(5)
NE = "/usr/share/fonts/noto/NotoSansDevanagari-Bold.ttf"
EN = "/usr/share/fonts/TTF/JetBrainsMonoNerdFontMono-ExtraBold.ttf"
MD = "/usr/share/fonts/TTF/JetBrainsMonoNerdFontMono-Medium.ttf"
hexc = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255.0
smooth = lambda x: (lambda t: t * t * t * (t * (6 * t - 15) + 10))(np.clip(x, 0, 1))


def ramp(v, stops):
    xs = [s[0] for s in stops]
    return np.stack([np.interp(v, xs, [hexc(s[1])[c] for s in stops]) for c in range(3)], 1)


def everest(folder):
    rows = []
    for j in (-1, 0, 1):
        r = [np.asarray(Image.open(Path(folder) / f"{i}.{j}.png").convert("RGB")).astype(float) for i in (-1, 0, 1)]
        rows.append(np.concatenate(r, 1))
    p = np.concatenate(rows, 0)
    return gaussian_filter(p[..., 0] * 256 + p[..., 1] + p[..., 2] / 256 - 32768, 1.0)


class Terrain:
    def __init__(self, folder):
        dem = everest(folder)
        fx, fy = (float(v) for v in (Path(folder) / "c").read_text().split()[2:])
        cx, cy = 256 + (fx % 1) * 256, 256 + (fy % 1) * 256
        half = 200
        u, v = np.meshgrid(np.linspace(-1, 1, COLS), np.linspace(-1, 1, ROWS))
        at = lambda u, v: map_coordinates(dem, [cy + v * half, cx + u * half], order=1, mode="nearest")
        h = at(u, v)
        e = 0.012
        gx, gy = (at(u + e, v) - at(u - e, v)), (at(u, v + e) - at(u, v - e))
        lo, hi = 4300.0, 8800.0
        n = (h - lo) / (hi - lo)
        self.scale = 1.45
        edge = smooth((1 - np.maximum(abs(u), abs(v))) / 0.18)
        self.p = np.stack([u * 2.6, n * self.scale * edge - 0.1, v * 2.6], -1).reshape(-1, 3)
        light = np.clip(0.55 - gx / 520 - gy / 1500, 0.1, 1.5)
        self.n = n.ravel()
        self.c = ramp(self.n, [(0, "#0b2a6b"), (.25, "#1565b8"), (.45, "#23b6d8"), (.62, "#bff4ff"), (1, "#ffffff")]) * (light * (0.25 + 0.75 * edge)).reshape(-1, 1)
        self.grid = self.p.reshape(ROWS, COLS, 3)


def spread(mask, width, n, depth):
    """n points inside a text mask, more of them on the edges"""
    m = np.asarray(mask).astype(float) / 255
    edge = np.clip(m - gaussian_filter(m, 3), 0, None)
    w = (m * 0.35 + edge * 3.2).ravel()
    i = rng.choice(w.size, n, p=w / w.sum())
    y, x = np.divmod(i, m.shape[1])
    k = width / m.shape[1]
    return np.stack([(x + rng.random(n) - m.shape[1] / 2) * k, -(y + rng.random(n) - m.shape[0] / 2) * k, rng.uniform(-depth, depth, n)], 1)


def words(lines, font, size, width):
    f = ImageFont.truetype(font, size, layout_engine=ImageFont.Layout.RAQM)
    boxes = [f.getbbox(l) for l in lines]
    w, step = max(b[2] for b in boxes) + 40, int(size * 1.12)
    im = Image.new("L", (w, step * len(lines) + size // 2))
    d = ImageDraw.Draw(im)
    for i, l in enumerate(lines):
        d.text((20, i * step + size // 10), l, font=f, fill=255)
    im = im.crop(im.getbbox())
    return spread(im, width, N, 0.07)


def eye():
    n1, n2, n3 = int(N * .62), int(N * .10), int(N * .20)
    n4 = N - n1 - n2 - n3
    a = rng.integers(0, 230, n1) / 230 * 2 * np.pi + rng.normal(0, .006, n1)
    r = 0.27 + 0.46 * rng.random(n1) ** .8
    a = a + 0.10 * np.sin(r * 16 + a * 7)
    iris = np.stack([r * np.cos(a), r * np.sin(a), 0.16 * (r - .3)], 1)
    ic = ramp((r - .27) / .46 + .10 * np.sin(a * 23), [(0, "#ffd06b"), (.22, "#ff8a4a"), (.42, "#2fe0d2"), (.8, "#2a7dff"), (1, "#7a4dff")]) * (0.35 + .65 * (np.sin(a * 41 + 5 * np.sin(a * 9)) > -.2))[:, None]
    a = rng.random(n2) * 2 * np.pi
    q = np.where(rng.random(n2) < .5, .265, .745) + rng.normal(0, .007, n2)
    ring = np.stack([q * np.cos(a), q * np.sin(a), np.zeros(n2)], 1)
    rc = np.where((q < .5)[:, None], hexc("#ffe2a0"), hexc("#8fa8ff")) * 1.2
    x = rng.uniform(-1.75, 1.75, n3)
    side = np.where(rng.random(n3) < .6, 1, -1)
    lid = lambda x, s: np.where(s > 0, .86, .74) * s * (1 - (np.abs(x) / 1.75) ** 2.1)
    fold = np.where(rng.random(n3) < .3, .13, 0) * (side > 0)
    lids = np.stack([x, lid(x, side) + fold + rng.normal(0, .008, n3), np.zeros(n3) + .08], 1)
    lc = np.where(fold[:, None] > 0, hexc("#7a4dff") * .8, hexc("#ff6fb0"))
    k = rng.integers(0, 64, n4)
    bx = -1.62 + 3.24 * k / 63
    t = rng.random(n4)
    top = rng.random(n4) < .75
    s = np.where(top, 1, -1)
    ln = np.where(top, .34, .15)
    lash = np.stack([bx + bx * .22 * t ** 1.4, lid(bx, s) + s * ln * t, .08 + .25 * t], 1)
    hc = hexc("#ff9fd0")[None] * (1.1 - t)[:, None]
    kind = np.concatenate([np.zeros(n1), np.zeros(n2), np.ones(n3 + n4)])
    return np.concatenate([iris, ring, lids, lash]), np.concatenate([ic, rc, lc, hc]), kind


class Scene:
    def __init__(self, folder):
        self.t = Terrain(folder)
        mix = rng.permutation(N)
        p, c, k = eye()
        self.eye = (p[mix], c[mix], k[mix])
        self.hi = words(["नमस्ते"], NE, 330, 4.0)
        self.hi_c = ramp((self.hi[:, 0] + 2.0) / 4.0, [(0, "#ffd86b"), (.5, "#ff7a59"), (1, "#ff4fa0")])
        self.me = words(["SIDDHANT", "BHATTARAI"], EN, 260, 4.5)
        self.me_c = ramp((self.me[:, 0] + 2.25) / 4.5, [(0, "#3fe0e8"), (.5, "#8f7bff"), (1, "#ff5fa2")])
        self.delay = rng.random(N)
        blur = lambda p: np.argsort(p[:, 0] + rng.normal(0, .25, N))
        for a, b in (("eye", "hi"), ("hi", "me")):
            src = self.eye[0] if a == "eye" else self.hi
            order = np.empty(N, int)
            order[blur(src)] = blur(getattr(self, b))
            setattr(self, b, getattr(self, b)[order])
            setattr(self, b + "_c", getattr(self, b + "_c")[order])
        self.r1, self.r2 = rng.normal(0, 1, (N, 3)), rng.random(N) * 2 * np.pi
        self.bright = rng.lognormal(-.25, .6, N)
        self.stars = np.zeros((H, W, 3))
        ys, xs = rng.integers(0, H, 420), rng.integers(0, W, 420)
        self.stars[ys, xs] = rng.random((420, 1)) ** 3 * 1.6 * np.array([.8, .9, 1])
        self.stars = gaussian_filter(self.stars, (.6, .6, 0))
        yy = np.linspace(0, 1, H)[:, None, None]
        self.back = hexc("#03050f") * (1 - yy) + hexc("#0a1440") * yy

    @staticmethod
    def turn(p, yaw, pitch):
        c, s = np.cos(yaw), np.sin(yaw)
        x, z = p[:, 0] * c + p[:, 2] * s, -p[:, 0] * s + p[:, 2] * c
        c, s = np.cos(pitch), np.sin(pitch)
        return np.stack([x, p[:, 1] * c - z * s, p[:, 1] * s + z * c], 1)

    def shape(self, k, t):
        """positions in camera space (camera at z=+3.6 looking to -z), colours"""
        if k == 0:
            s = (t + 2) % SECONDS - 2
            yaw, dist = 0.80 - 0.15 * s, 1.75 - 0.10 * s
            q = self.turn(self.t.p, yaw, 0.27) + [0, -.98, dist - 1.0]
            wave = np.exp(-((np.hypot(self.t.p[:, 0], self.t.p[:, 2]) - (s * 1.1 % 3.4)) / .09) ** 2)
            return q, self.t.c * 1.9 + wave[:, None] * hexc("#3fe0e8") * .9
        sway = .30 * np.sin(t * 1.1)
        if k == 1:
            p, c, kind = self.eye
            s = t - 5.0
            look = np.array([.34 * np.sin(s * 2.3), .05 * np.sin(s * 3.1), 0])
            blink = 1 - .93 * np.exp(-((s - 1.9) / .13) ** 2)
            q = p + look * (1 - kind)[:, None]
            q = q * [1, blink, 1]
            q[:, 1] -= .25 * (1 - blink)
            return self.turn(q, sway * .7, .05), c * .95
        if k == 2:
            return self.turn(self.hi, sway, .06 * np.sin(t)), self.hi_c * (1.7 + 1.2 * np.exp(-((self.hi[:, 0] - (t - 8.8) * 2.6 + 2.0) / .16) ** 2))[:, None]
        return self.turn(self.me, sway * .9, .05 * np.sin(t * 1.3)), self.me_c * (1.9 + 1.4 * np.exp(-((self.me[:, 0] - (t - 12.0) * 2.4 + 2.2) / .18) ** 2))[:, None]

    # when each change starts and ends: Everest, eye, namaste, name, Everest
    CUTS = ((3.6, 5.3, 0, 1), (7.3, 8.8, 1, 2), (10.5, 12.0, 2, 3), (14.5, 16.0, 3, 0))

    def points(self, t):
        t = t % SECONDS
        now = 0
        for a, b, src, dst in self.CUTS:
            if t >= b:
                now = dst
            elif t >= a:
                f = smooth(((t - a) / (b - a) - .38 * self.delay) / .62)[:, None]
                p0, c0 = self.shape(src, t)
                p1, c1 = self.shape(dst, t)
                go = np.sin(np.pi * f)
                p = p0 * (1 - f) + p1 * f
                ang = (go[:, 0] * 1.5) * (1 if src % 2 else -1)
                c, s = np.cos(ang), np.sin(ang)
                x, z = p[:, 0] * c + p[:, 2] * s, -p[:, 0] * s + p[:, 2] * c
                p = np.stack([x, p[:, 1], z], 1)
                w = np.stack([np.sin(2.1 * p[:, 1] + 1.7 * t + self.r2 * .15), np.sin(2.4 * p[:, 0] + 1.3 * t), np.cos(1.9 * p[:, 0] + 2 * p[:, 1])], 1)
                out = p / (np.linalg.norm(p, axis=1, keepdims=True) + .35)
                p = p + go * (w * .34 + self.r1 * .16 + out * (.25 + .5 * self.delay[:, None]))
                return p, (c0 * (1 - f) + c1 * f) * (1 - .45 * go), (1 - f[:, 0]) if src == 0 else (f[:, 0] if dst == 0 else 0 * f[:, 0])
        p, c = self.shape(now, t)
        return p, c, np.full(N, float(now == 0))

    def project(self, p):
        d = 3.6 - p[:, 2]
        ok = d > .25
        k = 1.12 * H / np.maximum(d, .25)
        return W / 2 + p[:, 0] * k, H / 2 - p[:, 1] * k, d, ok

    def frame(self, t):
        acc = np.zeros((H * W, 3))
        subs = 3
        for s in range(subs):
            p, c, land = self.points(t + (s - 1) / FPS / subs * .9)
            x, y, d, ok = self.project(p)
            a = self.bright * np.clip(3.4 / d, .3, 2.2) ** 1.5
            if land.max() > 0:  # ridges hide what is behind them
                q = 5
                zb = np.full((H // q + 1, W // q + 1), 1e9)
                g = p.reshape(ROWS, COLS, 3)
                g = np.concatenate([g[:-1] * (1 - f) + g[1:] * f for f in (0, .25, .5, .75)]).reshape(-1, 3) if land.min() > .98 else p
                gx, gy, gd, go = self.project(g)
                ix, iy = (gx // q).astype(int), (gy // q).astype(int)
                m = go & (ix >= 0) & (iy >= 0) & (ix < zb.shape[1]) & (iy < zb.shape[0])
                np.minimum.at(zb, (iy[m], ix[m]), gd[m])
                ix, iy = np.clip((x // q).astype(int), 0, zb.shape[1] - 1), np.clip((y // q).astype(int), 0, zb.shape[0] - 1)
                hidden = (d > zb[iy, ix] + .13) * land
                a = a * (1 - .93 * hidden) * (1 + land * 1.1 * np.clip(1.4 - .28 * d, 0, 1))
            m = ok & (x >= 0) & (y >= 0) & (x < W - 1) & (y < H - 1)
            x, y, a, c = x[m], y[m], a[m], c[m]
            ix, iy = x.astype(int), y.astype(int)
            fx, fy = x - ix, y - iy
            for ox, oy, w in ((0, 0, (1 - fx) * (1 - fy)), (1, 0, fx * (1 - fy)), (0, 1, (1 - fx) * fy), (1, 1, fx * fy)):
                i = (iy + oy) * W + ix + ox
                for ch in range(3):
                    acc[:, ch] += np.bincount(i, w * a * c[:, ch], H * W)
        im = acc.reshape(H, W, 3) / subs
        half = im[:H // 2 * 2, :W // 2 * 2].reshape(H // 2, 2, W // 2, 2, 3).mean((1, 3))
        glow = gaussian_filter(half, (1.6, 1.6, 0)) * .5 + gaussian_filter(half, (6, 6, 0)) * .32
        tiny = half[:H // 8 * 4, :W // 8 * 4].reshape(H // 8, 4, W // 8, 4, 3).mean((1, 3))
        far = gaussian_filter(tiny, (6, 6, 0)) * .42
        up = lambda a: zoom(a, (H / a.shape[0], W / a.shape[1], 1), order=1)
        im = im * .85 + up(glow) + up(far)
        peak = im.max(2, keepdims=True) + 1e-6
        lit = 1 - np.exp(-.95 * peak)
        white = np.clip((peak - 1.6) / 9, 0, .6)  # only the very brightest spots turn white
        im = lit * (im / peak * (1 - white) + white)
        im = self.back + self.stars * .8 + im
        im[-90:] *= np.linspace(1, .35, 90)[:, None, None]
        return Image.fromarray((np.clip(im, 0, 1) ** .92 * 255).astype(np.uint8))


def label(im):
    """the line that stays on screen"""
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(MD, 17)
    d.text((W / 2, H - 28), "Siddhant Bhattarai  ·  computer vision  ·  OCR  ·  Nepali AI", font=f, fill="#d5e0fa", anchor="mm")
    return im


if __name__ == "__main__":
    dem, out, rest = sys.argv[1], Path(sys.argv[2]), sys.argv[3:]
    sc = Scene(dem)
    if rest[:1] == ["t"]:
        ims = [label(sc.frame(float(t))) for t in rest[1:]]
        sheet = Image.new("RGB", (W * 2, H * ((len(ims) + 1) // 2)))
        for i, im in enumerate(ims):
            sheet.paste(im, (i % 2 * W, i // 2 * H))
        sheet.resize((sheet.width * 7 // 10, sheet.height * 7 // 10)).save(out / "sheet.png")
    else:
        for i in range(int(rest[0]), int(rest[1])):
            label(sc.frame(i / FPS)).save(out / f"{i:04d}.png", compress_level=1)
