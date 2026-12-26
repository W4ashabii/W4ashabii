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

USER = "W4ashabii"
OUT = Path(__file__).resolve().parent.parent / "assets"
BG, LINE, INK, DIM, BLUE, RED, GOLD, GREEN = "#f7ead0", "#c08a3a", "#3a1d14", "#74492c", "#2d5f8b", "#b3202a", "#a5660c", "#3f6f35"
FONT = "'Noto Serif',Georgia,'Times New Roman','DejaVu Serif',serif"
CSS = """*{animation-delay:calc(var(--d,0s) - var(--t,0s))!important}text{font-family:%s}
@keyframes in{from{opacity:0;transform:translateX(-12px)}to{opacity:1;transform:none}}.in{animation:in .5s ease-out both}
@keyframes blink{0%%,49%%{opacity:1}50%%,100%%{opacity:0}}.blink{animation:blink 1.1s infinite}
@keyframes up{from{transform:scaleY(0)}to{transform:scaleY(1)}}.up{animation:up .9s cubic-bezier(.2,1.3,.4,1) both}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}""" % FONT


def api(path, body=None):
    req = urllib.request.Request("https://api.github.com/" + path, json.dumps(body).encode() if body else None, {
        "Authorization": "Bearer " + os.environ["GITHUB_TOKEN"], "Accept": "application/vnd.github+json", "User-Agent": "profile-readme"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def save(name, w, h, title, body):
    t = f"svg{{--t:{sys.argv[1]}s}}*{{animation-play-state:paused!important}}" if len(sys.argv) > 1 else ""
    out = OUT.parent.parent / "preview" if t else OUT
    out.mkdir(exist_ok=True)
    (out / name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img"><title>{escape(title)}</title><style>{CSS}{t}</style>'
                            f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="16" fill="{BG}" stroke="{LINE}"/>{body}</svg>\n')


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
    # colours: marigold to brick, darker means more; (top, left, right) faces
    shades = [("#ecd9b0", "#dcc391", "#d0b47f"), ("#f3c661", "#d9a63f", "#c3912f"), ("#e8983a", "#c97a24", "#ae661a"), ("#d2602c", "#ad4a1e", "#933c17"), ("#b3202a", "#8d1620", "#740f18")]
    A, B, C, D = 19.0, 2.9, 10.5, 7.4  # a week goes right and down, a day goes left and down
    b = []
    for wi, w in enumerate(cal["weeks"]):
        for d in w["contributionDays"]:
            n, k = d["contributionCount"], d["weekday"]
            x, y = 112 + wi * A - k * C, 206 + wi * B + k * D
            h = 3 + (112 * (n / most) ** 0.6 if n else 0)
            s = shades[0 if not n else min(4, 1 + int(3.999 * (n / most) ** 0.6))]
            a, bb, c, dd = A * .86, B * .86, C * .86, D * .86
            p = lambda *q: "M" + "L".join(f"{u:.1f} {v:.1f}" for u, v in q) + "Z"
            b.append(f'<g transform="translate({x:.1f} {y:.1f})"><title>{d["date"]}: {n}</title><g{f" class=\"up\" style=\"--d:{.2 + wi * .03:.2f}s;transform-origin:0 {bb + dd:.0f}px\"" if n else ""}>'
                     f'<path d="{p((0, -h), (a, bb - h), (a - c, bb + dd - h), (-c, dd - h))}" fill="{s[0]}"/>'
                     f'<path d="{p((-c, dd - h), (a - c, bb + dd - h), (a - c, bb + dd), (-c, dd))}" fill="{s[1]}"/>'
                     f'<path d="{p((a, bb - h), (a - c, bb + dd - h), (a - c, bb + dd), (a, bb))}" fill="{s[2]}"/></g></g>')
    nice = lambda s: f"{date.fromisoformat(s).day} {date.fromisoformat(s):%b %Y}"
    b.append(text(40, 52, "A year of contributions", 24, INK, True) + text(40, 78, "one block per day, taller means more", 14, DIM))
    for i, (big, small, c) in enumerate(((f"{cal['totalContributions']:,}", "contributions", BLUE), (str(most), f"on {nice(top['date'])}", GOLD), (f"{best} days", "longest streak", RED))):
        b.append(f'<g class="in" style="--d:{.6 + i * .25}s">' + text(640 + i * 185, 62, big, 34, c, True) + text(640 + i * 185, 86, small, 14, DIM) + "</g>")
    b.append(text(40, 424, nice(days[0]["date"]) + " to " + nice(days[-1]["date"]), 14, DIM))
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
    b = [f'<path d="M1 44H1199" stroke="{LINE}"/>'] + [f'<circle cx="{x}" cy="23" r="7" fill="{c}"/><circle cx="{x}" cy="23" r="3" fill="{BG}"/>' for x, c in ((28, RED), (50, "#e8981c"), (72, GREEN))]
    b.append(text(600, 28, "recent public commits, up to 3 per project", 13, DIM, extra='text-anchor="middle"'))
    b.append(text(32, 80, "$", 16, GREEN, True) + text(52, 80, "git log --author=W4ashabii", 16))
    for n, (sha, repo, msg, day) in enumerate(rows):
        y = 116 + n * 30
        line = f'<path d="M38 {y + 1}V{y + 21}" stroke="{LINE}" stroke-width="2"/>' if n < len(rows) - 1 else ""
        b.append(f'<g class="in" style="--d:{.4 + n * .22:.2f}s">{line}<circle cx="38" cy="{y - 5}" r="5" fill="{RED if n else GREEN}"/>' + text(58, y, sha, 15.5, GOLD) + text(134, y, repo[:25], 15.5, BLUE) + text(362, y, msg, 15.5) + text(1168, y, f"{date.fromisoformat(day).day} {date.fromisoformat(day):%b}", 15.5, DIM, extra='text-anchor="end"') + "</g>")
    y = 116 + len(rows) * 30
    b.append(text(32, y, "$", 16, GREEN, True) + f'<rect class="blink" x="52" y="{y - 14}" width="10" height="18" fill="{INK}"/>')
    save("commits.svg", 1200, y + 26, "Recent public commits. " + "; ".join(f"{r[1]}: {r[2]}" for r in rows), "".join(b))


skyline()
log()
