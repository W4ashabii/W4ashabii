"""Draws the hero and the project cards: python scripts/art.py (needs uharfbuzz and fonttools).

GitHub plays CSS animation inside an SVG image but loads no fonts for it, so all big text and all
Devanagari is drawn as shapes. Every animation reads --d (its delay) and --t (a preview offset).
"""
import math
import random
import sys
from html import escape
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

OUT = Path(__file__).resolve().parent.parent / "assets"
FONTS = {
    "ne": "/usr/share/fonts/noto/NotoSansDevanagari-Medium.ttf",
    "neb": "/usr/share/fonts/noto/NotoSansDevanagari-Bold.ttf",
    "mono": "/usr/share/fonts/TTF/JetBrainsMonoNerdFontMono-Medium.ttf",
    "bold": "/usr/share/fonts/TTF/JetBrainsMonoNerdFontMono-ExtraBold.ttf",
}
BG, PANEL, LINE, INK, DIM = "#070d1c", "#0c1630", "#22365f", "#eaf2ff", "#8ea6cf"
CYAN, PINK, GOLD, GREEN, VIOLET = "#3fe0e8", "#ff5fa2", "#ffc857", "#5ee59a", "#9b7bff"
_cache = {}


def _font(name):
    if name not in _cache:
        data = Path(FONTS[name]).read_bytes()
        tt = TTFont(FONTS[name])
        _cache[name] = (hb.Font(hb.Face(data)), tt.getGlyphSet(), tt.getGlyphOrder(), tt["head"].unitsPerEm)
    return _cache[name]


def shape(name, text, size):
    font, glyphs, order, upem = _font(name)
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf, {"liga": False, "calt": False} if name in ("mono", "bold") else {})
    k, x, d = size / upem, 0.0, []
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        glyphs[order[info.codepoint]].draw(TransformPen(pen, (k, 0, 0, -k, x + pos.x_offset * k, -pos.y_offset * k)))
        d.append(pen.getCommands())
        x += pos.x_advance * k
    return "".join(d), x


def put(name, text, x, y, size, fill=INK, anchor="start", extra=""):
    d, w = shape(name, text, size)
    x -= {"start": 0, "middle": w / 2, "end": w}[anchor]
    return f'<path transform="translate({x:.1f} {y:.1f})" d="{d}" fill="{fill}" {extra}/>'


BASE = """*{animation-delay:calc(var(--d,0s) - var(--t,0s))!important}
@keyframes in{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
@keyframes blink{0%,49%{opacity:1}50%,100%{opacity:0}}
@keyframes pulse{0%,100%{opacity:.35}50%{opacity:1}}
.in{animation:in .7s cubic-bezier(.2,.8,.2,1) both}.blink{animation:blink 1.1s infinite}.pulse{animation:pulse 2.4s ease-in-out infinite}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}"""


def svg(name, w, h, title, css, body, defs=""):
    t = f"svg{{--t:{sys.argv[1]}s}}*{{animation-play-state:paused!important}}" if len(sys.argv) > 1 else ""
    out = OUT if not t else OUT.parent.parent / "preview"
    out.mkdir(exist_ok=True)
    (out / name).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">'
        f"<title>{escape(title)}</title><style>{BASE}{css}{t}</style><defs>{defs}</defs>{body}</svg>\n")


def ridge(seed, w, base, amp, step, top):
    r, pts, x = random.Random(seed), [], -60.0
    while x < w + 120:
        peak = base - amp * (0.55 + 0.45 * r.random()) * (0.7 + 0.3 * math.sin(x / 170 + seed))
        pts += [(x, base - amp * 0.12 * r.random()), (x + step * (0.4 + 0.2 * r.random()), peak)]
        x += step
    return pts, "M" + "L".join(f"{a:.0f} {b:.0f}" for a, b in pts) + f"L{w + 160} {top}L-80 {top}Z"


def hero():
    W, H = 1200, 600
    r = random.Random(7)
    css = """
@keyframes tw{0%,100%{opacity:.15}50%{opacity:1}}.s{animation:tw 3s infinite}
@keyframes au{0%,100%{transform:translateX(-60px) skewX(-8deg);opacity:.35}50%{transform:translateX(80px) skewX(10deg);opacity:.75}}.au{animation:au 11s ease-in-out infinite}
@keyframes dr{from{transform:translateX(0)}to{transform:translateX(-24px)}}.dr{animation:dr 9s ease-in-out infinite alternate}
@keyframes sn{from{transform:translate(0,-20px)}to{transform:translate(-50px,560px)}}.sn{animation:sn 9s linear infinite}
@keyframes role{0%{opacity:0;transform:translateY(16px)}3%,22%{opacity:1;transform:none}25%,100%{opacity:0;transform:translateY(-16px)}}.role{opacity:0;animation:role 12s infinite}
@keyframes scan{0%,4%{transform:translateY(0);opacity:0}7%{opacity:1}55%{transform:translateY(262px);opacity:1}59%,100%{transform:translateY(262px);opacity:0}}.scan{animation:scan 10s linear infinite}
@keyframes bx{0%,6%{opacity:0}9%,90%{opacity:1}96%,100%{opacity:0}}.bx{animation:bx 10s infinite both}
@keyframes fl{0%,100%{transform:translateY(0)}50%{transform:translateY(-7px)}}.fl{animation:fl 6s ease-in-out infinite}
@keyframes sheen{0%,60%{transform:translateX(-300px)}100%{transform:translateX(900px)}}.sheen{animation:sheen 6s ease-in-out infinite}
@keyframes ty{from{transform:translateX(0)}to{transform:translateX(560px)}}.ty{animation:ty 1.5s steps(9) both}
"""
    defs = (
        f'<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#060a1a"/><stop offset=".55" stop-color="#10204a"/><stop offset="1" stop-color="#2a3f7d"/></linearGradient>'
        f'<linearGradient id="nm" x1="0" x2="1"><stop stop-color="{CYAN}"/><stop offset=".55" stop-color="{VIOLET}"/><stop offset="1" stop-color="{PINK}"/></linearGradient>'
        f'<linearGradient id="bm" x1="0" y1="0" x2="0" y2="1"><stop stop-color="{CYAN}" stop-opacity="0"/><stop offset="1" stop-color="{CYAN}" stop-opacity=".45"/></linearGradient>'
        f'<linearGradient id="sh" x1="0" x2="1"><stop stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".75"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
        '<filter id="bl" x="-30%" y="-80%" width="160%" height="300%"><feGaussianBlur stdDeviation="26"/></filter><clipPath id="win"><rect width="1200" height="600" rx="16"/></clipPath>'
    )
    b = ['<g clip-path="url(#win)"><rect width="1200" height="600" fill="url(#sky)"/>']
    for i in range(70):
        b.append(f'<circle class="s" style="--d:-{r.random()*3:.1f}s" cx="{r.randrange(1200)}" cy="{r.randrange(50, 380)}" r="{r.choice([.8, 1, 1.4])}" fill="#fff"/>')
    b.append(f'<g filter="url(#bl)"><path class="au" d="M60 230Q330 70 620 190T1180 110V200Q900 220 640 280T60 320Z" fill="{GREEN}" opacity=".4"/><path class="au" style="--d:-5s" d="M200 170Q500 60 760 150T1240 80V150Q960 190 740 220T200 250Z" fill="{VIOLET}" opacity=".5"/></g>')
    for seed, base, amp, step, col, snow in ((3, 560, 250, 210, "#24376e", True), (5, 590, 170, 160, "#152550", False), (9, 620, 110, 120, "#0a1430", False)):
        pts, d = ridge(seed, W, base, amp, step, 640)
        b.append(f'<g class="dr" style="animation-duration:{seed*3}s"><path d="{d}" fill="{col}"/>')
        if snow:
            for (ax, ay), (px, py), (cx, cy) in zip(pts[::2], pts[1::2], pts[2::2]):
                if min(ay, cy) - py < 70:
                    continue
                f = 0.3
                l, q = (px + (ax - px) * f, py + (ay - py) * f), (px + (cx - px) * f, py + (cy - py) * f)
                m = [(l[0] + (q[0] - l[0]) * k, max(l[1], q[1]) - 14 + o) for k, o in ((.3, -6), (.5, 8), (.72, -6))]
                b.append(f'<path d="M{px:.0f} {py:.0f}L{l[0]:.0f} {l[1]:.0f}' + "".join(f"L{x:.0f} {y:.0f}" for x, y in m) + f'L{q[0]:.0f} {q[1]:.0f}Z" fill="#dfeaff" opacity=".9"/>')
        b.append("</g>")
    for i in range(34):
        b.append(f'<circle class="sn" style="--d:-{r.random()*9:.1f}s;animation-duration:{7+r.random()*6:.1f}s" cx="{r.randrange(1260)}" cy="40" r="{1+r.random()*1.6:.1f}" fill="#fff" opacity=".7"/>')
    # browser bar
    b.append(f'<rect width="1200" height="46" fill="#0a1126"/><path d="M0 46H1200" stroke="{LINE}"/>')
    for x, c in ((26, "#ff5f57"), (48, "#febc2e"), (70, "#28c840")):
        b.append(f'<circle cx="{x}" cy="23" r="6.5" fill="{c}"/>')
    b.append(f'<rect x="330" y="10" width="540" height="26" rx="13" fill="#141f3f"/>' + put("mono", "github.com/W4ashabii", 600, 28, 13, DIM, "middle"))
    # left: name and roles
    b.append('<g class="in" style="--d:.1s">' + put("neb", "नमस्ते", 64, 152, 34, GOLD) + put("mono", "I'm", 160, 152, 24, INK) + "</g>")
    for i, word in enumerate(("Siddhant", "Bhattarai")):
        d, w = shape("bold", word, 74)
        y = 236 + i * 78
        b.append(f'<clipPath id="n{i}"><path transform="translate(60 {y})" d="{d}"/></clipPath><g class="in" style="--d:{.3 + i * .2}s"><path transform="translate(60 {y})" d="{d}" fill="url(#nm)"/>'
                 f'<g clip-path="url(#n{i})"><rect class="sheen" style="--d:{1.5 + i * .15}s" x="0" y="{y - 70}" width="140" height="100" fill="url(#sh)"/></g></g>')
    for i, (role, c) in enumerate((("teaching machines to read Nepali", CYAN), ("vision R&D at HimalayaAI", GREEN), ("OCR, vision-language models, speech", PINK), ("small models, honest benchmarks", GOLD))):
        b.append(f'<g class="role" style="--d:{.9 + i * 3}s">' + put("mono", "> " + role, 64, 366, 20.5, c) + "</g>")
    # right: a page being read
    b.append('<g class="fl"><rect x="664" y="86" width="472" height="372" rx="14" fill="#091127" opacity=".93" stroke="#2c447a"/>')
    b.append(f'<rect x="686" y="108" width="208" height="306" rx="5" fill="#f4eedd"/>')
    words = [["नेपाल", "सरकार"], ["काठमाडौं"], ["नागरिकता", "प्रमाण"], ["मिति", "२०८२"], ["जिल्ला", "कास्की"]]
    read = ["नेपाल सरकार", "काठमाडौं", "नागरिकता प्रमाण", "मिति २०८२", "जिल्ला कास्की"]
    n = 0
    for i, row in enumerate(words):
        y, x = 150 + i * 54, 702
        delay = 0.35 + i * 1.02
        for w_ in row:
            d, w = shape("neb", w_, 21)
            b.append(f'<path transform="translate({x} {y})" d="{d}" fill="#29211a"/><rect class="bx" style="--d:{delay + .12 * n % .3:.2f}s" x="{x - 4}" y="{y - 23}" width="{w + 8:.0f}" height="33" rx="4" fill="{CYAN}" fill-opacity=".13" stroke="#0aa3b5" stroke-width="2"/>')
            x += w + 16
            n += 1
        b.append(f'<g class="bx" style="--d:{delay + .35:.2f}s">' + put("mono", f"{i + 1}", 916, y, 13, "#4c659a") + put("ne", read[i], 940, y, 19, INK) + f'<path d="M1106 {y - 7}l5 5l9-11" fill="none" stroke="{GREEN}" stroke-width="2.6"/></g>')
    b.append(f'<g class="scan"><rect x="686" y="78" width="208" height="52" fill="url(#bm)"/><rect x="680" y="128" width="220" height="3" rx="1.5" fill="{CYAN}"/></g>')
    b.append(put("mono", "image", 790, 440, 13, DIM, "middle") + put("mono", "text", 1010, 440, 13, DIM, "middle") + "</g></g>")
    svg("hero.svg", W, H, "Siddhant Bhattarai. Vision R&D at HimalayaAI. An animation of a Nepali document being read by OCR, in front of the Himalaya.", css, "".join(b), defs)


def card(name, title, lines, color, art, css="", alt=""):
    W, H = 580, 250
    b = [f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="14" fill="{BG}" stroke="{LINE}"/>',
         f'<rect class="run" x="1" y="1" width="{W-2}" height="{H-2}" rx="14" fill="none" stroke="{color}" stroke-width="2" pathLength="100" stroke-dasharray="14 86"/>',
         f'<clipPath id="a"><rect x="16" y="16" width="{W-32}" height="126" rx="9"/></clipPath><rect x="16" y="16" width="{W-32}" height="126" rx="9" fill="{PANEL}"/><g clip-path="url(#a)">{art}</g>',
         put("bold", title, 24, 180, 22, color)]
    b += [put("mono", l, 24, 206 + i * 21, 14, DIM) for i, l in enumerate(lines)]
    svg(name, W, H, alt or f"{title}: {' '.join(lines)}", "@keyframes run{to{stroke-dashoffset:-100}}.run{animation:run 7s linear infinite}" + css, "".join(b))


def cards():
    # HAL: a claim, the search for its quote, the tick
    art = put("mono", "$ hal study \"does coffee hurt sleep?\"", 36, 48, 15, INK)
    for i, (t, c, m) in enumerate((("quote found in source", GREEN, "M0 -5l4 5l8-10"), ("quote found in source", GREEN, "M0 -5l4 5l8-10"), ("no quote, claim dropped", PINK, "M0 -9l9 9M9 -9l-9 9"))):
        y = 76 + i * 25
        art += f'<g class="lp" style="--d:{.4 + i * .8}s"><path transform="translate(38 {y})" d="{m}" fill="none" stroke="{c}" stroke-width="2.6"/>' + put("mono", t, 60, y, 15, c) + "</g>"
    card("hal.svg", "HAL", ["A research agent that runs on your own", "machine and checks its sources. Rust."], CYAN, art,
         "@keyframes lp{0%{opacity:0;transform:translateX(-14px)}6%,85%{opacity:1;transform:none}95%,100%{opacity:0}}.lp{animation:lp 7s infinite both}")
    # vlm-eval: bars trading places (no scores are shown: it is a picture, not a result)
    r, art = random.Random(4), ""
    for i in range(16):
        art += f'<rect class="b" style="--d:-{r.random()*4:.2f}s;animation-duration:{2.6+r.random()*2:.1f}s" x="{34 + i * 32}" y="30" width="20" height="112" rx="4" fill="{[GOLD, PINK, VIOLET, CYAN][i % 4]}"/>'
    card("vlm-eval.svg", "himalaya-vlm-eval", ["One harness to score any vision model,", "with Nepali documents first. Python."], GOLD, art,
         "@keyframes b{0%,100%{transform:scaleY(.25)}50%{transform:scaleY(.95)}}.b{transform-box:fill-box;transform-origin:50% 100%;animation:b 3s ease-in-out infinite}", "himalaya-vlm-eval: a harness and leaderboard API for vision models, Nepali documents first. The moving bars are decoration, not results.")
    # QwenDB: memory pages being touched
    art = "".join(f'<rect x="{30 + (i % 20) * 13}" y="{32 + i // 20 * 32}" width="10" height="26" rx="2" fill="#1a2b55"/><rect class="pg" style="--d:-{r.random()*6:.2f}s" x="{30 + (i % 20) * 13}" y="{32 + i // 20 * 32}" width="10" height="26" rx="2" fill="{VIOLET}"/>' for i in range(60))
    art += put("mono", "SELECT dept,", 316, 56, 15, INK) + put("mono", "  count(*)", 316, 80, 15, INK) + put("mono", "FROM emp", 316, 104, 15, INK) + f'<rect class="blink" x="392" y="91" width="9" height="17" fill="{VIOLET}"/>'
    card("qwendb.svg", "QwenDB", ["A SQL database in C that runs on a CPU", "built into a language model's weights."], VIOLET, art,
         "@keyframes pg{0%,70%,100%{opacity:0}78%{opacity:1}}.pg{animation:pg 6s infinite}")
    # speech: a waveform
    art = "".join(f'<rect class="w" style="--d:-{abs(math.sin(i * .55)) * 1.4 + i * .03:.2f}s" x="{30 + i * 9}" y="{79 - (h := 14 + 40 * abs(math.sin(i * .37) * math.cos(i * .11))):.0f}" width="5" height="{2*h:.0f}" rx="2.5" fill="{PINK}"/>' for i in range(34))
    art += put("mono", "word error rate", 352, 48, 13, DIM) + put("bold", "0.458", 352, 84, 30, INK) + put("mono", "Whisper turbo,", 352, 108, 13, DIM) + put("mono", "zero-shot: 0.920", 352, 126, 13, DIM)
    card("speech.svg", "Nepali speech to text", ["Which parts of a speech model must be", "trained for Nepali? The encoder, too."], PINK, art,
         "@keyframes w{0%,100%{transform:scaleY(.25)}50%{transform:scaleY(1)}}.w{transform-box:fill-box;transform-origin:50% 50%;animation:w 1.5s ease-in-out infinite}", "Nepali speech to text: fine-tuning all of Cohere Transcribe 2 Nano gives a word error rate of 0.458 on FLEURS Nepali, against 0.920 for Whisper large-v3-turbo without tuning.")
    # morphology: a word coming apart
    a, wa = shape("neb", "नेपाली", 46)
    c, wc = shape("neb", "हरू", 46)
    x0 = 290 - (wa + wc) / 2
    art = (f'<g class="l"><rect x="{x0-10:.0f}" y="42" width="{wa+14:.0f}" height="70" rx="8" fill="{GREEN}" fill-opacity=".14"/><path transform="translate({x0:.0f} 94)" d="{a}" fill="{INK}"/></g>'
           f'<g class="rr"><rect x="{x0+wa-4:.0f}" y="42" width="{wc+14:.0f}" height="70" rx="8" fill="{GOLD}" fill-opacity=".16"/><path transform="translate({x0+wa:.0f} 94)" d="{c}" fill="{GOLD}"/></g>'
           + '<g class="pl">' + put("bold", "+", x0 + wa, 92, 30, GREEN, "middle") + "</g>")
    card("morphology.svg", "Nepali word splitter", ["ByT5-small, tuned to split Nepali words", "into their smallest meaningful parts."], GREEN, art,
         "@keyframes l{0%,20%,95%,100%{transform:none}35%,80%{transform:translateX(-26px)}}@keyframes rr{0%,20%,95%,100%{transform:none}35%,80%{transform:translateX(26px)}}@keyframes pl{0%,28%,88%,100%{opacity:0}38%,80%{opacity:1}}.l{animation:l 5s ease-in-out infinite}.rr{animation:rr 5s ease-in-out infinite}.pl{animation:pl 5s infinite}")
    # crops: a leaf being looked at
    leaf = '<path d="M150 128C70 110 78 40 210 30C232 92 208 134 150 128Z" fill="#2f9e5b"/><path d="M96 126Q150 104 206 34M136 106l-24-22M160 88l-18-28M132 109l40 6M160 88l42 4" stroke="#bff3d2" stroke-width="2.4" fill="none"/>'
    spots = "".join(f'<circle cx="{x}" cy="{y}" r="{q}" fill="#8a5a22"/>' for x, y, q in ((172, 66, 7), (186, 82, 5), (165, 82, 4)))
    art = leaf + spots + f'<rect class="fd" x="150" y="48" width="52" height="50" rx="5" fill="none" stroke="{GOLD}" stroke-width="3"/>' + put("mono", "What crop is this, and", 262, 62, 15, INK) + put("mono", "is it sick?", 262, 84, 15, INK) + f'<g class="pulse">' + put("mono", "looking", 262, 114, 15, GOLD) + "</g>"
    card("crops.svg", "Crop disease VLM", ["SmolVLM-256M, tuned on photos of Nepali", "crops. Small enough for modest hardware."], GOLD, art,
         "@keyframes fd{0%{transform:translate(-60px,20px) scale(1.5);opacity:0}25%,85%{transform:none;opacity:1}100%{opacity:0}}.fd{transform-box:fill-box;transform-origin:50% 50%;animation:fd 5s ease-out infinite}")
    for f, label, c in (("b-hf.svg", "Hugging Face", GOLD), ("b-in.svg", "LinkedIn", CYAN), ("b-hai.svg", "HimalayaAI", GREEN)):
        _, w = shape("bold", label, 16)
        W = int(w + 56)
        svg(f, W, 42, label, "", f'<rect x="1" y="1" width="{W-2}" height="40" rx="20" fill="{BG}" stroke="{c}" stroke-width="1.5"/><circle class="pulse" cx="22" cy="21" r="4.5" fill="{c}"/>' + put("bold", label, 38, 26.5, 16, INK))


OUT.mkdir(exist_ok=True)
hero()
cards()
