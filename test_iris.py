"""python3 -m unittest"""
import datetime as dt
import math
import random
import unittest
import xml.dom.minidom

import card
import iris
import news
import room
import visitor
import world

NOW = dt.datetime(2027, 2, 10, 14, tzinfo=dt.timezone.utc)   # an afternoon for watering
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


def does(*args, **kwargs):
    scene = react(*args, **kwargs)
    return scene["move"], scene["say"]


class Reactions(unittest.TestCase):
    def test_an_ordinary_afternoon(self):
        self.assertEqual(does(), ("chill", ["hi, i'm *Iris.*"]))

    def test_your_news_stays_for_two_cards(self):
        self.assertEqual(does(pulls=[(11, PUBLIC)]), ("confident", ["hi *there!*", "1 new *update* shipped this week, total 1 this month"]))
        self.assertEqual(does(pulls=[(13, PUBLIC)])[0], "chill")

    def test_private_deleted_and_profile_repositories_say_nothing(self):
        for repo in (dict(PUBLIC, isPrivate=True), None, dict(PUBLIC, name="me")):
            self.assertEqual(does(pulls=[(5, repo)])[0], "chill")
        self.assertEqual(does(repos=[("ME", 5)])[0], "chill")

    def test_the_latest_news_wins(self):
        self.assertEqual(does(pulls=[(5, PUBLIC)], repos=[("new", 2)]), ("excited", ["hi *there!*", "a *new* project just started!", "1 new *update* shipped this week, total 1 this month"]))
        self.assertEqual(does({"latest": ago(1), "name": "octocat"}, pulls=[(5, PUBLIC)]), ("joyful", ["hi *there!*", "thanks for the *star*, octocat!", "1 new *update* shipped this week, total 1 this month"]))

    def test_a_bug_fix_is_told_apart(self):
        for title, labels, bug in (("Fix the login", [], True), ("add a prefix", [], False), ("tidy up", ["bug"], True), ("debugging notes", [], False)):
            self.assertEqual(world.is_bug({"title": title, "labels": {"nodes": [{"name": name} for name in labels]}}), bug, title)

    def test_only_good_numbers(self):
        self.assertEqual(does(commits=22, stars=1234)[1][1:], ["22 commits this week", "1,234 stars on GitHub so far"])
        self.assertEqual(does(commits=4, stars=9)[1][1:], [])

    def test_your_numbers_come_up_all_day(self):
        paper, both = [["Story %d" % i, "https://a.b"] for i in range(10)], ["22 commits this week", "50 stars on GitHub so far"]
        at = lambda hour, **seen: react(now=NOW.replace(hour=hour), paper=paper, songs={"quiet": [("Yellow", "")]}, **seen)
        news = at(8, commits=22, stars=50)
        self.assertEqual([i for i, one in enumerate(news["say"]) if one in both], [4, 8, 12])
        self.assertEqual([one for one in news["say"] if one not in both], [title for title, _ in paper])
        self.assertEqual([label == "Meanwhile on GitHub" for label in news["label"]], [one in both for one in news["say"]])
        for hour in (2, 19, 23):
            self.assertEqual(at(hour, commits=22, stars=50)["say"], ["*Yellow*", both[0], "*Yellow*", both[1]])
            self.assertEqual(at(hour, commits=22)["say"], ["*Yellow*", both[0]])
            self.assertEqual(at(hour, commits=4)["say"], ["*Yellow*"])
        self.assertEqual(at(14, commits=22, stars=50)["say"][1:], both)
        self.assertEqual(react(commits=22, stars=50, pulls=[(5, PUBLIC)])["say"][2:], both)

    def test_a_day(self):
        paper, songs = [["A headline", "https://a.b"]], world.read_songs("quiet: Tanha Dil by Shaan\nnight: O Sanam by Lucky Ali\nbug: Fix You by Coldplay")
        at = lambda hour, **seen: does(now=NOW.replace(hour=hour), paper=paper, songs=songs, **seen)
        self.assertEqual(at(8), ("news", ["A headline"]))
        self.assertEqual(at(13)[0], "chill")
        self.assertEqual(at(19), ("music", ["*Tanha* *Dil* by Shaan"]))
        self.assertEqual([at(hour) for hour in (23, 2)], [("night", ["*O* *Sanam* by Lucky Ali", "*Tanha* *Dil* by Shaan"])] * 2)
        self.assertEqual(does(now=NOW.replace(hour=8))[0], "chill")   # without a newspaper, the plant gets the morning too

    def test_more_to_say(self):
        pulls = [(20, PUBLIC), (40, PUBLIC), (90, PUBLIC), (200, PUBLIC), (900, PUBLIC)]
        self.assertEqual(react(pulls=pulls)["say"][1:], ["3 new *updates* shipped this week, total 4 this month"])
        self.assertEqual(react(pulls=pulls[3:])["say"][1:], ["1 update shipped this month"])
        self.assertEqual(react(pulls=pulls[4:])["say"][1:], [])
        month = dict(found(commits=22), month={"totalCommitContributions": 90})
        self.assertEqual(list(world.facts(month, "Me", NOW)), ["22 commits this week, total 90 this month"])
        for step, words in enumerate(world.GROWN, 1):
            scene = world.react(found(commits=22, stars=50), "Me", {}, {}, NOW, step=step)
            self.assertEqual(scene["say"], ["hi, i'm *Iris.*", "22 commits this week", "50 stars on GitHub so far", world.THIRSTY, words])
        self.assertEqual(react(commits=22, holidays={"02-10": "happy day!"})["say"], ["happy day!", "22 commits this week"])

    def test_songs(self):
        self.assertEqual(world.read_songs(" night: Stand by Me by Ben E. King \nquiet: Humming"), {"night": [("Stand by Me", "Ben E. King")], "quiet": [("Humming", "")]})
        self.assertRaises(SystemExit, world.read_songs, "dinner: Yellow by Coldplay")
        for moment in world.MOMENTS:
            songs = world.playlist({}, [moment], random.Random(1))
            self.assertEqual([len(songs), len(set(songs))], [3, 3])
        self.assertEqual(world.playlist({"quiet": [("Mine", "Me")]}, ["star"], random.Random(1)), ["*Mine* by Me"])
        self.assertEqual(world.playlist({"quiet": [("Mine", "Me")], "star": [("Shine", "")]}, ["star"], random.Random(1)), ["*Shine*", "*Mine* by Me"])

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
        self.assertEqual(len(self.read(*[("Story %d" % i, "https://a.b/%d" % i, 90) for i in range(30)])), 10)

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
            letters, flights = card.title(name, 142, "#000000", random.Random(1))[1], None
            self.assertGreaterEqual(len(visitor.routes((528, 171), letters)), 2)

    def test_it_stays_away_from_what_iris_says(self):
        for seed in range(80):
            dice = random.Random(seed)
            for points, from_rest, to_rest, *_ in self.flights(("Ada Lovelace", "Bo", "Girin Chutia", "Alexandria Montgomery")[seed % 4], dice)[1]:
                for _, x, y, _ in visitor.fly(points, 0, 6, from_rest, to_rest, dice)[0]:
                    if 480 < x < 800:   # the lowest line ends at 75
                        self.assertGreater(y, 84, (seed, x))


class Drawing(unittest.TestCase):
    def tearDown(self):
        iris.wear("oat latte")

    def test_every_move_and_color_is_a_valid_picture(self):
        me = {"name": "Tom & <Jerry>", "role": 'a "role"', "fields": ""}
        for color in iris.COLORS:
            iris.wear(color)
            for move in iris.MOVES:
                for theme in card.THEMES:
                    xml.dom.minidom.parseString(card.card(theme, me, dict(move=move, say=["it's *<me>* & you", "two"], label="so", bug=True), flower="#3572A5"))
        for waterings in range(1, 12):
            xml.dom.minidom.parseString(card.card("dark", me, dict(move="chill", say=["hi"]), waterings))

    def test_a_label_changes_with_what_it_is_about(self):
        me = {"name": "Ada", "role": "", "fields": ""}
        art = card.card("light", me, dict(move="news", say=["one", "two", "22 commits this week"], label=["Iris is reading"] * 2 + ["Ada on GitHub"]))
        xml.dom.minidom.parseString(art)
        self.assertEqual([art.count(">%s</text>" % label) for label in ("Iris is reading", "Ada on GitHub")], [1, 1])
        self.assertIn("Iris is reading one. two. Ada on GitHub 22 commits this week", art)

    LINES = ["hi *there!*", "1 new *update* shipped this week, total 1 this month", "22 commits this week", "50 stars on GitHub so far", world.THIRSTY, world.GROWN[1]]

    def test_the_moves_follow_the_words(self):
        for move in iris.MOVES:
            free = move not in ("music", "night", "news")
            act = iris.play(move, random.Random(1), world.cues(move, self.LINES))
            self.assertEqual(act["seconds"], len(self.LINES) * card.TURN)
            self.assertEqual(len(act["open"]), 1, move)   # it says hi once, and first
            self.assertLess(act["open"][0][0], 1)
            (stars, _), = [one for one in act["pops"][iris.STAR] if 20 < one[0] < 28]
            self.assertLess(stars - 3 * card.TURN, 5, move)   # the stars come up while it talks about them
            self.assertEqual(act["water"] is not None, free, move)
            if free:   # it goes to the plant once, right when it says so
                self.assertAlmostEqual(act["water"], 4 * card.TURN, delta=.1)
                self.assertEqual([min(x for _, x in act["across"]), act["across"][-1][1]], [-66, 0])
            if move == "confident":
                self.assertAlmostEqual(act["pops"][iris.CHECK][0][0], card.TURN, delta=1)

    def test_it_never_jumps_and_changes_every_day(self):
        for move in iris.MOVES:
            orders = set()
            for day in range(8):
                act = iris.play(move, random.Random(day), world.cues(move, self.LINES))
                orders.add(str(act["roll"]))
                for part in ("turn", "tip", "lift", "roll", "stretch", "left", "right"):
                    keys = act[part]
                    self.assertEqual([keys[0][0], keys[-1][0]], [0, act["seconds"]], (move, part))
                    for a, b in zip(keys, keys[1:]):   # it never goes back in time, or jumps
                        self.assertLessEqual(a[0], b[0], (move, part))
                        if b[0] - a[0] < .001:
                            self.assertEqual(a[1:], b[1:], (move, part, a[0]))
                    whole = 360 if part in ("turn", "tip") else 1e9
                    for start, end in zip(keys[0][1:], keys[-1][1:]):
                        self.assertAlmostEqual((end - start) % whole % whole, 0, 6)
            self.assertGreater(len(orders), 2, move)

    def test_other_alphabets_get_another_font(self):
        self.assertIn("Bricolage", card.typeface("Ada Lovelace", "hi"))
        self.assertNotIn("Bricolage", card.typeface("Zo\u00eb", "hi"))
        self.assertNotIn("Geist", card.typeface("Ada Lovelace", "\u0928\u092e\u0938\u094d\u0924\u0947"))

    def test_the_butterfly_only_lights_up_a_dark_card(self):
        me = {"name": "Ada Lovelace", "role": "", "fields": ""}
        self.assertEqual(['id="shine"' in card.card(theme, me, dict(move="news", say=["hi"])) for theme in ("light", "dark")], [False, True])

    def test_every_flower_has_a_color(self):
        for color in (*room.FLOWERS.values(), None):
            xml.dom.minidom.parseString(room.defs("dark", color).replace("<defs>", '<svg xmlns="http://www.w3.org/2000/svg">').replace("</defs>", "</svg>"))

    def test_the_same_day_draws_the_same_card(self):
        me, scene = {"name": "Ada Lovelace", "role": "", "fields": ""}, dict(move="chill", say=["hi"])
        draw = lambda day: card.card("light", me, scene, seed="me " + day)
        self.assertEqual(draw("2027-01-01"), draw("2027-01-01"))
        self.assertNotEqual(draw("2027-01-01"), draw("2027-01-02"))


if __name__ == "__main__":
    unittest.main()
