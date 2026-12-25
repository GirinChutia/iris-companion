<picture><source media="(prefers-color-scheme: dark)" srcset="examples/hero/dark.svg"><img alt="A card with the name Iris on the left. On the right, Iris, small and round, stands on a ledge beside a potted flower and asks: is this ledge taken?" src="examples/hero/light.svg" width="830"></picture>

# Iris Companion

**There's an empty ledge at the top of your GitHub profile. Iris would like to live there.**

Iris is a tiny housemate with big headphones, a potted flower and strong feelings about pull requests. Merge one and it does a flip. When someone stars your work, it dances and says thank you. Every day you commit, its flower grows a little.

Between celebrations it listens to music and reads the paper, and now and then a butterfly lands on your name. All it needs is one file in your profile repository and a line in your README.

**[Move Iris in](#move-iris-in)** · **[See what it does](#what-gets-iris-dancing)** · **[Decorate](#make-it-yours)**

## Move Iris in

The ledge is in your profile repository, the one with the same name as your username. If you don't have one yet, [GitHub shows you how to make it](https://docs.github.com/en/account-and-profile/setting-up-and-managing-your-github-profile/customizing-your-profile/managing-your-profile-readme).

**1. Sign the lease.** Save this in that repository as `.github/workflows/iris.yml`, with your own words at the end:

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
      - uses: GirinChutia/iris-companion@v1
        with:
          name: Your Name
          role: What you do all day
          fields: What you'd talk about all night
```

**2. Hand over the keys.** Open the **Actions** tab, choose **iris**, and click **Run workflow**. Iris draws itself into a folder called `iris`.

**3. Open the curtains.** Put this at the top of your profile's README:

```html
<img alt="Your Name. Iris, my tiny housemate, keeps me company." src="iris/light.svg" width="830">
```

Your name goes on the door:

<picture><source media="(prefers-color-scheme: dark)" srcset="examples/confident/dark.svg"><img alt="A profile card with a name and role on the left. On the right, Iris winks with a thumbs up and says: 3 updates shipped this week, 8 this month" src="examples/confident/light.svg" width="830"></picture>

Iris redraws the card every six hours, so it keeps up with you by itself.

## What gets Iris dancing

Your news comes first. Iris celebrates it for about 12 hours, and a holiday all day.

| When | Iris | and says |
| :-- | :-- | :-- |
| you merge a pull request | does a flip, then winks as check marks pop up | "3 updates shipped this week, 8 this month" |
| the pull request fixed a bug | does the same flip while a ladybug strolls past | "a bug got fixed! the ladybug can stay" |
| you make a new repository | hops, jumps and spins among plus signs | "a new project just started!" |
| someone stars your work | dances under little stars | "a new star! thank you, octocat" |
| it's one of your holidays | dances and throws confetti | "happy new year!" |

After that, life on the ledge goes round in about two and a half minutes. Iris says hi and tells visitors what's fresh from your GitHub, with a clap for your stars. It waters the plant and stays to watch it grow. Then come a song and, if you [turn on the news](#news), five headlines. In between it stretches, sways and looks around, in a new order every day.

### House rules

- Iris never mentions a quiet week, and it never looks sad.
- It brings up commits only when there are 5 or more this week, and stars from 10 up.
- It sees your public activity and nothing else.

## The plant only ever grows

<picture><source media="(prefers-color-scheme: dark)" srcset="examples/plant/1/dark.svg"><img alt="The plant after 1 watering" src="examples/plant/1/light.svg" width="124"></picture> <picture><source media="(prefers-color-scheme: dark)" srcset="examples/plant/2/dark.svg"><img alt="The plant after 2 waterings" src="examples/plant/2/light.svg" width="124"></picture> <picture><source media="(prefers-color-scheme: dark)" srcset="examples/plant/3/dark.svg"><img alt="The plant after 3 waterings" src="examples/plant/3/light.svg" width="124"></picture> <picture><source media="(prefers-color-scheme: dark)" srcset="examples/plant/4/dark.svg"><img alt="The plant after 4 waterings" src="examples/plant/4/light.svg" width="124"></picture> <picture><source media="(prefers-color-scheme: dark)" srcset="examples/plant/5/dark.svg"><img alt="The plant after 5 waterings" src="examples/plant/5/light.svg" width="124"></picture> <picture><source media="(prefers-color-scheme: dark)" srcset="examples/plant/6/dark.svg"><img alt="The plant after 6 waterings" src="examples/plant/6/light.svg" width="124"></picture>

The plant is an iris too. Each day you commit waters it once, and it gets a little taller, with bigger leaves and a bigger flower. It is fully grown after six waterings and stays for four more, and then Iris starts again with a new little one.

If you take a week off, the plant waits for you. It can't wilt.

## Make it yours

You decorate in one place: under `with:` in `.github/workflows/iris.yml`. This example has almost everything in it. Take the lines you like and leave the rest, because none of them are required.

```yaml
        with:
          name: Your Name
          role: What you do all day
          fields: What you'd talk about all night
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
| `color` | The [color of Iris](#colors) | `oat latte` |
| `flower` | The [color of the flower](#colors) | `pink` |
| `timezone` | Where you are, so holidays and quiet nights come at the right time | `UTC` |
| `news` | `on`, and Iris [reads the paper](#news) | `off` |
| `skip` | Words that keep a headline out, with commas between them | Nothing is kept out |
| `songs` | [What Iris listens to](#songs) | Its own songs |
| `holidays` | [The days you celebrate](#holidays) | New Year's Eve and New Year's Day |
| `user` | Whose public activity Iris follows | The owner of the repository |
| `path` | The folder to save Iris in | `iris` |

### Colors

| `oat latte` | `lavender` | `peach` | `sage` | `misty blue` | `dusty rose` |
| :-: | :-: | :-: | :-: | :-: | :-: |
| <a href="examples/colors/oat-latte/light.svg"><picture><source media="(prefers-color-scheme: dark)" srcset="examples/lineup/oat-latte/dark.svg"><img alt="Iris in oat latte" src="examples/lineup/oat-latte/light.svg" width="108"></picture></a> | <a href="examples/colors/lavender/light.svg"><picture><source media="(prefers-color-scheme: dark)" srcset="examples/lineup/lavender/dark.svg"><img alt="Iris in lavender" src="examples/lineup/lavender/light.svg" width="108"></picture></a> | <a href="examples/colors/peach/light.svg"><picture><source media="(prefers-color-scheme: dark)" srcset="examples/lineup/peach/dark.svg"><img alt="Iris in peach" src="examples/lineup/peach/light.svg" width="108"></picture></a> | <a href="examples/colors/sage/light.svg"><picture><source media="(prefers-color-scheme: dark)" srcset="examples/lineup/sage/dark.svg"><img alt="Iris in sage" src="examples/lineup/sage/light.svg" width="108"></picture></a> | <a href="examples/colors/misty-blue/light.svg"><picture><source media="(prefers-color-scheme: dark)" srcset="examples/lineup/misty-blue/dark.svg"><img alt="Iris in misty blue" src="examples/lineup/misty-blue/light.svg" width="108"></picture></a> | <a href="examples/colors/dusty-rose/light.svg"><picture><source media="(prefers-color-scheme: dark)" srcset="examples/lineup/dusty-rose/dark.svg"><img alt="Iris in dusty rose" src="examples/lineup/dusty-rose/light.svg" width="108"></picture></a> |

Click one to see the whole card.

The `flower` can be:

- `pink`, `violet`, `blue`, `gold`, `coral` or `white`
- your own color, like `"#3572A5"`. Keep the quotes, or it won't be read.
- `language`, for the color of the programming language you use most

### Light, dark and phones

Iris draws four cards every time: a light one and a dark one, each in a wide version and a taller one for phones. To give each visitor the one that fits, use this in step 3 instead:

```html
<picture>
  <source media="(min-width: 601px) and (prefers-color-scheme: dark)" srcset="iris/dark.svg">
  <source media="(prefers-color-scheme: dark)" srcset="iris/dark-phone.svg">
  <source media="(max-width: 600px)" srcset="iris/light-phone.svg">
  <img alt="Your Name. Iris, my tiny housemate, keeps me company." src="iris/light.svg" width="830">
</picture>
```

Keep the lines in this order, because the first one that fits is used. On a phone, your name is above Iris and the butterfly stays near the flower.

If you'd like it to be evening for everybody, use the line from step 3 with `iris/dark.svg`.

### Songs

<picture><source media="(prefers-color-scheme: dark)" srcset="examples/music/dark.svg"><img alt="Iris at night with big purple headphones on and its eyes closed, listening to O Sanam by Lucky Ali" src="examples/music/light.svg" width="830"></picture>

Iris moves in with 78 songs, Indian and English pop, and picks one that fits the day. To swap in your own list, write a moment and a song on each line, like `night: O Sanam by Lucky Ali`.

| Moment | When Iris plays it |
| :-- | :-- |
| `quiet` | On an ordinary day |
| `weekend` | On Saturday and Sunday |
| `bug` | For a day after you fixed a bug |
| `star` | For a day after someone starred your work |
| `night` | From 10 at night to 5 in the morning, with its eyes closed |

Every new card has another song, and a song comes back only after the others in its list have had their turn. A card can't play sound, so visitors see the title and have to hum it themselves.

### News

<picture><source media="(prefers-color-scheme: dark)" srcset="examples/news/dark.svg"><img alt="Iris holds an open newspaper and reads out: Butterfly sits on name, nobody dares to move" src="examples/news/light.svg" width="830"></picture>

The headlines in this picture are ours. With `news: on`, Iris reads the top five stories on [Hacker News](https://news.ycombinator.com), leaving out questions and stories with few points. Nobody checks them before they are on your profile, so use `skip` for words you don't want there.

To let visitors open the stories, link the card, add a list, or do both.

**Link the card.** A click opens a page with all five, which Iris keeps up to date:

```html
<a href="iris/news.md">
<img alt="Your Name. Iris, my tiny housemate, keeps me company." src="iris/light.svg" width="830">
</a>
```

**Add a list.** Put these two lines in your README where you want it. Visitors see "Top 5 news curated by Iris today", and can open it:

```html
<!-- iris:news -->
<!-- /iris:news -->
```

Iris only ever changes what is between them.

### Holidays

Write one per line: the month, the day, and what Iris says. Add the year if the date moves, like `2027-10-29 happy diwali!`. Your list takes the place of the two Iris starts with, so add them again if you want to keep them.

## Try Iris on your computer

You need Python 3.9 or newer, and nothing else.

```sh
python3 card.py --name "Your Name" --role "What you do" --move joyful --say "hello *there!*"
```

This saves the four cards in a folder called `iris`. Open one in your browser, then play:

| Add | and Iris |
| :-- | :-- |
| `--move party` | throws confetti. The other moves are `chill`, `confident`, `excited` and `joyful`. |
| `--say "one *more* thing"` | says it, with the words between stars in color |
| `--water` | waters the plant |
| `--waterings 3` | has a plant that is three waterings old |
| `--song "*Yellow* by Coldplay"` | puts on its headphones |
| `--headline "Something new"` | opens the newspaper |

## Knock down a wall

Fork this repository, change what you like, and use your own copy with `uses: your-username/iris-companion@main`.

| File | What's in it |
| :-- | :-- |
| `iris.py` | How Iris looks and moves, and its colors |
| `room.py` | The ledge, the plant and the light |
| `visitor.py` | The butterfly: its colors, its speed and where it goes |
| `world.py` | What Iris says, how long each part takes, and its songs |
| `card.py` | Where everything goes on the card |
| `examples/draw.py` | The pictures on this page |

`python3 -m unittest` tells you if something broke.

## The small print

- Iris is a handful of SVG files in your own repository, animated with CSS. It doesn't need a server or a sign-up.
- When someone stars your work, their username is on your profile for about 12 hours.
- The butterfly takes a new way every day. It can sit on letters of the English alphabet. If your name is in another alphabet, it flies by and rests on the flower.
- If a visitor has animations turned off, Iris stands still.
- GitHub might pause scheduled workflows after 60 days without activity in the repository. You can turn them back on in the Actions tab.

Iris was first inspired by [mochi-github](https://github.com/sohamd22/mochi-github) by [sohamd22](https://github.com/sohamd22).

The code is under the MIT license. The font is [Bricolage Grotesque](https://github.com/ateliertriay/bricolage), under the SIL Open Font License in `OFL.txt`.
