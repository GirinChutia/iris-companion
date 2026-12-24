"""Where the headlines can be clicked: a page of their own, and a list in the README if it has a place for them."""
import html
import re
from urllib.parse import urlsplit

START, END = "<!-- iris:news -->", "<!-- /iris:news -->"


def links(paper):
    return "\n".join('<li><a href="%s">%s</a> <sub>%s</sub></li>' % (html.escape(link), html.escape(title), html.escape(urlsplit(link).netloc.removeprefix("www.")))
                     for title, link in paper)


def title(paper):
    return "Top %d news curated by Iris today" % len(paper)


def page(paper):
    return "# %s\n\n<ol>\n%s\n</ol>\n\nFrom the front page of [Hacker News](https://news.ycombinator.com).\n" % (title(paper), links(paper))


def place(readme, paper):
    """The README with the list between the two markers. Nothing outside them changes, and without them nothing does."""
    if readme.count(START) != 1 or readme.count(END) != 1 or readme.index(START) > readme.index(END):
        return readme
    listed = "%s\n<details>\n<summary><sub>%s</sub></summary>\n<ol>\n%s\n</ol>\n</details>\n%s" % (START, title(paper), links(paper), END) if paper else START + "\n" + END
    return re.sub(re.escape(START) + ".*?" + re.escape(END), lambda _: listed, readme, flags=re.S)
