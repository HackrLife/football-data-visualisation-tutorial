# How to make match stats bars and a player comparison table in Python

Chapter 12 of 33 in the free [football data course](../../README.md). You can also [read it on barcafutbol.com](https://www.barcafutbol.com/analytics-course-12-match-summary/).

[![Open the lesson in Colab](https://img.shields.io/badge/Open%20in%20Colab-Lesson-F47230?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/12-match-summary/lesson.ipynb)
[![Open the test in Colab](https://img.shields.io/badge/Open%20in%20Colab-Test-257DE0?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/12-match-summary/test.ipynb)
[![Open the answers in Colab](https://img.shields.io/badge/Open%20in%20Colab-Answers-00B894?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/12-match-summary/answers.ipynb)

You've seen the first of these charts on television at half-time. Two teams, a column of numbers, a bar growing out on each side. It looks like the simplest graphic in football, and it's an easy one to get wrong.

The second is the table people argue over. Three players, nine numbers, who's better?

By the end of this page you'll have built both:

1. [Match stats bars](#chart-1-match-stats-bars): how two teams compared in one match
2. A [player comparison table](#chart-2-the-player-comparison-table): how a few players compare, number by number

Every step has the same four parts: what we're doing and why, the code, what the new lines mean, and what you should see when you run it.

## Before you start

**How to follow along.** You need Google Colab, a free page that runs Python in your browser. [Open an empty notebook](https://colab.research.google.com/#create=true), copy the first grey box from this page into it, and press the play button beside it. Then add a new box for the next piece of code. Go from top to bottom, because later boxes use what the earlier ones made.

If you'd rather not copy anything, press **Open in Colab** above. That notebook is this same page, with the code already in place.

**What you should know already.** [Chapter 6](../06-setting-up/chapter.md) explains numbers per 90 minutes. If you've forgotten, it comes up again below.

### Which chart, and when?

| Chart | The question it answers | Leave it alone when |
|---|---|---|
| Match stats bars | How did the two teams compare in this match? | You have one point to make. A shot map shows better chances, and eight rows of bars bury them |
| Comparison table | How do two to four players in the same position compare? | You have ten players, or a striker next to a centre-back. Then the rows only tell you about their jobs |

Neither chart says **why**. They tell you where to look next.

### Where do the numbers come from?

StatsBomb's open data has no file of match statistics. It has a list of everything that happened, and we do the counting. That's more work, but you'll know exactly what each number means.

## Get the tools ready

**What and why.** We fetch three small helper files that come with this course. One draws, one opens match files, and one holds the finished versions of today's charts.

```python
import urllib.request
import pandas as pd

COURSE = "https://raw.githubusercontent.com/HackrLife/football-data-visualisation-tutorial/main/"
for file in ["charts/course_style.py", "charts/course_data.py", "charts/match_charts.py"]:
    urllib.request.urlretrieve(COURSE + file, file.split("/")[-1])

from course_style import (new_chart, add_credit, INK, GREY, GREY_SOFT, LINE,
                          BLUE, BLUE_SOFT, ORANGE, ORANGE_SOFT)
from course_data import get, minutes_played

print("Ready.")
```

What you should see:

```text
Ready.
```

**What each line does**

- `import pandas as pd` brings in pandas, which works with tables. We call it `pd` to save typing.
- The `for` loop goes round three times and saves one file each time.
- `from course_style import ...` brings in the drawing tools. `new_chart` starts a chart with a title, and `add_credit` writes the credit at the bottom. The words in capitals are colours.
- `get` opens a match file. `minutes_played` works out how long each player was on the pitch.

## Chart 1: match stats bars

**The question:** Spain beat England 2-1 in the Euro 2024 final. How did the two teams compare?

### Step 1. Open the match

**What and why.** The file has one row for everything that happened. Before counting anything, look at what kinds of row there are.

```python
events = get("events/3943043.json")
print(len(events), "rows")
events["type.name"].value_counts().head(8)
```

What you should see:

```text
3304 rows
type.name
Pass             915
Ball Receipt*    876
Carry            757
Pressure         327
Ball Recovery     69
Duel              68
Clearance         42
Block             41
```

**What each line does**

- `3943043` is the match number of the final. [Chapter 3](../03-getting-data/chapter.md) shows how to find one.
- `len(events)` counts the rows.
- `value_counts()` counts how often each word appears in the `type.name` column, and `.head(8)` keeps the top eight.

No row says "Spain had 16 shots". There are only passes, carries, pressures and so on, one at a time.

### Step 2. Count one thing

**What and why.** Start small. If we can count shots, we can count anything.

```python
shots = events[events["type.name"] == "Shot"]
shots.groupby("team.name").size()
```

What you should see:

```text
team.name
England     9
Spain      16
```

**What each line does**

- The first line keeps the rows where the type is `"Shot"`. The two equals signs ask a question: is this one the same as that one?
- `groupby("team.name")` puts each team's rows in a pile, and `.size()` counts the piles.

Spain 16, England 9. Every number in the chart is made this way. All that changes is the rule for which rows to keep.

### Step 3. Decide what "on target" means

**What and why.** Each rule is a decision, so look at the choices before you make one. Here is what happened to the 25 shots.

```python
print(shots["shot.outcome.name"].value_counts())
```

What you should see:

```text
shot.outcome.name
Blocked    9
Off T      6
Saved      6
Goal       3
Wayward    1
Name: count, dtype: int64
```

Which of those are on target? A goal is, and so is a save. A blocked shot isn't, because it never got as far as the goalkeeper. That's the usual rule, and we'll use it.

StatsBomb has one more kind, `"Saved to Post"`, for a save that hits the frame. It didn't happen in this match. We'll put it in the rule anyway, so the rule works for other matches too.

### Step 4. Find the completed passes

**What and why.** There's a trap in the passes, so check them as well.

```python
passes = events[events["type.name"] == "Pass"]
print(passes["pass.outcome.name"].value_counts(dropna=False))
```

What you should see:

```text
pass.outcome.name
NaN             772
Incomplete      121
Out              19
Unknown           2
Pass Offside      1
Name: count, dtype: int64
```

- `dropna=False` tells Python to count the empty boxes too. Without it they're left out, and you'd never know they were there.

Look for the word "Complete". It isn't there. StatsBomb only writes something down when a pass goes **wrong**. An empty box, which Python calls `NaN`, means the pass arrived. So to find completed passes we look for the empty boxes.

### Step 5. Write all the rules down

**What and why.** Now we do every number in one go. Each rule below gives a True or a False for every row in the match. Then we add up the Trues.

```python
kind = events["type.name"]
x, y = events["location"].str[0], events["location"].str[1]
in_box = (x >= 102) & y.between(18, 62)

rules = pd.DataFrame({
    "Shots": kind == "Shot",
    "Shots on target": events["shot.outcome.name"].isin(["Goal", "Saved", "Saved to Post"]),
    "Passes completed": (kind == "Pass") & events["pass.outcome.name"].isna(),
    "Passes received in the box": ((kind == "Ball Receipt*")
                                   & events["ball_receipt.outcome.name"].isna() & in_box),
    "Corners": events["pass.type.name"] == "Corner",
    "Pressures": kind == "Pressure",
    "Fouls": kind == "Foul Committed",
})
stats = rules.groupby(events["team.name"]).sum().T
stats
```

What you should see:

```text
team.name                   England  Spain
Shots                             9     16
Shots on target                   3      6
Passes completed                254    518
Passes received in the box        8     17
Corners                           2     10
Pressures                       165    162
Fouls                             7     12
```

**What each line does**

- `kind` is a short name for the type column, so we don't have to write it out six times.
- `location` holds two numbers in one box. `.str[0]` takes the first, how far up the pitch, and `.str[1]` takes the second, how far across.
- `in_box` is True inside the penalty area. It starts at 102 and runs from 18 to 62 across. `&` means both things must be true.
- `.isin([...])` is True when the word is anywhere in the list.
- `.isna()` asks "is this box empty?". That's our completed pass.
- `"Ball Receipt*"` is a player receiving a pass. The star is part of StatsBomb's name for it.
- A **pressure** is a player closing down an opponent who has the ball.
- `.sum()` adds up the Trues, because Python counts True as 1 and False as 0.
- `.T` turns the table on its side, so that each number gets its own row.

Check it against Step 2. Shots are 16 and 9, as before.

### Step 6. Add the xG and choose the order

**What and why.** **Expected goals**, or xG, says how likely each shot was to go in, from 0 to 1. [Chapter 11](../11-shots-and-chances/chapter.md) explains it. It's a sum and not a count, so it needs its own line. We also want Spain on the left. They came out second only because of the alphabet.

```python
stats = stats[["Spain", "England"]].astype(float)
stats.loc["Expected goals (xG)"] = shots.groupby("team.name")["shot.statsbomb_xg"].sum()
order = ["Expected goals (xG)", *rules.columns]
stats = stats.loc[order]
stats.round(2)
```

What you should see:

```text
team.name                    Spain  England
Expected goals (xG)           1.79     0.73
Shots                        16.00     9.00
Shots on target               6.00     3.00
Passes completed            518.00   254.00
Passes received in the box   17.00     8.00
Corners                      10.00     2.00
Pressures                   162.00   165.00
Fouls                        12.00     7.00
```

**What each line does**

- `stats[["Spain", "England"]]` puts the columns in the order we name them. `.astype(float)` lets the table hold decimals.
- `stats.loc["..."] = ...` adds a new row with that name.
- `*rules.columns` unpacks the seven names into the list, so xG comes first and the rest follow.

We have all eight rows. Now we can draw.

### Step 7. Draw it the obvious way first

**What and why.** Put two bars next to each other for every row. It goes wrong, and it's worth seeing how.

```python
fig, ax = new_chart("One axis for everything", "Euro 2024 final. Blue: Spain. Orange: England",
                    width=9, height=5)
ax.set_position([0.24, 0.2, 0.7, 0.6])

rows = range(len(stats))
ax.barh([row - 0.2 for row in rows], stats["Spain"], height=0.36, color=BLUE)
ax.barh([row + 0.2 for row in rows], stats["England"], height=0.36, color=ORANGE)

ax.set_yticks(rows, stats.index)
ax.invert_yaxis()
add_credit(fig)
```

![Side by side bars on one axis. The passes bars fill the chart and every other row is squashed against the left edge](../../images/ch12-step-one-axis.png)

**What the new lines do**

- `new_chart(...)` makes the empty chart. `fig` is the whole sheet of paper and `ax` is the part we draw on.
- `ax.set_position([0.24, 0.2, 0.7, 0.6])` leaves space on the left for the names. The order is left, bottom, width, height, and each number is a share of the paper.
- `rows` is the numbers 0 to 7, one for each row.
- `ax.barh` draws bars that lie on their side. We move Spain's up by 0.2 and England's down by 0.2, so they don't cover each other.
- `ax.set_yticks(rows, stats.index)` writes the names beside the bars.
- `ax.invert_yaxis()` puts the first row at the top.

Passes win. With 518 passes and 16 shots on one ruler, everything else is squashed flat. You can't even see the xG.

### Step 8. Give each row its own ruler

**What and why.** Nobody wants to compare passes with corners. A reader wants to compare **Spain with England**, one row at a time. So for each row we add the two teams together and ask what share each one had.

```python
share = stats.div(stats.sum(axis=1), axis=0)
share.round(2)
```

What you should see:

```text
team.name                   Spain  England
Expected goals (xG)          0.71     0.29
Shots                        0.64     0.36
Shots on target              0.67     0.33
Passes completed             0.67     0.33
Passes received in the box   0.68     0.32
Corners                      0.83     0.17
Pressures                    0.50     0.50
Fouls                        0.63     0.37
```

- `stats.sum(axis=1)` adds across each row. For shots that's 16 + 9 = 25.
- `.div(..., axis=0)` divides every row by its own total. Spain's 16 out of 25 is 0.64.

Read any row across, and it adds up to 1.

### Step 9. Grow the bars from the middle

**What and why.** Spain's bars will go to the left and England's to the right. The trick is small: a bar that goes left is a bar with a **negative** length.

```python
fig, ax = new_chart("Each row on its own ruler",
                    "Euro 2024 final. Bars show each team's share. Blue: Spain. Orange: England",
                    width=9, height=5)
ax.barh(rows, -share["Spain"], color=BLUE)
ax.barh(rows, share["England"], color=ORANGE)
ax.invert_yaxis()
add_credit(fig)
```

![Bars growing left and right from the middle, one pair for each row. Every row can now be read](../../images/ch12-step-middle.png)

- `-share["Spain"]` has a minus sign in front. That's all it takes to turn the bars round.

Now every row can be read, even xG. The names are missing, and so are the real numbers. That's the last step.

### Step 10. Finish it

**What and why.** Three things to add:

- **The names**, in a gap down the middle.
- **The real numbers**, at the ends. Without them nobody knows if it was 2 corners or 20.
- **Strong and soft colour.** The higher number in each row gets the strong one, so your eye finds it.

```python
gap = 0.36
fig, ax = new_chart("Spain had twice as many shots on target as England",
                    "Euro 2024 final, Spain 2-1 England", width=9.6, height=6.4)

for row, name in enumerate(stats.index):
    spain, england = stats.loc[name]
    digits = 2 if "xG" in name else 0
    ax.text(0, row, name, ha="center", va="center")

    ax.barh(row, -1, left=-gap, height=0.56, color=GREY_SOFT)
    ax.barh(row, -share.loc[name, "Spain"], left=-gap, height=0.56,
            color=BLUE if spain > england else BLUE_SOFT)
    ax.text(-gap - 1.03, row, f"{spain:.{digits}f}", ha="right", va="center",
            weight="semibold" if spain > england else "normal")

    ax.barh(row, 1, left=gap, height=0.56, color=GREY_SOFT)
    ax.barh(row, share.loc[name, "England"], left=gap, height=0.56,
            color=ORANGE if england > spain else ORANGE_SOFT)
    ax.text(gap + 1.03, row, f"{england:.{digits}f}", ha="left", va="center",
            weight="semibold" if england > spain else "normal")

ax.text(-gap - 0.5, -0.75, "Spain", ha="center", fontsize=12.5, weight="semibold")
ax.text(gap + 0.5, -0.75, "England", ha="center", fontsize=12.5, weight="semibold")
ax.set_xlim(-1.56, 1.56)
ax.set_ylim(len(stats) - 0.5, -1.1)
ax.axis("off")
fig.text(0.5, 0.1, "Bar length: a team's share of the two teams' total. Strong colour: the higher number",
         ha="center", fontsize=9.5, color=GREY)
add_credit(fig)
```

![Finished match stats bars for the Euro 2024 final. Spain have the higher number in seven of eight rows, including 6 shots on target to 3 and 518 completed passes to 254. England made 165 pressures to Spain's 162](../../images/ch12-step-match-stats.png)

**What the new lines do**

- `for row, name in enumerate(stats.index)` goes through the rows one at a time. It hands over the row's number and its name.
- `spain, england = stats.loc[name]` takes the two numbers in that row and gives each a name.
- `digits = 2 if "xG" in name else 0` means two decimals for xG and none for the rest. Nobody takes 16.00 shots.
- `ax.text(0, row, name, ha="center", va="center")` writes the name in the middle. `ha` and `va` say which part of the word sits on that point.
- `left=-gap` says where a bar begins. Spain's begin at -0.36 and England's at 0.36, which leaves room for the names.
- The first bar on each side is a pale grey one, always 1 long. It's the empty track, so you can see how much is missing.
- `BLUE if spain > england else BLUE_SOFT` picks the strong colour for the higher number.
- `f"{spain:.{digits}f}"` turns the number into text, with the decimals we chose.
- `ax.set_xlim` and `ax.set_ylim` say how much of the drawing to show. `ax.axis("off")` hides the numbers round the edge.

That's a finished chart, and you wrote every bar of it.

### How to read it

Look at the strong colour first. Spain have the higher number in seven of the eight rows. (One of those is fouls, so higher isn't always better.)

Then look for the row that breaks the pattern. It's pressures: 165 for England and 162 for Spain. Level, then?

Not really. Spain had the ball far more, so England had far more **chances** to press. Let's work it out. How many pressures did each team make for every 100 passes the other side tried?

```python
tried = passes.groupby("team.name").size()
print("Passes tried:", tried.to_dict())

for team, other in [("Spain", "England"), ("England", "Spain")]:
    rate = 100 * stats.loc["Pressures", team] / tried[other]
    print(f"{team}: {rate:.0f} pressures for every 100 {other} passes")
```

What you should see:

```text
Passes tried: {'England': 323, 'Spain': 592}
Spain: 50 pressures for every 100 England passes
England: 28 pressures for every 100 Spain passes
```

- `tried` counts every pass, good or bad.
- `for team, other in [...]` goes round twice: first Spain against England's passes, then the other way.
- The `rate` line divides pressures by the other side's passes and multiplies by 100.

Fifty against 28. The one row that looked even was one of the biggest differences in the match. That's why it pays to think about every row before you print it.

## Chart 2: the player comparison table

**The question:** Harry Kane scored 25 league goals in 2015/16. Jamie Vardy and Sergio Agüero scored 24 each. Did they have the same season?

### Step 1. Choose the players and find their matches

**What and why.** We need every league match these three could have played in. That means all the matches of Tottenham, Leicester and Manchester City.

```python
players = {"Harry Kane": "Harry Kane",
           "Jamie Vardy": "Jamie Vardy",
           "Sergio Leonel Agüero del Castillo": "Sergio Agüero"}
clubs = ["Tottenham Hotspur", "Leicester City", "Manchester City"]

matches = get("matches/2/27.json")
theirs = matches[matches["home_team.home_team_name"].isin(clubs)
                 | matches["away_team.away_team_name"].isin(clubs)]
print(len(theirs), "matches")
```

What you should see:

```text
108 matches
```

**What each line does**

- `players` is a list of pairs. On the left is the name as StatsBomb writes it, and on the right the name we want to print.
- `matches/2/27.json` is the match list for the 2015/16 Premier League. The 2 is the league and the 27 is the season.
- The `|` means "or". We keep a match if one of our clubs was at home **or** away.

Three clubs with 38 matches each would be 114. They played each other six times, so it's 108.

### Step 2. Collect what they did, and for how long

**What and why.** From each match we keep two things: the rows that belong to our three players, and the minutes they were on the pitch. This opens 108 files, so give it a few minutes.

```python
did, minutes = [], []
for match_id in theirs["match_id"]:
    events = get(f"events/{match_id}.json")
    did.append(events[events["player.name"].isin(players)])
    played = minutes_played(events)
    minutes.append(played[played["player.name"].isin(players)])

did = pd.concat(did, ignore_index=True).copy()
did["player"] = did["player.name"].map(players)

minutes = pd.concat(minutes)
minutes = minutes["minutes"].groupby(minutes["player.name"].map(players)).sum()
minutes.round()
```

What you should see:

```text
player.name
Harry Kane       3557.0
Jamie Vardy      3340.0
Sergio Agüero    2483.0
```

**What each line does**

- `did, minutes = [], []` makes two empty lists to fill.
- The loop opens one match at a time. `append` adds that match's rows to the end of a list.
- `minutes_played(events)` is the function from chapter 6. It gives the minutes for everyone in the match.
- `pd.concat` sticks all the small tables together into one.
- `.map(players)` looks up each long name and gives back the short one.
- The last two lines add up the minutes for each player.

There's the first surprise. Agüero played about 1,000 minutes fewer than Kane. That's eleven or twelve full matches.

### Step 3. Count the season

**What and why.** The same trick as in chart 1: one rule for each number, then add up the Trues.

We leave penalties out of most rows. A penalty is a very good chance that somebody else often won, and only one player in the team gets to take it.

```python
kind = did["type.name"]
x, y = did["location"].str[0], did["location"].str[1]
shot = (kind == "Shot") & (did["shot.type.name"] != "Penalty")
goal = did["shot.outcome.name"] == "Goal"

rules = pd.DataFrame({
    "goals": goal,
    "goals_no_pens": goal & shot,
    "shots": shot,
    "led_to_shot": did["pass.shot_assist"].eq(True) | did["pass.goal_assist"].eq(True),
    "dribbles": (kind == "Dribble") & (did["dribble.outcome.name"] == "Complete"),
    "received_in_box": ((kind == "Ball Receipt*") & did["ball_receipt.outcome.name"].isna()
                        & (x >= 102) & y.between(18, 62)),
    "pressures": kind == "Pressure",
})
totals = rules.groupby(did["player"]).sum()
totals["xg"] = did[shot].groupby("player")["shot.statsbomb_xg"].sum()
totals["minutes"] = minutes
totals = totals.loc[list(players.values())]
totals.round(1)
```

What you should see:

```text
               goals  goals_no_pens  shots  led_to_shot  dribbles  received_in_box  pressures    xg  minutes
player                                                                                                      
Harry Kane        25             20    153           40        56              108        491  17.7   3556.6
Jamie Vardy       24             19    112           41        39              106        493  17.6   3339.6
Sergio Agüero     24             20    113           26        64              105        278  13.8   2482.5
```

**What the new lines do**

- `!=` means "is not". So `shot` is every shot that isn't a penalty.
- `goal & shot` is a goal that didn't come from a penalty.
- `"led_to_shot"` counts passes that set up a shot. StatsBomb marks those `shot_assist`, or `goal_assist` if the shot went in, so we take either one.
- `.eq(True)` asks "is this True?" and treats an empty box as No.
- The last three lines add the xG and the minutes, and put the players in our order.

Check the first column: 25, 24 and 24. That matches what we said at the start.

### Step 4. Make it fair

**What and why.** Kane had about 1,000 minutes more to score in, so his totals should be higher. To compare them fairly we work out each number **per 90 minutes**, which is one full match.

```python
rates = totals.drop(columns=["goals", "minutes"]).div(totals["minutes"], axis=0) * 90

table = pd.DataFrame({
    "Goals, whole season": totals["goals"],
    "Goals without penalties": rates["goals_no_pens"],
    "Shots": rates["shots"],
    "Expected goals (xG)": rates["xg"],
    "xG of an average shot": totals["xg"] / totals["shots"],
    "Passes that led to a shot": rates["led_to_shot"],
    "Dribbles completed": rates["dribbles"],
    "Passes received in the box": rates["received_in_box"],
    "Pressures": rates["pressures"],
})
table.T.round(2)
```

What you should see:

```text
player                      Harry Kane  Jamie Vardy  Sergio Agüero
Goals, whole season              25.00        24.00          24.00
Goals without penalties           0.51         0.51           0.73
Shots                             3.87         3.02           4.10
Expected goals (xG)               0.45         0.47           0.50
xG of an average shot             0.12         0.16           0.12
Passes that led to a shot         1.01         1.10           0.94
Dribbles completed                1.42         1.05           2.32
Passes received in the box        2.73         2.86           3.81
Pressures                        12.42        13.29          10.08
```

**What each line does**

- The `rates` line leaves out two columns we don't want to divide, divides the rest by minutes, and multiplies by 90.
- `table` picks the rows we'll show and gives them names a reader will understand.
- One row is different. The xG of an average shot is xG divided by **shots**. Minutes have nothing to do with it.

All the facts are here already. But it's hard work to read. That's 27 numbers, all the same weight, and nothing tells your eye where to go.

### Step 5. Draw the words first

**What and why.** A table in a chart is only text in rows and columns. We use a loop inside a loop: go down the rows, and for each row go across the players.

```python
fig, ax = new_chart("A grid of words", "Premier League 2015/16", width=9.6, height=7.6)

for row, name in enumerate(table.columns):
    ax.text(-1.4, row, name, va="center")
    for place, player in enumerate(table.index):
        ax.text(place, row, f"{table.loc[player, name]:.2f}", va="center")

for place, player in enumerate(table.index):
    ax.text(place, -0.9, player, weight="semibold")

ax.set_xlim(-1.45, 2.9)
ax.set_ylim(len(table.columns) - 0.5, -1.2)
ax.axis("off")
add_credit(fig)
```

![A plain grid with nine rows of numbers for Kane, Vardy and Agüero, all printed the same way](../../images/ch12-step-grid.png)

**What the new lines do**

- The first loop writes the name of the row on the left, at -1.4.
- The loop inside it writes three numbers, at 0, 1 and 2.
- The second loop writes the players' names along the top.
- `ax.set_ylim` has the bigger number first, so row 0 is at the top.

It works, and it's dull. Can you find the best shooter in five seconds?

### Step 6. Help the eye

**What and why.** Three small changes do it:

- A **thin bar** under each number. Its length shows how close the number is to the highest in that row.
- The strong colour and heavier type for the **highest** in each row.
- Sensible decimals. Nobody scored 25.00 goals.

```python
under = [f"{club}, {played:,.0f} minutes" for club, played
         in zip(["Tottenham", "Leicester", "Man City"], totals["minutes"])]

fig, ax = new_chart(
    "Agüero scored almost as many as Kane and Vardy, in far fewer minutes",
    "Premier League 2015/16. For every 90 minutes, unless the line says otherwise. "
    "Shots and xG leave out penalties",
    width=9.85, height=8.3)

for place, player in enumerate(table.index):
    ax.text(place, -0.95, player, fontsize=12.5, weight="semibold", va="center")
    ax.text(place, -0.6, under[place], fontsize=9.5, color=GREY, va="center")

for row, name in enumerate(table.columns):
    values = table[name]
    digits = 0 if name.startswith("Goals, whole") else 1 if values.max() >= 10 else 2
    ax.plot([-1.42, 2.88], [row - 0.42, row - 0.42], color=LINE, linewidth=0.8)
    ax.text(-1.42, row, name, va="center")
    for place, value in enumerate(values):
        highest = value == values.max()
        ax.text(place, row - 0.1, f"{value:.{digits}f}", va="center", fontsize=11.5,
                weight="semibold" if highest else "normal")
        ax.barh(row + 0.2, 0.8, left=place, height=0.13, color=GREY_SOFT)
        ax.barh(row + 0.2, 0.8 * value / values.max(), left=place, height=0.13,
                color=BLUE if highest else BLUE_SOFT)

ax.set_xlim(-1.45, 2.9)
ax.set_ylim(len(table.columns) - 0.45, -1.2)
ax.axis("off")
fig.text(0.035, 0.075, "Compare the bars along one line only. Strong colour: the highest",
         fontsize=9.5, color=GREY)
add_credit(fig)
```

![Finished comparison table. Kane 25 goals, Vardy 24, Agüero 24. Without penalties and for every 90 minutes: 0.51, 0.51 and 0.73. Vardy's average shot was the best, at 0.16 xG](../../images/ch12-step-comparison.png)

**What the new lines do**

- `under` makes the small grey line below each name. `zip` walks through two lists together, so each club meets its own number of minutes. `{played:,.0f}` puts in the comma, as in 3,557.
- `values` is one row of the table: three numbers.
- The `digits` line reads like a sentence. No decimals for goals, one if the numbers reach 10, two for anything else.
- `ax.plot([...], [...])` draws the thin grey line between rows.
- `highest = value == values.max()` is True for the biggest number in the row.
- There are two `ax.barh` lines. The first draws a pale track, always 0.8 long. The second draws the bar on top, as a share of the highest.

### How to read it

Read along the lines and never down them. The bars in one line belong together. The bars in one column don't.

- **The first line** says the three had the same season. The second says they didn't. Without penalties, Agüero scored 0.73 goals every 90 minutes and the other two scored 0.51.
- **How did they get there?** Agüero shot the most. Vardy had the fewest shots and the best ones, worth 0.16 xG each. Kane shot almost as often as Agüero, from slightly poorer chances.
- **Was Agüero finishing better?** His xG was 0.50 and Vardy's 0.47, so their chances were nearly equal. Most of the gap comes from putting them away. One season isn't enough to say he always would.

And one warning. **Highest isn't always best.** Vardy made the most pressures. But Leicester made only 43% of the passes in their matches, and Tottenham and City made 57%. Vardy's team had less of the ball, so he had more to press. That number says as much about his team as about him.

## Change it to your team

You've built both by hand, so next time you can use the finished versions in [match_charts.py](https://github.com/HackrLife/football-data-visualisation-tutorial/blob/main/charts/match_charts.py). A match takes one line.

```python
from match_charts import match_stats_bars

match_stats_bars(3869685, "Argentina had twice as many shots as France",
                 "2022 World Cup final, 3-3 after extra time. Penalty shootout left out",
                 teams=["Argentina", "France"]);
```

![Match stats bars for the 2022 World Cup final between Argentina and France, drawn with the course file](../../images/ch12-step-your-match.png)

- `3869685` is the match number. Change it for any match in the free data.
- `teams=[...]` says who goes on the left.
- The `;` at the end only stops Colab from printing a line of text under the chart.

Players take a few more lines. Here are the centre-forwards of Watford and Everton that season. It opens another 76 matches, so it takes a minute or two.

```python
from match_charts import player_totals, per_90, comparison_table

totals = pd.concat([player_totals("Watford", matches), player_totals("Everton", matches)])
pair = totals.loc[["Odion Ighalo", "Romelu Lukaku"]]
rates = per_90(pair)
table = pd.DataFrame({
    "Goals without penalties": rates["goals_no_pens"],
    "Shots": rates["shots"],
    "xG of an average shot": pair["xg"] / pair["shots"],
    "Passes that led to a shot": rates["led_to_shot"],
    "Dribbles completed": rates["dribbles"],
})
under = [f"{club}, {played:,.0f} minutes" for club, played
         in zip(["Watford", "Everton"], pair["minutes"])]
comparison_table(table, "Lukaku set up more shots than Ighalo",
                 "Premier League 2015/16. For every 90 minutes, unless the line says otherwise. "
                 "Penalties left out", under=under);
```

![Comparison table for Odion Ighalo of Watford and Romelu Lukaku of Everton in the 2015/16 Premier League](../../images/ch12-step-your-players.png)

- `player_totals("Watford", matches)` does steps 1 to 3 for a whole team.
- `per_90(pair)` does step 4, and `comparison_table` does steps 5 and 6.

Pick your rows **before** you look at the numbers. If you choose them afterwards, you'll pick the ones that agree with you.

## If something looks wrong

| What you see | Why | The fix |
|---|---|---|
| `NameError: name 'stats' is not defined` | A box further up hasn't been run | Run the boxes from the top, in order |
| One huge bar and seven slivers | Different things on one axis | Turn each row into shares |
| No completed passes at all | You looked for the word "Complete" | `.isna()`, the empty box |
| 1 against 0 looks like a thrashing | It's a share of a tiny total | Always print the real numbers, or drop the row |
| Whoever played most wins every row | They're season totals | Work per 90, and print the minutes under the name |
| A substitute tops the table | Per 90 from a handful of minutes | Set a minimum, as in chapter 6 |
| Your numbers don't match another website | Companies define shots on target and dribbles in their own way | Say whose data it is, and never mix two in one chart |

You won't find possession in the first chart. The open data doesn't give a percentage, and there's more than one way to work it out. Completed passes do a similar job, and nobody has to guess what they mean.

## Practise it

Do these without looking back at the code for as long as you can.

1. Add a row for offsides to chart 1. Some are their own event, with the type `"Offside"`, and some are a pass with the outcome `"Pass Offside"`. Look for both. What does the bar look like when it's 1 against 0, and is that fair?
2. Take three rows out of chart 1. Is it better or worse?
3. Take the bars out of chart 2 by deleting the two `ax.barh` lines. How long does it take you to find the highest number in each row now?
4. Compare two players you argue about with a friend.

## The notebooks

1. **[Lesson](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/12-match-summary/lesson.ipynb).** Both charts, built a piece at a time. The second one opens 108 matches, so give it a few minutes.
2. **[Test](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/12-match-summary/test.ipynb).** Eight exercises that mark themselves: a World Cup final, then Messi, Suárez and Neymar.
3. **[Answers](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/12-match-summary/answers.ipynb).** Every exercise explained.

Before this: [chapter 11](../11-shots-and-chances/chapter.md). Next: [chapter 13](../13-passes-and-carries/chapter.md).

---

Data: [StatsBomb open data](https://github.com/statsbomb/open-data).

<img src="../../assets/statsbomb-logo.png" alt="Hudl StatsBomb" width="180">
