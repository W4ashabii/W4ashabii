"""Draws the cat room banner, one SVG picture per frame.

python scripts/room.py OUT_DIR first last        renders frames (needs rsvg-convert)
python scripts/room.py OUT_DIR t 1.5 6 10        renders those seconds, for a look
"""
import math
import random
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from cats import (COATS, E, G, P, belly, cat_defs, curl, head, loaf, sit, sitback, sprawl, stretch, upright, walk)

W, H, FPS, SECONDS = 1100, 550, 20, 18
sin, cos, pi = math.sin, math.cos, math.pi
FLOOR = 452
SERIF = "Noto Serif,Georgia,serif"


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def ramp(t, a, b):
    return ease((t - a) / (b - a))


def R(x, y, w, h, fill, extra=""):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}" {extra}/>'


def txt(x, y, s, size, fill, anchor="middle", extra=""):
    return f'<text x="{x}" y="{y}" font-family="{SERIF}" font-size="{size}" font-weight="700" fill="{fill}" text-anchor="{anchor}" xml:space="preserve" {extra}>{s}</text>'


DEFS = f"""<defs>{cat_defs()}
<linearGradient id="wall" x2="0" y2="1"><stop stop-color="#40263a"/><stop offset="1" stop-color="#6d3f3c"/></linearGradient>
<linearGradient id="floor" x2="0" y2="1"><stop stop-color="#8a5233"/><stop offset="1" stop-color="#4c2a20"/></linearGradient>
<linearGradient id="night" x2="0" y2="1"><stop stop-color="#0f1638"/><stop offset=".6" stop-color="#2c3b78"/><stop offset="1" stop-color="#6c70ad"/></linearGradient>
<linearGradient id="shelf" x2="0" y2="1"><stop stop-color="#b87444"/><stop offset="1" stop-color="#744025"/></linearGradient>
<linearGradient id="drape" x2="1"><stop stop-color="#8f3b3f"/><stop offset=".3" stop-color="#b8534c"/><stop offset=".55" stop-color="#8c383d"/><stop offset=".8" stop-color="#b04c48"/><stop offset="1" stop-color="#7a2f37"/></linearGradient>
<radialGradient id="warm"><stop stop-color="#ffe2a0" stop-opacity=".85"/><stop offset=".25" stop-color="#ffbf66" stop-opacity=".42"/><stop offset="1" stop-color="#ff9a3d" stop-opacity="0"/></radialGradient>
<radialGradient id="cool"><stop stop-color="#cfe0ff" stop-opacity=".55"/><stop offset="1" stop-color="#7f9cff" stop-opacity="0"/></radialGradient>
<radialGradient id="laser"><stop stop-color="#fff"/><stop offset=".18" stop-color="#ff4a4a"/><stop offset=".35" stop-color="#ff2030" stop-opacity=".55"/><stop offset="1" stop-color="#ff2030" stop-opacity="0"/></radialGradient>
<radialGradient id="edge" cx=".5" cy=".45" r=".75"><stop offset=".5" stop-color="#1a0c18" stop-opacity="0"/><stop offset="1" stop-color="#140812" stop-opacity=".7"/></radialGradient>
<radialGradient id="shade" cx=".5" cy="1" r="1"><stop stop-color="#ffe6b0"/><stop offset=".6" stop-color="#f6b45c"/><stop offset="1" stop-color="#cf7a35"/></radialGradient>
<clipPath id="pane"><path d="M392 300V150Q392 60 550 60Q708 60 708 150V300Z"/></clipPath>
<filter id="soft" x="-20%" y="-20%" width="140%" height="150%"><feDropShadow dx="0" dy="4" stdDeviation="4" flood-color="#1a0a12" flood-opacity=".45"/></filter></defs>"""


# ---------- the room ----------
def books(x, y, seed, n):
    r, b = random.Random(seed), ""
    for _ in range(n):
        w, h, c = r.randrange(9, 17), r.randrange(34, 54), r.choice(("#c65a45", "#3f6f7d", "#e0a84a", "#6a4a7c", "#7c9a5e", "#d98a6a", "#34506e", "#efe0c0"))
        b += R(x, y - h, w, h, c, 'rx="1.5"') + R(x + 1.5, y - h + 6, w - 3, 2.2, "#fff", 'opacity=".45"') + R(x + 1.5, y - 10, w - 3, 2.2, "#fff", 'opacity=".3"') + R(x + w - 2.5, y - h, 2.5, h, "#000", 'opacity=".18"')
        x += w + .8
    return b


def plant(x, y, s, t, kind=0):
    b = ""
    if kind == 0:
        for i, a in enumerate((-62, -38, -14, 12, 36, 60)):
            b += G(P("M0 0C12 -16 11 -42 0 -60C-11 -42 -12 -16 0 0Z", ("#5d9468", "#457a55")[i % 2]) + P("M0 -2V-52", "none", "#a8cf9a", 1.2, 'opacity=".6"'), f"translate(0 -22) rotate({a + 2 * sin(t * 1.0 + i):.1f}) scale({.82 + .18 * (i % 2)})")
    else:
        for i in range(5):
            X = -20 + i * 10
            L = 46 + 16 * ((i * 7) % 4)
            b += P(f"M{X * .5} -20C{X} -30 {X * 1.5:.1f} -8 {X * 1.5 + 2 * sin(t + i):.1f} {L - 24}", "none", "#4d8259", 2.4) + "".join(E(X * 1.5 + (4 if q % 2 else -4), -10 + q * (L - 16) / 5, 5, 3.6, ("#6aa676", "#53905f")[q % 2]) for q in range(5))
    b += P("M-17 -24H17L13 0H-13Z", "#d57f55") + R(-19, -28, 38, 7, "#e59468", 'rx="2"') + P("M8 -20L5 -2", "none", "#a95a38", 5, 'opacity=".35"')
    return G(b, f"translate({x} {y}) scale({s})")


def candle(x, y, t, k, i):
    f = 1 + .14 * sin(t * 13 + i * 2) + .08 * sin(t * 23 + i)
    b = R(x - 7, y - 26, 14, 26, "#fbeed6", 'rx="2"') + R(x + 2, y - 26, 5, 26, "#d9b88e", 'opacity=".5"')
    if k > .02:
        b += E(x, y - 36, 50 * f, 50 * f, "url(#warm)", f'opacity="{k:.2f}"') + P(f"M{x} {y - 27}Q{x - 6} {y - 32} {x + 1.2 * sin(t * 9 + i):.1f} {y - 27 - 17 * f:.1f}Q{x + 6} {y - 32} {x} {y - 27}Z", "#ffd45e", "#ff9a2e", 1, f'opacity="{k:.2f}"')
    return b


def window(t):
    r = random.Random(3)
    b = R(380, 50, 340, 260, "url(#night)")
    for _ in range(46):
        x, y, p = r.uniform(392, 708), r.uniform(62, 210), r.random() * 6
        b += E(x, y, 1.1, 1.1, "#fff", f'opacity="{.45 + .45 * sin(2 * pi * round(1 + p) * t / SECONDS * 2 + p):.2f}"')
    b += E(636, 116, 62, 62, "url(#cool)") + E(636, 116, 25, 25, "#fff6d8") + E(628, 110, 5, 5, "#e6d9b4") + E(642, 124, 3.6, 3.6, "#e6d9b4") + E(641, 107, 2.4, 2.4, "#e6d9b4")
    b += P("M380 262L418 205L440 228L478 168L508 214L530 190L566 236L604 186L640 232L668 206L720 262V310H380Z", "#4d5a99") + P("M478 168L492 190L483 196L476 189L466 196L464 190ZM418 205L426 214L418 219L411 216ZM604 186L615 200L606 206L598 200L592 204ZM530 190L539 200L530 205L522 201Z", "#eaf0ff")
    x = 384
    while x < 716:  # rooftops with lit windows
        w, h = r.randrange(26, 44), r.randrange(26, 54)
        b += P(f"M{x} 312V{300 - h}L{x + w / 2} {288 - h}L{x + w} {300 - h}V312Z", "#1c2148") + P(f"M{x - 2} {301 - h}L{x + w / 2} {287 - h}L{x + w + 2} {301 - h}", "none", "#dfe6ff", 3)
        for q in range(2):
            if r.random() < .75:
                b += R(x + 6 + q * (w / 2 - 1), 308 - h, 7, 9, "#ffd27a")
        x += w
    for i in range(48):  # snow: whole numbers of falls, so the loop has no seam
        n, x0, p, z = r.choice((2, 3)), r.uniform(385, 715), r.random(), r.uniform(1, 2.6)
        u = (n * t / SECONDS + p) % 1
        b += E(x0 + 9 * sin(2 * pi * (u * 2 + p)), 45 + 262 * u, z, z, "#fff", 'opacity=".85"')
    f = P("M392 300V150Q392 60 550 60Q708 60 708 150V300Z", "none", "#8f5532", 13) + P("M392 300V150Q392 60 550 60Q708 60 708 150V300Z", "none", "#c98a55", 4) + P("M550 62V300M394 190H706", "none", "#8f5532", 7) + P("M548.5 62V300M394 188.5H706", "none", "#c98a55", 2)
    sill = R(366, 298, 368, 14, "url(#shelf)", 'rx="3"') + R(376, 312, 348, 6, "#4f2a1d")
    dr = P("M352 44H424Q414 150 388 196Q400 262 396 318H346Q352 180 352 44Z", "url(#drape)") + P("M748 44H676Q686 150 712 196Q700 262 704 318H754Q748 180 748 44Z", "url(#drape)") + R(336, 38, 428, 8, "#c98a55", 'rx="4"') + E(336, 42, 8, 8, "#e0a468") + E(764, 42, 8, 8, "#e0a468") + P("M352 194Q376 206 392 194M748 194Q724 206 708 194", "none", "#f0c074", 5)
    return f'<g clip-path="url(#pane)">{b}</g>' + f + dr + sill


def plank(x, y, w):
    return R(x, y, w, 11, "url(#shelf)", 'rx="2.5" filter="url(#soft)"') + "".join(P(f"M{q} {y + 11}V{y + 27}Q{q} {y + 11} {q + s * 18} {y + 11}Z", "#5f321f") for q, s in ((x + 16, 1), (x + w - 16, -1)))


def screen(t):
    """the black cat is teaching a computer to read"""
    b = R(94, 322, 176, 112, "#241a26", 'rx="7" filter="url(#soft)"') + R(101, 329, 162, 98, "#fdf4e0", 'rx="3"') + P("M170 434H194L200 450H164Z", "#241a26")
    b += R(112, 337, 96, 9, "#4a3340") + "".join(R(112, 353 + i * 8, w, 4, "#a98f86") for i, w in enumerate((70, 62, 68))) + R(212, 353, 40, 26, "#f0b98a") + P("M214 377L225 362L233 371L239 365L250 377Z", "#8a5a55")
    for i in range(3):
        b += "".join(R(112 + q * 47, 386 + i * 11, 45, 9, "#eadcc0" if i else "#d9b98e") for q in range(3))
    u = (t % 6) / 6
    y = 331 + 94 * min(1, u * 1.6)
    for i, (x, yy, w, h, c) in enumerate(((109, 334, 102, 15, "#e0523f"), (109, 350, 76, 25, "#3f7fb0"), (209, 350, 46, 32, "#4f9a5b"), (109, 383, 146, 37, "#d08a1e"))):
        on = ease((y - yy - h * .6) / 8) * (1 - ease((u - .93) / .06))
        b += R(x, yy, w, h, c, f'fill-opacity="{.16 * on:.2f}" stroke="{c}" stroke-width="2.4" stroke-opacity="{on:.2f}" rx="2"')
    if u < .62:
        b += R(101, y, 162, 2.4, "#ff6a3d")
    return b


def lights(t, k):
    """fairy lights"""
    b, cols = "", ("#ffd27a", "#ffb35c", "#ffe6b0", "#ff9d5c")
    for x0, x1 in ((0, 275), (275, 550), (550, 825), (825, 1100)):
        p = [(x0 + (x1 - x0) * u / 9, 8 + 34 * 4 * (u / 9) * (1 - u / 9)) for u in range(10)]
        b += P("M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in p), "none", "#2a1720", 1.8)
        for i, (x, y) in enumerate(p[1:-1]):
            q = .72 + .28 * sin(2 * pi * (3 + i % 3) * t / SECONDS * 2 + x)
            if k > .02:
                b += E(x, y + 6, 24, 24, "url(#warm)", f'opacity="{.85 * q * k:.2f}"')
            b += E(x, y + 6, 3.7, 4.9, cols[i % 4] if k > .3 else "#6a5048")
    return b


# ---------- what happens ----------
T_OFF, T_ON = 14.6, 17.6  # dark in between; everything is put back meanwhile


def dot(t):
    """where the laser dot is, and how bright"""
    k = ramp(t, 1.8, 2.0) * (1 - ramp(t, 12.0, 12.2))
    path = ((1.8, 330, 250), (2.8, 470, 340), (3.8, 760, 120), (4.8, 1000, 250), (5.8, 760, 350), (6.6, 330, 130), (7.6, 330, 360), (8.6, 690, 420), (9.3, 704, 400), (9.9, 692, 408), (10.35, 704, 400), (10.7, 560, 250), (11.4, 860, 330), (12.2, 1030, 140))
    for (a, x0, y0), (b, x1, y1) in zip(path, path[1:]):
        if t <= b:
            u = ease((t - a) / (b - a))
            return x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, k
    return path[-1][1], path[-1][2], k


EYES = []


def place(body, x, y, s, flip, name, hx, hy, look_at, t, seed, idle=(0, 0), size=1.0, dozing=False, **kw):
    """puts a cat in the room and turns its head to the dot. hx, hy: where its head is"""
    X, Y = x + (-hx if flip else hx) * s, y + hy * s
    dx, dy, k = look_at
    n = math.hypot(dx - X, dy - Y) + 60
    look = [(dx - X) / n * 1.25 * k + idle[0] * (1 - k), (dy - Y) / n * 1.25 * k + idle[1] * (1 - k)]
    if flip:
        look[0] = -look[0]
    p = (t + seed * 1.37) % (SECONDS / 5)
    bl = max(0, 1 - abs(p - .5) / .11)
    if not dozing:
        EYES.append((X, Y, s * size, name, look[0] * (-1 if flip else 1), look[1], seed))
    kw.setdefault("look", look), kw.setdefault("blink", bl), kw.setdefault("wide", .35 + .6 * k)
    return G(body(**kw), f"translate({x:.1f} {y:.1f}) scale({-s if flip else s} {s})")


def frame(t):
    t = t % SECONDS
    EYES.clear()
    w = lambda n, p=0.0: sin(2 * pi * n * t / SECONDS + p)  # n whole swings per loop
    on = 1 - ramp(t, T_OFF, T_OFF + .06) if t < 16 else ramp(t, T_ON, T_ON + .25)
    d = dot(t)
    tt = 0 if t > 16.2 else t  # story time: back to the start while it is dark
    o = [DEFS, R(0, 0, W, H, "url(#wall)")]
    o += ["".join(R(x, 0, 2, FLOOR, "#2f1a28", 'opacity=".35"') for x in range(22, 1100, 44)), R(0, 394, W, 5, "#8a5540", 'opacity=".55"')]
    o += [E(1010, 250, 330, 300, "url(#warm)", 'opacity=".55"'), E(200, 380, 260, 190, "url(#warm)", 'opacity=".3"')]
    o.append(window(t))
    # floor and rug
    o += [R(0, FLOOR - 14, W, 14, "#5a3022"), R(0, FLOOR - 14, W, 3, "#9a5f3d"), R(0, FLOOR, W, H, "url(#floor)")]
    o += [P(f"M0 {y}H{W}", "none", "#3a1f18", 1.5, 'opacity=".6"') for y in (474, 500, 530)]
    o += [E(570, 500, 270, 38, "#7e2f3c"), E(570, 499, 250, 33, "#c9634e"), E(570, 499, 226, 28, "#efcf9c"), E(570, 499, 206, 24, "#a8434a"), E(570, 499, 120, 13, "#efcf9c"), E(570, 499, 104, 10.5, "#c9634e")]
    # shelves
    o += [plank(34, 196, 300), books(56, 196, 5, 4), plant(312, 196, .66, t, 1)]
    o += [plank(772, 186, 262), books(782, 186, 9, 3), plank(772, 322, 232), books(780, 322, 14, 5), candle(966, 322, t, on, 1)]
    # picture of a fish
    o.append(G(R(-34, -26, 68, 52, "#c98a55", 'rx="3" filter="url(#soft)"') + R(-28, -20, 56, 40, "#f7e6c6") + P("M-18 0Q-2 -15 12 0Q-2 15 -18 0ZM10 0L22 -9V9Z", "#5f8fa8") + E(-9, -2, 2, 2, "#22303a"), f"translate(180 262) rotate({-3:.1f})"))
    # lamp with its cord
    pull = ramp(t, 14.2, 14.5) * (1 - ramp(t, 14.7, 15.0))
    o += [R(1056, 150, 7, 300, "#5a3324"), E(1060, 452, 32, 7, "#3f2219"), P("M1026 152L1040 92H1080L1094 152Z", "url(#shade)" if on > .3 else "#7a5540"), P("M1026 152H1094", "none", "#fff0c4" if on > .3 else "#5a4038", 3)]
    o.append(P(f"M1040 152V{372 + 10 * pull:.1f}", "none", "#f0d9a8", 1.6) + E(1040, 376 + 10 * pull, 4.5, 5.5, "#e0a24a"))
    # desk
    o += [screen(t), R(66, 440, 240, 12, "url(#shelf)", 'rx="3" filter="url(#soft)"'), R(80, 452, 12, 58, "#5f321f"), R(280, 452, 12, 58, "#5f321f"), candle(82, 440, t, on, 4), plant(290, 440, .5, t, 0)]

    cat = lambda *a, **k: o.append(place(*a, **k))
    # on the shelves
    cat(lambda **k: sprawl("white", w(6), w(8, 1), w(9), **k), 172, 196, .84, False, "white", -38, -24, d, t, 1, (.2, .5))
    cat(lambda **k: curl("brown", w(6), w(9), mood="asleep" if not 7.2 < tt < 9.4 else "calm", **{**k, "blink": max(k["blink"], 1 - .55 * ramp(tt, 7.2, 7.5) * (1 - ramp(tt, 9.0, 9.3)))}), 268, 196, .72, True, "brown", -28, -24, d, t, 2, dozing=True)
    # the mug
    push = ramp(tt, 5.2, 6.9)
    fall = max(0, tt - 6.95)
    arm = ramp(tt, 4.7, 5.3) * (1 - ramp(tt, 7.3, 7.7))
    mug = R(-9, -20, 18, 20, "#6fb0b8", 'rx="3"') + P("M9 -16Q17 -15 16 -9Q15 -4 9 -5", "none", "#6fb0b8", 3.4) + R(-9, -14, 18, 3, "#f3e3c1")
    mx, my, ma = 996 + 40 * push, 186 + 560 * fall * fall, 260 * fall
    if my < 640:
        o.append(G(mug, f"translate({mx - 6:.1f} {my:.1f}) rotate({ma:.0f} 0 -10)"))
    smug = 7.7 < tt < 9.0
    pose = dict(mood="happy", look=(0, 0)) if smug else {}
    a1 = 60 + 20 * arm
    cat(lambda **k: sit("tux", w(9), .7 * w(8), arm=(8 + 66 * arm + 10 * push, 4 + 84 * arm) if arm > .02 else None, **{**k, **pose}), 936, 186, .74, False, "tux", 0, -112, (mx, 180, 1) if 4.6 < tt < 7.2 else d, t, 3, (.1, .1))
    cat(lambda **k: loaf("siam", w(5), w(7), **k), 906, 322, .74, False, "siam", -26, -46, d, t, 4, (0, .1))
    # hanging from the shelf by its paws
    sw = 5 * w(8)
    o.append(G(place(lambda **k: upright("orange", ((201, 177), (159, 183)), ((-6 + 14 * w(16), 4 + 12 * w(16)), (6 + 14 * w(16, 2), -4 + 12 * w(16, 2))), w(9), **k), 800, 322 + 137 * .57, .57, False, "orange", 0, -106, d, t, 5, (-.2, -.4)), f"rotate({sw:.2f} 800 322)"))
    # window sill
    cat(lambda **k: loaf("calico", w(7), w(8, 1), **k), 640, 299, .72, False, "calico", -26, -46, d, t, 6, (-.3, .2))
    glance = 1 if d[0] > 480 else -1
    o.append(G(sitback("grey", w(7), turn=.8 * glance * d[2] + .5 * w(3) * (1 - d[2]), tilt=4 * w(3), breath=.6 * w(8)), "translate(470 299) scale(.76)"))
    # at the computer
    typing = 3 * abs(w(26)) * (1 if (t % 3) < 2.1 else 0)
    o.append(E(222, 522, 52, 7, "#1a0c10", 'opacity=".4"') + G(R(-34, -8, 68, 12, "#a8434a", 'rx="6"') + G(sitback("black", w(9), turn=-.35 + .9 * d[2] * (1 if d[0] > 260 else -.2), tilt=3 * w(4), breath=.6 * w(9), tap=typing), "translate(0 -6)"), "translate(222 520) scale(.92)"))
    # the box
    up = .55 + .45 * w(3) if d[2] < .5 else 1
    o.append(E(896, 516, 74, 8, "#1a0c10", 'opacity=".4"') + P("M836 452H956V462H836Z", "#5f3a22"))
    cat(lambda **k: head("grey", 0, 0, tilt=5 * w(5), size=1, **k), 896, 452 - 20 * up, .9, False, "grey", 0, 0, d, t, 7, (0, -.1))
    o.append(G(P("M804 456H932L926 516H810Z", "#c98f58") + P("M804 456L788 474L800 480L812 460ZM932 456L948 474L936 480L924 460Z", "#e0a870") + P("M868 456V516", "none", "#a8703f", 3) + "".join(E(868 + s * 21, 456, 9, 6.4, "#eef1f7") + P(f"M{868 + s * 21 - 3} 456v4M{868 + s * 21 + 3} 456v4", "none", "#8f98ae", 1.2) for s in (-1, 1)) + P("M836 486a9 8 0 1 0 .1 0M828 480a3 4 0 1 0 .1 0M836 476a3 4 0 1 0 .1 0M844 480a3 4 0 1 0 .1 0", "#8a5730"), "translate(28 0)"))
    # on its back with the yarn
    ya = 2 * pi * 14 * t / SECONDS
    yx, yy = 412 + 5 * sin(ya), 436 + 5 * cos(ya)
    o.append(E(406, 504, 62, 7, "#1a0c10", 'opacity=".35"') + G(belly("brown", ya / 5, look=(.5, -.5), wide=.9), "translate(400 502) scale(.74)"))
    o.append(G(E(0, 0, 15, 15, "#e0645a") + P("M-12 -7Q0 -2 12 -8M-14 2Q0 6 14 0M-9 10Q0 10 11 7M-4 -14Q-8 0 -2 14M6 -13Q2 0 7 12", "none", "#f6a08f", 1.8), f"translate({yx - 4:.1f} {yy - 2:.1f}) rotate({30 * sin(ya):.0f})") + P(f"M{yx - 12:.1f} {yy + 10:.1f}Q352 520 336 508T300 512", "none", "#e0645a", 2))
    # the hunter: walks in, crouches, wiggles, leaps at the dot, misses
    walkin = ramp(tt, .2, 1.9)
    stalk = ramp(tt, 7.4, 9.0)
    low = ramp(tt, 7.2, 8.0) * (1 - ramp(tt, 9.75, 9.9)) + .7 * ramp(tt, 10.55, 10.62) * (1 - ramp(tt, 10.7, 11.2))
    air = max(0, min(1, (tt - 9.8) / .78))
    x = 478 + 72 * walkin + 28 * stalk + 98 * air
    y = 496 - 76 * 4 * air * (1 - air)
    step = 2 * pi * (1.5 * walkin + stalk) + (.9 if air >= 1 else 0)
    wig = 5 * sin(t * 22) * ramp(tt, 8.7, 8.9) * (1 - ramp(tt, 9.7, 9.8))
    lean = -26 * cos(pi * air) if 0 < air < 1 else 0
    puzzled = 12.3 < tt < 14.6
    o.append(E(x, 498, 50 * (1 - .5 * 4 * air * (1 - air)), 6, "#1a0c10", 'opacity=".4"'))
    kw = dict(look=(.05, .15), tilt=-13 * ramp(tt, 12.4, 12.8)) if puzzled else {}
    if air < 1:
        o.append(G(place(lambda **k: walk("orange", step, low, w(10), 1 if 0 < air < 1 else 0, **{**k, **kw}), x, y, .86, False, "orange", 54, -78 + 20 * low, d, t, 8, (.3, 0)), f"rotate({lean:.1f} {x:.1f} {y - 40:.1f}) translate({wig * .5:.1f} 0)"))
    else:
        cat(lambda **k: walk("orange", step, low, w(10), **{**k, **kw}), x, y, .86, False, "orange", 54, -78 + 20 * low, d, t, 8, (.3, 0))
    if puzzled:
        o.append(txt(x + 88, y - 104, "?", 30, "#ffe0a0", extra=f'opacity="{ramp(tt, 12.6, 12.8):.2f}"'))
    # the one who pulls the cord
    reach = ramp(t, 13.2, 14.0) * (1 - ramp(t, 15.0, 15.4))
    if reach < .03:
        cat(lambda **k: sit("calico", w(8), .6 * w(9), **k), 1006, 512, .86, False, "calico", 0, -112, d, t, 9, (-.2, 0))
    else:
        cat(lambda **k: upright("calico", ((232, 205), (180 - 42 * reach, 180 + 12 * reach)), sway=w(8), **k), 1013, 512 - 22 * reach + 10 * pull, .86, False, "calico", 0, -106, (1040, 330, 1), t, 9)
    # smells of sleep
    for i in range(3):
        u = (t * 5 / SECONDS + i / 3) % 1
        o.append(txt(round(300 + 16 * u + 5 * sin(u * 7), 1), round(160 - 44 * u, 1), "z", round(10 + 9 * u, 1), "#ffe9c4", extra=f'opacity="{.85 * sin(pi * u):.2f}"'))
    # light
    o += [E(1060, 150, 210, 190, "url(#warm)", f'opacity="{.8 * on:.2f}"'), lights(t, on)]
    if d[2] > 0:
        o.append(E(d[0], d[1], 17, 17, "url(#laser)", f'opacity="{d[2]:.2f}"'))
    o.append(R(0, 0, W, H, "url(#edge)"))
    if on < .99:
        k = 1 - on
        o.append(R(0, 0, W, H, "#070512", f'opacity="{.93 * k:.2f}"'))
        o.append(f'<g opacity="{.42 * k:.2f}">' + window(t) + "</g>" + G(loaf("calico", w(7), w(8, 1), look=(0, 0)), "translate(640 299) scale(.72)", f'opacity="{.12 * k:.2f}"'))
        o.append(E(180, 378, 150, 100, "url(#cool)", f'opacity="{.55 * k:.2f}"') + f'<g opacity="{.75 * k:.2f}">{R(101, 329, 162, 98, "#cfd9f5", "rx=\"3\"")}{"".join(R(112, 340 + i * 13, 90 + 40 * (i % 2), 6, "#7f8fc0") for i in range(6))}</g>')
        o.append(G(sitback("black", w(9), turn=-.3, tilt=3 * w(4)), "translate(222 514) scale(.92)", f'opacity="{.9 * k:.2f}"'))
        for X, Y, s, name, lx, ly, seed in EYES:
            q = (t - T_OFF - .18 - .09 * ((seed * 5) % 9)) / .12
            shut = max(max(0, 1 - abs(t - T_OFF - c - .13 * ((seed * 7) % 5)) / .12) for c in (1.15, 2.2))
            v = ease(q) * k
            if v > 0:
                for sg, e in ((-1, "eye"), (1, "eye2")):
                    ex, ey = X + (sg * 17 + 3 * lx) * s, Y + (-2.5 + 2 * ly) * s
                    c = COATS[name][e]
                    o.append(E(ex, ey, 21 * s, 17 * s, c, f'opacity="{.16 * v:.2f}"') + E(ex, ey, 10.5 * s, 10.5 * s * (1 - shut) + .6, c, f'opacity="{v:.2f}"') + E(ex, ey, 6.2 * s, 8 * s * (1 - shut), "#0a0712", f'opacity="{v:.2f}"') + E(ex - 3 * s, ey - 3.5 * s, 2.4 * s, 2.4 * s * (1 - shut), "#fff", f'opacity="{v:.2f}"'))
    o.append(R(300, 520, 500, 25, "#1c0f15", 'rx="12.5" opacity=".78"') + txt(550, 537.5, "Siddhant Bhattarai  ·  computer vision  ·  OCR  ·  Nepali AI", 15, "#ffe3ae"))
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">' + "".join(o) + "</svg>"


def render(job):
    subprocess.run(["rsvg-convert", "-o", str(job[1])], input=job[2].encode(), check=True)


if __name__ == "__main__":
    out, rest = Path(sys.argv[1]), sys.argv[2:]
    out.mkdir(exist_ok=True)
    jobs = [(float(v), out / f"t{v}.png") for v in rest[1:]] if rest[0] == "t" else [(i / FPS, out / f"{i:04d}.png") for i in range(int(rest[0]), int(rest[1]))]
    with ThreadPoolExecutor(3) as pool:
        for i in range(0, len(jobs), 12):
            list(pool.map(render, [(t, p, frame(t)) for t, p in jobs[i:i + 12]]))
