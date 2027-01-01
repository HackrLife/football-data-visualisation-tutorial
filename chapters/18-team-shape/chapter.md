# How to make an average position map in Python

Chapter 18 of 33 in the free [football data course](../../README.md). You can also [read it on barcafutbol.com](https://www.barcafutbol.com/analytics-course-18-team-shape/).

[![Open the lesson in Colab](https://img.shields.io/badge/Open%20in%20Colab-Lesson-F47230?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/18-team-shape/lesson.ipynb)
[![Open the test in Colab](https://img.shields.io/badge/Open%20in%20Colab-Test-257DE0?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/18-team-shape/test.ipynb)
[![Open the answers in Colab](https://img.shields.io/badge/Open%20in%20Colab-Answers-00B894?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/18-team-shape/answers.ipynb)

In the first half of the 2023 Women's World Cup final, Lauren Hemp of England touched the ball 16 times in open play. Work out the average of those 16 places and you get a spot in Spain's half, a little left of the middle. She never touched the ball within 15 yards of it.

Keep that in mind, because the average position map is one of the most shared pictures in football. Eleven circles on a pitch, and there's your team's shape. It's quick to make and quick to read. It's also easy to believe more than you should.

So in this chapter we build the map, and we build the check that tells you when to trust it. Then we use it on a real question. England changed their formation at half-time in that final. Can we see it?

There's one chart this time, made twice:

1. [One team, one half](#part-1-one-team-one-half): where each player's touches were on average
2. [Before and after](#part-2-before-and-after-a-change): the same team with a different formation

Each part is built in small steps. Every step has the same four parts: what we're doing and why, the code, what the new lines mean, and what you should see when you run it.

## Before you start

**How to follow along.** You need Google Colab, a free page that runs Python in your browser. [Open an empty notebook](https://colab.research.google.com/#create=true), copy the first grey box from this page into it, and press the play button beside it. The answer appears underneath. Then add a new box for the next piece of code. Go from top to bottom, because later boxes use what the earlier ones made.

If you'd rather not copy anything, press **Open in Colab** above. That notebook is this same page, with the code already in place.

**What you should know already.** [Chapter 11](../11-shots-and-chances/chapter.md) puts dots on a pitch. [Chapter 15](../15-heatmaps-zones/chapter.md) shows where a player's touches are, all of them and not only the average.

### Five words you need

| Word | What it means here |
|---|---|
| **Touch** | A pass, a shot, a take-on, or losing the ball under your feet, in open play |
| **Average position** | The average of all the places where a player had those touches |
| **Formation** | The shape on the team sheet, such as 4-2-3-1. Read it from the back: four defenders, two midfielders, three ahead of them, one forward |
| **Tactical shift** | StatsBomb's name for a change of formation during the match |
| **Window** | Our word for the stretch of the match we look at, from one moment to another |

### What the map shows, and what it doesn't

| It shows | It doesn't show |
|---|---|
| Where a player had the ball, on average | Where the player stood the rest of the time |
| Who was further forward than whom | How much a player moved about |
| If a team played high or deep with the ball | What the team looked like without it |

**When to leave it out.** Don't draw it for a player who was on for ten minutes. And don't draw it for a whole match in which the team changed its shape halfway, because then you get an average of two shapes that nobody played.

### Get the tools ready

**What and why.** We fetch three small files made for this course, then tell Python which parts of them we want. You do this once, at the top of the notebook.

```python
import urllib.request
import numpy as np
import pandas as pd

COURSE = "https://raw.githubusercontent.com/HackrLife/football-data-visualisation-tutorial/main/"
for file in ["charts/course_style.py", "charts/course_data.py", "charts/team_shape.py"]:
    urllib.request.urlretrieve(COURSE + file, file.split("/")[-1])

from course_style import new_chart, add_credit, draw_pitch, INK, GREY, BLUE, BLUE_SOFT, ORANGE
from course_data import get, get_raw

print("Ready.")
```

What you should see:

```text
Ready.
```

**What each part does**

- `pandas` handles tables and `numpy` does the arithmetic.
- The `for` loop goes round three times and downloads one file each time.
- The words in capitals are colours. `get` opens a StatsBomb file as a table, and `get_raw` opens it as a plain list.

## Part 1: one team, one half

**The question:** Where did each England player have the ball in the first half?

### Step 1. Find out when the team changed

**What and why.** Before any averages, we need a stretch of the match with the same eleven players in the same formation. The file has a row for every line-up, substitution and change of shape.

```python
events = get("events/3906390.json")
changes = events[events["type.name"].isin(["Starting XI", "Tactical Shift", "Substitution"])]
england = changes[changes["team.name"] == "England Women's"]
england[["period", "minute", "second", "type.name", "tactics.formation", "player.name", "substitution.replacement.name"]]
```

What you should see:

```text
      period  minute  second       type.name  tactics.formation    player.name substitution.replacement.name
1          1       0       0     Starting XI             3412.0            NaN                           NaN
1914       2      45       0    Substitution                NaN    Rachel Daly                   Chloe Kelly
1915       2      45       0    Substitution                NaN  Alessia Russo                  Lauren James
1916       2      45       0  Tactical Shift             4231.0            NaN                           NaN
3053       2      86      43    Substitution                NaN     Ella Toone               Bethany England
3071       2      87      31  Tactical Shift             3412.0            NaN                           NaN
```

**What each line does**

- `3906390` is the number of the final, Spain 1-0 England.
- `tactics.formation` is the formation without the dashes. `3412` means 3-4-1-2.
- On a substitution, `player.name` is the player who goes off and the last column is the one who comes on.

Read the rows in order. England start with three at the back. At half-time two players go off, and the formation becomes 4-2-3-1. In the 87th minute Ella Toone goes off, and then they go back to three at the back.

So there are two clean windows: the whole first half, and the second half up to that substitution. The first one is our window for now.

### Step 2. Collect the touches

**What and why.** We keep the moments when an England player did something with the ball. Corners, throw-ins and free kicks go, because those places are fixed by the rules and not chosen by the player.

```python
TOUCHES = ["Pass", "Shot", "Dribble", "Miscontrol", "Dispossessed"]
SET_PIECES = ["Corner", "Free Kick", "Throw-in", "Goal Kick", "Kick Off"]

open_play = events[events["type.name"].isin(TOUCHES) & ~events["pass.type.name"].isin(SET_PIECES)
                   & (events["shot.type.name"].isna() | events["shot.type.name"].eq("Open Play"))]
touches = pd.DataFrame({
    "team": open_play["team.name"], "player": open_play["player.name"], "period": open_play["period"],
    "clock": open_play["minute"] * 60 + open_play["second"],
    "x": open_play["location"].str[0], "y": open_play["location"].str[1]})

first = touches[(touches["team"] == "England Women's") & (touches["period"] == 1)]
print(len(first), "touches by", first["player"].nunique(), "players")
```

What you should see:

```text
194 touches by 11 players
```

**What each line does**

- `~` means "not", so set-piece passes are thrown out.
- A pass has no shot type, so `.isna()` lets it through. A shot has to be from open play.
- `clock` is the time in seconds. We'll need it in part 2.
- `nunique()` counts different names. Eleven is right. If you saw twelve, there'd be a substitute in your window.

### Step 3. Take the averages

**What and why.** One row for each player: how many touches, and the average x and y.

```python
average = first.groupby("player").agg(touches=("x", "size"), x=("x", "mean"), y=("y", "mean"))
average.sort_values("x").round(1)
```

What you should see:

```text
                      touches     x     y
player                                   
Mary Alexandra Earps       10  12.5  45.8
Millie Bright              16  33.1  44.6
Alex Greenwood             22  37.7  25.0
Jessica Carter             20  39.3  67.2
Keira Walsh                24  44.9  44.6
Rachel Daly                13  51.2  12.3
Georgia Stanway            14  54.6  58.4
Ella Toone                 14  61.0  38.7
Lucy Bronze                24  61.0  71.2
Alessia Russo              21  68.2  63.2
Lauren Hemp                16  78.2  35.6
```

**What each line does**

- `groupby("player")` puts each player's touches together.
- `.agg(...)` makes three columns. `size` counts the rows and `mean` is the average.
- `sort_values("x")` puts the player nearest to her own goal at the top.

**Check it by hand.** The goalkeeper should be first, and she is. Then come the three centre-backs: Bright, Greenwood and Carter. The two forwards, Russo and Hemp, are last. The numbers agree with the team sheet, and that's a good sign that x and y are the right way round.

### Step 4. Ask if the average is honest

**What and why.** An average can land in a place where nothing happened. If you have one foot in ice and the other in boiling water, on average you're comfortable. So for each player we count how many touches were within 15 yards of her average.

```python
def near_average(his):
    away = np.hypot(his["x"] - his["x"].mean(), his["y"] - his["y"].mean())
    return (away <= 15).mean()

average["near"] = [near_average(table) for _, table in first.groupby("player")]
average.sort_values("near")[["touches", "near"]].round(2)
```

What you should see:

```text
                      touches  near
player                             
Lauren Hemp                16  0.00
Alessia Russo              21  0.05
Ella Toone                 14  0.07
Alex Greenwood             22  0.09
Georgia Stanway            14  0.14
Rachel Daly                13  0.23
Keira Walsh                24  0.33
Lucy Bronze                24  0.38
Jessica Carter             20  0.40
Millie Bright              16  0.44
Mary Alexandra Earps       10  1.00
```

**What each line does**

- `np.hypot(across, down)` is the straight-line distance, worked out from the two sides. It's Pythagoras.
- `away <= 15` is True for the touches close to the average, and `.mean()` turns that into a share.
- The list goes through the players one by one, in the same order as the table.

Look how low these are. For the goalkeeper it's 1.0, every touch. For nobody else is it even half. And at the top of the list is Hemp, with 0.

### Step 5. Look at the worst one

**What and why.** A zero deserves a picture. We draw all of Hemp's touches, and her average on top.

```python
hemp = first[first["player"] == "Lauren Hemp"]
middle_x, middle_y = hemp["x"].mean(), hemp["y"].mean()

fig, ax = new_chart(
    "Lauren Hemp's average position is a place she never touched the ball",
    "Open-play touches, first half of the 2023 World Cup final. England attack to the right",
    width=9, height=6.9)
draw_pitch(ax)
ring = np.linspace(0, 2 * np.pi, 100)
ax.plot(middle_x + 15 * np.cos(ring), middle_y + 15 * np.sin(ring), color=ORANGE, linestyle="--", zorder=3)
ax.scatter(hemp["x"], hemp["y"], s=70, color=BLUE, edgecolor=INK, zorder=4)
ax.scatter(middle_x, middle_y, s=260, marker="*", color=ORANGE, edgecolor=INK, zorder=5)
ax.text(middle_x, middle_y + 6.5, "her average", ha="center", va="center")
fig.text(0.5, 0.105, "The dashed circle is everything within 15 yards of the average", ha="center", color=GREY)
add_credit(fig)
```

![Lauren Hemp's 16 touches in the first half, in two groups: one by the left touchline and one near Spain's penalty area. Her average is in the empty space between them](../../images/ch18-step-hemp.png)

**What the new lines do**

- `ring` is 100 steps around a circle. `np.cos` and `np.sin` turn each step into a place on it, 15 yards out.
- `marker="*"` draws a star.
- In the text, `+ 6.5` is further **down** the page, because y is counted from the top.

Mostly she had the ball deep by the left touchline, or near Spain's box. The average is in between, in an empty space. A reader who only sees the average would put her in the wrong place.

That doesn't make the map useless. It means a circle on it stands for the middle of a player's work, and not for a spot where the player stood.

### Step 6. Draw the eleven

**What and why.** A circle for each player with the shirt number inside. The more touches, the bigger the circle. Names would bump into each other, so we put them underneath.

```python
shirts = {player["player_name"]: player["jersey_number"]
          for team in get_raw("lineups/3906390.json") for player in team["lineup"]}

def draw_shape(ax, table):
    draw_pitch(ax)
    average = table.groupby("player").agg(touches=("x", "size"), x=("x", "mean"), y=("y", "mean"))
    for name, one in average.iterrows():
        few = one["touches"] < 10
        ax.scatter(one["x"], one["y"], s=130 + 11 * one["touches"], color="white" if few else BLUE_SOFT,
                   edgecolor=BLUE, linewidth=1.3, linestyle="--" if few else "-", zorder=4)
        ax.text(one["x"], one["y"] + 0.2, shirts[name], ha="center", va="center", fontsize=10,
                weight="semibold", zorder=5)
    people = sorted((shirts[name], name.split()[-1]) for name in average.index)
    return [f"{number} {name}" for number, name in people]

fig, ax = new_chart(
    "England had three at the back, and Hemp and Russo furthest forward",
    "Average place of each player's open-play touches, first half of the 2023 World Cup final. Attack to the right",
    width=9.4, height=7.4)
ax.set_position([0.02, 0.21, 0.96, 0.66])
names = draw_shape(ax, first)
fig.text(0.5, 0.135, "   ".join(names[:6]) + "\n" + "   ".join(names[6:]), ha="center", va="center",
         linespacing=1.5)
add_credit(fig)
```

![England's average positions in the first half. Three centre-backs in their own half, Hemp and Russo furthest forward](../../images/ch18-step-first-half.png)

**What the new lines do**

- `shirts` is a dictionary from the line-up file. Give it a name and it gives you the number.
- `s=130 + 11 * one["touches"]` sets the size. The 130 makes sure that the number always fits.
- `few` marks players with fewer than ten touches. They get a white circle with a dashed edge, which says "don't lean on this one".
- `name.split()[-1]` takes the last word of the name. That works for this England team. It doesn't work for many Spanish or Brazilian players, so for other teams check the names.
- `return` hands back the list of names, so we can write them under the pitch.

Nobody is dashed this time. Ten touches is the fewest in this half, by the goalkeeper.

## Part 2: before and after a change

**The question:** England went in at half-time 1-0 down. They took off two players and changed from 3-4-1-2 to 4-2-3-1. What did that look like on the pitch?

### Step 1. Cut out the second window

**What and why.** The second window starts with the second half and stops when Toone goes off. In step 1 of part 1 that was minute 86, second 43. After that the eleven isn't the same any more.

```python
stop = 86 * 60 + 43
second = touches[(touches["team"] == "England Women's") & (touches["period"] == 2) & (touches["clock"] < stop)]
print(len(second), "touches by", second["player"].nunique(), "players")
```

What you should see:

```text
151 touches by 11 players
```

**What each line does**

- `86 * 60 + 43` turns the moment into seconds, so we can compare it with `clock`.

Eleven players again. If you forget the last condition you get twelve, and Millie Bright ends up much too far forward: England used her as a forward for the last part of the match.

### Step 2. Measure how far the team moved

**What and why.** Is there anything to see? One number first: the average x of all the touches in each window.

```python
for words, table in [("First half", first), ("Second half", second)]:
    print(f"{words}: {table['x'].mean():.1f} yards from their own goal line")

both = pd.DataFrame({"before": first.groupby("player")["y"].mean(), "after": second.groupby("player")["y"].mean()})
both["moved"] = (both["after"] - both["before"]).abs()
both.dropna().sort_values("moved", ascending=False).head(3).round(1)
```

What you should see:

```text
First half: 50.4 yards from their own goal line
Second half: 61.0 yards from their own goal line
                      before  after  moved
player                                    
Jessica Carter          67.2   17.0   50.2
Ella Toone              38.7   52.9   14.2
Mary Alexandra Earps    45.8   33.6   12.1
```

**What each line does**

- The loop prints the average x before and after.
- `both` puts each player's average y next to each other. y is the place from left to right.
- `.abs()` drops the minus sign, so it's a distance whichever way she went.
- `.dropna()` leaves out players who were only in one of the windows.

The whole team moved up by more than ten yards. And one player went right across the pitch: Jessica Carter, by 50 yards. She went from right centre-back to left-back.

### Step 3. Draw the two windows side by side

**What and why.** Same rules, same circle sizes, two pitches. A dashed orange line marks the average of all the touches, so the eye can see how far the team moved.

```python
windows = [(first, "First half, 3-4-1-2"), (second, "Second half until the 87th minute, 4-2-3-1")]

fig, ax = new_chart(
    "After half-time, England's average touch was more than ten yards further forward",
    "Average place of each player's open-play touches, 2023 World Cup final. England attack to the right",
    width=12.6, height=6.9)
ax.remove()

for place, (table, words) in enumerate(windows):
    left = 0.02 + place * 0.49
    ax = fig.add_axes([left, 0.235, 0.47, 0.51])
    names = draw_shape(ax, table)
    middle = table["x"].mean()
    ax.plot([middle, middle], [0, 80], color=ORANGE, linewidth=1.6, linestyle="--", zorder=2)
    fig.text(left + 0.235, 0.19, "   ".join(names[:6]) + "\n" + "   ".join(names[6:]), ha="center",
             va="center", linespacing=1.5, fontsize=10)
    fig.text(left + 0.012, 0.805, words, fontsize=12.5, weight="semibold")
    fig.text(left + 0.012, 0.768, f"{len(table)} touches. The average one was {middle:.0f} yards from their own goal line",
             color=GREY)

fig.text(0.5, 0.1, "A bigger circle is more touches, and dashed is fewer than 10.  Orange line: the average of all the touches",
         ha="center", color=GREY)
add_credit(fig)
```

![England's average positions before and after half-time. The average touch moved from 50 to 61 yards from their own goal line, and number 16, Carter, moved from the right side to the left](../../images/ch18-step-before-after.png)

**What the new lines do**

- `draw_shape` does the work we wrote in part 1. We only give it another table.
- `ax.plot([middle, middle], [0, 80])` draws a straight line from the top of the pitch to the bottom.

### How to read it

Find number 16 first. Before the break, Carter is in the bottom left, the right side of the back three. After it she's at the top, on the left and past halfway. That's the change of formation, in one player.

Now look at the orange lines. The whole team had the ball further up. Bright and Greenwood, 6 and 5, are nearer to the halfway line, and Hemp is further forward than anyone was before.

Look at 4, 8 and 10 in the second picture, all bunched up in the middle. It looks as if they were standing on each other's toes. They weren't. Three averages can land close together even when the players are far apart most of the time. Toone's circle is dashed too, with only nine touches.

And now the question that matters most. Was it the new formation that moved them up? We can't tell. They were also losing, and Spain had a lead to protect. Either of those pushes a team forward by itself. The map shows **that** it happened. It can't show why.

## Change it to your team

You've now built it by hand. Next time you don't need to. The same chart is in the course file [team_shape.py](https://github.com/HackrLife/football-data-visualisation-tutorial/blob/main/charts/team_shape.py). Here are both teams in the first half of the Euro 2024 final.

```python
from team_shape import shape_map

shape_map(3943043, [("Spain", "Spain", 1), ("England", "England", 1)],
          "In the first half, Spain's average touch was nine yards further forward than England's",
          "Average place of each player's open-play touches, Euro 2024 final. Each team attacks to the right");
```

![Average positions of Spain and England in the first half of the Euro 2024 final. Spain's average touch was 62 yards from their own goal line and England's 53](../../images/ch18-step-your-teams.png)

- `3943043` is the match number. Each bracket has a heading, the team's name in the data, and the half.
- The next line is your title. Look at the chart **before** you write it.
- The `;` at the end only stops Colab from printing a line of text under the chart.

Look at England's 9 and 11, Harry Kane and Phil Foden, almost on top of each other. Neither of them had a single touch within 15 yards of his average in that half.

To pick your own window, look at the changes first. Then add two minutes to the bracket.

```python
from team_shape import shape_changes

print(shape_changes(3943043))
shape_map(3943043, [("Spain before Rodri went off", "Spain", 1), ("Spain after", "Spain", 2, 45, 67.3)], "Your title")
```

## If something looks wrong

| What you see | Why | The fix |
|---|---|---|
| Twelve players or more | There's a substitution in your window | Stop before it, or start after it |
| Everybody is near the middle of the pitch | You took the whole match, or players who moved around a lot | A shorter window, and check `near` |
| Full-backs pulled towards a corner flag | Corners and throw-ins are still in there | Leave out the names in `SET_PIECES` |
| A player in a strange place | Too few touches | Look at the count. Under ten, mark it |
| The team seems to play the wrong way | You turned the pitch round for the second half | Don't. StatsBomb has both halves going left to right |
| A player has the wrong surname | The last word isn't always the surname | Write the short names yourself |

## Practise it

Do these without looking back at the code for as long as you can.

1. Draw Spain's first half in the same final. Which two players are on the left, close together, and what does that tell you?
2. Draw England for the whole match, without a window. Where does Carter end up? Did she ever play there?
3. Use the median and not the mean. Which circles move most?
4. Take a match you remember well. Before you draw it, sketch on paper where you think the eleven will be. Then compare.

## The notebooks

1. **[Lesson](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/18-team-shape/lesson.ipynb).** The whole chart, built a piece at a time from the 2023 World Cup final.
2. **[Test](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/18-team-shape/test.ipynb).** Eight exercises that mark themselves, from the Euro 2024 final.
3. **[Answers](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/18-team-shape/answers.ipynb).** Every exercise explained.

Before this: [chapter 17](../17-duels/chapter.md).

---

Data: [StatsBomb open data](https://github.com/statsbomb/open-data).

<img src="../../assets/statsbomb-logo.png" alt="Hudl StatsBomb" width="180">
