"""python3 -m unittest"""
import datetime as dt
import unittest
import xml.dom.minidom

import card
import iris
import world

NOW = dt.datetime(2027, 2, 10, 12, tzinfo=dt.timezone.utc)
PUBLIC = {"name": "app", "isPrivate": False, "owner": {"login": "me"}}


def ago(hours):
    return world.stamp(NOW - dt.timedelta(hours=hours))


def found(pulls=(), repos=(), stars=0, commits=0):
    return {"contributionsCollection": {"totalCommitContributions": commits},
            "pullRequests": {"nodes": [{"mergedAt": ago(h), "baseRepository": repo} for h, repo in pulls]},
            "newest": {"nodes": [{"name": name, "createdAt": ago(h)} for name, h in repos]},
            "starred": {"nodes": [{"name": "app", "stargazerCount": stars}]}}


def react(memory=None, holidays=None, now=NOW, **seen):
    return world.react(found(**seen), "Me", "Ada", memory or {}, holidays or {}, now)


class Reactions(unittest.TestCase):
    def test_an_ordinary_day(self):
        self.assertEqual(react(), ("chill", ["hi, i'm Iris."]))

    def test_a_merge_is_news_for_three_days(self):
        self.assertEqual(react(pulls=[(71, PUBLIC)]), ("confident", ["Ada shipped an update!"]))
        self.assertEqual(react(pulls=[(73, PUBLIC)])[0], "chill")

    def test_private_deleted_and_profile_repositories_say_nothing(self):
        for repo in (dict(PUBLIC, isPrivate=True), None, dict(PUBLIC, name="me")):
            self.assertEqual(react(pulls=[(5, repo)])[0], "chill")
        self.assertEqual(react(repos=[("ME", 5)])[0], "chill")

    def test_the_latest_news_wins(self):
        self.assertEqual(react(pulls=[(5, PUBLIC)], repos=[("new", 2)]), ("excited", ["Ada started a new project!"]))
        self.assertEqual(react({"latest": ago(1), "name": "octocat"}, pulls=[(5, PUBLIC)]), ("joyful", ["thanks for the star, octocat!"]))

    def test_only_good_numbers(self):
        self.assertEqual(react(commits=22, stars=1234)[1][1:], ["22 commits this week.", "1,234 stars on Ada's projects."])
        self.assertEqual(react(commits=4, stars=9)[1][1:], [])

    def test_holidays(self):
        days = world.read_holidays("  01-14 happy pongal!\n\n2027-10-29 happy diwali!\n")
        on = lambda date: react(holidays=days, now=dt.datetime.fromisoformat(date + "T12:00:00+05:30"), commits=22)
        self.assertEqual(on("2027-01-14"), ("joyful", ["happy pongal!"]))
        self.assertEqual(on("2029-01-14")[0], "joyful")
        self.assertEqual(on("2027-10-29")[0], "joyful")
        self.assertEqual(on("2028-10-29")[0], "chill")
        self.assertRaises(SystemExit, world.read_holidays, "pongal")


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
        self.assertEqual(self.count(29, {"counts": {"app": 29}, "latest": ago(80), "repos": ["app"]}), {})


class Drawing(unittest.TestCase):
    def tearDown(self):
        iris.wear("oat latte")

    def test_every_move_and_color_is_a_valid_picture(self):
        me = {"name": "Tom & <Jerry>", "role": 'a "role"', "fields": ""}
        for color in iris.COLORS:
            iris.wear(color)
            for move in iris.MOVES:
                for theme in card.THEMES:
                    xml.dom.minidom.parseString(card.card(theme, me, move, ["it's <me> & you", "two"]))

    def test_other_alphabets_get_another_font(self):
        self.assertIn("Bricolage", card.typeface("Ada Lovelace"))
        self.assertNotIn("Bricolage", card.typeface("Zoë"))


if __name__ == "__main__":
    unittest.main()
