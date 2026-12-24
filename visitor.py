"""The butterfly that visits the card.

It sits on the flower, lands on the letters of the name, hops from one to another,
and leaves and comes back from another side. The letters are picked at random,
so everyone's butterfly takes its own way, and a new one every day. It comes back in another
color, but never changes color while it is here.

It flies slowly, one way at a time, with its nose where it is going and its wings always beating.
"""
import random
from math import atan2, degrees, hypot, pi, sin

# the letters from " " to "~" in the bold font: how wide, how tall, where the top is and how wide the top is, in thousandths
LETTERS = dict(zip(map(chr, range(32, 127)), (tuple(map(int, row.split("/"))) for row in """
    231/0/0/0 291/660/140/165 360/715/178/260 626/660/383/270 641/785/310/135 977/700/369/415 755/675/353/290 177/715/88/130
    321/710/215/175 316/710/95/175 436/715/215/135 528/530/260/115 196/120/103/130 352/330/173/290 233/150/113/180
    361/710/295/145 665/670/330/325 347/660/200/145 603/675/300/345 606/660/285/465 623/660/375/265 610/660/305/455
    657/675/343/340 509/660/253/470 656/675/325/375 652/675/298/350 244/515/120/175 220/515/100/175 528/600/408/120
    528/490/263/410 528/600/115/115 421/675/183/320 987/675/490/495 698/660/348/240 683/660/308/470 680/675/360/345
    700/660/295/445 621/660/325/505 593/660/318/490 721/675/373/370 723/660/363/285 294/660/145/145 374/660/225/145
    687/660/376/320 509/660/143/140 939/660/466/455 776/660/356/355 722/675/360/345 646/660/295/445 723/675/363/350
    678/660/305/465 652/675/315/365 570/660/285/535 728/660/363/290 674/660/335/340 986/660/486/525 697/660/345/390
    641/660/320/380 570/660/283/480 324/700/185/225 357/710/60/145 319/700/130/225 572/655/283/250 555/-25/275/555
    283/765/103/160 586/540/293/330 638/715/135/145 565/540/300/315 638/715/498/140 581/540/295/305 398/715/240/285
    601/530/335/445 631/715/135/145 277/745/135/165 281/745/140/165 590/715/133/140 274/715/133/140 946/540/455/560
    631/540/299/365 609/540/300/325 638/540/300/380 638/540/331/375 434/535/246/290 544/540/263/340 397/640/183/90
    622/525/303/285 572/525/279/340 863/525/426/510 569/525/279/375 602/525/298/290 525/525/260/445 349/700/235/175
    271/660/133/120 342/700/100/175 528/415/258/375
""".split())))
# how wide they are in the lighter weight, for what Iris says
SLIM = dict(zip(map(chr, range(32, 127)), map(int, """
    246 266 317 613 630 947 756 159 305 290 395 516 165 339 196 354 656 320 583 595 595 600 646 494 646 641 207 188 516 516 516 413
    952 671 666 671 691 599 578 706 709 275 358 666 508 909 747 716 629 719 660 641 553 718 657 957 653 600 560 315 342 300 547 578
    283 567 618 555 617 570 380 589 608 260 266 561 257 913 608 604 618 617 411 535 380 599 547 827 534 591 500 353 260 331 516
""".split())))
NO_SEAT = set("vwyuxVWYUXHMN-.,'\"`_~^ ")   # nothing to sit on in the middle
TIGHT = -32                                  # letter spacing, in thousandths

SPEED = 60                                   # how far it flies in a second
COLORS = "#f08a2c", "#4f9be8", "#f3c62e", "#e8629a"
LIGHTS = dict(zip(COLORS, ("#c8762f", "#4a90d6", "#a8872f", "#cf5c8b")))   # the light each one throws, equally bright to the eye


def knows(text):
    return bool(text) and all(letter in LETTERS for letter in text)


def width(text, size=1.0):
    return sum(LETTERS[letter][0] + TIGHT for letter in text) * size / 1000


def seats(name, x, base, size, dice):
    """Up to four letters to sit on: two for each visit, the second in another word if there is one."""
    word, words = [], 0
    for letter in name:
        words += letter == " "
        word.append(words)

    def middle(i):
        return x + width(name[:i], size) + LETTERS[name[i]][2] * size / 1000

    free = [i for i, letter in enumerate(name) if letter not in NO_SEAT and LETTERS[letter][3] < 500 and 56 < middle(i) < 400]
    picked = []
    for visit in range(4):
        choice = [i for i in free if i not in picked]
        if visit % 2 and picked:
            hop = [i for i in choice if 48 < abs(middle(i) - middle(picked[-1])) < 290]
            choice = [i for i in hop if word[i] != word[picked[-1]]] or hop
            if not choice:   # a short name: it stays where it is
                picked.append(picked[-1])
                continue
        choice = choice or free
        if not choice:
            return []
        picked.append(dice.choice(choice))
    return [(i, middle(i), base - LETTERS[name[i]][1] * size / 1000 - .6) for i in picked]


def routes(flower, letters):
    """Every flight as (points, starts at rest, ends at rest, the wait before it, and where it lands).

    None of them go near Iris's words: those change all the time, so there is nothing to sit on.
    """
    f = flower

    def hop(a, b):
        up = min(16, .17 * abs(b[0] - a[0]))
        return [a, (a[0] * .78 + b[0] * .22, a[1] - up * .75), ((a[0] + b[0]) / 2, min(a[1], b[1]) - up), (a[0] * .22 + b[0] * .78, b[1] - up * .7), b]

    to_flower = [(-40, 268), (60, 254), (170, 258), (280, 246), (370, max(214, f[1] + 24)), (436, f[1] + 9), (484, f[1] - 11), f], 0, 1, 5, None
    off_flower = [f, (f[0] - 38, f[1] - 17), (f[0] - 82, f[1] - 15), (398, max(176, f[1] - 2)), (340, max(212, f[1] + 12)), (262, 240), (170, 250), (70, 238), (-40, 232)], 1, 0, 6, None
    if not letters:
        return [off_flower, to_flower]
    n1, n2, n3, n4 = [seat[1:] for seat in letters]
    left = n2[0] + 40
    flights = [([f, (f[0] - 42, f[1] - 25), (f[0] - 94, f[1] - 53), (max(378, n1[0] + 96), n1[1] - 10), (n1[0] + 52, n1[1] - 14), (n1[0] + 22, n1[1] - 9), n1], 1, 1, 2, letters[0][0])]
    if n1 != n2:
        flights.append((hop(n1, n2), 1, 1, 4, letters[1][0]))
    flights += [([n2, (n2[0] - left * .18, n2[1] - 14), (n2[0] - left * .42, n2[1] - 27), (n2[0] - left * .72, n2[1] - 36), (-40, n2[1] - 42)], 1, 0, 4, None),
                to_flower, off_flower,
                ([(-40, 72), (n3[0] * .12 - 20, 68), (n3[0] * .45 - 8, n3[1] - 34), (n3[0] - 30, n3[1] - 17), n3], 0, 1, 3, letters[2][0])]
    if n3 != n4:
        flights.append((hop(n3, n4), 1, 1, 4, letters[3][0]))
    return flights + [([n4, (n4[0] + 34, n4[1] - 9), (n4[0] * .55 + 198, 102), (486, 110), (590, 110), (690, 107), (780, 103), (872, 98)], 1, 0, 4, None),
                      ([(872, 98), (800, 102), (730, 105), (676, 107), (628, 112), (f[0] + 60, f[1] - 45), (f[0] + 26, f[1] - 21), f], 0, 1, 3, None)]


def ease(u):
    return u * u * (3 - 2 * u) if u < 1 else 1


def fly(points, start, end, from_rest, to_rest, dice):
    """[(second, x, y, lean)] and which way it faces. It only ever moves forward."""
    path = []
    for i in range(len(points) - 1):   # a smooth line through the points
        a, b, c, d = points[max(0, i - 1)], points[i], points[i + 1], points[min(len(points) - 1, i + 2)]
        for k in range(24):
            u = k / 24
            path.append([.5 * (2 * b[q] + (c[q] - a[q]) * u + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * u * u + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * u ** 3) for q in (0, 1)])
    path.append(list(points[-1]))
    for _ in range(60):
        path = [path[0]] + [[(path[i - 1][q] + 2 * path[i][q] + path[i + 1][q]) / 4 for q in (0, 1)] for i in range(1, len(path) - 1)] + [path[-1]]
    way = 1 if points[-1][0] > points[0][0] else -1
    furthest = path[0][0] * way
    for spot in path:   # never a step back
        furthest = min(max(furthest, spot[0] * way), points[-1][0] * way)
        spot[0] = furthest * way
    along = [0]
    for a, b in zip(path, path[1:]):
        along.append(along[-1] + hypot(b[0] - a[0], b[1] - a[1]))

    def after(length):
        for i in range(len(along) - 1):
            if length <= along[i + 1]:
                u = (length - along[i]) / (along[i + 1] - along[i] or 1)
                return [path[i][q] * (1 - u) + path[i + 1][q] * u for q in (0, 1)]
        return path[-1]

    steps = max(8, round((end - start) * 9))
    tick, phase, pace = (end - start) / steps, [dice.uniform(0, 2 * pi) for _ in range(3)], []
    for k in range(steps + 1):
        t = k * tick
        pace.append((1 + .07 * sin(2 * pi * t / 3.4 + phase[0])) * (.1 + .9 * ease(t / 1.5) if from_rest else 1) * (.14 + .86 * ease((end - start - t) / 2.1) if to_rest else 1))
    done = [0]
    for a, b in zip(pace, pace[1:]):
        done.append(done[-1] + (a + b) / 2)
    out = []
    for k in range(steps + 1):
        t = k * tick
        x, y = after(along[-1] * done[k] / done[-1])
        y += (ease(t / 2.2) if from_rest else 1) * (ease((end - start - t) / 2.8) if to_rest else 1) * (3.6 * sin(2 * pi * t / 3.3 + phase[1]) + 1.1 * sin(2 * pi * t / 1.7 + phase[2]))
        out.append([start + t, x, y])
    if from_rest:
        out[0][1:] = points[0]
    if to_rest:
        out[-1][1:] = points[-1]
    lean = [degrees(atan2(b[2] - a[2], abs(b[1] - a[1]) + 1e-6)) for a, b in ((out[max(0, k - 2)], out[min(steps, k + 2)]) for k in range(steps + 1))]
    lean = [lean[0]] + [(lean[k - 1] + 2 * lean[k] + lean[k + 1]) / 4 for k in range(1, steps)] + [lean[-1]]
    return [(*spot, tilt) for spot, tilt in zip(out, lean)], way


def butterfly(near, far, dark):
    """Seen from the side, facing right. The wings hinge on the body, and their color comes from outside."""
    fore, hind = "M3 0C4-7 2-15-4-20C-9-20-11-14-9-8C-8-4-3-1 3 0Z", "M2 0C-3-8-11-11-15-8C-18-4-14 2-8 3C-4 3-1 2 2 0Z"
    line, body = ("#1d1414", "#cdb9a4") if dark else ("#4a2a20", "#2b1c1a")

    def wing(shade, more=""):
        return ('<g fill="currentColor" stroke="%s" stroke-width=".8" stroke-linejoin="round"><path d="%s"/><path d="%s"/></g><path d="%s%s" fill="%s"/>'
                '<path d="M-4-20C-9-20-11-14-9-8C-9-12-8-16.5-4-18.5Z" fill="#3a221c"/>%s' % (line, hind, fore, hind, fore, shade, more))

    dots = '<path d="M-6.5-17.5h.1M-8.5-14h.1M-14.5-5.5h.1" stroke="#fff" stroke-width="1.7" stroke-linecap="round"/>'
    return ('<g transform="scale(.47)"><g transform="translate(2.2 -.8) scale(.94) skewX(-16)"><g class="%s">%s</g></g>'
            '<path d="M-7 2.2Q0-1.5 6-1.2" stroke="%s" stroke-width="2.2" stroke-linecap="round" fill="none"/><circle cx="6.6" cy="-1.6" r="1.7" fill="%s"/>'
            '<path d="M7.5-3Q9-7 12-8.5M7.8-2.6Q10.5-5 13.5-5.5" stroke="%s" stroke-width=".7" fill="none" stroke-linecap="round"/>'
            '<g transform="skewX(-16)"><g class="%s">%s</g></g></g>' % (far, wing("rgba(60,20,10,.2)"), body, body, body, near, wing("url(#wing)", dots)))


def visit(flower, letters, theme, dice):
    """The butterfly, the light it throws on a dark card, its CSS, and when it sits on each letter: {what: [(from, to)]}."""
    dark, t, flights = theme == "dark", 0, []
    for points, from_rest, to_rest, wait, seat in routes(flower, letters):
        t += wait
        end = t + sum(hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(points, points[1:])) / SPEED + .75 * from_rest + 1.1 * to_rest
        flights.append((*fly(points, t, end, from_rest, to_rest, dice), t, end, from_rest, to_rest, seat))
        t = end
    total = t + 2.4

    def at(second):
        return "%.3f%%" % (100 * second / total)

    def place(x, y):
        return "transform:translate(%.1fpx,%.1fpx)" % (x, y)

    def pose(way, lean):
        return "transform:scaleX(%d) rotate(%.0fdeg)" % (way, lean)

    facing = flights[-1][1]
    colors = dice.sample(COLORS, len(COLORS))[:sum(not flight[4] for flight in flights)]   # one for each time it comes in
    path, face = "0%%{%s}" % place(*flower), "0%%{%s}" % pose(facing, -6)
    here, lit, wings, hue, shade, sat, color = "0%{opacity:1}", "0%{opacity:1}", [], "0%%{color:%s}" % colors[0], "0%%{color:%s}" % LIGHTS[colors[0]], {}, 0
    for i, (spots, way, start, end, from_rest, to_rest, seat) in enumerate(flights):
        if from_rest:   # it turns before it leaves
            face += "%s{%s}%s{%s}" % (at(start - .42), pose(facing, -6), at(start - .04), pose(way, spots[1][3]))
            wings.append((start - .44, 1))
        else:           # it was away: unseen, it goes round to the other side and puts on another color
            gone = flights[i - 1][0][-1]
            color += 1
            path += "%s{%s}%s{%s}" % (at(start - .1), place(*gone[1:3]), at(start - .08), place(*spots[0][1:3]))
            face += "%s{%s}%s{%s}" % (at(start - .1), pose(facing, 0), at(start - .08), pose(way, spots[0][3]))
            here += "%s{opacity:0}%s{opacity:1}" % (at(gone[0] + .02), at(start - .02))
            lit += "%s{opacity:1}%s{opacity:0}%s{opacity:0}%s{opacity:1}" % (at(gone[0] - 1.8), at(gone[0]), at(start), at(start + 1.8))
            hue += "%s{color:%s}" % (at(start - 1), colors[color % len(colors)])
            shade += "%s{color:%s}" % (at(start - 1), LIGHTS[colors[color % len(colors)]])
        path += "".join("%s{%s}" % (at(s), place(x, y)) for s, x, y, _ in spots)
        face += "".join("%s{%s}" % (at(s), pose(way, lean)) for s, _, _, lean in spots[1::2] + [spots[-1]])
        if to_rest:
            face += "%s{%s}" % (at(end + .45), pose(way, -6))
            wings.append((end + .04, 0))
        if seat is not None:
            sat.setdefault(seat, []).append((end, flights[i + 1][2]))
        facing = way
    path += "100%%{%s}" % place(*flower)
    face += "100%%{%s}" % pose(facing, -6)

    def shown(flying):
        return "0%%{opacity:%d}" % (not flying) + "".join("%s{opacity:%d}" % (at(when), up == flying) for when, up in wings) + "100%%{opacity:%d}" % (not flying)

    css = """
.fly{animation:fly %(t).2fs linear infinite}@keyframes fly{%(path)s}
.hue{color:%(first)s;animation:hue %(t).2fs step-end infinite,here %(t).2fs step-end infinite}@keyframes hue{%(hue)s}@keyframes here{%(here)s}
.face{animation:face %(t).2fs linear infinite}@keyframes face{%(face)s}
.air{animation:air %(t).2fs step-end infinite}@keyframes air{%(air)s}.sit{animation:sit %(t).2fs step-end infinite}@keyframes sit{%(sit)s}
.an,.af{animation:beat .15s ease-in-out infinite alternate}.af{animation-delay:-.03s}@keyframes beat{from{transform:none}to{transform:scaleY(-.58)}}
.sn,.sf{animation:fan 2.9s ease-in-out infinite}.sf{animation-delay:-.08s}@keyframes fan{0%%,55%%,100%%{transform:none}28%%{transform:scaleY(.5)}75%%{transform:scaleY(.8)}}""" % dict(
        t=total, path=path, first=colors[0], hue=hue, here=here, face=face, air=shown(True), sit=shown(False))
    glow = ('<radialGradient id="glow"><stop stop-color="currentColor" stop-opacity=".3"/><stop offset=".5" stop-color="currentColor" stop-opacity=".09"/>'
            '<stop offset="1" stop-color="currentColor" stop-opacity="0"/></radialGradient><circle r="15" cy="-3" fill="url(#glow)"/>') if dark else ""
    art = ('<linearGradient id="wing" x1="0" y1="1" x2="0" y2="0"><stop stop-color="#7a2408" stop-opacity=".2"/><stop offset=".6" stop-color="#fff" stop-opacity=".04"/>'
           '<stop offset="1" stop-color="#fff" stop-opacity=".34"/></linearGradient><g class="hue"><g class="fly" style="%s">%s<g class="face"><g class="air" opacity="0">%s</g>'
           '<g class="sit">%s</g></g></g></g>' % (place(*flower), glow, butterfly("an", "af", dark), butterfly("sn", "sf", dark)))
    shine = ""
    if dark:   # wide and faint, for the wall and the ledge behind everything
        shine = ('<g class="lit"><radialGradient id="shine"><stop stop-color="currentColor" stop-opacity=".14"/><stop offset=".3" stop-color="currentColor" stop-opacity=".085"/>'
                 '<stop offset=".65" stop-color="currentColor" stop-opacity=".026"/><stop offset="1" stop-color="currentColor" stop-opacity="0"/></radialGradient>'
                 '<g class="fly" style="%s"><circle class="shine" r="140" fill="url(#shine)"/></g></g>' % place(*flower))
        css += "\n.lit{color:%s;animation:shade %.2fs step-end infinite,lit %.2fs linear infinite}@keyframes shade{%s}@keyframes lit{%s100%%{opacity:1}}" % (LIGHTS[colors[0]], total, total, shade, lit)
        css += "\n.shine{animation:shine 4.6s ease-in-out infinite}@keyframes shine{50%{transform:scale(1.1);opacity:.78}}"
    return art, shine, css, {what: [(a / total, b / total) for a, b in when] for what, when in sat.items()}, total


def dip(name, when, total, give, tilt=0):
    """What it lands on gives a little, and springs back when it leaves."""
    def by(much):
        return "transform:translateY(%.1fpx) rotate(%.1fdeg)" % (give * much, tilt * much)
    keys = "0%{transform:none}"
    for a, b in when:
        a, b = a * total, b * total
        keys += "".join("%.2f%%{%s}" % (100 * t / total, by(much)) for t, much in (
            (a - .1, 0), (a + .12, 1.5), (a + .34, .7), (a + .55, 1), (b, 1), (b + .14, -.7), (b + .34, .25), (b + .6, 0)))
    return "\n.%s{animation:%s %.2fs ease-in-out infinite}@keyframes %s{%s100%%{transform:none}}" % (name, name, total, name, keys)
