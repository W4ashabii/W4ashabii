"""Draws the puppet show banner, one SVG picture per frame.

python scripts/show.py OUT_DIR first last        renders frames (needs rsvg-convert)
python scripts/show.py OUT_DIR t 1.5 6 10        renders those seconds, for a look
"""
import math
import random
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

W, H, FPS, SECONDS = 1100, 550, 20, 20
INK, RED, GOLD, PALE, CREAM, LEAF, SKYBLUE, NIGHT = "#3a1d14", "#a8231c", "#dca12f", "#f6d98a", "#f7ead0", "#4d7a3a", "#2d5f8b", "#23304f"
SERIF = "Noto Serif Devanagari,Noto Serif,serif"
FLOOR = 452
sin, cos, pi = math.sin, math.cos, math.pi


# ---------- small helpers ----------
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def spring(x):
    """rises to 1, goes a little past it and settles"""
    return 0 if x <= 0 else 1 - math.exp(-5.2 * x) * cos(7.5 * x)


def f(v):
    return f"{v:.1f}".rstrip("0").rstrip(".") if isinstance(v, float) else str(v)


def pts(p):
    return " ".join(f"{x:.1f},{y:.1f}" for x, y in p)


def poly(p, fill, stroke="none", sw=1, extra=""):
    return f'<polygon points="{pts(p)}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round" {extra}/>'


def line(p, stroke, sw=1.0, extra=""):
    return f'<polyline points="{pts(p)}" fill="none" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" {extra}/>'


def path(d, fill="none", stroke="none", sw=1.0, extra=""):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" {extra}/>'


def circ(x, y, r, fill, stroke="none", sw=1.0, extra=""):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>'


def ell(x, y, rx, ry, fill, extra=""):
    return f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{fill}" {extra}/>'


def rect(x, y, w, h, fill, extra=""):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}" {extra}/>'


def g(body, move="", extra=""):
    return f'<g transform="{move}" {extra}>{body}</g>'


def text(x, y, s, size, fill, anchor="middle", weight=700, extra=""):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-family="{SERIF}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}" {extra}>{s}</text>'


SHADOW = 'filter="url(#cut)"'
DEFS = f"""<defs>
<filter id="cut" x="-10%" y="-10%" width="125%" height="125%"><feDropShadow dx="3" dy="4" stdDeviation="2.5" flood-color="#2a120a" flood-opacity=".42"/></filter>
<linearGradient id="sky" x2="0" y2="1"><stop stop-color="#e9a65a"/><stop offset=".45" stop-color="#f3cf92"/><stop offset="1" stop-color="#f8e8c4"/></linearGradient>
<linearGradient id="dome" x2="1"><stop stop-color="#fffaf0"/><stop offset=".6" stop-color="#f3e6cd"/><stop offset="1" stop-color="#d3bd97"/></linearGradient>
<linearGradient id="gold" x2="1"><stop stop-color="#a86d16"/><stop offset=".35" stop-color="#f8d777"/><stop offset=".65" stop-color="#dca12f"/><stop offset="1" stop-color="#8f5a12"/></linearGradient>
<linearGradient id="wood" x2="1"><stop stop-color="#3b1c10"/><stop offset=".5" stop-color="#74401f"/><stop offset="1" stop-color="#351a0f"/></linearGradient>
<linearGradient id="plank" x2="0" y2="1"><stop stop-color="#8b4d25"/><stop offset="1" stop-color="#3f1f11"/></linearGradient>
<radialGradient id="spot" cx=".5" cy=".42" r=".72"><stop offset=".45" stop-color="#2a0f08" stop-opacity="0"/><stop offset="1" stop-color="#1d0a06" stop-opacity=".62"/></radialGradient>
<radialGradient id="glow"><stop stop-color="#fff0b0" stop-opacity=".95"/><stop offset=".3" stop-color="#ffb63d" stop-opacity=".5"/><stop offset="1" stop-color="#ff8a1f" stop-opacity="0"/></radialGradient>
<linearGradient id="gaze" x2="0" y2="1"><stop stop-color="#fff3b8" stop-opacity=".75"/><stop offset="1" stop-color="#ffd76a" stop-opacity=".18"/></linearGradient>
<pattern id="dhaka" width="16" height="16" patternUnits="userSpaceOnUse"><rect width="16" height="16" fill="#c8372d"/><path d="M8 0L16 8L8 16L0 8Z" fill="#f3b43c"/><path d="M8 4L12 8L8 12L4 8Z" fill="#1f6b52"/><path d="M0 0H3V3H0ZM13 0H16V3H13ZM0 13H3V16H0ZM13 13H16V16H13Z" fill="#fff1d0"/></pattern>
<pattern id="brick" width="16" height="10" patternUnits="userSpaceOnUse"><rect width="16" height="10" fill="#a9482f"/><path d="M0 0H16M0 5H16M4 0V5M12 5V10" stroke="#7d2f1f" stroke-width="1"/></pattern>
<pattern id="tile" width="9" height="8" patternUnits="userSpaceOnUse"><rect width="9" height="8" fill="#7f3420"/><path d="M0 0V8M4.5 0V8" stroke="#5a2113" stroke-width="1.2"/><path d="M0 7.5H9" stroke="#a35236" stroke-width=".8"/></pattern>
<pattern id="brocade" width="14" height="14" patternUnits="userSpaceOnUse"><rect width="14" height="14" fill="#b3202a"/><circle cx="7" cy="7" r="1.7" fill="#f2c14e"/><circle cx="0" cy="0" r="1" fill="#f2c14e"/><circle cx="14" cy="14" r="1" fill="#f2c14e"/><circle cx="14" cy="0" r="1" fill="#f2c14e"/><circle cx="0" cy="14" r="1" fill="#f2c14e"/></pattern>
</defs>"""


# ---------- sky, Himal, hills ----------
def cloud(x, y, s, tone="#fff6e2"):
    """a curled cloud, as in paubha painting"""
    b = ""
    for dx, dy, r in ((-34, 4, 15), (-14, -6, 20), (12, -4, 18), (34, 5, 13)):
        b += circ(dx, dy, r, tone, "#c9764a", 1.6)
    b += path("M-52 14Q0 24 52 14L46 20Q0 30 -46 20Z", tone, "#c9764a", 1.6) + rect(-44, 5, 88, 12, tone)
    for dx, dy, r in ((-34, 4, 8), (-14, -6, 11), (12, -4, 10), (34, 5, 7)):
        b += path(f"M{dx - r} {dy}a{r} {r} 0 1 1 {r} {r}a{r * .55:.1f} {r * .55:.1f} 0 1 1 {r * .3:.1f} -{r * .95:.1f}", "none", "#d98f5e", 1.5)
    return g(b, f"translate({x:.1f} {y:.1f}) scale({s})")


def peak(x, y, w, h, seed, cap=.55):
    """one mountain: lit side, shaded side, jagged snow"""
    r = random.Random(seed)
    a, b = (x - w * .52, y + h), (x + w * .5, y + h)
    left = [(x + (a[0] - x) * k + r.uniform(-5, 5), y + h * k + r.uniform(-4, 4)) for k in (.25, .5, .75)]
    right = [(x + (b[0] - x) * k + r.uniform(-5, 5), y + h * k + r.uniform(-4, 4)) for k in (.25, .5, .75)]
    mid = [(x + r.uniform(-9, 11) * (1 + k), y + h * k) for k in (.2, .4, .6, .8, 1)]
    out = poly([(x, y)] + left + [a] + mid[::-1], "#7d93b5") + poly([(x, y)] + right + [b] + mid[::-1], "#526a92")
    k = cap
    lx, rx = x + (a[0] - x) * k, x + (b[0] - x) * k
    zig = [(lx + (rx - lx) * i / 8, y + h * k + (r.uniform(-20, -4) if i % 2 else r.uniform(4, 20))) for i in range(9)]
    m2 = [p for p in mid if p[1] < y + h * k]
    out += poly([(x, y)] + [p for p in left if p[1] < y + h * k] + zig[:5] + m2[::-1], "#fffaf0") + poly([(x, y)] + [p for p in right if p[1] < y + h * k] + zig[:3:-1] + m2[::-1], "#cfdcec")
    return out


PEAKS = g("".join((peak(70, 190, 260, 230, 1), peak(1010, 178, 280, 240, 2), peak(330, 172, 270, 250, 3), peak(800, 160, 290, 262, 4),
                   peak(196, 128, 230, 300, 5, .6), peak(228, 140, 190, 290, 6, .55), peak(910, 116, 300, 320, 7, .6), peak(545, 150, 330, 280, 8, .6))), "", SHADOW)


def hill(y, amp, seed, col, dark, rows):
    r = random.Random(seed)
    ph = r.random() * 6
    top = lambda x: y + amp * sin(x / 150 + ph) + amp * .4 * sin(x / 61 + 2 * ph)
    b = poly([(0, 520)] + [(x, top(x)) for x in range(0, 1101, 20)] + [(1100, 520)], col)
    for i in range(1, rows):  # rice terraces
        b += line([(x, top(x) + i * 13 + 3 * sin(x / 33 + i * 1.7)) for x in range(0, 1101, 20)], dark, 1.6, 'opacity=".55"')
    return g(b, "", SHADOW)


HILLS = (hill(338, 20, 3, "#7f9a63", "#5d7a47", 9), hill(384, 16, 8, "#57803f", "#3f6430", 8))


def pine(x, y, s, t, k=0):
    sway = 1.6 * sin(t * 1.5 + x * .02)
    b = rect(-3, -16, 6, 18, "#5b3217")
    for i in range(5):
        w, yy = 27 - i * 4.6, -12 - i * 15
        b += g(poly([(-w, yy), (0, yy - 27), (w, yy), (w * .5, yy - 3), (0, yy + 3), (-w * .5, yy - 3)], ("#2f5b34", "#3b6e3d")[i % 2]) + poly([(0, yy - 27), (w, yy), (w * .5, yy - 3), (0, yy + 3)], "#1e4427", extra='opacity=".45"'), f"rotate({sway * (i + 1) * .35:.2f})")
    return g(b, f"translate({x} {y}) scale({s})")


def rhododendron(x, y, s, t, seed):
    """lali gurans, the national flower"""
    r = random.Random(seed)
    b = path("M0 2C-3 -22 4 -30 -2 -52M0 -26C10 -36 16 -42 22 -54M-1 -32C-12 -40 -16 -46 -24 -54", "none", "#5a3018", 6)
    blobs = [(0, -74, 27), (-26, -62, 21), (26, -64, 22), (-13, -92, 18), (15, -92, 18)]
    for dx, dy, q in blobs:
        b += circ(dx, dy, q, "#3f6b35")
    for dx, dy, q in blobs:
        b += circ(dx - 4, dy - 5, q * .72, "#548545")
    for dx, dy, q in blobs:
        for _ in range(4):
            a, d = r.random() * 6.28, q * r.uniform(.15, .85)
            X, Y = dx + d * cos(a), dy + d * sin(a)
            b += "".join(circ(X + 3.4 * cos(i * 1.256), Y + 3.4 * sin(i * 1.256), 2.9, "#d3263a") for i in range(5)) + circ(X, Y, 1.9, "#ffd9a0")
    return g(g(b, f"rotate({1.5 * sin(t * 1.2 + seed):.2f})"), f"translate({x} {y}) scale({s})")


def banana(x, y, s, t):
    b = path("M0 0C-3 -30 3 -50 0 -74", "none", "#7d8f3c", 9)
    for i, a in enumerate((-78, -48, -18, 14, 44, 74)):
        w = a + 4 * sin(t * 1.4 + i)
        b += g(path("M0 0C14 -22 12 -58 0 -82C-12 -58 -14 -22 0 0Z", ("#5f9440", "#4a7d34")[i % 2]) + line([(0, 0), (0, -78)], "#a9c76a", 1.6), f"translate(0 -70) rotate({w:.1f}) scale(.8)")
    return g(b, f"translate({x} {y}) scale({s})")


def birds(t):
    b = ""
    for i in range(6):
        x = (t * 46 + i * 34 - (i % 3) * 21) % 1300 - 90
        y = 122 + (i % 3) * 15 + 8 * sin(t * .8 + i)
        w = 6 * sin(t * 11 + i * 1.3)
        b += path(f"M{x - 11:.1f} {y - w:.1f}Q{x - 4:.1f} {y - 3:.1f} {x:.1f} {y:.1f}Q{x + 4:.1f} {y - 3:.1f} {x + 11:.1f} {y - w:.1f}", "none", INK, 2)
    return b


# ---------- temples ----------
def pagoda(x, base, w, tiers, up, tilt):
    b = ""
    y = 0
    for i in range(3):
        ww = w * (1.24 - i * .1)
        b += rect(-ww / 2, y - 11, ww, 11, "url(#brick)", f'stroke="{INK}" stroke-width="1"') + rect(-ww / 2, y - 12.5, ww, 3, "#cf7a52")
        y -= 11
    b += poly([(-11, 0), (11, 0), (8, y), (-8, y)], "#c98a63") + "".join(line([(-10 + j * .5, -j * 5.5), (10 - j * .5, -j * 5.5)], "#7d3a22", 1.2) for j in range(6))
    for i in range(tiers):
        k = 1 - i * (.62 / tiers)
        ww, hh = w * .66 * k, 40 * (1 - i * .10)
        b += rect(-ww / 2, y - hh, ww, hh, "url(#brick)", f'stroke="{INK}" stroke-width="1"')
        n = 3 if i == 0 else max(1, 3 - i)
        for j in range(n):  # carved windows
            cx = (j - (n - 1) / 2) * ww / (n + .3)
            q = 1.25 if i == 0 and j == 1 else .85 - i * .05
            b += rect(cx - 9 * q, y - 25 * q - 2, 18 * q, (27 if i == 0 and j == 1 else 20) * q, "#4a2412", f'stroke="{GOLD}" stroke-width="1.3"') + "".join(line([(cx - 6 * q + 4 * q * m, y - 23 * q), (cx - 6 * q + 4 * q * m, y - 9 * q)], "#a86a2f", 1) for m in range(4))
        rw, rh = w * 1.06 * k, 33 * (1 - i * .07)
        for sgn in (-1, 1):  # struts
            for m in (.42, .2):
                b += line([(sgn * ww * (.1 + m), y - hh * .52), (sgn * ww * (.1 + m) + sgn * w * .10 * k, y - hh + 3)], GOLD, 2.6)
        yy = y - hh + 5
        tw = ww * .60
        roof = f"M{-rw / 2 - 5:.1f} {yy - 6:.1f}Q{-rw * .43:.1f} {yy + 1:.1f} {-rw * .36:.1f} {yy + 1:.1f}L{rw * .36:.1f} {yy + 1:.1f}Q{rw * .43:.1f} {yy + 1:.1f} {rw / 2 + 5:.1f} {yy - 6:.1f}Q{rw * .3:.1f} {yy - rh * .45:.1f} {tw / 2:.1f} {yy - rh:.1f}L{-tw / 2:.1f} {yy - rh:.1f}Q{-rw * .3:.1f} {yy - rh * .45:.1f} {-rw / 2 - 5:.1f} {yy - 6:.1f}Z"
        b += path(roof, "url(#tile)", INK, 1.2) + path(f"M{-rw / 2 - 5:.1f} {yy - 6:.1f}Q{-rw * .43:.1f} {yy + 1:.1f} {-rw * .36:.1f} {yy + 1:.1f}L{rw * .36:.1f} {yy + 1:.1f}Q{rw * .43:.1f} {yy + 1:.1f} {rw / 2 + 5:.1f} {yy - 6:.1f}", "none", GOLD, 3)
        b += "".join(circ(-rw * .36 + rw * .72 * m / 8, yy + 5, 1.7, GOLD) for m in range(9))
        y = yy - rh + 3
    b += path(f"M-11 {y + 1}Q-9 {y - 10} -4 {y - 12}Q-9 {y - 19} 0 {y - 25}Q9 {y - 19} 4 {y - 12}Q9 {y - 10} 11 {y + 1}Z", "url(#gold)", INK, 1) + line([(0, y - 25), (0, y - 38)], GOLD, 2.6) + circ(0, y - 38, 2.6, GOLD)
    return g(b, f"translate({x} {base + (1 - up) * 330:.1f}) rotate({tilt:.2f})", SHADOW)


FLAGS = ("#2f6fa8", "#fffaf0", "#c7352b", "#3f8a4c", "#efb52f")


def flags(a, b, n, t, grow, sag=34):
    out, p = "", []
    for i in range(n + 1):
        u = i / n * grow
        p.append((a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u + sag * 4 * u * (1 - u)))
    out += line(p, "#6b3b20", 1.2)
    for i in range(n):
        (x0, y0), (x1, y1) = p[i], p[i + 1]
        s = 3 * sin(t * 4 + i * .9)
        out += poly([(x0, y0), (x0 + (x1 - x0) * .86, y0 + (y1 - y0) * .86), (x0 + (x1 - x0) * .86 + s, y1 + 14 * grow), (x0 + s, y0 + 14 * grow)], FLAGS[i % 5], "#6b3b20", .5)
    return out


def swayambhu(x, base, up, tilt, t, look, shut):
    b = ""
    for i in range(3):
        ww = 300 - i * 26
        b += rect(-ww / 2, -12 * (i + 1), ww, 12, ("#efe0c2", "#e2cda6", "#efe0c2")[i], 'stroke="#a88457" stroke-width="1"')
    b += path("M-122 -36C-126 -96 -78 -146 0 -146C78 -146 126 -96 122 -36Z", "url(#dome)", "#a88457", 1.4)
    b += path("M-119 -62Q0 -40 119 -62", "none", "#e0a23a", 5) + path("M-106 -92Q0 -70 106 -92", "none", "#e9bd6c", 3)
    for i in range(9):  # painted lotus petals
        u = -104 + i * 26
        b += path(f"M{u - 11} -36Q{u - 10} -54 {u} -58Q{u + 10} -54 {u + 11} -36Z", "#e7a55b", "#b5672f", 1)
    # the cube with the eyes
    b += rect(-49, -204, 98, 60, "url(#gold)", f'stroke="{INK}" stroke-width="1.4"') + rect(-54, -210, 108, 8, "#c9341f", f'stroke="{INK}" stroke-width="1"') + rect(-52, -148, 104, 6, "#c9341f")
    for sgn in (-1, 1):
        cx = sgn * 23
        lid = 9 * (1 - shut)
        b += path(f"M{cx - 19} -173Q{cx} {-173 - 1.6 * lid:.1f} {cx + 19} -173Q{cx + 4} {-173 + 1.25 * lid:.1f} {cx - 19} -173Z", "#fffaf0", INK, 1.2)
        if shut < .8:
            b += ell(cx + look[0], -174 + look[1], 6.2, 6.2 * (1 - shut), "#2660a4") + ell(cx + look[0], -174 + look[1], 2.8, 2.8 * (1 - shut), "#101828")
        b += path(f"M{cx - 21} -173Q{cx} {-175 - 1.7 * lid:.1f} {cx + 21} -174", "none", INK, 3) + path(f"M{cx - 21} -187Q{cx} -202 {cx + 21} -188", "none", "#1f4d86", 3.4)
    b += path("M-4 -166Q6 -171 5 -163Q4 -157 -2 -159M1 -159Q-3 -153 4 -150", "none", "#c9341f", 2.6) + circ(0, -188, 3.4, "#c9341f")
    b += path("M-52 -210Q0 -240 52 -210Z", "url(#gold)", INK, 1.2)
    for i in range(13):  # thirteen rings, the steps to enlightenment
        w = 34 - i * 2.05
        b += rect(-w, -226 - i * 6, 2 * w, 5.4, "url(#gold)", f'stroke="{INK}" stroke-width=".7"')
    b += path("M-19 -304Q0 -316 19 -304L15 -299H-15Z", "url(#gold)", INK, 1) + "".join(line([(-14 + 7 * i, -300), (-14 + 7 * i, -294)], GOLD, 1.6) for i in range(5))
    b += path("M-5 -311Q0 -330 5 -311Z", "url(#gold)", INK, 1) + circ(0, -329, 3, PALE)
    return g(b, f"translate({x} {base + (1 - up) * 400:.1f}) rotate({tilt:.2f}) scale(.95)", SHADOW)


# ---------- puppets ----------
SKIN, SKIN2 = "#cb8e62", "#9c6240"


def limb(x, y, a1, l1, a2, l2, w, sleeve, hand, shoe=None):
    """two jointed pieces; angles in degrees, 0 hangs down. Returns drawing, end point."""
    r1, r2 = math.radians(a1), math.radians(a2)
    ex, ey = x + l1 * sin(r1), y + l1 * cos(r1)
    hx, hy = ex + l2 * sin(r2), ey + l2 * cos(r2)
    b = ""
    if shoe:
        s = 1 if shoe[1] > 0 else -1
        b += path(f"M{hx - 5 * s:.1f} {hy - 3:.1f}h{10 * s}q{9 * s} 3 {9 * s} 8h{-19 * s}z", shoe[0], INK, 1)
    else:
        b += circ(hx + 5 * sin(r2), hy + 5 * cos(r2), 5.2, hand, INK, 1)
    for p, q, ww in (((ex, ey), (hx, hy), w * .84), ((x, y), (ex, ey), w)):
        b += line([p, q], INK, ww + 2) + line([p, q], sleeve, ww)
    b += circ(ex, ey, 1.7, PALE, INK, .7)
    return b, (hx, hy)


def head(kind, turn, blink):
    d = 2.6 * turn
    b = rect(-5, -14, 10, 14, SKIN2)
    if kind in ("sari", "patasi"):
        b += circ(-10 * (1 if turn >= 0 else -1), -36, 10, "#1b120f")
        b += "".join(circ(-10 * (1 if turn >= 0 else -1) + 6 * cos(i * 1.05), -40 + 6 * sin(i * 1.05), 2.7, ("#f2a22b", "#fff3d6")[i % 2]) for i in range(6))
        b += path("M-18 -24Q-20 -48 0 -48Q20 -48 18 -24Q19 -14 13 -14H-13Q-19 -14 -18 -24Z", "#1b120f")
    b += ell(0, -26, 15.5, 18, SKIN, f'stroke="{INK}" stroke-width="1.2"')
    b += ell(-9 + d, -20, 3.6, 2.4, "#d0603f", 'opacity=".55"') + ell(9 + d, -20, 3.6, 2.4, "#d0603f", 'opacity=".55"')
    for s in (-1, 1):
        X = s * 6 + d
        b += line([(X - 3, -28), (X + 3, -28)], INK, 1.6) if blink else ell(X, -28, 3.3, 2.5, "#fffaf0") + circ(X + .5 * turn, -28, 1.8, INK)
        b += path(f"M{X - 4:.1f} -33.5Q{X:.1f} -36.5 {X + 4:.1f} -33.5", "none", INK, 1.5)
    b += path(f"M{d:.1f} -27L{d + 2:.1f} -22L{d - 1:.1f} -21.5", "none", SKIN2, 1.5)
    if kind in ("sari", "patasi"):
        b += path("M-15.5 -29Q-13 -44 0 -45Q13 -44 15.5 -29Q9 -39 0 -40Q-9 -39 -15.5 -29Z", "#1b120f") + line([(0, -45), (0, -40)], "#d1242c", 2)
        b += path(f"M{d - 4:.1f} -17Q{d:.1f} -13 {d + 4:.1f} -17Q{d:.1f} -15.6 {d - 4:.1f} -17Z", "#b3202a", "#b3202a", 1) + circ(d, -35, 2, "#d1242c") + circ(-15.5, -22, 2.4, GOLD) + circ(15.5, -22, 2.4, GOLD) + circ(d + 3, -21.5, 1.1, PALE)
    else:
        b += path("M-15 -30Q-15 -38 -12 -40L12 -40Q15 -38 15 -30Q13 -36 0 -36Q-13 -36 -15 -30Z", "#1b120f")
        b += path(f"M{d - 6:.1f} -19Q{d:.1f} -23 {d + 6:.1f} -19Q{d:.1f} -20 {d - 6:.1f} -19Z", "#1b120f", "#1b120f", 1) + path(f"M{d - 3:.1f} -15Q{d:.1f} -12.6 {d + 3:.1f} -15", "none", "#7a2c1c", 1.6)
        fill = "url(#dhaka)" if kind == "daura" else "#1d1a1a"
        b += path("M-16.5 -36Q0 -41 16.5 -36L14 -52Q6 -60 -5 -57Q-15 -55 -16.5 -36Z", fill, INK, 1.2) + path("M-15.5 -40Q0 -46 15.6 -40", "none", INK, .8, 'opacity=".5"')
    return b


def puppet(kind, x, y, t, m, phase=0.0, face=1):
    """kind: daura, drum (men), sari, patasi (women). m: dict with the pose"""
    beat = t * 2 * pi / 1.2 + phase
    lean, nod = m["lean"], m["nod"]
    body, ends = "", {}
    man = kind in ("daura", "drum")
    coat = {"daura": "#f3e7cf", "drum": "#d9c7a0", "sari": "#1f6b52", "patasi": "#a8231c"}[kind]
    # legs first
    if man:
        for s in (-1, 1):
            a, k = m["legs"][0 if s < 0 else 1]
            body += limb(s * 8, 66, a, 30, k, 31, 13, coat, SKIN, ("#241510", face))[0]
    else:
        for s in (-1, 1):
            a, k = m["legs"][0 if s < 0 else 1]
            body += limb(s * 8, 88, a * .5, 18, k * .5, 20, 8, SKIN, SKIN, ("#7a1d1d", face))[0]
    back = -face
    arms = {}
    for s in (-1, 1):
        a, k = m["arms"][0 if s < 0 else 1]
        d, end = limb(s * 17, 9, a, 27, k, 27, 11 if man else 9, coat if man or kind == "sari" else "#a8231c", SKIN)
        if not man:
            r = math.radians(k)
            for q in (6, 9):
                d += circ(end[0] - q * sin(r), end[1] - q * cos(r), 5, "none", GOLD if q == 6 else "#d1242c", 1.8)
        arms[s], ends[s] = d, end
    body += arms[back]
    sw = m["skirt"]
    if man:
        body += path(f"M-17 2Q0 -4 17 2L16 40Q{25 + sw:.1f} 66 {28 + sw:.1f} 84Q0 92 {-28 + sw:.1f} 84Q{-25 + sw:.1f} 66 -16 40Z", coat, INK, 1.3)
        for i in (-14, -5, 5, 14):
            body += line([(i * .7, 48), (i * 1.5 + sw, 84)], "#b89d6d", 1.2)
        body += path("M-15 1L6 46M10 1L-3 20", "none", "#b89d6d", 1.4)
        if kind == "daura":  # waistcoat and the crossed ties
            body += path("M-18 2L-7 -1Q-9 24 -3 46L-18 48Z", "#3a3f4d", INK, 1.1) + path("M18 2L7 -1Q12 24 8 46L18 48Z", "#3a3f4d", INK, 1.1) + "".join(circ(-6 + i * .6, 14 + i * 11, 1.4, GOLD) for i in range(3))
        else:
            body += rect(-17, 38, 34, 10, "url(#dhaka)", f'stroke="{INK}" stroke-width="1"')
        body += path(f"M-1 47q-6 {9 + sw * .3:.1f} -9 12M-1 47q4 9 3 14", "none", "#8f2f24", 1.8)
    elif kind == "sari":
        body += path(f"M-15 36Q0 32 15 36Q{26 + sw:.1f} 78 {34 + sw:.1f} 112Q0 122 {-34 + sw:.1f} 112Q{-26 + sw:.1f} 78 -15 36Z", "url(#brocade)", INK, 1.3)
        body += path(f"M{-34 + sw:.1f} 112Q0 122 {34 + sw:.1f} 112L{32 + sw:.1f} 103Q0 113 {-32 + sw:.1f} 103Z", "url(#gold)", INK, .8)
        body += "".join(line([(i * .35, 40), (i + sw, 102)], "#7d1219", 1.3) for i in (-9, -3, 3, 9))
        body += path("M-15 2Q0 -3 15 2L15 36Q0 40 -15 36Z", coat, INK, 1.2)
        fl = m["scarf"]
        body += path(f"M-15 36L-13 22Q4 10 9 0L17 2Q18 14 15 36Z", "url(#brocade)", INK, 1.1) + path("M-13 22Q4 10 9 0", "none", GOLD, 2.6)
        body += path(f"M10 0Q24 8 {24 + fl:.1f} 32Q{28 + fl * 1.5:.1f} 52 {25 + fl * 2:.1f} 70L{38 + fl * 2:.1f} 66Q{38 + fl:.1f} 34 17 1Z", "url(#brocade)", INK, 1.1) + path(f"M{25 + fl * 2:.1f} 70L{38 + fl * 2:.1f} 66L{38 + fl * 2:.1f} 59L{25.5 + fl * 2:.1f} 63Z", "url(#gold)", INK, .8)
    else:  # haku patasi: black sari, red border, white waist cloth
        body += path(f"M-15 36Q0 32 15 36Q{25 + sw:.1f} 70 {31 + sw:.1f} 98Q0 107 {-31 + sw:.1f} 98Q{-25 + sw:.1f} 70 -15 36Z", "#201c22", INK, 1.3)
        body += path(f"M{-31 + sw:.1f} 98Q0 107 {31 + sw:.1f} 98L{29 + sw:.1f} 88Q0 97 {-29 + sw:.1f} 88Z", "#c7242c", INK, .8)
        body += "".join(line([(i * .35, 48), (i + sw, 87)], "#4a4450", 1.3) for i in (-12, -4, 4, 12))
        body += path("M-15 2Q0 -3 15 2L15 36Q0 40 -15 36Z", "#a8231c", INK, 1.2) + path("M-15 2L12 36L15 34L-6 0Z", "#e8d8bc", INK, .8)
        body += path("M-17 33Q0 28 17 33L17 47Q0 51 -17 47Z", "#fbf3e0", INK, 1.1) + line([(-16, 40), (16, 40)], "#d8c7a4", 1)
    if not man:  # beads
        body += path("M-9 1Q0 22 9 1", "none", "#2e8b57", 3) + path("M-7 1Q0 14 7 1", "none", GOLD, 2) + rect(-3, 13, 6, 6, GOLD, f'stroke="{INK}" stroke-width=".7"')
    if kind == "drum":  # madal
        body += line([(-16, 4), (13, 36)], "#7a3b1c", 2.4)
        body += path("M-24 40Q0 32 26 40L26 60Q0 68 -24 60Z", "#8c4a23", INK, 1.3) + "".join(line([(-22 + i * 9, 39 - (2 if 0 < i < 5 else 0)), (-17 + i * 9, 62)], "#e6cf9d", 1.2) for i in range(6)) + ell(-24, 50, 4.5, 10.5, "#f3e3c1", f'stroke="{INK}" stroke-width="1.2"') + ell(26, 50, 4.5, 10.5, "#f3e3c1", f'stroke="{INK}" stroke-width="1.2"') + ell(26, 50, 2, 5, INK) + ell(-24, 50, 2, 5, INK)
    body += arms[-back]
    body += g(head(kind, m["turn"], m["blink"]), f"translate(0 1) rotate({nod:.1f})")
    # strings go to a wooden cross that tips with the dance
    r = math.radians(lean)
    world = lambda p: (x + SIZE * (p[0] * cos(r) - p[1] * sin(r)), y + SIZE * (p[0] * sin(r) + p[1] * cos(r)))
    tip = m["tip"]
    bar = lambda u: (x + u * cos(math.radians(tip)), 64 + u * sin(math.radians(tip)))
    s = "".join(line([bar(u), world(p)], "#4a2a18", 1, 'opacity=".8"') for u, p in ((-40, ends[-1]), (40, ends[1]), (-9, (-12, -40)), (9, (12, -40))))
    s += line([bar(-46), bar(46)], "#5a2f17", 6) + line([bar(-46), bar(46)], "#a8672f", 3)
    return s + g(body, f"translate({x:.1f} {y:.1f}) rotate({lean:.2f}) scale({SIZE})", SHADOW)


def pose(kind, t, phase, k, bow):
    """how much of the dance (k) and of the closing bow (bow) goes into each joint"""
    b = t * 2 * pi / 1.2 + phase
    sgn = 1 if sin(b / 4) > 0 else -1
    up = .5 + .5 * sin(b / 4)
    mix = lambda a, c: a * (1 - bow) + c * bow
    if kind == "drum":
        arms = ((-22 - 14 * max(0, sin(2 * b)) * k, 24 + 16 * max(0, sin(2 * b)) * k), (24 + 14 * max(0, sin(2 * b + pi)) * k, -20 - 16 * max(0, sin(2 * b + pi)) * k))
    elif kind == "daura":
        arms = ((-(28 + 92 * up * k) + 9 * sin(b), -(12 + 150 * up * k) + 16 * sin(b + .8)), ((28 + 92 * (1 - up) * k) + 9 * sin(b), (12 + 150 * (1 - up) * k) + 16 * sin(b + .8)))
    else:  # the women's hands turn in circles
        c = b / 2
        arms = ((-(40 + 38 * k + 26 * k * sin(c)), -(60 + 78 * k + 44 * k * cos(c))), (40 + 38 * k + 26 * k * sin(c + 1.3), 60 + 78 * k + 44 * k * cos(c + 1.3)))
    if kind != "drum":  # hands together: namaste
        arms = tuple((mix(a, s * 22), mix(q, -s * 128)) for (a, q), s in zip(arms, (-1, 1)))
    step = lambda s: (s * 4 + 24 * k * max(0, s * sin(b / 2)) * s, s * 2 - 30 * k * max(0, s * sin(b / 2)) * s)
    return dict(arms=arms, legs=(step(-1), step(1)), lean=mix(4.5 * k * sin(b / 2), 0), nod=mix(6 * k * sin(b / 2 + .7), 17), turn=mix(sin(b / 4), 0), skirt=6 * k * sin(b / 2 - .9), scarf=5 * sin(b / 2 - 1.6) * (.4 + k), blink=(t * 1.0 + phase) % 2.7 < .12 or bow > .8, tip=9 * k * sin(b / 2 + .4)), -9 * k * abs(sin(b / 2))


CAST = (("drum", 184, 0.0, 5.0, 1), ("sari", 318, 1.1, 4.5, 1), ("daura", 782, 2.0, 4.7, -1), ("patasi", 916, .5, 5.2, -1))
SIZE = 1.14


def puppets(t):
    b = ""
    for kind, x, ph, start, face in CAST:
        come = spring((t - start) / 1.25)
        if t < start:
            continue
        k = ease((t - start - .9) / .9) * (1 - ease((t - 16.6) / .7))
        bow = ease((t - 16.9) / .6)
        m, hop = pose(kind, t, ph, k, bow)
        swing = math.exp(-1.6 * (t - start)) * 16 * sin((t - start) * 7)
        m["lean"] += swing * .8
        long = {"drum": 134, "daura": 134, "sari": 131, "patasi": 131}[kind]
        away = 15 * sin(t * pi / 2.4) * k * (1 - .7 * ease((t - 8.4) / .8) * (1 - ease((t - 15.8) / .8)))
        b += ell(x + away, FLOOR + 6, 34 * clamp(come), 5, "#1d0a06", 'opacity=".35"')
        b += puppet(kind, x + away + swing, FLOOR - (long - 7) * SIZE + hop - abs(1 - come) * 480, t, m, ph, face)
    return b


# ---------- the scroll that is read ----------
PARTS = (("title", 262, 24, 158, RED), ("text", 292, 44, 158, SKYBLUE), ("table", 342, 48, 158, "#8a5a12"), ("seal", 396, 34, 158, LEAF))


def scroll(t):
    a = ease((t - 8.6) / 1.1) * (1 - ease((t - 15.4) / .9))
    if a <= .01:
        return ""
    top, long, cx, w = 244, 196 * a, 550, 190
    sway = 1.2 * sin(t * 1.7)
    b = "".join(line([(cx + s * 90, 64), (cx + s * 90, top)], "#4a2a18", 1, 'opacity=".8"') for s in (-1, 1))
    page = rect(cx - w / 2, top, w, long, "#f7e7c1", 'stroke="#a87d42" stroke-width="1.4"') + rect(cx - w / 2 + 5, top, w - 10, long, "none", 'stroke="#c8372d" stroke-width="1"')
    r = random.Random(4)
    page += "".join(line([(X := cx + r.uniform(-88, 80), Y := top + r.uniform(4, 190)), (X + r.uniform(4, 14), Y + r.uniform(-4, 4))], "#cfae72", .8) for _ in range(38))
    page += text(cx, 281, "हिमालको मौसम", 19, INK)
    page += "".join(text(cx - 74, 306 + i * 14, s, 11.5, INK, "start", 500) for i, s in enumerate(("हिमाल, पहाड र तराई।", "नदी, ताल र जंगल।", "हिउँ, घाम र वर्षा।")))
    for i in range(4):
        page += line([(cx - 74, 344 + i * 15), (cx + 74, 344 + i * 15)], INK, 1)
    for i in range(4):
        page += line([(cx - 74 + i * 49.3, 344), (cx - 74 + i * 49.3, 389)], INK, 1)
    page += "".join(text(cx - 49.4 + (i % 3) * 49.3, 355.5 + i // 3 * 15, s, 10.5, INK, weight=600) for i, s in enumerate(("वर्ष", "हिउँ", "वर्षा", "२०८१", "१२", "४५", "२०८२", "१८", "३९")))
    page += circ(cx + 50, 413, 14, "none", "#c0281f", 2.4) + circ(cx + 50, 413, 9, "none", "#c0281f", 1.2) + text(cx + 50, 417.5, "श्री", 11, "#c0281f") + path(f"M{cx - 68} 418q8 -16 14 -4t14 -3t16 1q8 -8 18 0", "none", SKYBLUE, 1.8)
    beam = 250 + 184 * clamp((t - 10.2) / 2.6)
    labels = ""
    for i, (name, y, h, ww, col) in enumerate(PARTS):
        hit = 10.2 + 2.6 * (y + h * .7 - 250) / 184
        on = ease((t - hit) / .3)
        if on > 0:
            page += rect(cx - ww / 2, y, ww, h, col, f'fill-opacity="{.13 * on:.2f}" stroke="{col}" stroke-width="2.2" stroke-opacity="{on:.2f}" rx="3"')
            s = 1 if i % 2 == 0 else -1
            pop = spring((t - hit - .1) / .8) * (1 - ease((t - 15.1) / .4))
            if pop > 0.02:
                X, Y = cx + s * (w / 2 + 14 + 32 * pop), y + h / 2 + 2 * sin(t * 2.4 + i)
                labels += line([(cx + s * ww / 2, y + h / 2), (X, Y)], col, 2) + g(path("M-35 -13H35L41 0L35 13H-35L-41 0Z", CREAM, col, 2) + text(0, 5, name, 14.5, col), f"translate({X + s * 20 * pop:.1f} {Y:.1f}) scale({pop:.2f})", SHADOW)
    if 10.0 < t < 13.1:
        k = min(ease((t - 10.0) / .3), 1 - ease((t - 12.8) / .3))
        page += rect(cx - w / 2, beam - 9, w, 11, "#ffe28a", f'opacity="{.55 * k:.2f}"') + rect(cx - w / 2 - 4, beam, w + 8, 2.4, "#d9480f", f'opacity="{k:.2f}"')
    roll = lambda y: rect(cx - w / 2 - 7, y - 6, w + 14, 12, "url(#gold)", f'rx="6" stroke="{INK}" stroke-width="1"') + circ(cx - w / 2 - 9, y, 7.5, "#8f2f24", INK, 1) + circ(cx + w / 2 + 9, y, 7.5, "#8f2f24", INK, 1)
    b += labels + g(f'<g clip-path="url(#open)">{page}</g>' + roll(top) + roll(top + long), "", SHADOW)
    return f'<clipPath id="open"><rect x="{cx - w / 2 - 6}" y="{top}" width="{w + 12}" height="{long:.1f}"/></clipPath>' + g(b, f"translate(0 12) rotate({sway:.2f} 550 64)")


def gaze(t):
    k = min(ease((t - 10.0) / .3), 1 - ease((t - 12.8) / .3))
    if k <= 0:
        return ""
    y = 262 + 184 * clamp((t - 10.2) / 2.6)
    return "".join(poly([(550 + s * 22 - 3, 222), (550 + s * 22 + 3, 222), (550 + (92 if s > 0 else 4), y), (550 - (92 if s < 0 else 4), y)], "url(#gaze)", extra=f'opacity="{.8 * k:.2f}"') for s in (-1, 1))


# ---------- the stage ----------
def marigolds(x0, x1, y, sag, t, n):
    b = ""
    for i in range(n + 1):
        u = i / n
        X, Y = x0 + (x1 - x0) * u + 1.5 * sin(t * 1.3 + u * 5), y + sag * 4 * u * (1 - u)
        b += circ(X, Y, 6.2, ("#e8781c", "#f5ae2b")[i % 2], "#9c4310", .8) + circ(X, Y, 2.8, ("#f5ae2b", "#e8781c")[i % 2])
    return b


def stage():
    b = rect(0, FLOOR + 14, W, H, "url(#plank)") + rect(0, FLOOR + 14, W, 4, GOLD)
    for i in range(23):  # lotus border
        X = 25 + i * 50
        b += path(f"M{X - 24} {FLOOR + 34}Q{X - 22} {FLOOR + 21} {X} {FLOOR + 20}Q{X + 22} {FLOOR + 21} {X + 24} {FLOOR + 34}Z", "#a8231c", GOLD, 1.3) + circ(X, FLOOR + 29, 2.6, PALE)
    b += rect(250, 497, 600, 38, "#2b130b", f'rx="6" stroke="{GOLD}" stroke-width="2"') + text(550, 522, "Siddhant Bhattarai  ·  computer vision  ·  OCR  ·  Nepali AI", 18, PALE, extra='xml:space="preserve"')
    for s in (0, 1):  # carved posts
        c = rect(0, 0, 58, H, "url(#wood)") + rect(5, 0, 3, H, GOLD) + rect(50, 0, 3, H, GOLD)
        for i in range(8):
            y = 82 + i * 62
            c += path(f"M29 {y - 27}L47 {y}L29 {y + 27}L11 {y}Z", "#4a2412", "#c98a35", 1.6) + "".join(ell(29 + 9 * cos(q * pi / 4), y + 9 * sin(q * pi / 4), 4.5, 4.5, "#a8231c", f'stroke="{GOLD}" stroke-width=".8"') for q in range(8)) + circ(29, y, 5, GOLD) + circ(12, y + 31, 2.6, GOLD) + circ(46, y + 31, 2.6, GOLD)
        b += g(c, "" if not s else f"translate({W} 0) scale(-1 1)", SHADOW)
    # carved arch
    b += g(path(f"M0 0H{W}V50Q{W - 60} 52 {W - 90} 78Q{W - 130} 44 830 44Q700 44 640 58Q590 66 550 66Q510 66 460 58Q400 44 270 44Q130 44 90 78Q60 52 0 50Z", "url(#plank)", GOLD, 2.4)
           + rect(0, 5, W, 3, GOLD) + "".join(path(f"M{X - 15} 32Q{X - 15} 14 {X} 13Q{X + 15} 14 {X + 15} 32Q{X + 8} 24 {X} 24Q{X - 8} 24 {X - 15} 32Z", "#a8231c", GOLD, 1.2) for X in range(30, 1100, 40) if abs(X - 550) > 60)
           + "".join(circ(X, 18, 2, PALE) for X in range(50, 1100, 40) if abs(X - 550) > 60)
           + circ(550, 30, 25, "#a8231c", GOLD, 2.4) + "".join(path("M0 0Q6 -10 0 -20Q-6 -10 0 0Z", PALE, "#8f5a12", .8, f'transform="translate(550 30) rotate({q * 45})"') for q in range(8)) + circ(550, 30, 5, "#c8372d", GOLD, 1.4), "", SHADOW)
    return b


STAGE = stage()


def lamps(t):
    b = ""
    for i, x in enumerate((92, 160, 214, 886, 940, 1008)):
        fl = 1 + .13 * sin(t * 13 + i * 2.1) + .08 * sin(t * 21 + i)
        b += circ(x, 500, 27 * fl, "url(#glow)") + path(f"M{x - 13} 508Q{x} 524 {x + 13} 508Z", "#b5672f", INK, 1.2) + path(f"M{x} {508 - 20 * fl:.1f}Q{x + 7 + sin(t * 9 + i):.1f} 502 {x} 508Q{x - 7} 502 {x} {508 - 20 * fl:.1f}Z", "#ffc93c", "#e8781c", 1.2)
    return b


def curtains(t):
    o = ease(t / 1.7) if t < 10 else 1 - ease((t - 18.0) / 1.5)
    w = 500 * (1 - o) + 62 * o
    b = ""
    for s in (0, 1):
        n, c = 11, path(f"M0 30H{w:.1f}V455H0Z", "#8f1820")
        for i in range(n):
            x0, x1 = w * i / n, w * (i + 1) / n
            wob = 5 * sin(t * 2.2 + i * .8) * (1 - .5 * o)
            c += path(f"M{x0:.1f} 30H{x1 + .6:.1f}L{x1 + wob + .6:.1f} 462Q{(x0 + x1) / 2 + wob:.1f} 472 {x0 + wob:.1f} 462Z", ("#8f1820", "#b3202a", "#c92f35", "#a81c25")[i % 4])
            c += path(f"M{x0 + wob * .93:.1f} 436H{x1 + wob * .93 + .6:.1f}L{x1 + wob + .6:.1f} 462Q{(x0 + x1) / 2 + wob:.1f} 472 {x0 + wob:.1f} 462Z", "url(#dhaka)") + line([(x0 + wob * .92, 434), (x1 + wob * .92, 434)], GOLD, 3)
        b += g(c, "translate(52 0)" if not s else f"translate({W - 52} 0) scale(-1 1)", SHADOW)
    return b


def petals(t):
    """marigold and rhododendron petals drifting down"""
    r, b = random.Random(12), ""
    for i in range(26):
        x0, sp, ph, col = r.uniform(70, 1030), r.choice((1, 2)), r.random(), r.choice(("#d3263a", "#f08a24", "#f5ae2b"))
        u = (t / SECONDS * sp * 2 + ph) % 1
        x, y = x0 + 26 * sin(u * 12 + i), 60 + 410 * u
        b += g(path("M0 0Q5 -5 10 0Q5 4 0 0Z", col), f"translate({x:.1f} {y:.1f}) rotate({u * 900 + i * 40:.0f})", 'opacity=".9"')
    return b


def frame(t):
    t = t % SECONDS
    rise = lambda s, d=1.7: spring((t - s) / d)
    rock = lambda s, a: a * math.exp(-1.5 * max(0, t - s)) * sin((t - s) * 6) if t > s else 0
    reading = min(ease((t - 9.6) / .5), 1 - ease((t - 13.2) / .6))
    look = (6 * sin(t * 1.3) * (1 - reading) + 3 * sin(t * 7) * reading, 3.4 * reading)
    shut = max((max(0, 1 - abs(t - c) / .13) for c in (5.2, 8.4, 13.6, 15.4)), default=0)
    sun = 170 - 74 * ease((t - .6) / 3)
    out = [DEFS, rect(0, 0, W, H, "url(#sky)")]
    rays = "".join(path("M0 -46L5 -62L0 -76L-5 -62Z", "#d9542b", "none", 1, f'transform="rotate({i * 22.5 + t * 9:.1f})"') for i in range(16))
    out.append(g(rays + circ(0, 0, 42, "#d9542b", GOLD, 4) + circ(0, 0, 31, "none", "#f6c25b", 1.6), f"translate(700 {sun:.1f})"))
    drift = 14 * sin(t * 2 * pi / SECONDS)
    out += [cloud(150 + drift, 118, .9), cloud(420 - drift, 104, .75), cloud(985 + drift, 122, .85)]
    out += [g(PEAKS, f"translate(0 {150 * (1 - ease((t - .5) / 2.0)):.1f})"), birds(t)]
    out += [cloud(300 - 2 * drift, 262, .8, "#fff9ec"), cloud(820 + 2 * drift, 256, .9, "#fff9ec"), HILLS[0]]
    out += [pine(x, y, s, t) for x, y, s in ((92, 372, .62), (132, 362, .72), (392, 376, .6), (704, 372, .62), (748, 380, .55), (1002, 362, .74), (1034, 372, .6))]
    out.append(swayambhu(550, 386, rise(1.6, 2.0), rock(1.6, 3), t, look, shut))
    fl = ease((t - 3.4) / 1.5)
    if fl > 0:
        sy = 386 - 326 * .95
        out += [flags((550, sy + 6), (236, 214), 17, t, fl), flags((550, sy + 6), (864, 214), 17, t, fl)]
    out.append(HILLS[1])
    out += [pagoda(226, 446, 118, 3, rise(2.3), rock(2.3, -4)), pagoda(874, 446, 122, 3, rise(2.7), rock(2.7, 4))]
    out += [rhododendron(360, 450, .82, t, 3), rhododendron(742, 450, .78, t, 7), rhododendron(88, 452, .95, t, 11), banana(1012, 452, .95, t)]
    out.append(rect(0, FLOOR - 6, W, 24, "#9c5a2d") + "".join(line([(x, FLOOR - 6), (x + (x - 550) * .05, FLOOR + 16)], "#6b3718", 1.4) for x in range(-10, 1120, 46)) + rect(0, FLOOR - 7, W, 2.4, "#d08a4c"))
    out += [petals(t), gaze(t), puppets(t), scroll(t), rect(0, 0, W, H, "url(#spot)"), curtains(t), STAGE, marigolds(58, 304, 66, 17, t, 24), marigolds(304, 550, 66, 17, t + 1, 24), marigolds(550, 796, 66, 17, t + 2, 24), marigolds(796, 1042, 66, 17, t + 3, 24), lamps(t)]
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">' + "".join(out) + "</svg>"


def render(t, out):
    subprocess.run(["rsvg-convert", "-o", str(out)], input=frame(t).encode(), check=True)


if __name__ == "__main__":
    out, rest = Path(sys.argv[1]), sys.argv[2:]
    out.mkdir(exist_ok=True)
    jobs = [(float(v), out / f"t{v}.png") for v in rest[1:]] if rest[0] == "t" else [(i / FPS, out / f"{i:04d}.png") for i in range(int(rest[0]), int(rest[1]))]
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(lambda j: render(*j), jobs))
