# Iris Companion

Iris is a small guy who lives at the top of your GitHub profile. It cheers when you ship something, start a project or get a star. The rest of the day it reads the news, listens to music and looks after a small plant that grows when you commit. Sometimes a butterfly sits on your name.

<img alt="A light profile card with a name and role on the left. On the right, a small round robot winks with a thumbs up and says: 3 new updates shipped this week, total 8 this month" src="examples/confident/light.svg" width="830">

It has a dark side too:

<img alt="The same card in dark colors" src="examples/confident/dark.svg" width="830">

## Add Iris to your profile

You need the repository that has the same name as your username. [GitHub explains how to make one](https://docs.github.com/en/account-and-profile/setting-up-and-managing-your-github-profile/customizing-your-profile/managing-your-profile-readme).

**1.** Add this file to it as `.github/workflows/iris.yml`, with your own words:

```yaml
name: iris
on:
  schedule:
    - cron: "37 */6 * * *"
  workflow_dispatch:
permissions:
  contents: write
jobs:
  iris:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: GirinChutia/iris-companion@main
        with:
          name: Your Name
          role: What you do
          fields: A few, things, you love
```

**2.** Open the **Actions** tab, choose **iris**, and press **Run workflow**.

**3.** Put this at the top of your README:

```html
<img alt="Your Name. Iris, a small robot, keeps me company." src="iris/light.svg" width="830">
```

Iris redraws the card every six hours. You don't have to do anything else.

## What Iris does

Your own moments come first, and stay for about 12 hours. A holiday stays all day.

| When | Iris | and says |
| :-- | :-- | :-- |
| It's one of your holidays | dances and throws confetti | "happy new year!" |
| You merged a pull request | does a flip, and winks as check marks pop up | "3 new updates shipped this week, total 8 this month" |
| It fixed a bug | does the same, and a ladybug walks by | "a bug got fixed!" |
| You made a new repository | hops, then jumps and spins as plus signs pop up | "a new project just started!" |
| Someone starred your work | dances as little stars pop up | "thanks for the star, octocat!" |

The rest of the time, Iris has its own day:

| When | Iris |
| :-- | :-- |
| Morning, 5 to 12 | reads the news, if you turned it on |
| Afternoon, 12 to 6 | tells about you, and looks after its plant |
| Evening, 6 to 10 | listens to a song that fits your day |
| Night, 10 to 5 | listens to a quiet one, with its eyes closed |

Between the headlines, the songs and everything else, Iris keeps telling visitors about you: your commits and updates this week and this month, and your stars. An update is a pull request that you merged. It starts every card by saying hi, and claps when it gets to your stars. After your numbers it walks over to water its plant, unless its hands are busy with a newspaper or it's listening to music. In between it looks around, stretches, sways or hops, in a new order every day.

Set your [`timezone`](#make-it-yours), or Iris lives in UTC. You can change its colors, its songs and more, too.

It only mentions commits when there are 5 this week, and stars from 10 up. A month is the last 30 days. It never points out a quiet week, and it never looks sad.

Only public activity counts.

## The plant

The plant is an iris too. It starts small, with a tiny flower. Every day you commit waters it once, and it grows a little: taller, with bigger leaves and a bigger flower. After six waterings it is fully grown. It stays for four more, and then Iris gets a new little one. A quiet day only means the plant waits. It never wilts.

## Make it yours

Everything is set in one place: under `with:` in `.github/workflows/iris.yml`. Here is an example with almost everything. Copy the lines you want and leave out the rest, because nothing here is required.

```yaml
        with:
          name: Your Name
          role: What you do
          fields: A few, things, you love
          color: lavender
          flower: gold
          timezone: Asia/Kolkata
          news: on
          skip: layoffs, lawsuit
          songs: |
            quiet: Choo Lo by The Local Train
            night: O Sanam by Lucky Ali
            weekend: Viva La Vida by Coldplay
            bug: Fix You by Coldplay
            star: A Sky Full of Stars by Coldplay
          holidays: |
            01-01 happy new year!
            01-14 happy pongal!
            2027-10-29 happy diwali!
```

Save the file, then run **iris** again from the Actions tab to see the change. If a song, a holiday or a color isn't written right, the run stops and tells you what to fix.

| Option | What it's for | Without it |
| :-- | :-- | :-- |
| `name` | The big line | The name on your profile |
| `role`, `fields` | The two smaller lines | They stay empty |
| `color` | The color of Iris | `oat latte` |
| `flower` | The color of the flower | `pink` |
| `timezone` | Where you are, so that Iris reads in your morning and sleeps at your night | `UTC` |
| `news` | `on`, and Iris reads the news in the morning | `off` |
| `skip` | Words that keep a headline out, with commas between them | Nothing is kept out |
| `songs` | What Iris listens to | Its own songs |
| `holidays` | The days you celebrate | New Year's Eve and New Year's Day |
| `user` | Whose public activity Iris follows | The owner of the repository |
| `path` | The folder to save Iris in | `iris` |

### Light and dark

The card is light for everybody. Iris draws a dark one every time too. To switch to it for visitors who use GitHub in dark mode, use this in your README instead:

```html
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="iris/dark.svg">
  <img alt="Your Name. Iris, a small robot, keeps me company." src="iris/light.svg" width="830">
</picture>
```

To show the dark one to everybody, write `iris/dark.svg` in the line from step 3.

### Colors

`color` can be `oat latte`, `lavender`, `peach`, `sage`, `misty blue` or `dusty rose`:

| | Light | Dark |
| :-- | :-- | :-- |
| `oat latte` | <img alt="Iris in oat latte, light" src="examples/colors/oat-latte/light.svg" width="380"> | <img alt="Iris in oat latte, dark" src="examples/colors/oat-latte/dark.svg" width="380"> |
| `lavender` | <img alt="Iris in lavender, light" src="examples/colors/lavender/light.svg" width="380"> | <img alt="Iris in lavender, dark" src="examples/colors/lavender/dark.svg" width="380"> |
| `peach` | <img alt="Iris in peach, light" src="examples/colors/peach/light.svg" width="380"> | <img alt="Iris in peach, dark" src="examples/colors/peach/dark.svg" width="380"> |
| `sage` | <img alt="Iris in sage, light" src="examples/colors/sage/light.svg" width="380"> | <img alt="Iris in sage, dark" src="examples/colors/sage/dark.svg" width="380"> |
| `misty blue` | <img alt="Iris in misty blue, light" src="examples/colors/misty-blue/light.svg" width="380"> | <img alt="Iris in misty blue, dark" src="examples/colors/misty-blue/dark.svg" width="380"> |
| `dusty rose` | <img alt="Iris in dusty rose, light" src="examples/colors/dusty-rose/light.svg" width="380"> | <img alt="Iris in dusty rose, dark" src="examples/colors/dusty-rose/dark.svg" width="380"> |

`flower` can be:

- `pink`, `violet`, `blue`, `gold`, `coral` or `white`
- your own color, like `"#3572A5"`. Keep the quotes, or it won't be read.
- `language`, for the color of the programming language you use most

### Songs

Each line is a moment and a song, like `night: O Sanam by Lucky Ali`.

| Moment | When Iris plays it |
| :-- | :-- |
| `quiet` | On an ordinary evening |
| `weekend` | On a Saturday or Sunday evening |
| `bug` | On the evening after you fixed a bug |
| `star` | On the evening after someone starred your work |
| `night` | At night |

Iris plays up to three songs in turn: the ones for the moment first, and then your `quiet` ones. Without any that fit, it plays its own. A card can't play sound, so visitors only see the title.

### Holidays

One per line: the month, the day, and what Iris says. Add the year if the date moves, like `2027-10-29 happy diwali!`. Your list takes the place of the two Iris starts with, so add them again if you want to keep them.

### News

With `news: on`, Iris reads the ten most popular stories on [Hacker News](https://news.ycombinator.com) in the morning. Nobody checks the headlines before they are on your profile, so use `skip` for words you don't want there.

There are two ways to let people open the stories. Use one or both.

**Link the card.** A click opens a page with all ten, which Iris keeps for you:

```html
<a href="iris/news.md">
<img alt="Your Name. Iris, a small robot, keeps me company." src="iris/light.svg" width="830">
</a>
```

**Show a list.** Add these two lines to your README where you want it. Visitors see "What Iris is reading today", and can open it:

```html
<!-- iris:news -->
<!-- /iris:news -->
```

Iris only ever changes what is between them.

### Anything else

Fork this repository, change what you like, and use your own copy with `uses: your-username/iris-companion@main`.

| File | What's in it |
| :-- | :-- |
| `iris.py` | How Iris looks and moves, and its colors |
| `room.py` | The ledge, the plant and the light |
| `visitor.py` | The butterfly: its colors, its speed and where it goes |
| `world.py` | What Iris does and when, what it says, and its songs |
| `card.py` | Where everything goes on the card |

`python3 -m unittest` tells you if something broke.

## Try it on your computer

You only need Python 3.9 or newer.

```sh
python3 card.py --name "Your Name" --role "What you do" --move joyful --say "hello there!"
```

This saves `dark.svg` and `light.svg` in a folder called `iris`. The moves are `chill`, `news`, `music`, `night`, `confident`, `excited`, `joyful` and `party`. Put stars around a word to color it, like `"hello *there!*"`. Add `--waterings 3` to see the plant at another step.

## Good to know

- Iris is two SVG files in your own repository, animated with CSS. There is no server and no account.
- The butterfly takes a new way every day. It can sit on letters of the English alphabet. With another alphabet it flies by, and rests on the flower.
- If a visitor has animations turned off, Iris stands still.
- When someone stars your work, their username is on your profile for about 12 hours.
- GitHub may pause scheduled workflows after 60 days without activity in the repository. You can turn them back on in the Actions tab.

## Thanks

- [Bricolage Grotesque](https://github.com/ateliertriay/bricolage) and [Geist Mono](https://github.com/vercel/geist-font) are the fonts, under the SIL Open Font License in `OFL.txt`.

The code is under the MIT license.
