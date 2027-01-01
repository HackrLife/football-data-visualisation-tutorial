# How to map defending and pressing in football with Python

Chapter 16 of 33 in the free [football data course](../../README.md). You can also [read it on barcafutbol.com](https://www.barcafutbol.com/analytics-course-16-defending/).

[![Open the lesson in Colab](https://img.shields.io/badge/Open%20in%20Colab-Lesson-F47230?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/16-defending/lesson.ipynb)
[![Open the test in Colab](https://img.shields.io/badge/Open%20in%20Colab-Test-257DE0?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/16-defending/test.ipynb)
[![Open the answers in Colab](https://img.shields.io/badge/Open%20in%20Colab-Answers-00B894?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/16-defending/answers.ipynb)

Two right-backs played the whole 2023 Women's World Cup final, one for each side. Ona Batlle of Spain made 24 defensive actions and Lucy Bronze of England made 21. On paper they had much the same night.

On a pitch they didn't. Just over half of Bronze's were in Spain's half. Only five of Batlle's were in England's.

So far in this course we've followed the ball. Now we follow the people who don't have it. That's harder, because good defending often leaves nothing to write down. A defender who stands in the right place may never have to tackle anyone. What we can draw is the work that did leave a mark.

You'll build three charts:

1. A [defensive actions map](#chart-1-the-defensive-actions-map): where a player tackled, blocked, cleared and picked up the ball
2. A [pressure map](#chart-2-the-pressure-map): where a team went after the player with the ball
3. A [high regains map](#chart-3-counterpressing-and-high-regains): where a team got the ball back near the other goal, and how often it was quick

Each chart is built in small steps. Every step has the same four parts: what we're doing and why, the code, what the new lines mean, and what you should see when you run it.

## Before you start

**How to follow along.** You need Google Colab, a free page that runs Python in your browser. [Open an empty notebook](https://colab.research.google.com/#create=true), copy the first grey box from this page into it, and press the play button beside it. The answer appears underneath. Then add a new box for the next piece of code. Go from top to bottom, because later boxes use what the earlier ones made.

If you'd rather not copy anything, press **Open in Colab** above. That notebook is this same page, with the code already in place.

**What you should know already.** [Chapter 11](../11-shots-and-chances/chapter.md) puts dots on a pitch, and [chapter 15](../15-heatmaps-zones/chapter.md) cuts a pitch into zones. We use both here.

### Eight words you need

| Word | What it means here |
|---|---|
| **Tackle** | Going for the ball at an opponent's feet. It counts even when the opponent keeps the ball |
| **Interception** | Stepping into the path of a pass |
| **Recovery** | Picking up a ball that nobody had |
| **Block** | Getting in the way of a ball that an opponent has just hit |
| **Clearance** | Getting the ball away from danger, without aiming for a teammate |
| **Pressure** | Closing down an opponent who is receiving, carrying or passing the ball |
| **Counterpress** | A pressing action within five seconds of losing the ball in open play |
| **High regain** | Our own term for this chapter: getting the ball back in the other team's half |

All but the last are StatsBomb's ideas, put in my words. Their own wording is in [the guide that comes with the data](https://github.com/statsbomb/open-data/tree/master/doc).

### Which chart answers which question?

| Chart | The question it answers | Leave it out when |
|---|---|---|
| **Defensive actions map** | Where does a player defend, and how? | You want to know who the better defender is. More actions doesn't mean better |
| **Pressure map** | Where does a team go after the ball? | You don't know how much of the ball the opponents had. Look that up first |
| **High regains map** | Does a team win the ball back close to goal? | You only have a few. Then write a sentence |

### Get the tools ready

**What and why.** We fetch three small files made for this course, then tell Python which parts of them we want. You do this once, at the top of the notebook.

```python
import urllib.request
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap

COURSE = "https://raw.githubusercontent.com/HackrLife/football-data-visualisation-tutorial/main/"
for file in ["charts/course_style.py", "charts/course_data.py", "charts/defending.py"]:
    urllib.request.urlretrieve(COURSE + file, file.split("/")[-1])

from course_style import new_chart, add_credit, draw_pitch, INK, GREY, BLUE, ORANGE, GREEN
from course_data import get

print("Ready.")
```

What you should see:

```text
Ready.
```

**What each part does**

- `pandas` handles tables and `numpy` handles grids of numbers.
- `LinearSegmentedColormap` makes a colour scale that runs from one colour to another.
- The `for` loop goes round three times and downloads one file each time.
- The words in capitals are colours. `get` opens a StatsBomb file as a table.

## Chart 1: the defensive actions map

**The question:** Batlle and Bronze had the same position and the same number of minutes. Did they defend in the same places?

### Step 1. Find out what StatsBomb calls things

**What and why.** We want five kinds of action. Before looking for them, let's see what names are in the file.

```python
events = get("events/3906390.json")
names = ["Duel", "Interception", "Ball Recovery", "Block", "Clearance"]

print(events[events["type.name"].isin(names)]["type.name"].value_counts())
print(events["duel.type.name"].value_counts())
```

What you should see:

```text
type.name
Ball Recovery    125
Duel              84
Clearance         54
Block             44
Interception      15
Name: count, dtype: int64
duel.type.name
Tackle         44
Aerial Lost    40
Name: count, dtype: int64
```

**What each line does**

- `3906390` is the number of the 2023 final, Spain 1-0 England.
- `.isin(names)` keeps the rows whose type is in our list.
- `value_counts()` counts how often each word appears.

There's no "Tackle" in the first list. Tackles are inside `Duel`, and the second list shows what else is in there: `Aerial Lost`, a header that somebody lost. If you took every duel for a tackle, you'd nearly double the number. Headers get a chart of their own in the next chapter.

### Step 2. Give every action one name

**What and why.** We make one column, `kind`, that says "Tackle" where the file says "Duel" and then "Tackle". Everything else keeps its name.

```python
KINDS = {"Tackle": "won it", "Interception": "won it", "Ball Recovery": "loose ball",
         "Block": "in the way", "Clearance": "in the way"}

kind = events["type.name"].where(events["type.name"] != "Duel", events["duel.type.name"])
wanted = events[kind.isin(KINDS)]
actions = pd.DataFrame({
    "player": wanted["player.name"], "minute": wanted["minute"] + 1,
    "x": wanted["location"].str[0], "y": wanted["location"].str[1],
    "kind": kind[wanted.index], "group": kind[wanted.index].map(KINDS)})
actions.head()
```

What you should see:

```text
                              player  minute     x     y           kind       group
22  María Francesca Caldentey Oliver       1  43.0   3.8  Ball Recovery  loose ball
26                   Georgia Stanway       1  77.1  75.0         Tackle      won it
28              Olga  Carmona García       1  38.9   3.2      Clearance  in the way
30                     Millie Bright       1  44.4  76.8      Clearance  in the way
39                   Georgia Stanway       1  50.5  76.8  Ball Recovery  loose ball
```

**What each line does**

- `.where(a, b)` means "keep the name if it isn't Duel, otherwise use the type of duel".
- `KINDS` also sorts the five kinds into three groups. Five sorts of mark on one pitch is too many to remember. Three is fine.
- `kind[wanted.index]` takes the names of the rows we kept.
- `.map(KINDS)` looks up each name and writes down its group.

### Step 3. Mark the ones that didn't work

**What and why.** A tackle is in the file even when the opponent keeps the ball. We want to see those, and we don't want them to look like wins.

```python
LOST = ["Lost", "Lost In Play", "Lost Out"]

print(events["duel.outcome.name"].value_counts())
lost = (events["duel.outcome.name"].isin(LOST) | events["interception.outcome.name"].isin(LOST)
        | events["ball_recovery.recovery_failure"].eq(True))
actions["worked"] = ~lost
pd.crosstab(actions["kind"], actions["worked"])
```

What you should see:

```text
duel.outcome.name
Success In Play    14
Won                12
Lost In Play        9
Lost Out            8
Success Out         1
Name: count, dtype: int64
worked         False  True 
kind                       
Ball Recovery     14    111
Block              0     44
Clearance          0     54
Interception       5     10
Tackle            17     27
```

**What each line does**

- `Lost In Play` means the ball went to an opponent. `Lost Out` means it went out, and the throw or corner was theirs.
- `recovery_failure` is `True` when someone went for a loose ball and didn't keep it.
- `|` means "or", and `~` means "not". So `worked` is True for everything that isn't lost.
- `pd.crosstab` counts every pair: each kind down the side, False and True across the top.

Blocks and clearances are all True. The file has no lost ones, because a block that misses isn't a block.

### Step 4. Compare the two players

**What and why.** Numbers first. We count all their actions, and then how many were past the halfway line.

```python
backs = ["Ona Batlle Pascual", "Lucy Bronze"]
both = actions[actions["player"].isin(backs)].copy()
both["far_half"] = both["x"] >= 60

print(both.groupby("player").agg(actions=("x", "size"), far_half=("far_half", "sum")))
pd.crosstab(both["player"], both["kind"])
```

What you should see:

```text
                    actions  far_half
player                               
Lucy Bronze              21        11
Ona Batlle Pascual       24         5
kind                Ball Recovery  Block  Clearance  Interception  Tackle
player                                                                   
Lucy Bronze                     7      3          4             2       5
Ona Batlle Pascual              4      5          9             3       3
```

**What each line does**

- Everybody's positions are measured as if their team attacks from left to right. So `x >= 60` is the opponents' half for both of them.
- `.agg(...)` makes two columns: `size` counts the rows and `sum` counts the Trues.

Five out of 24 for Batlle, and 11 out of 21 for Bronze. Batlle also has nine clearances against Bronze's four.

### Step 5. Draw one player

**What and why.** Start with plain dots, to see if the places make sense. A right-back should be along the bottom edge of the page.

```python
batlle = actions[actions["player"] == "Ona Batlle Pascual"]

fig, ax = new_chart(
    "The places are right, but what did she do there?",
    "Ona Batlle's defensive actions, 2023 World Cup final. Spain attack to the right",
    width=9, height=6.6)
draw_pitch(ax)
ax.scatter(batlle["x"], batlle["y"], s=85, color=BLUE, edgecolor=INK, zorder=4)
add_credit(fig)
```

![Ona Batlle's 24 defensive actions as plain blue dots, most of them near her own goal or along the right touchline](../../images/ch16-step-plain.png)

**What the new lines do**

- `draw_pitch(ax)` draws the pitch, 120 long and 80 wide, with y counted from the top. That's why the right side of the team is at the bottom.
- `zorder=4` puts the dots on top of the lines.

There's a bunch of dots in front of her own goal. But a tackle there and a clearance there are very different things, and here they look the same.

### Step 6. Give each group its own shape, and put the two side by side

**What and why.** Every group gets a shape as well as a colour, so the map still works in black and white, or for someone who can't tell orange from green. Lost ones are empty.

```python
LOOKS = {"won it": ("o", BLUE, "tackle or interception"),
         "loose ball": ("s", GREEN, "recovery"),
         "in the way": ("^", ORANGE, "block or clearance")}
people = [("Ona Batlle Pascual", "Ona Batlle, Spain"), ("Lucy Bronze", "Lucy Bronze, England")]

fig, ax = new_chart(
    "Bronze did half of her defending in Spain's half. Batlle did a fifth of hers in England's",
    "Defensive actions, 2023 World Cup final. Each team attacks to the right",
    width=12.6, height=6.2)
ax.remove()

for place, (name, words) in enumerate(people):
    left = 0.02 + place * 0.49
    ax = fig.add_axes([left, 0.15, 0.47, 0.57])
    draw_pitch(ax)
    hers = actions[actions["player"] == name]
    for group, (shape, colour, label) in LOOKS.items():
        some = hers[hers["group"] == group]
        good, bad = some[some["worked"]], some[~some["worked"]]
        ax.scatter(good["x"], good["y"], s=85, marker=shape, color=colour, edgecolor=INK,
                   linewidth=0.8, zorder=4, label=label)
        ax.scatter(bad["x"], bad["y"], s=85, marker=shape, color="white", edgecolor=colour,
                   linewidth=1.8, zorder=4)
    fig.text(left + 0.012, 0.77, words, fontsize=12.5, weight="semibold")
    fig.text(left + 0.012, 0.728, f"{len(hers)} actions, {(hers['x'] >= 60).sum()} in the opponents' half",
             color=GREY)

ax.scatter([], [], s=85, color="white", edgecolor=GREY, linewidth=1.8, label="empty: didn't win the ball")
fig.legend(*ax.get_legend_handles_labels(), loc="center", bbox_to_anchor=(0.5, 0.116), ncol=4,
           frameon=False, labelcolor=GREY)
add_credit(fig)
```

![Two pitches. Batlle made 24 defensive actions, 5 in the opponents' half. Bronze made 21, 11 in the opponents' half](../../images/ch16-step-defensive-map.png)

**What the new lines do**

- `LOOKS` keeps the shape, the colour and the words for each group in one place. `"o"` is a circle, `"s"` a square and `"^"` a triangle.
- `label=label` gives the mark a name, and `fig.legend` turns the names into the row at the bottom.
- `ax.scatter([], [], ...)` draws nothing on the pitch. It's there so that the empty circle gets a line in the legend.

### How to read it

Look at the left end of each pitch first. Both have a bunch of orange triangles in front of goal. When the ball comes into the box, a right-back has to help there, however far forward she plays the rest of the time.

Then look past the halfway line. Bronze has eleven marks there and Batlle has five. Four of Bronze's are empty circles: she went for the ball high up the pitch and didn't get it.

Is that good or bad? The map can't say. Winning the ball up there puts you close to goal. Missing it leaves grass behind you. And some of it isn't her choice: Spain had more of the ball, so there was more defending to do.

The map also leaves something out. Spain's goal, in the 29th minute, started when Bronze ran inside with the ball and her pass was cut out. She isn't on this map for that, because losing the ball isn't a defensive action.

## Chart 2: the pressure map

**The question:** In the Euro 2024 final, both teams pressed about as often. Did they do it in the same places?

Most pressing leaves no tackle behind. The striker runs at a centre-back, and the centre-back gets rid of it. StatsBomb writes those runs down as well, as an event called **pressure**.

### Step 1. Get the pressures

**What and why.** We take all of them from Spain 2-1 England and look at a few.

```python
final = get("events/3943043.json")
final["x"], final["y"] = final["location"].str[0], final["location"].str[1]
pressures = final[final["type.name"] == "Pressure"]

print(pressures["team.name"].value_counts())
pressures[["minute", "team.name", "player.name", "x", "y", "duration"]].head()
```

What you should see:

```text
team.name
England    165
Spain      162
Name: count, dtype: int64
    minute team.name            player.name     x     y  duration
15       0   England        Jude Bellingham  94.7   4.1  0.543418
17       0   England            Declan Rice  69.9  11.6  0.292470
28       0   England        Jude Bellingham  49.4   3.0  0.579432
37       1     Spain  Daniel Carvajal Ramos  64.9  78.1  0.703242
40       1   England        Jude Bellingham  53.0   1.8  0.287244
```

**What each line does**

- `location` is a pair of numbers. `.str[0]` takes the first and `.str[1]` the second.
- `duration` is how many seconds it lasted.
- The player and the team are the ones who **press**, and not the ones with the ball.

England 165, Spain 162. There's nothing between them.

### Step 2. Check which way round it is

**What and why.** This is where pressure maps go wrong. Is `x` measured for the team that presses, or for the team with the ball? If you guess wrong, your map is upside down and looks perfectly normal. So we test it: strikers should press near the other goal, and centre-backs near their own.

```python
pressures.groupby("position.name")["x"].agg(["size", "mean"]).sort_values("mean").round(1)
```

What you should see:

```text
                           size  mean
position.name                        
Left Center Back             13  28.5
Left Back                    25  43.7
Right Back                   30  47.9
Right Center Back            10  49.1
Right Defensive Midfield     38  50.4
Left Wing                    47  57.4
Left Defensive Midfield      31  58.1
Right Wing                   37  62.6
Center Attacking Midfield    55  66.9
Center Forward               41  77.1
```

**What this line does**

- It puts the pressures into groups by position, then counts them and finds the average x for each.

The left centre-backs are at the top with the lowest number, and the centre-forwards are at the bottom with the highest. (The right centre-backs look high, but that's only ten pressures.) So `x` is measured for the team that presses. Big numbers mean they pressed high up the pitch.

### Step 3. Ask how much there was to press

**What and why.** You can only press a team that has the ball. We divide each team's pressures by the number of passes the **other** team made.

```python
passes = final[final["type.name"] == "Pass"]["team.name"].value_counts()
count = pressures["team.name"].value_counts()

for team, other in [("Spain", "England"), ("England", "Spain")]:
    print(f"{team}: {count[team]} pressures against {passes[other]} passes, {100 * count[team] / passes[other]:.0f} for every 100")
```

What you should see:

```text
Spain: 162 pressures against 323 passes, 50 for every 100
England: 165 pressures against 592 passes, 28 for every 100
```

**What each line does**

- `passes["England"]` is how many passes England played. It goes with Spain's pressures.
- `:.0f` rounds to a whole number.

That changes the story. England made 323 passes and Spain made 592. So Spain pressed nearly twice as often for each pass they faced. The plain count hid that completely.

### Step 4. Count them in zones

**What and why.** With 160 dots on a pitch you can't see where the crowd is. We cut it into squares, as in chapter 15. There are fewer events this time, so we need fewer, bigger zones: six columns and three rows.

```python
ACROSS, DOWN = np.linspace(0, 120, 7), np.linspace(0, 80, 4)

def zone_counts(table):
    counts, _, _ = np.histogram2d(table["y"], table["x"], bins=[DOWN, ACROSS])
    return counts

for team, table in pressures.groupby("team.name"):
    print(team)
    print(zone_counts(table).astype(int))
```

What you should see:

```text
England
[[12  9 16 11 15  4]
 [ 4 13  8  8  2  6]
 [ 5 11 15 17  7  2]]
Spain
[[11 11  7  8 15  4]
 [ 3 12  7  8 10 11]
 [ 6 10 10 13 13  3]]
```

**What each line does**

- `np.linspace(0, 120, 7)` gives seven edges, which make six columns. Four edges make three rows.
- `histogram2d` drops each pressure into its zone and counts. The rows come first, so y goes first.
- `.astype(int)` shows 11 instead of 11.0.

**Check it by hand.** Add up Spain's top row and you should get 56. All 18 zones together make 162.

### Step 5. Draw both

**What and why.** Colour shows the shape and the number lets you check it. Both pitches use the same colour scale, so the same blue means the same count.

```python
BLUES = LinearSegmentedColormap.from_list("blues", ["white", "#BBD7F7", "#6FAEF0"])
teams = {team: pressures[pressures["team.name"] == team] for team in ["Spain", "England"]}
top = max(zone_counts(table).max() for table in teams.values())

fig, ax = new_chart(
    "More than half of Spain's pressing was in England's half",
    "Where each team put pressure on the ball, Euro 2024 final. Both attack to the right",
    width=12.6, height=6.2)
ax.remove()

for place, (team, table) in enumerate(teams.items()):
    left = 0.02 + place * 0.49
    ax = fig.add_axes([left, 0.15, 0.47, 0.57])
    draw_pitch(ax, colour="#9AA2AE")
    counts = zone_counts(table)
    ax.pcolormesh(ACROSS, DOWN, counts, cmap=BLUES, vmin=0, vmax=top, edgecolor="white", linewidth=1.5, zorder=0)
    for row in range(3):
        for column in range(6):
            ax.text(ACROSS[column] + 10, DOWN[row] + 40 / 3, f"{counts[row, column]:.0f}",
                    ha="center", va="center", fontsize=11, zorder=4,
                    bbox=dict(boxstyle="round,pad=0.15", color="white", alpha=0.6, linewidth=0))
    fig.text(left + 0.012, 0.77, team, fontsize=12.5, weight="semibold")
    fig.text(left + 0.012, 0.728, f"{len(table)} pressures, {(table['x'] >= 60).sum()} in the other half",
             color=GREY)

fig.text(0.5, 0.115, "The number is how many times they pressed in that zone", ha="center", color=GREY)
add_credit(fig)
```

![Two pitches in 18 zones. Spain pressed 162 times, 85 of them in England's half. England pressed 165 times, 72 in Spain's half](../../images/ch16-step-pressure-map.png)

**What the new lines do**

- `pcolormesh` colours the zones. `vmin=0, vmax=top` fixes both ends of the scale.
- `ACROSS[column] + 10` and `DOWN[row] + 40 / 3` are the middle of a zone. Each one is 20 yards long and nearly 27 wide.
- `bbox` puts a pale patch behind the number so that the pitch lines don't cross it.

### How to read it

Look at the last two columns on the right of each pitch, the final third. Spain pressed there 56 times and England 36. The widest gap is in the middle, just outside the penalty area and in it: Spain 10 and 11, England 2 and 6. Spain went after England where England begin their attacks. England's busiest zones are wide, and close to the halfway line.

A pressure map tells you where a team chose to work, or was made to. It doesn't tell you if it worked. Eleven pressures close to goal could be eleven good chases or one striker running about on his own. That's why we need the third chart.

If you've read about pressing before, you may have met PPDA, which counts the passes a team allows before it acts. It's the same idea as step 3, turned round. Chapter 29 builds it properly.

## Chart 3: counterpressing and high regains

**The question:** When Spain and England lost the ball in that final, who got it back quickly, and where?

A team that has just won the ball is often out of shape for a moment. Players are still running the other way. Counterpressing means going after the ball in that moment and not dropping back.

### Step 1. Find the counterpress mark

**What and why.** StatsBomb puts a `counterpress` mark on an action when it comes within five seconds of losing the ball in open play. Let's see which actions have one.

```python
counter = final[final["counterpress"].eq(True)]
counter.groupby(["team.name", "type.name"]).size().unstack(fill_value=0)
```

What you should see:

```text
type.name  Block  Dribbled Past  Duel  Foul Committed  Interception  Pressure
team.name                                                                    
England        3              2    10               0             1        25
Spain          6              2    11               1             1        32
```

**What each line does**

- `.eq(True)` is needed because the column is empty for most rows.
- `groupby` with two names counts every pair, and `unstack` lays them out as a table. `fill_value=0` writes 0 where there was nothing.

Most of them are pressures, but not all. Tackles, blocks and interceptions can be part of a counterpress too. Spain have 53 and England 41.

### Step 2. Collect every ball won

**What and why.** Now the results. We want the moments when a player won the ball or picked it up, and only the ones that worked.

```python
WON = ["Won", "Success", "Success In Play", "Success Out"]

tackle = final["duel.type.name"].eq("Tackle") & final["duel.outcome.name"].isin(WON)
cut_out = final["type.name"].eq("Interception") & final["interception.outcome.name"].isin(WON)
picked_up = final["type.name"].eq("Ball Recovery") & ~final["ball_recovery.recovery_failure"].eq(True)

high = final[(tackle | cut_out | picked_up) & (final["x"] >= 60)].copy()
print(high["team.name"].value_counts())
high["type.name"].value_counts()
```

What you should see:

```text
team.name
Spain      24
England    22
Name: count, dtype: int64
type.name
Ball Recovery    34
Duel             11
Interception      1
```

**What each line does**

- The three lines in the middle make True and False columns, one for each way of getting the ball.
- `(tackle | cut_out | picked_up)` is True if any of the three is.
- `final["x"] >= 60` keeps the other team's half. That's what we call high.

Spain 24, England 22. Almost the same again. Notice that most of them are recoveries, a loose ball that somebody got to first.

### Step 3. Was it quick?

**What and why.** For each of these, we look back five seconds. Did a teammate counterpress in that time? If so, the press and the win belong together.

```python
final["clock"] = final["minute"] * 60 + final["second"]
counter = final[final["counterpress"].eq(True)]

def after_counterpress(win):
    same = counter[(counter["team.name"] == win["team.name"]) & (counter["period"] == win["period"])]
    seconds_before = final["clock"][win.name] - same["clock"]
    return seconds_before.between(0, 5).any()

high["quick"] = high.apply(after_counterpress, axis=1)
high.groupby("team.name")["quick"].agg(["size", "sum", "mean"]).round(2)
```

What you should see:

```text
           size  sum  mean
team.name                 
England      22    6  0.27
Spain        24   12  0.50
```

**What each line does**

- `clock` turns minutes and seconds into one number, so that we can take one away from another.
- `same` keeps counterpress actions by the same team in the same half. Without the half, the last minutes of one could match the first minutes of the next, because the clock starts again at 45.
- `win.name` is the row number of the win. We use it to find its clock.
- `.between(0, 5).any()` asks "was at least one of them between 0 and 5 seconds earlier?"
- `high.apply(..., axis=1)` does this for one row after another.

There's the difference. Half of Spain's came right after a counterpress, 12 of 24. For England it was 6 of 22.

### Step 4. Look at the list before you draw it

**What and why.** A rule you wrote yourself needs checking. Read the quick ones, and see if they're what you meant.

```python
high[high["quick"]][["minute", "second", "team.name", "player.name", "type.name", "x"]]
```

What you should see:

```text
      minute  second team.name                  player.name      type.name     x
39         1       1     Spain        Daniel Carvajal Ramos           Duel  63.5
74         1      39     Spain        Daniel Carvajal Ramos           Duel  69.0
217        5       0     Spain  Lamine Yamal Nasraoui Ebana           Duel  87.3
739       19      29     Spain         Daniel Olmo Carvajal           Duel  63.9
888       22      54     Spain         Daniel Olmo Carvajal   Interception  93.0
915       24       9   England                Kobbie Mainoo           Duel  83.4
1270      35       7     Spain         Daniel Olmo Carvajal  Ball Recovery  75.3
1388      37      40     Spain             Fabián Ruiz Peña           Duel  85.7
1655      44       0   England              Jude Bellingham           Duel  92.2
1871      49      20   England                Kobbie Mainoo           Duel  62.5
2081      54      10     Spain        Daniel Carvajal Ramos  Ball Recovery  78.4
2546      68       4     Spain       Mikel Oyarzabal Ugarte           Duel  85.7
2547      68       4     Spain             Fabián Ruiz Peña  Ball Recovery  82.0
2614      70      26   England                  Cole Palmer           Duel  94.5
2615      70      28   England                  Bukayo Saka  Ball Recovery  89.2
2749      74       3   England              Jude Bellingham  Ball Recovery  71.5
2987      81       1     Spain      Martín Zubimendi Ibáñez           Duel  62.9
2988      81       2     Spain    Nicholas Williams Arthuer  Ball Recovery  67.3
```

**What this line does**

- It keeps the quick ones. They're already in the order they happened.

Find minute 68. Mikel Oyarzabal wins a tackle and Fabián Ruiz picks up the ball, in the same second. That's one piece of play and we've counted two. Nearly the same thing happens for Spain in minute 81 and for England in minute 70. I've left them in, because both players did something. But don't read 12 as twelve separate attacks.

### Step 5. Draw it

**What and why.** Blue for the quick ones and an empty orange circle for the rest. The small grey dots are all the counterpress actions, so you can see the effort as well as the reward.

```python
fig, ax = new_chart(
    "Half of Spain's high regains came right after a counterpress",
    "Balls won or picked up in the other half, Euro 2024 final. Both teams attack to the right",
    width=12.6, height=6.2)
ax.remove()

for place, team in enumerate(["Spain", "England"]):
    left = 0.02 + place * 0.49
    ax = fig.add_axes([left, 0.15, 0.47, 0.57])
    draw_pitch(ax)
    effort = counter[counter["team.name"] == team]
    ours = high[high["team.name"] == team]
    quick, other = ours[ours["quick"]], ours[~ours["quick"]]
    ax.scatter(quick["x"], quick["y"], s=95, color=BLUE, edgecolor=INK, linewidth=0.9, zorder=4,
               label="high regain, right after a counterpress")
    ax.scatter(other["x"], other["y"], s=95, color="white", edgecolor=ORANGE, linewidth=1.8, zorder=4,
               label="any other high regain")
    ax.scatter(effort["x"], effort["y"], s=26, color="#C5CAD2", zorder=2, label="counterpress action")
    fig.text(left + 0.012, 0.77, team, fontsize=12.5, weight="semibold")
    fig.text(left + 0.012, 0.728,
             f"{len(ours)} high regains, {len(quick)} within 5 seconds of a counterpress", color=GREY)

fig.legend(*ax.get_legend_handles_labels(), loc="center", bbox_to_anchor=(0.5, 0.116), ncol=3,
           frameon=False, labelcolor=GREY)
add_credit(fig)
```

![Two pitches. Spain had 24 high regains, 12 right after a counterpress. England had 22, and 6 right after one](../../images/ch16-step-high-regains.png)

You've met all of these lines already. The grey dots have a lower `zorder`, so they sit under the circles.

### How to read it

Look at the blue dots on Spain's side. Seven of the twelve are close to a touchline. That's a good place to counterpress, because the player with the ball can only go one way.

Now the orange circles. They aren't bad. A striker who gets to a loose ball in the box has done very well. They just didn't come from a counterpress. Seven of Spain's twelve came in a spell of play that began with a corner or a throw-in, when the other half was full of players anyway.

One match is a small sample, and 12 against 6 could look different next week. It also isn't proof that the counterpress **caused** the win. It came first, and within five seconds. That's all we know.

## Change it to your team

You've now built all three by hand. Next time you don't need to. The same charts are in the course file [defending.py](https://github.com/HackrLife/football-data-visualisation-tutorial/blob/main/charts/defending.py). Here's the third one for the women's final from chart 1.

```python
from defending import regain_map

regain_map(3906390, "Spain got the ball back 36 times in England's half. England managed 23 in Spain's",
           "Balls won or picked up, 2023 World Cup final. Both teams attack to the right");
```

![High regains in the 2023 Women's World Cup final. Spain 36, 14 after a counterpress. England 23, 7 after a counterpress](../../images/ch16-step-your-match.png)

- `3906390` is the match number. [Chapter 3](../03-getting-data/chapter.md) shows how to find the number of any match.
- The next line is your title. Look at the chart **before** you write it.
- The `;` at the end only stops Colab from printing a line of text under the chart.

The other two work in the same way.

```python
from defending import defensive_map, pressure_map

defensive_map(3943043, ["Marc Cucurella Saseta", "Kyle Walker"], "Your title")
pressure_map(3906390, "Your title")
```

## If something looks wrong

| What you see | Why | The fix |
|---|---|---|
| Far too many tackles | You counted every `Duel`, with the lost headers | Keep `duel.type.name` equal to `"Tackle"` |
| Strikers pressing near their own goal | You turned the pitch round for the pressing team | Don't. Every event is already measured for the player who did it |
| `KeyError: 'counterpress'` | No action in that match had the mark, so the column isn't there | Use `regain_map` from the course file, which allows for that |
| No counterpresses at all | `== True` on an empty column, or a spelling slip | `.eq(True)` |
| Regains matched across half-time | The clock starts again at 45 | Compare the `period` too |
| Your recovery count doesn't match another website | Everyone has their own rule | Say it's StatsBomb's |

## Practise it

Do these without looking back at the code for as long as you can.

1. Draw chart 1 for the two left-backs of the Euro 2024 final, Marc Cucurella and Luke Shaw. Who defended further up? Write the title last.
2. Make chart 2 for one half of the match at a time. Did England press higher once they were behind?
3. In chart 3, change five seconds to ten. How many more count as quick? Would you still call them quick?
4. Pick a defender you rate. Draw the map, then write down one thing they do well that it can't show.

## The notebooks

1. **[Lesson](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/16-defending/lesson.ipynb).** All three charts, built a piece at a time from two finals.
2. **[Test](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/16-defending/test.ipynb).** Eight exercises that mark themselves, from the 2022 World Cup final.
3. **[Answers](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/16-defending/answers.ipynb).** Every exercise explained.

Before this: [chapter 15](../15-heatmaps-zones/chapter.md). Next: [chapter 17](../17-duels/chapter.md).

---

Data: [StatsBomb open data](https://github.com/statsbomb/open-data).

<img src="../../assets/statsbomb-logo.png" alt="Hudl StatsBomb" width="180">
