"""Iris, the small screen-faced companion on the card, and its moves.

An SVG in a README can't run 3D or scripts, so the body is a stack of thin slices. Each slice
knows its depth, and the keyframes worked out here shift and narrow it the way a turn would.
With animation off, every move rests in a pose that still makes sense.
"""
import re
from math import ceil, cos, radians, sin, sqrt

# shell light, middle and dark, screen top and bottom, face, cheeks, hands and feet,
# and the light around it: beside Iris on a dark and a light card, then in the corner of each
COLORS = {
    "oat latte": "#f6e9d5 #e2c9a6 #bd9a73 #4a352b #2f211b #ffeccf #f79a7e #ee8a68 #d9795a #ffc2a3 #c9689a #f7a9bd",
    "lavender": "#d6ccfb #b3a3ee #8b79cf #3a3058 #251d3d #ffeedb #ff9d95 #f4a05f #b3a3ee #b3a3ee #f4a05f #f4a05f",
    "peach": "#ffdcc4 #f8b594 #d98a69 #4b2f33 #321e24 #fff0dc #ff8f80 #5fa39b #f8b594 #f8b594 #5fa39b #5fa39b",
    "sage": "#d8e6cb #afc79d #83a072 #2f3d33 #1d2821 #fdf3d7 #f5a58c #ef9270 #afc79d #afc79d #ef9270 #ef9270",
    "misty blue": "#d3e2f3 #a6c1e0 #7996bd #2c3a52 #1b2538 #fff0da #ff9f95 #f2a05e #a6c1e0 #a6c1e0 #f2a05e #f2a05e",
    "dusty rose": "#f8d6da #e5a9b3 #bd7d8b #452c3b #2d1b27 #ffeedd #ff8f93 #6d8fcf #e5a9b3 #e5a9b3 #6d8fcf #6d8fcf",
}


def wear(color):
    """Pick the color everything below is drawn in."""
    global LIGHT, MID, DARK, SCREEN, FACE, BLUSH, LIMBS, GLOW, CORNER
    LIGHT, MID, DARK, top, bottom, FACE, BLUSH, LIMBS, *light = COLORS[color].split()
    SCREEN = top, bottom
    GLOW, CORNER = dict(zip(("dark", "light"), light)), dict(zip(("dark", "light"), light[2:]))


wear("oat latte")
CONFETTI = "#f2a672", "#ffd46a", "#8fb3d9", "#f79a9a", "#a9c99a"
SIGNS = "#f2704f", "#3fae87", "#9b76ee"                                     # the three signs that pop up beside it
CHECK, PLUS, STAR = "M-14 1L-4 11L15-12", "M0-14V14M-14 0H14", "M0-17L5-6 17-5 8 3 11 15 0 9-11 15-8 3-17-5-5-6Z"
NOTE = "M-7 11V-10L11-14V7M-11 12h.1M7 8h.1"
DEPTH, SLICES = 34, 21     # half the body's depth, and how many slices make it


def mirror(keys):
    return [(t, -x, y, -tilt) for t, x, y, tilt in keys]


STEP, STEPS = .33, 8


def stroll(start, here, there):
    return [(start + STEP * i, here + (there - here) * i / STEPS) for i in range(1, STEPS + 1)]


def bob(start, high, low=None):
    """One bounce for every step, or a sway from side to side when low is given."""
    keys = [(start, 0)]
    for i in range(STEPS):
        keys += [(start + STEP * (i + .5), high if low is None or i % 2 else low)] + ([(start + STEP * (i + 1), 0)] if low is None else [])
    return keys if low is None else keys + [(start + STEP * STEPS, 0)]


def swing(start, side):
    return [(start + STEP * (i + .5), 7 * (side if i % 2 else -side), -4, 10 * (side if i % 2 else -side)) for i in range(STEPS)] + [(start + STEP * STEPS + .1, 0, 0, 0)]


CHEER = [(0, 0, 0, 0), (.22, 4, 18, 8), (.45, -6, -16, -14), (.67, 2, 12, 6), (.85, -6, -16, -14), (1.07, 4, 14, 8), (1.5, 10, 48, 16), (1.9, -6, -28, -20),
         (2.4, -2, -8, -6), (2.55, 4, 20, 8), (2.85, -6, -14, -12), (3.2, 0, 2, 0), (3.8, -4, -11, -10), (4.4, 1, 5, 4), (5, -4, -11, -10), (5.6, 1, 5, 4),
         (6.2, -4, -11, -10), (6.8, 1, 5, 4), (7.4, -4, -11, -10), (8, 0, 0, 0)]
# under the chin, where it hides nothing, and then a jump
CLAP = [(2.25, -6, 48, 12), (2.5, 42, 73, 0), (2.7, 66, 75, 0), (2.92, 40, 72, 0), (3.12, 66, 75, 0), (3.34, 40, 72, 0), (3.52, 60, 78, 0),
        (3.75, 0, 40, 0), (4, -4, -24, -18), (4.5, -2, -12, -10), (4.7, 2, 16, 8), (4.95, -5, -16, -14), (5.25, 0, 4, 2), (5.6, -2, -8, -6), (6, 0, 0, 0)]

# ---------------------------------------------------------------- the moves

# turns, tips and rolls are in degrees, lift is height off the ground: lists of (second, value).
# across is how far Iris is from its spot, and steps are when it sets off.
# hands are (across, down, forward) from the middle of the body. "then" is the second face. "sign" pops up beside Iris.
# left and right are where each hand goes from there: (second, across, down, tilt).
# a walk to the plant, some water, and the walk home. room.py times the water and the growing to it
WATER = dict(
    seconds=13, steps=(.5, 9.6), smile=[(5.6, 9.1)],
    across=[(0, 0), (.5, 0)] + stroll(.5, 0, -66) + stroll(9.6, -66, 0) + [(13, 0)],
    turn=[(0, 0), (.6, -36), (3.2, -36), (3.7, -12), (8.9, -12), (9.7, 36), (12.2, 36), (12.9, 0), (13, 0)],
    lift=[(0, 0)] + bob(.5, 3.6) + [(8.2, 0), (8.35, 0), (8.6, 13), (8.85, 0)] + bob(9.6, 3.6) + [(13, 0)],
    roll=[(0, 0)] + bob(.5, 4.2, -4.2) + [(3.8, 0), (4.6, -3), (7.2, -3), (7.8, 0)] + bob(9.6, 4.2, -4.2) + [(13, 0)],
    stretch=[(0, 1)] + [(t, 1 + (.03 if y else -.035)) for t, y in bob(.5, 1)[1:-1]] + [(3.3, 1), (8.1, 1), (8.32, .87), (8.55, 1.08), (8.85, .9), (9.05, 1.03), (9.25, 1), (9.6, 1)]
            + [(t, 1 + (.03 if y else -.035)) for t, y in bob(9.6, 1)[1:-1]] + [(12.4, 1), (13, 1)],
    left=[(0, 0, 0, 0), (.5, 0, 0, 0)] + swing(.5, 1) + [(3.5, 0, 0, 0), (3.9, 24, 24, 0), (4.1, 24, 24, 0), (4.7, 6, -28, 4), (5, 6, -30, -38), (6.9, 6, -30, -38),
          (7.2, 6, -28, 4), (7.8, 24, 24, 0), (8, 24, 24, 0), (8.3, 4, 30, 6), (8.6, -10, -26, -16), (8.9, 0, 8, 4), (9.3, 0, 0, 0)] + swing(9.6, 1) + [(13, 0, 0, 0)],
    right=[(0, 0, 0, 0), (.5, 0, 0, 0)] + swing(.5, -1) + [(8.1, 0, 0, 0), (8.3, -4, 24, -6), (8.6, 10, -26, 16), (8.9, 0, 8, -4), (9.3, 0, 0, 0)] + swing(9.6, -1) + [(13, 0, 0, 0)])
# more time: the water runs for longer, and then it stays to look at what has grown
POURS, LOOKS = (5.9, 5.5), (9.3, 2)


def longer(t):
    return t + sum(more for after, more in (POURS, LOOKS) if t > after)


WATER.update({name: [(longer(key[0]), *key[1:]) for key in keys] for name, keys in WATER.items() if name not in ("seconds", "steps", "smile")},
             seconds=longer(WATER["seconds"]), steps=tuple(map(longer, WATER["steps"])), smile=[(10.5, 16.5)])
HELD_FROM, HELD_TO = 4, longer(7.8)       # when the can is in its hand
DRIPS = 5.1, longer(6.6)                  # when water comes out of it

MOVES = {
    "chill": dict(seconds=0, hands=((-78, 36, 18), (78, 36, 18)), blush=.45, face=dict(size=.95, mouth="soft"), then=dict(eyes="happy", mouth="soft")),
    "confident": dict(
        seconds=9, hands=((-88, 2, 20), (66, 30, 38)), blush=.3, thumb=True, sign=CHECK,
        face=dict(size=1.08, eyes="wink", mouth="grin", look=(-1, 0)), then=dict(size=1.08, mouth="grin", look=(-1, 0)), faces=[(0, 2.4), (3.8, 5.9), (6.8, 9)], calm=True,
        tip=[(0, 0), (.5, -10), (1.6, 360), (2.2, 360), (2.6, 350), (8, 350), (8.7, 360), (9, 360)],
        lift=[(0, 0), (.5, 0), (1.05, 32), (1.6, 0), (9, 0)],
        left=[(0, 10, 34, 0), (.45, 10, 42, 12), (.8, -4, 6, -20), (1.5, -2, -4, -14), (1.7, 6, 36, 8), (2.1, 10, 34, 0), (2.5, -10, -18, -16), (2.75, -3, -5, 2),
              (2.95, -6, -10, -5), (5.6, -6, -10, -5), (6, -5, 0, 0), (6.3, -8, -16, -10), (6.6, -6, -10, -5), (8.1, -6, -10, -5), (8.7, 10, 34, 0), (9, 10, 34, 0)],
        right=[(0, 0, 0, 0), (.45, 4, 10, -8), (.8, 16, -16, 16), (1.5, 14, -20, 12), (1.7, 5, 8, -6), (2.1, 0, 0, 0), (9, 0, 0, 0)],
        roll=[(0, 0), (2.1, 0), (2.6, -4), (4, -4), (4.6, 0), (5.8, 0), (6.2, -4), (6.9, -4), (7.5, 0), (9, 0)],
        stretch=[(0, 1), (.45, .85), (.75, 1.13), (1.4, 1.04), (1.66, .85), (1.92, 1.09), (2.15, .95), (2.4, 1.03), (2.7, 1.02), (8, 1.02),
                 (8.7, 1), (9, 1)],
        ),
    "joyful": dict(
        seconds=6, hands=((-82, -26, 40), (82, -26, 40)), blush=.75, sign=STAR,
        face=dict(eyes="happy", mouth="open"), then=dict(mouth="soft"), calm=True,
        turn=[(0, 0), (.5, -26), (1, 26), (1.5, -26), (2, 0), (3.6, 0), (4.6, 360), (6, 360)],
        lift=[(0, 0), (.25, 9), (.5, 0), (.75, 9), (1, 0), (1.25, 9), (1.5, 0), (2, 0), (2.35, 5), (2.65, 0), (2.95, 5), (3.3, 0),
              (3.6, 0), (4.1, 32), (4.6, 0), (6, 0)],
        roll=[(0, 0), (.5, -9), (1, 9), (1.5, -9), (2, 0), (4.7, 0), (5.1, 5), (5.5, -5), (6, 0)],
        left=[(0, 0, 0, 0), (.5, -6, 22, 14), (1, -2, -22, -12), (1.5, -6, 22, 14), (1.95, -6, 0, 0)] + CLAP,
        right=[(0, 0, 0, 0), (.5, 2, -22, 12), (1, 6, 22, -14), (1.5, 2, -22, 12), (1.95, 6, 0, 0)] + mirror(CLAP),
        stretch=[(0, 1), (.25, 1.05), (.5, .92), (.75, 1.05), (1, .92), (1.25, 1.05), (1.5, .92), (2, 1), (3.3, 1), (3.6, .86), (3.9, 1.12), (4.5, 1.03),
                 (4.7, .86), (4.95, 1.08), (5.2, .97), (5.5, 1), (6, 1)],
       ),
    "excited": dict(
        seconds=8, hands=((-86, -30, 14), (86, -30, 14)), blush=.55, sign=PLUS,
        face=dict(size=1.08, mouth="open", look=(0, -3)), then=dict(eyes="happy", mouth="soft"),
        turn=[(0, 0), (.4, -20), (.9, 20), (1.5, -14), (2.5, 360), (8, 360)],
        lift=[(0, 0), (.25, 0), (.45, 15), (.65, 0), (.85, 15), (1.05, 0), (1.5, 0), (1.95, 32), (2.45, 0), (8, 0)],
        roll=[(0, 0), (.45, -7), (.85, 7), (1.3, 0), (2.6, 0), (3.1, 3), (3.5, -3), (3.9, 0), (8, 0)],
        stretch=[(0, 1), (.22, .86), (.45, 1.06), (.67, .86), (.85, 1.06), (1.07, .88), (1.2, 1), (1.5, .85), (1.75, 1.12), (2.35, 1.03), (2.55, .86),
                 (2.8, 1.08), (3.05, .96), (3.3, 1), (8, 1)],
        left=CHEER, right=mirror(CHEER)),
}
# a holiday is the same dance, with confetti in place of the signs
MOVES["party"] = dict(MOVES["joyful"], sign=None, confetti=True)


def nodding(side):
    return [(i * .5, 0, -5 if i % 2 else 3 * (0 < i < 8), side * (6 if i % 4 == 1 else -4 if i % 4 == 3 else 0)) for i in range(9)]


def slower(part, by, lift=1.0):
    """The same, taking its time."""
    out = {name: [(k[0] * by, *k[1:]) for k in keys] if isinstance(keys, list) and name != "smile" else keys for name, keys in part.items()}
    out["smile"] = [(a * by, b * by) for a, b in part.get("smile", [])]
    return dict(out, seconds=part["seconds"] * by, lift=[(t, up * lift) for t, up in out.get("lift", [(0, 0)])])


# ---------------------------------------------------------------- the small things in between

# each starts and ends at rest, so they can follow each other in any order. "smile" is when the second face shows.
# hands here are for a hand that hangs low: play() makes them smaller for one that is already up
UP = [(0, 0, 0, 0), (.6, -4, -50, -10), (1.1, -8, -62, -16), (2.2, -8, -62, -16), (2.9, 0, -10, -2), (3.2, 0, 0, 0)]
FLICK = [(0, 0, 0, 0), (.25, 0, 10, 4), (.5, -6, -16, -12), (.8, 0, 8, 4), (1.05, -6, -14, -10), (1.4, 0, 4, 0), (1.7, 0, 0, 0)]
GESTURES = {
    "look": dict(seconds=5, turn=[(0, 0), (.7, -26), (1.9, -26), (2.9, 26), (4.1, 26), (5, 0)], roll=[(0, 0), (.7, 2), (2, 2), (2.9, -2), (4.1, -2), (5, 0)]),
    "sway": dict(seconds=4, roll=[(0, 0), (.7, -6), (1.6, 6), (2.5, -5), (3.3, 3), (4, 0)], turn=[(0, 0), (.7, -7), (1.6, 7), (2.5, -6), (4, 0)], smile=[(.6, 3.2)]),
    "tilt": dict(seconds=4, roll=[(0, 0), (.6, 9), (2.6, 9), (3.3, -2), (4, 0)], turn=[(0, 0), (.6, 14), (2.6, 14), (3.4, 0), (4, 0)]),
    "nod": dict(seconds=3, tip=[(0, 0), (.4, 13), (.8, 0), (1.2, 13), (1.7, 0), (3, 0)], stretch=[(0, 1), (.4, .97), (.8, 1.01), (1.2, .97), (1.7, 1), (3, 1)], smile=[(.3, 2)]),
    "hop": dict(seconds=2, pop=True, lift=[(0, 0), (.25, 0), (.5, 15), (.75, 0), (1.05, 11), (1.3, 0), (2, 0)], left=FLICK, right=mirror(FLICK), smile=[(.2, 1.6)],
                stretch=[(0, 1), (.22, .88), (.45, 1.07), (.78, .89), (1, 1.05), (1.33, .93), (1.6, 1.02), (2, 1)]),
    "stretch": dict(seconds=4, stretch=[(0, 1), (.4, .94), (1.1, 1.07), (2.2, 1.075), (2.9, .96), (3.3, 1.01), (4, 1)], left=UP, right=mirror(UP), smile=[(.8, 2.6)]),
    "spin": dict(seconds=3, pop=True, turn=[(0, 0), (.35, -16), (1.5, 360), (3, 360)], lift=[(0, 0), (.35, 0), (.9, 26), (1.5, 0), (3, 0)], left=FLICK, right=mirror(FLICK), smile=[(1.6, 3)],
                 stretch=[(0, 1), (.33, .87), (.6, 1.1), (1.4, 1.02), (1.6, .87), (1.9, 1.06), (2.2, .98), (2.5, 1), (3, 1)]),
}


def hello(right=False, out=0):
    """Hi! One hand straight up with its fingers open, and a quick little wiggle. Further out when something is in the way."""
    up = -10 - out
    hand = [(0, 0, 0, 0), (.18, up * .7, -20, 0), (.42, up, -80, -4)] + [(.6 + i * .19, up, -78, 17 if i % 2 else -19) for i in range(6)] + [
        (1.8, up, -78, -4), (2.25, up, -78, -4), (2.65, up * .7, -14, 0), (3, 0, 0, 0)]
    side = -1 if right else 1
    return dict(seconds=3, turn=[(0, 0), (.5, -9 * side), (2.2, -9 * side), (3, 0)], roll=[(0, 0), (.45, 5 * side), (2.2, 5 * side), (2.9, 0), (3, 0)],
                lift=[(0, 0), (.15, 0), (.4, 9), (.65, 0), (3, 0)], stretch=[(0, 1), (.15, .93), (.4, 1.05), (.68, .96), (.95, 1), (3, 1)],
                smile=[(.4, 2.4)], open=int(bool(right)), **{"right" if right else "left": mirror(hand) if right else hand})


def clapping(home, side):
    """Under the chin, wherever the hand was before."""
    x, y = home
    return [(0, 0, 0, 0)] + [(.4 + i * .21, side * (17 if i % 2 else 44) - x, (49 if i % 2 else 45) - y, 0) for i in range(11)] + [(2.95, 0, 0, 0), (3, 0, 0, 0)]


APPLAUSE = dict(seconds=3, clap=True, lift=[(0, 0), (.3, 0)] + [(.4 + i * .21, 6 * (i % 2)) for i in range(11)] + [(2.8, 0), (3, 0)],
                roll=[(0, 0), (.6, -3), (1.4, 3), (2.2, -3), (2.8, 0), (3, 0)], smile=[(.3, 2.8)])


def beat(seconds=4, lift=5):
    return [(i / 2, lift * (i % 2)) for i in range(seconds * 2 + 1)]


def swaying(side):
    """A hand up in the air, from side to side with the music."""
    return [(0, 0, 0, 0), (.3, -16, -30, -8)] + [(.6 + i * .5, -9 + (-7 if i % 2 else 7) * side, -92, -16 if i % 2 else 10) for i in range(6)] + [(3.5, -16, -34, -8), (4, 0, 0, 0)]


def both(keys):
    return dict(left=keys, right=mirror(keys))


# what it takes to change from one thing to the next. the headphones and the newspaper move with these: see props
PUT_ON = dict(seconds=1.5, **both([(0, 0, 0, 0), (.45, -10, -64, -10), (.95, -8, -42, -4), (1.5, 0, 6, 0)]))
TAKE_OFF = dict(seconds=1.5, **both([(0, 0, 0, 0), (.55, -8, -48, -4), (1.05, -10, -70, -10), (1.5, 0, -6, 0)]))
PICK_UP = dict(seconds=1.2, **both([(0, 0, 0, 0), (.5, 28, 34, 0), (1.2, 28, -8, 0)]))
PUT_DOWN = dict(seconds=1.2, **both([(0, 0, 0, 0), (.7, 0, 42, 0), (1.2, -28, 8, 0)]))
SHORT = dict(seconds=3, lift=beat(3), roll=[(0, 0), (.5, -4), (1, 0), (1.5, 4), (2, 0), (2.5, -4), (3, 0)], stretch=[(0, 1)] + [(i / 2, 1.02 if i % 2 else .97) for i in range(1, 6)] + [(3, 1)])
# with music, every one of them stays on the beat
STEPS_TO = {
    "beat": dict(seconds=4, turn=[(0, 0), (1, 9), (3, -9), (4, 0)], lift=beat(), roll=[(0, 0), (.5, -5), (1, 0), (1.5, 5), (2, 0), (2.5, -5), (3, 0), (3.5, 5), (4, 0)],
                 stretch=[(0, 1)] + [(i / 2, 1.025 if i % 2 else .965) for i in range(1, 8)] + [(4, 1)], left=nodding(1), right=nodding(-1)),
    "wide": dict(seconds=4, roll=[(0, 0), (.5, -9), (1.5, 9), (2.5, -9), (3.5, 6), (4, 0)], lift=[(0, 0), (1, 9), (2, 0), (3, 9), (4, 0)], left=nodding(1), right=nodding(-1)),
    "around": dict(seconds=4, turn=[(0, 0), (.6, -27), (1.6, -27), (2.4, 27), (3.3, 27), (4, 0)], lift=beat(), left=nodding(1), right=nodding(-1)),
    "chin": dict(seconds=4, tip=[(i / 2, 11 * (i % 2)) for i in range(9)], roll=[(0, 0), (1, 4), (3, -4), (4, 0)]),
    "air": dict(seconds=4, lift=beat(lift=7), roll=[(0, 0), (1, -6), (1.5, 6), (2, -6), (2.5, 6), (3, -3), (4, 0)], left=swaying(1), right=mirror(swaying(-1))),
    "spin": dict(GESTURES["spin"], seconds=4, turn=GESTURES["spin"]["turn"][:-1] + [(4, 360)], lift=[(0, 0), (.35, 0), (.9, 11), (1.5, 0), (2, 5), (2.5, 0), (3, 5), (3.5, 0), (4, 0)],
                 stretch=GESTURES["spin"]["stretch"][:-1] + [(4, 1)], left=FLICK + [(4, 0, 0, 0)], right=mirror(FLICK) + [(4, 0, 0, 0)]),
}


def play(name, dice, lines, night=False):
    """What Iris does, line by line: see world.lines. Every card starts with hi.

    A line's cue says what it is about: the news of the move ("main"), your stars ("stars"), time for the plant ("water"),
    a song ("music") or a headline ("news"). In between come small things, in an order of their own every day.
    """
    lines = list(lines) * ceil(28 / sum(line["lasts"] for line in lines))
    main, total = MOVES[name], round(sum(line["lasts"] for line in lines))
    deck = ["look", "sway", "tilt", "nod", "stretch"] + (["spin", "hop"] if name == "party" else [])
    dance = ["beat", "wide", "around", "chin"] + ([] if night else ["air", "spin"])
    dice.shuffle(deck)
    dice.shuffle(dance)
    rest = {one: main[one][0][1:] if one in main else (1 if one == "stretch" else 0,) for one in ("turn", "tip", "lift", "roll", "stretch", "left", "right")}
    # when the hands are not needed they hang at its sides, where the can is easy to reach
    rest.update({one: (side * 78 - x, 36 - y, 0) for one, side, (x, y, _) in zip(("left", "right"), (-1, 1), main["hands"])})
    channels = {one: [(0, *home)] for one, home in rest.items()}
    channels["across"] = [(0, 0)]
    out = dict(main, pops={}, steps=[], open=[], water=None, songs=[], papers=[], headlines=[], night=night, seconds=total)
    big, smiles = [], []   # when the first face of a calm move shows, and when the second one of another does

    def pop(shape, start, lasts):
        out["pops"].setdefault(shape, []).append((start, lasts))

    def do(part, start):
        """Add a part, and say when it's over."""
        whole = part is main
        for one, keys in channels.items():
            home, moves = keys[-1][1:], part.get(one)
            if part.get("clap") and one in ("left", "right"):
                x, y, _ = main["hands"][one == "right"]
                moves = clapping((x + home[0], y + home[1]), 1 if one == "right" else -1)
            if not moves:
                continue
            if whole and one in ("left", "right"):
                if moves[0][1:] != home:   # up for the big move, and down again after it
                    keys += [(start - .7, *home)]
                keys += [(start + k[0], *k[1:]) for k in moves]
                if moves[-1][1:] != home:
                    keys += [(start + part["seconds"] + .8, *home)]
            elif one in ("left", "right"):
                keys += [(start, *home)] + [(start + t, home[0] + x, home[1] + y, home[2] + tilt) for t, x, y, tilt in moves]
            elif one in ("turn", "tip"):   # a whole turn later it stands the same way
                keys += [(start, *home)] + [(start + t, home[0] + v) for t, v in moves]
            else:
                keys += [(start, *home)] + [(start + k[0], *k[1:]) for k in moves]
        if not main.get("calm"):
            smiles.extend((start + a, start + b) for a, b in (main.get("faces", []) if whole else part.get("smile", [])))
        elif whole or part.get("clap") and not main.get("thumb"):   # the big face is for the big moves
            edges = [0, *(edge for window in (main.get("faces", []) if whole else []) for edge in window), part["seconds"]]
            big.extend((start + a, start + b) for a, b in zip(edges[::2], edges[1::2]) if b > a)
        if part.get("clap"):
            pop(STAR, start, part["seconds"])
        elif whole and main.get("sign") or part.get("pop") and main.get("confetti") or whole and main.get("confetti"):
            pop(main.get("sign") or "confetti", start, part["seconds"])
        out["steps"] += [start + t for t in part.get("steps", ())]
        if "open" in part:
            out["open"].append((start, part["open"]))
        if part is WATER:
            out["water"] = start
        return start + part["seconds"]

    def small(most, calm=False):
        """The next small thing, a little quicker when there isn't much time."""
        for one in deck:
            part = GESTURES[one]
            if part["seconds"] * .7 <= most and not (calm and part.get("pop")):
                deck.remove(one)
                deck.append(one)
                return slower(dict(part, left=None if main.get("thumb") else part.get("left")), min(1, most / part["seconds"]))

    def listen(start, end):
        """On with the headphones, a dance, and off again."""
        out["songs"].append((start, end))
        now, end, bar = do(PUT_ON, start), end - TAKE_OFF["seconds"], 7 if night else 4
        while end - now >= bar:
            step = dance.pop(0)
            dance.append(step)
            if round((now - start) / bar) % 2 == 0:   # notes come up now and then
                pop(NOTE, now, 4)
            now = do(slower(STEPS_TO[step], 1.75, .5) if night else STEPS_TO[step], now)
        if end - now > 2:
            now = do(slower(SHORT, (end - now) / 3, .5 if night else 1), now)
        do(TAKE_OFF, end)

    def read(start, end, times):
        """Up with the newspaper, a look at each headline, and away with it. Both hands are busy, so it only moves a little."""
        out["papers"].append((start, end))
        out["headlines"] += times
        do(PICK_UP, start)
        for i, (at_, lasts) in enumerate(times):
            if i % 2:
                part = small(4, True)
                do(dict(part, left=None, right=None, pop=None, turn=[(t, v * .5) for t, v in part.get("turn", [(0, 0)])], roll=[(t, v * .6) for t, v in part.get("roll", [(0, 0)])]), at_ + 1.2)
        do(PUT_DOWN, end - PUT_DOWN["seconds"])

    now, start = 0, 0
    for i, line in enumerate(lines):
        cue, end = line["cue"], start + line["lasts"]
        now = max(now, start)
        if cue in ("music", "news"):
            if not i or lines[i - 1]["cue"] != cue:   # all of its songs or headlines in one go
                times, at_ = [], start
                for one in lines[i:]:
                    if one["cue"] != cue:
                        break
                    times.append((at_, one["lasts"]))
                    at_ += one["lasts"]
                listen(start, at_) if cue == "music" else read(start, at_, times)
                now = at_
            start = end
            continue
        if i == 0:
            now = do(hello(main.get("thumb"), 20 if main.get("thumb") else 0), now)
        if cue == "stars":
            now = do(APPLAUSE, now)
        elif cue == "main":
            tired = any(main[one][0][1:] != channels[one][-1][1:] for one in ("left", "right"))
            now = do(main, now + .8 * tired) + .8 * tired
        elif cue == "water":
            now = do(WATER, now)
        part = small(end - now - .4)
        if part:
            now = do(part, now + .4)
        start = end
    for keys in channels.values():
        keys[:] = [key for i, key in enumerate(keys) if not i or key[0] - keys[i - 1][0] > .001]   # a rest that took no time
        if keys[-1][0] < total:
            keys.append((total, *keys[-1][1:]))
    if out["water"] is None:
        del channels["across"], out["steps"]
    if main.get("calm"):
        edges = [0, *(edge for window in big for edge in window), total]
        smiles = list(zip(edges[::2], edges[1::2]))
    out["faces"] = [("song", a + .6, b - .6) for a, b in out["songs"]] + [("read", a + .4, b - .4) for a, b in out["papers"]] + [("then", a, b) for a, b in smiles]
    out.update(channels)
    return out


def timed(css, move):
    """Keyframes for the watering, made for 26 seconds with the walk starting at 4.4, put where it comes in this move."""
    css = re.sub(r"([\d.]+)%(?=[,{])", lambda at: at[0] if at[1] in ("0", "100") else num(100 * (longer(float(at[1]) * .26 - 4.4) + move["water"]) / move["seconds"]) + "%", css)
    return re.sub(r"(?<= )26s\b", "%ds" % move["seconds"], css)


def faces(move):
    """Which of its faces shows when."""
    total = move["seconds"]
    edges = sorted({0, *(max(0, edge) for _, a, b in move["faces"] for edge in (a, b) if edge < total)})
    shown = [next((name for name, a, b in move["faces"] if a <= edge + .01 < b), "first") for edge in edges]
    return "".join("\n.%s{animation:%s %ds 1.5s step-end infinite backwards}@keyframes %s{%s}" % (
        name, name, total, name, "".join("%s%%{opacity:%d}" % (num(100 * t / total), now == name) for t, now in zip(edges, shown))) for name in ("first", *sorted(set(shown) - {"first"})))


def props(move):
    """The headphones and the newspaper come and go with its hands, and its eyes follow the headlines."""
    total, css = move["seconds"], ""

    def keyframes(name, keys, away):
        return "\n.%s{animation:%s %ds 1.5s ease-in-out infinite backwards}@keyframes %s{0%%,100%%{%s}%s}" % (
            name, name, total, name, away, "".join("%s%%{%s}" % (num(100 * t / total), look) for t, look in keys))

    if move["songs"]:
        away, up, on = "transform:translateY(-26px);opacity:0", "transform:translateY(-26px);opacity:1", "transform:none;opacity:1"
        css += keyframes("phones", [(a + t, look) for a, b in move["songs"] for t, look in (
            (.25, away), (.45, up), (.95, on), (b - a - .95, on), (b - a - .45, up), (b - a - .25, away))], away)
    if move["papers"]:
        away, up = "transform:translateY(42px);opacity:0", "transform:none;opacity:1"
        css += keyframes("paper", [(a + t, look) for a, b in move["papers"] for t, look in ((.4, away), (1.2, up), (b - a - 1.2, up), (b - a - .5, away))], away)
        eyes = "transform:translate(%spx,%spx)"
        keys = [(a + .4, "transform:none") for a, _ in move["papers"]]
        for start, lasts in move["headlines"]:   # three lines each, from left to right
            keys += [(start + max(part * lasts, 1.2 if part == .16 else 0), eyes % spot) for part, spot in (
                (.16, (-9, -17)), (.34, (9, -17)), (.39, (-9, -14)), (.57, (9, -14)), (.62, (-9, -11)), (.8, (9, -11)))]
        keys += [(b - .5, "transform:none") for _, b in move["papers"]]
        css += keyframes("look", sorted(keys), "transform:none")
    return css


def pops(move):
    """The confetti and the signs, when they have something to say."""
    total, css = move["seconds"], ""
    for i, (shape, times) in enumerate(move["pops"].items()):
        keys = ""
        if shape == "confetti":
            hidden, last = "{transform:translate(var(--dx),var(--dy)) scale(.1);opacity:0;animation-timing-function:cubic-bezier(.1,.7,.3,1)}", 0
            for start, lasts in times:
                burst = start + (3.8 if lasts > 4 else .5)
                keys += "%s%%,%s%%%s%s%%{transform:none;opacity:1;animation-timing-function:ease-in}%s%%{transform:translateY(34px) rotate(120deg);opacity:0;animation-timing-function:step-end}" % (
                    *(num(100 * t / total) for t in (last, burst)), hidden, *(num(100 * t / total) for t in (burst + .75, burst + 2)))
                last = burst + 2.01
            css += "\n.bit{animation:bit %ds 1.5s infinite backwards}@keyframes bit{%s%s%%,100%%%s}" % (total, keys, num(100 * last / total), hidden)
            continue
        gone = "{transform:scale(0) rotate(-25deg);animation-timing-function:cubic-bezier(.2,.9,.4,1)}"
        for start, lasts in times:   # once each time, and it stays a little
            end = start + min(lasts - .3, 3.8)
            keys += "".join("%s%%%s" % (num(100 * t / total), look) for t, look in (
                (start + .1, gone), (start + .7, "{transform:none}"), ((start + end) / 2, "{transform:translateY(-3px) rotate(-5deg)}"), (end - .5, "{transform:none}"),
                (end, "{transform:scale(0);animation-timing-function:step-end}")))
        css += "\n.sign%d{animation:sign%d %ds infinite backwards}@keyframes sign%d{0%%%s%s100%%%s}" % (i, i, total, i, gone, keys, gone)
    return css


def opening(move):
    """The fingers open for hi, and the can is in its hand on the way to the plant."""
    total, css = move["seconds"], ""
    for start, side in move["open"]:
        css += "\n.open%d{animation:open %ds 1.5s infinite backwards}@keyframes open{0%%,%s%%,%s%%,100%%{transform:scale(.2);opacity:0}%s%%,%s%%{transform:none;opacity:1}}" % (
            side, total, *(num(100 * (start + t) / total) for t in (.15, 2.75, .4, 2.4)))
    if move["water"] is not None:
        css += "\n.held{animation:held %ds 1.5s step-end infinite}@keyframes held{0%%,%s%%{opacity:0}%s%%{opacity:1}}" % (
            total, *(num(100 * (move["water"] + t) / total) for t in (HELD_TO, HELD_FROM)))
    return css


ALIVE = """
.breath{transform-origin:0 -8px;animation:breath 4.6s ease-in-out infinite}@keyframes breath{50%{transform:scale(1.014,.982)}}
.blink{transform-origin:0 -74px;animation:blink 5.1s 2s infinite}@keyframes blink{0%,42%,46%,100%{transform:none}44%{transform:scaleY(.08)}}
.wake{transform-origin:0 -74px;animation:wake .7s .5s cubic-bezier(.3,1.5,.5,1) backwards}@keyframes wake{0%{transform:scaleY(.06)}40%{transform:scaleY(.4)}60%{transform:scaleY(.1)}}
.body{transform-origin:0 0}.shadow{transform-origin:0 1px}
"""

# ---------------------------------------------------------------- motion


def num(v):
    return ("%.3f" % v).rstrip("0").rstrip(".") if abs(v) > 5e-4 else "0"


def at(keys, t):
    """The value at second t, easing from one key to the next."""
    for (a, x), (b, y) in zip(keys, keys[1:]):
        if a <= t <= b:
            u = (t - a) / (b - a)
            return x + (y - x) * u * u * (3 - 2 * u)
    return keys[-1][1]


def samples(move):
    """(second, and where every part of the move is), closely while Iris moves and not at all while it rests."""
    last = move["seconds"] * 20
    still = {"stretch": 1}
    names = "turn", "tip", "lift", "roll", "stretch", "across"
    rows = [[at(move[n], i / 20) if n in move else still.get(n, 0) for n in names] for i in range(last + 1)]
    close = 1.2, 1.2, .35, .35, .004, .5

    def straight(a, b):
        """Would going straight from row a to row b look the same?"""
        return all(abs(rows[m][q] - (rows[a][q] + (rows[b][q] - rows[a][q]) * (m - a) / (b - a))) <= close[q]
                   for m in range(a + 1, b) for q in range(len(names))) and max(abs(rows[b][q] - rows[a][q]) for q in (0, 1)) <= 20

    keep = [0]
    for i in range(2, last + 1):
        if not straight(keep[-1], i):
            keep.append(i - 1)
    return [(i / 20, *rows[i]) for i in keep + [last]]


def thick(v):
    return max(abs(v), .085)   # side-on, a slice keeps enough thickness to meet the next one


def motion(move):
    """The keyframes that turn the slices, hands and feet as one solid body."""
    smooth = {name: "" for name in ("slice", "foot", "body", "shadow", "hand", "trip", "round")}
    steps = {}

    def step(name, when, value):
        """Only note the moments when something changes sides."""
        changes = steps.setdefault(name, [])
        if not changes or changes[-1][1] != value:
            changes.append((when, value))

    for t, turn, tip, lift, roll, stretch, across in samples(move):
        ct, st, cp, sp = cos(radians(turn)), sin(radians(turn)), cos(radians(tip)), sin(radians(tip))
        when = num(t / move["seconds"] * 100) + "%"
        near = "(1 + var(--z)*%s)" % num(ct * cp / 520)
        smooth["slice"] += "%s{transform:translate(calc(var(--z)*%spx),calc(var(--z)*%spx)) scale(calc(%s*%s),calc(%s*%s))}" % (
            when, num(st), num(ct * sp), num(thick(ct)), near, num(thick(cp)), near)
        smooth["foot"] += "%s{transform:translate(calc(var(--x)*%spx),%spx)}" % (when, num(ct), num(61 * cp))
        smooth["body"] += "%s{transform:translateY(%spx) rotate(%sdeg) scale(%s,%s)}" % (when, num(-lift), num(roll), num(2 - stretch), num(stretch))
        smooth["shadow"] += "%s{transform:translateX(%spx) scale(%s);opacity:%s}" % (when, num(across), num(1 - lift / 160), num(1 - lift / 110))
        smooth["trip"] += "%s{transform:translateX(%spx)}" % (when, num(across))
        smooth["hand"] += ("%s{transform:translate(calc(var(--x)*%spx + var(--z)*%spx),calc(var(--y)*%spx + var(--z)*%spx - var(--x)*%spx))}"
                           % (when, num(ct), num(st), num(cp), num(ct * sp), num(st * sp)))
        smooth["round"] += "%s{transform:scale(%s,%s)}" % (when, num(1 / (2 - stretch)), num(1 / stretch))
        for i, (x, y, z) in enumerate(move["hands"]):
            step("near%d" % i, when, "opacity:%d" % ((z * ct - x * st) * cp - y * sp > 0))
        facing = ct * cp > 0
        step("front", when, "visibility:" + ("visible" if facing else "hidden"))
        step("back", when, "visibility:" + ("hidden" if facing else "visible"))
        step("soles", when, "opacity:%d" % (sp < -.02 and cp < .98))
    if "across" not in move:
        del smooth["trip"]
    css = "".join(".%s{animation:%s %ds 1.5s linear infinite}@keyframes %s{%s}" % (n, n, move["seconds"], n, keys) for n, keys in smooth.items())
    for i, side in enumerate(("left", "right")):
        css += ".hand%d{animation:hand%d %ds 1.5s ease-in-out infinite backwards}@keyframes hand%d{%s}" % (i, i, move["seconds"], i, "".join(
            "%s%%{transform:translate(%spx,%spx) rotate(%sdeg)}" % (num(t / move["seconds"] * 100), num(x), num(y), num(tilt)) for t, x, y, tilt in move[side]))
    for i in range(2 if "steps" in move else 0):   # one foot up, then the other
        ups = [(start + STEP * (n + part), y) for start in move["steps"] for n in range(i, STEPS, 2) for part, y in ((0, 0), (.5, -8), (1, 0))]
        css += ".step%d{animation:step%d %ds 1.5s linear infinite}@keyframes step%d{%s}" % (i, i, move["seconds"], i, "".join(
            "%s%%{transform:translateY(%dpx)}" % (num(t / move["seconds"] * 100), y) for t, y in [(0, 0), *ups, (move["seconds"], 0)]))
    for n, changes in steps.items():
        if len(changes) > 1:
            css += ".%s{animation:%s %ds 1.5s step-end infinite}@keyframes %s{%s}" % (
                n, n, move["seconds"], n, "".join("%s{%s}" % change for change in changes))
    return css

# ---------------------------------------------------------------- drawing


def mix(a, b, t):
    return "#" + "".join("%02x" % round(int(a[i:i + 2], 16) * (1 - t) + int(b[i:i + 2], 16) * t) for i in (1, 3, 5))


def pillow(y, rx, ry, k=.72):
    """A soft square, centred on 0,y."""
    a, b = rx * k, ry * k
    return "M0 %sC%s %s %s %s %s %sS%s %s 0 %sS%s %s %s %sS%s %s 0 %sz" % tuple(num(v) for v in (
        y - ry, a, y - ry, rx, y - b, rx, y, a, y + ry, y + ry, -rx, y + b, -rx, y, -a, y - ry, y - ry))


def stroke(d, width, color=None):
    return '<path d="%s" fill="none" stroke="%s" stroke-width="%s" stroke-linecap="round"/>' % (d, color or FACE, width)


def expression(size=1, eyes="open", mouth="soft", look=(0, 0)):
    out = ""
    for side in (-1, 1):
        x, y = side * 25 + look[0], look[1] - 74
        if eyes == "closed":
            out += stroke("M%s %sq11 9 22 0" % (num(x - 11), num(y + 3)), 5)
        elif eyes == "happy" or (eyes == "wink" and side > 0):
            out += stroke("M%s %sq11-15 22 0" % (num(x - 11), num(y + 5)), 6.5)
        else:
            out += '<rect x="%s" y="%s" width="%s" height="%s" rx="%s" fill="%s"/>' % (
                *(num(v) for v in (x - 10.5 * size, y - 15 * size, 21 * size, 30 * size, 10.5 * size)), FACE)
    x, y = look[0] * .8, look[1] * .8 - 50
    if mouth == "soft":
        return out + stroke("M%s %sq8 8 16 0" % (num(x - 8), num(y - 1)), 3.8)
    shape = {"open": (7, "h14q1 0 1 1q-1 9-8 9t-8-9q0-1 1-1z"),
             "grin": (10, "q-1-2 1.5-2q9 1.5 18-3q2.5-1 2.5 1.500q-1 12-11 12.500q-9 0-11-9z")}[mouth]
    return out + '<path d="M%s %s%s" fill="%s"/>' % (num(x - shape[0]), num(y - 1), shape[1], FACE)


def fingers(side):
    """Only there to say hi: a hand that is open."""
    edge, lines = mix(LIMBS, "#5a2440", .32), "M%d-7L%d-17M0-9V-21M%d-7L%d-17" % (-7, -10, 7, 10)
    return '<g class="open%d" opacity="0">%s%s</g>' % (side, stroke(lines, 9.6, edge), stroke(lines, 6.6, mix(LIMBS, "#ffffff", .18)))


def mitten(side, thumb_up):
    edge = mix(LIMBS, "#5a2440", .32)
    if thumb_up:
        thumb = '<ellipse cx="%d" cy="-13" rx="5" ry="8"' % (side * 2)
    else:
        thumb = '<ellipse cx="%d" cy="-7" rx="4.8" ry="6.5" transform="rotate(%d %d -7)"' % (-side * 9, -side * 38, -side * 9)
    return ('%s fill="%s" stroke="%s" stroke-width="1.6"/><ellipse rx="13" ry="12" fill="url(#mitten)" stroke="%s" stroke-width="1.6"/>'
            % (thumb, mix(LIMBS, "#ffffff", .15), edge, edge))


# the watering can. its colors are in room.py, which also draws the one on the ledge
CAN = """<path d="M12-5C27-10 29 5 13 7" fill="none" stroke="#6650b6" stroke-width="4.4"/><path d="M12.5-5.500C26-9.5 27.5 4 13 6" fill="none" stroke="#b9abf3" stroke-width="1.6"/>
<path d="M-8 7L-10 1-26-10-29-6Z" fill="url(#spout)"/><ellipse cx="-28.5" cy="-9" rx="2.6" ry="6" transform="rotate(-40 -28.5 -9)" fill="#6a53bb"/><ellipse cx="-29.2" cy="-9.7" rx="1.7" ry="4.6" transform="rotate(-40 -29.2 -9.7)" fill="#cfc3fb"/>
<path d="M-10-10V8A11 3.6 0 0 0 13 8V-10Z" fill="url(#tin)"/><path d="M-10 2A11.5 3.6 0 0 0 13 2" fill="none" stroke="#6650b6" stroke-width="1.2" opacity=".5"/><ellipse cx="1.5" cy="-10" rx="11.5" ry="3.8" fill="#cfc3fb"/><ellipse cx="1.5" cy="-9.6" rx="9.3" ry="2.7" fill="#3a2a78"/>"""
HELD = '<g class="held" opacity="0" transform="translate(-17 2) scale(.884)">%s</g>' % CAN


def hands(move, front):
    """Drawn both behind and in front of the body; the near copy shows while the hand is on this side."""
    out = ""
    for i, (x, y, z) in enumerate(move["hands"]):
        out += '<g%s><g class="hand" style="--x:%s;--y:%s;--z:%s;transform:translate(%spx,%spx)"><g class="hand%d"><g class="round">%s</g></g></g></g>' % (
            ' class="near%d"' % i if front else "", x, y, z, x, y, i, (HELD if move["water"] is not None and i == 0 else "") + "".join(fingers(i) for _, one in move["open"] if one == i) + mitten((-1, 1)[i], move.get("thumb") and i == 0))
    return out


def slice_at(z, art):
    return '<g class="slice" style="--z:%s">%s</g>' % (num(z), art)


def defs():
    out = ('<linearGradient id="screen" x2=".3" y2="1"><stop stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient>'
           '<clipPath id="inside"><path d="%s"/></clipPath>' % (*SCREEN, pillow(-.5, 59, 46.5, .76)))
    glow = '<radialGradient id="%s" cx=".36" cy="%s" r="%s"><stop stop-color="%s"/>%s<stop offset="1" stop-color="%s"/></radialGradient>'
    for i in range(SLICES):   # darker towards the back
        d = .42 * (1 - i / (SLICES - 1))
        out += glow % ("s%d" % i, ".16", 1, mix(LIGHT, DARK, d * .9), '<stop offset=".5" stop-color="%s"/>' % mix(MID, DARK, d), mix(DARK, "#3a2a22", d * .35))
    out += ('<radialGradient id="shade" cx=".34" cy=".2" r=".86"><stop stop-color="#fff" stop-opacity=".32"/><stop offset=".38" stop-color="#fff" stop-opacity="0"/>'
            '<stop offset=".62" stop-color="{0}" stop-opacity="0"/><stop offset="1" stop-color="{0}" stop-opacity=".5"/></radialGradient>'
            '<linearGradient id="bezel" x2=".5" y2="1"><stop stop-color="{0}" stop-opacity=".75"/><stop offset=".5" stop-color="{0}" stop-opacity=".25"/><stop offset="1" stop-color="#fff" stop-opacity=".7"/></linearGradient>'
            '<linearGradient id="sole" x2="0" y2="1"><stop stop-color="{1}"/><stop offset=".55" stop-color="{2}"/><stop offset="1" stop-color="{1}"/></linearGradient>'
            .format(mix(DARK, "#3a2a22", .45), mix(LIMBS, "#5a2440", .42), mix(LIMBS, "#ffffff", .1)))
    return "<defs>%s%s</defs>" % (out, glow % ("mitten", ".25", ".9", mix(LIMBS, "#ffffff", .4), '<stop offset=".5" stop-color="%s"/>' % LIMBS, mix(LIMBS, "#5a2440", .3)))


def headphones():
    """The band goes behind the body, and the cups in front of it."""
    cups = "".join('<g transform="translate(%d -2)"><rect x="%d" y="-22" width="12" height="44" rx="6" fill="#3a3236"/><ellipse rx="12.5" ry="27" fill="url(#cup)"/>'
                   '<path d="M%d-15q-3 6-3 13" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" opacity=".55"/></g>'
                   % (side * 77, -16 if side > 0 else 4, -3 if side < 0 else 0) for side in (-1, 1))
    band = ('<linearGradient id="cup" x2="0" y2="1"><stop stop-color="#c9bcfa"/><stop offset=".5" stop-color="#9a86e2"/><stop offset="1" stop-color="#5a45ab"/></linearGradient>'
            '<path d="M-71-8C-74-92 74-92 71-8" fill="none" stroke="#3a3236" stroke-width="9" stroke-linecap="round"/>'
            '<path d="M-69-20C-66-88 40-92 62-44" fill="none" stroke="#8a7d80" stroke-width="2.5" stroke-linecap="round" opacity=".8"/>')
    return slice_at(0, band), slice_at(6, cups)


NEWSPAPER = (
    '<path d="M-47-2L0 5L47-2V46L0 53L-47 46Z" fill="#fbf7ee"/><path d="M0 5L47-2V46L0 53Z" fill="#e9e1d2"/><path d="M0 5V53" stroke="#cfc4b2" stroke-width="1.5"/>'
    '<path d="M-41 7L-6 12" stroke="#3a3236" stroke-width="5"/><path d="M6 12L41 7" stroke="#3a3236" stroke-width="3"/><path d="M-41 16L-25 18V34L-41 32Z" fill="#ee8a68"/>'
    '<path d="M-20 20L-6 22M-20 26L-6 28M-20 32L-6 34M-41 39L-6 44M6 20L41 15M6 26L41 21M6 32L41 27M6 38L41 33M6 44L28 41" stroke="#a89d8f" stroke-width="2"/>')


def confetti():
    spots = (-104, -120), (-50, -176), (-16, -168), (22, -180), (54, -164), (86, -150), (104, -112), (-116, -84), (108, -76)
    return "".join('<g transform="translate(%d %d) rotate(%d)"><rect class="bit" style="--dx:%.0fpx;--dy:%dpx;animation-delay:%.2fs" '
                   'x="-4" y="-2.5" width="8" height="5" rx="1.8" fill="%s"/></g>'
                   % (x, y, x * 3 % 180, -x * .75, -90 - y, 1.5 + i % 3 * .05, CONFETTI[i % 5]) for i, (x, y) in enumerate(spots))


def signs(shape, i):
    """Three small signs beside Iris, coming up one after another. Small and soft: Iris is what to look at."""
    spots = (84, -146, .4), (-108, -116, .33), (98, -52, .28)
    return "".join('<g transform="translate(%d %d) scale(%s)"><path class="sign%d" style="animation-delay:%.1fs" d="%s" fill="%s" stroke="%s" opacity=".8" '
                   'stroke-width="%s" stroke-linecap="round" stroke-linejoin="round"/></g>' % (x, y, s, i, 1.5 + k * .45, shape, SIGNS[k] if shape == STAR else "none", SIGNS[k], 5 if shape == STAR else 10.5)
                   for k, (x, y, s) in enumerate(spots))


def draw(move):
    """Iris standing on 0,0, doing what play() came up with."""
    walks = "across" in move
    shell = pillow(0, 74, 63)
    slices = []
    for i in range(SLICES):
        z = DEPTH * (2 * i / (SLICES - 1) - 1)
        slices.append(slice_at(z, '<path d="%s" transform="scale(%s)" fill="url(#s%d)"/>' % (shell, num(.85 + .15 * sqrt(max(0, 1 - (z / DEPTH) ** 2))), i)))
    look, closed = move["face"].get("look", (0, 0)), "closed" if move["night"] else "happy"
    face = "".join('<ellipse cx="%s" cy="%s" rx="7.5" ry="4.5" fill="%s" opacity="%s"/>'
                   % (num(s * 45 + look[0] * .35), num(look[1] * .3 - 52), BLUSH, move["blush"]) for s in (-1, 1))
    looks = dict(first=move["face"], then=move["then"], song=dict(eyes=closed, mouth="soft"), read=dict(mouth="soft"))
    shown = {"first", *(name for name, _, _ in move["faces"])}
    for name, one in looks.items():
        if name in shown:   # open eyes blink
            face += '<g class="%s"%s><g%s>%s</g></g>' % (name, "" if name == "first" else ' opacity="0"', "" if "eyes" in one else ' class="blink"', expression(**one))
    face = '<g class="wake"><g class="look">%s</g></g>' % face
    band, cups = ('<g class="phones" opacity="0">%s</g>' % part for part in headphones()) if move["songs"] else ("", "")
    paper = '<g class="paper" opacity="0">%s</g>' % slice_at(DEPTH + 8, NEWSPAPER) if move["papers"] else ""
    front = (slice_at(DEPTH + .2, '<path d="%s" transform="scale(.86)" fill="url(#shade)"/><path d="%s" fill="url(#bezel)"/>' % (shell, pillow(-.5, 61.5, 49, .76)))
             + slice_at(DEPTH + .5, '<path d="%s" fill="url(#screen)"/>' % pillow(-.5, 59, 46.5, .76))
             + slice_at(DEPTH - 1, '<g clip-path="url(#inside)"><g transform="translate(0 71.5)">%s</g></g>' % face)
             + slice_at(DEPTH + 4, '<g opacity=".14">%s</g>' % stroke("M-42-26q9-10 24-12", 4, "#fff")))
    back = slice_at(-DEPTH - .5, '<circle r="13" fill="%s"/><circle r="8" fill="%s"/>%s' % (DARK, BLUSH, stroke("M-20 28h40M-14 37h28", 4, DARK)))
    feet = "".join('<g class="foot" style="--x:%d;transform:translate(%dpx,61px)"><rect class="step%d" x="-11" y="-13" width="22" height="23" rx="8" fill="url(#sole)"/></g>'
                   % (x, x, i) for i, x in enumerate((-22, 22)))
    art = ('%s<g class="shadow"><ellipse cx="40" cy="1" rx="72" ry="9" fill="url(#cast)"/><ellipse cy="1" rx="46" ry="5" fill="#000" opacity=".26"/></g>%s'
           '<g class="body"><g class="breath"><g transform="translate(0 -71)">%s%s<g class="front">%s%s</g>'
           '<g class="back" visibility="hidden">%s%s</g><g class="soles" opacity="0">%s</g>%s</g></g></g>'
           % (confetti() if move.get("confetti") else "", '<g class="trip">' if walks else "", feet, band + hands(move, False), "".join(slices), front + cups + paper,
               "".join(reversed(slices)), back, feet, hands(move, True)))
    return art + "</g>" * walks + "".join(signs(shape, i) for i, shape in enumerate(move["pops"]) if shape != "confetti")


def css(move):
    return ALIVE + motion(move) + faces(move) + pops(move) + opening(move) + props(move)
