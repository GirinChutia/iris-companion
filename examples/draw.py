"""Draws the pictures in the README, with the same code that draws the cards.

    python3 examples/draw.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import card
import iris
import room
import world

CARD = '<rect width="%d" height="%d" rx="22"/></clipPath>' % (card.W, card.H)
SIZE = 'width="%d" height="%d" viewBox="0 0 %d %d"' % (card.W, card.H, card.W, card.H)
STORIES = ("Local resident waters plant, *plant* *grows*", "Butterfly sits on name, nobody dares to move", "*Ladybug* cleared of all charges",
           "Quiet week reported, nobody minds", "Opinion: every profile needs a *ledge*")


def save(folder, theme, art):
    os.makedirs(os.path.join(HERE, folder), exist_ok=True)
    with open(os.path.join(HERE, folder, theme + ".svg"), "w", encoding="utf-8") as f:
        f.write(art)


def scene(move, said, hi=None, **more):
    """A round like on a real card, without the label for your numbers, and with a shorter hi if you want."""
    lines = [dict(one, label="" if i < len(said) else one["label"]) for i, one in enumerate(world.lines(move, said, **more))]
    if hi:
        lines[0]["lasts"] = hi
    return dict(move=move, lines=lines)


def crop(art, x, y, w, h):
    """A part of the card, with round corners of its own."""
    assert art.count(CARD) == 1 and art.count(SIZE) == 1
    return (art.replace(CARD, '<rect x="%d" y="%d" width="%d" height="%d" rx="18"/></clipPath>' % (x, y, w, h))
               .replace(SIZE, 'width="%d" height="%d" viewBox="%d %d %d %d"' % (w, h, x, y, w, h)))


def main():
    iris.wear("oat latte")
    pink, nobody = room.FLOWERS["pink"], dict(name="", role="", fields="")
    hero = scene("joyful", ["hi, i'm *Iris!* is this *ledge* taken?", "i *cheer* when you ship", "i bring my own *plant*"],
                 song="*Yellow* by Coldplay", paper=[(one, "") for one in STORIES[:2]])
    music = dict(scene("chill", ["shh, it's *late*"], 6, song="*O* *Sanam* by Lucky Ali", water=False), night=True)
    paper = scene("chill", ["the *paper* is here!"], 6, paper=[(one, "") for one in STORIES], water=False)
    for theme in card.THEMES:
        save("hero", theme, card.card(theme, dict(name="Iris", role="Good company for your GitHub profile", fields="Cheers, gardens, reads the paper"), hero, 6, pink, "hero"))
        save("music", theme, card.card(theme, dict(name="Headphones on", role="78 songs, picked to fit the day", fields="Eyes closed after ten"), music, 6, pink, "music"))
        save("news", theme, card.card(theme, dict(name="Paper's here", role="Five headlines from Hacker News", fields="Read by a very small critic"), paper, 6, pink, "news"))
    still = scene("chill", [""], water=False)
    for color in iris.COLORS:
        iris.wear(color)
        for theme in card.THEMES:
            save("lineup/" + color.replace(" ", "-"), theme, crop(card.card(theme, nobody, still, 6, pink, color), 602, 84, 216, 195))
    iris.wear("oat latte")
    draw, iris.draw = iris.draw, lambda act: ""   # only the plant
    face, card.typeface = card.typeface, lambda: ""
    for waterings in range(1, room.FULL + 1):
        for theme in card.THEMES:
            save("plant/%d" % waterings, theme, crop(card.card(theme, nobody, still, waterings, pink, "plant %d" % waterings), 464, 148, 136, 131))
    iris.draw, card.typeface = draw, face


if __name__ == "__main__":
    main()
