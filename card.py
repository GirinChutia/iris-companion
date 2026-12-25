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
import itertools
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
RIGHT = 786  # where Iris's words end: as far from the edge as the name is from the other one
MOST = 320   # and how long a line of them can be
LEFT, INSET = 424, 460   # on a phone, where the card starts and where the name does: the ledge fills it, and the name goes on top
THEMES = {
    "light": dict(paper="#f4f0e8", text="#26211f", quiet="#5a524c"),
    "dark": dict(paper="#151417", text="#f1ece4", quiet="#a29b97"),
}


def wide(text, size=1.0):
    """How long a line is. In another alphabet it is a guess, on the safe side."""
    return sum(visitor.SLIM.get(letter, 1000 if letter > "\u2e80" else 640) for letter in text) * size / 1000


def rows(words, size, most):
    """The words in as few lines as they need, about as long as each other. Nothing if they don't fit."""
    def longest(parts):
        return max(wide(" ".join(word for word, _ in part), size) for part in parts)
    for count in range(1, min(most, len(words)) + 1):
        ways = [[words[a:b] for a, b in zip((0, *cuts), (*cuts, len(words)))] for cuts in itertools.combinations(range(1, len(words)), count - 1)]
        fits = [parts for parts in ways if longest(parts) <= MOST]
        if fits:   # better where you would take a breath, if both halves fit
            return min([parts for parts in fits if count == 2 and parts[0][-1][0].endswith((",", ".", "!", "?"))] or fits, key=longest)
    return None


def fitted(words):
    """How big the words can be, and their lines. Two lines, or three smaller ones for a long headline."""
    for size, most in ((20, 2), (19, 2), (18, 2), (17, 2), (16, 3), (15, 3)):
        parts = rows(words, size, most)
        if parts:
            return size, parts
    while len(words) > 1 and not rows(words[:-1] + [("...", False)], 15, 3):
        words = words[:-1]
    words = words[:-1] + [("...", False)]
    return 15, rows(words, 15, 3) or [words]


def speak(lines, theme):
    """What Iris says, one thing after another, each word floating in on its own. *Stars* mark the words in color."""
    t, light = THEMES[theme], theme == "light"
    hot, violet = (iris.mix(iris.LIMBS, "#6a1024", .76), "#6238ab") if light else (iris.mix(iris.LIMBS, "#ffffff", .15), "#bda6ff")
    ink = iris.mix(t["text"], t["paper"], .06)

    def bright_one(middle):
        """Words in color go from one color to the other across the card, and are a little bolder. Each has just one: Safari blurs a gradient in text."""
        color = iris.mix(hot, violet, min(1, max(0, (middle - RIGHT + 270) / 270)))
        return '%s" stroke="%s" stroke-width=".6' % (color, color)

    total, start, out, above, times, spans = sum(one["lasts"] for one in lines), .5, "", "", [], []
    alone = len(lines) == 1

    def kind(all_of, lasts):
        """Lines that last as long share their keyframes."""
        if lasts not in all_of:
            all_of.append(lasts)
        return all_of.index(lasts)

    for i, one in enumerate(lines):
        if not one["say"]:
            start += one["lasts"]
            continue
        k = kind(times, one["lasts"])
        size, fits = fitted([(word.replace("*", ""), word.startswith("*")) for word in one["say"].split()])
        step, hidden = size * 1.2, ' opacity="0"' if i else ""
        first = 24 + step if one["label"] else 46
        count, art = 0, ""
        for n, row in enumerate(fits):
            y = first + n * step
            text = " ".join(word for word, _ in row)
            if not visitor.knows(text):   # another alphabet: the visitor's own font, a line at a time
                art += '<text class="w%d" style="animation-delay:%.2fs" x="%s" y="%.1f" font-size="%.1f" text-anchor="end" fill="%s"%s>%s</text>' % (
                    k, start + .1 + n * .2, RIGHT, y, size, ink, hidden, html.escape(text))
                continue
            x = RIGHT - wide(text, size)
            for word, bright in row:
                art += '<text class="i %s%d" style="animation-delay:%.2fs" x="%.1f" y="%.1f" font-size="%.1f" fill="%s"%s>%s</text>' % (
                    "b" if bright else "w", k, start + .1 + count * .18, x, y, size, bright_one(x + wide(word, size) / 2) if bright else ink, hidden, html.escape(word))
                x += wide(word + " ", size)
                count += 1
        out += art if alone else '<g class="t%d" style="animation-delay:%.2fs">%s</g>' % (k, start, art)
        if one["label"] and (not i or lines[i - 1]["label"] != one["label"]):   # a label stays for as long as it's true
            last = next((n for n in range(i, len(lines)) if lines[n]["label"] != one["label"]), len(lines))
            above += '<text class="%sl%d" style="animation-delay:%.2fs" x="%s" y="24" font-size="14" text-anchor="end" fill="%s"%s>%s</text>' % (
                "i " * visitor.knows(one["label"]), kind(spans, sum(other["lasts"] for other in lines[i:last])), start, RIGHT, t["quiet"], hidden, html.escape(one["label"]))
        start += one["lasts"]
    arrive = "opacity:0;transform:translateY(7px);animation-timing-function:cubic-bezier(.22,.8,.3,1)"
    css = "\n@keyframes arrive{from{%s}}" % arrive
    if alone:
        return "<g>%s%s</g>" % (above, out), css + "\n.w0,.b0,.l0{animation:arrive 1.8s backwards}"

    def at(second):
        return "%.2f%%" % (100 * second / total)

    leave = "animation-timing-function:cubic-bezier(.4,0,.8,.6)"
    for k, lasts in enumerate(times):
        for name, color, settled in (("w", "fill:%s;" % iris.mix(hot, violet, .5), "fill:%s;" % ink), ("b", "", "")):   # each word comes in color, and settles
            css += "\n.%s%d{animation:%s%d %ss infinite backwards}@keyframes %s%d{0%%,%s,100%%{%s%s}%s{opacity:1;transform:none;%s}%s,%s{opacity:1;transform:none;%s}}" % (
                name, k, name, k, iris.num(total), name, k, at(lasts + .02), color, arrive, at(1.3), color, at(3.2 if color else 1.4), at(lasts), settled)
        css += "\n.t%d{animation:t%d %ss infinite}@keyframes t%d{0%%,%s{opacity:1;transform:none;%s}%s{opacity:0;transform:translateY(-6px)}99.99%%{opacity:0;transform:none}100%%{opacity:0}}" % (
            k, k, iris.num(total), k, at(lasts - 1), leave, at(lasts - .3))
    for k, lasts in enumerate(spans):
        css += "\n.l%d{animation:l%d %ss infinite}@keyframes l%d{0%%{%s}%s,%s{opacity:1;transform:none;%s}%s{opacity:0;transform:translateY(-6px)}100%%{opacity:0;transform:none}}" % (
            k, k, iris.num(total), k, arrive, at(1), at(lasts - 1), leave, at(lasts - .3))
    return "<g>%s%s</g>" % (above, out), css


def typeface():
    """The font inside the card has the English alphabet. Words in anything else get the visitor's own font."""
    with open(os.path.join(HERE, "bricolage.woff2"), "rb") as f:
        font = base64.b64encode(f.read()).decode()
    return ('@font-face{font-family:Bricolage;font-weight:200 800;src:url(data:font/woff2;base64,%s) format("woff2")}\n'
            'text{font-family:system-ui,-apple-system,"Segoe UI",sans-serif;font-weight:500}.i{font-family:Bricolage,"Helvetica Neue",Arial,sans-serif;font-kerning:none}' % font)


def line(words, x, y, size, color, room_for=ROOM):
    """One line of text, made smaller if it would run into the plant."""
    if not words:
        return ""
    size = min(size, room_for / wide(words))
    return '<text%s x="%d" y="%d" font-size="%.1f" fill="%s">%s</text>' % (' class="i"' * visitor.knows(words), x, y, size, color, html.escape(words))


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
            art = '<text class="i letter" x="%.2f" y="%d" font-size="%.1f" fill="%s"%s;animation-delay:%.2fs">%s</text>' % (x, y, size, color, style, .15 + i * .045, html.escape(letter))
            out += '<g class="d%d">%s</g>' % (i, art) if i in soft else art
        x += visitor.width(letter, size)
    return out, letters


def wrapped(text):
    """One line or two for a phone, and how big. The first one is as long as it can be, up to a comma if there is one."""
    words = text.split()
    for size in (17, 16, 15, 14):
        ways = [parts for parts in ([" ".join(words[:i]), " ".join(words[i:])] for i in range(len(words), 0, -1)) if max(wide(part, size) for part in parts) <= MOST]
        if ways:
            return size, [part for part in next((parts for parts in ways if not parts[1] or parts[0].endswith(",")), ways[0]) if part]
    return 14, [text]


def above(me, t):
    """The name and the lines below it, stacked up from the top of the ledge's side of the card. Returns where they start, too."""
    lines, y, out = [], -14, ""
    if me["fields"]:
        size, parts = wrapped(me["fields"])
        lines += [(part, size, t["quiet"], 22) for part in reversed(parts)]
    if me["role"]:
        lines.append((me["role"], 21, t["text"], 32 if lines else 0))
    for i, (words, size, color, _) in enumerate(lines):
        out += line(words, INSET, y, size, color, MOST)
        y -= lines[i + 1][3] if i + 1 < len(lines) else 38
    name = me["name"]
    size = min(46, MOST / ((visitor.width(name) if visitor.knows(name) else len(name) * .6) or 1))
    out += '<text%s x="%d" y="%d" font-size="%.1f" fill="%s" style="font-weight:700;letter-spacing:%.3fem">%s</text>' % (
        ' class="i"' * visitor.knows(name), INSET - 2, y, size, t["text"], visitor.TIGHT / 1000, html.escape(name))
    return '<g class="name">%s</g>' % out, y - 70


def card(theme, me, scene, waterings=6, flower=None, seed="", phone=False):
    """scene is what world.react returns: the move, every line of the round, and maybe that it's night or that there was a bug.

    For a phone it is the same scene without its left side, and the name is above it. The butterfly keeps to the flower there.
    """
    t, move, lines, bug = THEMES[theme], scene["move"], scene["lines"], scene.get("bug", False)
    dice = random.Random(seed)
    act = iris.play(move, random.Random(seed + move), lines, scene.get("night", False))
    waters = act["water"] is not None
    lower = 14 * (not me["role"]) + 14 * (not me["fields"])   # with less to say, the words sit a little lower
    if phone:
        name, top = above(me, t)
        letters, left = [], LEFT
    else:
        name, letters = title(me["name"], 142 + lower, t["text"], dice)
        top = left = 0
    size = W - left, H - top
    words, talking = speak(lines, theme)
    guest, shine, flying, sat, total = visitor.visit(room.perch(waterings, waters), letters, theme, dice)
    for i, x, _ in letters:
        if i in sat:
            flying += visitor.dip("d%d" % i, sat.pop(i), total, 2.3, 1.5 if i % 2 else -1.5) + ".d%d{transform-origin:%.1fpx %dpx}" % (i, x, 142 + lower)
    spoken = []
    for i, one in enumerate(lines):   # each thing once, with its label where that changes
        if not one["say"]:
            continue
        saying = (one["label"] + " " if one["label"] and (not i or one["label"] != lines[i - 1]["label"]) else "") + one["say"].replace("*", "")
        spoken += [saying] if saying not in spoken else []
    about = ". ".join(filter(None, (me["name"], me["role"], me["fields"]))) + ". Iris, a tiny housemate, says: " + ". ".join(spoken)
    below = "" if phone else line(me["role"], 46, 186 + lower, 20, t["text"]) + line(me["fields"], 46, (214 if me["role"] else 186) + lower, 16, t["quiet"])
    corner = ' x="%d" y="%d"' % (left, top) if phone else ""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{size[0]}" height="{size[1]}" viewBox="{left} {top} {size[0]} {size[1]}" role="img" aria-label="{html.escape(about)}">
<style>
{typeface()}{talking}
.letter{{animation:arrive .9s backwards}}.name{{animation:arrive 1.2s .2s backwards}}
{iris.css(act)}{room.css(act, bug)}{flying}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.sign1,.sign2,.sign3{{display:none}}}}
</style>
{iris.defs()}
{room.defs(theme, flower)}
<clipPath id="card"><rect{corner} width="{size[0]}" height="{size[1]}" rx="22"/></clipPath>
<g clip-path="url(#card)">
<rect{corner} width="{size[0]}" height="{size[1]}" fill="{t["paper"]}"/>
{room.behind(waters, waterings, flower, bug)}
{shine}
<g transform="translate({room.IRIS[0]} {room.IRIS[1]})">{iris.draw(act)}</g>
{room.water(waters)}
{room.grain(theme, left, top)}
{name}{below}
{words}
{guest}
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
    args.add_argument("--news", default="off", help="on, to read the front page of Hacker News")
    args.add_argument("--skip", default="", help="words that keep a headline out, with commas between them")
    args.add_argument("--readme", default="README.md", help="where the list of headlines goes, if it has a place for them")
    args.add_argument("--out", default="iris", help="the folder to save in")
    args.add_argument("--move", choices=iris.MOVES, help="try a move, without asking GitHub")
    args.add_argument("--say", nargs="+", default=["hi, i'm *Iris!*"], help="what Iris says with --move. *Stars* mark words in color")
    args.add_argument("--water", action="store_true", help="with --move: it waters the plant")
    args.add_argument("--song", default="", help='with --move: a song, like "*Yellow* by Coldplay"')
    args.add_argument("--headline", nargs="+", default=[], help="with --move: headlines for the newspaper")
    args.add_argument("--night", action="store_true", help="with --move: it listens with its eyes closed")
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
        waterings, seed = max(args.waterings, 1), me["name"] + args.move
        scene = dict(move=args.move, lines=world.lines(args.move, args.say, args.song, [(one, "") for one in args.headline], args.water, me["name"]), night=args.night, bug=args.bug)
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
        scene = world.react(found, args.user, stars, holidays, now, paper, songs, me["name"])
        waterings, seed = plant["waterings"], "%s %s" % (args.user.lower(), now.date())
        save(memory, json.dumps(keep, indent=1) + "\n")
    if flower == "language":
        flower = None if args.move else world.language(found)
    for theme in THEMES:
        save(os.path.join(args.out, theme + ".svg"), card(theme, me, scene, waterings, flower, seed))
        save(os.path.join(args.out, theme + "-phone.svg"), card(theme, me, scene, waterings, flower, seed, phone=True))
    print("%s: %s" % (scene["move"], " / ".join(one["say"] or "(the plant)" for one in scene["lines"])))


if __name__ == "__main__":
    main()
