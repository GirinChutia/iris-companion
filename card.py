"""Draws Iris's card for the top of a GitHub profile.

    python3 card.py --name "Your Name" --role "what you do" --move joyful --say "hello there!"
    GITHUB_TOKEN=$(gh auth token) python3 card.py --user you

world.py decides what Iris does, iris.py draws it, room.py draws everything around it, and
visitor.py is the butterfly. Standard library only.
"""
import argparse
import base64
import datetime as dt
import html
import json
import os
import random
import re
from zoneinfo import ZoneInfo

import iris
import news
import room
import visitor
import world

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 830, 300
ROOM = 455   # how wide the big words can get before they reach the plant
TURN = 7     # seconds each thing Iris says stays up
LETTER = .57 # every letter of Iris's own font is this wide
THEMES = {
    "light": dict(paper="#f4f0e8", text="#26211f", quiet="#7b736c"),
    "dark": dict(paper="#151417", text="#f1ece4", quiet="#a29b97"),
}


def rows(words, most, size):
    """At most two lines, about as long as each other. Anything longer is cut."""
    lines = [[]]
    for word in words:
        if lines[-1] and (sum(len(one) + 1 for one, _ in lines[-1]) + len(word[0])) * LETTER * size > most:
            lines.append([])
        lines[-1].append(word)
    if len(lines) == 2:
        def longest(cut):
            return max(sum(len(one) + 1 for one, _ in part) for part in (words[:cut], words[cut:]))
        cut = min(range(1, len(words)), key=longest)
        for i, (word, _) in enumerate(words[:-1], 1):   # better after a comma, if both halves fit
            if word.endswith(",") and longest(i) * LETTER * size <= 312:
                cut = i
        return [words[:cut], words[cut:]]
    return lines


def speak(said, labels, theme, right):
    """What Iris says, one thing after another, each word floating in on its own. *Stars* mark the words in color."""
    t, light = THEMES[theme], theme == "light"
    hot = iris.mix(iris.LIMBS, "#7a2410", .28) if light else iris.mix(iris.LIMBS, "#ffffff", .15)
    ink = iris.mix(t["text"], t["paper"], .06)
    label, spans = labels[0], set()
    total, lower, out, top = len(said) * TURN, 13 * (len(said) == 1), "", 0
    for i, words in enumerate(said):
        size, start = 16.5, .5 + i * TURN
        words = [(word.replace("*", ""), word.startswith("*")) for word in words.split()]
        lines = rows(words, 262, size)
        while len(lines) > 2 and size > 12.9:
            size -= .4
            lines = rows(words, 300, size)
        if len(lines) > 2:
            lines = [lines[0], lines[1][:-1] + [("...", False)]]
        step = size * 1.4
        bottom = 55 + lower + (len(lines) - 1) * step if label else 74
        top = top or bottom - (len(lines) - 1) * step
        count, art = 0, ""
        for k, line in enumerate(lines):
            y = bottom - (len(lines) - 1 - k) * step
            text = " ".join(word for word, _ in line)
            hidden = ' opacity="0"' if i else ""
            if not visitor.knows(text):   # another alphabet: the visitor's own font, a line at a time
                art += '<text class="i wd" style="animation-delay:%.2fs" x="%s" y="%.1f" font-size="%.1f" text-anchor="end" fill="%s"%s>%s</text>' % (
                    start + .1 + k * .2, right, y, size, ink, hidden, html.escape(text))
                continue
            x = right - len(text) * LETTER * size
            for word, bright in line:
                art += '<text class="i wd" style="animation-delay:%.2fs" x="%.1f" y="%.1f" font-size="%.1f" fill="%s"%s>%s</text>' % (
                    start + .1 + count * .085, x, y, size, hot if bright else ink, hidden, html.escape(word))
                x += (len(word) + 1) * LETTER * size
                count += 1
        out += '<g class="turn" style="animation-delay:%.1fs">%s</g>' % (start, art) if len(said) > 1 else art
    if label:
        above, i = "", 0
        while i < len(said):   # a label stays for as long as it's true
            lasts = next((n for n in range(i, len(said)) if labels[n] != labels[i]), len(said)) - i
            style = "" if lasts == len(said) else ' l%d" style="animation-delay:%.1fs"%s' % (lasts, .5 + i * TURN, ' opacity="0"' if i else "")
            above += '<text class="i %s x="%s" y="%d" font-size="12.5" text-anchor="end" fill="%s">%s</text>' % (
                style.strip() or 'label"', right, 33 + lower, t["quiet"], html.escape(labels[i]))
            if style:
                spans.add(lasts)
            i += lasts
        out = '<g class="words">%s</g>%s' % (above, out)
        seat = right - 24, 33 + lower - 10.5
    else:
        out, seat = '<g class="words">%s</g>' % out, (right - 26, top - 12.5)
    arrive = "opacity:0;transform:translateY(9px);animation-timing-function:cubic-bezier(.16,1,.3,1)"
    if len(said) == 1:
        css = "\n.wd{animation:arrive 1.2s backwards}"
    else:
        css = ("\n.wd{animation:wd %ds infinite backwards}@keyframes wd{0%%,%.2f%%,100%%{%s}%.2f%%,%.2f%%{opacity:1;transform:none}}"
               "\n.turn{animation:turn %ds infinite}@keyframes turn{0%%,%.2f%%{opacity:1;transform:none;animation-timing-function:cubic-bezier(.4,0,.8,.6)}"
               "%.2f%%{opacity:0;transform:translateY(-6px)}99.99%%{opacity:0;transform:none}100%%{opacity:0}}"
               % (total, 100 * TURN / total + .02, arrive, 120 / total, 100 * TURN / total, total, 100 * (TURN - .6) / total, 100 * TURN / total))
    for lasts in sorted(spans):
        css += "\n.l%d{animation:l%d %ds infinite}@keyframes l%d{0%%{%s}%.2f%%,%.2f%%{opacity:1;transform:none;animation-timing-function:cubic-bezier(.4,0,.8,.6)}%.2f%%{opacity:0;transform:translateY(-6px)}100%%{opacity:0;transform:none}}" % (
            lasts, lasts, total, lasts, arrive, 100 / total, 100 * (lasts * TURN - .6) / total, 100 * lasts * TURN / total)
    return out, "\n@keyframes arrive{from{%s}}.label{animation:arrive 1s .3s backwards}" % arrive + css, seat


def typeface(big, small):
    """The fonts inside the card have the English alphabet. Anything else gets the visitor's own fonts."""
    def face(name, file, weight):
        with open(os.path.join(HERE, file), "rb") as f:
            return '@font-face{font-family:%s;font-weight:%s;src:url(data:font/woff2;base64,%s) format("woff2")}\n' % (name, weight, base64.b64encode(f.read()).decode())
    out = "text{font-family:system-ui,-apple-system,\"Segoe UI\",sans-serif;font-weight:500}"
    if all(" " <= letter <= "~" or letter == "\u2019" for letter in big):
        out = face("Bricolage", "bricolage.woff2", "200 800") + 'text{font-family:Bricolage,"Helvetica Neue",Arial,sans-serif;font-weight:500;font-kerning:none}'
    if visitor.knows(small.replace("\n", "")):
        return out + "\n" + face("Geist", "geistmono.woff2", 400) + ".i{font-family:Geist,ui-monospace,Menlo,monospace;font-weight:400;letter-spacing:-.03em}"
    return out + "\n.i{font-family:ui-monospace,Menlo,Consolas,monospace;font-weight:400}"


def line(words, x, y, size, color, more=""):
    """One line of text, made smaller if it would run into the plant."""
    if not words:
        return ""
    size = min(size, ROOM / (len(words) * .52))
    return '<text x="%d" y="%d" font-size="%.1f" fill="%s"%s>%s</text>' % (x, y, size, color, more, html.escape(words))


def title(name, y, color, dice):
    """The name, letter by letter. Returns the letters the butterfly can sit on, too."""
    style = ' style="font-weight:700;letter-spacing:%.3fem' % (visitor.TIGHT / 1000)
    if not visitor.knows(name):
        size = min(50, ROOM / (len(name) * .6 or 1))
        return '<g class="name"><text x="44" y="%d" font-size="%.1f" fill="%s"%s">%s</text></g>' % (y, size, color, style, html.escape(name)), []
    size = min(50, ROOM / visitor.width(name))
    letters = visitor.seats(name, 44, y, size, dice)
    soft, x, out = {seat[0] for seat in letters}, 44, ""
    for i, letter in enumerate(name):
        if letter != " ":
            art = '<text class="letter" x="%.2f" y="%d" font-size="%.1f" fill="%s"%s;animation-delay:%.2fs">%s</text>' % (x, y, size, color, style, .15 + i * .045, html.escape(letter))
            out += '<g class="d%d">%s</g>' % (i, art) if i in soft else art
        x += visitor.width(letter, size)
    return out, letters


def card(theme, me, scene, waterings=6, flower=None, seed=""):
    """scene is what world.react returns: the move, the words, and maybe a bug and a quiet label above them, or one for each."""
    t, move, said, label, bug = THEMES[theme], scene["move"], scene["say"], scene.get("label", ""), scene.get("bug", False)
    labels = label if isinstance(label, list) else [label] * len(said)
    dice = random.Random(seed)
    waters = iris.MOVES[move].get("waters")
    act = iris.play(move, random.Random(seed + move))
    right = {"news": 652, "music": 626, "night": 626, "excited": 602}.get(move, 640 if waters else 630)
    lower = 14 * (not me["role"]) + 14 * (not me["fields"])   # with less to say, the words sit a little lower
    name, letters = title(me["name"], 142 + lower, t["text"], dice)
    words, talking, seat = speak(said, labels, theme, right)
    guest, shine, flying, sat, total = visitor.visit(room.perch(waterings, waters), seat, letters, theme, dice)
    for i, x, _ in letters:
        if i in sat:
            flying += visitor.dip("d%d" % i, sat.pop(i), total, 2.3, 1.5 if i % 2 else -1.5) + ".d%d{transform-origin:%.1fpx %dpx}" % (i, x, 142 + lower)
    flying += visitor.dip("words", sat["words"], total, 1.5)
    x, y, size = room.spot(move)
    spoken = []
    for i, one in enumerate(said):   # each thing once, with its label where that changes
        one = (labels[i] + " " if labels[i] and labels[i] != (labels[i - 1] if i else "") else "") + one.replace("*", "")
        spoken += [one] if one not in spoken else []
    spoken = ". ".join(spoken)
    about = ". ".join(filter(None, (me["name"], me["role"], me["fields"]))) + ". " + (spoken if labels[0] else "Iris, a small robot, says: " + spoken)
    big = me["name"] + me["role"] + me["fields"]
    lines = line(me["role"], 46, 186 + lower, 20, t["text"]) + line(me["fields"], 46, (214 if me["role"] else 186) + lower, 16, t["quiet"])
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{html.escape(about)}">
<style>
{typeface(big, "".join(labels + said))}{talking}
.letter{{animation:arrive .9s backwards}}.name{{animation:arrive 1.2s .2s backwards}}
{iris.css(act)}{room.css(move, act["seconds"], bug)}{flying}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
{iris.defs()}
{room.defs(theme, flower)}
<clipPath id="card"><rect width="{W}" height="{H}" rx="22"/></clipPath>
<g clip-path="url(#card)">
<rect width="{W}" height="{H}" fill="{t["paper"]}"/>
{room.behind(move, waterings, flower, bug)}
{shine}
{name}{lines}
<g transform="translate({x} {y}) scale({size})">{iris.draw(act)}</g>
{room.water(move)}
{words}
{guest}
{room.grain(theme)}
</g>
</svg>
'''


def main():
    args = argparse.ArgumentParser(description="Draw Iris's card for a GitHub profile.")
    args.add_argument("--user", help="whose public activity to follow")
    args.add_argument("--name", default="", help="the big line (defaults to the name on the profile)")
    args.add_argument("--role", default="", help="the second line")
    args.add_argument("--fields", default="", help="the third line")
    args.add_argument("--color", default="oat latte", choices=iris.COLORS)
    args.add_argument("--flower", default="pink", help="%s, a color like #3572A5, or language for the color of the one you use most" % ", ".join(room.FLOWERS))
    args.add_argument("--timezone", default="UTC", help='like "Asia/Kolkata", for holidays and for Iris\'s day')
    args.add_argument("--holidays", default="", help='one per line, like "01-01 happy new year!"')
    args.add_argument("--songs", default="", help='one per line, like "night: O Sanam by Lucky Ali"')
    args.add_argument("--news", default="off", help="on, to read the front page of Hacker News in the morning")
    args.add_argument("--skip", default="", help="words that keep a headline out, with commas between them")
    args.add_argument("--readme", default="README.md", help="where the list of headlines goes, if it has a place for them")
    args.add_argument("--out", default="iris", help="the folder to save in")
    args.add_argument("--move", choices=iris.MOVES, help="try a move, without asking GitHub")
    args.add_argument("--say", nargs="+", default=["hi, i'm *Iris.*"], help="what Iris says with --move. *Stars* mark words in color")
    args.add_argument("--label", nargs="+", default=[], help='a quiet line above it, like "Iris is reading", or one for each thing it says')
    args.add_argument("--bug", action="store_true", help="with --move: a ladybug")
    args.add_argument("--waterings", type=int, default=6, help="how far the plant has grown, with --move: it blooms at 6")
    args = args.parse_args()
    me = {"name": args.name.strip(), "role": args.role.strip(), "fields": args.fields.strip()}
    iris.wear(args.color)
    flower = args.flower.strip().lower()
    if flower != "language":
        flower = room.FLOWERS.get(flower, flower)
        if not re.fullmatch("#[0-9a-f]{6}", flower):
            raise SystemExit('flower should be %s, language, or a color like "#3572a5", not "%s"' % (", ".join(room.FLOWERS), args.flower))
    os.makedirs(args.out, exist_ok=True)

    def save(path, text):
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)

    if args.move:
        scene = dict(move=args.move, say=args.say, label=args.label if len(args.label) > 1 else "".join(args.label), bug=args.bug)
        waterings, seed = max(args.waterings, 1), me["name"] + args.move
    else:
        token = os.environ.get("GITHUB_TOKEN")
        if not token or not args.user:
            raise SystemExit("set GITHUB_TOKEN and --user, or use --move")
        now = dt.datetime.now(ZoneInfo(args.timezone))
        holidays, songs = world.read_holidays(args.holidays), world.read_songs(args.songs)
        found = world.ask(args.user, token, now)
        me["name"] = me["name"] or found["name"] or args.user
        memory, before = os.path.join(args.out, "stars.json"), {}
        if os.path.exists(memory):
            with open(memory, encoding="utf-8") as f:
                before = json.load(f)
        stars = world.count_stars(found, args.user, before, now, token)
        plant = world.water(found, before.get("plant"), now.date())
        keep = dict(stars, plant=plant)
        paper = []
        if args.news.strip().lower() in ("on", "true", "yes"):
            paper = world.headlines(before.get("news", []), [word.strip() for word in args.skip.split(",") if word.strip()])
            keep["news"] = paper
            save(os.path.join(args.out, "news.md"), news.page(paper))
        if os.path.exists(args.readme):
            with open(args.readme, encoding="utf-8", newline="") as f:
                readme = f.read()
            listed = news.place(readme, paper)
            if listed != readme:
                with open(args.readme, "w", encoding="utf-8", newline="") as f:
                    f.write(listed)
        scene = world.react(found, args.user, stars, holidays, now, paper, songs, min(room.step_of(plant["waterings"]), room.FULL))
        waterings, seed = plant["waterings"], "%s %s" % (args.user.lower(), now.date())
        save(memory, json.dumps(keep, indent=1) + "\n")
    if flower == "language":
        flower = None if args.move else world.language(found)
    for theme in THEMES:
        save(os.path.join(args.out, theme + ".svg"), card(theme, me, scene, waterings, flower, seed))
    print("%s: %s" % (scene["move"], " / ".join(scene["say"])))


if __name__ == "__main__":
    main()
