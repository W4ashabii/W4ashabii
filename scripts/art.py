"""Draws the project cards and the link buttons: python scripts/art.py (needs uharfbuzz and fonttools).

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
    "mono": "/usr/share/fonts/noto/NotoSerif-Medium.ttf",
    "bold": "/usr/share/fonts/noto/NotoSerif-Bold.ttf",
}
BG, PANEL, LINE, INK, DIM = "#20120c", "#301b11", "#8f5f26", "#f8e9cb", "#cba87e"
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
    W, H = 580, 250
    cloth = "".join(f'<path d="M{x} 6l7 7-7 7-7-7z" fill="{(RED, GREEN, GOLD)[i % 3]}"/><path d="M{x} 10l3 3-3 3-3-3z" fill="{BG}"/>' for i, x in enumerate(range(24, W - 14, 14)))
    b = [f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="14" fill="{BG}" stroke="{LINE}" stroke-width="1.6"/>', cloth,
         f'<rect class="run" x="1" y="1" width="{W-2}" height="{H-2}" rx="14" fill="none" stroke="{color}" stroke-width="2" pathLength="100" stroke-dasharray="14 86"/>',
         f'<clipPath id="a"><rect x="16" y="26" width="{W-32}" height="118" rx="6"/></clipPath><rect x="16" y="26" width="{W-32}" height="118" rx="6" fill="{PANEL}" stroke="{LINE}" stroke-opacity=".6"/><g clip-path="url(#a)">{art}</g>',
         put("bold", title, 24, 179, 23, color)]
    b += [put("mono", l, 24, 206 + i * 21, 15.5, DIM) for i, l in enumerate(lines)]
    svg(name, W, H, alt or f"{title}: {' '.join(lines)}", "@keyframes run{to{stroke-dashoffset:-100}}.run{animation:run 7s linear infinite}" + css, "".join(b))


def cards():
    # HAL: a claim, the search for its quote, the tick
    art = put("mono", "$ hal study \"does coffee hurt sleep?\"", 36, 53, 16, INK)
    for i, (t, c, m) in enumerate((("quote found in source", GREEN, "M0 -5l4 5l8-10"), ("quote found in source", GREEN, "M0 -5l4 5l8-10"), ("no quote, claim dropped", RED, "M0 -9l9 9M9 -9l-9 9"))):
        y = 80 + i * 25
        art += f'<g class="lp" style="--d:{.4 + i * .8}s"><path transform="translate(38 {y})" d="{m}" fill="none" stroke="{c}" stroke-width="2.6"/>' + put("mono", t, 60, y, 15, c) + "</g>"
    card("hal.svg", "HAL", ["A research agent that runs on your own", "machine and checks its sources. Rust."], BLUE, art,
         "@keyframes lp{0%{opacity:0;transform:translateX(-14px)}6%,85%{opacity:1;transform:none}95%,100%{opacity:0}}.lp{animation:lp 7s infinite both}")
    # vlm-eval: bars trading places (no scores are shown: it is a picture, not a result)
    r, art = random.Random(4), ""
    for i in range(16):
        art += f'<rect class="b" style="--d:-{r.random()*4:.2f}s;animation-duration:{2.6+r.random()*2:.1f}s" x="{34 + i * 32}" y="30" width="20" height="112" rx="4" fill="{[GOLD, RED, BRICK, BLUE][i % 4]}"/>'
    card("vlm-eval.svg", "himalaya-vlm-eval", ["One harness to score any vision model,", "with Nepali documents first. Python."], GOLD, art,
         "@keyframes b{0%,100%{transform:scaleY(.25)}50%{transform:scaleY(.95)}}.b{transform-box:fill-box;transform-origin:50% 100%;animation:b 3s ease-in-out infinite}", "himalaya-vlm-eval: a harness and leaderboard API for vision models, Nepali documents first. The moving bars are decoration, not results.")
    # QwenDB: memory pages being touched
    art = "".join(f'<rect x="{30 + (i % 20) * 13}" y="{38 + i // 20 * 32}" width="10" height="26" rx="2" fill="#4b2e1c"/><rect class="pg" style="--d:-{r.random()*6:.2f}s" x="{30 + (i % 20) * 13}" y="{38 + i // 20 * 32}" width="10" height="26" rx="2" fill="{BRICK}"/>' for i in range(60))
    art += put("mono", "SELECT dept,", 316, 56, 15, INK) + put("mono", "  count(*)", 316, 80, 15, INK) + put("mono", "FROM emp", 316, 104, 15, INK) + f'<rect class="blink" x="{320 + shape("mono", "FROM emp", 15)[1]:.0f}" y="91" width="9" height="17" fill="{BRICK}"/>'
    card("qwendb.svg", "QwenDB", ["A SQL database in C that runs on a CPU", "built into a language model's weights."], BRICK, art,
         "@keyframes pg{0%,70%,100%{opacity:0}78%{opacity:1}}.pg{animation:pg 6s infinite}")
    # speech: a waveform
    art = "".join(f'<rect class="w" style="--d:-{abs(math.sin(i * .55)) * 1.4 + i * .03:.2f}s" x="{30 + i * 9}" y="{85 - (h := 12 + 38 * abs(math.sin(i * .37) * math.cos(i * .11))):.0f}" width="5" height="{2*h:.0f}" rx="2.5" fill="{RED}"/>' for i in range(34))
    art += put("mono", "word error rate", 352, 48, 13, DIM) + put("bold", "0.458", 352, 84, 30, INK) + put("mono", "Whisper turbo,", 352, 108, 13, DIM) + put("mono", "zero-shot: 0.920", 352, 126, 13, DIM)
    card("speech.svg", "Nepali speech to text", ["Which parts of a speech model must be", "trained for Nepali? The encoder, too."], RED, art,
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
    leaf = '<path d="M150 128C70 110 78 40 210 30C232 92 208 134 150 128Z" fill="#4f8a45"/><path d="M96 126Q150 104 206 34M136 106l-24-22M160 88l-18-28M132 109l40 6M160 88l42 4" stroke="#bff3d2" stroke-width="2.4" fill="none"/>'
    spots = "".join(f'<circle cx="{x}" cy="{y}" r="{q}" fill="#5e2f12"/>' for x, y, q in ((172, 66, 7), (186, 82, 5), (165, 82, 4)))
    art = leaf + spots + f'<rect class="fd" x="150" y="48" width="52" height="50" rx="5" fill="none" stroke="{GOLD}" stroke-width="3"/>' + put("mono", "What crop is this, and", 262, 62, 15, INK) + put("mono", "is it sick?", 262, 84, 15, INK) + f'<g class="pulse">' + put("mono", "looking", 262, 114, 15, GOLD) + "</g>"
    card("crops.svg", "Crop disease VLM", ["SmolVLM-256M, tuned on photos of Nepali", "crops. Small enough for modest hardware."], GOLD, art,
         "@keyframes fd{0%{transform:translate(-60px,20px) scale(1.5);opacity:0}25%,85%{transform:none;opacity:1}100%{opacity:0}}.fd{transform-box:fill-box;transform-origin:50% 50%;animation:fd 5s ease-out infinite}")
    for f, label, c in (("b-hf.svg", "Hugging Face", GOLD), ("b-in.svg", "LinkedIn", BLUE)):
        _, w = shape("bold", label, 16)
        W = int(w + 56)
        svg(f, W, 42, label, "", f'<rect x="1" y="1" width="{W-2}" height="40" rx="20" fill="{BG}" stroke="{c}" stroke-width="1.5"/><circle class="pulse" cx="22" cy="21" r="4.5" fill="{c}"/>' + put("bold", label, 38, 26.5, 16, INK))


OUT.mkdir(exist_ok=True)
cards()
