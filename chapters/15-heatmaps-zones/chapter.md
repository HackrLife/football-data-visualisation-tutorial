# How to make a football heatmap and a zone map in Python

Chapter 15 of 33 in the free [football data course](../../README.md). You can also [read it on barcafutbol.com](https://www.barcafutbol.com/analytics-course-15-heatmaps-zones/).

[![Open the lesson in Colab](https://img.shields.io/badge/Open%20in%20Colab-Lesson-F47230?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/15-heatmaps-zones/lesson.ipynb)
[![Open the test in Colab](https://img.shields.io/badge/Open%20in%20Colab-Test-257DE0?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/15-heatmaps-zones/test.ipynb)
[![Open the answers in Colab](https://img.shields.io/badge/Open%20in%20Colab-Answers-00B894?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/15-heatmaps-zones/answers.ipynb)

A heatmap is the football picture everybody knows. Match reports use it, and so do transfer rumours. It's also the easiest one to get wrong, because a soft cloud of colour looks convincing whatever you put into it.

Take the 2022 World Cup final. Lionel Messi had 67 touches in open play. Were they on the right wing, where he used to start, or somewhere else? A heatmap can answer that. But first you have to decide what a touch is, how wide to spread the colour, and what to compare it with.

You'll build three charts:

1. A [touch heatmap](#chart-1-the-touch-heatmap): where one player did their work
2. A [zone map](#chart-2-the-zone-map): which parts of the pitch a team uses, with a number in each
3. A [map against the average](#chart-3-the-map-against-the-average): where a team does more or less than everybody else

Each chart is built in small steps. Every step has the same four parts: what we're doing and why, the code, what the new lines mean, and what you should see when you run it.

## Before you start

**How to follow along.** You need Google Colab, a free page that runs Python in your browser. [Open an empty notebook](https://colab.research.google.com/#create=true), copy the first grey box from this page into it, and press the play button beside it. The answer appears underneath. Then add a new box for the next piece of code. Go from top to bottom, because later boxes use what the earlier ones made.

If you'd rather not copy anything, press **Open in Colab** above. That notebook is this same page, with the code already in place.

**What you should know already.** [Chapter 4](../04-reading-data/chapter.md) explains where things are on StatsBomb's pitch: `x` runs from 0 to 120 towards the goal you're attacking, and `y` from 0 on the left to 80 on the right.

### Four words you need

| Word | What it means here |
|---|---|
| **Touch** | A pass, a shot, a take-on, or losing the ball under your feet. StatsBomb has no event called a touch, so this is our own rule |
| **Zone** | One rectangle of the pitch. We cut it into 30, all the same size |
| **Smoothing** | Spreading each dot out into a soft patch, so that patches near each other add up |
| **Percentage point** | The gap between two percentages. From 5% to 6% is one percentage point |

### Which chart answers which question?

| Chart | The question it answers | Leave it out when |
|---|---|---|
| **Touch heatmap** | Where did a player do their work? | There are fewer than 30 touches or so. Draw the dots |
| **Zone map** | How much of a team's play is in each part of the pitch? | You need the exact spot. Zones hide it |
| **Map against the average** | What's different about this team? | You don't have the other teams. Then there's no average |

### Get the tools ready

**What and why.** We fetch three small files made for this course, then tell Python which parts of them we want. You do this once, at the top of the notebook.

```python
import urllib.request
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap

COURSE = "https://raw.githubusercontent.com/HackrLife/football-data-visualisation-tutorial/main/"
for file in ["charts/course_style.py", "charts/course_data.py", "charts/heatmaps.py"]:
    urllib.request.urlretrieve(COURSE + file, file.split("/")[-1])

from course_style import new_chart, add_credit, draw_pitch, INK, GREY, BLUE
from course_data import get, get_raw

print("Ready.")
```

What you should see:

```text
Ready.
```

**What each part does**

- `import numpy as np` loads **NumPy**, a tool for grids of numbers. A heatmap is a grid of numbers with colours on it.
- `LinearSegmentedColormap` lets us make our own scale of colours, from white to blue.
- The `for` loop downloads the three files, one at a time.
- `get` opens a StatsBomb file as a table. `get_raw` opens it without making a table, which is much quicker. We'll need that at the end.

## Chart 1: the touch heatmap

**The question:** Messi and Kylian Mbappé both played all 120 minutes of the 2022 World Cup final. Where on the pitch did each of them do his work?

### Step 1. Decide what a touch is

**What and why.** Let's see what StatsBomb wrote down for Messi in that match, and then choose.

```python
events = get("events/3869685.json")
events = events[events["period"] < 5]
messi = events[events["player.name"] == "Lionel Andrés Messi Cuccittini"]
messi["type.name"].value_counts()
```

What you should see:

```text
type.name
Ball Receipt*      74
Pass               60
Carry              53
Pressure           17
Ball Recovery       7
Dispossessed        6
Shot                5
Miscontrol          3
Duel                3
Dribble             3
Foul Committed      2
Foul Won            2
Player Off          1
Injury Stoppage     1
Player On           1
Offside             1
Clearance           1
Block               1
```

**What each line does**

- `events["period"] < 5` leaves out the penalty shoot-out, which is period 5.
- `value_counts()` counts each kind of event.

Read down the list. A `Pressure` is something he did **without** the ball, so it can't count. `Ball Receipt*` is followed by a carry and then a pass, and if we took all three we'd count one moment three times.

I use five kinds: `Pass`, `Shot`, `Dribble` (a take-on), `Miscontrol` (a bad touch) and `Dispossessed` (somebody took it off him). Each of those is one moment with the ball. Another website may choose differently and get a different number. That's fine, as long as you say what yours means.

### Step 2. Leave out the set pieces

**What and why.** Messi took six corners. A corner is taken from the corner flag. It tells you nothing about where he liked to play, and it would leave a hot patch in the corner of the map. So free kicks, corners, throw-ins, kick-offs and penalties all go.

```python
TOUCHES = ["Pass", "Shot", "Dribble", "Miscontrol", "Dispossessed"]
SET_PIECES = ["Corner", "Free Kick", "Throw-in", "Goal Kick", "Kick Off"]

wanted = events[events["type.name"].isin(TOUCHES)
                & ~events["pass.type.name"].isin(SET_PIECES)
                & (events["shot.type.name"].isna() | events["shot.type.name"].eq("Open Play"))]

touches = pd.DataFrame({"player": wanted["player.name"],
                        "x": wanted["location"].str[0], "y": wanted["location"].str[1]})
messi = touches[touches["player"] == "Lionel Andrés Messi Cuccittini"]
mbappe = touches[touches["player"] == "Kylian Mbappé Lottin"]
print("Messi:", len(messi), " Mbappé:", len(mbappe))
```

What you should see:

```text
Messi: 67  Mbappé: 41
```

**What each line does**

- `.isin(TOUCHES)` keeps the five kinds from our list.
- `~` means "not", so the second line throws out passes that were set pieces.
- The third line keeps everything that isn't a shot, and shots from open play. That drops the penalties.

### Step 3. Draw the dots first

**What and why.** Always look at the dots before you colour anything in. They're the truth, and everything after this is a way of summing them up.

```python
fig, ax = new_chart(
    "67 dots. You can see a pattern, but only just",
    "Lionel Messi's touches in open play, 2022 World Cup final. Argentina attack to the right",
    width=9, height=6.8)
draw_pitch(ax)
ax.scatter(messi["x"], messi["y"], s=60, color=BLUE, alpha=0.6, linewidth=0, zorder=3)
add_credit(fig)
```

![Messi's 67 open-play touches as dots. Most are in the French half, to the right of centre](../../images/ch15-step-dots.png)

**What the new lines do**

- `alpha=0.6` makes a dot slightly see-through, so two dots in the same place look darker.
- `draw_pitch` already turns the page so that `y = 80` is at the bottom. The bottom of the picture is Messi's right.

### Step 4. Count the dots in squares

**What and why.** The simplest heatmap there is: put a grid over the pitch, count the dots in each square, and colour the full ones darker.

```python
BLUES = LinearSegmentedColormap.from_list("blues", ["white", "#BBD7F7", "#6FAEF0"])
across, down = np.linspace(0, 120, 16), np.linspace(0, 80, 11)
count, _, _ = np.histogram2d(messi["y"], messi["x"], bins=[down, across])

fig, ax = new_chart(
    "Counted in squares, the busy areas stand out",
    f"Lionel Messi, 2022 World Cup final. White: no touches. Darkest blue: {count.max():.0f} touches",
    width=9, height=6.8)
draw_pitch(ax, colour="#9AA2AE")
ax.pcolormesh(across, down, count, cmap=BLUES, zorder=0)
add_credit(fig)
```

![The same touches counted in squares of eight yards. The darkest squares are right of centre in the French half](../../images/ch15-step-squares.png)

**What the new lines do**

- `from_list("blues", [...])` makes a scale that starts at white and ends at blue. We stay pale on purpose, so the pitch lines still show.
- `np.linspace(0, 120, 16)` gives 16 evenly spaced numbers from 0 to 120. Those are the edges of 15 squares, each 8 yards wide.
- `np.histogram2d` does the counting. We give it `y` first, because rows go down the page and columns go across. It hands back three things and we only want the first, so the others go to `_`.
- `ax.pcolormesh` colours the grid.

It works, but look at it closely. Two touches a yard apart can fall in different squares, and then neither square looks busy. Move the grid by three yards and you'd get another picture.

### Step 5. Smooth it

**What and why.** Here's the idea behind the soft heatmaps you see on television. Put a small hill of sand on the pitch wherever he touched the ball. Where hills overlap, the sand piles up. Then colour the pitch by height.

```python
grid_x, grid_y = np.meshgrid(np.linspace(0, 120, 121), np.linspace(0, 80, 81))

def spread(table, width):
    heat = np.zeros_like(grid_x)
    for x, y in zip(table["x"], table["y"]):
        distance = (grid_x - x) ** 2 + (grid_y - y) ** 2
        heat += np.exp(-distance / (2 * width ** 2))
    return heat / len(table)

heat = spread(messi, width=8)
row, column = np.unravel_index(heat.argmax(), heat.shape)
print("The highest point is at x =", column, "and y =", row)
```

What you should see:

```text
The highest point is at x = 91 and y = 60
```

**What each line does**

- `np.meshgrid` lays a net over the pitch with a knot at every yard. `grid_x` holds the x of every knot, and `grid_y` the y.
- `distance` works out how far each knot is from this touch. Take how far across, times itself, and add how far down, times itself. That gives the distance squared, which is all we need here.
- `np.exp(-distance / ...)` is the shape of the hill: 1 at the top, and falling away to nothing. `width` says how wide it is, in yards.
- `heat +=` adds this hill to the ones already there.
- `/ len(table)` divides by the number of touches, so a player with 67 and a player with 41 can share one colour scale.
- `argmax` finds the highest point, and `unravel_index` turns that into a row and a column. With one knot a yard, the column **is** x and the row **is** y.

The proper name for this is a **kernel density estimate**. It's in every statistics library, but as you can see, it's six lines.

### Step 6. Choose how wide the hills are

**What and why.** The width is your choice, and it changes the story. Look at the same 67 touches three times.

```python
fig, ax = new_chart(
    "The same 67 touches, three different stories",
    "Lionel Messi, 2022 World Cup final. Only the width of the smoothing changes",
    width=12.6, height=4.6)
ax.remove()

for place, (width, words) in enumerate([(3, "3 yards: too spotty"), (8, "8 yards: about right"),
                                        (18, "18 yards: too blurred")]):
    ax = fig.add_axes([0.02 + place * 0.325, 0.17, 0.31, 0.52])
    draw_pitch(ax, colour="#9AA2AE")
    heat = spread(messi, width)
    ax.contourf(grid_x, grid_y, heat, levels=np.linspace(heat.max() * 0.08, heat.max(), 9), cmap=BLUES, zorder=0)
    fig.text(0.03 + place * 0.325, 0.735, words, fontsize=12, weight="semibold")

add_credit(fig)
```

![The same 67 touches smoothed with hills 3, 8 and 18 yards wide. Narrow shows separate spots, wide shows one big blur](../../images/ch15-step-widths.png)

**What the new lines do**

- `ax.contourf` colours the space between height lines, like a walking map.
- `levels=np.linspace(heat.max() * 0.08, heat.max(), 9)` picks nine heights. The lowest is 8% of the top. Anything under that stays white, or the thin outer edge of every hill would tint the whole pitch.

At 3 yards you're nearly back to the dots. At 18 it says "somewhere in the French half, more or less". I settled on 8 by trying a few and comparing each with the dots. There's no correct answer, but keep the same width for everybody you compare.

### Step 7. Finish it

**What and why.** Both players, the same hills, the same colours. And we leave the dots on top. A heatmap with the dots showing can't fool anyone, because you can see what it's made of.

```python
people = [(messi, "Messi, Argentina"), (mbappe, "Mbappé, France")]
top = max(spread(table, 8).max() for table, _ in people)

fig, ax = new_chart(
    "Messi's touches were mostly right of centre, Mbappé's nearly all on the left",
    "Touches in open play, 2022 World Cup final. Each team attacks to the right",
    width=12.6, height=6.2)
ax.remove()

for place, (table, words) in enumerate(people):
    left = 0.02 + place * 0.49
    ax = fig.add_axes([left, 0.15, 0.47, 0.57])
    draw_pitch(ax, colour="#9AA2AE")
    ax.contourf(grid_x, grid_y, spread(table, 8), levels=np.linspace(top * 0.08, top, 9), cmap=BLUES, zorder=0)
    ax.scatter(table["x"], table["y"], s=9, color=INK, alpha=0.55, linewidth=0, zorder=3)
    fig.text(left + 0.012, 0.77, words, fontsize=12.5, weight="semibold")
    fig.text(left + 0.012, 0.728, f"{len(table)} touches, {(table['x'] >= 60).sum()} in the opponents' half", color=GREY)

fig.text(0.5, 0.115, "Darker: a bigger share of the player's touches.  Each dot is one touch", ha="center", color=GREY)
add_credit(fig)
```

![Two smooth heatmaps with dots. Messi's 67 touches are mostly right of centre in the French half. Mbappé's 41 are nearly all on the left](../../images/ch15-step-heatmap.png)

**What the new lines do**

- `top` is the highest point on **either** map. Both use it, so the same blue means the same thing on both sides.

### How to read it

Messi's darkest patch isn't on the touchline. It's inside, between the right wing and the middle, where a pass can go either way. He had 49 of his 67 touches right of centre. Mbappé hardly left his side: 38 of 41 were on the left.

One thing a heatmap can't tell you is whether any of it was good. A touch where he lost the ball adds just as much colour as an assist.

The title is about where they touched the ball, and not where they were. A player can stand in one place for ten minutes, and if nobody passes to him the map stays white.

## Chart 2: the zone map

**The question:** Bayer Leverkusen won the 2023/24 Bundesliga without losing a match. How much of their passing was in the opponents' half?

A smooth map can't answer "how much". For that you need numbers, and numbers need boxes to sit in.

### Step 1. Collect the passes

**What and why.** We take all 34 Leverkusen matches and write down where every open-play pass began, for them and for whoever they played.

```python
def open_play_passes(match_ids):
    rows = []
    for match_id in match_ids:
        for event in get_raw(f"events/{match_id}.json"):
            if event["type"]["name"] == "Pass" and event["pass"].get("type", {}).get("name") not in SET_PIECES:
                rows.append((event["team"]["name"], event["location"][0], event["location"][1]))
    return pd.DataFrame(rows, columns=["team", "x", "y"])

season = open_play_passes(get("matches/9/281.json")["match_id"])
leverkusen = season[season["team"] == "Bayer Leverkusen"]
opponents = season[season["team"] != "Bayer Leverkusen"]
print(f"Leverkusen {len(leverkusen):,} passes, opponents {len(opponents):,}")
```

What you should see:

```text
Leverkusen 22,830 passes, opponents 13,575
```

**What each line does**

- `def` makes our own tool, because we'll need it again for chart 3.
- `get_raw` gives one match as a long list of events, and we go through them one by one. It skips making a big table that we'd throw away.
- `event["pass"].get("type", {}).get("name")` asks for the type of pass. `.get` doesn't complain when there isn't one. It gives back nothing, and an ordinary pass has no type.

StatsBomb's free 2023/24 Bundesliga season only has Leverkusen's matches. So "opponents" means "teams while they were playing Leverkusen", and not how they play in general.

### Step 2. Cut the pitch into equal zones

**What and why.** Six columns and five rows make 30 zones, each 20 yards by 16. Then we count, and turn the counts into shares.

```python
ACROSS, DOWN = np.linspace(0, 120, 7), np.linspace(0, 80, 6)

def zone_shares(table):
    count, _, _ = np.histogram2d(table["y"], table["x"], bins=[DOWN, ACROSS])
    return 100 * count / count.sum()

shares = zone_shares(leverkusen)
print(shares.round(1))
print("All together:", shares.sum().round(1))
```

What you should see:

```text
[[0.9 1.9 3.9 5.3 4.5 1.8]
 [1.2 3.  6.4 6.8 4.1 1.3]
 [2.2 2.3 5.9 5.5 2.4 0.4]
 [1.  2.6 5.7 6.9 4.8 1.5]
 [0.8 1.8 3.4 5.5 4.5 1.8]]
All together: 100.0
```

**What each line does**

- It's `histogram2d` again, with bigger boxes.
- `100 * count / count.sum()` turns counts into percentages. Leverkusen played far more passes than their opponents, so raw counts would only tell you that they had the ball.

**Check it by hand.** The shares have to add up to 100. If the 30 zones were all used equally, each would have 3.3. Keep that number in mind when you read the map.

### Step 3. See why the zones have to be equal

**What and why.** You'll often see maps where one zone is long and thin and another is small. Watch what that does. Here I compare the whole left wing in the opponents' half with one zone in the middle.

```python
wing = (leverkusen["x"] >= 60) & (leverkusen["y"] < 16)
middle = leverkusen["x"].between(60, 80) & leverkusen["y"].between(32, 48)

for words, inside, area in [("Left wing", wing, 60 * 16), ("Middle", middle, 20 * 16)]:
    share = 100 * inside.mean()
    print(f"{words}: {share:.1f}% of the passes, {100 * share / area:.2f}% for every 100 square yards")
```

What you should see:

```text
Left wing: 11.6% of the passes, 1.21% for every 100 square yards
Middle: 5.5% of the passes, 1.73% for every 100 square yards
```

**What each line does**

- `wing` and `middle` are True for the passes that began there.
- `area` is length times width.
- The last number divides by the area. It says how busy each bit of ground was.

The wing has twice as many passes as the middle. It also has three times the ground. Yard for yard, the middle was busier. If you colour zones of different sizes by their count, the big ones win every time.

### Step 4. Draw it

**What and why.** Colour gives you the shape at a glance, and the number in each zone lets you check it.

```python
teams = [(leverkusen, "Bayer Leverkusen"), (opponents, "Their opponents")]
top = max(zone_shares(table).max() for table, _ in teams)

fig, ax = new_chart(
    "Leverkusen played 57% of their passes in the other half. Their opponents played 39%",
    "Where open-play passes began, Bundesliga 2023/24, all 34 matches. Each team attacks to the right",
    width=12.6, height=6.2)
ax.remove()

for place, (table, words) in enumerate(teams):
    left = 0.02 + place * 0.49
    ax = fig.add_axes([left, 0.15, 0.47, 0.57])
    draw_pitch(ax, colour="#9AA2AE")
    shares = zone_shares(table)
    ax.pcolormesh(ACROSS, DOWN, shares, cmap=BLUES, vmin=0, vmax=top, edgecolor="white", linewidth=1.5, zorder=0)
    for row in range(5):
        for column in range(6):
            ax.text(ACROSS[column] + 10, DOWN[row] + 8, f"{shares[row, column]:.1f}", ha="center", va="center",
                    fontsize=10, zorder=4,
                    bbox=dict(boxstyle="round,pad=0.15", color="white", alpha=0.6, linewidth=0))
    fig.text(left + 0.012, 0.77, words, fontsize=12.5, weight="semibold")
    fig.text(left + 0.012, 0.728, f"{len(table):,} passes", color=GREY)

fig.text(0.5, 0.115, "The number is the share of the passes that began in that zone, in %", ha="center", color=GREY)
add_credit(fig)
```

![Two pitches cut into 30 equal zones. Leverkusen began 57 percent of their passes in the opponents' half, and their opponents 39 percent](../../images/ch15-step-zone-map.png)

**What the new lines do**

- `vmin=0, vmax=top` fixes the two ends of the colour scale. Leave it out and each map picks its own, and then the same blue means two different things.
- The two loops go through every row and column. `ACROSS[column] + 10` is the middle of a zone that's 20 wide.
- `bbox=dict(...)` puts a pale patch behind the number, so a pitch line doesn't run through it.

### How to read it

Start with the two darkest zones on Leverkusen's side. They're just past the halfway line, one to the left of the centre circle and one to the right. Now find the darkest zone on the other side. It's in front of the opponents' own goal. Goal kicks aren't in here, so those are passes played with Leverkusen up the pitch and no easy way out.

Does every good team have a map like this? From one season of one team we can't say. To know what's special about a team, you have to put it next to the others.

## Chart 3: the map against the average

**The question:** Leicester City won the 2015/16 Premier League, and Arsenal came second. What was different about where they passed from?

Most teams' zone maps look alike. Everybody passes a lot around the halfway line. So we take away what everybody does, and draw what's left.

### Step 1. Open a whole season

**What and why.** An average needs all 20 teams, and that's 380 matches. In Colab this takes several minutes the first time. Start it and make a coffee.

```python
matches = get("matches/2/27.json")
league = open_play_passes(matches["match_id"])
print(f"{len(matches)} matches, {league['team'].nunique()} teams, {len(league):,} passes")
```

What you should see:

```text
380 matches, 20 teams, 329,685 passes
```

**What each line does**

- `open_play_passes` is the tool from chart 2. We only give it a longer list.
- `nunique()` counts how many different teams there are.

### Step 2. Work out the average team

**What and why.** We work out the shares for each team first, and then take the average of the 20 maps.

```python
shares = {team: zone_shares(table) for team, table in league.groupby("team")}
average = sum(shares.values()) / len(shares)
print(average.round(1))
```

What you should see:

```text
[[1.  2.8 5.1 5.4 4.1 2. ]
 [1.3 4.1 5.8 5.  3.3 1.1]
 [3.2 2.9 5.2 4.3 2.2 0.4]
 [1.4 3.8 5.6 5.1 3.3 1.1]
 [0.8 2.5 5.  5.7 4.3 2.1]]
```

**What each line does**

- `league.groupby("team")` splits the big table into 20 small ones.
- `{team: ... for team, table in ...}` makes a dictionary. You look up a team's name and get its 30 numbers.
- `sum(...) / len(shares)` adds up the 20 grids, box by box, and divides by 20.

Why not put all the passes in one heap and count once? Arsenal played many more passes than West Brom, so the heap would lean towards Arsenal. This way every team has the same say.

### Step 3. Take the average away

**What and why.** This is one small sum, and it's the whole idea of the chart.

```python
gap = shares["Leicester City"] - average
print(gap.round(1))
print("On the wings:", gap[[0, 4]].sum().round(1), " In the middle:", gap[1:4].sum().round(1))
```

What you should see:

```text
[[ 0.2  0.3  0.7  0.5  0.4  0.2]
 [-0.1 -0.6 -0.9 -0.9 -0.   0.1]
 [ 0.5  0.3 -0.1 -0.8 -0.3  0. ]
 [ 0.1 -0.2 -0.2 -0.3 -0.3 -0.1]
 [ 0.1 -0.1  0.3  0.7  0.4  0.2]]
On the wings: 3.6  In the middle: -3.6
```

**What each line does**

- Taking one grid from another works box by box. Above zero means Leicester passed from there more than the average team, and below zero means less.
- `gap[[0, 4]]` is the top row and the bottom row, which are the two wings. `gap[1:4]` is the three rows in between.

The two sums are opposites. They have to be. If you do more in one place, your share somewhere else goes down.

The numbers look small, and that's normal. Leicester are 0.9 points short in a zone that has about 5% of the average team's passes. That's nearly a fifth less.

### Step 4. Draw it

**What and why.** We need a new kind of colour scale. This one has white in the middle, for "the same as everybody", and a colour on each side.

```python
MORE_OR_LESS = LinearSegmentedColormap.from_list("more or less", ["#F79A6B", "white", "#6FAEF0"])
teams = [("Leicester City", "Leicester City, champions"), ("Arsenal", "Arsenal, second")]
limit = max(abs(shares[team] - average).max() for team, _ in teams)

def signed(number):
    return "0.0" if abs(number) < 0.05 else f"{number:+.1f}"

fig, ax = new_chart(
    "Leicester passed from the wings more than the average team. Arsenal used the middle",
    "Where open-play passes began, Premier League 2015/16, against the average of all 20 teams. Both attack to the right",
    width=12.6, height=6.2)
ax.remove()

for place, (team, words) in enumerate(teams):
    left = 0.02 + place * 0.49
    ax = fig.add_axes([left, 0.15, 0.47, 0.57])
    draw_pitch(ax, colour="#9AA2AE")
    gap = shares[team] - average
    ax.pcolormesh(ACROSS, DOWN, gap, cmap=MORE_OR_LESS, vmin=-limit, vmax=limit,
                  edgecolor="white", linewidth=1.5, zorder=0)
    for row in range(5):
        for column in range(6):
            ax.text(ACROSS[column] + 10, DOWN[row] + 8, signed(gap[row, column]), ha="center", va="center",
                    fontsize=10, zorder=4,
                    bbox=dict(boxstyle="round,pad=0.15", color="white", alpha=0.6, linewidth=0))
    fig.text(left + 0.012, 0.77, words, fontsize=12.5, weight="semibold")
    fig.text(left + 0.012, 0.728, f"{(league['team'] == team).sum():,} passes", color=GREY)

fig.text(0.5, 0.115, "Percentage points.  Blue: more than the average team.  Orange: less", ha="center", color=GREY)
add_credit(fig)
```

![Two pitches. Leicester are blue on the wings and orange in midfield. Arsenal are blue in the middle of the opponents' half and orange in their own half](../../images/ch15-step-average-map.png)

**What the new lines do**

- `limit` is the biggest gap on either map. We use it on both sides, `-limit` and `+limit`, so that zero is exactly white.
- `f"{number:+.1f}"` always prints the sign. `signed` also turns a tiny number like -0.02 into a plain 0.0, because "-0.0" looks silly.
- Blue and orange can be told apart by nearly everyone. Red and green can't, so avoid that pair.

### How to read it

Leicester's middle is orange, on both sides of the halfway line, and the wings are mostly blue. Arsenal are nearly the reverse: blue in the middle of the opponents' half, and orange in most of their own.

Three warnings before you use a map like this:

- **More doesn't mean more passes.** These are shares. Arsenal played about 7,700 more open-play passes than Leicester, so even in a zone where Leicester are blue, Arsenal may have passed more often.
- **Different doesn't mean better.** One of these teams won the league, and the other came second. The map can't tell you which style is right.
- **It says where the ball was, and not why.** A team that's often winning may be happy to let the opponents have the middle.

## Change it to your team

You've now built all three by hand. Next time you don't need to. The same charts are in the course file [heatmaps.py](https://github.com/HackrLife/football-data-visualisation-tutorial/blob/main/charts/heatmaps.py). The season is already open, so try another pair of teams.

```python
from heatmaps import difference_map

difference_map(league, ["Swansea City", "Newcastle United"],
               "Swansea passed from the right of midfield far more than the average team");
```

![Swansea City and Newcastle United against the league average, drawn with the course file](../../images/ch15-step-your-team.png)

- `league` is the table from chart 3, and the list has one or two team names.
- The next line is your title. Look at the chart **before** you write it.
- The `;` at the end only stops Colab from printing a line of text under the chart.

The other two work the same way.

```python
from heatmaps import heatmap, zone_map

heatmap(3869685, ["Ángel Fabián Di María Hernández", "Enzo Fernandez"], "Your title")
zone_map({"Arsenal": league[league["team"] == "Arsenal"],
          "West Brom": league[league["team"] == "West Bromwich Albion"]}, "Your title")
```

## If something looks wrong

| What you see | Why | The fix |
|---|---|---|
| The map is upside down | `histogram2d` got x first | Give it `y` first, then `x`, and the bins in the same order |
| A hot patch at a corner flag | Corners are in your table | Leave out the names in `SET_PIECES` |
| The pitch lines have gone | The colour is on top of them | `zorder=0` for the colour, and `draw_pitch` stays above |
| Two maps look equally dark, but the numbers differ | Each one chose its own scale | Give both the same `vmin` and `vmax` |
| Zero isn't white on the average map | The scale isn't the same length on both sides | `vmin=-limit, vmax=limit` |
| `429` or a long wait in chart 3 | GitHub is asking us to slow down | Leave it. `get_raw` waits and tries again |

## Practise it

Do these without looking back at the code for as long as you can.

1. Draw Messi's heatmap again and put the set pieces back in. Where does the picture change?
2. Make the zone map with three columns and three rows. What do you lose? What gets easier to say?
3. Pick a team from the 2015/16 season that you remember well. Write down what you expect their map to look like, and then draw it with `difference_map`.
4. Find a heatmap in a newspaper or on social media. Can you tell what they counted as a touch? Can you tell how many touches there were?

## The notebooks

1. **[Lesson](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/15-heatmaps-zones/lesson.ipynb).** All three charts, built a piece at a time. The last one opens a whole Premier League season, so give it a few minutes.
2. **[Test](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/15-heatmaps-zones/test.ipynb).** Eight exercises that mark themselves, from a World Cup final and a title-winning season.
3. **[Answers](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/15-heatmaps-zones/answers.ipynb).** Every exercise explained.

Before this: [chapter 14](../14-kinds-of-pass/chapter.md).

---

Data: [StatsBomb open data](https://github.com/statsbomb/open-data).

<img src="../../assets/statsbomb-logo.png" alt="Hudl StatsBomb" width="180">
