"""python3 -m unittest"""
import datetime as dt
import math
import random
import re
import unittest
import xml.dom.minidom

import card
import iris
import news
import room
import visitor
import world

NOW = dt.datetime(2027, 2, 10, 14, tzinfo=dt.timezone.utc)   # an afternoon for watering
HI, HI_ALONE = world.hello("Me", NOW), world.hello("Me", NOW, False)
PUBLIC = {"name": "app", "isPrivate": False, "owner": {"login": "me"}}


def ago(hours):
    return world.stamp(NOW - dt.timedelta(hours=hours))


def found(pulls=(), repos=(), stars=0, commits=0):
    return {"contributionsCollection": {"totalCommitContributions": commits, "commitContributionsByRepository": [
                {"contributions": {"nodes": [{"occurredAt": ago(24 * back), "commitCount": commits // 2} for back in (0, 2)]}}]},
            "pullRequests": {"nodes": [{"mergedAt": ago(h), "baseRepository": repo, "title": "add a page", "labels": {"nodes": []}} for h, repo in pulls]},
            "newest": {"nodes": [{"name": name, "createdAt": ago(h)} for name, h in repos]},
            "starred": {"nodes": [{"name": "app", "stargazerCount": stars, "primaryLanguage": {"color": "#3572A5"}}]}}


def react(memory=None, holidays=None, now=NOW, paper=(), songs=None, **seen):
    return world.react(found(**seen), "Me", memory or {}, holidays or {}, now, paper, songs)


def says(scene, *cues):
    """What it says before the music, or only the lines about something."""
    return [one["say"] for one in scene["lines"] if (one["cue"] in cues if cues else one["cue"] not in ("water", "music", "news"))]


def does(*args, **kwargs):
    scene = react(*args, **kwargs)
    return scene["move"], says(scene)


class Reactions(unittest.TestCase):
    def test_an_ordinary_afternoon(self):
        self.assertEqual(does(), ("chill", [HI_ALONE]))

    def test_your_news_stays_for_two_cards(self):
        self.assertEqual(does(pulls=[(11, PUBLIC)]), ("confident", [HI, "*1* *update* shipped this week"]))
        self.assertEqual(does(pulls=[(13, PUBLIC)])[0], "chill")

    def test_private_deleted_and_profile_repositories_say_nothing(self):
        for repo in (dict(PUBLIC, isPrivate=True), None, dict(PUBLIC, name="me")):
            self.assertEqual(does(pulls=[(5, repo)])[0], "chill")
        self.assertEqual(does(repos=[("ME", 5)])[0], "chill")

    def test_the_latest_news_wins(self):
        self.assertEqual(does(pulls=[(5, PUBLIC)], repos=[("new", 2)]), ("excited", [HI, "a *new* *project* just started!", "*1* *update* shipped this week"]))
        self.assertEqual(does({"latest": ago(1), "name": "octocat"}, pulls=[(5, PUBLIC)]), ("joyful", [HI, "a new *star!* thank you, octocat", "*1* *update* shipped this week"]))

    def test_a_bug_fix_is_told_apart(self):
        for title, labels, bug in (("Fix the login", [], True), ("add a prefix", [], False), ("tidy up", ["bug"], True), ("debugging notes", [], False)):
            self.assertEqual(world.is_bug({"title": title, "labels": {"nodes": [{"name": name} for name in labels]}}), bug, title)

    def test_only_good_numbers(self):
        self.assertEqual(does(commits=22, stars=1234)[1][1:], ["*22* *commits* this week", "*1,234* *stars* so far. i clap for every one"])
        self.assertEqual(does(commits=4, stars=9)[1][1:], [])

    def test_the_round(self):
        paper = [["Story %d" % i, "https://a.b"] for i in range(10)]
        for hour in (2, 8, 14, 19, 23):
            for more in ({}, dict(pulls=[(1, PUBLIC)]), dict(repos=[("new", 1)]), dict(holidays={"02-10": "happy day!"})):
                scene = react(now=NOW.replace(hour=hour), paper=paper, commits=22, stars=50, **more)
                part = lambda *cues: sum(one["lasts"] for one in scene["lines"] if one["cue"] in cues)
                self.assertLessEqual(part(None, "main", "stars"), 44)
                self.assertEqual([one["say"] for one in scene["lines"] if one["cue"] == "water"], [""])
                self.assertAlmostEqual(part("music"), 40)
                self.assertAlmostEqual(part("news"), 50)
                self.assertEqual(scene["night"], hour in (2, 23))
                self.assertEqual([one["cue"] for one in scene["lines"]][-6:], ["music"] + ["news"] * 5)
                self.assertEqual(says(scene, "stars"), ["*50* *stars* so far. i clap for every one"])
        self.assertEqual(says(react(paper=paper), "news"), ["Story %d" % i for i in range(5)])
        self.assertEqual(says(react(), "news"), [])   # not turned on

    def test_the_song_fits_the_day(self):
        songs = world.read_songs("quiet: Tanha Dil by Shaan\nnight: O Sanam by Lucky Ali\nbug: Fix You by Coldplay\nweekend: Yellow")
        first = lambda **more: says(react(songs=songs, **more), "music")[0]
        self.assertEqual(first(), "*Tanha* *Dil* by Shaan")
        self.assertEqual([first(now=NOW.replace(hour=hour)) for hour in (23, 2)], ["*O* *Sanam* by Lucky Ali"] * 2)
        self.assertEqual(first(now=NOW + dt.timedelta(days=3)), "*Yellow*")

    def test_more_to_say(self):
        pulls = [(20, PUBLIC), (40, PUBLIC), (90, PUBLIC), (200, PUBLIC), (900, PUBLIC)]
        self.assertEqual(says(react(pulls=pulls))[1:], ["*3* *updates* shipped this week, *4* this month"])
        self.assertEqual(says(react(pulls=pulls[3:]))[1:], ["*1* *update* shipped this month"])
        self.assertEqual(says(react(pulls=pulls[4:]))[1:], [])
        month = dict(found(commits=22), month={"totalCommitContributions": 90})
        self.assertEqual(list(world.facts(month, "Me", NOW)), ["*22* *commits* this week, *90* this month"])
        self.assertEqual(says(react(commits=22, holidays={"02-10": "happy day!"})), ["happy day!", "*22* *commits* this week"])

    def test_whose_numbers_they_are(self):
        scene = world.react(found(commits=22, stars=50, pulls=[(1, PUBLIC)]), "Me", {}, {}, NOW, name="Girin Chutia")
        self.assertEqual([one["label"] for one in scene["lines"]][:5], ["", *["Fresh from Girin's GitHub"] * 3, ""])
        for name in ("", " ", "\u0905\u0926\u093f\u0924\u093f", "x" * 30):
            self.assertEqual(world.fresh(name), "Fresh from GitHub")

    def test_songs(self):
        self.assertEqual(world.read_songs(" night: Stand by Me by Ben E. King \nquiet: Humming"), {"night": [("Stand by Me", "Ben E. King")], "quiet": [("Humming", "")]})
        self.assertRaises(SystemExit, world.read_songs, "dinner: Yellow by Coldplay")
        mine = lambda text, *moments: world.pick(world.read_songs(text), moments, "me", NOW)
        self.assertEqual(mine("quiet: Mine by Me", "star"), "*Mine* by Me")
        self.assertEqual(mine("quiet: Mine by Me\nstar: Shine", "star"), "*Shine*")

    def test_a_song_only_comes_back_after_the_others(self):
        songs = world.read_songs(world.SONGS)
        self.assertEqual(len({one for each in songs.values() for one in each}), sum(map(len, songs.values())))   # none is there twice
        self.assertTrue(all(artist and card.visitor.knows(title + artist) for each in songs.values() for title, artist in each))
        for hours, moments, cards in ((6, 12, 18), (), len(songs["quiet"])), ((22, 26), ("night",), len(songs["night"])):
            for user in ("me", "GirinChutia"):
                played = [world.pick({}, moments, user, NOW.replace(hour=0) + dt.timedelta(days=day, hours=hour)) for day in range(40) for hour in hours]
                for first in range(len(played) - cards):
                    self.assertEqual(len(set(played[first:first + cards])), cards)
        weekend = [world.pick({}, ["weekend"], "me", NOW + dt.timedelta(hours=6 * n)) for n in (0, 1)]
        self.assertNotEqual(*weekend)

    def test_holidays(self):
        days = world.read_holidays("  01-14 happy pongal!\n\n2027-10-29 happy diwali!\n")
        on = lambda date: does(holidays=days, now=dt.datetime.fromisoformat(date + "T14:00:00+05:30"))
        self.assertEqual(on("2027-01-14"), ("party", ["happy pongal!"]))
        self.assertEqual(on("2029-01-14")[0], "party")
        self.assertEqual(on("2027-10-29")[0], "party")
        self.assertEqual(on("2028-10-29")[0], "chill")
        self.assertRaises(SystemExit, world.read_holidays, "pongal")


class Newspaper(unittest.TestCase):
    def read(self, *hits, before=(), skip=()):
        return world.headlines(list(before), skip, lambda _: {"hits": [dict(title=title, url=url, points=points) for title, url, points in hits]})

    def test_only_popular_stories_with_a_link(self):
        good = "Show HN: A clock\u2019s <face>", "https://a.b/c?d=1&e=2", 90
        paper = self.read(good, ("Ask HN: Why?", "https://a.b", 900), ("Quiet", "https://a.b", 3), ("No link", None, 90), ("Trick", "javascript:alert(1)", 90), ("Big layoffs", "https://a.b", 90), skip=["layoffs"])
        self.assertEqual(paper, [["A clock's <face>", good[1]]])

    def test_ten_at_most(self):
        self.assertEqual(len(self.read(*[("Story %d" % i, "https://a.b/%d" % i, 90) for i in range(30)])), 5)

    def test_without_an_answer_it_keeps_the_old_paper(self):
        def broken(_):
            raise OSError("no answer")
        self.assertEqual(world.headlines([["Old", "https://a.b"]], (), broken), [["Old", "https://a.b"]])
        self.assertEqual(self.read(before=[["Old", "https://a.b"]]), [["Old", "https://a.b"]])

    def test_the_readme_only_changes_between_the_markers(self):
        paper = [["A <b> & \\1", 'https://www.a.b/"x']]
        readme = "# me\r\n" + news.START + "old" + news.END + "\r\nbye"
        listed = news.place(readme, paper)
        self.assertTrue(listed.startswith("# me\r\n" + news.START) and listed.endswith(news.END + "\r\nbye"))
        self.assertIn('<li><a href="https://www.a.b/&quot;x">A &lt;b&gt; &amp; \\1</a> <sub>a.b</sub></li>', listed)
        self.assertEqual(news.place(listed, paper), listed)
        self.assertEqual(news.place(listed, []), "# me\r\n" + news.START + "\n" + news.END + "\r\nbye")
        for untouched in ("no markers", news.END + news.START, news.START * 2 + news.END):
            self.assertEqual(news.place(untouched, paper), untouched)


class Stars(unittest.TestCase):
    def count(self, stars, before, *events):
        feed = lambda *_: [{"type": kind, "created_at": ago(h), "actor": {"login": who}} for h, who, kind in events]
        kept = world.count_stars(found(stars=stars), "Me", before, NOW, None, feed)
        self.assertEqual(kept.pop("counts"), {"app": stars})
        return kept

    def test_the_first_look_thanks_nobody(self):
        self.assertEqual(self.count(28, {}, (1, "octocat", "WatchEvent")), {})

    def test_the_newest_fan_is_thanked(self):
        events = (9, "old", "WatchEvent"), (1, "octocat", "WatchEvent"), (0, "forker", "ForkEvent")
        self.assertEqual(self.count(29, {"counts": {"app": 28}}, *events), {"latest": ago(0), "repos": ["app"], "name": "octocat"})

    def test_no_name_is_fine(self):
        for event in ((1, "x" * 21, "WatchEvent"), (1, "ME", "WatchEvent"), (80, "old", "WatchEvent")):
            self.assertEqual(self.count(29, {"counts": {"app": 28}}, event), {"latest": ago(0), "repos": ["app"]})

    def test_it_looks_again_for_a_name_and_then_keeps_it(self):
        before = {"counts": {"app": 29}, "latest": ago(5), "repos": ["app"]}
        named = dict(before, name="octocat")
        self.assertEqual(self.count(29, before, (6, "octocat", "WatchEvent"))["name"], "octocat")
        self.assertEqual(self.count(29, named, (1, "other", "WatchEvent"))["name"], "octocat")

    def test_a_star_taken_back_or_old_ends_the_thank_you(self):
        self.assertEqual(self.count(28, {"counts": {"app": 29}, "latest": ago(5), "repos": ["app"]}), {})
        self.assertEqual(self.count(29, {"counts": {"app": 29}, "latest": ago(25), "repos": ["app"]}), {})


class Plant(unittest.TestCase):
    def water(self, before, *days):
        nodes = [{"occurredAt": day + "T08:00:00Z"} for day in days]
        seen = {"contributionsCollection": {"commitContributionsByRepository": [{"contributions": {"nodes": nodes}}, {"contributions": {"nodes": nodes[:1]}}]}}
        return world.water(seen, before, NOW.date())

    def test_it_starts_small(self):
        self.assertEqual(self.water(None, "2027-02-08", "2027-02-09"), {"waterings": 1, "last": "2027-02-10"})

    def test_a_day_with_commits_counts_once(self):
        first = self.water({"waterings": 1, "last": "2027-02-07"}, "2027-02-07", "2027-02-08", "2027-02-10")
        self.assertEqual(first, {"waterings": 3, "last": "2027-02-10"})
        self.assertEqual(self.water(first, "2027-02-08", "2027-02-10"), first)

    def test_a_quiet_week_changes_nothing(self):
        self.assertEqual(self.water({"waterings": 4, "last": "2027-01-01"}), {"waterings": 4, "last": "2027-01-01"})

    def test_it_blooms_and_then_starts_again(self):
        steps = [room.plant(n, False) for n in range(1, 12)]
        self.assertEqual(len(set(steps[:6])), 6)
        self.assertEqual(set(steps[5:10]), {steps[5]})
        self.assertEqual(steps[10], steps[0])


class Butterfly(unittest.TestCase):
    def flights(self, name, dice):
        letters = visitor.seats(name, 44, 142, 50, dice)
        return letters, visitor.routes(room.perch(dice.randrange(1, 11)), letters)

    def test_it_never_flies_backwards(self):
        for seed in range(60):
            dice = random.Random(seed)
            for points, from_rest, to_rest, *_ in self.flights(("Ada Lovelace", "Bo", "Girin", "Alexandria M")[seed % 4], dice)[1]:
                spots, way = visitor.fly(points, 0, 6, from_rest, to_rest, dice)
                for a, b in zip(spots, spots[1:]):
                    self.assertGreaterEqual((b[1] - a[1]) * way, -1e-6)
                for a, (_, _, _, lean), b in zip(spots, spots[2:], spots[4:]):   # the nose points where it goes
                    turn = math.degrees(math.atan2(b[2] - a[2], abs(b[1] - a[1]) + 1e-6)) - lean
                    self.assertLess(abs(turn), 45)

    def test_it_hops_to_another_word(self):
        for seed in range(40):
            letters, _ = self.flights("Ada Lovelace", random.Random(seed))
            self.assertEqual(len(letters), 4)
            for a, b in (letters[:2], letters[2:]):
                self.assertNotEqual(a[0] > 3, b[0] > 3)

    def test_every_name_has_a_way(self):
        for name in ("", "V", "Bo", "\u0905\u0926\u093f\u0924\u093f", "x" * 80):
            letters = card.title(name, 142, "#000000", random.Random(1))[1]
            self.assertGreaterEqual(len(visitor.routes((528, 171), letters)), 2)

    def test_it_stays_away_from_what_iris_says(self):
        for seed in range(80):
            dice = random.Random(seed)
            for points, from_rest, to_rest, *_ in self.flights(("Ada Lovelace", "Bo", "Girin Chutia", "Alexandria Montgomery")[seed % 4], dice)[1]:
                for _, x, y, _ in visitor.fly(points, 0, 6, from_rest, to_rest, dice)[0]:
                    if 480 < x < 800:   # the lowest line ends at 84
                        self.assertGreater(y, 90, (seed, x))


class Drawing(unittest.TestCase):
    def tearDown(self):
        iris.wear("oat latte")

    def test_every_move_and_color_is_a_valid_picture(self):
        me = {"name": "Tom & <Jerry>", "role": 'a "role"', "fields": ""}
        for color in iris.COLORS:
            iris.wear(color)
            for move in iris.MOVES:
                for theme in card.THEMES:
                    xml.dom.minidom.parseString(card.card(theme, me, dict(move=move, lines=world.lines(move, ["it's *<me>* & you", "two"], "a song", [["News <1>", ""]] * 4), bug=True), flower="#3572A5"))
        for waterings in range(1, 12):
            xml.dom.minidom.parseString(card.card("dark", me, dict(move="chill", lines=world.lines("chill", ["hi"])), waterings))

    def test_a_phone_gets_a_taller_card(self):
        scene = dict(move="joyful", lines=world.lines("joyful", ["hi", "*22* *commits*"], "*Yellow* by Coldplay", [["News", ""]]))
        for me in ({"name": "Ada Lovelace", "role": "Writer", "fields": "Analytical engines, algorithms, poetry and a few more things"}, {"name": "Ada", "role": "", "fields": ""},
                   {"name": "\u0917\u093f\u0930\u093f\u0928", "role": "<b>", "fields": "one"}, {"name": "A" * 60, "role": "B" * 90, "fields": "C" * 90}):
            for theme in card.THEMES:
                art = xml.dom.minidom.parseString(card.card(theme, me, scene, phone=True)).documentElement
                left, top, wide, high = map(int, art.getAttribute("viewBox").split())
                self.assertEqual((left + wide, top + high), (card.W, card.H))
                self.assertGreater(high, wide * .9)
                for text in art.getElementsByTagName("text"):
                    if float(text.getAttribute("y")) < 0:
                        self.assertGreater(float(text.getAttribute("y")) - float(text.getAttribute("font-size")), top)

    def test_the_words_are_on_the_card(self):
        me = {"name": "Ada", "role": "", "fields": ""}
        art = card.card("light", me, dict(move="chill", lines=world.lines("chill", ["hi there"], "Yellow", [["Breaking", ""], ["Again", ""]])))
        shown = [text.firstChild.data for text in xml.dom.minidom.parseString(art).getElementsByTagName("text")]
        for word in ("hi", "there", "Yellow", "Breaking", "Again", "In Iris's headphones", "Iris is reading"):
            self.assertEqual(shown.count(word), 1, word)
        self.assertIn("In Iris&#x27;s headphones Yellow. Iris is reading Breaking. Again", art)

    OPENING = [HI, "*1* *update* shipped this week", "*22* *commits* this week", "*50* *stars* so far. i clap for every one"]

    def play(self, move, day=1, night=False):
        lines = world.lines(move, self.OPENING, "a", [[str(i), ""] for i in range(10)])
        return iris.play(move, random.Random(day), lines, night)

    def test_the_moves_follow_the_words(self):
        for move in iris.MOVES:
            for night in (False, True):
                act = self.play(move, 1, night)
                self.assertEqual(act["seconds"], 44 + 22 + 40 + 50)
                self.assertEqual([len(act["open"]), act["open"][0][0]], [1, 0])   # it says hi once, and first
                self.assertAlmostEqual(act["pops"][iris.STAR][-1][0], 33, delta=1)
                self.assertAlmostEqual(act["water"], 44, delta=.1)
                self.assertEqual([min(x for _, x in act["across"]), act["across"][-1][1]], [-66, 0])
                self.assertEqual([act["songs"], act["papers"], len(act["headlines"])], [[(66, 106)], [(106, 156)], 5])
                if move == "confident":
                    self.assertAlmostEqual(act["pops"][iris.CHECK][0][0], 11, delta=1)

    def test_it_never_jumps_and_changes_every_day(self):
        for move in iris.MOVES:
            orders = set()
            for day in range(8):
                act = self.play(move, day, day % 2 == 0)
                orders.add(str(act["roll"]))
                for part in ("turn", "tip", "lift", "roll", "stretch", "left", "right"):
                    keys = act[part]
                    self.assertEqual([keys[0][0], keys[-1][0]], [0, act["seconds"]], (move, part))
                    for a, b in zip(keys, keys[1:]):   # it never goes back in time, or jumps
                        self.assertLess(a[0], b[0], (move, part))
                        if part in ("left", "right"):
                            self.assertLess(math.hypot(b[1] - a[1], b[2] - a[2]) / (b[0] - a[0]), 400, (move, part, a[0]))
                    whole = 360 if part in ("turn", "tip") else 1e9
                    for start, end in zip(keys[0][1:], keys[-1][1:]):
                        self.assertAlmostEqual((end - start) % whole % whole, 0, 6)
            self.assertGreater(len(orders), 5, move)

    def test_it_falls_like_things_do(self):
        up = [(0, 0), (1, 10), (2, 0)]
        self.assertGreater(iris.height(up, 1.5), 7)   # it hangs at the top
        self.assertGreater(iris.height(up, 1.9) - iris.height(up, 2), 1.8)   # and is fast at the ground
        self.assertEqual([iris.height(up, t) for t in (0, 1, 2)], [0, 10, 0])

    def test_its_eyes_are_alive(self):
        for move in iris.MOVES:
            for day in range(4):
                act = self.play(move, day)
                gaps = [b - a for a, b in zip(act["blinks"], act["blinks"][1:])]
                self.assertGreater(min(gaps), .3)
                self.assertLess(max(gaps), 6)
                self.assertGreater(len({round(gap, 1) for gap in gaps}), 8)   # never like a clock
                self.assertEqual(len(act["glances"]), 3)
                css = iris.gaze(act)
                spots = [(float(t) * act["seconds"] / 100, float(x), float(y)) for t, x, y in re.findall(r"([\d.]+)%\{transform:translate\(([-\d.]+)px,([-\d.]+)px\)\}", css)]
                self.assertEqual([spots[0][1:], spots[-1][1:]], [(0, 0), (0, 0)])
                self.assertTrue(all(abs(x) <= 10 and -17.1 <= y <= 8 for _, x, y in spots))   # the face stays on the screen
                self.assertLess(min(x for t, x, _ in spots if 50 < t < 60), -6)   # it looks at what it waters

    def test_only_one_kind_of_sign_when_nothing_moves(self):
        for move in iris.MOVES:
            self.assertLessEqual(len(self.play(move)["pops"]), 4)   # the card hides the second, third and fourth
        self.assertIn(".sign1,.sign2,.sign3{display:none}", card.card("light", {"name": "Ada", "role": "", "fields": ""}, dict(move="chill", lines=world.lines("chill", ["hi"]))))

    def test_hello_changes_every_day(self):
        days = [NOW + dt.timedelta(days=i) for i in range(3)]
        self.assertEqual(len({world.hello("Me", day) for day in days}), 3)
        self.assertFalse(any("new" in world.hello("Me", day, False) for day in days))   # nothing new, nothing promised

    def test_its_hands_stay_on_the_card(self):
        def spot(keys, t):
            for a, b in zip(keys, keys[1:]):
                if a[0] <= t <= b[0]:
                    return [x + (y - x) * (t - a[0]) / (b[0] - a[0]) for x, y in zip(a[1:], b[1:])]
        for move in iris.MOVES:
            for day in range(4):
                act = self.play(move, day)
                for i in range(act["seconds"] * 10):
                    t = i / 10
                    (turn,), (roll,), (across,) = ([math.radians(v) for v in spot(act[one], t)] if one != "across" else spot(act[one], t) for one in ("turn", "roll", "across"))
                    for hand, (x, y, z) in zip(("left", "right"), act["hands"]):
                        dx, dy, _ = spot(act[hand], t)
                        for aside, down in act["swings"][hand]:
                            if aside[0][0] <= t < aside[-1][0]:
                                dx, dy = dx + spot(aside, t)[0], dy + spot(down, t)[0]
                        flat = x * math.cos(turn) + z * math.sin(turn) + dx
                        far = room.IRIS[0] + across + flat * math.cos(roll) - (y + dy - 71) * math.sin(roll)
                        self.assertLess(far + 14, card.W - 4, (move, day, hand, t))

    def test_its_hands_move_with_the_music(self):
        for move in iris.MOVES:
            for day, night in ((0, False), (1, False), (2, True)):
                act = self.play(move, day, night)
                (start, end), = act["songs"]
                for hand, side, (x, y, _) in zip(("left", "right"), (-1, 1), act["hands"]):
                    (aside, down), = act["swings"][hand]
                    self.assertTrue(all(a[0] < b[0] for keys in (act[hand], aside, down) for a, b in zip(keys, keys[1:])))
                    axis = lambda keys, n: [(key[0], key[n]) for key in keys]
                    swung = lambda keys, t: iris.at(keys, t) if keys[0][0] < t < keys[-1][0] else 0
                    path = [(x + iris.at(axis(act[hand], 1), t) + swung(axis(aside, 1), t), y + iris.at(axis(act[hand], 2), t) + swung(axis(down, 1), t))
                            for t in (start + i / 20 for i in range(round((end - start) * 20) + 1))]
                    speeds = [math.dist(a, b) * 20 for a, b in zip(path, path[1:])]
                    self.assertLess(max(speeds), 300)   # no jumps
                    still, longest = 0, 0
                    for i, speed in enumerate(speeds):
                        near = math.dist(path[i], (side * iris.GRIP[0], iris.GRIP[1])) < 9   # it may rest on the headphones
                        still = 0 if speed > 1 or near else still + 1
                        longest = max(longest, still)
                    self.assertLess(longest / 20, .3, (move, night, hand))
                    for t, lifted in ((.6, iris.LIFTED), (1.15, 0), (end - start - 1.15, 0), (end - start - .6, iris.LIFTED)):   # and it holds them on the way
                        self.assertLess(math.dist(path[round(t * 20)], (side * iris.GRIP[0], iris.GRIP[1] - lifted)), 1)

    def test_other_alphabets_get_another_font(self):
        self.assertIn('class="i"', card.line("Ada", 46, 186, 20, "#000000"))
        self.assertNotIn('class="i"', card.line("Zo\u00eb", 46, 186, 20, "#000000"))
        said = card.speak(world.lines("chill", ["\u0928\u092e\u0938\u094d\u0924\u0947", "hello"]), "light")[0]
        self.assertIn('<text class="w0"', said)
        self.assertIn('<text class="i w0"', said)

    def test_the_words_fit(self):
        for said in ("hi", "supercalifragilisticexpialidocious " * 6, "*3* *updates* shipped this week, *8* this month", ("Wm" * 5 + " ") * 9, "x" * 200, "a word or two " * 7):
            size, parts = card.fitted([(word.strip("*"), word[0] == "*") for word in said.split()])
            self.assertLessEqual(24 + len(parts) * size * 1.2, 82)
            if len(said) < 200 and "super" not in said:
                self.assertLessEqual(max(card.wide(" ".join(word for word, _ in part), size) for part in parts), card.MOST, said)

    def test_lines_end_where_you_would_breathe(self):
        for said in ("*50* *stars* so far. i clap for every one", "a *bug* got *fixed!* the ladybug can stay", "*3* *updates* shipped this week, *8* this month"):
            _, parts = card.fitted([(word.strip("*"), word[0] == "*") for word in said.split()])
            self.assertIn(parts[0][-1][0][-1], ".!,", said)

    def test_words_have_one_plain_color(self):   # Safari blurs a gradient in text
        for theme in card.THEMES:
            art = card.card(theme, {"name": "Ada", "role": "a", "fields": "b"}, dict(move="chill", lines=world.lines("chill", ["*hi* you", "*22* *commits*"], "*Yellow* by Coldplay")))
            for text in xml.dom.minidom.parseString(art).getElementsByTagName("text"):
                self.assertNotIn("url(", text.getAttribute("fill") + text.getAttribute("stroke"))

    def test_every_word_can_be_read(self):
        def bright(color):
            parts = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
            return sum(much * (v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4) for much, v in zip((.2126, .7152, .0722), parts))

        def contrast(a, b):
            low, high = sorted((bright(a), bright(b)))
            return (high + .05) / (low + .05)
        for color in iris.COLORS:
            iris.wear(color)
            for theme, colors in card.THEMES.items():
                paper, dim = colors["paper"], .5 if theme == "dark" else 1
                lit = [paper, iris.mix(paper, iris.CORNER[theme], .4 * dim), iris.mix(paper, iris.GLOW[theme], .3 * dim)]   # plain, and in the light behind Iris's words
                said = card.speak(world.lines("chill", ["*every* *word* *of* *this* *long* *line* you", "*hi*"]), theme)[0]
                for word in {colors["quiet"], *re.findall('fill="(#[0-9a-f]{6})"', said)}:
                    for behind in lit:
                        self.assertGreaterEqual(contrast(word, behind), 4.5, (color, theme, word, behind))

    def test_the_butterfly_only_lights_up_a_dark_card(self):
        me = {"name": "Ada Lovelace", "role": "", "fields": ""}
        self.assertEqual(['id="shine"' in card.card(theme, me, dict(move="chill", lines=world.lines("chill", ["hi"]))) for theme in ("light", "dark")], [False, True])

    def test_every_flower_has_a_color(self):
        for color in (*room.FLOWERS.values(), None):
            xml.dom.minidom.parseString(room.defs("dark", color).replace("<defs>", '<svg xmlns="http://www.w3.org/2000/svg">').replace("</defs>", "</svg>"))

    def test_the_same_day_draws_the_same_card(self):
        me, scene = {"name": "Ada Lovelace", "role": "", "fields": ""}, dict(move="chill", lines=world.lines("chill", ["hi"]))
        draw = lambda day: card.card("light", me, scene, seed="me " + day)
        self.assertEqual(draw("2027-01-01"), draw("2027-01-01"))
        self.assertNotEqual(draw("2027-01-01"), draw("2027-01-02"))


if __name__ == "__main__":
    unittest.main()
