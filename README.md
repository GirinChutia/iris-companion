# Iris Companion

Iris is a small robot who lives at the top of your GitHub profile. It says hi to visitors, and cheers when you ship something, start a project or get a star.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="examples/confident/dark.svg">
  <img alt="A profile card with a name and role on the left. On the right, a small round robot winks with a thumbs up and says: Ada shipped an update!" src="examples/confident/light.svg" width="830">
</picture>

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
      - uses: GirinChutia/iris-companion@v1
        with:
          name: Your Name
          role: What you do
          fields: A few, things, you love
```

**2.** Open the **Actions** tab, choose **iris**, and press **Run workflow**.

**3.** Put this at the top of your README:

```html
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="iris/dark.svg">
  <img alt="Your Name. Iris, a small robot, keeps me company." src="iris/light.svg" width="830">
</picture>
```

Iris looks for news every six hours.

## What Iris does

| When | Iris | and says |
| :-- | :-- | :-- |
| It's one of your holidays | dances and throws confetti | "happy new year!" |
| You merged a pull request | does a flip, then winks | "Ada shipped an update!" |
| You made a new repository | jumps and spins | "Ada started a new project!" |
| Someone starred your work | dances and throws confetti | "thanks for the star, octocat!" |
| Any other day | sways and waves | "hi, i'm Iris." |

A holiday comes first, then your latest news from the past three days.

After that, Iris may mention your commits this week or your stars, but only when there are at least 5 commits or 10 stars. It never points out a quiet week, and it never looks sad.

Only public activity counts.

## Make it yours

All of these are optional, and go under `with:`.

| Option | What it's for |
| :-- | :-- |
| `name` | The big line. Without it, Iris uses the name on your profile |
| `role`, `fields` | The two smaller lines |
| `nickname` | What Iris calls you. Without it, your first name |
| `color` | `oat latte`, `lavender`, `peach`, `sage`, `misty blue` or `dusty rose` |
| `timezone` | Where you are, like `Asia/Kolkata`, so that holidays start on time |
| `holidays` | The days you celebrate |
| `path` | The folder to save Iris in. Without it, `iris` |

Holidays go one per line. Add the year if the date moves:

```yaml
          color: lavender
          timezone: Asia/Kolkata
          holidays: |
            01-01 happy new year!
            01-14 happy pongal!
            2027-10-29 happy diwali!
```

<p>
  <img alt="Iris in oat latte" src="examples/colors/oat-latte/dark.svg" width="49%">
  <img alt="Iris in lavender" src="examples/colors/lavender/dark.svg" width="49%">
  <img alt="Iris in peach" src="examples/colors/peach/dark.svg" width="49%">
  <img alt="Iris in sage" src="examples/colors/sage/dark.svg" width="49%">
  <img alt="Iris in misty blue" src="examples/colors/misty-blue/dark.svg" width="49%">
  <img alt="Iris in dusty rose" src="examples/colors/dusty-rose/dark.svg" width="49%">
</p>

## Try it on your computer

You only need Python 3.9 or newer.

```sh
python3 card.py --name "Your Name" --role "What you do" --move joyful --say "hello there!"
```

This saves `dark.svg` and `light.svg` in a folder called `iris`. The moves are `chill`, `confident`, `joyful` and `excited`.

## Good to know

- Iris is two SVG files in your own repository, animated with CSS. There is no server and no account.
- If a visitor has animations turned off, Iris stands still.
- When someone stars your work, their username is on your profile for three days.
- GitHub may pause scheduled workflows after 60 days without activity in the repository. You can turn them back on in the Actions tab.

## Thanks

- [Mochi](https://github.com/sohamd22/mochi-github) by Soham Daga gave me the idea of a companion on a profile.
- [Bricolage Grotesque](https://github.com/ateliertriay/bricolage) is the font, under the SIL Open Font License in `OFL.txt`.

The code is under the MIT license.
