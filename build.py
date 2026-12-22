#!/usr/bin/env python3
"""Draws the profile README out of contribution squares. Standard library only.

    python3 build.py            draw every card from src/ and data/stats.json
    python3 build.py --refresh  first read real numbers from GitHub (needs GITHUB_TOKEN)

Edit the text in CONFIG, run it, commit assets/. The page is always dark: every image is a dark
rounded panel with its own background, so it looks the same whichever theme the visitor uses.
"""
import base64, datetime, hashlib, json, os, random, sys, urllib.request
from html import escape
from pathlib import Path

HERE = Path(__file__).parent
LOGIN = "azizbektursunovme"
W = 860
PAD = 28  # dark margin around the content
GAP = 5  # clear strip around a panel, so neighbours stand 10 apart
BG = "#0d1117"
LINK_PCT = (31, 23, 23, 23)
LOOP = 18.0  # seconds: build, hold, clear, build again

CONFIG = {
    "name": "AZIZBEK",
    "tagline": "Frontend developer and brand designer.",
    "sub": "Websites, brand identities, and the ads that sell them.",
    "place": "Tashkent, Uzbekistan",
    "status": "Open to freelance",
    "log": [
        ("websites and brand kits at GFS Group LLC", "2026"),
        ("shipped ConvertBoost AI, my own product", "2026"),
        ("brand and site design for Fragrise, brand for CleanPro", "2026"),
        ("co-built two startups, Hirara and 8iz", "2026"),
        ("graphic designer and content creator at Ijarachi", "2025"),
        ("visual designer and videographer at UIC Games", "2024"),
        ("init: graphic designer, YouTube thumbnails", "2024"),
    ],
    "stack": [("nextdotjs", "Next.js"), ("react", "React"), ("typescript", "TypeScript"), ("tailwindcss", "Tailwind"),
              ("three", "three.js"), ("figma", "Figma"), ("adobe", "Adobe"), ("meta", "Meta Ads")],
    "brands": [
        ("JJR Transportation", ["#25282c", "#f46328", "#faf9f5", "#a7aaad", "#5e636a"]),
        ("DAVR GROUP", ["#54287c", "#2f1548", "#f36b46", "#20192d", "#f4eff9"]),
        ("Fragrise", ["#080808", "#f5f4f0", "#ee343e", "#151517", "#a4a4ab"]),
        ("Good Idea Cargo", ["#032553", "#cc8e02", "#ffffff"]),
    ],
    "projects": [
        ("jjr", "JJR Transportation", ["Website and brand kit for a US dry-van", "carrier, built from zero."], "web + brand", "#f46328"),
        ("convertboost", "ConvertBoost AI", ["AI landing-page audit SaaS.", "My own product, design and code."], "product", "#5e9cff"),
        ("silkroad", "Silk Road Uzbekistan", ["Travel guide to the Silk Road cities,", "in English, Russian and Uzbek."], "react + vite", "#d9a441"),
        ("motionforge", "MotionForge", ["Studio website concept.", "My own experiment, design and code."], "react + typescript", "#9b7bff"),
    ],
    "links": [("site", "azizbektursunov.uz"), ("telegram", "Telegram"), ("instagram", "Instagram"), ("linkedin", "LinkedIn")],
}

THEME = dict(ink="#f4f1ea", soft="#b9b3a8", mute="#8b949e", rule="#2a2f37", acc="#e8674c",
                 lv=["#161b22", "#4a1a10", "#8f2e1a", "#c8442b", "#ff7a5c"],
                 art={1: "#3a120b", 2: "#64200f", 3: "#8f2e1a", 4: "#c8442b", 5: "#e8674c", 6: "#ffb39f", 7: "#6e7681", 8: "#f4f1ea"})

GLYPH = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"], "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"], "I": ["111", "010", "010", "010", "010", "010", "111"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"], "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
}
EXTRA = {
    "three": ["00000000000000000000", "00000000002200000000", "00000000222222000000", "00000022200002220000", "00002220000000022200", "00222000000000000222",
              "00222220000000022222", "00220022200002220022", "00220000222222000022", "00220000002200000022", "00220000002200000022", "00220000002200000022",
              "00220000002200000022", "00222000002200000222", "00002220002200022200", "00000022202202220000", "00000000222222000000", "00000000002200000000",
              "00000000000000000000", "00000000000000000000"],
    "adobe": ["00000000000000000000", "00222222200002222222"[:20], "00222222200002222222", "00222222000000222222", "00222222000000222222", "00222220002200022222",
              "00222220002200022222", "00222200022220002222", "00222200022220002222", "00222000222222000222", "00222000222222000222", "00220002222222200022",
              "00220000002222200022", "00200000000222220002", "00200000000222220002", "00000000000022222000", "00000000000022222000", "00000000000000000000",
              "00000000000000000000", "00000000000000000000"],
    "linkedin": ["00000000000000000000", "00220000000000000000", "02222000000000000000", "02222000000000000000", "00220000000000000000", "00000000000000000000",
                 "02222002222022220000", "02222002222222222000", "02222002222222222200", "02222002222000222200", "02222002222000222200", "02222002222000222200",
                 "02222002222000222200", "02222002222000222200", "02222002222000222200", "02222002222000222200", "02222002222000222200", "00000000000000000000",
                 "00000000000000000000", "00000000000000000000"],
    "site": ["00000000000000000000", "00022222222222222000", "00200000000000000200", "00202020000000000200", "00200000000000000200", "00222222222222222200",
             "00200000000000000200", "00200222222000000200", "00200222222022220200", "00200222222000000200", "00200222222022220200", "00200222222000000200",
             "00200000000000000200", "00200222222222220200", "00200000000000000200", "00022222222222222000", "00000000000000000000", "00000000000000000000",
             "00000000000000000000", "00000000000000000000"],
}
ART = json.loads((HERE / "src/art.json").read_text())
ICONS = {**json.loads((HERE / "src/icons.json").read_text()), **EXTRA}
FONT = "".join(
    f"@font-face{{font-family:JBM;font-weight:{w};src:url(data:font/woff2;base64,{base64.b64encode((HERE / f'src/mono-{w}.woff2').read_bytes()).decode()}) format('woff2')}}"
    for w in (400, 700))


class Card:
    """One SVG. Elements get a build-in delay; without animation support everything is simply visible."""

    def __init__(self, h, title, w=W, seed=7):
        self.t, self.h, self.w, self.title = THEME, h, w, title
        self.out, self.delays, self.rng = [], set(), random.Random(seed)

    def cls(self, delay):
        k = max(0, min(int(round(delay / 0.08)), 80))
        self.delays.add(k)
        return f"d{k}"

    def cells(self, items, size, r=1.5):
        """items: (x, y, fill, delay). Grouped by delay and colour, one path each, so files stay small."""
        groups = {}
        for x, y, f, d in items:
            groups.setdefault((self.cls(d), f), []).append((x, y))
        s, i = size - 2 * r, r
        for (c, f), pts in sorted(groups.items()):
            p = "".join(f"M{x + i:g} {y:g}h{s:g}q{r:g} 0 {r:g} {r:g}v{s:g}q0 {r:g}-{r:g} {r:g}h-{s:g}q-{r:g} 0-{r:g}-{r:g}v-{s:g}q0-{r:g} {r:g}-{r:g}z" for x, y in pts)
            self.out.append(f'<path class="{c}" fill="{f}" d="{p}"/>')

    def text(self, x, y, s, delay, size=14, fill=None, bold=False, anchor="start"):
        a = f' text-anchor="{anchor}"' if anchor != "start" else ""
        b = ' font-weight="700"' if bold else ""
        self.out.append(f'<text class="{self.cls(delay)}" x="{x:g}" y="{y:g}" font-size="{size}" fill="{fill or self.t["ink"]}"{b}{a}>{escape(s)}</text>')

    def raw(self, s): self.out.append(s)

    def head(self, name, cmd):
        self.cells([(0, 6, self.t["acc"], 0)], 12)
        self.text(22, 17, name, .08, 15, bold=True)
        self.text(22 + len(name) * 9.0 + 14, 17, cmd, .2, 14, self.t["mute"])


def svg(cards, w, h, title, inset=(0, 0, 0, 0)):
    """Place (x, y, card) on one dark rounded panel. inset: clear space left, top, right, bottom."""
    css = FONT + "text{font-family:JBM,ui-monospace,Menlo,Consolas,monospace}"
    css += "@keyframes b{0%{opacity:0}2.5%{opacity:1}94%{opacity:1}97%,100%{opacity:0}}"
    css += f"path,text,.g{{animation:b {LOOP:g}s linear infinite both}}"
    css += "".join(f".d{k}{{animation-delay:{k * .08:.2f}s}}" for k in sorted(set().union(*(c.delays for _, _, c in cards))) if k)
    css += "@media(prefers-reduced-motion:reduce){path,text,.g{animation:none}}"
    l, t, r, b = inset
    bg = f'<rect x="{l + .5:g}" y="{t + .5:g}" width="{w - l - r - 1:g}" height="{h - t - b - 1:g}" rx="12" fill="{BG}" stroke="{THEME["rule"]}"/>'
    body = "".join(f'<g transform="translate({x:g} {y:g})">{"".join(c.out)}</g>' for x, y, c in cards)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{escape(title)}">'
            f"<title>{escape(title)}</title><style>{css}</style>{bg}{body}</svg>\n")


def hero():
    c = Card(372, f"{CONFIG['name'].title()}, {CONFIG['tagline']}")
    t, p = c.t, 7
    c.cells([(x * p, y * p + 4, t["art"][v], .1 + c.rng.random() * 1.7 + (1.0 if v > 6 else 0)) for y, r in enumerate(ART) for x, v in enumerate(r) if v], 6)
    # name, lit inside a strip of quiet contribution cells
    x0, y0, q = 372, 74, 11.6
    lit, col = set(), 1
    for ch in CONFIG["name"]:
        g = GLYPH[ch]
        for y, row in enumerate(g):
            lit |= {(col + x, y + 2) for x, v in enumerate(row) if v == "1"}
        col += len(g[0]) + 1
    items = []
    for y in range(11):
        for x in range(col):
            if (x, y) in lit:
                items.append((x0 + x * q, y0 + y * q, t["lv"][4] if c.rng.random() < .16 else t["lv"][3], .9 + x * .045 + c.rng.random() * .35))
            else:
                items.append((x0 + x * q, y0 + y * q, t["lv"][0], c.rng.random() * .7))
    c.cells(items, 9.6, 2)
    # sparks: cells that flash while the grid settles
    for _ in range(46):
        x, y = c.rng.randrange(col), c.rng.randrange(11)
        c.raw(f'<rect class="s" style="animation-delay:{c.rng.random() * 1.2:.2f}s" x="{x0 + x * q:g}" y="{y0 + y * q:g}" width="9.6" height="9.6" rx="2" fill="{t["lv"][2]}" opacity="0"/>')
    c.raw(f"<style>@keyframes s{{0%,3%,7%,100%{{opacity:0}}5%{{opacity:.95}}}}.s{{animation:s {LOOP:g}s linear infinite both}}@media(prefers-reduced-motion:reduce){{.s{{animation:none}}}}</style>")
    c.text(x0, 236, CONFIG["tagline"], 2.7, 17, bold=True)
    c.text(x0, 262, CONFIG["sub"], 3.0, 13.5, t["soft"])
    c.cells([(x0, 281, t["acc"], 3.3)], 9)
    c.text(x0 + 17, 290, CONFIG["place"], 3.3, 13, t["mute"])
    c.cells([(x0 + 210, 281, "#3fb950", 3.5)], 9)
    c.text(x0 + 227, 290, CONFIG["status"], 3.5, 13, t["mute"])
    return c


def about():
    rows = CONFIG["log"]
    c = Card(44 + len(rows) * 30, "About, as a git log")
    c.head("about", "git log --graph --oneline")
    for i, (msg, year) in enumerate(rows):
        y, d = 50 + i * 30, .5 + i * .32
        if i < len(rows) - 1:
            c.cells([(5, y + 8 + k * 6, c.t["lv"][2], d + .1 + k * .05) for k in range(3)], 4, 1)
        c.cells([(1, y - 9, c.t["acc"] if i == 0 else c.t["lv"][3], d)], 12, 2)
        c.text(28, y + 2, hashlib.sha1(msg.encode()).hexdigest()[:7], d + .08, 13.5, c.t["mute"])
        x = 100
        if i == 0:
            c.text(x, y + 2, "(HEAD -> main)", d + .12, 13.5, c.t["acc"], True)
            x += 122
        c.text(x, y + 2, msg, d + .16, 13.5)
        c.text(W - 4, y + 2, year, d + .24, 13, c.t["mute"], anchor="end")
    return c


def stack():
    c = Card(140, "Stack: " + ", ".join(n for _, n in CONFIG["stack"]))
    c.head("stack", "ls ~/stack")
    step = W / len(CONFIG["stack"])
    for i, (k, n) in enumerate(CONFIG["stack"]):
        x0 = i * step + step / 2 - 30
        c.cells([(x0 + x * 3, 40 + y * 3, c.t["ink"] if v == "2" else c.t["lv"][2], .4 + i * .16 + c.rng.random() * .5)
                 for y, r in enumerate(ICONS[k]) for x, v in enumerate(r) if v != "0"], 2.6, .5)
        c.text(i * step + step / 2, 124, n, .8 + i * .16, 13, c.t["soft"], anchor="middle")
    return c


def palettes():
    c = Card(164, "Brand palettes: " + ", ".join(b for b, _ in CONFIG["brands"]))
    c.head("palettes", "cat ~/brands/*/colors")
    cols, rows, q = 15, 5, 13
    for i, (name, pal) in enumerate(CONFIG["brands"]):
        x0, items = i * 221.5, []
        for x in range(cols):
            f = pal[x * len(pal) // cols]
            items += [(x0 + x * q, 38 + y * q, f, .4 + i * .3 + (x + y) * .05) for y in range(rows)]
        c.cells(items, 11, 2)
        # hairline so near-black and near-white swatches keep their edge
        c.raw(f'<g class="g {c.cls(1.2 + i * .3)}" fill="none" stroke="{c.t["rule"]}">' + "".join(
            f'<rect x="{x0 + x * q + .5:g}" y="{38 + y * q + .5:g}" width="10" height="10" rx="2"/>' for x in range(cols) for y in range(rows)) + "</g>")
        c.text(x0, 126, name, .9 + i * .3, 13.5, bold=True)
        c.text(x0, 146, " ".join(h[1:] for h in pal[:3]), 1.1 + i * .3, 11.5, c.t["mute"])
    return c


def streak(s):
    c = Card(190, "Contributions in the last year")
    c.head("streak", "git shortlog --since=1.year")
    q, days = 12.4, s.get("days") or []
    if days:
        first = datetime.date.fromisoformat(days[0][0])
        off = (first.weekday() + 1) % 7
        items, last = [], None
        for i, (d, n, lv) in enumerate(days):
            col, row = divmod(i + off, 7)
            items.append((col * q, 58 + row * q, c.t["lv"][lv], .3 + col * .035 + c.rng.random() * .2))
            mon = datetime.date.fromisoformat(d)
            if mon.day <= 7 and row == 0 and mon.month != last and col < 51:
                c.text(col * q, 48, mon.strftime("%b"), .3 + col * .035, 11, c.t["mute"]); last = mon.month
        c.cells(items, 10.4, 2)
        nums = [(f"{s['total']:,}", "contributions"), (str(s["active"]), "active days"), (f"{s['longest']} days", "longest streak")]
    else:
        c.cells([(x * q, 58 + y * q, c.t["lv"][0], x * .035) for x in range(53) for y in range(7)], 10.4, 2)
        nums = [("--", "syncs on first run"), ("--", "active days"), ("--", "longest streak")]
    for i, (a, b) in enumerate(nums):
        c.text(690, 72 + i * 38, a, 2.2 + i * .25, 17, c.t["acc"], True)
        c.text(690, 88 + i * 38, b, 2.3 + i * .25, 11.5, c.t["mute"])
    if s.get("updated"):
        c.text(0, 172, f"updated {s['updated']}", 2.8, 11.5, c.t["mute"])
    return c


def projects():
    c = Card(30, "Projects")
    c.head("projects", "gh repo list --pinned")
    return c


def project(i, p):
    key, name, desc, tag, col = p
    c = Card(132, f"{name}. {' '.join(desc)}", w=420, seed=i)
    c.cells([(16, 20, col, .3)], 12, 2)
    c.text(38, 31, name, .4, 15.5, c.t["acc"], True)
    for j, l in enumerate(desc):
        c.text(16, 58 + j * 20, l, .6 + j * .12, 13, c.t["soft"])
    c.text(16, 114, tag, .9, 12, c.t["mute"])
    c.cells([(420 - 16 - (9 - x) * 11, 104, col if x < 9 else c.t["lv"][0], 1 + x * .07) for x in range(9)], 9, 2)
    return c


def link(i, l):
    key, name = l
    w = int(44 + len(name) * 8.5 + 14)
    c = Card(34, name, w=w)
    c.cells([(6 + x * 1.3, 4 + y * 1.3, c.t["acc"], .1 + i * .15 + c.rng.random() * .4) for y, r in enumerate(ICONS[key]) for x, v in enumerate(r) if v == "2" or (v == "1" and key in ("instagram", "telegram"))], 1.2, .2)
    c.text(40, 22, name, .3 + i * .15, 14, bold=True)
    return c


def push():
    c = Card(62, "git push origin main, done")
    c.cells([(0, 6, c.t["acc"], 0)], 12)
    c.text(22, 17, "$ git push origin main", .1, 14, bold=True)
    n = 66
    c.cells([(x * 13, 36, c.t["lv"][3] if x % 9 else c.t["lv"][4], .5 + x * .05) for x in range(n)], 11, 2)
    c.text(W - 4, 17, "done.", .6 + n * .05, 13, c.t["mute"], anchor="end")
    return c


def refresh():
    q = "query($l:String!){user(login:$l){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount contributionLevel}}}}}}"
    r = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": q, "variables": {"l": LOGIN}}).encode(),
                               {"Authorization": "bearer " + os.environ["GITHUB_TOKEN"], "Content-Type": "application/json"})
    cal = json.load(urllib.request.urlopen(r, timeout=30))["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    lv = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}
    days = [[d["date"], d["contributionCount"], lv[d["contributionLevel"]]] for w in cal["weeks"] for d in w["contributionDays"]]
    best = run = 0
    for _, n, _ in days:
        run = run + 1 if n else 0
        best = max(best, run)
    s = dict(total=cal["totalContributions"], active=sum(1 for d in days if d[1]), longest=best, days=days, updated=datetime.date.today().isoformat())
    (HERE / "data").mkdir(exist_ok=True)
    (HERE / "data/stats.json").write_text(json.dumps(s, separators=(",", ":")))


def main():
    if "--refresh" in sys.argv:
        refresh()
    f = HERE / "data/stats.json"
    s = json.loads(f.read_text()) if f.exists() else {}
    out = HERE / "assets"
    out.mkdir(exist_ok=True)
    for old in out.glob("*.svg"):
        old.unlink()
    full = W + 2 * PAD
    y, page = PAD, []
    for c, gap in ((hero(), 18), (about(), 18), (stack(), 20), (palettes(), 18), (streak(s), 20), (projects(), 12)):
        page.append((PAD, y, c))
        y += c.h + gap
    (out / "main.svg").write_text(svg(page, full, y + GAP, f"{CONFIG['name'].title()}. {CONFIG['tagline']}", (0, 0, 0, GAP)))
    half = full / 2
    for i, p in enumerate(CONFIG["projects"]):
        c, right = project(i, p), i % 2
        inset = (GAP if right else 0, GAP, 0 if right else GAP, GAP)
        (out / f"project-{p[0]}.svg").write_text(svg([(inset[0] + (half - GAP - c.w) / 2, GAP + 6, c)], half, c.h + 2 * GAP + 12, c.title, inset))
    for i, l in enumerate(CONFIG["links"]):
        c, w = link(i, l), full * LINK_PCT[i] / 100  # same percentages as the widths in README.md
        inset = (GAP if i else 0, GAP, GAP if i < len(CONFIG["links"]) - 1 else 0, GAP)
        (out / f"link-{l[0]}.svg").write_text(svg([(inset[0] + (w - inset[0] - inset[2] - c.w) / 2, GAP + 11, c)], w, c.h + 2 * GAP + 22, c.title, inset))
    c = push()
    (out / "push.svg").write_text(svg([(PAD, GAP + 20, c)], full, c.h + GAP + 34, c.title, (0, GAP, 0, 0)))


if __name__ == "__main__":
    main()
