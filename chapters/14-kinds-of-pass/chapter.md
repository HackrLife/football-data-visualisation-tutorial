# How to map crosses, through balls and switches in Python

Chapter 14 of 33 in the free [football data course](../../README.md). You can also [read it on barcafutbol.com](https://www.barcafutbol.com/analytics-course-14-kinds-of-pass/).

[![Open the lesson in Colab](https://img.shields.io/badge/Open%20in%20Colab-Lesson-F47230?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/14-kinds-of-pass/lesson.ipynb)
[![Open the test in Colab](https://img.shields.io/badge/Open%20in%20Colab-Test-257DE0?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/14-kinds-of-pass/test.ipynb)
[![Open the answers in Colab](https://img.shields.io/badge/Open%20in%20Colab-Answers-00B894?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/14-kinds-of-pass/answers.ipynb)

Dušan Tadić of Southampton put in more open-play crosses than anyone else in the 2015/16 Premier League. Marc Albrighton of Leicester was next, only four behind. But a teammate got on the end of 44 of Tadić's, and only 28 of Albrighton's.

A pass map would hide that. It draws a five-yard pass to the full-back and a cross to the far post in the same way. In this chapter we pull out the passes that have a name of their own, and look at each kind by itself.

You'll build three charts:

1. A [cross map](#chart-1-the-cross-map): where crosses come from, and where they land
2. A [through ball and switch map](#chart-2-through-balls-and-switches): the passes that split a defence or stretch it
3. A [ball receipt map](#chart-3-the-ball-receipt-map): the other end of a pass, where a player gets the ball

Each chart is built in small steps. Every step has the same four parts: what we're doing and why, the code, what the new lines mean, and what you should see when you run it.

## Before you start

**How to follow along.** You need Google Colab, a free page that runs Python in your browser. [Open an empty notebook](https://colab.research.google.com/#create=true), copy the first grey box from this page into it, and press the play button beside it. The answer appears underneath. Then add a new box for the next piece of code. Go from top to bottom, because later boxes use what the earlier ones made.

If you'd rather not copy anything, press **Open in Colab** above. That notebook is this same page, with the code already in place.

**What you should know already.** [Chapter 13](../13-passes-and-carries/chapter.md) draws a pass as an arrow. We use the same arrows here.

### Four words you need

| Word | What it means here |
|---|---|
| **Cross** | A ball from the side of the pitch into the area in front of goal. StatsBomb marks them for us, from where the pass starts and where it goes |
| **Through ball** | A pass that goes past the last line of defenders |
| **Switch** | A pass that moves the ball more than 40 yards **across** the pitch, so over half its width |
| **Receipt** | The moment a player gets the ball, or should have got it |

These are StatsBomb's meanings, from [the guide that comes with their data](https://github.com/statsbomb/open-data/tree/master/doc). Another company may count a little differently.

### Which chart answers which question?

| Chart | The question it answers | Leave it out when |
|---|---|---|
| **Cross map** | Where do the crosses come from, and where do they land? | You only have one match. Most players put in a handful at best |
| **Through ball and switch map** | Who plays the passes that split or stretch a defence? | The player has fewer than ten or so. Then write a sentence |
| **Ball receipt map** | Where does a player get the ball? | You want to know what they did with it. That's a pass map or a carry map |

### Get the tools ready

**What and why.** We fetch three small files made for this course, then tell Python which parts of them we want. You do this once, at the top of the notebook.

```python
import urllib.request
import pandas as pd

COURSE = "https://raw.githubusercontent.com/HackrLife/football-data-visualisation-tutorial/main/"
for file in ["charts/course_style.py", "charts/course_data.py", "charts/special_passes.py"]:
    urllib.request.urlretrieve(COURSE + file, file.split("/")[-1])

from course_style import (new_chart, add_credit, draw_pitch, draw_half_pitch, INK, GREY,
                          BLUE, BLUE_SOFT, ORANGE)
from course_data import get

print("Ready.")
```

What you should see:

```text
Ready.
```

**What each part does**

- `import pandas as pd` loads **pandas**, the tool that handles tables.
- The `for` loop goes round three times and downloads one file each time.
- `from course_style import ...` brings in the drawing tools. The words in capitals are colours.
- `get` opens a StatsBomb file as a table.

## Chart 1: the cross map

**The question:** Tadić and Albrighton crossed the ball almost equally often. Why did more of Tadić's find somebody?

### Step 1. Find the crosses in one match

**What and why.** StatsBomb puts a mark on a pass when it's a cross. Let's see what that mark looks like before we rely on it.

```python
matches = get("matches/2/27.json")
southampton = matches[(matches["home_team.home_team_name"] == "Southampton")
                      | (matches["away_team.away_team_name"] == "Southampton")]
events = get(f"events/{southampton['match_id'].iloc[0]}.json")

passes = events[events["type.name"] == "Pass"]
print(passes["pass.cross"].value_counts(dropna=False))
print(passes[passes["pass.cross"].eq(True)]["pass.type.name"].value_counts(dropna=False))
```

What you should see:

```text
pass.cross
NaN     924
True     22
Name: count, dtype: int64
pass.type.name
NaN          19
Recovery      2
Free Kick     1
Name: count, dtype: int64
```

**What each line does**

- `"matches/2/27.json"` is the 2015/16 Premier League: 2 is the competition and 27 is the season.
- `|` means "or". Southampton can be the home team **or** the away team.
- `value_counts(dropna=False)` counts every word in the column, and the empty boxes too.
- `.eq(True)` asks "is this True?" An empty box counts as no.

The mark is the word `True`, and an ordinary pass has an empty box. The second count tells us what sort of pass each cross was. `NaN` there means open play. A free kick swung into the area is marked as a cross too, and we don't want those. A free kick is a different skill, with time to take aim.

### Step 2. Collect both teams' crosses for the whole season

**What and why.** We need Southampton's 38 matches and Leicester's 38. Two of them are the same, because they played each other home and away. So that's 74 files, and it takes two or three minutes.

```python
TEAMS = ["Southampton", "Leicester City"]
SET_PIECES = ["Corner", "Free Kick", "Throw-in", "Goal Kick", "Kick Off"]

played = matches[matches["home_team.home_team_name"].isin(TEAMS)
                 | matches["away_team.away_team_name"].isin(TEAMS)]
tables = []
for match_id in played["match_id"]:
    events = get(f"events/{match_id}.json")
    wanted = events[(events["type.name"] == "Pass") & events["team.name"].isin(TEAMS)
                    & events["pass.cross"].eq(True) & ~events["pass.type.name"].isin(SET_PIECES)]
    tables.append(pd.DataFrame({
        "player": wanted["player.name"],
        "x": wanted["location"].str[0], "y": wanted["location"].str[1],
        "end_x": wanted["pass.end_location"].str[0], "end_y": wanted["pass.end_location"].str[1],
        "arrived": wanted["pass.outcome.name"].isna()}))

crosses = pd.concat(tables, ignore_index=True)
print(len(played), "matches,", len(crosses), "crosses in open play")
```

What you should see:

```text
74 matches, 995 crosses in open play
```

**What each line does**

- `.isin(TEAMS)` asks "is this one of my two teams?"
- `~events["pass.type.name"].isin(SET_PIECES)` throws out set pieces. `~` means "not".
- The rest is the table from chapter 13. When `pass.outcome.name` is empty, a teammate got the ball.
- `pd.concat` stacks the 74 small tables into one.

### Step 3. Count them

**What and why.** Numbers first, picture second.

```python
ranking = crosses.groupby("player")["arrived"].agg(crosses="size", arrived="sum")
ranking["share"] = ranking["arrived"] / ranking["crosses"]
print(f"Both teams together: {crosses['arrived'].mean():.0%} arrived")
ranking.sort_values("crosses", ascending=False).head(5).round(2)
```

What you should see:

```text
Both teams together: 30% arrived
                             crosses  arrived  share
player                                              
Dušan Tadić                      129       44   0.34
Marc Albrighton                  125       28   0.22
Cédric Ricardo Alves Soares       95       25   0.26
Sadio Mané                        65       23   0.35
Riyad Mahrez                      65       20   0.31
```

**What each line does**

- `.agg(crosses="size", arrived="sum")` makes two columns. `size` counts the rows and `sum` counts the Trues.
- `crosses["arrived"].mean()` is the average of a True and False column, which is the share that are True.

Look at how low the shares are. Seven crosses out of ten reached nobody, or an opponent. That's normal: I counted all 20 teams that season, and it was 28% for the whole league. A cross is a hard pass with a big prize at the end.

### Step 4. Draw one player

**What and why.** Everything happens near one goal, so we draw only that end, standing up with the goal at the top.

```python
tadic = crosses[crosses["player"] == "Dušan Tadić"]

fig, ax = new_chart(
    "Both wings at once is hard to read",
    "Dušan Tadić's crosses in open play, Premier League 2015/16. Blue: arrived. Grey: didn't",
    width=8.6, height=6.2)
draw_half_pitch(ax, start=80)

for _, one in tadic.sort_values("arrived").iterrows():
    ax.annotate("", xy=(one["end_y"], one["end_x"]), xytext=(one["y"], one["x"]),
                arrowprops=dict(arrowstyle="-|>", color=BLUE if one["arrived"] else "#C5CAD2",
                                linewidth=1.3 if one["arrived"] else 0.9, shrinkA=0, shrinkB=0),
                zorder=3)

add_credit(fig)
```

![All 129 of Tadić's crosses as arrows from both wings. The arrows from the two sides run into each other in front of goal](../../images/ch14-step-one-player.png)

**What the new lines do**

- `draw_half_pitch(ax, start=80)` starts the drawing at x = 80. No cross began further back than that.
- `xy=(one["end_y"], one["end_x"])` has the numbers swapped, because the pitch is standing up. `y` runs across the page.
- `tadic.sort_values("arrived")` puts the failed crosses first and the good ones last. What's drawn last ends up on top, so the blue arrows aren't hidden.
- `"#C5CAD2"` is a pale grey. Colours can be written as a code like this.

He crossed from both sides: 86 from the left and 43 from the right. The two sets run into each other in front of goal, and you can't compare the near post with the far post, because they swap places when the ball comes from the other side.

### Step 5. Fold the pitch in half

**What and why.** Imagine the pitch drawn on paper. Fold it down the middle, so that the right wing lands on top of the left. Now every cross comes from the same side, and "near post" is always in the same place.

```python
from_right = crosses["y"] > 40
crosses["from_side"] = crosses["y"].where(~from_right, 80 - crosses["y"])
crosses["to_side"] = crosses["end_y"].where(~from_right, 80 - crosses["end_y"])

crosses[["y", "end_y", "from_side", "to_side"]].head().round(1)
```

What you should see:

```text
      y  end_y  from_side  to_side
0  76.4   38.6        3.6     41.4
1   4.6   45.8        4.6     45.8
2  68.5   35.9       11.5     44.1
3  11.4   36.1       11.4     36.1
4  56.4   23.4       23.6     56.6
```

**What each line does**

- `from_right` marks the crosses that started on the right half of the pitch. The middle is at y = 40.
- `.where(~from_right, 80 - ...)` means "keep the number if the cross **didn't** come from the right, otherwise use 80 minus the number". 80 - y is the mirror image.
- We fold both ends of the arrow, but we decide by where it **started**.

**Check it by hand.** Find a row where y is bigger than 40. Take it away from 80 and you should get `from_side`. In a row where y is smaller than 40, nothing changes.

### Step 6. Finish it, side by side

**What and why.** The two players get the same map and the same rules. Now a difference means something.

```python
people = [("Dušan Tadić", "Tadić, Southampton"), ("Marc Albrighton", "Albrighton, Leicester City")]

fig, ax = new_chart(
    "They crossed almost equally often, but more of Tadić's found a teammate",
    "Crosses in open play, Premier League 2015/16. Right-wing crosses are flipped, so all come from the left",
    width=11.8, height=6)
ax.remove()

for place, (name, words) in enumerate(people):
    left = 0.025 + place * 0.49
    ax = fig.add_axes([left, 0.17, 0.46, 0.5])
    draw_half_pitch(ax, start=80)
    ours = crosses[crosses["player"] == name].sort_values("arrived")
    for _, one in ours.iterrows():
        ax.annotate("", xy=(one["to_side"], one["end_x"]), xytext=(one["from_side"], one["x"]),
                    arrowprops=dict(arrowstyle="-|>", color=BLUE if one["arrived"] else "#C5CAD2",
                                    linewidth=1.3 if one["arrived"] else 0.8, shrinkA=0, shrinkB=0,
                                    mutation_scale=9), zorder=3)
    good = ours["arrived"].sum()
    fig.text(left + 0.012, 0.755, words, fontsize=12.5, weight="semibold")
    fig.text(left + 0.012, 0.71, f"{len(ours)} crosses, {good} arrived ({good / len(ours):.0%})", color=GREY)

fig.text(0.5, 0.125, "Blue: reached a teammate.  Grey: didn't", ha="center", color=GREY)
add_credit(fig)
```

![Two folded cross maps. Tadić: 129 crosses, 44 arrived. Albrighton: 125 crosses, 28 arrived](../../images/ch14-step-cross-map.png)

**What the new lines do**

- `fig.add_axes([left, 0.17, 0.46, 0.5])` makes one drawing area for each player: left edge, bottom edge, width and height, as shares of the page.
- `one["to_side"]` and `one["from_side"]` are the folded columns from step 5. Everything else is as it was in step 4.

### Step 7. Where did they land?

**What and why.** Your eye goes to the blue arrows that cross the whole goal. Is that where the difference is? The posts stand at 36 and 44, so cut the goal mouth into three.

```python
zone = pd.cut(crosses["to_side"], [0, 36, 44, 80], labels=["near post", "in front of goal", "far post"],
              include_lowest=True)
both = crosses["player"].isin([name for name, _ in people])
crosses[both].groupby(["player", zone[both]], observed=True)["arrived"].agg(["size", "sum"]).unstack()
```

What you should see:

```text
                     size                                 sum                          
to_side         near post in front of goal far post near post in front of goal far post
player                                                                                 
Dušan Tadić            36               49       44        11               11       22
Marc Albrighton        43               48       34        11                8        9
```

**What each line does**

- `pd.cut` drops each cross into a zone. Up to 36 is before the near post, 36 to 44 is between the posts, and past 44 is beyond the far post.
- `both` keeps the two players we care about.
- `groupby` with two things in the list counts each player and zone together. `unstack()` lays the zones out next to each other, so each player is one row. The first three numbers are how many (`size`), and the last three are how many arrived (`sum`).

### How to read it

The two rows look alike until you reach the far post. In front of the near post, both had 11 find someone. Beyond the far post, Tadić had 22 arrive out of 44. Albrighton had 9 out of 34.

So there's our answer, or part of it. The far post is where most of the gap between them is.

Now the careful bit. We don't know **why**. A cross needs a good ball and a good run, and this map only shows the ball. Southampton may have had taller or better-placed players at the far post. And 44 crosses is not many, so some of it could be luck. Chapter 9 shows how easily that happens.

## Chart 2: through balls and switches

**The question:** Cesc Fàbregas played more through balls than anyone else in the league that season. What did they look like, next to his long switches?

These two passes are opposites. One goes forward, past the last defender. The other goes sideways, to the space where there aren't any.

### Step 1. Collect his passes

**What and why.** We open Chelsea's 38 matches and keep every open-play pass by one player, along with the two marks we need.

```python
PLAYER = "Francesc Fàbregas i Soler"
chelsea = matches[(matches["home_team.home_team_name"] == "Chelsea")
                  | (matches["away_team.away_team_name"] == "Chelsea")]
tables = []
for match_id in chelsea["match_id"]:
    events = get(f"events/{match_id}.json")
    his = events[(events["type.name"] == "Pass") & (events["player.name"] == PLAYER)
                 & ~events["pass.type.name"].isin(SET_PIECES)]
    if his.empty:
        continue
    tables.append(pd.DataFrame({
        "x": his["location"].str[0], "y": his["location"].str[1],
        "end_x": his["pass.end_location"].str[0], "end_y": his["pass.end_location"].str[1],
        "arrived": his["pass.outcome.name"].isna(),
        "through": his["pass.technique.name"].eq("Through Ball"),
        "switch": his["pass.switch"].eq(True)}))

his = pd.concat(tables, ignore_index=True)
his[["through", "switch"]].sum()
```

What you should see:

```text
through    50
switch     71
```

**What each line does**

- `if his.empty: continue` skips a match he didn't play in. `continue` means "go straight to the next one".
- `pass.technique.name` says **how** a pass was hit. One of the answers is `"Through Ball"`.
- `pass.switch` is a mark like `pass.cross`: `True`, or empty.
- The last line adds up both columns. Adding up Trues counts them.

### Step 2. Check that you understand the mark

**What and why.** Don't trust a word in a column until you've tested it. If a switch moves the ball more than 40 yards across the pitch, then the smallest sideways distance should be 40.

```python
sideways = (his["end_y"] - his["y"]).abs()
print("Shortest switch, sideways:", sideways[his["switch"]].min().round(1))
print("Other passes that went over 40 sideways:", (sideways[~his["switch"]] > 40).sum())
print("Passes that are both:", (his["switch"] & his["through"]).sum())
```

What you should see:

```text
Shortest switch, sideways: 40.0
Other passes that went over 40 sideways: 0
Passes that are both: 0
```

**What each line does**

- `.abs()` drops the minus sign. A pass from right to left goes from a high y to a low one, and we only want the distance.
- `sideways[his["switch"]].min()` is the smallest one among the switches.
- The second line looks for passes that should have the mark and don't.

The rule holds, and nothing is counted twice.

### Step 3. Compare how often they worked

**What and why.** The two kinds of pass carry different risks. Put a number on it.

```python
pd.DataFrame({name: his[his[name]]["arrived"].agg(["size", "sum", "mean"])
              for name in ["through", "switch"]}).T.astype(float).round(2)
```

What you should see:

```text
         size   sum  mean
through  50.0  26.0  0.52
switch   71.0  63.0  0.89
```

**What each line does**

- `his[his[name]]` keeps one kind of pass. `size` is how many, `sum` is how many arrived and `mean` is the share.
- `for name in [...]` inside the curly brackets does it for both kinds. `.T` turns the table on its side, so each kind is a row.

Nearly nine switches in ten arrived, and only half of the through balls. Half is a lot, by the way. Over the whole league that season it was 34%.

### Step 4. Draw them side by side

**What and why.** We use the whole pitch this time, because a switch can start anywhere.

```python
kinds = [("through", "Through balls"), ("switch", "Switches")]

fig, ax = new_chart(
    "Half of Fàbregas's through balls arrived, and nearly nine in ten of his switches",
    "Cesc Fàbregas, open play. Premier League 2015/16. Chelsea attack to the right",
    width=12.6, height=6.2)
ax.remove()

for place, (kind, words) in enumerate(kinds):
    left = 0.02 + place * 0.49
    ax = fig.add_axes([left, 0.15, 0.47, 0.57])
    draw_pitch(ax)
    ours = his[his[kind]].sort_values("arrived")
    for _, one in ours.iterrows():
        ax.annotate("", xy=(one["end_x"], one["end_y"]), xytext=(one["x"], one["y"]),
                    arrowprops=dict(arrowstyle="-|>", color=BLUE if one["arrived"] else ORANGE,
                                    linestyle="-" if one["arrived"] else "--", alpha=0.75,
                                    linewidth=1.4, shrinkA=0, shrinkB=0), zorder=3)
    fig.text(left + 0.012, 0.77, words, fontsize=12.5, weight="semibold")
    fig.text(left + 0.012, 0.728, f"{len(ours)} tried, {ours['arrived'].sum()} arrived", color=GREY)

fig.text(0.5, 0.115, "Blue: arrived.  Orange and dashed: didn't", ha="center", color=GREY)
add_credit(fig)
```

![Two pitches. Fàbregas's 50 through balls point at goal and 26 arrived. His 71 switches go from side to side and 63 arrived](../../images/ch14-step-through-switch.png)

You've met every line in this box. The only new thing is that the loop goes over two **kinds of pass** and not two players.

### How to read it

Look at the angle of the arrows. The through balls point at the goal, and three out of four start in the middle third of the pitch. The switches stand almost upright, from one side to the other, and they can start anywhere.

It would be easy to say the switch is the better pass, since it works more often. But they do different jobs. A switch keeps the ball and moves the defence. A through ball gives it away half the time, and when it works a teammate is behind the defence with the goalkeeper to beat. Nobody scores from a high completion rate.

I said that he played the most in the league. That comes from counting all 380 matches: 50 in open play, with Mesut Özil next on 32. Here's how you'd do it, if you have ten minutes to spare.

```python
tables = []
for match_id in matches["match_id"]:
    events = get(f"events/{match_id}.json")
    wanted = events[events["pass.technique.name"].eq("Through Ball")
                    & ~events["pass.type.name"].isin(SET_PIECES)]
    tables.append(wanted["player.name"])

pd.concat(tables).value_counts().head(5)
```

## Chart 3: the ball receipt map

**The question:** Harry Kane went off after an hour of the Euro 2024 final. Did England manage to get the ball to him?

So far we've watched the passer. Now turn round and watch the player the ball is going to. For a striker that's often the better question.

### Step 1. Find the receipts

**What and why.** StatsBomb writes down a **ball receipt** when a pass gets to a player. It also writes one when a pass was meant for a player and didn't get there. That second kind is very useful here.

```python
events = get("events/3943043.json")
receipts = events[events["type.name"] == "Ball Receipt*"]

receipts = pd.DataFrame({
    "minute": receipts["minute"] + 1,
    "player": receipts["player.name"], "team": receipts["team.name"],
    "x": receipts["location"].str[0], "y": receipts["location"].str[1],
    "got_it": receipts["ball_receipt.outcome.name"].isna()})
receipts[receipts["player"] == "Harry Kane"].head(6)
```

What you should see:

```text
     minute      player     team     x     y  got_it
148       4  Harry Kane  England  59.7  53.0   False
359       8  Harry Kane  England  45.2  69.3    True
413       9  Harry Kane  England  62.9  57.7   False
834      22  Harry Kane  England  88.7  51.6   False
840      22  Harry Kane  England  84.9  50.1   False
919      25  Harry Kane  England  84.3  29.9    True
```

**What each line does**

- `"Ball Receipt*"` has a star at the end of the name. It's part of the name, so leave it in.
- `ball_receipt.outcome.name` is empty when the player got the ball. It says `Incomplete` when they didn't. It's the same idea as passes: empty means it worked.

### Step 2. Compare him with the other centre-forward

**What and why.** A number needs something to stand next to. Álvaro Morata played up front for Spain, and he went off after a little over an hour too.

```python
receipts["in_box"] = receipts["got_it"] & (receipts["x"] >= 102) & receipts["y"].between(18, 62)

strikers = ["Harry Kane", "Álvaro Borja Morata Martín"]
print(receipts[receipts["player"].isin(strikers)].groupby("player").agg(
    looked_for=("got_it", "size"), got_it=("got_it", "sum"), in_box=("in_box", "sum")))

changes = events[(events["type.name"] == "Substitution") & events["player.name"].isin(strikers)]
changes[["minute", "player.name", "substitution.replacement.name"]]
```

What you should see:

```text
                            looked_for  got_it  in_box
player                                                
Harry Kane                          22      10       1
Álvaro Borja Morata Martín          32      21       2
      minute                 player.name substitution.replacement.name
2370      60                  Harry Kane                 Ollie Watkins
2527      67  Álvaro Borja Morata Martín        Mikel Oyarzabal Ugarte
```

**What each line does**

- `in_box` is True when he got the ball **and** he was in the penalty area.
- `looked_for` counts every time the ball was meant for him, and `got_it` counts the times it reached him.
- The last two lines find the moment each of them went off.

Fewer than half of the balls to Kane reached him. Spain looked for Morata more often, and two in three got there.

### Step 3. Draw every receipt as a dot

**What and why.** A receipt has one place, so it's a dot again, as in a shot map. A full dot means he got the ball. An empty one means he didn't.

```python
kane = receipts[receipts["player"] == "Harry Kane"]
got, lost = kane[kane["got_it"]], kane[~kane["got_it"]]

fig, ax = new_chart(
    "Full dot: he got it. Empty dot: he didn't",
    "Balls played to Harry Kane, Euro 2024 final. England attack to the right",
    width=9, height=6.6)
draw_pitch(ax)
ax.scatter(got["x"], got["y"], s=90, color=BLUE, edgecolor=INK, zorder=4)
ax.scatter(lost["x"], lost["y"], s=90, color="white", edgecolor=ORANGE, linewidth=1.8, zorder=3)
add_credit(fig)
```

![Kane's 22 receipts on a pitch. 10 full blue dots and 12 empty ones](../../images/ch14-step-dots.png)

**What the new lines do**

- `color="white", edgecolor=ORANGE` makes a dot with a coloured edge and nothing inside. It's easy to tell apart from a full one, even in black and white.
- We make the two tables first, `got` and `lost`, so that each `ax.scatter` line stays short.

### Step 4. Finish it

**What and why.** Two strikers, one title, and the numbers beside each name.

```python
people = [("Harry Kane", "Kane, England", "off after 61 minutes"),
          ("Álvaro Borja Morata Martín", "Morata, Spain", "off after 68 minutes")]

fig, ax = new_chart(
    "More than half of the balls to Kane never reached him",
    "Where each striker was when a pass was meant for him. Euro 2024 final. Each team attacks to the right",
    width=12.6, height=6.2)
ax.remove()

for place, (name, words, note) in enumerate(people):
    left = 0.02 + place * 0.49
    ax = fig.add_axes([left, 0.15, 0.47, 0.57])
    draw_pitch(ax)
    ours = receipts[receipts["player"] == name]
    got, lost = ours[ours["got_it"]], ours[~ours["got_it"]]
    ax.scatter(got["x"], got["y"], s=80, color=BLUE, edgecolor=INK, linewidth=0.9, zorder=4)
    ax.scatter(lost["x"], lost["y"], s=80, color="white", edgecolor=ORANGE, linewidth=1.8, zorder=3)
    fig.text(left + 0.012, 0.77, words, fontsize=12.5, weight="semibold")
    fig.text(left + 0.012, 0.728,
             f"Got it {len(got)} times out of {len(ours)}, {ours['in_box'].sum()} in the box, {note}", color=GREY)

fig.text(0.5, 0.115, "Blue: he got the ball.  Orange circle: it was meant for him and didn't arrive",
         ha="center", color=GREY)
add_credit(fig)
```

![Two pitches. Kane was looked for 22 times and got the ball 10 times, once in the box. Morata was looked for 32 times and got it 21 times](../../images/ch14-step-receipt-map.png)

### How to read it

Look at the full dots near the goal. Kane has one in the penalty area. Now look at where the rest are: several are out near a touchline or around the halfway line, a long way from where a striker scores.

It's tempting to say Kane had a bad night, and he may have. But half of a receipt is the pass. A long ball under pressure that drops short counts as "didn't arrive" for Kane, and the passer hit it. The map tells you that England couldn't find him. It doesn't tell you whose fault that was.

## Change it to your team

You've now built all three by hand. Next time you don't need to. The same charts are in the course file [special_passes.py](https://github.com/HackrLife/football-data-visualisation-tutorial/blob/main/charts/special_passes.py). Here are two wide players from the same final.

```python
from special_passes import receipt_map

receipt_map(3943043, ["Nicholas Williams Arthuer", "Bukayo Saka"],
            "Spain found their winger almost twice as often as England found theirs",
            "Euro 2024 final. Each team attacks to the right");
```

![Ball receipt maps for Nico Williams and Bukayo Saka in the Euro 2024 final, drawn with the course file](../../images/ch14-step-your-players.png)

- `3943043` is the match number, and the list has one or two full names.
- The next line is your title. Look at the chart **before** you write it.
- The `;` at the end only stops Colab from printing a line of text under the chart.

For the other two charts, collect a team's passes for a season first. It takes a minute or two for each team.

```python
from special_passes import team_passes, cross_map, through_switch_map

table = team_passes("West Ham United", get("matches/2/27.json"))
cross_map(table, ["Dimitri Payet", "Aaron Cresswell"], "Your title")
through_switch_map(table, "Dimitri Payet", "Your title")
```

## If something looks wrong

| What you see | Why | The fix |
|---|---|---|
| `KeyError: 'pass.cross'` | Nobody crossed the ball in that match, so the column isn't there | Skip that match, or use `team_passes` from the course file |
| No receipts at all | The star is missing | `"Ball Receipt*"` |
| Free kicks among your crosses | StatsBomb marks those too | Leave out the names in `SET_PIECES` |
| Crosses land on the wrong post after folding | You folded each end by its own y | Decide by where the cross **started**, and fold both ends |
| Blue arrows hidden under grey ones | They were drawn first | `sort_values("arrived")` |
| Your cross count doesn't match another website | Everyone has their own rule for what a cross is | Say it's StatsBomb's |

## Practise it

Do these without looking back at the code for as long as you can.

1. Draw Albrighton's crosses without folding the pitch. How many came from each side? What does the folded map hide?
2. Make chart 2 for another Chelsea player. Willian is `"Willian Borges da Silva"`. What do you expect before you look?
3. Draw the receipts of a striker in a match you remember. Then draw the same team's other forwards. Who was the easiest to find?
4. In chart 1, keep only the crosses that arrived. Which map is quicker to read, and what does it no longer tell you?

## The notebooks

1. **[Lesson](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/14-kinds-of-pass/lesson.ipynb).** All three charts, built a piece at a time. The first two open about 110 matches, so give them a few minutes.
2. **[Test](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/14-kinds-of-pass/test.ipynb).** Eight exercises that mark themselves, from a season of Barcelona and a World Cup final.
3. **[Answers](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/14-kinds-of-pass/answers.ipynb).** Every exercise explained.

Before this: [chapter 13](../13-passes-and-carries/chapter.md). Next: [chapter 15](../15-heatmaps-zones/chapter.md).

---

Data: [StatsBomb open data](https://github.com/statsbomb/open-data).

<img src="../../assets/statsbomb-logo.png" alt="Hudl StatsBomb" width="180">
