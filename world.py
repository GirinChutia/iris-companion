"""What Iris notices, and what it does about it. Your holidays and your own news come first.

A round: hi and your numbers, the plant, a song and the news. At night the music is quiet.

Visitors haven't seen the news, so whatever Iris says has to make sense on its own.
Only public activity counts.
"""
import datetime as dt
import json
import random
import re
import sys
import unicodedata
import urllib.request

NEWS = dt.timedelta(hours=12)   # how long your own news stays on the card: two cards
SAME_DAY = dt.timedelta(days=1) # how long it still picks the song
WEEK, MONTH = dt.timedelta(days=7), dt.timedelta(days=30)
FEED = dt.timedelta(days=3)     # how far back to look for who gave a star
LONGEST_NAME = 20               # longer ones would crowd the bubble
GOOD_WEEK, GOOD_STARS = 5, 10   # Iris only mentions a number from here up, so a quiet week is never pointed out

QUERY = """query($u:String!,$week:DateTime!,$month:DateTime!){user(login:$u){
  name
  contributionsCollection(from:$week){totalCommitContributions commitContributionsByRepository(maxRepositories:100){contributions(first:10){nodes{occurredAt commitCount}}}}
  month:contributionsCollection(from:$month){totalCommitContributions}
  pullRequests(states:MERGED,first:100,orderBy:{field:UPDATED_AT,direction:DESC}){nodes{mergedAt title labels(first:10){nodes{name}} baseRepository{name isPrivate owner{login}}}}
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
                  {"query": QUERY, "variables": {"u": user, "week": stamp(now - WEEK), "month": stamp(now - MONTH)}})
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
HEADLINES, POINTS, LONGEST = 5, 30, 95


def plain(text):
    """Only letters the card's font has."""
    for fancy, simple in ("\u2018'", "\u2019'", '\u201c"', '\u201d"', "\u2013-", "\u2014-", "\u2026.", "\u00d7x"):
        text = text.replace(fancy, simple)
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return " ".join(text.replace("*", "").split())


def headlines(before, skip=(), read=fetch):
    """The top five of Hacker News as [title, link]. Questions, quiet stories and words you don't want are left out.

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
quiet: Khudi by The Local Train
quiet: Dil Mere by The Local Train
quiet: Yeh Zindagi Hai by The Local Train
quiet: Vaaqif by The Local Train
quiet: Bandey by The Local Train
quiet: Tanha Dil by Shaan
quiet: Bhool Ja by Shaan
quiet: Jab Se Tere Naina by Shaan
quiet: Behti Hawa Sa Tha Woh by Shaan
quiet: Ek Pal Ka Jeena by Lucky Ali
quiet: Na Tum Jaano Na Hum by Lucky Ali
quiet: Safarnama by Lucky Ali
quiet: Gori Teri Aankhen Kahe by Lucky Ali
quiet: Kitni Haseen Zindagi by Lucky Ali
quiet: Yaaron by KK
quiet: Pal by KK
quiet: Dooba Dooba by Silk Route
quiet: Maeri by Euphoria
quiet: Tum Se Hi by Mohit Chauhan
quiet: Kasoor by Prateek Kuhad
quiet: Baarishein by Anuv Jain
quiet: Husn by Anuv Jain
quiet: Firefly by When Chai Met Toast
quiet: Yellow by Coldplay
quiet: Paradise by Coldplay
quiet: Clocks by Coldplay
quiet: The Scientist by Coldplay
quiet: Adventure of a Lifetime by Coldplay
quiet: Something Just Like This by The Chainsmokers & Coldplay
quiet: Good Life by OneRepublic
quiet: I Ain't Worried by OneRepublic
quiet: Sunday Morning by Maroon 5
quiet: Memories by Maroon 5
quiet: Count on Me by Bruno Mars
quiet: Just the Way You Are by Bruno Mars
quiet: Love Story by Taylor Swift
quiet: I'm Yours by Jason Mraz
quiet: Hey, Soul Sister by Train
quiet: As It Was by Harry Styles
quiet: Blinding Lights by The Weeknd
quiet: Sunflower by Post Malone & Swae Lee
quiet: Perfect by Ed Sheeran
night: O Sanam by Lucky Ali
night: Aa Bhi Ja by Lucky Ali
night: Dekha Hai Aise Bhi by Lucky Ali
night: Mizaaj by The Local Train
night: Tu Hi Meri Shab Hai by KK
night: Kun Faya Kun by A. R. Rahman
night: Tum Jab Paas by Prateek Kuhad
night: cold/mess by Prateek Kuhad
night: Alag Aasmaan by Anuv Jain
night: Fireflies by Owl City
night: Sparks by Coldplay
night: Ocean Eyes by Billie Eilish
night: Gravity by John Mayer
night: Night Changes by One Direction
weekend: Aaoge Tum Kabhi by The Local Train
weekend: Chand Sifarish by Shaan & Kailash Kher
weekend: Bum Bum Bole by Shaan
weekend: Dhoom Pichuck Dhoom by Euphoria
weekend: Viva La Vida by Coldplay
weekend: Hymn for the Weekend by Coldplay
weekend: Sugar by Maroon 5
weekend: Happy by Pharrell Williams
weekend: Good Time by Owl City & Carly Rae Jepsen
weekend: The Lazy Song by Bruno Mars
weekend: Levitating by Dua Lipa
weekend: Shake It Off by Taylor Swift
weekend: Can't Stop the Feeling! by Justin Timberlake
bug: Fix You by Coldplay
bug: Believer by Imagine Dragons
bug: On Top of the World by Imagine Dragons
bug: Best Day of My Life by American Authors
star: A Sky Full of Stars by Coldplay
star: Counting Stars by OneRepublic
star: Rewrite the Stars by Zac Efron & Zendaya
star: Firework by Katy Perry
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


def playlist(songs, moments, user, now, most=1):
    """The song for this card: for something worth a song, or else a usual one. Stars mark the words in color.

    Every list is played in an order of its own, on from where the last card stopped. So a song only comes back when
    the others have had their turn.
    """
    if not any(songs.values()):
        return playlist(read_songs(SONGS), moments, user, now, most)
    evening = now - dt.timedelta(hours=5)   # a night belongs to the day before it
    card = evening.toordinal() * 2 + (now.hour < 5) if "night" in moments else now.toordinal() * 3 + max(0, now.hour - 5) // 6

    found = []
    for moment in (*moments, "quiet"):
        order, room = list(dict.fromkeys(songs.get(moment, []))), most - len(found)
        random.Random("%s %s" % (user.lower(), moment)).shuffle(order)
        many = min(len(order), room if moment in ("night", "quiet") else min(room, 1))
        start = card * (most if moment in ("night", "quiet") else 1)
        turn = [order[(start + i) % len(order)] for i in range(len(order))]
        found += [one for one in turn if one not in found][:many]
    return [" ".join("*%s*" % word for word in title.replace("*", "").split()) + (" by " + artist.replace("*", "") if artist else "") for title, artist in found]

# ---------------------------------------------------------------- what to say


def is_bug(pull):
    labels = [label["name"].lower() for label in (pull.get("labels") or {}).get("nodes", [])]
    return any("bug" in label for label in labels) or bool(re.search(r"^(hot)?fix(es|ed)?\b|\bbugs?\b", pull.get("title") or "", re.I))


def news(found, user, stars=None):
    """Every (time, move, words, whether it was a bug) worth a reaction."""
    def profile(name):   # it changes whenever the card does, so it says nothing
        return name.lower() == user.lower()

    for pull in found["pullRequests"]["nodes"]:
        repo = pull["baseRepository"]
        if repo and not repo["isPrivate"] and not (profile(repo["name"]) and profile(repo["owner"]["login"])):
            bug = is_bug(pull)
            yield pull["mergedAt"], "confident", "a *bug* got *fixed!* the ladybug can stay" if bug else "", bug
    for repo in found["newest"]["nodes"]:
        if not profile(repo["name"]):
            yield repo["createdAt"], "excited", "a *new* *project* just started!", False
    if (stars or {}).get("latest"):
        yield stars["latest"], "joyful", "a new *star!* thank you, %s" % stars["name"] if stars.get("name") else "a new *star!* thank you", False


def shipped(found, user, now):
    """How many updates came out lately, or nothing if none did."""
    times = [one[0] for one in news(found, user) if one[1] == "confident"]
    week, month = (sum(time > stamp(now - since) for time in times) for since in (WEEK, MONTH))
    if week:
        return "*%d* *update%s* shipped this week" % (week, "s" * (week > 1)) + (", *%d* this month" % month if month > week else "")
    return "*%d* *update%s* shipped this month" % (month, "s" * (month > 1)) if month else ""


OPENING, WATERING, MUSIC, READING, EACH, STORIES = 44, 22, 40, 50, 11, HEADLINES   # seconds for each part of the round, the most for one line, and how many headlines


HELLO = "hi, i'm *Iris!* "
HELLOS = "i live up here", "i look after the plant", "here's what's new"   # the last one only when there is something


def hello(user, now, worth=True):
    """Another one every day."""
    some = HELLOS if worth else HELLOS[:-1]
    return HELLO + some[(now.toordinal() + len(user)) % len(some)]


def cues(move, said):
    """What each line of the opening is about, for Iris to act on."""
    out = []
    for words in (words.replace("*", "") for words in said):
        out.append("stars" if re.match(r"[\d,]+ stars\b", words) else None if words.startswith("hi") else "main")
    first = out.index("main") if "main" in out else None
    return [None if cue == "main" and (i != first or move == "chill") else cue for i, cue in enumerate(out)]


def fresh(name):
    """The small line above your numbers."""
    first = (name.split() or [""])[0]
    return "Fresh from %s's GitHub" % first if first and plain(first) == first and len(first) <= LONGEST_NAME else "Fresh from GitHub"


def lines(move, said, songs=(), paper=(), water=True, name=""):
    """The whole round, line by line: hi and your numbers, the plant, a song and the news. iris.play acts it out."""
    said, stories = said[:4], [title for title, _ in paper][:STORIES]
    out = [dict(say=one, label=fresh(name) if i else "", cue=cue, lasts=min(EACH, OPENING / len(said))) for i, (one, cue) in enumerate(zip(said, cues(move, said)))]
    out += [dict(say="", label="", cue="water", lasts=WATERING)] * water   # no words: there is something to see
    out += [dict(say=one, label="In Iris's headphones", cue="music", lasts=MUSIC / len(songs)) for one in songs]
    return out + [dict(say=one, label="Iris is reading", cue="news", lasts=READING / len(stories)) for one in stories]


def facts(found, user, now):
    """Numbers worth sharing, if they are good ones."""
    commits, month = (found.get(since, {}).get("totalCommitContributions", 0) for since in ("contributionsCollection", "month"))
    stars = sum(repo["stargazerCount"] for repo in found["starred"]["nodes"])
    if commits >= GOOD_WEEK:
        yield "*%d* *commits* this week" % commits + (", *%d* this month" % month if month > commits else "")
    if stars >= GOOD_STARS:
        yield "*%s* *stars* so far. i clap for every one" % format(stars, ",")
    if shipped(found, user, now):
        yield shipped(found, user, now)


def react(found, user, stars, holidays, now, paper=(), songs=None, name=""):
    """What Iris does now: how it starts, and every line of the round."""
    worth, bug = list(facts(found, user, now)), False
    hi = hello(user, now, bool(worth))
    seen = sorted(news(found, user, stars), reverse=True)
    today = greeting(holidays, now.date())
    if today:
        move, said = "party", [today, *worth]
    elif seen and seen[0][0] > stamp(now - NEWS):
        _, move, words, bug = seen[0]
        words = words or shipped(found, user, now)
        said = [hi, words, *(one for one in worth if one != words)]
    else:
        move, said = "chill", [hi, *worth]
    night = now.hour < 5 or now.hour >= 22
    lately = [one for one in seen if one[0] > stamp(now - SAME_DAY)]
    moments = ["night"] if night else [moment for moment, fits in (
        ("bug", any(one[3] for one in lately)), ("star", any(one[1] == "joyful" for one in lately)), ("weekend", now.weekday() > 4)) if fits]
    tunes = playlist(songs or {}, moments, user, now)
    return dict(move=move, lines=lines(move, said, tunes, paper, name=name), night=night, bug=bug)
