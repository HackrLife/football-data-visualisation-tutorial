# How to tell if a football stat means anything or is just luck

Chapter 9 of 33 in the free [football data course](../../README.md). You can also [read it on barcafutbol.com](https://www.barcafutbol.com/analytics-course-9-insight/).

[![Open the lesson in Colab](https://img.shields.io/badge/Open%20in%20Colab-Lesson-F47230?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/09-insight/lesson.ipynb)
[![Open the test in Colab](https://img.shields.io/badge/Open%20in%20Colab-Test-257DE0?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/09-insight/test.ipynb)
[![Open the answers in Colab](https://img.shields.io/badge/Open%20in%20Colab-Answers-00B894?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/09-insight/answers.ipynb)

Thirteen goals at Euro 2024 were scored in added time at the end of the second half. For the minutes played, goals came more than twice as fast as in the rest of the half.

It is tempting to stop there. Tired legs, lost heads, a nice orange chart. But the number doesn't say any of that. It says 13.

This page is about the gap between a number and what you say about it. Mistakes here are easy to make, even when the code is perfect. We'll do three things:

1. [Watch luck at work](#part-1-has-the-striker-lost-her-touch), with a thousand strikers who are all equally good
2. [Test those late goals](#part-2-were-teams-falling-apart-at-the-end), and see what is left of the story
3. [Find out who has the ball when they're losing](#part-3-does-losing-give-you-the-ball), and draw this chart

![Share of the passes when level against when behind, for 64 cases at the 2022 World Cup. 59 are above the line, meaning more of the ball when behind](../../images/ch09-behind.png)

## Before you start

**How to follow along.** You need Google Colab, a free page that runs Python in your browser. [Open an empty notebook](https://colab.research.google.com/#create=true), copy the first grey box from this page into it, and press the play button beside it. Then add a new box for the next piece of code. Go from top to bottom, because later boxes use what the earlier ones made.

If you'd rather not copy anything, press **Open in Colab** above. That notebook is this same page, with the code already in place.

**What you should know already.** How to open a match and pick out rows, from [chapter 3](../03-getting-data/chapter.md), and what a function and a loop are, from [chapter 6](../06-setting-up/chapter.md). There's no new maths beyond multiplying.

## Get the tools ready

**What and why.** The same two course files as before, and one new library. `numpy` works with lots of numbers at once. We want it for its dice.

```python
import urllib.request
import numpy as np
import pandas as pd

COURSE = "https://raw.githubusercontent.com/HackrLife/football-data-visualisation-tutorial/main/"
for file in ["charts/course_style.py", "charts/course_data.py"]:
    urllib.request.urlretrieve(COURSE + file, file.split("/")[-1])
from course_style import (new_chart, add_credit, INK, GREY, LINE, BLUE, BLUE_SOFT,
                          ORANGE, ORANGE_SOFT, GREY_SOFT)
from course_data import get

print("Ready.")
```

What you should see:

```text
Ready.
```

- `import numpy as np` loads numpy and gives it the short name `np`, which is what nearly everybody calls it.
- `new_chart` and `add_credit` start and finish a chart. `get` opens a StatsBomb file as a table.

## Five questions to ask of any number

Before I write a title, I put the number through these. We'll use them all the way down the page.

1. **What do I see?** Only the count, in plain words.
2. **Compared with what?** A number on its own can't be high or low.
3. **Could it be luck?** The fewer things you counted, the more likely that is.
4. **What else could explain it?** Try to think of at least one reason that has nothing to do with yours.
5. **So what can I say?** One sentence that is still true after the first four.

## Part 1: has the striker lost her touch?

Amara, our made-up Rovers striker, has had ten shots since the winter break and hasn't scored. The fans are worried. Are they right to be?

### Step 1. Work out how often it happens anyway

**What and why.** Say each of those shots had a one in ten chance, which is about normal. We want to know what a perfectly ordinary striker would have done with them. The chance of missing one shot is 0.9. To miss two in a row you need 0.9 of 0.9, so you multiply. For ten in a row, you multiply ten of them together.

```python
0.9 ** 10
```

What you should see:

```text
0.3486784401000001
```

- `**` means "to the power of". It saves you typing `0.9 * 0.9 * 0.9` and so on.

About 0.35, or 35%. More than one ordinary striker in three would have nothing to show for ten shots like these.

### Step 2. Let the computer play it out

**What and why.** That sum was easy. Many aren't, so here's a way that always works: invent a lot of strikers, let each one shoot, and count what happens. This is called a **simulation**. Ours has 1,000 strikers, ten shots each, and a one in ten chance every time.

```python
dice = np.random.default_rng(9)
goals = dice.binomial(10, 0.1, size=1000)

print("The first twenty strikers scored:", goals[:20])
print("Strikers with no goals:", (goals == 0).sum(), "of", len(goals))
```

What you should see:

```text
The first twenty strikers scored: [2 0 1 2 1 2 2 2 0 1 1 0 0 2 3 2 0 1 0 2]
Strikers with no goals: 345 of 1000
```

**What each line does**

- `np.random.default_rng(9)` makes a set of dice. The 9 is called a seed. With the same seed the dice fall the same way every time, so you get my numbers.
- `dice.binomial(10, 0.1, size=1000)` is read as "ten shots, a 0.1 chance each, for 1,000 strikers". It hands back 1,000 goal totals.
- `goals[:20]` shows the first twenty.
- `goals == 0` asks each one "is this zero?" and `.sum()` counts the yeses.

345 of the thousand have no goals. That's the 35% we worked out by hand.

### Step 3. Draw what luck looks like

**What and why.** We count how many strikers finished on 0, on 1, on 2 and so on, and draw a bar for each. We'll want the same chart again in a minute, so we put it in a function.

```python
def luck_chart(goals, title, subtitle, marks):
    counts = pd.Series(goals).value_counts().sort_index()
    fig, ax = new_chart(title, subtitle, width=8.6, height=4.8)
    ax.set_position([0.095, 0.24, 0.865, 0.53])
    ax.bar(counts.index, counts, width=0.8, color=BLUE_SOFT, edgecolor=BLUE)
    ax.set_xticks(marks)
    ax.tick_params(length=0, pad=7)
    ax.set_xlabel("Goals")
    ax.set_ylabel("Strikers")
    add_credit(fig, practice=True)

luck_chart(goals, "Ten shots each, equal skill, very different totals",
           "1,000 simulated strikers, ten shots each, every shot a one in ten chance", range(0, goals.max() + 1))
```

![Bars counting 1,000 simulated strikers by goals after ten shots each. Most have none, one or two, and a few have four or more](../../images/ch09-step-ten.png)

**What each line does**

- `def luck_chart(...)` names the recipe. The words in the brackets are what we hand over each time we use it.
- `pd.Series(goals)` turns the numbers into a pandas column, so we can use `value_counts()` to count them and `sort_index()` to put them in order.
- `ax.bar(where, how tall)` draws a bar for each total.
- `ax.set_xticks(marks)` chooses which numbers appear along the bottom.
- `practice=True` writes "Made-up practice data" at the bottom, because these strikers don't exist.
- The last two lines use the recipe.

**How to read it.** Everyone in this chart is exactly as good as everyone else. If you ranked them, you'd be ranking luck.

### Step 4. Give them more shots

**What and why.** What happens with 100 shots each? For many strikers that's more than a season's worth.

```python
more_goals = dice.binomial(100, 0.1, size=1000)

print("With no goals:", (more_goals == 0).sum(), "of", len(more_goals))
print("Fewest and most:", more_goals.min(), "and", more_goals.max())
print("The middle nine in ten:", np.percentile(more_goals, 5), "to", np.percentile(more_goals, 95))

luck_chart(more_goals, "After 100 shots nobody is on zero, but luck still shows",
           "1,000 simulated strikers, 100 shots each, every shot a one in ten chance", range(0, 21, 5))
```

What you should see:

```text
With no goals: 0 of 1000
Fewest and most: 2 and 20
The middle nine in ten: 5.0 to 15.0
```

![Bars counting 1,000 simulated strikers by goals after 100 shots each. They pile up around ten goals, but still run from 2 to 20](../../images/ch09-step-hundred.png)

- `np.percentile(more_goals, 5)` finds the total that 5% of the strikers are at or below. With 95 as well, we have the two ends of the middle nine in ten.
- `range(0, 21, 5)` counts in fives, 0, 5, 10, 15, 20.

Nobody is stuck on zero any more, so a blank after 100 shots really would tell you something. Look how wide it still is, though. The middle nine in ten run from 5 goals to 15, and every one of them has the same skill.

### Step 5. Say something true about Amara

"She hasn't scored from her last ten shots" is a fact. "She has lost her touch" isn't something ten shots can show. Keep that chart in mind the next time somebody is "in form" after three matches.

### Now you try

1. Change `0.9 ** 10` to `0.8 ** 10`, for a striker who gets better chances. How often does she go ten shots without a goal?
2. Run `dice.binomial(30, 0.1, size=1000)` and draw it. How far apart are the lucky and unlucky ends now?

## Part 2: were teams falling apart at the end?

Back to those 13 late goals from [chapter 5](../05-cleaning/chapter.md). That's the first question answered: **what do I see?** Thirteen goals.

### Step 1. Count goals and minutes in one match

**What and why.** The next question is **compared with what?** The easy comparison is a trap. Added time is short, so of course it has fewer goals than the 45 minutes before it. We need goals *for the time available*, which means counting minutes too. Let's do one match first, the final between Spain and England.

```python
matches = get("matches/55/282.json")
final = matches[matches["competition_stage.name"] == "Final"].iloc[0]
events = get(f"events/{final['match_id']}.json")

half = events[events["period"] == 2]
end = half[half["type.name"] == "Half End"].iloc[-1]
added = end["minute"] + end["second"] / 60 - 90

print(final["home_team.home_team_name"], final["home_score"], "-", final["away_score"], final["away_team.away_team_name"])
print("Added time played in the second half:", round(added, 1), "minutes")
```

What you should see:

```text
Spain 2 - 1 England
Added time played in the second half: 4.0 minutes
```

**What each line does**

- `matches/55/282.json` is the match list for Euro 2024. We keep the row whose stage is "Final".
- `period == 2` keeps the second half. The clock starts at 45 and carries on past 90 until the referee blows.
- StatsBomb writes a "Half End" event when it's over. `.iloc[-1]` takes the last one.
- `end["second"] / 60` turns seconds into part of a minute. Take away 90 and what's left is the added time.

### Step 2. Do it for every match

**What and why.** Now the same thing for all 51 matches, keeping four totals as we go: goals and minutes before 90, and goals and minutes after. It's a function, so that we can point it at another tournament later. It takes about a minute.

```python
def second_half(tournament):
    count = {"goals_before_90": 0, "minutes_before_90": 0, "goals_after_90": 0, "minutes_after_90": 0}
    for number in get(f"matches/{tournament}.json")["match_id"]:
        events = get(f"events/{number}.json")
        half = events[events["period"] == 2]
        is_goal = (half["shot.outcome.name"] == "Goal") | (half["type.name"] == "Own Goal For")
        end = half[half["type.name"] == "Half End"].iloc[-1]

        count["goals_before_90"] += int((is_goal & (half["minute"] < 90)).sum())
        count["goals_after_90"] += int((is_goal & (half["minute"] >= 90)).sum())
        count["minutes_before_90"] += 45
        count["minutes_after_90"] += float(end["minute"] + end["second"] / 60 - 90)
    return count

euro = second_half("55/282")
euro
```

What you should see:

```text
{'goals_before_90': 51, 'minutes_before_90': 2295, 'goals_after_90': 13, 'minutes_after_90': 266.73333333333323}
```

**What each line does**

- `count` starts as four zeros with names.
- `is_goal` is True for a shot that went in or an own goal. The `|` means "or". An own goal isn't anybody's shot, so it needs its own test.
- `+=` means "add this to what's there already".
- `is_goal & (half["minute"] < 90)` is True when both things are true. We count those.
- `return count` hands the four totals back.

There are the 13 goals, in about 267 minutes of added time.

### Step 3. Make them comparable

**What and why.** 51 goals in 2,295 minutes against 13 in 267. You can't compare those by eye. Turn both into goals for every 90 minutes of football.

```python
def per_90(goals, minutes):
    return goals / minutes * 90

print("Before 90:", round(per_90(euro["goals_before_90"], euro["minutes_before_90"]), 2))
print("After 90: ", round(per_90(euro["goals_after_90"], euro["minutes_after_90"]), 2))
```

What you should see:

```text
Before 90: 2.0
After 90:  4.39
```

- Goals divided by minutes gives goals in one minute. Times 90 makes it a match's worth.

Goals came more than twice as fast. That looks like a story.

### Step 4. Could it be luck?

**What and why.** Use the dice again. Suppose nothing special happens in added time, and each minute has the same chance of a goal as any other second-half minute. Play the whole tournament's added time 100,000 times over. How often do we get 13 goals or more?

```python
minutes = round(euro["minutes_after_90"])
chance = euro["goals_before_90"] / euro["minutes_before_90"]

played_again = dice.binomial(minutes, chance, size=100_000)
print("We would expect about", round(played_again.mean(), 1), "goals")
print("13 or more turned up in", round((played_again >= 13).mean() * 100, 1), "% of the tries")
```

What you should see:

```text
We would expect about 5.9 goals
13 or more turned up in 0.8 % of the tries
```

- `chance` is the chance of a goal in one ordinary second-half minute.
- `dice.binomial(minutes, chance, ...)` is the same dice as the strikers. Each minute is a "shot".
- `100_000` is 100,000. Python lets you use `_` where you'd write a comma.
- `(played_again >= 13).mean()` is the share of tries that were True.

Less than one time in a hundred. So it's real? Slow down.

### Step 5. Look at football you haven't seen yet

**What and why.** We didn't pick Euro 2024's added time out of a hat. We looked at a chart, saw something odd, and then tested the odd thing. Look at enough charts and some of them will be odd by luck alone. The fair test is a tournament we haven't looked at. Because we wrote a function, that's one line. This is the 2022 World Cup.

```python
world_cup = second_half("43/106")

for name, count in {"Euro 2024": euro, "World Cup 2022": world_cup}.items():
    before = per_90(count["goals_before_90"], count["minutes_before_90"])
    after = per_90(count["goals_after_90"], count["minutes_after_90"])
    print(f"{name}: {before:.2f} before 90, {after:.2f} after")
```

What you should see:

```text
Euro 2024: 2.00 before 90, 4.39 after
World Cup 2022: 2.69 before 90, 2.85 after
```

- `.items()` goes through a dictionary and gives you the name and what's stored under it.
- `{before:.2f}` writes a number with two decimals.

At the World Cup there was hardly any difference. I ran the same function on seven more tournaments, and here are all nine:

![Goals per 90 before and after the clock reaches 90 at nine tournaments. After is far higher at the 2018 World Cup, the 2024 Copa América and Euro 2024, lower at Euro 2020 and the 2023 Women's World Cup, and close at the rest](../../images/ch09-added-time.png)

Euro 2024 isn't alone. The 2018 World Cup looks the same. Then Euro 2020 points the other way, and so does the 2023 Women's World Cup. Look at the right-hand column too: some of these diamonds are resting on five goals.

Leave Euro 2024 out, since that's where the idea came from, and put the other eight together. You get 2.65 goals per 90 before the clock reaches 90, and 3.05 after it. That is about 15% more. It might be real. It isn't a doubling.

### Step 6. Choose the sentence

| You could write | Is it true? |
|---|---|
| Teams fall apart in added time | We never measured anyone falling apart |
| Goals come twice as fast in added time | At Euro 2024, yes. It hides what happened everywhere else |
| Goals came twice as fast in added time at Euro 2024, but across eight other tournaments together the rise was about 15% | Yes |

The last one is longer and less exciting. It will also still be standing tomorrow.

### Now you try

1. Run `second_half("43/3")`, the 2018 World Cup, and turn it into goals per 90. Which way does it point?
2. If someone had shown you only 2018 and 2024, what would you have believed?

## Part 3: does losing give you the ball?

In [chapter 7](../07-questions/chapter.md), the team with more passes at the 2022 World Cup lost 25 times and won 24. One reading is that having the ball doesn't help. Another is that it runs backwards: teams get the ball *because* they are losing.

If that's right, a team should have more of the ball when it is behind than when the score is level. We can check that.

### Step 1. Choose a fair comparison

**What and why.** If we compared all losing teams with all level teams, we'd be mixing in who they are, because weak teams are behind more often. So we compare each team with *itself, in the same match*. Then it doesn't matter who is a good side and who isn't.

### Step 2. Know the score at every moment

**What and why.** The data doesn't tell you the score beside each pass. We have to work it out, and a running total does it. Try it on Argentina 1-2 Saudi Arabia.

```python
events = get("events/3857300.json")
is_goal = (events["shot.outcome.name"] == "Goal") | (events["type.name"] == "Own Goal For")
own = events["team.name"] == "Argentina"

events["scored"] = (is_goal & own).cumsum()
events["conceded"] = (is_goal & ~own).cumsum()
events.loc[is_goal, ["minute", "team.name", "scored", "conceded"]]
```

What you should see:

```text
      minute     team.name  scored  conceded
211        9     Argentina       1         0
1802      47  Saudi Arabia       1         1
1957      52  Saudi Arabia       1         2
```

**What each line does**

- `own` is True on every row that belongs to Argentina.
- `~` turns True into False and back again, so `~own` means "the other team".
- `cumsum()` keeps a running total as it goes down the table. A True adds 1.
- `events.loc[is_goal, [...]]` shows only the rows with a goal, and four columns.

Read it down. Argentina are 1-0 up, then level, then 2-1 behind. Every pass in the table now has the right score next to it.

### Step 3. Count the passes, level and behind

**What and why.** For each team we need four numbers: its own passes and everybody's passes, first while the score is level and then while it's behind.

```python
def shares(events):
    events = events[events["period"] < 5]
    is_pass = events["type.name"] == "Pass"
    is_goal = (events["shot.outcome.name"] == "Goal") | (events["type.name"] == "Own Goal For")

    rows = []
    for team in events["team.name"].unique():
        own = events["team.name"] == team
        scored = (is_goal & own).cumsum()
        conceded = (is_goal & ~own).cumsum()
        level, behind = scored == conceded, scored < conceded
        rows.append([team,
                     (is_pass & level & own).sum(), (is_pass & level).sum(),
                     (is_pass & behind & own).sum(), (is_pass & behind).sum()])
    return pd.DataFrame(rows, columns=["team", "own_level", "all_level", "own_behind", "all_behind"])

shares(events)
```

What you should see:

```text
           team  own_level  all_level  own_behind  all_behind
0     Argentina         74         98         288         381
1  Saudi Arabia         24         98         169         453
```

**What the new lines do**

- `period < 5` leaves out penalty shoot-outs, which StatsBomb calls period 5.
- `.unique()` gives the two team names, once each. The loop does the same work for both.
- `level, behind = ...` makes two True and False columns in one line.
- `is_pass & level & own` is True for this team's passes while the score is level.

Read Argentina's row. While the score was level there were 98 passes and Argentina tried 74 of them. While they were behind there were 381, and they tried 288. Saudi Arabia have a row too, because they were behind after Lionel Messi's early penalty.

### Step 4. All 64 matches

```python
tables = []
for number in get("matches/43/106.json")["match_id"]:
    tables.append(shares(get(f"events/{number}.json")))
both = pd.concat(tables, ignore_index=True)

both = both[(both["all_level"] >= 30) & (both["all_behind"] >= 30)].copy()
both["level"] = both["own_level"] / both["all_level"] * 100
both["behind"] = both["own_behind"] / both["all_behind"] * 100

print(len(both), "times a team was behind for long enough to count")
print((both["behind"] > both["level"]).sum(), "of those times it had a bigger share when behind")
both[["level", "behind"]].mean().round(1)
```

What you should see:

```text
64 times a team was behind for long enough to count
59 of those times it had a bigger share when behind
level     44.6
behind    56.9
```

**What each line does**

- The loop makes one small table for each match, and `pd.concat` stacks them.
- The next line keeps a row only if there were at least 30 passes, by both teams together, in each state. A share of six passes means nothing, and Part 1 is the reason. `.copy()` gives us a table of our own to add columns to.
- Own passes divided by all passes, times 100, is the share.

59 out of 64, and on average the share goes up from 45% to 57%.

(There were also 64 matches. That is a coincidence. Some matches appear twice here, because both teams were behind at some point, and some not at all.)

### Step 5. Draw all 64

**What and why.** An average hides things. One dot for each case lets people see them all. We put the share while level across and the share while behind up. A dotted line marks "no change", so everything above it had more of the ball when losing.

```python
fig, ax = new_chart("At the 2022 World Cup, teams saw more of\nthe ball when they were losing",
                    "Each dot is one team in one match, 64 in all.\n"
                    "Share of the passes, with at least 30 passes in each state",
                    width=7.6, height=8)
ax.set_position([0.11, 0.185, 0.83, 0.62])

more = both["behind"] > both["level"]
ax.scatter(both["level"], both["behind"], s=80, linewidth=1.3, zorder=3,
           color=more.map({True: BLUE_SOFT, False: ORANGE_SOFT}),
           edgecolor=more.map({True: BLUE, False: ORANGE}))
ax.plot([10, 90], [10, 90], color=GREY, linestyle=":", linewidth=1.2)
ax.text(12, 86, f"More of the ball when behind: {more.sum()}", weight="semibold")
ax.text(88, 13, f"Less of the ball when behind: {(~more).sum()}", weight="semibold", ha="right")

ax.set_xlim(10, 90)
ax.set_ylim(10, 90)
ax.set_aspect("equal")
ticks = [20, 40, 60, 80]
ax.set_xticks(ticks, [f"{tick}%" for tick in ticks])
ax.set_yticks(ticks, [f"{tick}%" for tick in ticks])
ax.tick_params(length=0)
ax.set_xlabel("Share of the passes while level")
ax.set_ylabel("Share of the passes while behind")
add_credit(fig)
```

![Share of the passes when level against when behind, for 64 cases at the 2022 World Cup. 59 are above the line and 5 are below](../../images/ch09-step-behind.png)

**What the new lines do**

- `\n` in the title starts a new line.
- `more` is True where the share went up. `.map({True: ..., False: ...})` swaps each True or False for a colour, so every dot gets the right one.
- `ax.plot([10, 90], [10, 90])` draws a straight line from corner to corner.
- `ax.set_aspect("equal")` makes 10% across as long as 10% up. Without it, the dotted line would lean and the picture would mislead.
- `set_xticks(ticks, labels)` puts our own words, with a % sign, at each mark.

**How to read it.** On the dotted line, being behind changed nothing. Above it, a team had more of the ball once it was losing. Nearly every dot is above it.

### Step 6. Go through the five questions

- **What do I see?** In 59 of 64 cases, a team had a bigger share of the passes when behind than when level.
- **Compared with what?** With themselves, in the same match.
- **Could it be luck?** If it were a coin toss you'd expect about 32. You could toss 64 coins every day of your life and never see 59 heads.
- **What else could explain it?** Two things could be going on at once. The team that is losing pushes, and the team that is winning is happy to let it. A pass count can't separate those two.
- **So what can I say?** Be careful with any chart that says "possession teams lose". Part of that may be losing teams having possession.

And we have to look at football we haven't seen. I ran the same check on eight other tournaments and it pointed the same way in all of them, though not always so strongly. A [study of 32 matches in South Africa's Premier Soccer League](https://pmc.ncbi.nlm.nih.gov/articles/PMC6458569/) fits with it as well: the teams that lost had 52% of the ball on average, and the winners 48%. In the test you'll check Women's Euro 2025 yourself.

### Step 7. Write it down

Here is how I'd put it under the chart.

> At the 2022 World Cup there were 64 cases of a team spending time both level and behind. In 59 of them it had a bigger share of the passes when it was behind. The average went from 45% to 57%. We can't tell from passes alone whether they took the ball or were given it.

What was seen, how big it was, and what we don't know. Four sentences, and no word like "proves".

### Now you try

1. Turn it round. Add an `ahead` state to the function and check that teams have less of the ball when they lead.
2. Change the 30 to 100. Do you still believe the result?

## Pick your words

The same result can be written in ways that claim very different things.

| You wrote | What it claims | Is that what you have? |
|---|---|---|
| At the 2022 World Cup, teams usually had more of the ball when behind | What was counted, and where | Yes |
| Teams tend to have more of the ball when behind | A pattern beyond this tournament | Fair, after checking nine of them |
| Going behind makes teams play better | A cause, and a judgement | No |
| Possession is worthless | Something nobody counted | No |

The first two lines are what I would call an insight. They're plain, they're true, and somebody could use them. The next time you see a losing side with 65% of the ball, you'll know not to be too impressed.

Say how big the thing is, say how much football it comes from, and mention the part you don't know. And leave out the ones that don't hold up. Nobody will miss them.

## If something looks wrong

| What you see | Why | The fix |
|---|---|---|
| Your dice give other numbers than mine | You ran a dice box twice, so the dice moved on | Run Part 1 again from Step 2, where the dice are made |
| `NameError: name 'dice' is not defined` | The box that makes the dice hasn't run | Run Part 1, Step 2 |
| The added time comes out below zero | You used the end of the first half | Keep only `period == 2` first |
| Every share is 100% | `own` is missing, so you divided all the passes by all the passes | Own passes on top, all passes underneath |
| `ZeroDivisionError` in `per_90` | You gave it 0 minutes | Check the minutes before you divide |
| The dotted line doesn't run from corner to corner | The two scales are different | `ax.set_aspect("equal")` and the same limits on both sides |

## Practise it

1. Take the sentence you were proudest of in the last chapters and put it through the five questions. Does it survive?
2. Pick a tournament you know, run `second_half` on it, and write one true sentence about its late goals.
3. Find a headline with a football number in it. Write down what was counted, what it was compared with, and what the headline added.

## The notebooks

1. **[Lesson](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/09-insight/lesson.ipynb).** Simulated strikers, the late goals of Euro 2024, and who has the ball when they're losing.
2. **[Test](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/09-insight/test.ipynb).** Eight exercises. The last four check the World Cup result on Women's Euro 2025.
3. **[Answers](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/09-insight/answers.ipynb).** Every exercise explained.

Before this: [chapter 8](../08-choosing-charts/chapter.md). Next: [chapter 10](../10-design-basics/chapter.md).

---

Data: [StatsBomb open data](https://github.com/statsbomb/open-data).

<img src="../../assets/statsbomb-logo.png" alt="Hudl StatsBomb" width="180">
