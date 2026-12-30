# How to read StatsBomb event data: line-ups, events and coordinates

Chapter 4 of 33 in the free [football data course](../../README.md). You can also [read it on barcafutbol.com](https://www.barcafutbol.com/analytics-course-4-reading-data/).

[![Open the lesson in Colab](https://img.shields.io/badge/Open%20in%20Colab-Lesson-F47230?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/04-reading-data/lesson.ipynb)
[![Open the test in Colab](https://img.shields.io/badge/Open%20in%20Colab-Test-257DE0?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/04-reading-data/test.ipynb)
[![Open the answers in Colab](https://img.shields.io/badge/Open%20in%20Colab-Answers-00B894?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/04-reading-data/answers.ipynb)

In the 29th minute of the 2023 Women's World Cup final, Lucy Bronze carried the ball off England's right wing and into the centre circle. She lost it there. Eleven seconds after Spain picked it up, Olga Carmona had scored the only goal of the game.

The data file for that match has 3,581 rows. The goal and everything that led to it fits in about fifteen of them. On this page we find those fifteen, read them like commentary, and draw them:

![A pitch showing Bronze's run from the wing into the centre circle in orange, and Spain's move through the area she left in blue](../../images/ch04-carmona-goal.png)

We'll do it in four parts:

1. [Find your way round the pitch](#part-1-find-your-way-round-the-pitch)
2. [Find out who played](#part-2-find-out-who-played)
3. [Follow one goal](#part-3-follow-one-goal) through the data
4. [Draw it](#part-4-draw-the-goal)

## Before you start

### How to follow along

You need Google Colab, a free page that runs Python in your browser. [Open an empty notebook](https://colab.research.google.com/#create=true), copy the first grey box from this page into it, and press the play button beside it. Then add a new box for the next piece of code. Go from top to bottom, because later boxes use what the earlier ones made.

If you'd rather not copy anything, press **Open in Colab** above. That notebook is this same page, with the code already in place.

### What you should know already

How to open a match file and filter a table, from [chapter 3](../03-getting-data/chapter.md).

### Three files, three jobs

You met StatsBomb's drawers in chapter 3. Here is what each one is good for.

- **Matches.** One row for each game: the date, the teams, the score. Use it to find a game, and to check your work against the score.
- **Line-ups.** Everyone named in each squad, with shirt numbers, positions and when they played.
- **Events.** One row for each thing that happened, in order. Nearly every chart in this course starts here.

## Get the tools ready

```python
import urllib.request
import pandas as pd
import requests

COURSE = "https://raw.githubusercontent.com/HackrLife/football-data-visualisation-tutorial/main/"
urllib.request.urlretrieve(COURSE + "charts/course_style.py", "course_style.py")
from course_style import new_chart, add_credit, draw_pitch, BLUE, BLUE_SOFT, ORANGE, ORANGE_SOFT, GREY

print("Ready.")
```

What you should see:

```text
Ready.
```

This is the same start as chapter 3, with one new tool from the course's own file: `draw_pitch`, which draws a football pitch.

## Part 1: find your way round the pitch

StatsBomb describes every spot on the pitch with two numbers, always in the same order.

![A pitch with its corners numbered from (0, 0) at the top left to (120, 80) at the bottom right](../../images/ch04-pitch-numbers.png)

- The first, **x**, runs from 0 at a team's own goal line to 120 at the goal they attack.
- The second, **y**, runs from 0 to 80 across the pitch.

Look at which way y runs. It starts at the top, like the lines on this page. The numbers are the same for every match, whatever the size of the real pitch. One unit is about a yard, which is good enough for a feel of distance.

### Step 1. Write down five touches

**What and why.** We start with five touches by Amara, who plays for our made-up club, Riverside Rovers. With only five you can check every one by eye.

```python
touches = pd.DataFrame({
    "touch": ["A", "B", "C", "D", "E"],
    "x": [12, 45, 60, 88, 109],
    "y": [40, 10, 40, 70, 36],
})
touches
```

What you should see:

```text
  touch    x   y
0     A   12  40
1     B   45  10
2     C   60  40
3     D   88  70
4     E  109  36
```

`pd.DataFrame({...})` makes a table from lists. Each name in quote marks becomes a column.

Before you run the next box, guess. Where is touch A? Which wing is touch B on?

### Step 2. Put them on a pitch

```python
fig, ax = new_chart("Five touches on a pitch", "Riverside Rovers attack from left to right", width=9, height=7)
draw_pitch(ax)

ax.scatter(touches["x"], touches["y"], s=330, color=BLUE_SOFT, edgecolor=BLUE, linewidth=1.5, zorder=3)
for _, touch in touches.iterrows():
    ax.text(touch["x"], touch["y"], touch["touch"], ha="center", va="center", zorder=4)

add_credit(fig, practice=True)
```

![Five touches marked A to E on a pitch. A is on the left penalty spot, B near the top touchline, C on the centre spot, D near the bottom touchline and E in front of the right goal](../../images/ch04-step-touches.png)

**What each line does**

- `new_chart` starts the chart, and `draw_pitch(ax)` puts the pitch on it.
- `ax.scatter` puts a dot at each x and y. `s` is the size of the dot.
- `zorder` decides what goes on top. The dots are 3 and the letters are 4, so the letters aren't hidden.
- `iterrows` walks through the table one row at a time, so that each dot gets its letter. It hands back two things, a row number and the row. We don't need the number, and `_` is how people write "I'm not using this one".
- `practice=True` marks the chart as made-up data.

### Step 3. Check your guess

A is on Amara's own penalty spot, at (12, 40). C is the centre spot, at (60, 40). E is in front of the other goal.

B is on the **left** wing, and that catches people out. In school maths, y counts up from the bottom. Here it counts down from the top. Someone attacking from left to right has the left touchline at y = 0 and the right touchline at y = 80.

`draw_pitch` turns the axis over for you. If you draw a pitch without doing that, every left winger in your chart plays on the right and nothing warns you.

Other companies use other scales. If you ever mix sources, look this up before you draw anything.

### Now you try

1. Move touch E to the corner of the pitch where Amara would take a corner from the right wing. Which two numbers do you need?
2. Add a sixth touch, F, on the edge of the centre circle. The circle has a radius of 10. (Each of the three lists needs one more value.)

## Part 2: find out who played

On to a real match. The 2023 Women's World Cup final is match 3906390, and Spain beat England 1-0.

### Step 1. Open the line-ups

**What and why.** The line-ups are in a file of their own. It has boxes inside boxes inside boxes: two teams, each with a list of people, each with a list of positions they played. That is hard to flatten, so this time we leave it in its original shape and look inside.

```python
DATA = "https://raw.githubusercontent.com/statsbomb/open-data/master/data/"

def get_raw(path):
    answer = requests.get(DATA + path)
    answer.raise_for_status()
    return answer.json()

def get(path):
    return pd.json_normalize(get_raw(path))

lineups = get_raw("lineups/3906390.json")
for team in lineups:
    print(team["team_name"], "named", len(team["lineup"]), "players")
```

What you should see:

```text
England Women's named 23 players
Spain Women's named 23 players
```

**What each line does**

- `get_raw` fetches a file and leaves the boxes as they are.
- `get` is the function from chapter 3. It does the same and then flattens the result into a table.
- `team["lineup"]` opens the box called "lineup" inside each team. It is a list, so `len` counts it.

### Step 2. Look at one player

**What and why.** Before you write code for 46 players, see what the file says about one. We take Spain's number 6.

```python
spain = lineups[1]["lineup"]
bonmati = [person for person in spain if person["jersey_number"] == 6][0]
bonmati
```

What you should see:

```text
{'player_id': 15284, 'player_name': 'Aitana Bonmati Conca', 'player_nickname': 'Aitana Bonmati', 'jersey_number': 6, 'country': {'id': 214, 'name': 'Spain'}, 'cards': [], 'positions': [{'position_id': 13, 'position': 'Right Center Midfield', 'from': '00:00', 'to': None, 'from_period': 1, 'to_period': None, 'start_reason': 'Starting XI', 'end_reason': 'Final Whistle'}]}
```

- `lineups[1]` is the second team, because Python counts from 0.
- The line in square brackets is a loop squeezed into one line: "each person in Spain's list, if their shirt number is 6". The `[0]` takes the first one found.

Read it slowly and it makes sense. Her full name, the name she is known by, her shirt number, her country. Then `positions`, a list with one entry for each spell in a position. Aitana Bonmatí has one entry. She started in midfield, at 00:00, and `None` in the `to` line means she was still there at the final whistle.

### Step 3. Keep the ones who played

**What and why.** Someone who never came on has an empty list of positions. That gives us a way to find out who played.

```python
rows = []
for team in lineups:
    for person in team["lineup"]:
        if person["positions"]:                      # an empty list counts as False
            first = person["positions"][0]
            rows.append([team["team_name"], person["jersey_number"], person["player_name"],
                         first["position"], first["start_reason"], first["from"]])

played = pd.DataFrame(rows, columns=["team", "shirt", "player", "position", "how", "from"])
print(played.groupby("team").size())
played[played["team"] == "Spain Women's"]
```

What you should see:

```text
team
England Women's    14
Spain Women's      14
dtype: int64
             team  shirt                            player                   position                           how   from
14  Spain Women's     11            Alexia Putellas Segura                  Left Wing  Substitution - On (Tactical)  89:38
15  Spain Women's     10          Jennifer Hermoso Fuentes  Center Attacking Midfield                   Starting XI  00:00
16  Spain Women's      8  María Francesca Caldentey Oliver                  Left Wing                   Starting XI  00:00
17  Spain Women's      4           Irene Paredes Hernandez          Right Center Back                   Starting XI  00:00
18  Spain Women's      6              Aitana Bonmati Conca      Right Center Midfield                   Starting XI  00:00
19  Spain Women's     14               Laia Codina Panedas           Left Center Back                   Starting XI  00:00
20  Spain Women's     23        Catalina Thomas Coll Lluch                 Goalkeeper                   Starting XI  00:00
21  Spain Women's      2                Ona Batlle Pascual                 Right Back                   Starting XI  00:00
22  Spain Women's      5                 Ivana Andrés Sanz           Left Center Back    Substitution - On (Injury)  72:42
23  Spain Women's      3           Teresa Abelleira Dueñas    Left Defensive Midfield                   Starting XI  00:00
24  Spain Women's     19              Olga  Carmona García                  Left Back                   Starting XI  00:00
25  Spain Women's     12          Oihane Hernández Zurbano                 Right Wing  Substitution - On (Tactical)  59:29
26  Spain Women's     17         Alba María Redondo Ferrer                 Right Wing                   Starting XI  00:00
27  Spain Women's     18         Salma Paralluelo Ayingono             Center Forward                   Starting XI  00:00
```

**What each line does**

- Two loops, one inside the other. For each team, go through each person.
- `if person["positions"]:` is a yes when the list has something in it.
- `first` is the first position they played, and `rows.append([...])` keeps six facts about it.
- `pd.DataFrame(rows, columns=[...])` turns the list into a table, as in chapter 3.

Fourteen players each: eleven starters and three substitutes. The `how` column tells you which is which, and `from` shows when each substitute came on.

Notice the names. The file gives full legal names, so a player you know by a short name may be listed under a much longer one. Mariona Caldentey is María Francesca Caldentey Oliver. We sort that out in [chapter 5](../05-cleaning/chapter.md).

### Now you try

1. Show England's players instead. Lucy Bronze started in which position?
2. Keep only the substitutes. (The starters all have `"Starting XI"` in the `how` column, and `!=` means "is not equal to".)
3. Look at shirt number 11 for Spain. When did she come on?

## Part 3: follow one goal

### Step 1. Open the events

```python
events = get("events/3906390.json")
print(f"{len(events):,} rows and {len(events.columns)} columns")
```

What you should see:

```text
3,581 rows and 120 columns
```

Well over a hundred columns, and you need only a handful to read a match. These are the ones to know.

| Column | What it tells you |
|---|---|
| `period`, `minute`, `second` | when it happened |
| `team.name`, `player.name` | who did it |
| `type.name` | what they did |
| `location` | where they were, as `[x, y]` |
| `possession` | which spell of possession it belongs to |

Most of the others belong to one kind of event only. A pass has a receiver and a shot has an outcome, so on any one row most of the columns are empty. That's normal.

### Step 2. Find the goal and its attack

**What and why.** `possession` is a counter. It goes up as the ball changes hands, so all the events in one attack share a number. Find the goal, read off its number, and that number pulls out the whole attack.

```python
goal = events[events["shot.outcome.name"] == "Goal"].iloc[0]
print(goal["player.name"], "scored in possession", goal["possession"])

attack = events[events["possession"] == goal["possession"]]
attack[["minute", "second", "team.name", "player.name", "type.name", "location"]]
```

What you should see:

```text
Olga  Carmona García scored in possession 66
      minute  second        team.name                       player.name      type.name       location
1155      28      19    Spain Women's           Teresa Abelleira Dueñas  Ball Recovery   [56.6, 49.8]
1156      28      19    Spain Women's           Teresa Abelleira Dueñas          Carry   [56.6, 49.8]
1157      28      21  England Women's                       Rachel Daly       Pressure   [50.3, 26.3]
1158      28      22    Spain Women's           Teresa Abelleira Dueñas           Pass   [68.8, 52.5]
1159      28      24    Spain Women's  María Francesca Caldentey Oliver  Ball Receipt*   [82.9, 12.2]
1160      28      24    Spain Women's  María Francesca Caldentey Oliver          Carry   [82.9, 12.2]
1161      28      27    Spain Women's  María Francesca Caldentey Oliver           Pass   [92.9, 22.7]
1162      28      28    Spain Women's              Olga  Carmona García  Ball Receipt*  [107.1, 24.5]
1163      28      28  England Women's                     Alessia Russo       Pressure   [22.2, 56.9]
1164      28      29    Spain Women's              Olga  Carmona García           Shot  [107.1, 24.5]
1165      28      30  England Women's              Mary Alexandra Earps    Goal Keeper    [2.1, 43.7]
```

- The first line filters for goals, and `.iloc[0]` takes the first row it finds.
- `attack` is every event with the same possession number.

### Step 3. Read it like commentary

An event is a sentence. Who did what, where and when. The type of event is the verb:

- `Ball Recovery` is picking up a loose ball.
- `Carry` is moving with the ball at your feet.
- `Pressure` is closing somebody down.
- `Ball Receipt*` is taking a pass. StatsBomb puts the star in the name, so you have to type it too.

Now go from top to bottom. Teresa Abelleira picks up a loose ball. She carries it forward, with Rachel Daly pressing her, and passes. Mariona Caldentey receives it, runs with it, and passes. Olga Carmona receives it and shoots before Alessia Russo can get to her. The last row is Mary Earps, the goalkeeper, beaten.

That took eleven seconds.

### Step 4. Find out why the ball was loose

**What and why.** Look at the end of the possession before.

```python
before = events[events["possession"] == goal["possession"] - 1].tail(4)
before[["minute", "second", "team.name", "player.name", "type.name", "location", "pass.outcome.name"]]
```

What you should see:

```text
      minute  second        team.name           player.name      type.name      location pass.outcome.name
1151      28      12  England Women's           Lucy Bronze          Carry  [27.6, 70.4]               NaN
1152      28      18  England Women's           Lucy Bronze           Pass  [62.3, 38.4]        Incomplete
1153      28      18  England Women's            Ella Toone  Ball Receipt*  [64.6, 28.7]               NaN
1154      28      18    Spain Women's  Aitana Bonmati Conca          Block  [55.1, 44.2]               NaN
```

- `goal["possession"] - 1` is the number of the possession before.
- `.tail(4)` keeps the last four rows, as `.head` keeps the first.

Lucy Bronze had carried the ball and tried a pass that was `Incomplete`. Bonmatí blocked it.

### Step 5. See where things ended up

**What and why.** `location` is where an event starts. Passes, carries and shots each have their own column for where they end: `pass.end_location`, `carry.end_location` and `shot.end_location`. We need those to draw arrows.

```python
bronze_run = before.iloc[0]
bronze_pass = before.iloc[1]
print("Run: ", bronze_run["location"], "to", bronze_run["carry.end_location"])
print("Pass:", bronze_pass["location"], "to", bronze_pass["pass.end_location"])
print("Seconds running:", round(bronze_run["duration"], 1))
```

What you should see:

```text
Run:  [27.6, 70.4] to [62.3, 38.4]
Pass: [62.3, 38.4] to [65.0, 35.9]
Seconds running: 6.3
```

She set off at (27.6, 70.4), deep on her own right wing, and ended in the centre circle at (62.3, 38.4).

### Now you try

1. Which kinds of event does StatsBomb record most? Try `events["type.name"].value_counts()`.
2. Pick a possession number between 1 and 100 and read that attack like commentary.

## Part 4: draw the goal

### Step 1. Notice the puzzle

Bronze's pass ended at about (65, 36). Bonmatí blocked it at about (55, 44). It was the same ball in the same place, so why are the numbers different?

![Two pitches. In England's view the pass ends at (65.0, 35.9). In Spain's view the block is at (55.1, 44.2)](../../images/ch04-two-views.png)

Because StatsBomb writes every event from the point of view of the team that did it. **Each team always attacks from left to right, towards x = 120, in both halves.** That is handy when you look at one team. A right winger's touches all land on one side, and you never have to think about which half it was.

With two teams on one pitch, you have to turn one of them round.

### Step 2. Turn a spot round

**What and why.** Turning the pitch round means counting from the other end and from the other side: 120 minus x, and 80 minus y. We test it on the pass and the block, which should land in the same place.

```python
def turn_round(spot):
    return [120 - spot[0], 80 - spot[1]]

block = before.iloc[3]
print("Bronze's pass ended at, turned round:", turn_round(bronze_pass["pass.end_location"]))
print("Bonmati blocked it at:               ", block["location"])
```

What you should see:

```text
Bronze's pass ended at, turned round: [55.0, 44.1]
Bonmati blocked it at:                [55.1, 44.2]
```

- `spot` is a pair like `[65, 36]`, so `spot[0]` is x and `spot[1]` is y.
- Both numbers change. If you turn x round and forget y, the player ends up on the wrong wing, and the chart will look perfectly believable.

They agree to within about a tenth of a unit. If you see a number with a long tail, like `44.1` followed by a row of zeros, that is only how computers store decimals.

### Step 3. Write an arrow

**What and why.** We'll need several arrows, so one small function saves writing the same code each time.

```python
def arrow(ax, start, end, colour, dashed=False):
    ax.annotate("", xy=(end[0], end[1]), xytext=(start[0], start[1]), zorder=3,
                arrowprops=dict(arrowstyle="-|>", color=colour, linewidth=2,
                                linestyle="--" if dashed else "-", shrinkA=0, shrinkB=0))

print("The arrow is ready.")
```

What you should see:

```text
The arrow is ready.
```

**What each line does**

- `ax.annotate` is made for notes with an arrow. We leave the note empty, `""`, and keep the arrow.
- `xytext` is where the arrow starts and `xy` is where its point goes.
- `dashed=False` is a setting with a default. Leave it out and you get a solid line. Write `dashed=True` for a run with the ball.

### Step 4. Draw the whole story

**What and why.** Bronze's run gets turned round, so that everything is drawn in Spain's direction. Then we go through Spain's attack and draw an arrow for each pass, carry and shot.

```python
fig, ax = new_chart("Bronze left the wing, lost the ball, and Spain attacked the space",
                    "The only goal of the 2023 Women's World Cup final, scored by Olga Carmona in the 29th minute",
                    width=9.6, height=7.6)
draw_pitch(ax)

# England, turned round to match Spain's direction
arrow(ax, turn_round(bronze_run["location"]), turn_round(bronze_run["carry.end_location"]), ORANGE, dashed=True)

# Spain
for _, step in attack.iterrows():
    if step["type.name"] == "Pass":
        arrow(ax, step["location"], step["pass.end_location"], BLUE)
    if step["type.name"] == "Carry":
        arrow(ax, step["location"], step["carry.end_location"], BLUE, dashed=True)
    if step["type.name"] == "Shot":
        arrow(ax, step["location"], step["shot.end_location"], BLUE)

labels = [(94, 8.5, "Bronze sets off", ORANGE, "left"), (70.5, 56.5, "Abelleira", BLUE, "center"),
          (81.5, 13, "Caldentey", BLUE, "right"), (108.5, 23, "Carmona", BLUE, "left")]
for x, y, words, colour, side in labels:
    ax.text(x, y, words, ha=side, va="center", fontsize=10.5, weight="semibold")

fig.text(0.5, 0.105, "Blue: Spain.  Orange: England.  Solid line: pass or shot.  Dashed line: run with the ball.  "
         "Spain attack left to right.", ha="center", fontsize=9.5, color=GREY)
add_credit(fig)
```

![Pitch with Bronze's dashed orange run from the left of Spain's attack into the centre circle, then Spain's passes and runs in blue down the same side to Carmona's shot](../../images/ch04-step-goal.png)

**What the new lines do**

- The three `if` lines pick the right end column, because a pass keeps its end in one column and a carry in another.
- `labels` is a list of names with the spot where each one goes. The spots come from trying numbers until nothing overlapped.
- `fig.text` writes the key under the pitch. Its numbers are shares of the page, so 0.5 is the middle.

### How to read it

The orange line is England's right wing back leaving her wing. Follow it in, then follow the blue lines out again. Caldentey received the ball about ten units from where Bronze had started, twelve seconds after she started.

Be careful how much you claim from this. The chart shows where the ball went. It doesn't show where everybody else was standing, so it can't tell you who should have covered, or whether somebody nearly did. "Spain attacked the space Bronze had left" is fair. "It was Bronze's fault" goes further than these rows can take you.

### Now you try

1. Take out `turn_round` from the orange arrow, leaving just the two locations. Run it. Where does Bronze appear to start now? Put it back.
2. Change `BLUE` to `GREY` for the carries only, so that the passes stand out. Which version tells the story better?

## One more thing about the clock

You know from chapter 3 that minutes are counted once they are complete, so 28:29 is the 29th minute.

The clock also goes back at half-time. A first half with five added minutes runs up to 49:59, and then the second half starts again at 45:00. So "minute 47" can mean two different moments. The `period` column tells you which, and [chapter 5](../05-cleaning/chapter.md) shows what goes wrong if you ignore it.

## If something looks wrong

| What you see | What happened | The fix |
|---|---|---|
| Everybody is on the wrong wing | The y axis is the wrong way up, or only x was turned round | Use `draw_pitch`, and change both numbers in `turn_round` |
| One team's arrows go the wrong way | Both teams attack to the right in the data | Turn one team round |
| `TypeError: 'float' object is not subscriptable` | That row has no end location. An empty box is a number called `NaN` | Match the column to the type: `pass.end_location` for a pass |
| `KeyError: 'end_location'` | The name isn't complete | It is `pass.end_location`, `carry.end_location` or `shot.end_location` |
| A filter for `Ball Receipt` finds nothing | The star is part of the name | `"Ball Receipt*"` |
| `IndexError` at `.iloc[0]` | The filter found no rows | Print the filtered table first and see what's in it |

StatsBomb explains every column in its [event guide](https://github.com/statsbomb/open-data/tree/master/doc). Keep it open in another tab. Nobody remembers all of them.

## Practise it

1. Open the final of Euro 2024, match 3943043, and pull out the attack that led to Oyarzabal's goal. It was the last goal of the match, so use `.iloc[-1]` in place of `.iloc[0]`. Read it aloud, one row at a time.
2. Draw that attack with `arrow`. Leave out the orange line, and write new labels.
3. Write down one question about the goal that these rows can't answer.

## The notebooks

1. **[Lesson](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/04-reading-data/lesson.ipynb).** Put touches on a pitch, find out who played, then follow Carmona's goal from start to finish.
2. **[Test](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/04-reading-data/test.ipynb).** Eight exercises, ending with a goal from the Women's Euro 2022 final.
3. **[Answers](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/04-reading-data/answers.ipynb).** With the reasoning.

Before this: [chapter 3](../03-getting-data/chapter.md). Next: [chapter 5](../05-cleaning/chapter.md).

---

Data: [StatsBomb open data](https://github.com/statsbomb/open-data).

<img src="../../assets/statsbomb-logo.png" alt="Hudl StatsBomb" width="180">
