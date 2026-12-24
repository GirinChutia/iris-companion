"""What Iris notices, and what it does about it: your holidays and your own news come first, and then its day.

Its day: the newspaper in the morning, the plant in the afternoon, a song in the evening, and a quiet one at night.

Visitors haven't seen the news, so whatever Iris says has to make sense on its own.
Only public activity counts.
"""
import datetime as dt
import json
import math
import random
import re
import sys
import unicodedata
import urllib.request

NEWS = dt.timedelta(hours=12)   # how long your own news stays on the card: two cards
SAME_DAY = dt.timedelta(days=1) # how long it still picks the song
FEED = dt.timedelta(days=3)     # how far back to look for who gave a star
LONGEST_NAME = 20               # longer ones would crowd the bubble
GOOD_WEEK, GOOD_STARS = 5, 10   # Iris only mentions a number from here up, so a quiet week is never pointed out

QUERY = """query($u:String!,$week:DateTime!){user(login:$u){
  name
  contributionsCollection(from:$week){totalCommitContributions commitContributionsByRepository(maxRepositories:100){contributions(first:10){nodes{occurredAt commitCount}}}}
  pullRequests(states:MERGED,first:20,orderBy:{field:UPDATED_AT,direction:DESC}){nodes{mergedAt title labels(first:10){nodes{name}} baseRepository{name isPrivate owner{login}}}}
  newest:repositories(first:5,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC,orderBy:{field:CREATED_AT,direction:DESC}){nodes{name createdAt}}
  starred:repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC,orderBy:{field:STARGAZERS,direction:DESC}){nodes{name stargazerCount primaryLanguage{color}}}}}"""


def stamp(moment):
    return moment.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def fetch(url, token=None, data=None):
    headers = {"User-Agent": "iris-companion"}
    if token:
        headers["Authorization"] = "bearer " + token
    request = urllib.request.Request(url, data=json.dumps(data).encode() if data else None, headers=headers)
    with urllib.request.urlopen(request, timeout=20) as reply:
        return json.load(reply)


def ask(user, token, now):
    found = fetch("https://api.github.com/graphql", token,
                  {"query": QUERY, "variables": {"u": user, "week": stamp(now - dt.timedelta(days=7))}})
    if found.get("errors"):
        raise RuntimeError("GitHub answered with an error: %s" % found["errors"])
    return found["data"]["user"]

# ---------------------------------------------------------------- holidays


def read_holidays(text):
    """{date: greeting} from lines like "01-14 happy pongal!" or, for a date that moves, "2027-10-29 happy diwali!"."""
    holidays = {}
    for line in filter(None, (line.strip() for line in text.splitlines())):
        found = re.fullmatch(r"((?:\d{4}-)?\d\d-\d\d)\s+(.+)", line)
        if not found:
            raise SystemExit('a holiday should look like "01-14 happy pongal!" or "2027-10-29 happy diwali!", not "%s"' % line)
        holidays[found[1]] = found[2]
    return holidays


def greeting(holidays, today):
    day = today.isoformat()
    return holidays.get(day) or holidays.get(day[5:])

# ---------------------------------------------------------------- stars


def activity(user, repo, token):
    """A repository's public feed. It is open to anyone, in case the workflow's token is turned away."""
    for key in (token, None):
        try:
            return fetch("https://api.github.com/repos/%s/%s/events?per_page=100" % (user, repo), key)
        except Exception as problem:
            print("could not read the feed of %s: %s" % (repo, problem), file=sys.stderr)
    return []


def newest_fan(repos, user, since, token, feed):
    """Who starred last. The list of stars is closed to the workflow's token, but the feed mentions them."""
    fans = [(event["created_at"], event["actor"]["login"]) for repo in repos for event in feed(user, repo, token)
            if event["type"] == "WatchEvent" and event["created_at"] >= since and event["actor"]["login"].lower() != user.lower()]
    name = max(fans)[1] if fans else ""
    return name if len(name) <= LONGEST_NAME else ""


def count_stars(found, user, before, now, token=None, feed=activity):
    """What to remember until next time: every count, and the latest thank you.

    A new star is a count that went up. The name is a bonus: until the feed has it, Iris just says thanks.
    """
    counts = {repo["name"]: repo["stargazerCount"] for repo in found["starred"]["nodes"]}
    old = before.get("counts", {})
    rose = sorted(repo for repo, count in counts.items() if count > old.get(repo, count))
    fell = any(count < old.get(repo, count) for repo, count in counts.items())
    stars = {"counts": dict(sorted(counts.items()))}
    if rose:
        stars.update(latest=stamp(now), repos=rose)
    elif before.get("latest", "") > stamp(now - SAME_DAY) and not fell:   # a star taken back ends the thank you
        stars.update({key: before[key] for key in ("latest", "repos", "name") if key in before})
    if "latest" in stars and "name" not in stars:
        name = newest_fan(stars["repos"], user, stamp(now - FEED), token, feed)
        if name:
            stars["name"] = name
    return stars

# ---------------------------------------------------------------- the plant


def water(found, before, today):
    """Every day with a commit waters the plant once. It starts as a seed, and a quiet day only means it waits."""
    if not before:
        return {"waterings": 1, "last": today.isoformat()}
    days = {day["occurredAt"][:10] for repo in found["contributionsCollection"]["commitContributionsByRepository"] for day in repo["contributions"]["nodes"]}
    new = {day for day in days if day > before["last"]}
    return {"waterings": before["waterings"] + len(new), "last": max(new, default=before["last"])}



def language(found):
    """The color GitHub gives the language most of your repositories are in."""
    colors = [repo["primaryLanguage"]["color"] for repo in found["starred"]["nodes"] if repo.get("primaryLanguage") and repo["primaryLanguage"]["color"]]
    return max(sorted(set(colors)), key=colors.count, default=None)

# ---------------------------------------------------------------- the newspaper

FRONT_PAGE = "https://hn.algolia.com/api/v1/search?tags=front_page&hitsPerPage=60"
HEADLINES, POINTS, LONGEST = 10, 30, 95


def plain(text):
    """Only letters the card's font has."""
    for fancy, simple in ("\u2018'", "\u2019'", '\u201c"', '\u201d"', "\u2013-", "\u2014-", "\u2026.", "\u00d7x"):
        text = text.replace(fancy, simple)
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return " ".join(text.replace("*", "").split())


def headlines(before, skip=(), read=fetch):
    """The top ten of Hacker News as [title, link]. Questions, quiet stories and words you don't want are left out.

    If it can't be read, Iris keeps yesterday's paper.
    """
    try:
        hits = read(FRONT_PAGE)["hits"]
    except Exception as problem:
        print("could not get the newspaper: %s" % problem, file=sys.stderr)
        return before
    paper = []
    for hit in hits:
        title, link = plain(hit.get("title") or ""), hit.get("url") or ""
        if (link.startswith(("https://", "http://")) and 3 < len(title) <= LONGEST and (hit.get("points") or 0) >= POINTS
                and not re.match(r"(ask|tell) hn\b", title, re.I) and not any(re.search(r"\b%s\b" % re.escape(word), title, re.I) for word in skip)):
            paper.append([re.sub(r"^(show|launch) hn:\s*", "", title, flags=re.I), link])
    return paper[:HEADLINES] or before

# ---------------------------------------------------------------- the songs


MOMENTS = "quiet", "night", "weekend", "bug", "star"
SONGS = """
quiet: Choo Lo by The Local Train
quiet: Tanha Dil by Shaan
quiet: Yellow by Coldplay
night: O Sanam by Lucky Ali
night: Fireflies by Owl City
weekend: Aaoge Tum Kabhi by The Local Train
weekend: Viva La Vida by Coldplay
bug: Fix You by Coldplay
star: A Sky Full of Stars by Coldplay
star: Counting Stars by OneRepublic
"""


def read_songs(text):
    """{moment: [(title, artist)]} from lines like "night: O Sanam by Lucky Ali"."""
    songs = {}
    for line in filter(None, (line.strip() for line in text.splitlines())):
        found = re.fullmatch(r"(\w+)\s*:\s*(.+?)(?:\s+by\s+((?:(?!\sby\s).)+))?", line)
        if not found or found[1].lower() not in MOMENTS:
            raise SystemExit('a song should look like "night: O Sanam by Lucky Ali", and start with %s, not "%s"' % (", ".join(MOMENTS), line))
        songs.setdefault(found[1].lower(), []).append((found[2], found[3] or ""))
    return songs


def song(songs, moments, dice):
    """One for the first moment that has any. Stars mark the words in color."""
    choice = next((songs[moment] for moment in (*moments, "quiet") if songs.get(moment)), None)
    if not choice:
        return song(read_songs(SONGS), moments, dice)
    title, artist = dice.choice(choice)
    return " ".join("*%s*" % word for word in title.replace("*", "").split()) + (" by " + artist.replace("*", "") if artist else "")

# ---------------------------------------------------------------- what to say


def is_bug(pull):
    labels = [label["name"].lower() for label in (pull.get("labels") or {}).get("nodes", [])]
    return any("bug" in label for label in labels) or bool(re.search(r"^(hot)?fix(es|ed)?\b|\bbugs?\b", pull.get("title") or "", re.I))


def news(found, user, nickname, stars):
    """Every (time, move, words, whether it was a bug) worth a reaction."""
    def profile(name):   # it changes whenever the card does, so it says nothing
        return name.lower() == user.lower()

    for pull in found["pullRequests"]["nodes"]:
        repo = pull["baseRepository"]
        if repo and not repo["isPrivate"] and not (profile(repo["name"]) and profile(repo["owner"]["login"])):
            bug = is_bug(pull)
            yield pull["mergedAt"], "confident", ("%s *fixed* a bug!" if bug else "%s *shipped* an update!") % nickname, bug
    for repo in found["newest"]["nodes"]:
        if not profile(repo["name"]):
            yield repo["createdAt"], "excited", "%s started a *new* project!" % nickname, False
    if stars.get("latest"):
        yield stars["latest"], "joyful", "thanks for the *star*, %s!" % stars["name"] if stars.get("name") else "thanks for the *star*!", False


def facts(found, nickname):
    """Numbers worth sharing, if they are good ones."""
    commits = found["contributionsCollection"]["totalCommitContributions"]
    stars = sum(repo["stargazerCount"] for repo in found["starred"]["nodes"])
    if commits >= GOOD_WEEK:
        yield "%d commits this week" % commits
    if stars >= GOOD_STARS:
        yield "%s stars on %s's projects" % (format(stars, ","), nickname)


def react(found, user, nickname, stars, holidays, now, paper=(), songs=None):
    """What Iris does now: the move, a quiet line above the words, and the words themselves."""
    nickname = nickname.replace("*", "")
    worth = list(facts(found, nickname))

    def between(label, things, every):
        """The facts come up regularly, one after every few things."""
        parts = max(1, len(things) // every)
        if worth and len(things) == 1:
            things, parts = things * len(worth), len(worth)
        ends, say, labels = [math.ceil(len(things) * (i + 1) / parts) for i in range(parts)], [], []
        for i, thing in enumerate(things):
            say, labels = say + [thing], labels + [label]
            if worth and i + 1 in ends:
                say, labels = say + [worth[ends.index(i + 1) % len(worth)]], labels + ["%s on GitHub" % nickname]
        return dict(say=say, label=labels)
    today = greeting(holidays, now.date())
    if today:
        return dict(move="party", say=[today])
    seen = sorted(news(found, user, nickname, stars), reverse=True)
    if seen and seen[0][0] > stamp(now - NEWS):
        _, move, words, bug = seen[0]
        return dict(move=move, say=[words, *worth], bug=bug)
    dice = random.Random("%s %s song" % (user.lower(), now.date()))
    if now.hour < 5 or now.hour >= 22:
        return dict(move="night", **between("Iris is listening to", [song(songs or {}, ["night"], dice)], 1))
    if now.hour >= 18:
        lately = [one for one in seen if one[0] > stamp(now - SAME_DAY)]
        moments = (["bug"] if any(one[3] for one in lately) else []) + (["star"] if any(one[1] == "joyful" for one in lately) else [])
        return dict(move="music", **between("Iris is listening to", [song(songs or {}, moments + (["weekend"] if now.weekday() > 4 else []), dice)], 1))
    if now.hour < 12 and paper:
        return dict(move="news", **between("Iris is reading", [title for title, _ in paper], 3))
    return dict(move="chill", say=["hi, i'm *Iris.*", *worth])
