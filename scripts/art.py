"""Draws the project cards and the link buttons: python scripts/art.py (needs uharfbuzz and fonttools).

GitHub plays CSS animation inside an SVG image but loads no fonts for it, so all big text and all
Devanagari is drawn as shapes. Every animation reads --d (its delay) and --t (a preview offset).
"""
import math
import random
import sys
from html import escape
from pathlib import Path

import cats
import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

OUT = Path(__file__).resolve().parent.parent / "assets"
FONTS = {
    "ne": "/usr/share/fonts/noto/NotoSansDevanagari-Medium.ttf",
    "neb": "/usr/share/fonts/noto/NotoSansDevanagari-Bold.ttf",
    "mono": "/usr/share/fonts/noto/NotoSerif-Medium.ttf",
    "bold": "/usr/share/fonts/noto/NotoSerif-Bold.ttf",
}
BG, PANEL, LINE, INK, DIM = "#241521", "#4a2b3d", "#8f5b4c", "#ffeed2", "#dcb6a2"
BLUE, RED, GOLD, GREEN, BRICK = "#82b6dd", "#f06a58", "#f2b440", "#93c56e", "#e88d58"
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


def card(name, title, lines, color, art, css="", alt=""):
    W, H = 580, 262
    b = [f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="16" fill="{BG}" stroke="{LINE}" stroke-width="1.6"/>',
         f'<clipPath id="a"><rect x="14" y="14" width="{W-28}" height="142" rx="10"/></clipPath><rect x="14" y="14" width="{W-28}" height="142" rx="10" fill="url(#pn)"/><g clip-path="url(#a)"><ellipse cx="290" cy="-6" rx="330" ry="120" fill="url(#lamp)"/>{art}</g>',
         put("bold", title, 24, 192, 23, color)]
    b += [put("mono", l, 24, 218 + i * 21, 15.5, DIM) for i, l in enumerate(lines)]
    names = [n for n in cats.COATS if f"f-{n})" in art]
    svg(name, W, H, alt or f"{title}: {' '.join(lines)}", cats.CSS + css, "".join(b), cats.cat_defs(names) + LIGHT)


LIGHT = '<linearGradient id="pn" x2="0" y2="1"><stop stop-color="#4a2b3d"/><stop offset="1" stop-color="#6b3f3d"/></linearGradient><radialGradient id="lamp"><stop stop-color="#ffc878" stop-opacity=".5"/><stop offset="1" stop-color="#ffb060" stop-opacity="0"/></radialGradient>'
FLOOR = '<rect x="0" y="144" width="580" height="14" fill="#8a5233"/><rect x="0" y="144" width="580" height="2" fill="#c98a55"/>'


def at(body, x, y, s, flip=False):
    return f'<g transform="translate({x} {y}) scale({-s if flip else s} {s})">{body}</g>'


def cards():
    # HAL: a cat reads the claims and swats away the one without a source
    art = FLOOR + put("mono", "does coffee hurt sleep?", 34, 48, 16.5, INK)
    for i, (t, c, m) in enumerate((("quote found in source", GREEN, "M0 -5l4 5l8-10"), ("quote found in source", GREEN, "M0 -5l4 5l8-10"), ("no quote for this claim", RED, "M0 -9l9 9M9 -9l-9 9"))):
        y = 78 + i * 26
        art += f'<g class="{"bad" if i == 2 else "ok"}" style="--d:{i * .5}s"><rect x="30" y="{y-17}" width="236" height="22" rx="6" fill="#2a1826" fill-opacity=".55"/><path transform="translate(40 {y})" d="{m}" fill="none" stroke="{c}" stroke-width="2.6"/>' + put("mono", t, 60, y, 15, c) + "</g>"
    c = "tux"
    art += at(cats.sit(c, 0, look=(.75, .35), wide=.85, arm=(0, 0)).replace(cats.leg(c, 14, -56, 0, 0, 22, 22, 14, foot=70), ""), 410, 146, .8, True)
    art += f'<g transform="translate(399 101) scale(-.8 .8)"><g class="paw">{cats.leg(c, 0, 0, 74, 88, 34, 34, 15, foot=70)}</g></g>'
    art += at(cats.curl("brown"), 510, 146, .62)
    card("hal.svg", "HAL", ["A research agent that runs on your own", "machine and checks its sources. Rust."], BLUE, art,
         "@keyframes ok{0%{opacity:0;transform:translateX(-14px)}6%,92%{opacity:1;transform:none}98%,100%{opacity:0}}.ok{animation:ok 7s infinite both}"
         "@keyframes bad{0%,12%{opacity:0;transform:translateX(-14px)}18%,49%{opacity:1;transform:none}52%{opacity:1;transform:translate(-14px,0) rotate(-3deg)}66%{opacity:1;transform:translate(-90px,90px) rotate(-50deg)}67%,100%{opacity:0;transform:translate(-90px,90px) rotate(-50deg)}}.bad{transform-origin:150px 126px;animation:bad 7s ease-in infinite both}"
         "@keyframes paw{0%,40%,62%,100%{transform:rotate(-50deg)}46%{transform:rotate(-105deg)}50%,54%{transform:rotate(0)}}.paw{animation:paw 7s ease-in-out infinite}",
         "HAL: a research agent that runs on your own machine and checks its sources. A cat swats away the claim that has no quote.")

    # vlm-eval: a bar chart of long cats (decoration, not results)
    art = FLOOR
    for i, (n, h) in enumerate((("orange", 70), ("black", 48), ("calico", 86), ("grey", 60), ("siam", 40), ("white", 78), ("brown", 54), ("tux", 66))):
        x, co = 58 + i * 66, cats.COATS[n]
        st = "".join(f'<path d="M-19 {-12 - q * 15}h11M19 {-12 - q * 15}h-11" stroke="{co["stripe"]}" stroke-width="4" stroke-linecap="round"/>' for q in range(h // 15)) if co["stripe"] else ""
        if n == "calico":
            st = '<ellipse cx="-14" cy="-52" rx="11" ry="15" fill="#37303f"/><ellipse cx="14" cy="-24" rx="10" ry="15" fill="#ee943f"/>'
        bib = f'<rect x="-8" y="{-h}" width="16" height="{h * .7:.0f}" rx="8" fill="{co["white"]}"/>' if co["white"] else ""
        art += (f'<g transform="translate({x} 146)"><g transform="translate(18 -8) scale(.7)">{cats.tail(n, ((0, 0), (22, 4), (24, -14), (18, -26)), 11)}</g>'
                f'<g class="bd" style="--d:-{i * .83:.2f}s"><rect x="-20" y="{-h - 12}" width="40" height="{h + 12}" rx="15" fill="url(#f-{n})"/><g>{st}{bib}</g></g>'
                f'<ellipse cx="-9" cy="-3" rx="9" ry="5" fill="{co["white"] or co["paw"]}"/><ellipse cx="9" cy="-3" rx="9" ry="5" fill="{co["white"] or co["paw"]}"/>'
                f'<g class="up" style="--d:-{i * .83:.2f}s;--h:{h * .42:.0f}px">{cats.head(n, 0, -h - 12, (0, .1), size=.62)}</g></g>')
    card("vlm-eval.svg", "himalaya-vlm-eval", ["One harness to score any vision model,", "with Nepali documents first. Python."], GOLD, art,
         "@keyframes bd{0%,100%{transform:scaleY(1)}50%{transform:scaleY(.58)}}.bd{animation:bd 5s ease-in-out infinite}@keyframes up{0%,100%{transform:none}50%{transform:translateY(var(--h))}}.up{animation:up 5s ease-in-out infinite}",
         "himalaya-vlm-eval: a harness and leaderboard API for vision models, Nepali documents first. The bar chart is made of long cats; it is decoration, not results.")

    # QwenDB: rows are boxes, and some boxes hold a cat
    art = '<clipPath id="fl"><rect x="-60" y="-140" width="120" height="136"/></clipPath>' + FLOOR + put("mono", "SELECT cat FROM boxes WHERE cat IS NOT NULL;", 34, 44, 16.5, INK) + f'<rect class="blink" x="{38 + shape("mono", "SELECT cat FROM boxes WHERE cat IS NOT NULL;", 16.5)[1]:.0f}" y="30" width="9" height="17" fill="{BRICK}"/>'
    for i, n in enumerate(("grey", None, "orange", "siam", None, "black")):
        x = 70 + i * 88
        art += f'<g transform="translate({x} 146)"><path d="M-34 -40H34V-32H-34Z" fill="#5f3a22"/>'
        if n:
            art += f'<g clip-path="url(#fl)"><g class="pop" style="--d:{i * .55:.2f}s">{cats.head(n, 0, -46, (0, -.1), size=.62)}</g></g>'
        art += '<path d="M-36 -38H36L32 0H-32Z" fill="#c98f58"/><path d="M-36 -38L-45 -27L-38 -23L-31 -35ZM36 -38L45 -27L38 -23L31 -35Z" fill="#e0a870"/><path d="M0 -38V0" stroke="#a8703f" stroke-width="2.4"/>'
        if n:
            co = cats.COATS[n]
            art += f'<g class="pop" style="--d:{i * .55:.2f}s">' + "".join(f'<ellipse cx="{s * 14}" cy="-37" rx="6.5" ry="4.6" fill="{co["white"] or co["paw"]}"/>' for s in (-1, 1)) + "</g>"
        art += "</g>"
    card("qwendb.svg", "QwenDB", ["A SQL database in C that runs on a CPU", "built into a language model's weights."], BRICK, art,
         "@keyframes pop{0%,8%,94%,100%{transform:translateY(60px);opacity:0}9%{opacity:1}17%{transform:translateY(-6px)}22%,86%{transform:none;opacity:1}93%{opacity:1}}.pop{animation:pop 8s ease-in-out infinite both}",
         "QwenDB: a SQL database in C that runs on a CPU built into a language model's weights. Cats pop out of the boxes that are not null.")

    # speech: a meow becomes a wave becomes text
    art = FLOOR + at(cats.sit("white", 0, mood="meow", look=(.55, -.1)), 78, 146, .78)
    art += "".join(f'<rect class="w" style="--d:{i * .06 - 3:.2f}s" x="{134 + i * 8}" y="{80 - (h := 6 + 34 * abs(math.sin(i * .42)) * math.sin(math.pi * (i + 1) / 21)):.0f}" width="4.6" height="{2*h:.0f}" rx="2.3" fill="{RED}"/>' for i in range(20))
    art += '<g class="say">' + put("neb", "म्याउ!", 300, 92, 32, INK) + "</g>"
    art += put("mono", "word error rate", 416, 46, 14, DIM) + put("bold", "0.458", 416, 82, 31, INK) + put("mono", "Whisper turbo,", 416, 106, 14, DIM) + put("mono", "zero-shot: 0.920", 416, 125, 14, DIM)
    card("speech.svg", "Nepali speech to text", ["Which parts of a speech model must be", "trained for Nepali? The encoder, too."], RED, art,
         "@keyframes w{0%,55%,100%{transform:scaleY(.12);opacity:.35}20%,35%{transform:scaleY(1);opacity:1}}.w{transform-box:fill-box;transform-origin:50% 50%;animation:w 3s ease-in-out infinite}@keyframes say{0%,38%{opacity:0;transform:scale(.6)}50%,88%{opacity:1;transform:none}100%{opacity:0}}.say{transform-origin:330px 84px;animation:say 3s ease-out infinite}",
         "Nepali speech to text: fine-tuning all of Cohere Transcribe 2 Nano gives a word error rate of 0.458 on FLEURS Nepali, against 0.920 for Whisper large-v3-turbo without tuning. A cat says myau and it is written down.")

    # word splitter: a cat squeezes into the word and pushes it apart
    a, wa = shape("neb", "विद्यालय", 50)
    c, wc = shape("neb", "मा", 50)
    x0 = 290 - (wa + wc) / 2
    tile = lambda x, w, d, col, cls: f'<g class="{cls}"><rect x="{x-12:.0f}" y="62" width="{w+18:.0f}" height="82" rx="9" fill="#2a1826"/><rect x="{x-12:.0f}" y="62" width="{w+18:.0f}" height="82" rx="9" fill="{col}" fill-opacity=".16" stroke="{col}" stroke-width="2"/><path transform="translate({x-3:.0f} 119)" d="{d}" fill="{INK if cls == "l" else GOLD}"/></g>'
    m = x0 + wa
    art = FLOOR + f'<g class="mid">{at(cats.sit("orange", 0, look=(0, .1)), f"{m:.0f}", 146, .72)}</g>' + tile(x0, wa, a, GREEN, "l") + tile(x0 + wa + 6, wc, c, GOLD, "rr")
    art += at(cats.loaf("siam", 0, look=(.8, -.1)), 82, 146, .62, True)
    card("morphology.svg", "Nepali word splitter", ["ByT5-small, tuned to split Nepali words", "into their smallest meaningful parts."], GREEN, art,
         "@keyframes l{0%,22%,92%,100%{transform:none}36%,80%{transform:translateX(-46px)}}@keyframes rr{0%,22%,92%,100%{transform:none}36%,80%{transform:translateX(46px)}}@keyframes mid{0%,12%,97%,100%{transform:translateY(95px)}26%,86%{transform:none}}.l{animation:l 6s ease-in-out infinite}.rr{animation:rr 6s ease-in-out infinite}.mid{animation:mid 6s ease-in-out infinite}",
         "Nepali word splitter: ByT5-small tuned to split Nepali words into their smallest meaningful parts. A cat pushes a word apart into its two parts.")

    # crops: a cat inspects a sick leaf
    leaf = '<path d="M150 128C70 110 78 40 210 30C232 92 208 134 150 128Z" fill="#5a9a4c"/><path d="M150 128C100 118 90 76 210 30" fill="none"/><path d="M96 134Q150 104 206 34M136 106l-24-22M160 88l-18-28M132 109l40 6M160 88l42 4" stroke="#cdeeb4" stroke-width="2.4" fill="none" stroke-linecap="round"/>'
    spots = "".join(f'<circle cx="{x}" cy="{y}" r="{q}" fill="#6b3a16"/>' for x, y, q in ((172, 66, 7), (186, 82, 5), (165, 82, 4)))
    art = FLOOR + f'<g transform="translate(120 12)"><path d="M98 132V140" stroke="#5a9a4c" stroke-width="6"/>{leaf}{spots}<rect class="fd" x="150" y="48" width="52" height="50" rx="5" fill="none" stroke="{GOLD}" stroke-width="3"/></g>'
    art += at(cats.sit("grey", 0, look=(.8, 0), wide=.9), 122, 146, .78)
    art += put("mono", "What crop is this, and", 372, 62, 16, INK) + put("mono", "is it sick?", 372, 84, 16, INK) + '<g class="pulse">' + put("mono", "sniffing", 372, 114, 16, GOLD) + "</g>"
    card("crops.svg", "Crop disease VLM", ["SmolVLM-256M, tuned on photos of Nepali", "crops. Small enough for modest hardware."], GOLD, art,
         "@keyframes fd{0%{transform:translate(-60px,20px) scale(1.5);opacity:0}25%,85%{transform:none;opacity:1}100%{opacity:0}}.fd{transform-box:fill-box;transform-origin:50% 50%;animation:fd 5s ease-out infinite}",
         "Crop disease VLM: SmolVLM-256M tuned on photos of Nepali crops. A cat inspects a sick leaf.")

    # buttons are cats too: ears, paws and a tail
    for f, label, n in (("b-hf.svg", "Hugging Face", "orange"), ("b-in.svg", "LinkedIn", "grey")):
        _, w = shape("bold", label, 17)
        W, co = int(w + 74), cats.COATS[n]
        ears = "".join(f'<g transform="translate({x} 24)"><path d="M-13 6L-9 -17Q-6 -21 -2 -17L15 2Z" fill="{co["base"]}"/><path d="M-8 2L-6 -11L6 1Z" fill="{co["ear"]}"/></g>' for x in (30,)) + f'<g transform="translate({W - 48} 24) scale(-1 1)"><path d="M-13 6L-9 -17Q-6 -21 -2 -17L15 2Z" fill="{co["base"]}"/><path d="M-8 2L-6 -11L6 1Z" fill="{co["ear"]}"/></g>'
        t = cats.tail(n, ((W - 26, 46), (W - 2, 50), (W - 4, 30), (W - 10, 18)), 9)
        paws = "".join(f'<ellipse cx="{x}" cy="60" rx="10" ry="6" fill="{co["white"]}"/><path d="M{x-3} 60v4M{x+3} 60v4" stroke="{co["shade"]}" stroke-width="1.2"/>' for x in (44, W - 62))
        svg(f, W, 68, label, cats.CSS, f'{t}{ears}<rect x="8" y="20" width="{W-28}" height="40" rx="20" fill="{co["base"]}"/><rect x="11" y="23" width="{W-34}" height="34" rx="17" fill="{BG}"/>' + put("bold", label, 8 + (W - 28) / 2, 46, 17, INK, "middle") + paws)


OUT.mkdir(exist_ok=True)
cats.LIVE[0] = True
cards()
