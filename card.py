"""Draws Iris's card for the top of a GitHub profile.

    python3 card.py --name "Your Name" --role "what you do" --move joyful --say "hello there!"
    GITHUB_TOKEN=$(gh auth token) python3 card.py --user you

world.py decides what Iris reacts to and iris.py draws it. Standard library only.
"""
import argparse
import base64
import datetime as dt
import html
import json
import os
from zoneinfo import ZoneInfo

import iris
import world

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 830, 300
ROOM = 545   # how wide the words can get before they reach Iris
TURN = 5     # seconds each line stays up
THEMES = {
    "light": dict(paper="#f5f2ec", text="#2a2630", bubble="#ffffff"),
    "dark": dict(paper="#17161b", text="#f1ece2", bubble="#322d3d"),
}


def bubble(words, t, i):
    w = len(words) * 7.7 + 30
    wait = ' style="animation-delay:%.1fs" opacity="0"' % (1.2 + i * TURN) if i else ""
    return ('<g class="say"%s><path d="M612 70l26 24-4-30z" fill="%s"/><rect x="%.0f" y="38" width="%.0f" height="38" rx="13" fill="%s"/>'
            '<text x="%.0f" y="62" font-size="15" text-anchor="middle" fill="%s">%s</text></g>'
            % (wait, t["bubble"], 640 - w, w, t["bubble"], 640 - w / 2, t["text"], html.escape(words)))


def taking_turns(count):
    """One bubble at a time. A single line just pops up and stays."""
    pop = "transform:scale(.3);opacity:0"
    if count == 1:
        return ".say{animation:say .4s cubic-bezier(.2,1.5,.4,1) 1.2s both}@keyframes say{from{%s}}" % pop
    turn = 100 / count
    return (".say{animation:say %ds 1.2s infinite backwards}@keyframes say{0%%{%s;animation-timing-function:cubic-bezier(.2,1.5,.4,1)}"
            "%.1f%%,%.1f%%{transform:none;opacity:1}%.1f%%,100%%{%s}}" % (count * TURN, pop, turn * .08, turn * .93, turn * .98, pop))


def typeface(words):
    """The font inside the card has the English alphabet. Anything else gets the visitor's own font throughout."""
    if not all(" " <= letter <= "~" or letter == "\u2019" for letter in words):
        return "text{font-family:system-ui,-apple-system,\"Segoe UI\",sans-serif;font-weight:500}"
    with open(os.path.join(HERE, "bricolage.woff2"), "rb") as f:
        font = base64.b64encode(f.read()).decode()
    return ('@font-face{font-family:Bricolage;font-weight:200 800;src:url(data:font/woff2;base64,%s) format("woff2")}\n'
            'text{font-family:Bricolage,"Helvetica Neue",Arial,sans-serif;font-weight:500}' % font)


def line(words, x, y, size, color, more=""):
    """One line of text, made smaller if it would run into Iris."""
    if not words:
        return ""
    size = min(size, ROOM / (len(words) * .56))
    return '<text x="%d" y="%d" font-size="%.1f" fill="%s"%s>%s</text>' % (x, y, size, color, more, html.escape(words))


def card(theme, me, move, lines):
    t = THEMES[theme]
    label = ". ".join(filter(None, (me["name"], me["role"], me["fields"]))) + ". Iris, a small robot, says: " + " ".join(lines)
    lower = 14 * (not me["role"]) + 14 * (not me["fields"])   # with less to say, the words sit a little lower
    words = (line(me["name"], 42, 140 + lower, 56, t["text"], ' style="font-weight:700" letter-spacing="-.032em"')
             + line(me["role"], 44, 184 + lower, 20, t["text"])
             + line(me["fields"], 44, (212 if me["role"] else 184) + lower, 16, t["text"], ' opacity=".62"'))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{html.escape(label)}">
<style>
{typeface(me["name"] + me["role"] + me["fields"] + "".join(lines))}
.say{{transform-origin:634px 80px}}{taking_turns(len(lines))}
{iris.css(move)}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
{iris.defs()}
<radialGradient id="glow"><stop stop-color="{iris.GLOW[theme]}" stop-opacity=".6"/><stop offset="1" stop-color="{iris.GLOW[theme]}" stop-opacity="0"/></radialGradient>
<clipPath id="card"><rect width="{W}" height="{H}" rx="22"/></clipPath>
<g clip-path="url(#card)">
<rect width="{W}" height="{H}" fill="{t["paper"]}"/>
<ellipse cx="712" cy="190" rx="260" ry="190" fill="url(#glow)"/>
{words}
<g transform="translate(710 242)">{iris.draw(move)}</g>
{"".join(bubble(said, t, i) for i, said in enumerate(lines))}
</g>
</svg>
'''


def main():
    args = argparse.ArgumentParser(description="Draw Iris's card for a GitHub profile.")
    args.add_argument("--user", help="whose public activity to follow")
    args.add_argument("--name", default="", help="the big line (defaults to the name on the profile)")
    args.add_argument("--nickname", default="", help="what Iris calls you (defaults to your first name)")
    args.add_argument("--role", default="", help="the second line")
    args.add_argument("--fields", default="", help="the third line")
    args.add_argument("--color", default="oat latte", choices=iris.COLORS)
    args.add_argument("--timezone", default="UTC", help='like "Asia/Kolkata", for holidays')
    args.add_argument("--holidays", default="", help='one per line, like "01-01 happy new year!"')
    args.add_argument("--out", default="iris", help="the folder to save in")
    args.add_argument("--move", choices=iris.MOVES, help="try a move, without asking GitHub")
    args.add_argument("--say", nargs="+", default=["hi, i'm Iris."], help="what Iris says with --move")
    args = args.parse_args()
    me = {"name": args.name.strip(), "role": args.role.strip(), "fields": args.fields.strip()}
    iris.wear(args.color)
    os.makedirs(args.out, exist_ok=True)
    if args.move:
        move, lines = args.move, args.say
    else:
        token = os.environ.get("GITHUB_TOKEN")
        if not token or not args.user:
            raise SystemExit("set GITHUB_TOKEN and --user, or use --move")
        now = dt.datetime.now(ZoneInfo(args.timezone))
        holidays = world.read_holidays(args.holidays)
        found = world.ask(args.user, token, now)
        me["name"] = me["name"] or found["name"] or args.user
        nickname = args.nickname.strip() or me["name"].split()[0]
        memory, before = os.path.join(args.out, "stars.json"), {}
        if os.path.exists(memory):
            with open(memory, encoding="utf-8") as f:
                before = json.load(f)
        stars = world.count_stars(found, args.user, before, now, token)
        move, lines = world.react(found, args.user, nickname, stars, holidays, now)
        with open(memory, "w", encoding="utf-8") as f:
            f.write(json.dumps(stars, indent=1) + "\n")
    for theme in THEMES:
        with open(os.path.join(args.out, theme + ".svg"), "w", encoding="utf-8") as f:
            f.write(card(theme, me, move, lines))
    print("%s: %s" % (move, " / ".join(lines)))


if __name__ == "__main__":
    main()
