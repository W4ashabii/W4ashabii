"""Draws the commit skyline and the commit log from public GitHub data (standard library only).

GITHUB_TOKEN must be set. Only public repositories are ever named.
"""
import json
import os
import sys
import urllib.request
from datetime import date
from html import escape
from pathlib import Path

import cats

USER = "W4ashabii"
OUT = Path(__file__).resolve().parent.parent / "assets"
BG, LINE, INK, DIM, BLUE, RED, GOLD, GREEN = "#241521", "#8f5b4c", "#ffeed2", "#dcb6a2", "#82b6dd", "#f06a58", "#f2b440", "#93c56e"
FONT = "'Noto Serif',Georgia,'Times New Roman','DejaVu Serif',serif"
CSS = """*{animation-delay:calc(var(--d,0s) - var(--t,0s))!important}text{font-family:%s}
@keyframes in{from{opacity:0;transform:translateX(-12px)}to{opacity:1;transform:none}}.in{animation:in .5s ease-out both}
@keyframes blink{0%%,49%%{opacity:1}50%%,100%%{opacity:0}}.blink{animation:blink 1.1s infinite}
@keyframes up{from{transform:scaleY(0)}to{transform:scaleY(1)}}.up{animation:up .9s cubic-bezier(.2,1.3,.4,1) both}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}""" % FONT + cats.CSS + """
@keyframes stroll{from{transform:translateX(-90px)}to{transform:translateX(1290px)}}.stroll{animation:stroll 34s linear infinite}@keyframes tw{0%,100%{opacity:.25}50%{opacity:1}}.tw{animation:tw 3s ease-in-out infinite}@keyframes zz{0%{opacity:0;transform:none}40%{opacity:.9}100%{opacity:0;transform:translate(12px,-26px)}}.zz{animation:zz 3.6s linear infinite}"""


def api(path, body=None):
    req = urllib.request.Request("https://api.github.com/" + path, json.dumps(body).encode() if body else None, {
        "Authorization": "Bearer " + os.environ["GITHUB_TOKEN"], "Accept": "application/vnd.github+json", "User-Agent": "profile-readme"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def save(name, w, h, title, body, top=0):
    t = f"svg{{--t:{sys.argv[1]}s}}*{{animation-play-state:paused!important}}" if len(sys.argv) > 1 else ""
    out = OUT.parent.parent / "preview" if t else OUT
    out.mkdir(exist_ok=True)
    (out / name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img"><title>{escape(title)}</title><style>{CSS}{t}</style>'
                            f'<defs>{cats.cat_defs([n for n in cats.COATS if f"f-{n})" in body])}<linearGradient id="nt" x2="0" y2="1"><stop stop-color="#1b1838"/><stop offset=".75" stop-color="#3d2744"/><stop offset="1" stop-color="#5a3440"/></linearGradient><radialGradient id="gl"><stop stop-color="#ffd9a0" stop-opacity=".5"/><stop offset="1" stop-color="#ffb060" stop-opacity="0"/></radialGradient></defs>'
                            f'<rect x="1" y="{1 + top}" width="{w-2}" height="{h-2-top}" rx="16" fill="{"url(#nt)" if name == "skyline.svg" else BG}" stroke="{LINE}" stroke-width="1.6"/>{body}</svg>\n')


def text(x, y, s, size=16, fill=INK, bold=False, extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}"{" font-weight=\"700\"" if bold else ""} {extra}>{escape(s)}</text>'


def skyline():
    q = 'query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount weekday}}}}}}'
    cal = api("graphql", {"query": q, "variables": {"u": USER}})["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    top = max(days, key=lambda d: d["contributionCount"])
    most = max(1, top["contributionCount"])
    run = best = 0
    for d in days:
        run = run + 1 if d["contributionCount"] else 0
        best = max(best, run)
    # colours: brick to marigold, brighter means more; (top, left, right) faces
    shades = [("#4a3350", "#3a2742", "#30203a"), ("#86331f", "#6a271a", "#571f14"), ("#c04a2a", "#9a3920", "#802e19"), ("#ea8a32", "#c16b22", "#a0561a"), ("#ffd76e", "#dfa433", "#b88222")]
    A, B, C, D = 19.0, 2.9, 10.5, 7.4  # a week goes right and down, a day goes left and down
    b = [f'<circle class="tw" style="--d:-{i * .7 % 3:.1f}s" cx="{30 + (i * 397) % 1140}" cy="{104 + (i * 61) % 84}" r="{1 + i % 3 * .4}" fill="#fff"/>' for i in range(34)]
    b.append('<circle cx="1120" cy="190" r="90" fill="url(#gl)"/><circle cx="1120" cy="190" r="27" fill="#fff3d0"/><circle cx="1111" cy="184" r="5" fill="#ead9ae"/><circle cx="1127" cy="199" r="4" fill="#ead9ae"/>')
    spot = {}
    for wi, w in enumerate(cal["weeks"]):
        for d in w["contributionDays"]:
            n, k = d["contributionCount"], d["weekday"]
            x, y = 112 + wi * A - k * C, 206 + wi * B + k * D
            h = 3 + (112 * (n / most) ** 0.6 if n else 0)
            spot[d["date"]] = (x + (A - C) * .43, y - h + (B + D) * .55, wi)
            s = shades[0 if not n else min(4, 1 + int(3.999 * (n / most) ** 0.6))]
            a, bb, c, dd = A * .86, B * .86, C * .86, D * .86
            p = lambda *q: "M" + "L".join(f"{u:.1f} {v:.1f}" for u, v in q) + "Z"
            b.append(f'<g transform="translate({x:.1f} {y:.1f})"><title>{d["date"]}: {n}</title><g{f" class=\"up\" style=\"--d:{.2 + wi * .03:.2f}s;transform-origin:0 {bb + dd:.0f}px\"" if n else ""}>'
                     f'<path d="{p((0, -h), (a, bb - h), (a - c, bb + dd - h), (-c, dd - h))}" fill="{s[0]}"/>'
                     f'<path d="{p((-c, dd - h), (a - c, bb + dd - h), (a - c, bb + dd), (-c, dd))}" fill="{s[1]}"/>'
                     f'<path d="{p((a, bb - h), (a - c, bb + dd - h), (a - c, bb + dd), (a, bb))}" fill="{s[2]}"/></g></g>')
    # cats sit on the tallest days, spread out; one naps on the longest quiet stretch
    quiet, start = (0, 0), None
    for i, d in enumerate(days + [{"contributionCount": 1}]):
        if d["contributionCount"]:
            if start is not None and i - start > quiet[1] - quiet[0]:
                quiet = (start, i)
            start = None
        elif start is None:
            start = i
    nap = spot[days[(quiet[0] + quiet[1]) // 2 // 7 * 7 + 3]["date"]] if quiet[1] - quiet[0] > 13 else None
    picked = []
    for d in sorted(days, key=lambda d: -d["contributionCount"]):
        if d["contributionCount"] and len(picked) < 6 and all(abs(spot[d["date"]][2] - p[2]) > 4 for p in picked) and (not nap or abs(spot[d["date"]][2] - nap[2]) > 5):
            picked.append(spot[d["date"]])
    poses = [lambda: cats.sit("black", look=(-.2, .1), wide=.7), lambda: cats.sit("orange", look=(-.6, .1)), lambda: cats.sitback("grey"), lambda: cats.loaf("calico", look=(-.2, .1)), lambda: cats.sit("white", look=(.3, .1)), lambda: cats.loaf("siam", look=(.1, .1))]
    seats = [(x, y, pose()) for (x, y, _), pose in zip(picked, poses)]
    if nap:
        x, y, _ = nap
        seats.append((x, y + 6, cats.curl("brown") + "".join(f'<text class="zz" style="--d:-{i * 1.2}s" x="-10" y="-66" font-size="22" fill="{INK}">z</text>' for i in range(3))))
    b += [f'<g transform="translate({x:.1f} {y:.1f}) scale(.44)">{c}</g>' for x, y, c in sorted(seats, key=lambda q: q[1])]
    b.append(f'<g class="stroll" style="--d:-9s"><g transform="translate(0 440) scale(.62)">{cats.walker("tux", look=(.4, -.1))}</g></g>')
    nice = lambda s: f"{date.fromisoformat(s).day} {date.fromisoformat(s):%b %Y}"
    b.append(text(40, 52, "A year of contributions", 24, INK, True))
    for i, (big, small, c) in enumerate(((f"{cal['totalContributions']:,}", "contributions", BLUE), (str(most), f"on {nice(top['date'])}", GOLD), (f"{best} days", "longest streak", RED))):
        b.append(f'<g class="in" style="--d:{.6 + i * .25}s">' + text(640 + i * 185, 62, big, 34, c, True) + text(640 + i * 185, 86, small, 14, DIM) + "</g>")
    b.append(text(40, 78, f"{nice(days[0]['date'])} to {nice(days[-1]['date'])}, one block per day. The cats take the best spots.", 14, DIM))
    save("skyline.svg", 1200, 450, f"{cal['totalContributions']} contributions in the last year. Most in a day: {most}, on {nice(top['date'])}. Longest streak: {best} days.", "".join(b))


def log():
    items = api(f"search/commits?q=author:{USER}+is:public+merge:false&sort=committer-date&order=desc&per_page=100")["items"]
    rows, seen = [], {}
    for i in items:
        repo, msg = i["repository"], i["commit"]["message"].split("\n")[0]
        if repo["private"] or repo["name"] == USER or seen.get(repo["name"], 0) >= 3:
            continue
        seen[repo["name"]] = seen.get(repo["name"], 0) + 1
        rows.append((i["sha"][:7], repo["name"], msg if len(msg) < 73 else msg[:71].rstrip() + "…", i["commit"]["committer"]["date"][:10]))
    rows = rows[:9]
    paw = lambda x, y, k, c: f'<g transform="translate({x} {y}) scale({k})" fill="{c}"><path d="M0 -1C5 -1 8 5 6 8C4 11 -4 11 -6 8C-8 5 -5 -1 0 -1Z"/><ellipse cx="-7.5" cy="-2" rx="2.5" ry="3.5"/><ellipse cx="-2.8" cy="-6.5" rx="2.5" ry="3.6"/><ellipse cx="2.8" cy="-6.5" rx="2.5" ry="3.6"/><ellipse cx="7.5" cy="-2" rx="2.5" ry="3.5"/></g>'
    T = 74  # headroom for the cats on top of the window
    b = [f'<path d="M1 {T + 44}H1199" stroke="{LINE}"/>'] + [paw(x, T + 23, 1, c) for x, c in ((30, RED), (56, GOLD), (82, GREEN))]
    b.append(text(600, T + 28, "recent public commits, up to 3 per project. Each project has its own cat.", 13, DIM, extra='text-anchor="middle"'))
    b.append(text(32, T + 80, "$", 16, GREEN, True) + text(52, T + 80, "git log --author=W4ashabii", 16))
    coats = {r[1]: list(cats.COATS)[i % len(cats.COATS)] for i, r in reversed(list(enumerate({r[1]: r for r in rows}.values())))}
    for n, (sha, repo, msg, day) in enumerate(rows):
        y = T + 122 + n * 36
        b.append(f'<g class="in" style="--d:{.4 + n * .22:.2f}s">{cats.head(coats[repo], 43, y - 4, (.5, 0), size=.36)}' + text(76, y, sha, 15.5, GOLD) + text(152, y, repo[:25], 15.5, BLUE) + text(380, y, msg, 15.5) + text(1168, y, f"{date.fromisoformat(day).day} {date.fromisoformat(day):%b}", 15.5, DIM, extra='text-anchor="end"') + "</g>")
    y = T + 146 + len(rows) * 36
    b.append(text(32, y, "$", 16, GREEN, True) + f'<rect class="blink" x="52" y="{y - 14}" width="10" height="18" fill="{INK}"/>')
    b.append(f'<g transform="translate(128 {y + 10}) scale(-.46 .46)">{cats.walk("orange", 1.5, .9, look=(.8, .4), wide=1)}</g>')
    b.append(f'<g transform="translate(1096 {T + 1}) scale(.66)">{cats.sprawl("white", look=(-.3, .3))}</g><g transform="translate(990 {T + 1}) scale(.6)">{cats.curl("brown")}</g>')
    b.append(f'<g class="stroll" style="--d:-6s"><g transform="translate(0 {T + 1}) scale(.53)">{cats.walker("calico", look=(.4, 0))}</g></g>')
    save("commits.svg", 1200, y + 24, "Recent public commits. " + "; ".join(f"{r[1]}: {r[2]}" for r in rows), "".join(b), T)


cats.LIVE[0] = True
skyline()
log()
