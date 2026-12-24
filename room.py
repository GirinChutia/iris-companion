"""Everything around Iris: the light, the ledge, the plant it waters, and a ladybug.

The plant is an iris too. It grows one step for every day you commit, and the step is seen
happening: Iris waters it, it grows, and it stays that way. grain.png is the tooth of the
paper, a small tile laid over the whole card.
"""
import base64
import os

import iris

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 830, 300
PLANT = 524, 249     # where the pot stands
CAN = 573, 241.7     # where the can waits: Iris's hand reaches exactly here
FULL, NEXT = 6, 10   # the watering it blooms at, and the last one before Iris plants a new seed
VIOLET = "#9a86e2"
FLOWERS = {"pink": "#e0568f", "violet": "#7f67d6", "blue": "#3f8fd8", "gold": "#f0a51e", "coral": "#e8694a", "white": "#f1ece6"}
PETALS = FLOWERS["pink"]
LEDGE = {"light": ("#fffdf8", "#e6ddd0", "#f0eae0"), "dark": ("#514a50", "#343036", "#242126")}   # its top, its edge, and the edge lower down

# everything is lit from the upper left
ACROSS = {
    "tin": ((0, "#8069cc"), (.28, "#cfc3fb"), (.55, VIOLET), (1, "#4f3a9a")),
    "clay": ((0, "#cf6e52"), (.27, "#f5a585"), (.58, "#d9775a"), (1, "#8f3f2e")),
    "rim": ((0, "#dc7d60"), (.27, "#ffbb9d"), (.6, "#e68a6b"), (1, "#a24e3a")),
    "leafa": ((0, "#8cc58c"), (1, "#4b8152")),
    "leafb": ((0, "#4b8152"), (1, "#7fbb80")),
}
DOWN = {
    "spout": ((0, "#b5a5f1"), (1, "#6a53bb")),
}


def gradient(name, stops, down=False):
    return '<linearGradient id="%s"%s>%s</linearGradient>' % (
        name, ' x2="0" y2="1"' if down else "", "".join('<stop offset="%s" stop-color="%s"/>' % stop for stop in stops))


def fading(name, color, *stops):
    return '<radialGradient id="%s">%s</radialGradient>' % (name, "".join(
        '<stop offset="%s" stop-color="%s" stop-opacity="%s"/>' % (where, color, iris.num(much)) for where, much in stops))


def light(name, color, much):
    return fading(name, color, (0, much), (.45, much * .62), (.75, much * .18), (1, 0))


def petals(color):
    """The flower in one color, lighter where the sun falls and darker below."""
    def light(much):
        return iris.mix(color, "#ffffff", much)

    def dark(much):
        return iris.mix(color, "#1c1030", much)
    return dict(petal=((0, light(.52)), (1, dark(.02))), petalb=((0, light(.35)), (1, dark(.22))), fall=((0, light(.08)), (1, dark(.34))),
                back=dark(.25), low=dark(.36), side=dark(.05), top=light(.3), shine=light(.8))


def defs(theme, flower=None):
    dark = theme == "dark"
    dim = .5 if dark else 1
    top, edge, low = LEDGE[theme]
    with open(os.path.join(HERE, "grain.png"), "rb") as f:
        tile = base64.b64encode(f.read()).decode()
    return "<defs>%s</defs>" % "".join((
        *(gradient(name, stops) for name, stops in ACROSS.items()), *(gradient(name, stops, True) for name, stops in DOWN.items()),
        *(gradient(name, petals(flower or PETALS)[name], True) for name in ("petal", "petalb", "fall")),
        light("near", iris.GLOW[theme], .6 * dim), light("corner", iris.CORNER[theme], .4 * dim), light("low", VIOLET, .34 * dim),
        gradient("top", ((0, iris.mix(edge, top, .55)), (1, top)), True), gradient("edge", ((0, edge), (1, low)), True),
        '<linearGradient id="under" x2="0" y2="1"><stop stop-color="#1d0d05" stop-opacity="%s"/><stop offset="1" stop-color="#1d0d05" stop-opacity="0"/></linearGradient>'
        % (.6 if dark else .2),
        fading("cast", "#2a1409", (0, .34), (1, 0)),
        '<pattern id="grain" width="200" height="200" patternUnits="userSpaceOnUse" patternTransform="scale(.5)">'
        '<image width="200" height="200" href="data:image/png;base64,%s"/></pattern>' % tile))


def grain(theme):
    return '<rect width="%d" height="%d" fill="url(#grain)" opacity="%s"/>' % (W, H, .3 if theme == "dark" else .42)

# ---------------------------------------------------------------- the plant

# all of these grow up from 0,0, the middle of the soil
SEED = ('<path d="M-12 1Q-8-6 0-6T12 1Q0 5-12 1Z" fill="#54331f"/><path d="M-4-5C-5-12 1-15 5-11C8-7 3-3-1-3Z" fill="#d9a862"/>'
        '<path d="M-2-6C-2-10 1-12 3-11" stroke="#f3d7a0" stroke-width="1.6" fill="none" stroke-linecap="round"/>')
SPROUT = ('<path d="M0 2Q-2-8 0-18" stroke="url(#leafa)" stroke-width="4.5" fill="none"/><path d="M0-15C-5-26-15-27-20-23C-17-14-8-11 0-15Z" fill="url(#leafa)"/>'
          '<path d="M0-16C4-29 14-32 20-29C18-19 9-13 0-16Z" fill="url(#leafb)"/>')
LEAVES = ('<path d="M-9 1C-17-8-27-14-37-15C-32-4-20 3-7 3Z" fill="url(#leafb)"/>'
          '<path d="M-4 0C-15-16-22-32-25-52C-10-40-1-20 3 0Z" fill="url(#leafa)"/><path d="M-4 0C-13-16-20-32-25-52C-17-36-7-18-1 0Z" fill="#a8d9a3" opacity=".75"/>'
          '<path d="M1 0C6-20 16-34 29-42C28-26 17-8 9 0Z" fill="url(#leafb)"/><path d="M5 0C12-16 20-30 29-42C28-26 17-8 9 0Z" fill="#3f7047" opacity=".6"/>')
STALK = '<path d="M0 2Q-3-28 0-54" stroke="#6aa56d" stroke-width="5" fill="none"/><path d="M-1 2Q-4-28-1-54" stroke="#a8d9a3" stroke-width="1.4" fill="none" opacity=".8"/>'
BUD = '<path d="M0-52C-8-59-7-73 0-81C7-73 8-59 0-52Z" fill="url(#petal)"/><path d="M-5.5-51C-7-60-3-65 0-68C3-65 7-60 5.5-51Z" fill="url(#leafa)"/>'
FLOWER = ('<path d="M-3-1C-18-6-20-21-12-30C-3-24 0-10-1 0Z" fill="url(#petalb)"/><path d="M3-1C18-6 20-21 12-30C3-24 0-10 1 0Z" fill="{back}"/>'
          '<path d="M0 2C-11-8-12-26 0-37C12-26 11-8 0 2Z" fill="url(#petal)"/><path d="M0-1Q-3-18 0-33" stroke="{shine}" stroke-width="1.6" opacity=".7" fill="none" stroke-linecap="round"/>'
          '<path d="M-1-4C-15-10-31-3-30 12C-19 18-5 11-1-2Z" fill="url(#fall)"/><path d="M-3-4C-14-8-26-4-28 6C-19 1-10-1-3-1Z" fill="{top}"/>'
          '<path d="M1-4C15-10 31-3 30 12C19 18 5 11 1-2Z" fill="{low}"/><path d="M3-4C14-8 26-4 28 6C19 1 10-1 3-1Z" fill="{side}"/>'
          '<path d="M0-4C-11 3-10 18 0 24C10 18 11 3 0-4Z" fill="url(#fall)"/><path d="M0-4C-8 1-9 9-7 15C-5 8-3 3 0 0Z" fill="{top}"/>'
          '<path d="M-7 0Q-15 1-19 7M7 0Q15 1 19 7M0 2V13" stroke="#ffd45c" stroke-width="3.2" stroke-linecap="round" fill="none"/>')
POT = ('<path d="M-19-28L-14-1A14 4.5 0 0 0 14-1L19-28Z" fill="url(#clay)"/><path d="M-18.5-26A19 6 0 0 0 18.5-26L18-22A18 6 0 0 1-18-22Z" fill="#5e2417" opacity=".35"/>'
       '<path d="M-22-36V-28A22 6.5 0 0 0 22-28V-36Z" fill="url(#rim)"/><ellipse cy="-36" rx="22" ry="6.5" fill="#ffc7ac"/><ellipse cy="-35.5" rx="18.5" ry="4.9" fill="#3c2219"/>'
       '<path d="M-18-35A18.5 4.9 0 0 1 18-35A19 7 0 0 0-18-35Z" fill="#1f0f0a" opacity=".6"/>')


def leaves(size):
    return '<g transform="scale(%s)">%s</g>' % (size, LEAVES)


def grown(step, color=None):
    """The plant at each step, from an empty pot to a flower."""
    tall = leaves(1.08) + STALK
    return ("", SEED, SPROUT, leaves(.7), leaves(.95), tall + BUD, tall + '<g transform="translate(0 -56)">%s</g>' % FLOWER.format(**petals(color or PETALS)))[step]


def step_of(waterings):
    return (waterings - 1) % NEXT + 1


def perch(waterings, watered=False):
    """Where the butterfly sits: on the flower or the bud, and until then on the edge of the pot.

    On a watering day the last step has yet to grow when it sets off, so it sits where both fit.
    """
    step = step_of(waterings)
    if step >= FULL:
        return (526, 175.5) if watered and step == FULL else (528, 171.2)
    return (524, 176.5) if step == FULL - 1 and not watered else (537, 226.5)


def plant(waterings, watered, color=None):
    """The pot. When Iris is there to water it, the latest step is seen happening, once, and stays."""
    step = step_of(waterings)
    now = grown(min(step, FULL), color)
    if watered and step == FULL:   # only the bud changes
        now = ('%s<g class="was" opacity="0">%s</g><g transform="translate(0 -56)"><g class="now">%s</g></g>' % (leaves(1.08) + STALK, BUD, FLOWER.format(**petals(color or PETALS))))
    elif watered and step < FULL:
        now = '<g class="was" opacity="0">%s</g><g class="now">%s</g>' % (grown(step - 1), now)
    return '<g transform="translate(%s %s) scale(.62)">%s<g transform="translate(0 -34)"><g class="perk">%s</g></g></g>' % (*PLANT, POT, now)

# ---------------------------------------------------------------- the rest


def spot(move):
    """Where Iris stands, and how big. The jumps and signs need a little more room."""
    if iris.MOVES[move].get("waters"):
        return 716, 251, 1.04
    return (694, 250, .92) if iris.MOVES[move].get("confetti") else (706, 250, 1)


def shadow(x, y, w):
    return '<ellipse cx="%s" cy="%s" rx="%s" ry="5" fill="url(#cast)"/><ellipse cx="%s" cy="%s" rx="%s" ry="2.8" fill="#1d0d05" opacity=".3"/>' % (x + w, y, w * 2, x, y, w)


def behind(move, waterings, flower=None, bug=False):
    return ('<ellipse cx="735" cy="150" rx="330" ry="215" fill="url(#near)"/><ellipse cx="850" cy="20" rx="250" ry="170" fill="url(#corner)"/>'
            '<ellipse cx="505" cy="300" rx="270" ry="150" fill="url(#low)"/>'
            '<path d="M482 276H830V300H508Z" fill="url(#under)"/><path d="M468 262H830V280H478Q468 280 468 272Z" fill="url(#edge)"/>'
            '<path d="M498 230H830V263H476Q466 263 468 255Q484 232 498 230Z" fill="url(#top)"/>'
            + shadow(*PLANT, 10) + plant(waterings, iris.MOVES[move].get("waters"), flower)
            + '<g class="rest">%s<g transform="translate(%s %s) scale(.884)">%s</g></g>' % (shadow(574, 251, 10), *CAN, iris.CAN)
            + (LADYBUG if bug else ""))


def water(move):
    """Three drops, in front of everything."""
    if not iris.MOVES[move].get("waters"):
        return ""
    return "".join('<path class="drop" style="animation-delay:%.2fs" d="M%d 210q3.4 5 0 7.4q-3.4-2.4 0-7.4Z" fill="#58ade0" opacity="0"/>'
                   % (1.5 + i * .16, 531 + i % 2 * 4) for i in range(3))


LADYBUG = (
    '<g class="bug" style="transform:translate(500px,257px)"><g class="legs"><path d="M-5 2l-2 3M0 3v3M4 2l2 3" stroke="#2a211f" stroke-width="1.4" stroke-linecap="round"/>'
    '<ellipse cx="7" cy="-1" rx="3.4" ry="3.2" fill="#2a211f"/><path d="M8-4q1-3 3-3M9-3q3-1 4-1" stroke="#2a211f" stroke-width=".9" fill="none" stroke-linecap="round"/>'
    '<path d="M-9 3C-10-8 6-10 7 3Z" fill="#e5543f"/><path d="M-7-2C-5-6 1-6.500 3-4" fill="none" stroke="#fff" stroke-opacity=".5" stroke-width="1.3" stroke-linecap="round"/>'
    '<path d="M-4 0h.1M1.500-2h.1M3 1h.1" stroke="#2a211f" stroke-width="2.6" stroke-linecap="round"/></g></g>').replace(".500", ".5")
CRAWL = """
.bug{animation:bug 34s linear infinite}@keyframes bug{0%,6%{transform:translate(500px,257px)}44%,49%{transform:translate(612px,257px)}50%,55%{transform:translate(612px,257px) scaleX(-1)}93%,99%{transform:translate(500px,257px) scaleX(-1)}100%{transform:translate(500px,257px)}}
.legs{animation:legs .3s linear infinite}@keyframes legs{50%{transform:translateY(-.7px)}}"""


def css(move, bug=False):
    """Timed to the move that waters: the can is in Iris's hand from 32.3% to 47%, and the plant grows at 41%."""
    if not iris.MOVES[move].get("waters"):
        return CRAWL if bug else ""
    return (CRAWL if bug else "") + """
.rest{animation:rest 26s 1.5s step-end infinite}@keyframes rest{0%,47%{opacity:1}32.3%{opacity:0}}
.was{animation:was 26s 1.5s both}@keyframes was{0%,41%{opacity:1}42%,100%{opacity:0}}
.now{animation:now 26s 1.5s both}@keyframes now{0%,41%{transform:scale(.55);opacity:0}42%{opacity:1}45%{transform:scale(1.16)}47.5%,100%{transform:none;opacity:1}}
.perk{animation:perk 26s 1.5s ease-in-out infinite}@keyframes perk{0%,41%,52%,100%{transform:none}43%{transform:scale(1.08,.92)}45%{transform:rotate(-5deg)}47%{transform:rotate(4deg)}49.5%{transform:rotate(-2deg)}}
.drop{animation:drop 26s ease-in infinite}@keyframes drop{0%,36.4%,43.5%,100%{transform:none;opacity:0}36.5%,38.3%,40.1%{transform:none;opacity:1}38.2%,40%,41.8%{transform:translateY(12px);opacity:.9}43.4%{transform:translateY(12px);opacity:0}}"""
