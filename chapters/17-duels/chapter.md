# How to chart dribbles, turnovers and aerial duels in Python

Chapter 17 of 33 in the free [football data course](../../README.md). You can also [read it on barcafutbol.com](https://www.barcafutbol.com/analytics-course-17-duels/).

[![Open the lesson in Colab](https://img.shields.io/badge/Open%20in%20Colab-Lesson-F47230?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/17-duels/lesson.ipynb)
[![Open the test in Colab](https://img.shields.io/badge/Open%20in%20Colab-Test-257DE0?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/17-duels/test.ipynb)
[![Open the answers in Colab](https://img.shields.io/badge/Open%20in%20Colab-Answers-00B894?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/17-duels/answers.ipynb)

In the 2015/16 Premier League, Watford's Troy Deeney went up for 609 balls in the air. Nobody else in the league reached 400. He won 304 of them, as good as half.

Is half good? For a centre-back it would be poor. For a centre-forward it's well above normal. You can't judge a duel until you know who was in it, and that's what this chapter is about.

A duel is one player against another. There are two sorts worth drawing. On the ground, somebody tries to dribble past an opponent. In the air, two players go for the same ball.

You'll build two charts:

1. A [take-on and turnover map](#chart-1-take-ons-and-lost-balls): where a player beat an opponent, and where they lost the ball
2. An [aerial duel chart](#chart-2-aerial-duels): who wins the ball in the air, and then a map of where

Each chart is built in small steps. Every step has the same four parts: what we're doing and why, the code, what the new lines mean, and what you should see when you run it.

## Before you start

**How to follow along.** You need Google Colab, a free page that runs Python in your browser. [Open an empty notebook](https://colab.research.google.com/#create=true), copy the first grey box from this page into it, and press the play button beside it. The answer appears underneath. Then add a new box for the next piece of code. Go from top to bottom, because later boxes use what the earlier ones made.

If you'd rather not copy anything, press **Open in Colab** above. That notebook is this same page, with the code already in place.

**What you should know already.** [Chapter 11](../11-shots-and-chances/chapter.md) puts dots on a pitch, and [chapter 16](../16-defending/chapter.md) gives each kind of dot its own shape.

### Six words you need

| Word | What it means here |
|---|---|
| **Take-on** | Trying to dribble past an opponent. StatsBomb calls it a `Dribble` |
| **Overrun** | The player got past the opponent, and then the ball ran away to somebody else |
| **Dispossessed** | Tackled while holding the ball, without trying to go past anyone |
| **Miscontrol** | A bad touch that loses the ball |
| **Turnover** | Our word for any of those ways of losing it: a failed take-on, a tackle, a bad touch |
| **Aerial duel** | Two opponents going for the same ball in the air |

The meanings come from [the guide to StatsBomb's data](https://github.com/statsbomb/open-data/tree/master/doc).

### Which chart answers which question?

| Chart | The question it answers | Leave it out when |
|---|---|---|
| **Take-on and turnover map** | Where does a player run at people, and where do they lose it? | The player tried two or three. Then write a sentence |
| **Aerial duel bars** | Who goes up most, and who wins? | You'd be mixing positions without saying so |
| **Aerial duel map** | Where do a player's aerial duels happen? | You have one match. Most players get fewer than ten |

### Get the tools ready

**What and why.** We fetch four small files made for this course, then tell Python which parts of them we want. You do this once, at the top of the notebook.

```python
import urllib.request
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap

COURSE = "https://raw.githubusercontent.com/HackrLife/football-data-visualisation-tutorial/main/"
for file in ["charts/course_style.py", "charts/course_data.py", "charts/heatmaps.py", "charts/duels.py"]:
    urllib.request.urlretrieve(COURSE + file, file.split("/")[-1])

from course_style import new_chart, add_credit, draw_pitch, INK, GREY, BLUE, ORANGE
from course_data import get, get_raw
from heatmaps import touches

print("Ready.")
```

What you should see:

```text
Ready.
```

**What each part does**

- `pandas` handles tables and `numpy` handles grids of numbers.
- The `for` loop goes round four times and downloads one file each time.
- `get` opens a StatsBomb file as a table. `get_raw` opens it as a plain list, which is faster.
- `touches` is the tool from [chapter 15](../15-heatmaps-zones/chapter.md) that lists every time a player was on the ball.

## Chart 1: take-ons and lost balls

**The question:** Kylian Mbappé and Lionel Messi played every minute of the 2022 World Cup final. How often did each of them go past somebody, and how often did they lose the ball?

### Step 1. Find the three kinds of event

**What and why.** What we need is spread over three event types. Let's see how many there are, and what the file says about a take-on.

```python
events = get("events/3869685.json")
kinds = ["Dribble", "Dispossessed", "Miscontrol"]

print(events[events["type.name"].isin(kinds)]["type.name"].value_counts())
print(events["dribble.outcome.name"].value_counts())
print(events["dribble.overrun"].value_counts())
```

What you should see:

```text
type.name
Dribble         54
Miscontrol      35
Dispossessed    34
Name: count, dtype: int64
dribble.outcome.name
Complete      28
Incomplete    26
Name: count, dtype: int64
dribble.overrun
True    6
Name: count, dtype: int64
```

**What each line does**

- `3869685` is Argentina against France, 3-3 and then penalties.
- `.isin(kinds)` keeps rows with one of our three types.
- `dribble.outcome.name` is `Complete` when the player got past the opponent.

Of 54 take-ons, 28 worked. And six were overrun: the player got past the opponent, or tried to, and the ball got away. We'll come back to those.

### Step 2. Put them in one table

**What and why.** One row for each event, with one column that says in plain words what happened.

```python
wanted = events[events["type.name"].isin(kinds)]
what = wanted["type.name"].map({"Dribble": "take-on failed", "Dispossessed": "tackled", "Miscontrol": "bad touch"})
what = what.where(wanted["dribble.outcome.name"] != "Complete", "beat the opponent")

ground = pd.DataFrame({
    "player": wanted["player.name"], "minute": wanted["minute"] + 1,
    "x": wanted["location"].str[0], "y": wanted["location"].str[1],
    "what": what, "ran_away": wanted["dribble.overrun"].eq(True)})
ground.head()
```

What you should see:

```text
                              player  minute      x     y               what  ran_away
79                   Ousmane Dembélé       3   58.2  77.4          bad touch     False
108                Antoine Griezmann       4   74.1  63.5          bad touch     False
154  Ángel Fabián Di María Hernández       5  108.9   4.9     take-on failed     False
198              Alexis Mac Allister       5   62.7  35.2            tackled     False
238  Theo Bernard François Hernández       6   54.2  15.1  beat the opponent     False
```

**What each line does**

- `.map({...})` swaps each StatsBomb word for ours. At first every take-on is called "failed".
- `.where(a, b)` keeps our word unless the outcome is `Complete`. Then it writes "beat the opponent".
- `.eq(True)` turns empty boxes into False.

### Step 3. Count

**What and why.** Before drawing anything, see who did what.

```python
counts = ground.groupby(["player", "what"]).size().unstack(fill_value=0)
counts.loc[["Kylian Mbappé Lottin", "Ángel Fabián Di María Hernández", "Lionel Andrés Messi Cuccittini"]]
```

What you should see:

```text
what                             bad touch  beat the opponent  tackled  take-on failed
player                                                                                
Kylian Mbappé Lottin                     2                  6        0               5
Ángel Fabián Di María Hernández          1                  5        1               3
Lionel Andrés Messi Cuccittini           3                  0        6               3
```

**What each line does**

- `groupby` with two names counts every pair. `unstack` lays them out with one row for each player.
- `.loc[[...]]` picks three of the rows.

Mbappé tried 11 and got past his man 6 times. Di María tried 8 and managed 5, and he went off just after the hour. Messi tried 3, and none of them worked. He was also tackled 6 times.

### Step 4. Divide by how much they had the ball

**What and why.** That looks bad for Messi. But you can only lose the ball if you have it, so we compare the turnovers with the touches.

```python
on_ball = touches(3869685)["player"].value_counts()

for name in ["Kylian Mbappé Lottin", "Lionel Andrés Messi Cuccittini"]:
    lost = (ground[ground["player"] == name]["what"] != "beat the opponent").sum()
    print(f"{name}: {lost} turnovers in {on_ball[name]} touches, {100 * lost / on_ball[name]:.0f} in every 100")
```

What you should see:

```text
Kylian Mbappé Lottin: 7 turnovers in 41 touches, 17 in every 100
Lionel Andrés Messi Cuccittini: 12 turnovers in 67 touches, 18 in every 100
```

**What each line does**

- `touches(3869685)` lists the open-play touches, and `value_counts()` counts them for each player.
- `!= "beat the opponent"` is True for the other three words, the ways of losing it. `.sum()` counts the Trues.

17 in every 100 against 18. They lost the ball about equally often for the amount they had it. Messi's total is bigger because he was on the ball much more.

### Step 5. Draw one player

**What and why.** A full circle for a take-on that worked, an empty one for a take-on that didn't. Then the other two kinds get their own shapes.

```python
LOOKS = {"beat the opponent": ("o", BLUE, INK),
         "take-on failed": ("o", "white", BLUE),
         "tackled": ("^", ORANGE, INK),
         "bad touch": ("s", "#9AA2AE", INK)}

def draw_player(ax, name):
    draw_pitch(ax)
    his = ground[ground["player"] == name]
    for what, (shape, inside, edge) in LOOKS.items():
        some = his[his["what"] == what]
        ax.scatter(some["x"], some["y"], s=90, marker=shape, color=inside, edgecolor=edge,
                   linewidth=1.8 if inside == "white" else 0.9, zorder=4, label=what)

fig, ax = new_chart(
    "Mbappé ran at people on the left, and most of all near the box",
    "Kylian Mbappé, 2022 World Cup final. France attack to the right",
    width=9, height=6.6)
draw_player(ax, "Kylian Mbappé Lottin")
add_credit(fig)
```

![Mbappé's eleven take-ons and two bad touches in the 2022 World Cup final, nearly all on the left](../../images/ch17-step-one-player.png)

**What the new lines do**

- `LOOKS` has a shape, an inside colour and an edge colour for each word.
- `def draw_player` makes our own tool. We'll need it twice in the next step.
- `linewidth=1.8 if inside == "white" else 0.9` gives the empty circles a thicker edge, so they don't fade away.

Seven of the eleven were within ten yards of the goal line, and only one of those was on the right.

### Step 6. Put the two side by side

**What and why.** Same tool, same shapes, two pitches, and the counts next to the names.

```python
people = [("Kylian Mbappé Lottin", "Mbappé, France"), ("Lionel Andrés Messi Cuccittini", "Messi, Argentina")]

fig, ax = new_chart(
    "Six of Mbappé's eleven take-ons worked. None of Messi's three did",
    "Take-ons and lost balls, 2022 World Cup final. Each team attacks to the right",
    width=12.6, height=6.2)
ax.remove()

for place, (name, words) in enumerate(people):
    left = 0.02 + place * 0.49
    ax = fig.add_axes([left, 0.15, 0.47, 0.57])
    draw_player(ax, name)
    what = ground[ground["player"] == name]["what"]
    won, failed = (what == "beat the opponent").sum(), (what == "take-on failed").sum()
    fig.text(left + 0.012, 0.77, words, fontsize=12.5, weight="semibold")
    fig.text(left + 0.012, 0.728, f"{won} of {won + failed} take-ons worked. "
             f"Lost the ball another way: {len(what) - won - failed}", color=GREY)

fig.legend(*ax.get_legend_handles_labels(), loc="center", bbox_to_anchor=(0.5, 0.116), ncol=4,
           frameon=False, labelcolor=GREY)
add_credit(fig)
```

![Two pitches. Mbappé: 6 of 11 take-ons worked, and he lost the ball 2 other ways. Messi: none of 3 worked, and he lost it 9 other ways](../../images/ch17-step-take-on-map.png)

**What the new lines do**

- `fig.add_axes([left, 0.15, 0.47, 0.57])` makes a drawing area for each player: left edge, bottom edge, width and height, as shares of the page.
- `fig.legend` collects the labels from step 5 and puts them in a row at the bottom.

### How to read it

Look at the shapes before you count anything. Mbappé's side is nearly all circles, full and empty. He gets the ball and runs at somebody. Messi's side is triangles and squares. Most of the time he lost the ball, he wasn't trying to dribble past anyone.

Now go back to step 4. Without it, this pair of maps says Messi had a poor night. With it, you know they lost the ball at the same rate. And Messi scored twice in this match, which isn't on the map at all. Neither are Mbappé's three.

One more thing to check. What about the take-ons that ran away?

```python
ground[ground["ran_away"]][["player", "minute", "what", "x", "y"]]
```

What you should see:

```text
                               player  minute               what      x     y
802   Ángel Fabián Di María Hernández      25  beat the opponent   29.2  46.8
1157             Kylian Mbappé Lottin      36     take-on failed  113.0  10.4
1937             Kylian Mbappé Lottin      50  beat the opponent   79.4  11.9
2353                     Jules Koundé      64     take-on failed  111.7  66.0
3275                   Kingsley Coman      94  beat the opponent  114.9  15.3
3827                Randal Kolo Muani     102     take-on failed   87.1  15.4
```

One row says that Mbappé "beat the opponent" and the ball ran away. He got past the first player and then lost it to another one. StatsBomb counts that as complete. I've kept it that way, and it means "worked" is a little kinder than it sounds.

## Chart 2: aerial duels

**The question:** Who goes up for the ball most in the 2015/16 Premier League, and who wins it?

### Step 1. Find where the winners are hiding

**What and why.** The loser of an aerial duel is easy to find. It's a `Duel` of the type `Aerial Lost`. There's no "Aerial Won". Let's look for the winners in one match.

```python
matches = get("matches/2/27.json")
one = get(f"events/{matches['match_id'].iloc[0]}.json")

print("Lost:", one["duel.type.name"].eq("Aerial Lost").sum())
for column in one.columns:
    if column.endswith("aerial_won"):
        print(column, one[column].eq(True).sum())
```

What you should see:

```text
Lost: 33
clearance.aerial_won 10
pass.aerial_won 21
miscontrol.aerial_won 1
shot.aerial_won 1
```

**What each line does**

- `"matches/2/27.json"` is the 2015/16 Premier League: 2 is the competition and 27 is the season.
- `one.columns` is the list of column names. We print those that end in `aerial_won`, and count the Trues.

The winner is marked on **what they did with the ball**. They headed it to somebody (a pass), or away (a clearance), or at goal (a shot), or they won it and then lost it with a bad touch.

**Check it by hand.** Add up the winners. You should get the same number as the losers, because every duel has one of each.

### Step 2. Collect the season

**What and why.** We go through all 380 matches and write down two rows for each duel, one for the winner and one for the loser. In Colab this takes several minutes the first time.

```python
rows = []
for match_id in matches["match_id"]:
    for event in get_raw(f"events/{match_id}.json"):
        lost = event.get("duel", {}).get("type", {}).get("name") == "Aerial Lost"
        won = any(event.get(part, {}).get("aerial_won") for part in ["pass", "clearance", "shot", "miscontrol"])
        if won or lost:
            rows.append((event["player"]["name"], event["position"]["name"], *event["location"][:2], won))

air = pd.DataFrame(rows, columns=["player", "position", "x", "y", "won"])
print(f"{len(air):,} rows, {air['won'].sum():,} won")
```

What you should see:

```text
33,690 rows, 16,845 won
```

**What each line does**

- `event.get("duel", {})` asks for the duel part. If there isn't one it gives back an empty `{}`, and the next `.get` finds nothing. That way the code doesn't stop.
- `any(...)` is True if at least one of the four places has the mark.
- `*event["location"][:2]` puts x and y in as two separate things.

Exactly half the rows are wins. If yours aren't, a place is missing from the list. This is the best kind of check: one you can do without knowing the answer.

### Step 3. Look at positions first

**What and why.** Every duel has a winner and a loser, so the league as a whole always wins 50%. But do all positions?

```python
forwards = air[air["position"].str.contains("Forward|Striker")]
backs = air[air["position"].str.contains("Center Back")]

print(f"Centre-forwards: {len(forwards):,} duels, won {forwards['won'].mean():.0%}")
print(f"Centre-backs: {len(backs):,} duels, won {backs['won'].mean():.0%}")
```

What you should see:

```text
Centre-forwards: 8,622 duels, won 40%
Centre-backs: 8,610 duels, won 65%
```

**What each line does**

- `.str.contains("Forward|Striker")` finds the names with either word in them, such as "Left Center Forward". `|` means "or".
- `.mean()` of a True and False column is the share that are True.

Forwards win 40% and centre-backs 65%. A lot of these duels are one against the other, and it isn't a fair contest. The defender is usually facing the ball as it comes, and the forward often has his back to where he wants to go. So 50% means something different for each.

### Step 4. Pick the busiest in each group

**What and why.** We put every player in the position where he had most of his duels, and take the six with the most in each group.

```python
table = air.groupby("player")["won"].agg(tried="size", won="sum")
table["position"] = air.groupby("player")["position"].agg(lambda each: each.value_counts().idxmax())
table = table.sort_values("tried", ascending=False)

top_forwards = table[table["position"].str.contains("Forward|Striker")].head(6)
top_backs = table[table["position"].str.contains("Center Back")].head(6)
table.head(6)
```

What you should see:

```text
                             tried  won             position
player                                                      
Troy Deeney                    609  304  Left Center Forward
Rudy Gestede                   396  254       Center Forward
José Salomón Rondón Giménez    368  141       Center Forward
Aleksandar Mitrović            345  134       Center Forward
Dieumerci Mbokani Bezua        323  135       Center Forward
Harry Kane                     308   96       Center Forward
```

**What each line does**

- `.agg(tried="size", won="sum")` counts the rows and the Trues.
- `each.value_counts().idxmax()` is the position that turns up most often for that player.

The six busiest in the whole league are all forwards. The ball is being sent to them.

### Step 5. Draw the bars

**What and why.** A bar with two parts shows both things we want. Its whole length is how often he went up. The blue part is how often he won.

```python
SHORT = {"José Salomón Rondón Giménez": "Salomón Rondón", "Dieumerci Mbokani Bezua": "Dieumerci Mbokani"}
longest = table["tried"].max()

fig, ax = new_chart(
    "The busiest centre-backs won most of their aerial duels. Only one of the busiest forwards did",
    "Balls contested in the air, Premier League 2015/16. The six players with the most in each position",
    width=12.6, height=5.4)
ax.remove()

for place, (words, group) in enumerate([("Centre-forwards", top_forwards), ("Centre-backs", top_backs)]):
    left = 0.155 + place * 0.49
    ax = fig.add_axes([left, 0.185, 0.315, 0.49])
    for row, (name, player) in enumerate(group.iterrows()):
        ax.barh(row, player["won"], color=BLUE, height=0.62)
        ax.barh(row, player["tried"] - player["won"], left=player["won"], color="#D5D9DF", height=0.62)
        ax.text(player["tried"] + 12, row, f"{player['won'] / player['tried']:.0%} of {player['tried']}", va="center")
        ax.text(-12, row, SHORT.get(name, name), va="center", ha="right")
    ax.set_xlim(0, longest * 1.22)
    ax.set_ylim(5.5, -0.5)
    ax.axis("off")
    fig.text(left, 0.715, words, fontsize=12.5, weight="semibold")

fig.text(0.5, 0.133, "Blue: won.  Grey: lost.  A longer bar is more balls contested", ha="center", color=GREY)
add_credit(fig)
```

![Bars for six centre-forwards and six centre-backs. Troy Deeney has the longest, 609, and won 50 percent. Virgil van Dijk won 75 percent of 271](../../images/ch17-step-aerial-bars.png)

**What the new lines do**

- `ax.barh` draws a bar lying down. The second one has `left=player["won"]`, so it starts where the blue one stops.
- `SHORT.get(name, name)` uses the short name if there is one, and the full name if not.
- `ax.set_xlim(0, longest * 1.22)` is the same for both groups. Without it, Smalling's bar would look as long as Deeney's.
- `ax.set_ylim(5.5, -0.5)` puts the first player at the top.

### How to read it

First the lengths. Deeney's bar is in a class of its own, more than twice as long as any centre-back's. Watford played long and he was the target. He alone had a third of all his team's aerial duels.

Then the blue. All six centre-backs are well past half, and van Dijk leads them with three out of four. Among the forwards only Rudy Gestede gets past half. He won 64%, as good as some of the defenders, for an Aston Villa team that finished bottom.

Deeney's 50% is ten points better than the average centre-forward, over more duels than anyone. Kane's 31% is well below it. Does that make Kane worse at his job? No. He finished as the league's top scorer. It means you wouldn't hit long balls at him.

Two cautions. The bars are totals, and some of these players had far fewer minutes than others. Gestede played about half as many as Deeney and went up for more balls in every 90 of them. And a "won" duel only means he got to the ball first. Where it went next is another question.

### Step 6. Now ask where

**What and why.** Was Deeney heading the ball at goal, or flicking it on around the halfway line? We cut the pitch into 18 zones and count.

```python
ACROSS, DOWN = np.linspace(0, 120, 7), np.linspace(0, 80, 4)
deeney = air[air["player"] == "Troy Deeney"]
his_wins = deeney[deeney["won"]]

tried, _, _ = np.histogram2d(deeney["y"], deeney["x"], bins=[DOWN, ACROSS])
won, _, _ = np.histogram2d(his_wins["y"], his_wins["x"], bins=[DOWN, ACROSS])
print(tried.astype(int))
print("In the other half:", (deeney["x"] >= 60).sum(), "of", len(deeney))
```

What you should see:

```text
[[ 0  3 29 90 70 24]
 [17  4 13 94 73 75]
 [ 0  1 14 56 38  8]]
In the other half: 528 of 609
```

**What each line does**

- Seven edges make six columns and four edges make three rows. Each zone is 20 yards long and nearly 27 wide.
- We count twice, once for all his duels and once for those he won. `won / tried` will be the share in each zone.

### Step 7. Draw it

**What and why.** The colour and the big number say how many. The share he won goes underneath, but only where there are at least 20. Three out of four is 75%, and it tells you nothing.

```python
BLUES = LinearSegmentedColormap.from_list("blues", ["white", "#BBD7F7", "#6FAEF0"])

fig, ax = new_chart(
    "Nearly nine in ten of Deeney's aerial duels were in the other half",
    "Troy Deeney, Premier League 2015/16. Watford attack to the right",
    width=9.4, height=7.2)
draw_pitch(ax, colour="#9AA2AE")
ax.pcolormesh(ACROSS, DOWN, tried, cmap=BLUES, vmin=0, edgecolor="white", linewidth=1.5, zorder=0)

patch = dict(boxstyle="round,pad=0.15", color="white", alpha=0.6, linewidth=0)
for row in range(3):
    for column in range(6):
        x, y, number = ACROSS[column] + 10, DOWN[row] + 40 / 3, tried[row, column]
        enough = number >= 20
        ax.text(x, y - 3 if enough else y, f"{number:.0f}", ha="center", va="center", fontsize=12,
                weight="semibold", zorder=4, bbox=patch)
        if enough:
            ax.text(x, y + 4, f"won {won[row, column] / number:.0%}", ha="center", va="center",
                    fontsize=9.5, zorder=4, bbox=patch)

fig.text(0.5, 0.1, "The number is how many. The share won is only shown for 20 or more", ha="center", color=GREY)
add_credit(fig)
```

![A pitch in 18 zones. Deeney's busiest are the two just past halfway, 94 in the middle and 90 on the left. He won 39 percent of the 94](../../images/ch17-step-aerial-map.png)

**What the new lines do**

- `patch` is the pale box behind each number. We write it once and use it twice.
- `y - 3` moves the big number up to make room. The y axis runs downwards, so minus is up.

### How to read it

The two darkest zones are just past the halfway line. That's where a long ball from a goalkeeper or a defender comes down. He won 39% of those in the middle, the lowest share on the map.

Closer to goal there's another dark zone, the one with the penalty area in it: 75 duels, and he won about half.

Now look at the far left. There are 17 in front of Watford's own goal. A tall centre-forward comes back to defend corners, and those are in his total too. If you only care about what he does as a target for long balls, leave them out.

## Change it to your team

You've now built both by hand. Next time you don't need to. The same charts are in the course file [duels.py](https://github.com/HackrLife/football-data-visualisation-tutorial/blob/main/charts/duels.py). Here are two wingers from the Euro 2024 final.

```python
from duels import take_on_map

take_on_map(3943043, ["Nicholas Williams Arthuer", "Lamine Yamal Nasraoui Ebana"],
            "Nico Williams and Lamine Yamal tried five take-ons between them. One worked",
            "Take-ons and lost balls, Euro 2024 final. Spain attack to the right");
```

![Take-ons and lost balls by Nico Williams and Lamine Yamal in the Euro 2024 final](../../images/ch17-step-your-players.png)

- `3943043` is the match number, and the list has one or two full names.
- The next line is your title. Look at the chart **before** you write it.
- The `;` at the end only stops Colab from printing a line of text under the chart.

For the other two, collect the duels first. It works for any list of matches, so you can do one team's season in a minute or two.

```python
from duels import aerial_duels, aerial_bars, aerial_map

season = get("matches/2/27.json")
leicester = season[(season["home_team.home_team_name"] == "Leicester City")
                   | (season["away_team.away_team_name"] == "Leicester City")]
table = aerial_duels(leicester["match_id"])
aerial_bars(table, {"Leicester": ["Robert Huth", "Wes Morgan", "Jamie Vardy", "Shinji Okazaki"]}, "Your title")
aerial_map(table, "Robert Huth", "Your title")
```

## If something looks wrong

| What you see | Why | The fix |
|---|---|---|
| Nobody ever wins in the air | You only looked for `Aerial Lost` | The winners are in the `aerial_won` marks |
| More losers than winners | One of the four places is missing | `pass`, `clearance`, `shot` and `miscontrol` |
| `KeyError: 'dribble.overrun'` | No take-on ran away in that match, so the column isn't there | Use `take_ons` from the course file |
| A short bar looks as long as a long one | Each group picked its own scale | The same `set_xlim` for both |
| 100% in one zone | There were two duels in it | Only show a share for 20 or more |
| Your dribble count doesn't match another website | Everyone has their own rule | Say it's StatsBomb's |

## Practise it

Do these without looking back at the code for as long as you can.

1. Draw Ángel Di María's map from the 2022 final. He was off after about an hour. How would you make his count fair next to Mbappé's?
2. In the bars, sort each group by the share won and not by the number. Who moves most? Which order tells the better story?
3. Draw the aerial duel map for Virgil van Dijk. Where do you expect the dark zones to be, before you look?
4. Leave Deeney's own penalty area out of his total. How much does his share change?

## The notebooks

1. **[Lesson](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/17-duels/lesson.ipynb).** Both charts, built a piece at a time. The second one opens a whole Premier League season, so give it a few minutes.
2. **[Test](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/17-duels/test.ipynb).** Eight exercises that mark themselves, from a World Cup final and a season of Arsenal.
3. **[Answers](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/17-duels/answers.ipynb).** Every exercise explained.

Before this: [chapter 16](../16-defending/chapter.md). Next: [chapter 18](../18-team-shape/chapter.md).

---

Data: [StatsBomb open data](https://github.com/statsbomb/open-data).

<img src="../../assets/statsbomb-logo.png" alt="Hudl StatsBomb" width="180">
