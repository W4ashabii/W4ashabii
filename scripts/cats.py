"""Cats. Every function returns SVG; a cat's ground is y=0 and it faces right unless flipped."""
import math

sin, cos, pi = math.sin, math.cos, math.pi


def coat(light, base, shade, white, ear, eye, nose, stripe=None, kind="plain", paw=None, eye2=None):
    return dict(light=light, base=base, shade=shade, white=white, ear=ear, eye=eye, eye2=eye2 or eye, nose=nose, stripe=stripe, kind=kind, paw=paw or base)


COATS = {
    "black": coat("#575068", "#2f2a3b", "#17141f", None, "#7d5566", "#ffcf3a", "#1a161f"),
    "tux": coat("#575068", "#2f2a3b", "#17141f", "#fbf4ea", "#8d6070", "#9be36b", "#e58a93", kind="tux", paw="#fbf4ea"),
    "orange": coat("#ffcb86", "#f2993f", "#c4641c", "#fff0da", "#f7a99a", "#7ccf62", "#d9696a", "#c5601a", "tabby"),
    "grey": coat("#c3cadb", "#8f98ae", "#5b6379", "#eef1f7", "#e3a3ac", "#f6bf3b", "#c97780", "#535b71", "tabby"),
    "calico": coat("#fffdf8", "#f8ecdc", "#cfb8a4", "#fffaf2", "#f3b1ad", "#79c96b", "#e58a8d", kind="calico", paw="#fffaf2"),
    "white": coat("#ffffff", "#f6f0ec", "#c9bdc4", "#ffffff", "#f8b9bd", "#5fb7ee", "#ee979d", eye2="#f4b93c"),
    "siam": coat("#fff6e4", "#eed9b9", "#c3a07a", None, "#8d6358", "#5cc0f5", "#3a2620", kind="siam", paw="#5d4338"),
    "brown": coat("#d6ab80", "#a97a50", "#6d4729", "#f8e7cf", "#e8a59a", "#b9d94f", "#b9606a", "#5f3b20", "tabby"),
}


def cat_defs(names=None):
    out = '<radialGradient id="mask"><stop stop-color="#4d352b"/><stop offset=".5" stop-color="#5d4338" stop-opacity=".92"/><stop offset="1" stop-color="#8a6a55" stop-opacity="0"/></radialGradient>'
    for n, c in COATS.items():
        if names and n not in names:
            continue
        out += f'<radialGradient id="f-{n}" cx=".42" cy=".22" r=".95"><stop stop-color="{c["light"]}"/><stop offset=".42" stop-color="{c["base"]}"/><stop offset="1" stop-color="{c["shade"]}"/></radialGradient>'
        for e, k in (("a", c["eye"]), ("b", c["eye2"])):
            out += f'<radialGradient id="e{e}-{n}" cx=".5" cy=".72" r=".75"><stop stop-color="#fffbe0"/><stop offset=".35" stop-color="{k}"/><stop offset="1" stop-color="{shade(k, .55)}"/></radialGradient>'
    return out


def shade(h, k):
    return "#" + "".join(f"{int(int(h[i:i + 2], 16) * k):02x}" for i in (1, 3, 5))


def P(d, fill="none", stroke="none", w=0.0, extra=""):
    s = f' stroke="{stroke}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"' if stroke != "none" else ""
    return f'<path d="{d}" fill="{fill}"{s} {extra}/>'


def E(x, y, rx, ry, fill, extra=""):
    return f'<ellipse cx="{x:.2f}" cy="{y:.2f}" rx="{rx:.2f}" ry="{ry:.2f}" fill="{fill}" {extra}/>'


def G(body, move="", extra=""):
    return f'<g transform="{move}" {extra}>{body}</g>'


HEAD = "M-39 3C-42 -20 -28 -35 0 -35C28 -35 42 -20 39 3L45 12L37 14L39 22L29 22C21 31 11 33 0 33C-11 33 -21 31 -29 22L-39 22L-37 14L-45 12Z"
_n = [0]
LIVE = [False]
CSS = """@keyframes c-tl{0%,100%{transform:rotate(-7deg)}50%{transform:rotate(9deg)}}@keyframes c-op{0%,93%,100%{opacity:1}94%,98%{opacity:0}}@keyframes c-sh{0%,93%,100%{opacity:0}94%,98%{opacity:1}}@keyframes c-hd{0%,40%,100%{transform:rotate(0)}50%,85%{transform:rotate(var(--n,5deg))}}
.tl{animation:c-tl 2.6s ease-in-out infinite}.eo{animation:c-op 4.3s infinite}.es{animation:c-sh 4.3s infinite}.hd{animation:c-hd 7s ease-in-out infinite}
@keyframes c-fr{0%{opacity:1}12.5%,100%{opacity:0}}.fr{animation:c-fr .96s step-end infinite}"""


def head(name, x, y, look=(0, 0), blink=0.0, tilt=0.0, wide=.5, size=1.0, mood="calm", ears=0.0, back=False, glow=False):
    """look: -1..1 each way. blink: 0 open, 1 shut. wide: pupil 0 slit, 1 round. mood: calm, happy, meow, asleep"""
    c, f = COATS[name], f"url(#f-{name})"
    lx, ly = max(-1, min(1, look[0])), max(-1, min(1, look[1]))
    dx, dy = 6.5 * lx, 4.5 * ly
    _n[0] += 1
    clip = f"h{_n[0]}"
    dark = c["kind"] == "siam"
    b = ""
    for s in (-1, 1):  # ears, turning a little by themselves
        sx = s * 23 - 2.0 * lx
        ear = P("M-17 6C-20 -10 -18 -24 -13 -30C-3 -29 11 -15 17 0Z", c["paw"] if dark else ("#e98c3a" if c["kind"] == "calico" and s > 0 else "#37303f" if c["kind"] == "calico" else f))
        if not back:
            ear += P("M-12 2C-14 -9 -13 -18 -10.5 -22C-4 -20 6 -10 10 -2Z", c["ear"], extra='opacity=".9"') + P("M-9 1Q-7 -10 -10 -17M-5 1Q-2 -7 -4 -12M-1 0Q2 -4 1 -8", "none", c["white"] or c["light"], 1.6, 'opacity=".75"')
        b += G(ear, f"translate({sx:.1f} {-24 - .8 * ly:.1f}) scale({s * -1 if s > 0 else 1} 1) rotate({ears * (6 if s > 0 else 4):.1f})")
    b += P(HEAD, f)
    if back:
        if c["stripe"]:
            b += P("M-12 -32Q-10 -20 -13 -8M0 -34V-6M12 -32Q10 -20 13 -8", "none", c["stripe"], 4.5, 'opacity=".75"')
        return G(b, f"translate({x:.1f} {y:.1f}) rotate({tilt:.1f}) scale({size})")
    m = ""
    if c["kind"] == "tabby":
        m += P(f"M{dx * .6 - 13:.1f} -38Q{dx * .6 - 11:.1f} -27 {dx * .7 - 10:.1f} -18M{dx * .6:.1f} -38V-20M{dx * .6 + 13:.1f} -38Q{dx * .6 + 11:.1f} -27 {dx * .7 + 10:.1f} -18", "none", c["stripe"], 4.6)
        m += P("M-44 -4Q-34 -4 -29 0M-46 7Q-36 6 -30 9M44 -4Q34 -4 29 0M46 7Q36 6 30 9", "none", c["stripe"], 4)
    elif c["kind"] == "calico":
        m += P(f"M{4 + dx * .5:.1f} -40C{2 + dx * .5:.1f} -20 {8 + dx * .5:.1f} -2 26 8C40 10 50 0 50 -40Z", "#ee943f") + P(f"M{-6 + dx * .5:.1f} -40C{-8 + dx * .5:.1f} -24 {-16 + dx * .5:.1f} -10 -34 -6C-46 -8 -50 -20 -46 -40Z", "#37303f")
    elif c["kind"] == "siam":
        m += E(dx, 9 + dy, 33, 30, "url(#mask)")
    elif c["kind"] == "tux":
        m += P(f"M{dx:.1f} -30C{dx - 5:.1f} -12 {dx - 8:.1f} 0 {dx - 25:.1f} 14C-28 36 28 36 {dx + 25:.1f} 14C{dx + 8:.1f} 0 {dx + 5:.1f} -12 {dx:.1f} -30Z", c["white"])
    if c["white"] and c["kind"] in ("tabby",):
        m += E(dx, 21 + dy, 19, 13, c["white"]) + P(f"M{dx - 5:.1f} {8 + dy:.1f}Q{dx:.1f} -10 {dx + 5:.1f} {8 + dy:.1f}Z", c["white"], extra='opacity=".7"')
    b += f'<clipPath id="{clip}"><path d="{HEAD}"/></clipPath><g clip-path="url(#{clip})">{m}</g>'
    # muzzle
    mz = c["white"] or c["light"]
    if not dark:
        b += E(dx * 1.15 - 7, 15.5 + dy, 9.5, 7.6, mz, f'opacity="{1 if c["white"] else .22}"') + E(dx * 1.15 + 7, 15.5 + dy, 9.5, 7.6, mz, f'opacity="{1 if c["white"] else .22}"')
    nx, ny = dx * 1.3, 8.5 + dy * 1.15
    line = "#2a1c1e" if name not in ("black",) and not dark else "#0c0a10" if name == "black" else "#1d120f"
    if mood == "meow":
        b += P(f"M{nx - 6:.1f} {ny + 8:.1f}Q{nx:.1f} {ny + 5:.1f} {nx + 6:.1f} {ny + 8:.1f}Q{nx + 6:.1f} {ny + 19:.1f} {nx:.1f} {ny + 19:.1f}Q{nx - 6:.1f} {ny + 19:.1f} {nx - 6:.1f} {ny + 8:.1f}Z", "#7a2433") + E(nx, ny + 16, 3.6, 2.6, "#f28b95") + P(f"M{nx - 4:.1f} {ny + 7.4:.1f}l1.4 3.4l1.4 -3.8zM{nx + 4:.1f} {ny + 7.4:.1f}l-1.4 3.4l-1.4 -3.8z", "#fff")
    else:
        b += P(f"M{nx:.1f} {ny + 3:.1f}V{ny + 6:.1f}M{nx - 8:.1f} {ny + 7:.1f}Q{nx - 4:.1f} {ny + 11.5:.1f} {nx:.1f} {ny + 6:.1f}Q{nx + 4:.1f} {ny + 11.5:.1f} {nx + 8:.1f} {ny + 7:.1f}", "none", line, 1.7)
    b += P(f"M{nx - 4.6:.1f} {ny - 1.6:.1f}Q{nx:.1f} {ny - 3.4:.1f} {nx + 4.6:.1f} {ny - 1.6:.1f}Q{nx + 3:.1f} {ny + 3:.1f} {nx:.1f} {ny + 3.8:.1f}Q{nx - 3:.1f} {ny + 3:.1f} {nx - 4.6:.1f} {ny - 1.6:.1f}Z", c["nose"]) + E(nx - 1.4, ny - 1, 1.3, .7, "#fff", 'opacity=".55"')
    # eyes
    def eyes(blink, mood):
        b = ""
        for s, g in ((-1, "a"), (1, "b")):
            ex, ey = s * 17 + dx, -2.5 + dy
            k = 1 - .07 * s * lx
            shut = 1 if mood == "asleep" else blink
            if shut > .82 or mood == "happy":
                up = -5 if mood == "happy" else 4.5
                b += P(f"M{ex - 9:.1f} {ey + 1:.1f}Q{ex:.1f} {ey + 1 + up * 1.5:.1f} {ex + 9:.1f} {ey + 1:.1f}", "none", line if name not in ("black", "tux") else "#8d83a3", 2.4)
                continue
            ry = 10.6 * (1 - shut)
            rim = "#120d14"
            pw = (2.1 + 6.0 * wide) * k
            b += E(ex, ey, 11.0 * k, ry + .8, rim) + E(ex, ey, 10.2 * k, ry, f"url(#e{g}-{name})") + E(ex + 1.7 * lx, ey + 1.4 * ly, pw, min(ry * .97, 8.8), "#0d0910")
            if shut < .5:
                b += E(ex - 3.1 + lx, ey - 4, 2.9, 3.1, "#fff") + E(ex + 3.4 + lx, ey + 3.6, 1.4, 1.4, "#fff", 'opacity=".85"')
            b += P(f"M{ex + s * 8.8:.1f} {ey - 5.5 * (1 - shut):.1f}l{s * 3.6:.1f} -2.6", "none", rim, 2.2)
        return b
    if LIVE[0] and mood in ("calm", "meow"):
        d = f"--d:-{(_n[0] * 1.7) % 4.3:.1f}s"
        b += f'<g class="eo" style="{d}">{eyes(0, mood)}</g><g class="es" style="{d}">{eyes(1, mood)}</g>'
    else:
        b += eyes(blink, mood)
    # whiskers
    wc = "#fff" if name not in ("white", "calico") else "#a8949a"
    for s in (-1, 1):
        for i in (-1, 0, 1):
            b += P(f"M{nx + s * 13:.1f} {14 + dy + i * 3:.1f}Q{nx + s * 30:.1f} {12 + dy + i * 6:.1f} {nx + s * 47:.1f} {15 + dy + i * 9:.1f}", "none", wc, .95, 'opacity=".62"')
    if LIVE[0] and mood != "asleep":
        b = f'<g class="hd" style="transform-origin:0 24px;--d:-{(_n[0] * 2.3) % 7:.1f}s;--n:{(-6, 5)[_n[0] % 2]}deg">{b}</g>'
    return G(b, f"translate({x:.1f} {y:.1f}) rotate({tilt:.1f}) scale({size})")


def tail(name, p, w=12):
    """p: four control points of one curve"""
    c = COATS[name]
    d = "M{:.1f} {:.1f}C{:.1f} {:.1f} {:.1f} {:.1f} {:.1f} {:.1f}".format(*[v for q in p for v in q])
    b = P(d, "none", c["paw"] if c["kind"] == "siam" else c["shade"], w) + P(d, "none", c["paw"] if c["kind"] == "siam" else c["base"], w * .74, f'transform="translate(-.8 -1.2)"')
    q = lambda t: tuple((1 - t) ** 3 * p[0][i] + 3 * (1 - t) ** 2 * t * p[1][i] + 3 * (1 - t) * t * t * p[2][i] + t ** 3 * p[3][i] for i in (0, 1))
    if c["stripe"]:
        for t in (.3, .45, .6, .75):
            a, e = q(t - .012), q(t + .012)
            n = math.hypot(e[0] - a[0], e[1] - a[1]) or 1
            ux, uy = -(e[1] - a[1]) / n * w * .4, (e[0] - a[0]) / n * w * .4
            m = q(t)
            b += P(f"M{m[0] - ux:.1f} {m[1] - uy:.1f}L{m[0] + ux:.1f} {m[1] + uy:.1f}", "none", c["stripe"], 3.6)
    tip = c["white"] if c["kind"] in ("tux",) else "#ee943f" if c["kind"] == "calico" else c["stripe"]
    if tip:
        a, e = q(.9), q(1)
        b += P(f"M{a[0]:.1f} {a[1]:.1f}L{e[0]:.1f} {e[1]:.1f}", "none", tip, w * .82)
    if LIVE[0]:
        b = f'<g class="tl" style="transform-origin:{p[0][0]:.0f}px {p[0][1]:.0f}px;--d:-{(_n[0] * .7) % 2.6:.1f}s">{b}</g>'
    return b


def leg(name, x, y, a, b, l1=18, l2=18, w=13, far=False, foot=0):
    """two joints; angles in degrees from straight down, positive forward"""
    c = COATS[name]
    r1, r2 = math.radians(a), math.radians(b)
    kx, ky = x + l1 * sin(r1), y + l1 * cos(r1)
    fx, fy = kx + l2 * sin(r2), ky + l2 * cos(r2)
    col = c["shade"] if far else c["base"]
    s = P(f"M{x:.1f} {y:.1f}L{kx:.1f} {ky:.1f}L{fx:.1f} {fy:.1f}", "none", col, w)
    if c["stripe"] and not far:
        for t in (.35, .7):
            mx, my = kx + (fx - kx) * t, ky + (fy - ky) * t
            s += P(f"M{mx - w * .36 * cos(r2):.1f} {my + w * .36 * sin(r2):.1f}L{mx + w * .36 * cos(r2):.1f} {my - w * .36 * sin(r2):.1f}", "none", c["stripe"], 3)
    pc = c["white"] or (c["paw"] if c["kind"] == "siam" else col)
    s += G(E(2.5, 0, 9, 6, shade(pc, .72) if far else pc) + ("" if far else P("M5 1.4v3M8.4 .8v2.6", "none", c["shade"], 1.1)), f"translate({fx:.1f} {fy:.1f}) rotate({-b + foot:.1f})")
    return s


def patches(name, spots):
    """calico patches or tabby bars inside a body shape"""
    c = COATS[name]
    if c["kind"] == "calico":
        return "".join(E(x, y, rx, ry, k) for x, y, rx, ry, k in spots)
    return ""


def shape(name, d, inside=""):
    _n[0] += 1
    return P(d, f"url(#f-{name})") + (f'<clipPath id="b{_n[0]}"><path d="{d}"/></clipPath><g clip-path="url(#b{_n[0]})">{inside}</g>' if inside else "")


def front_paws(name, y=-4, gap=10, lift=(0, 0)):
    c = COATS[name]
    pc = c["white"] or c["paw"]
    return "".join(E(s * gap, y - l, 10, 6.6, pc) + P(f"M{s * gap - 3.2} {y + 1 - l:.1f}v3.4M{s * gap + 3.2} {y + 1 - l:.1f}v3.4", "none", c["shade"], 1.2) for s, l in ((-1, lift[0]), (1, lift[1])))


# ---------- poses ----------
def sit(name, sway=0.0, breath=0.0, arm=None, **h):
    """sitting, seen from the front. arm: (a, b) reaches out to the right with one paw"""
    c = COATS[name]
    d = "M-24 0C-46 -1 -47 -32 -34 -56C-26 -70 -20 -82 -17 -96L17 -96C20 -82 26 -70 34 -56C47 -32 46 -1 24 0Z"
    chest = P("M-15 -92C-20 -70 -17 -46 0 -38C17 -46 20 -70 15 -92Z", c["white"]) if c["white"] else P("M-13 -90C-16 -72 -13 -54 0 -48C13 -54 16 -72 13 -90Z", c["light"], extra='opacity=".35"')
    st = P("M-44 -40Q-34 -40 -28 -35M-42 -56Q-32 -54 -26 -49M44 -40Q34 -40 28 -35M42 -56Q32 -54 26 -49M-50 -22Q-40 -26 -34 -20M50 -22Q40 -26 34 -20", "none", c["stripe"], 5) if c["stripe"] else ""
    b = tail(name, ((25, -9), (62, -4), (70 + 8 * sway, -22), (58 + 15 * sway, -46 - 5 * abs(sway))))
    b += shape(name, d, patches(name, ((-32, -50, 19, 22, "#37303f"), (32, -28, 20, 24, "#ee943f"))) + st)
    b += P("M-36 -2C-44 -20 -34 -36 -22 -32M36 -2C44 -20 34 -36 22 -32", "none", c["shade"], 2, 'opacity=".55"') + chest
    legs = c["white"] if c["kind"] in ("tux",) else None
    for s in (-1, 1):
        if s == 1 and arm:
            continue
        b += P(f"M{s * 15} -52C{s * 18} -34 {s * 15} -14 {s * 17} -4L{s * 3} -4C{s * 3} -20 {s * 4} -36 {s * 3} -48Z", c["base"]) + P(f"M{s * 3} -44C{s * 4} -30 {s * 3} -18 {s * 3} -6", "none", c["shade"], 1.6, 'opacity=".6"')
        if c["stripe"]:
            b += P(f"M{s * 6} -24H{s * 14}M{s * 6} -15H{s * 14}", "none", c["stripe"], 3)
    b += E(-31, -4, 13, 6, c["white"] or c["paw"]) + E(31, -4, 13, 6, c["white"] or c["paw"])
    if arm:
        pc = c["white"] or c["paw"]
        b += E(-10, -4, 10, 6.6, pc) + leg(name, 14, -56, arm[0], arm[1], 22, 22, 14, foot=70)
    else:
        b += front_paws(name)
    b += head(name, 0, -112 + breath, **h)
    return b


def sitback(name, sway=0.0, turn=0.0, tilt=0.0, breath=0.0, tap=None):
    c = COATS[name]
    d = "M-24 0C-50 -1 -50 -34 -35 -58C-26 -72 -20 -84 -17 -96L17 -96C20 -84 26 -72 35 -58C50 -34 50 -1 24 0Z"
    st = P("M0 -92V-20M-26 -66Q-14 -62 -10 -56M26 -66Q14 -62 10 -56M-38 -44Q-20 -42 -12 -36M38 -44Q20 -42 12 -36M-44 -22Q-24 -24 -14 -16M44 -22Q24 -24 14 -16", "none", c["stripe"], 5, 'opacity=".8"') if c["stripe"] else ""
    b = ""
    if tap:
        b += "".join(leg(name, s * 24, -58, s * 62, s * 40, 17, 14, 12) for s in (-1, 1))
        b = G(b, f"translate(0 {tap:.1f})")
    b += shape(name, d, patches(name, ((-26, -60, 22, 24, "#37303f"), (28, -26, 22, 26, "#ee943f"))) + st)
    b += P("M-40 -10C-42 -26 -34 -36 -24 -34M40 -10C42 -26 34 -36 24 -34", "none", c["shade"], 2, 'opacity=".6"')
    b += tail(name, ((0, -8), (4, 14), (34 + 14 * sway, 10), (44 + 20 * sway, 26 - 8 * sway)), 12)
    return b + head(name, 3 * turn, -110 + breath, (turn, 0), tilt=tilt, back=True)


def loaf(name, sway=0.0, breath=0.0, own_tail=True, **h):
    c = COATS[name]
    d = "M-50 0C-64 -4 -62 -36 -38 -46C-10 -58 38 -58 54 -34C64 -18 62 -2 50 0Z"
    st = P("M2 -58Q8 -44 4 -32M20 -56Q27 -42 22 -28M38 -50Q46 -38 40 -22", "none", c["stripe"], 5.5) if c["stripe"] else ""
    b = G(shape(name, d, patches(name, ((14, -46, 22, 17, "#ee943f"), (46, -18, 18, 20, "#37303f"))) + st), f"scale(1 {1 + .012 * breath:.4f})")
    b += P("M50 -4C52 -22 42 -32 28 -30", "none", c["shade"], 2, 'opacity=".55"')
    if own_tail:
        b += tail(name, ((50, -8), (66 + 3 * sway, 2), (30, 0), (4 + 6 * sway, -5 - 3 * sway)), 11)
    b += E(-36, -4, 12, 5.6, c["white"] or c["paw"]) + E(-14, -4, 12, 5.6, c["white"] or c["paw"])
    return b + head(name, -26, -46 - breath * .8, **h)


def curl(name, breath=0.0, sway=0.0, **h):
    c = COATS[name]
    d = "M-54 -14C-58 -38 -28 -54 4 -53C40 -52 62 -36 58 -14C56 2 -52 2 -54 -14Z"
    st = P("M-6 -56Q-2 -44 -8 -36M12 -56Q18 -42 12 -32M30 -52Q38 -40 32 -26M46 -42Q54 -32 48 -18", "none", c["stripe"], 5.5) if c["stripe"] else ""
    b = G(shape(name, d, patches(name, ((26, -44, 24, 16, "#ee943f"), (-10, -48, 16, 10, "#37303f"))) + st), f"scale({1 + .006 * breath:.4f} {1 + .03 * breath:.4f})")
    b += P("M52 -10C54 -30 36 -40 20 -32", "none", c["shade"], 2, 'opacity=".55"')
    b += head(name, -28, -24, tilt=-10, mood=h.pop("mood", "asleep"), size=.92, **h)
    return b + tail(name, ((54, -14), (56, 8), (10, 4), (-22 + 4 * sway, -3 - 2 * sway)), 13)


def stretch(name, k=1.0, sway=0.0, **h):
    """the long stretch, front paws out to the left"""
    c = COATS[name]
    y = 26 * (1 - k)
    b = leg(name, 38, -40, 6, -6, 20, 18, 13, far=True) + tail(name, ((50, -54), (74, -66), (60 + 10 * sway, -92), (78 + 16 * sway, -104)))
    b += leg(name, -26, -20 - y, -82, -86, 22, 20 - y * .3, 12, far=True)
    d = f"M-42 {-10 - y:.1f}C-46 {-30 - y:.1f} -26 {-34 - y:.1f} -6 {-36 - y * .6:.1f}C14 -42 26 -64 46 -61C62 -58 62 -38 54 -24C44 -18 34 -24 22 -20C6 -12 -14 {-4 - y * .5:.1f} -42 {-10 - y:.1f}Z"
    st = P("M4 -42Q8 -32 4 -24M20 -50Q26 -38 20 -28M36 -60Q44 -46 38 -32", "none", c["stripe"], 5.5) if c["stripe"] else ""
    b += shape(name, d, patches(name, ((40, -48, 20, 16, "#ee943f"), (0, -34, 16, 10, "#37303f"))) + st)
    b += leg(name, 48, -36, -4, 2, 18, 15, 14, foot=-180) + leg(name, -32, -14 - y, -86, -88, 22, 20, 13, foot=0)
    return b + head(name, -46, -34 - y, **h)


def walk(name, step, low=0.0, sway=0.0, stretch_=0.0, **h):
    """step: phase of the walk in radians. low: crouching. stretch_: legs thrown out in a leap"""
    c = COATS[name]
    y = 16 * low
    b = tail(name, ((-42, -52 + y), (-66, -54 + y), (-56 - 8 * sway, -88 + y * 1.4), (-74 - 12 * sway, -96 + y * 1.6)))
    amp = 26

    def swing(ph, back):
        a = amp * sin(ph)
        lift = max(0, cos(ph))
        if back:
            return a - 8 - 6 * low, a - 6 - 34 * lift * .8 + 14
        return a, a - 30 * lift
    L = 18 - 7 * low
    if stretch_:
        ang = lambda a, t: a * (1 - stretch_) + t * stretch_
        hb = [(ang(swing(step + p, True)[0], -66 + q), ang(swing(step + p, True)[1], -82 + q)) for p, q in ((pi, -8), (0, 6))]
        hf = [(ang(swing(step + p, False)[0], 70 + q), ang(swing(step + p, False)[1], 86 + q)) for p, q in ((pi / 2, 10), (3 * pi / 2, -6))]
    else:
        hb, hf = [swing(step + pi, True), swing(step, True)], [swing(step + pi / 2, False), swing(step + 3 * pi / 2, False)]
    b += leg(name, -28, -36 + y, *hb[0], L, L, 12, far=True) + leg(name, 32, -36 + y, *hf[0], L, L, 12, far=True)
    d = f"M-47 {-48 + y:.1f}C-46 {-66 + y:.1f} -22 {-65 + y:.1f} 0 {-62 + y:.1f}C24 {-64 + y:.1f} 44 {-70 + y:.1f} 50 {-52 + y:.1f}C54 {-36 + y:.1f} 44 {-27 + y:.1f} 32 {-28 + y:.1f}C12 {-22 + y:.1f} -14 {-22 + y:.1f} -30 {-26 + y:.1f}C-44 {-26 + y:.1f} -48 {-36 + y:.1f} -47 {-48 + y:.1f}Z"
    st = P(f"M-28 {-68 + y:.1f}Q-24 {-54 + y:.1f} -30 {-42 + y:.1f}M-12 {-66 + y:.1f}Q-7 {-52 + y:.1f} -12 {-40 + y:.1f}M4 {-66 + y:.1f}Q9 {-52 + y:.1f} 4 {-40 + y:.1f}M20 {-68 + y:.1f}Q25 {-54 + y:.1f} 20 {-42 + y:.1f}", "none", c["stripe"], 5.5) if c["stripe"] else ""
    belly = E(0, -22 + y, 34, 8, c["white"], 'opacity=".85"') if c["white"] else ""
    b += shape(name, d, patches(name, ((-26, -58 + y, 20, 14, "#ee943f"), (14, -60 + y, 17, 12, "#37303f"))) + st + belly)
    b += leg(name, -32, -38 + y, *hb[1], L, L, 14) + leg(name, 34, -38 + y, *hf[1], L, L, 13)
    return b + head(name, 54, -78 + y * 1.25, **h)


def sprawl(name, sway=0.0, kick=0.0, breath=0.0, **h):
    """lying along an edge with a paw, a foot and the tail hanging over"""
    c = COATS[name]
    d = "M-56 0C-64 -20 -40 -33 -8 -34C28 -36 62 -32 64 -10L62 0Z"
    st = P("M-2 -38Q4 -26 0 -14M16 -38Q22 -26 17 -12M34 -38Q41 -26 36 -10", "none", c["stripe"], 5.5) if c["stripe"] else ""
    b = tail(name, ((58, -8), (76, 0), (62 + 10 * sway, 28), (72 + 22 * sway, 52)))
    b += G(shape(name, d, patches(name, ((20, -28, 24, 14, "#ee943f"), (52, -14, 14, 16, "#37303f"))) + st), f"scale(1 {1 + .02 * breath:.4f})")
    b += leg(name, 36, -8, 6 + 5 * kick, -4 + 6 * kick, 17, 14, 13) + leg(name, -12, -8, -4 - 4 * kick, 3 - 8 * kick, 19, 17, 13)
    return b + head(name, -38, -24 - breath * .6, **h)


def upright(name, arms, legs=((-6, 4), (6, -4)), sway=0.0, **h):
    """on the hind legs, or hanging. arms: two (a, b) pairs, 180 is straight up"""
    c = COATS[name]
    b = tail(name, ((8, -8), (44, -4), (48 + 8 * sway, 14), (66 + 14 * sway, 4 + 6 * sway)), 11)
    b += "".join(leg(name, s * 14, -22, *legs[i], 14, 12, 15) for i, s in enumerate((-1, 1)))
    d = "M-22 -12C-32 -30 -25 -62 -17 -92L17 -92C25 -62 32 -30 22 -12C12 -4 -12 -4 -22 -12Z"
    st = P("M-36 -30Q-24 -32 -18 -28M-34 -46Q-24 -46 -17 -42M36 -30Q24 -32 18 -28M34 -46Q24 -46 17 -42", "none", c["stripe"], 5) if c["stripe"] else ""
    belly = E(0, -44, 13, 34, c["white"] or c["light"], f'opacity="{1 if c["white"] else .3}"')
    b += shape(name, d, patches(name, ((-22, -60, 14, 20, "#37303f"), (24, -30, 14, 20, "#ee943f"))) + st + belly)
    return b + head(name, 0, -106, **h) + "".join(leg(name, s * 19, -80, *arms[i], 30, 30, 12.5, foot=90) for i, s in enumerate((-1, 1)))


def walker(name, **h):
    """a walking cat for CSS: eight pictures shown in turn. It covers 64 units in .96 s"""
    was, LIVE[0] = LIVE[0], False
    b = "".join(f'<g class="fr" style="--d:{i * .12 - .96:.2f}s">{walk(name, 2 * pi * i / 8, 0, sin(2 * pi * i / 8), **h)}</g>' for i in range(8))
    LIVE[0] = was
    return b


def belly(name, t, **h):
    """on its back, kicking a ball of yarn"""
    c = COATS[name]
    b = tail(name, ((50, -10), (76, -2), (86, -12 - 6 * sin(t * 3)), (98, -4 - 14 * sin(t * 3))))
    k = lambda p: 13 * sin(t * 5 + p)
    b += leg(name, -16, -30, 160 + k(0), 176 + k(1), 16, 14, 11, far=True) + leg(name, 30, -30, 192 + k(2), 168 + k(3), 17, 15, 12, far=True)
    d = "M-46 -8C-50 -34 -22 -42 6 -42C38 -42 58 -32 56 -12C54 1 -44 2 -46 -8Z"
    st = P("M-14 4Q-10 -8 -14 -16M4 4Q8 -8 4 -16M22 4Q26 -8 22 -16M40 2Q44 -10 40 -18", "none", c["stripe"], 5) if c["stripe"] else ""
    b += shape(name, d, patches(name, ((34, -8, 20, 14, "#ee943f"), (-6, -4, 16, 10, "#37303f"))) + st + E(4, -40, 38, 13, c["white"] or c["light"], f'opacity="{.95 if c["white"] else .3}"'))
    b += leg(name, -10, -28, 176 + k(4), 194 + k(5), 17, 14, 12) + leg(name, 38, -28, 200 + k(1.5), 178 + k(2.5), 18, 15, 13)
    return b + head(name, -52, -20, tilt=h.pop("tilt", -58), **h)
