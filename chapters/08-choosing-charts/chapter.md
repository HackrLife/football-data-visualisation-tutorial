# How to choose the right chart for football data

Chapter 8 of 33 in the free [football data course](../../README.md). You can also [read it on barcafutbol.com](https://www.barcafutbol.com/analytics-course-8-choosing-charts/).

[![Open the lesson in Colab](https://img.shields.io/badge/Open%20in%20Colab-Lesson-F47230?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/08-choosing-charts/lesson.ipynb)
[![Open the test in Colab](https://img.shields.io/badge/Open%20in%20Colab-Test-257DE0?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/08-choosing-charts/test.ipynb)
[![Open the answers in Colab](https://img.shields.io/badge/Open%20in%20Colab-Answers-00B894?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/08-choosing-charts/answers.ipynb)

Bayer Leverkusen went through the 2023/24 Bundesliga without losing. Which chart would you draw?

You can't say yet, because nobody has asked you anything. Are we wondering who scored the goals, whether it was luck, or what a normal shot of theirs looked like? Each of those has a natural chart, and it's a different one each time.

![Four small charts of Leverkusen's season: bars of the top scorers, a scatter of shots and goals, two running total lines and a histogram of shot quality](../../images/ch08-four-questions.png)

Many people start from the other end. They see a good-looking chart, want to make one, and go hunting for numbers to put in it. This page is the other way round:

1. [Eight numbers, three charts](#part-1-eight-numbers-three-questions), to see how the question picks the picture
2. [One real season, four questions](#part-2-one-season-four-questions), and you'll draw all four of the charts above
3. [Two bad charts](#part-3-repair-two-bad-charts), and how to repair them

## Before you start

**How to follow along.** You need Google Colab, a free page that runs Python in your browser. [Open an empty notebook](https://colab.research.google.com/#create=true), copy the first grey box from this page into it, and press the play button beside it. Then add a new box for the next piece of code. Go from top to bottom, because later boxes use what the earlier ones made.

If you'd rather not copy anything, press **Open in Colab** above. That notebook is this same page, with the code already in place.

**What you should know already.** How to turn a vague question into a clear one, from [chapter 7](../07-questions/chapter.md), and what a loop does, from [chapter 6](../06-setting-up/chapter.md).

## Get the tools ready

**What and why.** Two small files from the course: one opens match data and the other gives our charts the same look every time.

```python
import urllib.request
import pandas as pd

COURSE = "https://raw.githubusercontent.com/HackrLife/football-data-visualisation-tutorial/main/"
for file in ["charts/course_style.py", "charts/course_data.py"]:
    urllib.request.urlretrieve(COURSE + file, file.split("/")[-1])
from course_style import (new_chart, add_credit, INK, GREY, LINE, BLUE, BLUE_SOFT,
                          ORANGE, ORANGE_SOFT, GREEN, GREEN_SOFT, GREY_SOFT)
from course_data import get

print("Ready.")
```

What you should see:

```text
Ready.
```

- `new_chart` starts a chart with its title and subtitle. `add_credit` adds the line at the bottom.
- The words in capitals are colours. The ones ending in `_SOFT` are pale, for filling shapes.
- `get` opens a StatsBomb file as a table.

## What are you comparing?

Every football chart compares something. Once you can name the kind of comparison, there are only a few sensible pictures left. Come back to this table whenever you're stuck:

| You want to see | An example | One row is | Start with |
|---|---|---|---|
| **A ranking** | Who made the most tackles? | a player | Sorted bars |
| **A relationship** | Do players who shoot more score more? | a player | Scatter |
| **Change over time** | Has the team's xG been rising? | a match | Line |
| **A spread** | How good was a typical shot? | a shot | Histogram |
| **A share** | How were the goals split up? | a group | Bars showing percentages |
| **A place** | Where did the shots come from? | a shot | A pitch |

Read the third column again. It's the one people skip. Get "one row is" right and the drawing is usually a single line of code. Get it wrong and nothing you do to the chart will help.

## Part 1: eight numbers, three questions

Riverside Rovers have played eight matches. The club and the numbers are made up.

### Step 1. Make the table

```python
rovers = pd.DataFrame({
    "match": [1, 2, 3, 4, 5, 6, 7, 8],
    "shots": [6, 9, 8, 12, 7, 13, 14, 17],
    "goals": [0, 1, 1, 2, 1, 2, 3, 3],
})
rovers
```

What you should see:

```text
   match  shots  goals
0      1      6      0
1      2      9      1
2      3      8      1
3      4     12      2
4      5      7      1
5      6     13      2
6      7     14      3
7      8     17      3
```

One row is one match. Keep an eye on the goals column, because we're about to draw it three times.

### Step 2. Are they scoring more as the season goes on?

**What and why.** That's about **change over time**. Keep the matches in order and join them with a line, so the eye can follow it from left to right.

```python
fig, ax = new_chart("Rovers are scoring more often than they were", "Goals in each of the first eight matches",
                    width=8, height=4.6)
ax.set_position([0.085, 0.245, 0.88, 0.53])
ax.plot(rovers["match"], rovers["goals"], color=BLUE, linewidth=2.2, marker="o", markersize=8,
        markerfacecolor=BLUE_SOFT)
ax.set_yticks([0, 1, 2, 3])
ax.set_ylim(-0.2, 3.3)
ax.set_xlabel("Match")
ax.set_ylabel("Goals")
add_credit(fig, practice=True)
```

![A line of goals in each of eight made-up matches, climbing from 0 to 3](../../images/ch08-step-line.png)

**What each line does**

- `new_chart(title, subtitle, width, height)` gives you `fig`, the paper, and `ax`, the area you draw in. Sizes are in inches.
- `ax.set_position([left, bottom, width, height])` says where on the paper the drawing goes. The numbers are shares of the paper, from 0 to 1. This one leaves room for the words on the left.
- `ax.plot(across, up)` draws the line. `marker="o"` puts a dot on each match, so you can see where the real numbers are.
- `set_yticks` chooses which numbers appear on the side. You can't score half a goal, so we only want whole ones.
- `set_ylim` says where the axis starts and ends. A bit below 0 and a bit above 3 stops the dots being cut.
- `practice=True` writes "Made-up practice data" at the bottom.

### Step 3. How many do they usually get?

**What and why.** Now the order doesn't matter. We want to know how often each total came up. That's a **spread**, so we count.

```python
how_often = rovers["goals"].value_counts().sort_index()

fig, ax = new_chart("One goal has been their most common total", "Number of matches by goals scored, eight matches",
                    width=8, height=4.6)
ax.set_position([0.085, 0.245, 0.88, 0.53])
ax.bar(how_often.index, how_often, width=0.7, color=BLUE_SOFT, edgecolor=BLUE)
ax.set_xticks([0, 1, 2, 3])
ax.set_yticks([0, 1, 2, 3])
ax.set_ylabel("Matches")
ax.set_xlabel("Goals in the match")
add_credit(fig, practice=True)
```

![Four bars counting made-up matches by goals scored. One goal happened three times, two and three goals twice each, and no goals once](../../images/ch08-step-count.png)

**What the new lines do**

- `value_counts()` counts how many times each number appears. `sort_index()` puts them in order, 0, 1, 2, 3.
- `ax.bar(where, how tall)` draws standing bars. `how_often.index` is the goal totals and `how_often` is how many matches had them.

### Step 4. Do they score more when they shoot more?

**What and why.** Two numbers for each match, so each match becomes a dot. That's a **relationship**.

```python
fig, ax = new_chart("More shots have gone with more goals", "Each dot is one match, eight matches", width=8, height=4.6)
ax.set_position([0.085, 0.245, 0.88, 0.53])
ax.scatter(rovers["shots"], rovers["goals"], s=110, color=BLUE_SOFT, edgecolor=BLUE, linewidth=1.4)
ax.set_yticks([0, 1, 2, 3])
ax.set_ylim(-0.3, 3.4)
ax.set_xlabel("Shots in the match")
ax.set_ylabel("Goals")
add_credit(fig, practice=True)
```

![Eight dots, one for each made-up match, with shots across and goals up. They climb from bottom left to top right](../../images/ch08-step-scatter.png)

- `ax.scatter(across, up)` draws dots. `s` is their size.

The goals column never changed. The question did, and it picked the chart.

### Now you try

1. Draw shots match by match as a line. Is the rise as clear as it was for goals?
2. Swap `ax.plot` for `ax.bar` in the first chart, and take out everything with `marker` in it. Which one makes the change easier to see?

## Part 2: one season, four questions

Leverkusen won the league in 2023/24 with 28 wins, 6 draws and no defeats. StatsBomb's open data has all 34 matches.

### Step 1. Collect two tables

**What and why.** Our four questions need different rows. Some are about shots and one is about matches. So we go through every match once and keep two things: a table with one row for each Leverkusen **shot**, and a table with one row for each **match**. It takes about a minute.

```python
TEAM = "Bayer Leverkusen"
matches = get("matches/9/281.json").sort_values("match_date")

shot_tables, rows = [], []
for _, match in matches.iterrows():
    events = get(f"events/{match['match_id']}.json")
    shots = events[events["type.name"] == "Shot"]
    ours = shots[shots["team.name"] == TEAM]
    theirs = shots[shots["team.name"] != TEAM]
    shot_tables.append(ours[["player.name", "shot.statsbomb_xg", "shot.outcome.name"]])
    rows.append([len(ours), (ours["shot.outcome.name"] == "Goal").sum(),
                 ours["shot.statsbomb_xg"].sum(), theirs["shot.statsbomb_xg"].sum()])

shots = pd.concat(shot_tables, ignore_index=True)
shots.columns = ["player", "xg", "outcome"]
shots["goal"] = shots["outcome"] == "Goal"

season = pd.DataFrame(rows, columns=["shots", "goals", "xg", "xg_against"])
season.index = range(1, len(season) + 1)

print(len(season), "matches,", len(shots), "shots,", shots["goal"].sum(), "goals")
shots.head()
```

What you should see:

```text
34 matches, 623 shots, 86 goals
                      player        xg  outcome   goal
0               Granit Xhaka  0.020734    Saved  False
1              Jonas Hofmann  0.038700    Off T  False
2           Jeremie Frimpong  0.491543     Goal   True
3  Alejandro Grimaldo García  0.127063  Blocked  False
4               Jonathan Tah  0.157727     Goal   True
```

**What each line does**

- `matches/9/281.json` is the match list. The 9 is the Bundesliga and the 281 is 2023/24. We sort it by date, so match 1 comes first.
- Inside the loop, `ours` is Leverkusen's shots and `theirs` is everybody else's. `!=` means "is not".
- `shot_tables.append(...)` keeps three columns of our shots. `rows.append(...)` keeps four numbers about the match.
- `pd.concat` stacks the 34 small tables into one long one. `shots.columns = [...]` gives the columns shorter names.
- `season.index = range(1, ...)` numbers the matches from 1. Python would have started at 0.

The league table gives them 89 goals and we have 86. The other three were own goals by the opposition, and an own goal is nobody's shot. The 86 include penalties.

The `xg` column is expected goals: how likely each shot was to go in, from 0 to 1. [Chapter 7](../07-questions/chapter.md) introduced it.

### Step 2. Who scored the goals? Make the table first

**What and why.** This is a **ranking** of players, so one row has to be one player. Our table has one row for each shot. We need to squash it.

```python
players = shots.groupby("player").agg(shots=("xg", "size"), goals=("goal", "sum"))
players = players.sort_values("goals", ascending=False)
players.head(7)
```

What you should see:

```text
                           shots  goals
player                                 
Victor Okoh Boniface          81     14
Florian Wirtz                 71     11
Alejandro Grimaldo García     71     10
Jeremie Frimpong              56      9
Patrik Schick                 40      7
Nathan Tella                  21      5
Robert Andrich                23      4
```

- `groupby("player")` makes a pile of shots for each player.
- `.agg` does several sums on each pile at once. Read `goals=("goal", "sum")` as "make a column called goals by adding up the goal column". A True counts as 1. And `size` counts the rows.
- `ascending=False` puts the biggest first.

Now look at where a top five would stop. Fifth place has 7 goals and sixth has 5, so the cut is clean. Always check that. If fifth and sixth had been level, a top five would have cut someone out for no reason.

### Step 3. Draw the ranking

**What and why.** Bars, longest at the top. We lay them down so the names are easy to read. StatsBomb uses full names, so first we make a list of the ones people know.

```python
short = {"Victor Okoh Boniface": "Boniface", "Florian Wirtz": "Wirtz", "Alejandro Grimaldo García": "Grimaldo",
         "Jeremie Frimpong": "Frimpong", "Patrik Schick": "Schick", "Jonas Hofmann": "Hofmann",
         "Granit Xhaka": "Xhaka"}
top = players.head(5)

fig, ax = new_chart("Boniface scored most, but the goals were shared around",
                    "Leverkusen's five top scorers, Bundesliga 2023/24. Penalties included", width=9, height=4.8)
ax.set_position([0.13, 0.2, 0.83, 0.58])
names = [short[name] for name in top.index]
ax.barh(names, top["goals"], height=0.62, color=BLUE_SOFT, edgecolor=BLUE)
for row, goals in enumerate(top["goals"]):
    ax.text(goals + 0.2, row, goals, va="center", weight="semibold")
ax.invert_yaxis()
ax.set_xticks([])
ax.spines["bottom"].set_visible(False)
ax.tick_params(length=0)
add_credit(fig)
```

![Sorted bars of Leverkusen's five top scorers: Boniface 14, Wirtz 11, Grimaldo 10, Frimpong 9 and Schick 7](../../images/ch08-step-ranking.png)

**What the new lines do**

- `short` is a dictionary: look up the long name, get the short one.
- `ax.set_position` has a bigger first number than before, because the names need more room.
- `[short[name] for name in top.index]` goes through the five names and looks each one up. It's a loop on one line.
- `ax.barh` draws bars lying down.
- `enumerate` gives you a counter with each value, so we know which bar we're on. We write the number just past the end of it.
- `ax.invert_yaxis()` puts the first bar at the top.
- The numbers are on the bars now, so the axis at the bottom can go.

### Step 4. Did the players who shot more score more?

**What and why.** A **relationship**. One row is still one player, so we use the same table and two of its columns.

```python
fig, ax = new_chart("Players who shot more usually scored more",
                    "Each dot is a Leverkusen player with at least one shot, Bundesliga 2023/24", width=9, height=5.6)
ax.set_position([0.085, 0.24, 0.87, 0.56])
ax.scatter(players["shots"], players["goals"], s=90, color=BLUE_SOFT, edgecolor=BLUE, linewidth=1.3, zorder=3)

beside = {"Boniface": (-1.6, "right"), "Hofmann": (1.6, "left"), "Wirtz": (1.6, "left"), "Grimaldo": (1.6, "left"),
          "Frimpong": (-1.6, "right"), "Schick": (-1.6, "right"), "Xhaka": (1.6, "left")}
for name, label in short.items():
    shift, side = beside[label]
    ax.text(players.loc[name, "shots"] + shift, players.loc[name, "goals"], label, va="center", ha=side)
ax.grid(color=LINE, linewidth=0.7)
ax.tick_params(length=0)
ax.set_xlabel("Shots")
ax.set_ylabel("Goals")
add_credit(fig)
```

![Dots for each Leverkusen player, with shots across and goals up. They mostly climb together. Hofmann sits low, with 62 shots and 4 goals](../../images/ch08-step-relationship.png)

**What the new lines do**

- `zorder=3` draws the dots on top of the grid.
- `beside` says how far to move each name from its dot, and to which side. Names that sit on top of each other are the usual trouble with a scatter, and I fixed these by looking.
- `players.loc[name, "shots"]` finds one number in the table: this player's row, that column.
- `ax.grid` draws the pale lines. They help you read a dot in the middle.

The dots climb from bottom left to top right, so yes, on the whole. Then look for the one that doesn't fit. Jonas Hofmann took 62 shots and scored 4. A ranking of goals would never have shown you that.

### Step 5. Did they score more than their chances were worth?

**What and why.** We want to watch two totals grow, so this is **change over time** and one row is one match. First we need the running totals.

```python
season["goals_so_far"] = season["goals"].cumsum()
season["xg_so_far"] = season["xg"].cumsum()
season[["goals", "xg", "goals_so_far", "xg_so_far"]].round(1).iloc[[0, 1, 16, 33]]
```

What you should see:

```text
    goals   xg  goals_so_far  xg_so_far
1       3  1.5             3        1.5
2       3  2.7             6        4.2
17      1  1.6            44       36.3
34      2  2.2            86       72.7
```

- `cumsum()` keeps a running total. Three goals and then two gives 3, then 5.
- `.iloc[[0, 1, 16, 33]]` shows four rows: the first two matches, halfway, and the last one. Python counts from 0, so match 34 is row 33.

```python
fig, ax = new_chart("Leverkusen finished 13 goals ahead of their expected goals",
                    "Running total in the Bundesliga, 2023/24. Own goals by the opposition left out", width=9, height=5.6)
ax.set_position([0.075, 0.22, 0.745, 0.58])
ax.plot(season.index, season["goals_so_far"], color=BLUE, linewidth=2.4)
ax.plot(season.index, season["xg_so_far"], color=ORANGE, linewidth=2.4, linestyle="--")
ax.text(34.6, season["goals_so_far"].iloc[-1], "86 goals", va="center", weight="semibold")
ax.text(34.6, season["xg_so_far"].iloc[-1], "72.7 expected", va="center", weight="semibold")
ax.set_xlim(1, 34)
ax.set_ylim(0, 92)
ax.set_xticks([1, 10, 20, 30, 34])
ax.grid(axis="y", color=LINE, linewidth=0.7)
ax.tick_params(length=0, pad=7)
ax.set_xlabel("Matches played")
add_credit(fig)
```

![Two climbing lines across 34 matches. Goals end at 86 and expected goals at 72.7, with the space between them opening up over the season](../../images/ch08-step-lines.png)

**What the new lines do**

- One `ax.plot` for each line. The orange one is dashed as well, so you can tell them apart without the colour.
- `.iloc[-1]` is the last value. We write each line's name where it ends, so nobody has to look up a legend.
- `ax.grid(axis="y")` draws only the lines that go across.

Both lines are counted in goals, so they share one scale. The space between them is the answer.

### Step 6. What was a typical shot like?

**What and why.** We have 623 shots, each with an xG. The average is 0.12, but an average hides the shape. This is a **spread**, and one row is one shot. A **histogram** sorts the numbers into equal steps and counts how many land in each one.

```python
steps = [step / 20 for step in range(21)]        # 0, 0.05, 0.10 ... up to 1

small = (shots["xg"] < 0.10).mean() * 100
print(f"The average is {shots['xg'].mean():.2f}")
print(f"{small:.0f}% of the shots were worth less than 0.10")

fig, ax = new_chart("Two in three shots had less than a one in ten chance",
                    "Leverkusen's 623 shots by expected goals (xG), in steps of 0.05, Bundesliga 2023/24", width=9, height=5.4)
ax.set_position([0.085, 0.23, 0.87, 0.57])
counts, edges, bars = ax.hist(shots["xg"], bins=steps, color=GREY_SOFT, edgecolor=GREY)
for bar in bars[:2]:
    bar.set(facecolor=BLUE_SOFT, edgecolor=BLUE)
ax.text(0.108, 215, "Less than 0.10", weight="semibold", va="center")
ax.set_xlim(0, 1)
ax.set_xticks([0, 0.2, 0.4, 0.6, 0.8, 1])
ax.grid(axis="y", color=LINE, linewidth=0.7)
ax.set_axisbelow(True)
ax.tick_params(length=0, pad=7)
ax.set_xlabel("Expected goals (xG) of the shot")
ax.set_ylabel("Shots")
add_credit(fig)
```

What you should see:

```text
The average is 0.12
68% of the shots were worth less than 0.10
```

![A histogram of 623 shots. The two tallest bars are the shots worth less than 0.10, and the bars shrink quickly after that, with a small bump just past 0.75](../../images/ch08-step-histogram.png)

**What the new lines do**

- `range(21)` counts from 0 to 20. Dividing each by 20 gives the edges of our steps.
- `.mean()` on True and False gives the share that is True. Times 100 makes it a percentage.
- `ax.hist(numbers, bins=steps)` does the sorting and the counting for you. It hands back the bars, so we can recolour the first two.
- `ax.set_axisbelow(True)` keeps the grid behind the bars.

Most shots are long odds, even for champions. The little bump just past 0.75 is mostly penalties, which are all worth about the same.

### Step 7. Look back at the four

| The question | One row was | The chart |
|---|---|---|
| Who scored the goals? | a player | Sorted bars |
| Did the players who shot more score more? | a player | Scatter |
| Did they score more than their chances were worth? | a match | Two lines |
| What was a typical shot like? | a shot | Histogram |

Each chart hides what the others show. The bars tell you Boniface scored most, and say nothing about how many shots he needed. Each one is the best answer to its own question.

And the table changed shape before we drew anything. If a chart is fighting you, check the table first.

### Now you try

1. Ask how evenly matched their games were. Use `season` and draw one dot for each match, with `xg` across and `xg_against` up.
2. Which question does `season["goals"].value_counts().sort_index()` answer? Pick the chart for it and draw it.

## Part 3: repair two bad charts

### Step 1. Look at a bar with its bottom cut off

**What and why.** Here are Leverkusen's goals and expected goals again. This time somebody has started the axis at 70.

```python
names = ["Goals", "Expected goals"]
values = [shots["goal"].sum(), shots["xg"].sum()]

fig, ax = new_chart("The bad version", "Leverkusen, Bundesliga 2023/24. The axis starts at 70", width=8, height=4.8)
ax.set_position([0.085, 0.2, 0.88, 0.57])
ax.bar(names, values, width=0.55, color=[BLUE_SOFT, ORANGE_SOFT], edgecolor=[BLUE, ORANGE])
ax.set_ylim(70, 88)
ax.tick_params(length=0)
add_credit(fig)

print("How many times taller it looks:   ", round((values[0] - 70) / (values[1] - 70), 1))
print("How many times bigger it really is:", round(values[0] / values[1], 2))
```

What you should see:

```text
How many times taller it looks:    5.9
How many times bigger it really is: 1.18
```

![A bad chart. Two bars on an axis that starts at 70, so 86 goals look about six times as tall as 73 expected goals](../../images/ch08-step-cut.png)

- `ax.set_ylim(70, 88)` is the line that does the damage.
- The first `print` compares the bits you can see. The second compares the real numbers.

You read a bar by its length. Cut the bottom off and the lengths stop meaning anything.

### Step 2. Start at zero

```python
fig, ax = new_chart("Leverkusen scored about a fifth more than expected",
                    "Goals and expected goals (xG), Bundesliga 2023/24. Own goals left out", width=8, height=4.8)
ax.bar(names, values, width=0.55, color=[BLUE_SOFT, ORANGE_SOFT], edgecolor=[BLUE, ORANGE])
for place, value in enumerate(values):
    ax.text(place, value + 1.5, f"{value:.0f}", ha="center", weight="semibold")
ax.set_ylim(0, 95)
ax.set_yticks([])
ax.spines["left"].set_visible(False)
ax.tick_params(length=0)
add_credit(fig)
```

![The repaired chart. The same two bars from zero, 86 and 73, with the first about a fifth taller](../../images/ch08-step-zero.png)

- `ax.set_ylim(0, 95)` is the repair.
- `f"{value:.0f}"` writes the number with no decimals.

Bars start at zero. Lines and dots are read by their position, so they can start wherever suits the numbers.

### Step 3. Look at a pie with sixteen slices

**What and why.** "How were the 86 goals shared out?" sounds like a job for a pie.

```python
scorers = players[players["goals"] > 0]

fig, ax = new_chart("Another bad version", f"Leverkusen's {len(scorers)} scorers, Bundesliga 2023/24", width=8, height=5.6)
ax.pie(scorers["goals"], colors=[BLUE_SOFT, ORANGE_SOFT, GREEN_SOFT, GREY_SOFT], startangle=90, counterclock=False,
       wedgeprops={"edgecolor": "white", "linewidth": 1.5})
add_credit(fig)
```

![A bad chart. A pie with sixteen slices and no labels, several of them nearly the same size](../../images/ch08-step-pie.png)

- `scorers` keeps the players with at least one goal.
- `startangle=90` starts at the top, and `counterclock=False` goes round like a clock.

Who has more, the second slice or the third? You have to work at it, and sixteen slices need sixteen labels.

In 1984 William Cleveland and Robert McGill [tested how well people read different kinds of chart](https://doi.org/10.1080/01621459.1984.10478080). People judged positions along a shared scale more accurately than angles. That's why sorted bars turn up so often. With two or three slices, a pie does no harm.

### Step 4. Turn it into bars

**What and why.** The question is about **shares**, so the bars show percentages. Everyone who scored fewer than five goes into one bar, because ten tiny bars would only get in the way.

```python
total = scorers["goals"].sum()
main = scorers[scorers["goals"] >= 5]
share = (main["goals"] / total * 100).tolist()
names = [short.get(name, name.split()[-1]) for name in main.index]

others = scorers[scorers["goals"] < 5]
names.append(f"{len(others)} others")
share.append(others["goals"].sum() / total * 100)

fig, ax = new_chart("Five players scored nearly six in every ten goals",
                    "Share of the 86 goals they scored themselves, Bundesliga 2023/24", width=9, height=5.4)
ax.set_position([0.13, 0.19, 0.83, 0.61])
ax.barh(names, share, height=0.62, color=[BLUE_SOFT] * 5 + [GREY_SOFT] * 2, edgecolor=[BLUE] * 5 + [GREY] * 2)
for row, value in enumerate(share):
    ax.text(value + 0.5, row, f"{value:.0f}%", va="center", weight="semibold")
ax.invert_yaxis()
ax.set_xticks([])
ax.spines["bottom"].set_visible(False)
ax.tick_params(length=0)
add_credit(fig)

print(round(sum(share[:5]), 1), "% from the top five")
```

What you should see:

```text
59.3 % from the top five
```

![Bars showing each player's share of the goals: Boniface 16%, Wirtz 13%, Grimaldo 12%, Frimpong 10%, Schick 8%, one more player on 6% and the others together on 35%](../../images/ch08-step-share.png)

**What the new lines do**

- `main` is the players with five or more, and `others` is everybody else.
- `.tolist()` turns the column into a plain list, so we can add one more value at the end with `.append`.
- `short.get(name, name.split()[-1])` looks for a short name. If there isn't one, it takes the last word of the full name.
- `[BLUE_SOFT] * 5 + [GREY_SOFT] * 2` is a list of colours: five blue, then two grey. The blue bars are the ones the title talks about.
- `share[:5]` is the first five values.

### Now you try

1. Change `ax.set_ylim(70, 88)` in the bad chart to start at 50, then at 30. When does it stop misleading you?
2. Find a football chart you like online. Work backwards: what was the question, and what is one row of the table behind it?

## Three more ways to go wrong

**Joining things that have no order.** A line says "this came after that". It works for matches and months. Draw a line from Wirtz to Grimaldo to Frimpong and it shows a change that never happened.

**Two scales on one chart.** Goals on the left axis, passes on the right. By stretching either side you can make the lines cross wherever you want. Draw two charts, one above the other.

**Too many colours.** If all twenty teams have their own colour, nobody can find anything. Colour the one you're talking about and leave the rest grey.

And sometimes it isn't a chart at all. If the answer is one number, write the number. If people will want to look up exact values, give them a small table. A chart is for seeing a shape: a gap, a climb, a cluster, somebody standing on their own.

## If something looks wrong

| What you see | Why | The fix |
|---|---|---|
| The bars are in a strange order | The table wasn't sorted first | `sort_values("goals", ascending=False)` |
| The biggest bar is at the bottom | `barh` starts from the bottom | `ax.invert_yaxis()` |
| The line jumps back and forth | The matches aren't in date order | `sort_values("match_date")` when you open the list |
| `KeyError` with a player's name | They aren't in the `short` dictionary | Add them, or use `short.get(name, name)` |
| Everything in the histogram is in one bar | The steps don't fit the numbers | Look at `.min()` and `.max()`, then choose the steps |
| Two names sit on top of each other | The dots are close together | Move one with its numbers in `beside` |

## Practise it

1. Choose another team from the same season, with `matches/9/281.json`. Which clubs do you find there, and for how many matches? Read the two name columns before you plan anything.
2. Write down three questions about one match. Beside each, write "one row is a ..." and the kind of chart. Then make the one you like most.
3. Take a chart you made earlier in the course and draw it as a different kind. What did you lose?

## The notebooks

1. **[Lesson](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/08-choosing-charts/lesson.ipynb).** Three small charts, four from a real season, and two bad ones to repair.
2. **[Test](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/08-choosing-charts/test.ipynb).** Eight exercises on Arsenal's 2003/04 league season, another one without a defeat.
3. **[Answers](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/08-choosing-charts/answers.ipynb).** Every exercise explained.

Before this: [chapter 7](../07-questions/chapter.md). Next: [chapter 9](../09-insight/chapter.md).

---

Data: [StatsBomb open data](https://github.com/statsbomb/open-data).

<img src="../../assets/statsbomb-logo.png" alt="Hudl StatsBomb" width="180">
