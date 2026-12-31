# How to make a pass map and a carry map in Python

Chapter 13 of 33 in the free [football data course](../../README.md). You can also [read it on barcafutbol.com](https://www.barcafutbol.com/analytics-course-13-passes-and-carries/).

[![Open the lesson in Colab](https://img.shields.io/badge/Open%20in%20Colab-Lesson-F47230?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/13-passes-and-carries/lesson.ipynb)
[![Open the test in Colab](https://img.shields.io/badge/Open%20in%20Colab-Test-257DE0?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/13-passes-and-carries/test.ipynb)
[![Open the answers in Colab](https://img.shields.io/badge/Open%20in%20Colab-Answers-00B894?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/13-passes-and-carries/answers.ipynb)

Four minutes from the end of the Euro 2024 final, Marc Cucurella passed the ball across England's penalty area and Mikel Oyarzabal scored. Spain won 2-1. How many other passes had Cucurella played into that penalty area? None. You're about to draw the map that shows it.

By the end of this page you'll have built three charts:

1. A [pass map](#chart-1-the-pass-map): where one player passed the ball
2. A [map of passes into the box](#chart-2-passes-into-the-box): who gets the ball into the penalty area, and from where
3. A [carry map](#chart-3-the-carry-map): where a player ran with the ball

Each chart is built in small steps. Every step has the same four parts: what we're doing and why, the code, what the new lines mean, and what you should see when you run it.

## Before you start

**How to follow along.** You need Google Colab, a free page that runs Python in your browser. [Open an empty notebook](https://colab.research.google.com/#create=true), copy the first grey box from this page into it, and press the play button beside it. The answer appears underneath. Then add a new box for the next piece of code. Go from top to bottom, because later boxes use what the earlier ones made.

If you'd rather not copy anything, press **Open in Colab** above. That notebook is this same page, with the code already in place.

**What you should know already.** [Chapter 11](../11-shots-and-chances/chapter.md) puts dots on a pitch. Here we join two dots together. If you skipped it, you'll still be fine, because I explain each line again.

### A pass has two ends

A shot map needs one place for each shot. A pass needs two: where it was played **from**, and where it went **to**. A run with the ball is the same. StatsBomb calls that a **carry**.

So each row of our table will have four numbers. `x` and `y` say where it started. `end_x` and `end_y` say where it finished. The pitch is 120 long and 80 wide, and the team we look at always attacks to the right.

### Which chart answers which question?

| Chart | The question it answers | Leave it out when |
|---|---|---|
| **Pass map** | Where did this player pass the ball in this match? | There are more than about 80 passes. The arrows turn into a bird's nest |
| **Passes into the box** | Who gets the ball into the penalty area, and from where? | You want to know what happened next. It stops when the ball arrives |
| **Carry map** | Where did this player take the ball with their feet? | You want to know how far they ran. It only counts running **with** the ball |

### Get the tools ready

**What and why.** We fetch three small files made for this course, then tell Python which parts of them we want. You do this once, at the top of the notebook.

```python
import urllib.request
import pandas as pd

COURSE = "https://raw.githubusercontent.com/HackrLife/football-data-visualisation-tutorial/main/"
for file in ["charts/course_style.py", "charts/course_data.py", "charts/pass_charts.py"]:
    urllib.request.urlretrieve(COURSE + file, file.split("/")[-1])

from course_style import (new_chart, add_credit, draw_pitch, draw_half_pitch, INK, GREY,
                          BLUE, BLUE_SOFT, ORANGE)
from course_data import get, minutes_played

print("Ready.")
```

What you should see:

```text
Ready.
```

**What each part does**

- `import pandas as pd` loads **pandas**, the tool that handles tables.
- The `for` loop goes round three times and downloads one file each time.
- `from course_style import ...` brings in the drawing tools. `new_chart` starts a chart with a title, `draw_pitch` draws the pitch and `add_credit` writes the credit at the bottom. The words in capitals are colours.
- `get` opens a StatsBomb file as a table. `minutes_played` works out how long each player was on the pitch.

## Chart 1: the pass map

**The question:** where did Marc Cucurella, Spain's left-back, pass the ball in the Euro 2024 final?

### Step 1. Find the player

**What and why.** StatsBomb writes full names, and they're often longer than the ones on the shirt. So first we look up how the name is written.

```python
events = get("events/3943043.json")
spain = events[events["team.name"] == "Spain"]
spain["player.name"].dropna().unique()
```

What you should see:

```text
array(['Unai Simón Mendibil', 'Robin Aime Robert Le Normand',
       'Daniel Carvajal Ramos', 'Daniel Olmo Carvajal',
       'Álvaro Borja Morata Martín', 'Lamine Yamal Nasraoui Ebana',
       'Rodrigo Hernández Cascante', 'Aymeric Laporte',
       'Nicholas Williams Arthuer', 'Marc Cucurella Saseta',
       'Fabián Ruiz Peña', 'Martín Zubimendi Ibáñez',
       'Mikel Oyarzabal Ugarte', 'José Ignacio Fernández Iglesias',
       'Mikel Merino Zazón'], dtype=object)
```

**What each line does**

- `get("events/3943043.json")` opens the match. 3943043 is StatsBomb's number for this final. [Chapter 3](../03-getting-data/chapter.md) shows how to find one.
- `events["team.name"] == "Spain"` asks every row "is this Spain?", and we keep the rows that say yes.
- `.dropna()` throws away empty boxes, because a few rows have no player. `.unique()` lists every name once.

There he is: `'Marc Cucurella Saseta'`. Copy a name exactly, accents and all, or Python won't find it.

### Step 2. Keep his passes, in a small table

**What and why.** The match file has more than a hundred columns. We need six.

```python
PLAYER = "Marc Cucurella Saseta"
passes = events[(events["type.name"] == "Pass") & (events["player.name"] == PLAYER)]

passes = pd.DataFrame({
    "minute": passes["minute"] + 1,
    "x": passes["location"].str[0],
    "y": passes["location"].str[1],
    "end_x": passes["pass.end_location"].str[0],
    "end_y": passes["pass.end_location"].str[1],
    "outcome": passes["pass.outcome.name"],
})
print(len(passes), "passes")
passes.head()
```

What you should see:

```text
43 passes
     minute      x     y  end_x  end_y     outcome
183       4   55.5  19.6   44.0   25.7         NaN
207       5   77.5  35.1   97.3   34.7  Incomplete
243       6  110.4   8.4   85.7    6.5         NaN
249       6   99.8   7.3   84.1    7.5         NaN
262       6   84.9   6.0   62.3   13.3         NaN
```

**What each line does**

- `PLAYER = ...` keeps the name in one place. To study somebody else, you change this line.
- `&` means "and". A row must be a pass **and** be his.
- `passes["minute"] + 1` turns the clock into the way we talk. When the clock says 3, we're in the 4th minute.
- `["location"].str[0]` takes the first of the two numbers in the location, and `.str[1]` takes the second.
- `pass.end_location` is where the ball went. It works in the same way.
- The numbers down the left side are pandas' own. You can ignore them.

**Try the first row by hand.** He started at x = 55.5, just short of the halfway line at 60. The ball went to x = 44. That's a pass backwards.

### Step 3. Which ones arrived?

**What and why.** Look at the `outcome` column. It says `NaN` nearly everywhere, which means the box is empty. StatsBomb only writes something down when a pass goes wrong. So an empty box is good news.

```python
print(passes["outcome"].value_counts(dropna=False))

passes["arrived"] = passes["outcome"].isna()
print(passes["arrived"].sum(), "of", len(passes), "passes arrived")
```

What you should see:

```text
outcome
NaN           42
Incomplete     1
Name: count, dtype: int64
42 of 43 passes arrived
```

**What each line does**

- `value_counts` counts how often each word appears. `dropna=False` tells it to count the empty boxes too.
- `.isna()` asks "is this box empty?" We save the answer, `True` or `False`, in a new column.
- Adding up a True and False column counts the Trues.

One pass went astray in the whole final. In other matches you may also meet `Out` (over the line), `Pass Offside` and `Unknown`. None of those reached a teammate either, so the empty box is the right test.

### Step 4. Draw every pass as a line

**What and why.** Start with the simplest thing that could work: a line from one end to the other.

```python
fig, ax = new_chart(
    "Lines don't tell you which way the ball went",
    "Marc Cucurella's passes, Euro 2024 final. Spain attack to the right",
    width=9, height=6.6)
draw_pitch(ax)

for _, one in passes.iterrows():
    ax.plot([one["x"], one["end_x"]], [one["y"], one["end_y"]], color=BLUE, linewidth=1.6)

add_credit(fig)
```

![43 plain blue lines on a pitch, most of them near the top touchline. You can't tell which way each pass went](../../images/ch13-step-lines.png)

**What the new lines do**

- `draw_pitch(ax)` draws the pitch. `ax` is the part of the page we draw on.
- `for _, one in passes.iterrows():` goes down the table a row at a time. Each time round, `one` is one pass. The `_` is the row's number, which we don't need.
- `ax.plot([start x, end x], [start y, end y])` draws a line between two points. Both x's go in the first pair of brackets, and both y's go in the second. That catches everyone out at first.

He plays on the left, so his passes are along the top. The left touchline is y = 0, and y counts down the page. But was a long line a pass forward or a pass back? You can't tell.

### Step 5. Turn the lines into arrows

**What and why.** An arrowhead shows the direction. We also give the pass that went astray its own look.

```python
fig, ax = new_chart(
    "Now you can see which way they went",
    "Marc Cucurella's passes, Euro 2024 final. Blue: arrived. Grey and dashed: didn't",
    width=9, height=6.6)
draw_pitch(ax)

for _, one in passes.iterrows():
    colour = BLUE if one["arrived"] else GREY
    dashes = "-" if one["arrived"] else "--"
    ax.annotate("", xy=(one["end_x"], one["end_y"]), xytext=(one["x"], one["y"]),
                arrowprops=dict(arrowstyle="-|>", color=colour, linestyle=dashes,
                                linewidth=1.6, shrinkA=0, shrinkB=0), zorder=3)

add_credit(fig)
```

![The same passes as arrows. Blue arrows arrived, and one grey dashed arrow went astray](../../images/ch13-step-arrows.png)

**What the new lines do**

- `colour = BLUE if one["arrived"] else GREY` reads like English. Blue if it arrived, grey if it didn't.
- `ax.annotate("", ...)` usually writes a note with an arrow. We leave the note empty, `""`, and keep the arrow. `xy` is where the arrow **ends** and `xytext` is where it **starts**.
- `arrowstyle="-|>"` is a line with a filled head. The three signs even look like one.
- `shrinkA=0, shrinkB=0` stops matplotlib from leaving a small gap at each end.
- `zorder=3` puts the arrows on top of the pitch lines.

We use dashes as well as a colour. So someone who can't tell the colours apart can still see which pass it was.

Now look at the far right. One arrow goes into the penalty area, and it's on its own.

### Step 6. Finish it

**What and why.** The map has a story now, so help the reader find it. The pass for the winning goal gets a strong colour and a label. Everything else steps back.

```python
assist = passes[passes["minute"] == 86].iloc[0]

fig, ax = new_chart(
    "Cucurella played one pass into the box, and it won the final",
    "All 43 of Marc Cucurella's passes. Euro 2024 final, Spain 2-1 England. Spain attack to the right",
    width=9.6, height=7.1)
draw_pitch(ax)

for _, one in passes.iterrows():
    colour = BLUE if one["arrived"] else GREY
    dashes = "-" if one["arrived"] else "--"
    ax.annotate("", xy=(one["end_x"], one["end_y"]), xytext=(one["x"], one["y"]),
                arrowprops=dict(arrowstyle="-|>", color=colour, linestyle=dashes,
                                linewidth=1.3, alpha=0.6, shrinkA=0, shrinkB=0), zorder=3)

ax.annotate("", xy=(assist["end_x"], assist["end_y"]), xytext=(assist["x"], assist["y"]),
            arrowprops=dict(arrowstyle="-|>", color=ORANGE, linewidth=3,
                            shrinkA=0, shrinkB=0, mutation_scale=18), zorder=4)
ax.text(107, 24, "Oyarzabal\nscores", va="center", fontsize=10, weight="semibold")

ax.text(60, 86, "Blue: arrived (41).  Orange: the winning goal, 86th minute.  Grey and dashed: went astray (1)",
        ha="center", va="center", color=GREY)
ax.set_ylim(89, -3)
add_credit(fig)
```

![Finished pass map of Marc Cucurella in the Euro 2024 final. 43 passes, 42 arrived. One orange arrow into the penalty area is labelled Oyarzabal scores](../../images/ch13-step-pass-map.png)

**What the new lines do**

- `passes[passes["minute"] == 86].iloc[0]` finds the pass in the 86th minute. `.iloc[0]` takes the first row, so we get one pass and not a table with one row in it.
- `alpha=0.6` makes the blue arrows partly see-through. Where they cross, you can still follow each one.
- `linewidth=3` and `mutation_scale=18` give the important pass a thicker line and a bigger head.
- `ax.text(107, 24, ...)` writes the label. `\n` starts a new line.
- `ax.set_ylim(89, -3)` adds some room under the pitch for the key. The bigger number comes first because y counts down the page.

**Is the title true?** Always check before you share a chart. The penalty area starts at x = 102 and runs from y = 18 to y = 62.

```python
into_box = passes["end_x"].ge(102) & passes["end_y"].between(18, 62)
print(passes[into_box][["minute", "x", "y", "end_x", "end_y", "arrived"]])

forward = passes["end_x"] > passes["x"]
print(forward.sum(), "passes went forward,", (~forward).sum(), "went back")
```

What you should see:

```text
      minute      x     y  end_x  end_y  arrived
3209      86  100.0  12.7  111.2   36.3     True
20 passes went forward, 23 went back
```

- `.ge(102)` means "102 or more", and `.between(18, 62)` keeps everything from 18 to 62.
- `~` means "not". So `(~forward).sum()` counts the passes that didn't go forward.

One pass into the box, in the 86th minute. The title holds.

### How to read it

Look at the shape first, then at the odd one out.

Most of the arrows sit in a strip down the left, and slightly more of them go back than forward. That's an ordinary evening for a full-back. He keeps the ball moving and gives it to whoever is close by. Almost nothing goes wrong.

The map also shows what he **didn't** do. For 85 minutes he never put the ball in the area. Then he did it once.

Be careful with that. A pass map shows what a player chose, and it can't show what he turned down. If you want to say "he should have crossed more", you need to know who was in the box each time. This chart doesn't.

## Chart 2: passes into the box

**The question:** Bayer Leverkusen won the Bundesliga in 2023/24 without losing a match. Who got the ball into the penalty area for them, and from where?

One match gives a player a handful of these passes. That isn't enough to say anything, so we collect all 34.

### Step 1. Say what counts

**What and why.** "A pass into the box" sounds clear until you try to count it. Is a corner one? What about a short pass between two players who are both in the area already? Decide first, and then write the rule down.

Ours is: a pass in open play, played from **outside** the penalty area, that a teammate receives **inside** it. No corners, free kicks or throw-ins.

```python
def in_box(place):
    x, y = place.str[0], place.str[1]
    return (x >= 102) & y.between(18, 62)


SET_PIECES = ["Corner", "Free Kick", "Throw-in", "Goal Kick", "Kick Off"]
```

**What each line does**

- `def in_box(place):` makes a tool of our own. We'll use it twice for every match, so it's worth giving it a name.
- Inside, the first line splits each location into x and y. The second asks if it's inside the penalty area, and `return` hands back the answer.
- `SET_PIECES` is the list of things we don't want.

Other companies draw the line in other places. That's fine. Say where yours is.

### Step 2. Try it on one match

**What and why.** If there's a mistake, it's much easier to find in one match than in 34.

```python
TEAM = "Bayer Leverkusen"
matches = get("matches/9/281.json").sort_values("match_date")
events = get(f"events/{matches['match_id'].iloc[0]}.json")

wanted = events[(events["type.name"] == "Pass") & (events["team.name"] == TEAM)
                & ~events["pass.type.name"].isin(SET_PIECES)
                & in_box(events["pass.end_location"]) & ~in_box(events["location"])]

print(len(matches), "matches in the file")
print(len(wanted), "passes aimed into the box,", wanted["pass.outcome.name"].isna().sum(), "arrived")
```

What you should see:

```text
34 matches in the file
21 passes aimed into the box, 8 arrived
```

**What each line does**

- `"matches/9/281.json"` is the 2023/24 Bundesliga: 9 is the competition and 281 is the season. The free data has Leverkusen's 34 matches and nobody else's.
- `sort_values("match_date")` puts them in order, so `.iloc[0]` is the first match.
- `~events["pass.type.name"].isin(SET_PIECES)` throws out the set pieces. `isin` asks "is it in this list?" and `~` turns the answer round.
- The last line of the rule says: the end is in the box, **and** the start is not.

### Step 3. Do the same for all 34, and count the minutes too

**What and why.** A loop does the copying for us. We also collect everybody's minutes, because a player who is always on the pitch gets more chances to pass.

```python
passes, minutes = [], []
for match_id in matches["match_id"]:
    events = get(f"events/{match_id}.json")
    minutes.append(minutes_played(events))
    wanted = events[(events["type.name"] == "Pass") & (events["team.name"] == TEAM)
                    & ~events["pass.type.name"].isin(SET_PIECES)
                    & in_box(events["pass.end_location"]) & ~in_box(events["location"])]
    passes.append(pd.DataFrame({
        "player": wanted["player.name"],
        "x": wanted["location"].str[0], "y": wanted["location"].str[1],
        "end_x": wanted["pass.end_location"].str[0], "end_y": wanted["pass.end_location"].str[1],
        "height": wanted["pass.height.name"], "arrived": wanted["pass.outcome.name"].isna()}))

passes = pd.concat(passes, ignore_index=True)
minutes = pd.concat(minutes).groupby("player.name")["minutes"].sum()
print(len(passes), "tries,", passes["arrived"].sum(), "arrived")
```

What you should see:

```text
939 tries, 478 arrived
```

**What each line does**

- `passes, minutes = [], []` makes two empty lists.
- `.append(...)` adds one match's table to a list. The columns are the ones from chart 1, plus `height`, which says if the ball went along the ground.
- `pd.concat` stacks the 34 tables on top of each other.
- `groupby("player.name")["minutes"].sum()` adds up each player's minutes over the season.

About half of them arrived. For Cucurella it was 42 out of 43. The closer you get to goal, the harder a pass becomes, so don't compare those two numbers.

### Step 4. Rank the players

**What and why.** A table first. It tells us who to draw.

```python
ranking = passes.groupby("player")["arrived"].agg(tried="size", arrived="sum")
ranking["minutes"] = minutes
ranking["per_90"] = ranking["arrived"] / ranking["minutes"] * 90
ranking["share"] = ranking["arrived"] / ranking["tried"]
ranking.sort_values("arrived", ascending=False).head(6).round(2)
```

What you should see:

```text
                             tried  arrived  minutes  per_90  share
player                                                             
Florian Wirtz                  148       80  2528.87    2.85   0.54
Alejandro Grimaldo García      160       75  2994.68    2.25   0.47
Granit Xhaka                   108       58  3034.77    1.72   0.54
Jeremie Frimpong                99       42  2378.47    1.59   0.42
Jonas Hofmann                   78       38  2334.68    1.46   0.49
Exequiel Alejandro Palacios     52       29  1949.78    1.34   0.56
```

**What each line does**

- `.agg(tried="size", arrived="sum")` makes two columns. `size` counts the rows, and `sum` counts the ones that arrived.
- `ranking["minutes"] = minutes` adds the minutes. Both tables use the player's name for each row, so pandas matches them up.
- `per_90` is how many he played for every 90 minutes, as in [chapter 6](../06-setting-up/chapter.md). `share` is the part that arrived.

Florian Wirtz leads on the total, and he leads by more per 90, because he played fewer minutes than Alejandro Grimaldo and Granit Xhaka. Grimaldo and Jeremie Frimpong were the wing-backs. They're a good pair to put beside him.

### Step 5. Draw one player

**What and why.** All these passes end in the same place, so we only need that end of the pitch. We draw it standing up, with the goal at the top.

```python
player = passes[(passes["player"] == "Alejandro Grimaldo García") & passes["arrived"]]

fig, ax = new_chart(
    "Grimaldo's passes into the box",
    "Bundesliga 2023/24. Open play, only the ones that arrived",
    width=8, height=6.8)
draw_half_pitch(ax, start=56)

for _, one in player.iterrows():
    ax.annotate("", xy=(one["end_y"], one["end_x"]), xytext=(one["y"], one["x"]),
                arrowprops=dict(arrowstyle="-|>", color=BLUE, linewidth=1.2, alpha=0.6,
                                shrinkA=0, shrinkB=0), zorder=3)

add_credit(fig)
```

![Grimaldo's 75 completed passes into the box as blue arrows on half a pitch. Most start on the left](../../images/ch13-step-one-player.png)

**What the new lines do**

- `draw_half_pitch(ax, start=56)` draws the end that Leverkusen attack. The halfway line is at 60, and one pass was hit from just behind it, so we start at 56.
- `xy=(one["end_y"], one["end_x"])` has the two numbers swapped. The pitch has been turned to stand up, so `y` now runs across the page and `x` runs up it. If you forget to swap them, the arrows fly off the pitch.

### Step 6. Put three players side by side

**What and why.** Now the comparison. All three maps get the same size and the same rules, so any difference you see comes from the football.

```python
people = [("Alejandro Grimaldo García", "Grimaldo"), ("Florian Wirtz", "Wirtz"),
          ("Jeremie Frimpong", "Frimpong")]

fig, ax = new_chart(
    "Wirtz found the box from all angles, the wing-backs from their own side",
    "Completed passes into the penalty area in open play. Bayer Leverkusen, Bundesliga 2023/24. Dot: where the pass began",
    width=12.6, height=6.1)
ax.remove()

for place, (name, short) in enumerate(people):
    left = 0.025 + place * 0.325
    ax = fig.add_axes([left, 0.12, 0.3, 0.58])
    draw_half_pitch(ax, start=56)
    player = passes[(passes["player"] == name) & passes["arrived"]]
    for _, one in player.iterrows():
        ax.annotate("", xy=(one["end_y"], one["end_x"]), xytext=(one["y"], one["x"]),
                    arrowprops=dict(arrowstyle="-|>", color=BLUE, linewidth=1.1, alpha=0.55,
                                    shrinkA=0, shrinkB=0, mutation_scale=8), zorder=3)
    ax.scatter(player["y"], player["x"], s=9, color=INK, zorder=4)
    fig.text(left + 0.012, 0.755, short, fontsize=12.5, weight="semibold")
    fig.text(left + 0.012, 0.71,
             f"{len(player)} passes, {ranking.loc[name, 'per_90']:.1f} per 90", color=GREY)

add_credit(fig)
```

![Three half pitches side by side. Grimaldo's 75 passes into the box start mostly on the left, Wirtz's 80 from all over, and Frimpong's 42 from the right](../../images/ch13-step-box-passes.png)

**What the new lines do**

- `ax.remove()` takes away the one drawing area that `new_chart` made. We want three of our own.
- `enumerate(people)` counts as it goes: `place` is 0, then 1, then 2. We use it to work out how far to the right each map starts.
- `fig.add_axes([left, 0.12, 0.3, 0.58])` makes a drawing area. The four numbers are left edge, bottom edge, width and height, each as a share of the page.
- `ax.scatter(...)` puts a small dark dot where each pass **began**. With 80 arrows, the dots are what your eye picks up first.
- `ranking.loc[name, 'per_90']` looks up one number in the table from step 4.

### Step 7. Check what your eyes tell you

**What and why.** The title says "from all angles" and "from their own side". Those are claims, so count them. We cut the pitch into three equal strips.

```python
arrived = passes[passes["arrived"] & passes["player"].isin([name for name, _ in people])]
strip = pd.cut(arrived["y"], [0, 80 / 3, 160 / 3, 80], labels=["left", "middle", "right"],
               include_lowest=True)
table = pd.crosstab(arrived["player"], strip, normalize="index")
table["on the ground"] = arrived["height"].eq("Ground Pass").groupby(arrived["player"]).mean()
table.round(2)
```

What you should see:

```text
y                          left  middle  right  on the ground
player                                                       
Alejandro Grimaldo García   0.8    0.11   0.09           0.53
Florian Wirtz               0.3    0.45   0.25           0.74
Jeremie Frimpong            0.0    0.07   0.93           0.60
```

**What each line does**

- `[name for name, _ in people]` pulls the three full names out of our list.
- `pd.cut` drops each pass into a strip, by where it began. A third of 80 is 26.7.
- `pd.crosstab(..., normalize="index")` counts players against strips, and turns each row into shares that add up to 1.
- The next line adds one more column: the share of each player's passes that went along the ground.

Four out of five of Grimaldo's began on the left, and nearly all of Frimpong's on the right. Wirtz has at least a quarter in every strip.

### How to read it

Look at the dots before the arrows. They tell you where each player stood when he saw the pass.

Grimaldo and Frimpong work from the wing, and many of their arrows are nearly flat, straight across the area. Wirtz has more short arrows that go up the page, from just outside the box, and three out of four of his passes stayed on the ground. That's a different skill from crossing, and a table with one number in it hides it.

The free data only has Leverkusen, so you can't say how these three compare with the rest of the league.

## Chart 3: the carry map

**The question:** which Spain player carried the ball furthest in the final, and where did he take it?

You might guess a winger.

### Step 1. Look at the carries

**What and why.** Back to the final. A **carry** is a spell with the ball at a player's feet, between receiving it and doing something else with it. StatsBomb gives each one a start and an end.

```python
events = get("events/3943043.json")
carries = events[(events["type.name"] == "Carry") & (events["team.name"] == "Spain")]

carries = pd.DataFrame({
    "player": carries["player.name"],
    "x": carries["location"].str[0], "y": carries["location"].str[1],
    "end_x": carries["carry.end_location"].str[0], "end_y": carries["carry.end_location"].str[1],
    "pressed": carries["under_pressure"].eq(True),
})
print(len(carries), "carries")
carries.head()
```

What you should see:

```text
490 carries
                          player     x     y  end_x  end_y  pressed
11  Robin Aime Robert Le Normand   9.1  57.2    8.9   57.2    False
14         Daniel Carvajal Ramos  20.6  75.8   28.6   76.4     True
19          Daniel Olmo Carvajal  50.2  68.5   49.3   68.9     True
26          Daniel Olmo Carvajal  70.4  73.3   70.4   73.3    False
30         Daniel Carvajal Ramos  71.0  78.3   69.8   78.1     True
```

**What each line does**

- `carry.end_location` is where the carry finished.
- `under_pressure` says `True` when an opponent was closing the player down, and it's empty when nobody was. `.eq(True)` turns the empty boxes into `False`.

### Step 2. Work out how long each one was

**What and why.** The table has two places for each carry, but no distance. We can work it out with a rule from school: Pythagoras. If you go 3 along and 4 across, you've gone 5.

```python
along = carries["end_x"] - carries["x"]
across = carries["end_y"] - carries["y"]
carries["length"] = (along ** 2 + across ** 2) ** 0.5

carries["length"].describe().round(1)
```

What you should see:

```text
count    490.0
mean       6.3
std        6.9
min        0.0
25%        1.3
50%        3.9
75%        9.5
max       40.3
```

**What each line does**

- `along` is how far up the pitch the ball moved, and `across` is how far sideways.
- `** 2` squares a number. `** 0.5` takes the square root.
- `describe()` sums the column up: how many, the average, the smallest, the biggest and the points in between.

One unit is about a yard, so half of all carries (the `50%` line) are shorter than 5 yards. A lot of those are only a touch to get the ball under control. Keep that in mind for step 4.

### Step 3. Add them up for each player

**What and why.** Now the ranking.

```python
total = carries.groupby("player").agg(
    carries=("length", "size"), distance=("length", "sum"),
    long_ones=("length", lambda lengths: (lengths >= 10).sum()), pressed=("pressed", "mean"))
total.sort_values("distance", ascending=False).head(5).round(2)
```

What you should see:

```text
                              carries  distance  long_ones  pressed
player                                                             
Aymeric Laporte                    70    694.82         31     0.07
Robin Aime Robert Le Normand       74    588.68         24     0.11
Fabián Ruiz Peña                   59    340.12         11     0.32
Nicholas Williams Arthuer          47    337.31         11     0.43
Daniel Carvajal Ramos              50    229.19          5     0.32
```

**What each line does**

- Each pair in brackets says which column to use and what to do with it.
- `lambda lengths: (lengths >= 10).sum()` is a tiny rule: count the carries of 10 or more.
- `pressed=("pressed", "mean")` is the average of a True and False column, which gives the share that are True. So 0.07 means 7%.

The top two are Aymeric Laporte and Robin Le Normand, Spain's two centre-backs. Laporte carried the ball twice as far as Nico Williams, the left winger. Now look at the last column. England put pressure on 7% of Laporte's carries and 43% of Williams's.

### Step 4. Draw them, and see the problem

**What and why.** Draw everything first, then decide what to leave out.

```python
laporte = carries[carries["player"] == "Aymeric Laporte"]

fig, ax = new_chart(
    "Too many tiny arrows",
    "All 70 of Aymeric Laporte's carries, Euro 2024 final. Spain attack to the right",
    width=9, height=6.6)
draw_pitch(ax)

for _, one in laporte.iterrows():
    ax.annotate("", xy=(one["end_x"], one["end_y"]), xytext=(one["x"], one["y"]),
                arrowprops=dict(arrowstyle="-|>", color=BLUE, linewidth=1.5,
                                shrinkA=0, shrinkB=0), zorder=3)

add_credit(fig)
```

![All 70 of Laporte's carries as blue arrows. Many are so short that only the arrowhead shows](../../images/ch13-step-all-carries.png)

The code is the one from chart 1. Nothing new, and the picture is a mess. The arrowheads you see without a line are the little touches from step 2. They're real, but they hide the runs we came for.

So we'll keep carries of 10 yards or more, and say so on the chart. Leaving things out is fine. Leaving things out without telling anyone isn't.

### Step 5. Finish it, with someone to compare

**What and why.** One map of a centre-back means little. Put the winger next to him and it starts to make sense.

```python
people = [("Aymeric Laporte", "Laporte, centre-back"), ("Nicholas Williams Arthuer", "Nico Williams, left winger")]

fig, ax = new_chart(
    "A centre-back carried the ball twice as far as Spain's left winger",
    "Carries of 10 yards or more. Dot: where it began. Euro 2024 final, Spain attack to the right",
    width=12.6, height=6)
ax.remove()

for place, (name, words) in enumerate(people):
    left = 0.02 + place * 0.49
    ax = fig.add_axes([left, 0.11, 0.47, 0.6])
    draw_pitch(ax)
    ours = carries[(carries["player"] == name) & (carries["length"] >= 10)]
    for _, one in ours.iterrows():
        ax.annotate("", xy=(one["end_x"], one["end_y"]), xytext=(one["x"], one["y"]),
                    arrowprops=dict(arrowstyle="-|>", color=BLUE, linewidth=1.8,
                                    shrinkA=0, shrinkB=0), zorder=3)
    ax.scatter(ours["x"], ours["y"], s=14, color=INK, zorder=4)
    fig.text(left + 0.012, 0.765, words, fontsize=12.5, weight="semibold")
    fig.text(left + 0.012, 0.72,
             f"{len(ours)} long carries. All carries together: {total.loc[name, 'distance']:.0f} yards", color=GREY)

add_credit(fig)
```

![Two pitches side by side. Laporte has 31 long carries, mostly around the halfway line. Nico Williams has 11, further forward on the left](../../images/ch13-step-carry-map.png)

Everything in here has come up already on this page. The filter is new only because of `carries["length"] >= 10`.

### How to read it

Laporte's arrows start in his own half and stop around the middle. Look back at the last column in step 3: hardly anyone came near him. England sat back and let Spain's centre-backs have the ball, so they walked forward with it until somebody showed up.

Williams has a third as many, and they're much closer to goal, with a defender on him almost half the time.

So "who carried the ball furthest?" has a surprising answer, and it isn't "who was the most dangerous?" Distance is easy to collect where nobody is stopping you. If danger is your question, count carries that end in the box, or use the measures in chapter 22, on moving the ball forward.

## Change it to your team

You've now built all three by hand. Next time you don't need to. The same charts are in the course file [pass_charts.py](https://github.com/HackrLife/football-data-visualisation-tutorial/blob/main/charts/pass_charts.py), and each one takes a line or two. Here's Spain's other full-back in the same final.

```python
from pass_charts import pass_map

pass_map(3943043, "Daniel Carvajal Ramos",
         "Carvajal passed more often than Cucurella, and more went astray",
         "Dani Carvajal, Euro 2024 final, Spain 2-1 England");
```

![Pass map of Dani Carvajal in the Euro 2024 final, drawn with the course file](../../images/ch13-step-your-player.png)

- `3943043` is the match number and the next line is the player's full name. If the name is wrong, the tool prints the names it knows.
- The third line is your title and the fourth is the smaller line under it. Look at the chart **before** you write the title.
- The `;` at the end only stops Colab from printing a line of text under the chart.

The carry map works the same way, with one name or two. For passes into the box, give it a team and a list of matches:

```python
from pass_charts import carry_map, box_passes, box_pass_maps

carry_map(3943043, ["Bukayo Saka", "Jude Bellingham"], "Your title")

table = box_passes("Barcelona", get("matches/11/27.json"))
box_pass_maps(table, ["Neymar da Silva Santos Junior", "Andrés Iniesta Luján"], "Your title")
```

## If something looks wrong

| What you see | Why | The fix |
|---|---|---|
| `NameError: name 'passes' is not defined` | A box further up hasn't been run | Run the boxes from the top, in order |
| An empty pitch | The name isn't written the way StatsBomb writes it | Print the names, as in chart 1, step 1 |
| Every pass seems to have failed | You looked for the word "Complete" | `.isna()`, the empty box |
| Arrows point the wrong way | `xy` and `xytext` are swapped | `xy` is the end of the pass |
| On half a pitch, arrows fly off the page | x and y aren't swapped | `(end_y, end_x)` and `(y, x)` |
| Lines join places that have nothing to do with each other | `ax.plot` got a start and an end in one bracket | Both x's first, then both y's |
| Your total doesn't match another website | They count set pieces, or draw the box differently | Say what you counted |

## Practise it

Do these without looking back at the code for as long as you can.

1. In chart 1, colour the arrows by direction: one colour for forward, another for back. Does it change what you see?
2. Draw the pass map of a player you know well. Before you run it, sketch what you expect on paper. Where were you wrong?
3. In chart 3, change 10 yards to 5, then to 20. What does each one hide?
4. Make chart 2 again, but keep only the passes that **didn't** arrive. Where do Grimaldo's go wrong?

## The notebooks

1. **[Lesson](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/13-passes-and-carries/lesson.ipynb).** All three charts, built a piece at a time. The second one opens 34 matches, so give it a minute or two.
2. **[Test](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/13-passes-and-carries/test.ipynb).** Eight exercises that mark themselves, from the 2023 Women's World Cup final.
3. **[Answers](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/13-passes-and-carries/answers.ipynb).** Every exercise explained.

Before this: [chapter 12](../12-match-summary/chapter.md). Next: [chapter 14](../14-kinds-of-pass/chapter.md).

---

Data: [StatsBomb open data](https://github.com/statsbomb/open-data).

<img src="../../assets/statsbomb-logo.png" alt="Hudl StatsBomb" width="180">
