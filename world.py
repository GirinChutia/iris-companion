"""What Iris notices: your holidays, merged pull requests, new projects and stars.

Visitors haven't seen the news, so whatever Iris says has to make sense on its own.
Only public activity counts.
"""
import datetime as dt
import json
import re
import sys
import urllib.request

NEWS = dt.timedelta(days=3)     # how long something stays news
LONGEST_NAME = 20               # longer ones would crowd the bubble
GOOD_WEEK, GOOD_STARS = 5, 10   # Iris only mentions a number from here up, so a quiet week is never pointed out

QUERY = """query($u:String!,$week:DateTime!){user(login:$u){
  name
  contributionsCollection(from:$week){totalCommitContributions}
  pullRequests(states:MERGED,first:20,orderBy:{field:UPDATED_AT,direction:DESC}){nodes{mergedAt baseRepository{name isPrivate owner{login}}}}
  newest:repositories(first:5,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC,orderBy:{field:CREATED_AT,direction:DESC}){nodes{name createdAt}}
  starred:repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC,orderBy:{field:STARGAZERS,direction:DESC}){nodes{name stargazerCount}}}}"""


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
    elif before.get("latest", "") > stamp(now - NEWS) and not fell:   # a star taken back ends the thank you
        stars.update({key: before[key] for key in ("latest", "repos", "name") if key in before})
    if "latest" in stars and "name" not in stars:
        name = newest_fan(stars["repos"], user, stamp(now - NEWS), token, feed)
        if name:
            stars["name"] = name
    return stars

# ---------------------------------------------------------------- what to say


def news(found, user, nickname, stars):
    """Every (time, move, words) worth a reaction."""
    def profile(name):   # it changes whenever the card does, so it says nothing
        return name.lower() == user.lower()

    for pull in found["pullRequests"]["nodes"]:
        repo = pull["baseRepository"]
        if repo and not repo["isPrivate"] and not (profile(repo["name"]) and profile(repo["owner"]["login"])):
            yield pull["mergedAt"], "confident", "%s shipped an update!" % nickname
    for repo in found["newest"]["nodes"]:
        if not profile(repo["name"]):
            yield repo["createdAt"], "excited", "%s started a new project!" % nickname
    if stars.get("latest"):
        yield stars["latest"], "joyful", "thanks for the star, %s!" % stars["name"] if stars.get("name") else "thanks for the star!"


def facts(found, nickname):
    """Numbers worth sharing, if they are good ones."""
    commits = found["contributionsCollection"]["totalCommitContributions"]
    stars = sum(repo["stargazerCount"] for repo in found["starred"]["nodes"])
    if commits >= GOOD_WEEK:
        yield "%d commits this week." % commits
    if stars >= GOOD_STARS:
        yield "%s stars on %s's projects." % (format(stars, ","), nickname)


def react(found, user, nickname, stars, holidays, now):
    """The move, and what to say with it: a holiday first, then the latest news, then an ordinary day."""
    today = greeting(holidays, now.date())
    if today:
        return "joyful", [today]
    latest = max(news(found, user, nickname, stars), default=None)
    fresh = latest and latest[0] > stamp(now - NEWS)
    move, words = latest[1:] if fresh else ("chill", "hi, i'm Iris.")
    return move, [words, *facts(found, nickname)]
