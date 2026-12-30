# How to make a shot map and an xG timeline in Python

Chapter 11 of 33 in the free [football data course](../../README.md). You can also [read it on barcafutbol.com](https://www.barcafutbol.com/analytics-course-11-shots-and-chances/).

[![Open the lesson in Colab](https://img.shields.io/badge/Open%20in%20Colab-Lesson-F47230?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/11-shots-and-chances/lesson.ipynb)
[![Open the test in Colab](https://img.shields.io/badge/Open%20in%20Colab-Test-257DE0?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/11-shots-and-chances/test.ipynb)
[![Open the answers in Colab](https://img.shields.io/badge/Open%20in%20Colab-Answers-00B894?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/11-shots-and-chances/answers.ipynb)

Here is the 2022 World Cup final in one sentence: Argentina and France drew 3-3, and Argentina won on penalties. What the score doesn't tell you is that France went more than an hour without a single shot.

By the end of this page you'll have drawn three charts that do tell you. They are the ones you see most often after a big match:

1. A [shot map](#chart-1-the-shot-map): where the shots came from, and how good they were
2. A [shots conceded map](#chart-2-the-shots-conceded-map): where opponents get their shots against one team
3. An [xG timeline](#chart-3-the-xg-timeline): how the chances added up, minute by minute

Each chart is built in small steps. Every step has the same four parts: what we're doing and why, the code, what the new lines mean, and what you should see when you run it.

## Before you start

**How to follow along.** You need Google Colab, a free page that runs Python in your browser. [Open an empty notebook](https://colab.research.google.com/#create=true), copy the first grey box from this page into it, and press the play button beside it. The answer appears underneath. Then add a new box for the next piece of code. Go from top to bottom, because later boxes use what the earlier ones made.

If you'd rather not copy anything, press **Open in Colab** above. That notebook is this same page, with the code already in place.

**What you should know already.** Chapter 2 covers Colab, and [chapter 3](../03-getting-data/chapter.md) shows where the match files come from. If you've forgotten some of it, keep going. I explain each line again here.

### What is xG?

**Expected goals**, or xG, gives every shot a number from 0 to 1. It says how likely a shot like that is to go in. A shot worth 0.2 is one you'd expect to be scored twice in every ten tries. A penalty is worth 0.78 in this data.

The number comes from a model that has seen thousands of earlier shots and what became of them. It looks at things like the distance, the angle and the part of the body. [StatsBomb explain theirs here](https://www.hudl.com/blog/expected-goals-xg-explained), and it also uses where the goalkeeper and defenders were standing.

Can you trust it? Here are all 9,817 shots from the 2015/16 Premier League without penalties, sorted into groups by their xG.

![Bars showing how often shots in each xG group were scored, rising from 3% for the weakest chances to 67% for the best. A diamond on each bar marks the average xG, and it sits almost exactly on top](../../images/ch11-xg-check.png)

The bars show how often the shots really went in. The diamonds show what the model expected. Over a whole season they nearly touch. Over one match they may not, because one match is only a handful of shots.

### Which chart answers which question?

| Chart | The question it answers | Leave it out when |
|---|---|---|
| **Shot map** | Where did the shots come from, and how good were they? | There were only four or five shots. A sentence will do |
| **Shots conceded map** | Where do opponents get their shots against us? | You want to judge a goalkeeper. It shows the chances they faced, not how well the ball was struck |
| **xG timeline** | Who had the better chances, and when? | You want to know where the shots came from. It has no places in it |

### Get the tools ready

**What and why.** Python on its own can't draw a pitch. So we first fetch three small files made for this course, and then tell Python which parts of them we want. You do this once, at the top of the notebook.

```python
import urllib.request
import pandas as pd

COURSE = "https://raw.githubusercontent.com/HackrLife/football-data-visualisation-tutorial/main/"
for file in ["charts/course_style.py", "charts/course_data.py", "charts/shot_charts.py"]:
    urllib.request.urlretrieve(COURSE + file, file.split("/")[-1])

from course_style import (new_chart, add_credit, draw_pitch, draw_half_pitch, INK, GREY, LINE,
                          BLUE, BLUE_SOFT, ORANGE, ORANGE_SOFT)
from course_data import get

print("Ready.")
```

What you should see:

```text
Ready.
```

**What each part does**

- `import pandas as pd` loads **pandas**, the tool that handles tables. We call it `pd` to save typing.
- `COURSE = "..."` is the address of the course's files. Giving it a name means we write it once.
- `for file in [...]` goes through the three file names one at a time, and `urlretrieve` downloads each one.
- `from course_style import ...` brings in the drawing tools. `new_chart` starts a chart with a title, `draw_pitch` draws the pitch, and `add_credit` writes the credit at the bottom. `BLUE` and `ORANGE` are colours. [Chapter 10](https://www.barcafutbol.com/analytics-course-10-design-basics/) takes these apart.
- `get` opens a StatsBomb file as a table.

## Chart 1: the shot map

**The question:** where did the shots in the final come from, and how good were they?

A shot map is a pitch with a dot for each shot. So we need two things: a table of shots that says where each one was taken, and a drawing of a pitch to put them on.

### Step 1. Open the match and keep only the shots

**What and why.** A StatsBomb match file lists everything that happened: every pass, tackle, run and shot. We only want the shots. We also leave out the penalty shootout, because those kicks don't count in the score.

```python
events = get("events/3869685.json")
shots = events[(events["type.name"] == "Shot") & (events["period"] < 5)]

print(len(events), "events in the match")
print(len(shots), "of them are shots")
```

What you should see:

```text
4407 events in the match
30 of them are shots
```

**What each line does**

- `get("events/3869685.json")` opens the match. 3869685 is StatsBomb's number for this final.
- `events["type.name"] == "Shot"` asks every row "are you a shot?" Two equals signs ask a question. One equals sign gives something a name.
- `events["period"] < 5` asks "did you happen before the shootout?" Periods 1 and 2 are the two halves, 3 and 4 are extra time, and 5 is the shootout.
- `&` means "and". A row must say yes to both questions to stay.
- `len(...)` counts the rows.

### Step 2. Make a small, tidy table

**What and why.** The match file has more than a hundred columns. We need eight. A small table is easier to read, and easier to check.

```python
shots = pd.DataFrame({
    "minute": shots["minute"] + 1,
    "player": shots["player.name"],
    "team": shots["team.name"],
    "x": shots["location"].str[0],
    "y": shots["location"].str[1],
    "xg": shots["shot.statsbomb_xg"],
    "goal": shots["shot.outcome.name"] == "Goal",
    "penalty": shots["shot.type.name"] == "Penalty",
})
shots.head().round(2)
```

What you should see:

```text
     minute                           player       team      x     y    xg   goal  penalty
191       5              Alexis Mac Allister  Argentina   92.4  30.0  0.02  False    False
339       8           Rodrigo Javier De Paul  Argentina   99.2  47.9  0.06  False    False
601      17  Ángel Fabián Di María Hernández  Argentina  103.1  34.6  0.11  False    False
770      23   Lionel Andrés Messi Cuccittini  Argentina  108.0  40.0  0.78   True     True
978      32              Alexis Mac Allister  Argentina   94.3  23.5  0.01  False    False
```

**What each line does**

- `pd.DataFrame({...})` makes a new table. On the left of each colon is the name of the new column. On the right is what goes in it.
- `shots["minute"] + 1` turns the clock into the way we talk. When the clock says 22, we are in the **23rd** minute.
- `shots["location"].str[0]` takes the first number out of the location. StatsBomb stores a place as two numbers together, such as `[108, 40]`. Python counts from 0, so `[0]` is the first number and `[1]` is the second.
- `"goal": ... == "Goal"` is another question. The column says `True` for a goal and `False` for anything else.
- `shots.head()` shows the first five rows, and `.round(2)` keeps two decimals.
- The numbers down the left side, such as 191, are pandas' own. They say which row of the big match file each shot came from. You can ignore them.

**How to read x and y.** The pitch is 120 long and 80 wide. `x` is how far up the pitch the shot was, so 120 is the goal line. `y` goes from 0 on one touchline to 80 on the other, so 40 is right in the middle.

### Step 3. Draw an empty pitch

**What and why.** Before we add any data, check that the drawing works. If something looks wrong later, you'll know it isn't the pitch.

```python
fig, ax = new_chart(
    "The 2022 World Cup final",
    "An empty pitch, ready for the shots",
    width=9, height=6.6)
draw_pitch(ax)
add_credit(fig)
```

![An empty football pitch with the title The 2022 World Cup final](../../images/ch11-step-pitch.png)

**What each line does**

- `new_chart(title, subtitle, width, height)` makes a blank page. It gives back two things. `fig` is the whole page, and `ax` is the part of it we draw on.
- `draw_pitch(ax)` draws the lines of the pitch on `ax`.
- `add_credit(fig)` writes where the data came from. StatsBomb ask for that whenever you publish their data.

### Step 4. Put a dot on it for every shot

**What and why.** Now we add the data. We do it once for each team, so that each team gets its own colour.

```python
fig, ax = new_chart(
    "Something is wrong here",
    "2022 World Cup final. Blue: Argentina. Orange: France",
    width=9, height=6.6)
draw_pitch(ax)

for team, colour in [("Argentina", BLUE), ("France", ORANGE)]:
    ours = shots[shots["team"] == team]
    ax.scatter(ours["x"], ours["y"], s=60, color=colour, zorder=3)

add_credit(fig)
```

![All 30 shots from the final, blue for Argentina and orange for France, crowded round the goal on the right](../../images/ch11-step-same-goal.png)

**What the new lines do**

- `for team, colour in [...]` runs the two lines under it twice. The first time, `team` is Argentina and `colour` is blue. The second time, they are France and orange.
- `ours = shots[shots["team"] == team]` keeps the shots of that one team.
- `ax.scatter(across, down, ...)` draws a dot for every row. The first thing you give it is how far across, and the second is how far down from the top.
- `s=60` is the size of the dots. `zorder=3` puts them on top of the pitch lines, like laying a sheet of paper on a pile.

**What went wrong?** Both teams are shooting at the same goal. StatsBomb writes every shot down as if the team is attacking to the right. That's handy when you study one team. With two teams on one pitch, we have to turn one of them round.

### Step 5. Turn France round

**What and why.** Imagine picking up France's shots and turning them half a circle, so they point at the other goal. A shot at x = 108 is 12 from the goal line. After the turn it should be 12 from the **other** goal line, and 120 - 108 = 12. The same works across the pitch with 80 - y.

```python
shots["across"] = shots["x"]
shots["down"] = shots["y"]

france = shots["team"] == "France"
shots.loc[france, "across"] = 120 - shots["x"]
shots.loc[france, "down"] = 80 - shots["y"]

shots[shots["goal"]][["minute", "player", "x", "y", "across", "down"]].round(1)
```

What you should see:

```text
      minute                           player      x     y  across  down
770       23   Lionel Andrés Messi Cuccittini  108.0  40.0   108.0  40.0
1177      36  Ángel Fabián Di María Hernández  111.8  32.1   111.8  32.1
2927      80             Kylian Mbappé Lottin  108.0  40.0    12.0  40.0
2986      81             Kylian Mbappé Lottin  104.8  30.1    15.2  49.9
4069     108   Lionel Andrés Messi Cuccittini  116.6  43.0   116.6  43.0
4202     118             Kylian Mbappé Lottin  108.0  40.0    12.0  40.0
```

**What each line does**

- The first two lines copy `x` and `y` into new columns. We change the copies and keep the originals safe.
- `france = ...` marks the rows that belong to France.
- `shots.loc[france, "across"] = ...` changes the `across` column, but **only** in the rows we marked. Argentina's shots stay as they were.
- The last line shows the six goals, so that we can check.

**Check it.** Look at Mbappé's penalties. They went from (108, 40) to (12, 40), which is the other penalty spot. The turn worked. Now draw the same chart again with the new columns.

```python
fig, ax = new_chart(
    "Now each team has its own goal",
    "2022 World Cup final. Blue: Argentina. Orange: France",
    width=9, height=6.6)
draw_pitch(ax)

for team, colour in [("Argentina", BLUE), ("France", ORANGE)]:
    ours = shots[shots["team"] == team]
    ax.scatter(ours["across"], ours["down"], s=60, color=colour, zorder=3)

add_credit(fig)
```

![The same shots with France turned round, so Argentina shoot to the right and France to the left. All the dots are the same size](../../images/ch11-step-turned.png)

Only one line is different: `ours["across"]` and `ours["down"]` have replaced `x` and `y`. You can now see **where** the shots came from. You can't see how good they were, because a penalty looks the same as a hopeful hit from far out.

### Step 6. Make better chances bigger, and goals stronger

**What and why.** We have xG for every shot, so let it decide the size of the dot. We also want goals to jump out. So goals get the strong colour, and all the other shots get a soft one.

```python
fig, ax = new_chart(
    "Bigger dot, better chance",
    "2022 World Cup final. Blue: Argentina. Orange: France. Strong colour: goal",
    width=9, height=6.6)
draw_pitch(ax)

for team, strong, soft in [("Argentina", BLUE, BLUE_SOFT), ("France", ORANGE, ORANGE_SOFT)]:
    ours = shots[shots["team"] == team]
    missed = ours[~ours["goal"]]
    scored = ours[ours["goal"]]
    ax.scatter(missed["across"], missed["down"], s=900 * missed["xg"],
               color=soft, edgecolor=strong, zorder=3)
    ax.scatter(scored["across"], scored["down"], s=900 * scored["xg"],
               color=strong, edgecolor=INK, zorder=4)

add_credit(fig)
```

![The shots again, with bigger dots for better chances and strong colours for goals](../../images/ch11-step-sized.png)

**What the new lines do**

- `ours[ours["goal"]]` keeps the goals. The `~` sign means "not", so `ours[~ours["goal"]]` keeps everything that wasn't a goal.
- `s=900 * missed["xg"]` sets the size. A penalty is about 900 × 0.78 = 702. A poor chance worth 0.05 is 900 × 0.05 = 45. The 900 has no meaning of its own. It only makes the dots a good size to look at. Try 300 and then 3000 and you'll see why.
- `s` is the **area** of the dot, not its width. So a chance that is twice as good gets twice as much ink, and that's fair to the eye.
- `edgecolor` draws a thin line round each dot, so that dots which overlap can still be told apart.
- `zorder=4` puts goals on top of the misses.

Now count the French goals. You can find two, but France scored three. Mbappé took both penalties from exactly the same spot, so one dot is hiding the other. A reader would never know. We fix that next.

### Step 7. Finish it: totals, numbers and a title

**What and why.** A finished chart should make sense to someone who hasn't read a word of this page. It needs each team's totals, a number on each goal with the scorer's name, and a title that says what the chart shows.

```python
short = {"Lionel Andrés Messi Cuccittini": "Messi", "Ángel Fabián Di María Hernández": "Di María",
         "Kylian Mbappé Lottin": "Mbappé"}

fig, ax = new_chart(
    "Argentina took twice as many shots, and penalties gave France most of their xG",
    "2022 World Cup final, 3-3 after extra time. Bigger dot: better chance. Strong colour: goal. Shootout left out",
    width=10.2, height=7.4)
draw_pitch(ax)

for team, strong, soft, middle in [("Argentina", BLUE, BLUE_SOFT, 90), ("France", ORANGE, ORANGE_SOFT, 30)]:
    ours = shots[shots["team"] == team]
    missed = ours[~ours["goal"]]
    scored = ours[ours["goal"]]
    ax.scatter(missed["across"], missed["down"], s=900 * missed["xg"],
               color=soft, edgecolor=strong, zorder=3)
    ax.scatter(scored["across"], scored["down"], s=900 * scored["xg"],
               color=strong, edgecolor=INK, zorder=4)
    ax.text(middle, 6, f"{team}: {len(ours)} shots, {ours['xg'].sum():.2f} xG",
            ha="center", weight="semibold")

goals = shots[shots["goal"]].copy()
goals["number"] = range(1, len(goals) + 1)
goals["label"] = goals["number"].astype(str)

for (across, down), same in goals.groupby(["across", "down"]):
    big = same["xg"].max() > 0.15
    ax.annotate(", ".join(same["label"]), (across, down), xytext=(0, 0) if big else (0, 12),
                textcoords="offset points", ha="center", va="center", weight="semibold",
                color="white" if big and across > 60 else INK, zorder=5)

names = [f"{goal['number']} {short[goal['player']]} {goal['minute']}'" for _, goal in goals.iterrows()]
ax.text(60, 86, "Goals:  " + "    ".join(names), ha="center", va="center")
ax.set_ylim(89, -3)
add_credit(fig)
```

![Finished shot map of the 2022 World Cup final. Argentina 20 shots, 2.76 xG. France 10 shots, 2.27 xG. The six goals are numbered, with the scorers listed under the pitch](../../images/ch11-step-shot-map.png)

That's a long box, but you've met most of it. **What the new lines do**

- `short = {...}` is a small dictionary. StatsBomb use full names, and this turns "Kylian Mbappé Lottin" into "Mbappé".
- `ax.text(middle, 6, ...)` writes words on the pitch. `middle` is the middle of each team's half: 90 for Argentina, 30 for France.
- `f"{team}: {len(ours)} shots"` is a sentence with gaps. Python fills each gap in curly brackets. `{ours['xg'].sum():.2f}` adds up the xG and shows two decimals.
- `goals["number"] = range(1, ...)` numbers the goals 1 to 6, in the order they were scored.
- `goals.groupby(["across", "down"])` puts goals from the same spot together. That's the fix for the hidden penalty: the two share one label, "3, 6".
- `ax.annotate(words, place, xytext=..., textcoords="offset points")` writes the label. Big dots have room inside, so `(0, 0)` means "right on the dot". Small dots don't, so `(0, 12)` moves the label up by 12 points, the same unit as font sizes.
- `color="white" if big and across > 60 else INK` makes the number white on Argentina's blue, where dark writing is hard to read.
- `names = [...]` builds the list of scorers, and `ax.text(60, 86, ...)` writes it under the pitch. `ax.set_ylim(89, -3)` makes room for it.

**Is the title true?** Always check before you share a chart. This prints the numbers behind it.

```python
print(shots.groupby("team")["xg"].agg(["size", "sum"]).round(2))
from_penalties = shots[france & shots["penalty"]]["xg"].sum() / shots[france]["xg"].sum()
print(f"Share of France's xG from penalties: {from_penalties:.0%}")
```

What you should see:

```text
           size   sum
team                 
Argentina    20  2.76
France       10  2.27
Share of France's xG from penalties: 69%
```

- `groupby("team")` splits the table by team. `size` counts the shots and `sum` adds up the xG.
- The second line divides France's xG from penalties by all of France's xG. `:.0%` shows the answer as a percentage.

Twenty shots against ten, and 69% of France's xG from the spot. The title holds.

### How to read it

Start with the big dots, because they were the best chances. France's biggest is the penalty spot, and it's two goals in one place. Take those two penalties away and France have eight shots worth 0.71. Argentina without their penalty still have 1.97.

What the map can't tell you is **when**. You'd never guess that all ten French shots came after the 67th minute. That's what chart 3 is for.

## Chart 2: the shots conceded map

**The question:** where did opponents shoot from against Leicester City in 2015/16, and did it change during the season they won the league?

This is a shot map seen from the other end. We collect the shots taken **against** one team, over 38 matches this time, and compare the first half of the season with the second.

### Step 1. Find Leicester's matches

**What and why.** We need a list of the matches to open. StatsBomb keeps one file with every match of a season. We keep Leicester's, and put them in date order.

```python
TEAM = "Leicester City"
matches = get("matches/2/27.json")
played = matches[(matches["home_team.home_team_name"] == TEAM)
                 | (matches["away_team.away_team_name"] == TEAM)]
played = played.sort_values("match_date").reset_index(drop=True)
played["number"] = played.index + 1

print(len(matches), "matches in the league,", len(played), "of them Leicester's")
played.loc[[0, 18, 19, 37], ["number", "match_date", "home_team.home_team_name", "home_score",
                             "away_score", "away_team.away_team_name"]]
```

What you should see:

```text
380 matches in the league, 38 of them Leicester's
    number  match_date home_team.home_team_name  home_score  away_score away_team.away_team_name
0        1  2015-08-08           Leicester City           4           2               Sunderland
18      19  2015-12-29           Leicester City           0           0          Manchester City
19      20  2016-01-02           Leicester City           0           0          AFC Bournemouth
37      38  2016-05-15                  Chelsea           1           1           Leicester City
```

**What each line does**

- `TEAM = "Leicester City"` keeps the name in one place. To study another team, this is the line you change.
- `"matches/2/27.json"` is the 2015/16 Premier League. 2 is the competition and 27 is the season.
- `|` means "or". Leicester can be the home team **or** the away team, so we check both.
- `sort_values("match_date")` puts the matches in order. `reset_index(drop=True)` then numbers the rows again from 0.
- `played.index + 1` gives us match 1 to match 38.
- The last line shows four matches: the first, the 19th, the 20th and the last.

Match 19 was on 29 December and match 20 on 2 January. So New Year cuts the season into two halves of 19 matches. That makes the comparison fair.

### Step 2. Get the other team's shots from one match

**What and why.** Try it on one match before doing all 38. If there's a mistake, it's much easier to see in a small table.

```python
match = played.loc[0]
events = get(f"events/{match['match_id']}.json")
against = events[(events["type.name"] == "Shot") & (events["team.name"] != TEAM)
                 & (events["shot.type.name"] != "Penalty")]

print(len(against), "shots by", against["team.name"].iloc[0])
against[["minute", "player.name", "team.name", "shot.statsbomb_xg", "shot.outcome.name"]].head().round(2)
```

What you should see:

```text
9 shots by Sunderland
      minute    player.name   team.name  shot.statsbomb_xg shot.outcome.name
234        5  Jermain Defoe  Sunderland               0.22           Blocked
240        5  Younes Kaboul  Sunderland               0.09             Saved
243        5   Jack Rodwell  Sunderland               0.11             Saved
767       21   Adam Johnson  Sunderland               0.01             Off T
2078      59  Jermain Defoe  Sunderland               0.36              Goal
```

**What each line does**

- `played.loc[0]` picks the first match in the list.
- `f"events/{match['match_id']}.json"` builds the name of that match's file. It's the same trick of filling a gap in curly brackets.
- `events["team.name"] != TEAM` is the important part. `!=` means "is **not**". So we keep the shots that weren't Leicester's. With `==` we'd have a map of Leicester's attack.
- `events["shot.type.name"] != "Penalty"` leaves penalties out. They're always taken from the same place, so they tell you nothing about where a team lets people shoot.
- `against["team.name"].iloc[0]` reads the team name from the first row, so that we can see who the shots belong to.

### Step 3. Do the same for all 38

**What and why.** Nobody wants to copy that box 38 times. A loop does it for us, and we glue the 38 small tables into one. It takes about a minute, because it downloads 38 files.

```python
tables = []
for _, match in played.iterrows():
    events = get(f"events/{match['match_id']}.json")
    against = events[(events["type.name"] == "Shot") & (events["team.name"] != TEAM)
                     & (events["shot.type.name"] != "Penalty")]
    tables.append(pd.DataFrame({
        "match": match["number"], "opponent": against["team.name"],
        "x": against["location"].str[0], "y": against["location"].str[1],
        "xg": against["shot.statsbomb_xg"], "goal": against["shot.outcome.name"] == "Goal"}))

conceded = pd.concat(tables, ignore_index=True)
conceded.head().round(2)
```

What you should see:

```text
   match    opponent      x     y    xg   goal
0      1  Sunderland  113.9  45.9  0.22  False
1      1  Sunderland  114.1  36.2  0.09  False
2      1  Sunderland  113.4  44.8  0.11  False
3      1  Sunderland   86.8  49.8  0.01  False
4      1  Sunderland  106.4  36.3  0.36   True
```

**What each line does**

- `tables = []` makes an empty list, like an empty folder.
- `for _, match in played.iterrows():` goes down the match list one row at a time. Everything pushed in to the right is done again for each match.
- `tables.append(...)` puts each match's small table in the folder. The columns are the ones you made for chart 1.
- `pd.concat(tables)` stacks all 38 tables on top of each other. `ignore_index=True` numbers the rows from 0 again.

### Step 4. Split the season and look at the totals

**What and why.** Look at the numbers before you draw. They tell you what the chart ought to show.

```python
conceded["half"] = conceded["match"].map(
    lambda number: "Aug to Dec" if number <= 19 else "Jan to May")

summary = conceded.groupby("half").agg(
    shots=("xg", "size"), xg=("xg", "sum"), goals=("goal", "sum"))
summary["xg_per_shot"] = summary["xg"] / summary["shots"]
summary.round(3)
```

What you should see:

```text
            shots      xg  goals  xg_per_shot
half                                         
Aug to Dec    248  24.372     23        0.098
Jan to May    265  18.628      9        0.070
```

**What each line does**

- `.map(lambda number: ...)` runs a tiny rule on every match number. Up to 19, the answer is "Aug to Dec". Otherwise it's "Jan to May".
- `.agg(shots=..., xg=..., goals=...)` works out three totals for each half of the season. Each pair in brackets says which column to use and what to do with it: `size` counts the rows and `sum` adds them up. Adding up a True and False column counts the Trues, so that's how we count goals.
- `xg_per_shot` is the average quality of a chance.

There's the story. Leicester faced a few **more** shots after New Year, 265 against 248. But they conceded 9 goals and not 23, and the average chance was poorer. Now let's see where those shots came from.

### Step 5. Draw one half of the season

**What and why.** All these shots are at one goal, so we only need that end of the pitch. Drawing half a pitch gives each dot more room.

```python
first = conceded[conceded["half"] == "Aug to Dec"]

fig, ax = new_chart(
    "First half of the season",
    "Shots against Leicester City, August to December 2015. Bigger dot: better chance",
    width=8, height=6.6)
draw_half_pitch(ax, start=66)
ax.scatter(first["y"], first["x"], s=420 * first["xg"],
           color=BLUE_SOFT, edgecolor=BLUE, linewidth=0.8, zorder=2)
add_credit(fig)
```

![248 pale blue dots on the end of the pitch that Leicester defended, from August to December](../../images/ch11-step-first-half.png)

**What the new lines do**

- `draw_half_pitch(ax, start=66)` draws the pitch standing up, with the goal at the top. `start=66` is where the drawing begins. The longest shot came from x = 69.2, so nothing is cut off.
- `ax.scatter(first["y"], first["x"], ...)` has `y` first this time. The pitch has been turned to stand up, so `y` runs across the page and `x` runs up it.
- `s=420 * first["xg"]` uses 420 where chart 1 had 900. There are 248 dots here, and at 900 they'd cover each other.
- Nobody needs turning round. All these shots are by the opponents, so they already point the same way.

### Step 6. Put the two halves side by side

**What and why.** To compare two things, show them next to each other, at the same size and with the same rules. Then every difference you see comes from the football.

```python
fig, ax = new_chart(
    "After New Year, Leicester faced just as many shots but conceded far fewer goals",
    "Shots by Leicester's opponents, Premier League 2015/16. Bigger dot: better chance. Orange: goal. Penalties left out",
    width=11.4, height=6.4)
ax.remove()

for half, left in [("Aug to Dec", 0.03), ("Jan to May", 0.52)]:
    ax = fig.add_axes([left, 0.12, 0.45, 0.6])
    draw_half_pitch(ax, start=66)
    part = conceded[conceded["half"] == half]
    other = part[~part["goal"]]
    goals = part[part["goal"]]
    ax.scatter(other["y"], other["x"], s=420 * other["xg"],
               color=BLUE_SOFT, edgecolor=BLUE, linewidth=0.8, zorder=2)
    ax.scatter(goals["y"], goals["x"], s=420 * goals["xg"],
               color=ORANGE, edgecolor=INK, linewidth=0.8, zorder=3)
    fig.text(left + 0.01, 0.75, half, fontsize=12.5, weight="semibold")
    fig.text(left + 0.01, 0.71,
             f"{len(part)} shots, {part['xg'].sum():.1f} xG, {len(goals)} goals", color=GREY)

add_credit(fig)
```

![Two finished maps of the shots Leicester conceded. August to December: 248 shots, 24.4 xG, 23 goals. January to May: 265 shots, 18.6 xG, 9 goals](../../images/ch11-step-conceded.png)

**What the new lines do**

- `ax.remove()` takes away the one drawing area that `new_chart` made. We want two of our own.
- `for half, left in [...]` runs once for each half of the season. `left` is where that map starts: 0.03 is near the left edge of the page, and 0.52 is just past the middle.
- `fig.add_axes([left, 0.12, 0.45, 0.6])` makes a drawing area. The four numbers are left edge, bottom edge, width and height, each as a share of the page. So 0.45 is a bit less than half the page wide.
- `other` and `goals` split the shots the way we did in chart 1. With this many dots, only the goals get a strong colour.
- `fig.text(...)` writes on the page. `ax.text(...)`, which we used before, writes on the pitch.

### Step 7. Check what your eyes tell you

**What and why.** The orange dots close to goal seem to disappear on the right. Our eyes are easy to fool with 500 dots, so count.

```python
close = conceded["x"].ge(110) & conceded["y"].between(34, 46)
good = conceded["xg"] >= 0.3

print("Goals from close in, in front of goal:")
print(conceded[close & conceded["goal"]].groupby("half").size().to_string())
print("Chances worth 0.3 or more:")
print(conceded[good].groupby("half").size().to_string())
```

What you should see:

```text
Goals from close in, in front of goal:
half
Aug to Dec    10
Jan to May     1
Chances worth 0.3 or more:
half
Aug to Dec    19
Jan to May     8
```

**What each line does**

- `.ge(110)` means "110 or more", so within 10 of the goal line. `.between(34, 46)` keeps the strip in front of goal, a little wider than the posts, which stand at 36 and 44.
- `.size()` counts the rows in each half of the season, and `.to_string()` prints them neatly.

### How to read it

Leicester didn't face fewer shots after New Year. They faced poorer ones. Goals from close in fell from ten to one, and chances worth 0.3 or more fell from 19 to 8.

Be careful with the rest, though. The poorer chances took the expected goals from about 24 to about 19. The real goals went from 23 to 9. Something else helped too. It could be good goalkeeping, poor finishing or luck, and this map can't tell you which.

## Chart 3: the xG timeline

**The question:** how did the balance of chances change during the final?

Now we go back to Argentina and France, and put **time** along the bottom. Each team gets a line. Every time it shoots, the line goes up by the xG of that shot.

### Step 1. Look at the clock

**What and why.** This chart depends on time, so check the clock first. Here is when each period of the final ended.

```python
events = get("events/3869685.json")
events = events[events["period"] < 5]

ends = events[events["type.name"] == "Half End"].drop_duplicates("period")
ends[["period", "minute", "second"]]
```

What you should see:

```text
      period  minute  second
1749       1      52      34
3438       2      98      37
3975       3     106       4
4384       4     124       7
```

**What each line does**

- The first two lines open the final again and leave out the shootout.
- `"Half End"` is the event StatsBomb writes down when a period finishes. It's there once for each team, so `drop_duplicates("period")` keeps just one.

**There's a trap here.** The first half ended at 52:34, because of added time. But the second half starts again at **45:00**. So minutes 45 to 52 happened twice. If we use the clock as it is, the line will run backwards at half-time.

### Step 2. Build a clock that never goes back

**What and why.** We work out how long each period really lasted. Then we know how much football had been played before each one began.

```python
kick_off = {1: 0, 2: 45, 3: 90, 4: 105}
ends = ends.set_index("period")
length = ends["minute"] + ends["second"] / 60 - pd.Series(kick_off)
before = length.cumsum().shift(fill_value=0)

pd.DataFrame({"length": length, "played before": before}).round(1)
```

What you should see:

```text
        length  played before
period                       
1         52.6            0.0
2         53.6           52.6
3         16.1          106.2
4         19.1          122.2
```

**What each line does**

- `kick_off` says what the clock shows when each period starts: 0, 45, 90 and 105.
- `set_index("period")` uses the period as the name of each row, so that Python can match the rows up.
- `length` is the time at the end minus the time at the start. Dividing the seconds by 60 turns them into parts of a minute.
- `cumsum()` keeps a running total: the first, then the first two together, then the first three.
- `shift(fill_value=0)` moves everything down one row. Before the first half, nothing had been played, so it starts with 0.

**Try one by hand.** France's first shot came at 67:15 in the second half. That's 22 minutes and 15 seconds after the restart at 45:00. Add the first half, which lasted 52:34, and you get 74:49, or about 74.8 minutes of football.

### Step 3. Add up the xG as the match goes on

**What and why.** Now every shot gets its time on the new clock, and each team gets a running total of xG.

```python
shots = events[events["type.name"] == "Shot"]
timeline = pd.DataFrame({
    "clock": (shots["minute"] + shots["second"] / 60
              - shots["period"].map(kick_off) + shots["period"].map(before)),
    "team": shots["team.name"],
    "player": shots["player.name"],
    "xg": shots["shot.statsbomb_xg"],
    "goal": shots["shot.outcome.name"] == "Goal",
})
timeline["so_far"] = timeline.groupby("team")["xg"].cumsum()
timeline[timeline["team"] == "France"].round(2)
```

What you should see:

```text
       clock    team                player    xg   goal  so_far
2516   74.82  France     Randal Kolo Muani  0.10  False    0.10
2657   77.72  France  Kylian Mbappé Lottin  0.05  False    0.15
2927   86.97  France  Kylian Mbappé Lottin  0.78   True    0.93
2986   88.55  France  Kylian Mbappé Lottin  0.10   True    1.03
3256  100.52  France  Kylian Mbappé Lottin  0.03  False    1.06
3282  101.32  France         Adrien Rabiot  0.09  False    1.16
3801  116.08  France       Youssouf Fofana  0.02  False    1.18
4198  132.88  France  Kylian Mbappé Lottin  0.03  False    1.21
4202  134.33  France  Kylian Mbappé Lottin  0.78   True    2.00
4336  139.98  France     Randal Kolo Muani  0.28  False    2.27
```

**What each line does**

- The long `"clock"` line is the sum you just did by hand: the time of the shot, minus the start of its period, plus everything played before. `.map(kick_off)` looks up the start for each shot's period.
- `groupby("team")["xg"].cumsum()` keeps a separate running total for each team.

Read down the `so_far` column. The first shot takes France to 0.10. The next is worth 0.05, so they're on 0.15. Then comes the first penalty, and they jump to 0.93. The last row is their total, 2.27. (If a sum looks 0.01 out, that's only the rounding.) The first `clock` is 74.82, just as we worked out.

### Step 4. Draw it the obvious way first

**What and why.** An ordinary line chart joins each point to the next. Try it, and look at what it says about France.

```python
fig, ax = new_chart(
    "Slopes tell a small lie",
    "Expected goals adding up, 2022 World Cup final. Blue: Argentina. Orange: France",
    width=9, height=5.4)
ax.set_position([0.07, 0.2, 0.88, 0.6])

for team, colour in [("Argentina", BLUE), ("France", ORANGE)]:
    ours = timeline[timeline["team"] == team]
    ax.plot(ours["clock"], ours["so_far"], color=colour, linewidth=2.4)

add_credit(fig)
```

![A line chart that joins the shots with straight sloping lines](../../images/ch11-step-slopes.png)

- `ax.set_position([0.07, 0.2, 0.88, 0.6])` leaves room round the chart for the numbers on the axes. The order is left, bottom, width, height again.
- `ax.plot(across, up)` draws a line through the points.

The slopes look as if chances leaked in slowly between shots. They didn't. Nothing happens until somebody shoots, and then the total jumps. The lines also begin at each team's first shot, so France's long wait is just empty space.

### Step 5. Turn the slopes into stairs

**What and why.** We want a line that stays flat while nothing happens and jumps when a shot is taken. We also want both lines to start at kick-off and run to the end.

```python
end = length.sum()

fig, ax = new_chart(
    "Stairs, not slopes",
    "Expected goals adding up, 2022 World Cup final. Blue: Argentina. Orange: France",
    width=9, height=5.4)
ax.set_position([0.07, 0.2, 0.88, 0.6])

for team, colour in [("Argentina", BLUE), ("France", ORANGE)]:
    ours = timeline[timeline["team"] == team]
    ax.step([0, *ours["clock"], end], [0, *ours["so_far"], ours["xg"].sum()], where="post",
            color=colour, linewidth=2.4)

add_credit(fig)
```

![The same totals drawn as stairs. France's line stays on zero for more than an hour](../../images/ch11-step-stairs.png)

**What the new lines do**

- `end = length.sum()` adds the four periods together. That's when the match finished on our clock.
- `ax.step(...)` draws stairs. `where="post"` means "stay flat, then jump when the shot happens".
- `[0, *ours["clock"], end]` makes one list: a zero, then all the shot times, then the end of the match. The `*` unpacks the column, so its values go into the list one by one. The second list does the same for the totals.

Now France's wait is right there on the floor of the chart.

### Step 6. Finish it: goals, names and real minutes

**What and why.** Three things are missing. Who scored? When was half-time? And our clock says 97.6 when the referee's says 90, so the numbers along the bottom need to be ones a fan would recognise.

```python
fig, ax = new_chart(
    "France had no shot until the 68th minute",
    "Expected goals (xG) adding up, 2022 World Cup final. Dots are goals. Penalty shootout left out",
    width=10.4, height=6.2)
ax.set_position([0.06, 0.18, 0.79, 0.6])

for team, colour in [("Argentina", BLUE), ("France", ORANGE)]:
    ours = timeline[timeline["team"] == team]
    total = ours["xg"].sum()
    ax.step([0, *ours["clock"], end], [0, *ours["so_far"], total], where="post",
            color=colour, linewidth=2.4)
    ax.text(end + 1.2, total, f"{team}\n{total:.2f} xG", va="center", weight="semibold")

    goals = ours[ours["goal"]]
    ax.scatter(goals["clock"], goals["so_far"], s=85, color=colour, edgecolor=INK, zorder=4)
    for place, (_, goal) in enumerate(goals.iterrows()):
        right = team == "France" and place > 0
        ax.annotate(short[goal["player"]], (goal["clock"], goal["so_far"]),
                    xytext=(9, -10) if right else (-7, 7), textcoords="offset points",
                    ha="left" if right else "right", va="center")

for period, name in [(1, "Half-time"), (2, "90 minutes over"), (3, "Break")]:
    over = before[period] + length[period]
    ax.axvline(over, color=LINE, zorder=0)
    ax.text(over, 3.06, name, ha="center", color=GREY, fontsize=9.5)

ax.set_xticks(
    [0, 15, 30, 45, before[2] + 15, before[2] + 30, before[2] + 45, before[3] + 15, before[4] + 15],
    ["0", "15", "30", "45", "60", "75", "90", "105", "120"])
ax.set_xlim(0, end)
ax.set_ylim(-0.03, 3)
ax.grid(axis="y", color=LINE, linewidth=0.7)
ax.tick_params(length=0)
ax.set_xlabel("Minute")
add_credit(fig)
```

![Finished timeline of the 2022 World Cup final. Argentina climb from the fifth minute to 2.76 xG. France stay at zero until the 68th minute and finish on 2.27. Dots and names mark the six goals](../../images/ch11-step-timeline.png)

Take it a piece at a time. **What the new lines do**

- `ax.text(end + 1.2, total, ...)` writes each team's name and total at the end of its line, so nobody has to look for a key. `\n` starts a new line.
- `ax.scatter(goals["clock"], goals["so_far"], ...)` puts a dot on the line at each goal.
- `ax.annotate(short[goal["player"]], ...)` writes the scorer's name beside the dot. Most names go up and to the left. Mbappé's second and third would land on something else there, so `right` sends those two down and to the right.
- `ax.axvline(over, ...)` draws a thin line from top to bottom at the end of each period, and `ax.text` writes its name above.
- `ax.set_xticks(places, names)` is how we get real minutes. The first list is **where** each mark goes on our clock. The second is **what it says**. The 60th minute is 15 minutes into the second half, so it goes at `before[2] + 15`.
- `ax.set_xlim` and `ax.set_ylim` say where each axis starts and stops. The bottom is just under 0, so that the axis doesn't hide France's flat line. `ax.grid` adds the faint lines across, and `ax.tick_params(length=0)` takes away the tiny marks on the axes.

### How to read it

Look for three things on any timeline: long flat stretches, tall steps, and which line is higher at the end.

- **Flat:** France's line lies on the floor until the 68th minute.
- **Steps:** France's goals in the 80th and 81st minutes sit almost on top of each other. Two of their three goals are penalties.
- **The end:** Argentina finish higher, 2.76 to 2.27, and they were ahead all the way.

Don't read it as "Argentina deserved it". xG has no idea what the score was. Argentina were two goals up at half-time and could afford to sit back, and a line can go flat for that reason too.

### One more thing: rebounds

With 104:28 on the clock Lautaro Martínez had a shot blocked. Two seconds later Montiel had one too. We added both. But a team can only score once from one attack, so a saved penalty and its rebound could add up to more than one whole goal. That makes no sense.

StatsBomb's own match totals [correct for this](https://support.hudl.com/s/article/cumulative-expected-goals?language=en_US&topic=Statsbomb_Global_Football_Data_Glossary). They work out the chance that **every** shot in the attack misses, and take it away from 1.

Try it with two shots worth 0.5 each. The chance that both miss is 0.5 times 0.5, which is 0.25. So the attack is worth 0.75 and not 1.

```python
def attack_xg(xg):
    return 1 - (1 - xg).prod()


for team in ["Argentina", "France"]:
    ours = shots[shots["team.name"] == team]
    simple = ours["shot.statsbomb_xg"].sum()
    corrected = ours.groupby("possession")["shot.statsbomb_xg"].apply(attack_xg).sum()
    print(f"{team:10} simple sum {simple:.2f}   corrected {corrected:.2f}")
```

What you should see:

```text
Argentina  simple sum 2.76   corrected 2.70
France     simple sum 2.27   corrected 2.27
```

- `1 - xg` is the chance that a shot misses, and `.prod()` multiplies those chances together.
- `groupby("possession")` puts the shots from one attack together. StatsBomb gives every spell with the ball its own `possession` number.
- `.apply(attack_xg)` runs our function on each attack.

Here it hardly matters. Argentina go from 2.76 to 2.70. In a match with a saved penalty and a rebound it can matter a lot, and you'll meet one in the test. It's also one reason two websites can print different totals for the same match.

## Change it to your team

You've now built all three by hand. Next time you don't need to. The same charts, a bit more polished, are in the course file [shot_charts.py](https://github.com/HackrLife/football-data-visualisation-tutorial/blob/main/charts/shot_charts.py), and each one takes a line or two. Here's the 2023 Women's World Cup final.

```python
from shot_charts import shot_map, xg_timeline

shot_map(3906390, "Spain won 1-0 and had the bigger chances", "2023 Women's World Cup final, all shots");
```

![Shot map of the 2023 Women's World Cup final between Spain and England, drawn with the course file](../../images/ch11-step-your-team.png)

- `3906390` is the match number. Change it for any match in the free data. Chapter 3 shows how to find one.
- The first sentence is your title and the second is the smaller line under it. Look at the chart **before** you write the title.
- The `;` at the end only stops Colab from printing a line of text under the chart.

The timeline works the same way: `xg_timeline(3943043, "Your title", "Euro 2024 final")`. For shots conceded, give it a team and a season:

```python
from shot_charts import shots_conceded, shots_conceded_map

table = shots_conceded("Aston Villa", get("matches/2/27.json"))
shots_conceded_map({"All season": table}, "Your title")
```

## If something looks wrong

| What you see | Why | The fix |
|---|---|---|
| `NameError: name 'shots' is not defined` | A box further up hasn't been run | Run the boxes from the top, in order |
| Both teams shoot at the same goal | One team hasn't been turned round | `120 - x` and `80 - y` for one of them |
| Shots on the wrong wing | You turned x and forgot y | Turn both |
| Goals missing from the map | Two penalties on exactly the same spot | Number them, or say so |
| Far too many penalties | The shootout is still in there | `events["period"] < 5` |
| The timeline runs backwards at half-time | The clock restarts at 45:00 | Use the clock from chart 3, step 2 |
| Your total doesn't match another website | Each company has its own model, and some correct for rebounds | Say whose xG it is. See the part on rebounds above |

## Practise it

Do these without looking back at the code for as long as you can.

1. In chart 1, change 900 to 300 and then to 3000. What goes wrong each time?
2. Draw the shot map and the timeline of a match you remember, and look at them side by side. What does one show that the other can't?
3. Split Leicester's season by home and away matches, in place of before and after New Year. You'll need a new column.

## The notebooks

1. **[Lesson](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/11-shots-and-chances/lesson.ipynb).** All three charts, built a piece at a time.
2. **[Test](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/11-shots-and-chances/test.ipynb).** Eight exercises that mark themselves.
3. **[Answers](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/11-shots-and-chances/answers.ipynb).** Every exercise explained.

Before this: [chapter 10](../10-design-basics/chapter.md). Next: [chapter 12](../12-match-summary/chapter.md).

---

Data: [StatsBomb open data](https://github.com/statsbomb/open-data).

<img src="../../assets/statsbomb-logo.png" alt="Hudl StatsBomb" width="180">
