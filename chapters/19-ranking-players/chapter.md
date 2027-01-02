# How to rank football players in Python with bars, lollipops and percentiles

Chapter 19 of 33 in the free [football data course](../../README.md). You can also [read it on barcafutbol.com](https://www.barcafutbol.com/analytics-course-19-ranking-players/).

[![Open the lesson in Colab](https://img.shields.io/badge/Open%20in%20Colab-Lesson-F47230?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/19-ranking-players/lesson.ipynb)
[![Open the test in Colab](https://img.shields.io/badge/Open%20in%20Colab-Test-257DE0?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/19-ranking-players/test.ipynb)
[![Open the answers in Colab](https://img.shields.io/badge/Open%20in%20Colab-Answers-00B894?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/19-ranking-players/answers.ipynb)

In the season Leicester won the Premier League, N'Golo Kanté took the ball off the other team 180 times. Nobody else in the league got past 163.

So he was the best ball-winner in the country? Probably. But count it per 90 minutes and he's level with Arsenal's Francis Coquelin, who played about half as much. And Leicester's opponents had the ball a lot more than Arsenal's did, so Kanté had more chances to win it.

A ranking looks like the simplest chart there is. Sort the numbers, draw the bars. The hard part is everything you decide before you draw: what you count, who you let in, and what you divide by. Change one of those and somebody else is top.

You'll build two charts:

1. A [ranking](#chart-1-the-ranking), first as bars and then as a lollipop chart: who did the most of one thing?
2. [Percentile bars](#chart-2-percentile-bars): how does one player compare with others in his position, over eight things?

Each chart is built in small steps. Every step has the same four parts: what we're doing and why, the code, what the new lines mean, and what you should see when you run it.

## Before you start

**How to follow along.** You need Google Colab, a free page that runs Python in your browser. [Open an empty notebook](https://colab.research.google.com/#create=true), copy the first grey box from this page into it, and press the play button beside it. The answer appears underneath. Then add a new box for the next piece of code. Go from top to bottom, because later boxes use what the earlier ones made.

If you'd rather not copy anything, press **Open in Colab** above. That notebook is this same page, with the code already in place.

**What you should know already.** [Chapter 6](../06-setting-up/chapter.md) explains minutes, per 90 and percentiles. We use all three here, for a whole league.

### Five words you need

| Word | What it means here |
|---|---|
| **Won the ball** | Our name for two things added together: tackles that won it, and interceptions that won it |
| **Recovery** | Picking up a loose ball that nobody had |
| **Per 90** | The number for every 90 minutes on the pitch, so that players with different minutes can be compared |
| **Percentile** | The share of a group that a player equals or beats. At 80, he equals or beats 80 in every 100 |
| **Lollipop chart** | A bar chart with thin lines for bars and a dot at the end of each one |

### Which chart answers which question?

| Chart | The question it answers | Leave it out when |
|---|---|---|
| **Ranked bars** | Who did the most of one thing? | There are only two or three names. Then write a sentence |
| **Lollipop chart** | The same, when there are more names or the values are close | The values start from something other than zero |
| **Percentile bars** | What is this player good at, next to others who do his job? | The group is small. In a group of ten, one place is ten points |

### Get the tools ready

**What and why.** We fetch three small files made for this course, then tell Python which parts of them we want. You do this once, at the top of the notebook.

```python
import urllib.request
import pandas as pd

COURSE = "https://raw.githubusercontent.com/HackrLife/football-data-visualisation-tutorial/main/"
for file in ["charts/course_style.py", "charts/course_data.py", "charts/rankings.py"]:
    urllib.request.urlretrieve(COURSE + file, file.split("/")[-1])

from course_style import new_chart, add_credit, INK, GREY, GREY_SOFT, BLUE, BLUE_SOFT, ORANGE_SOFT
from course_data import get, get_raw, minutes_played

print("Ready.")
```

What you should see:

```text
Ready.
```

**What each part does**

- `pandas` handles tables.
- The `for` loop goes round three times and downloads one file each time.
- `get` opens a StatsBomb file as a table. `get_raw` opens it as a plain list, which is much faster when there are 380 of them.
- `minutes_played` is the function from [chapter 6](../06-setting-up/chapter.md) that works out how long everyone was on the pitch.

## Chart 1: the ranking

**The question:** Who won the ball most often in the 2015/16 Premier League?

### Step 1. Write down what counts

**What and why.** "Winning the ball" isn't in the data. We have to say what we mean by it. We'll take tackles and interceptions, and only the ones where his team ended up with the ball.

We need seven more things for the second chart. Opening a whole season is slow, so we collect all eight in one go. This function looks at one event and says which of our things it is.

```python
WON = ["Won", "Success", "Success In Play", "Success Out"]

def things(event):
    kind = event["type"]["name"]
    part = event.get(kind.lower().replace(" ", "_"), {})
    sort = part.get("type", {}).get("name")
    outcome = part.get("outcome", {}).get("name")
    completed = kind == "Pass" and outcome is None

    found = {
        "won_ball": (sort == "Tackle" or kind == "Interception") and outcome in WON,
        "recoveries": kind == "Ball Recovery" and not part.get("recovery_failure"),
        "pressures": kind == "Pressure",
        "passes": completed,
        "into_final_third": completed and event["location"][0] < 80 <= part["end_location"][0],
        "set_up": "shot_assist" in part or "goal_assist" in part,
        "dribbles": kind == "Dribble" and outcome == "Complete",
        "shots": kind == "Shot" and sort != "Penalty",
    }
    return [name for name, yes in found.items() if yes]

match = get_raw("events/3754261.json")
kante = [thing for event in match if event.get("player", {}).get("id") == 3961 for thing in things(event)]
pd.Series(kante).value_counts()
```

What you should see:

```text
pressures           34
passes              32
recoveries          10
won_ball             9
into_final_third     4
dribbles             3
shots                3
set_up               1
```

**What each line does**

- `kind` is the type of event, such as "Pass" or "Ball Recovery".
- `part` is where the details are. They're stored under the same name in small letters, with a `_` for the space: "Ball Recovery" becomes `ball_recovery`. If there are no details we get an empty `{}`.
- `found` has a name and a True or False for each thing. The last line of the function keeps the names that came out True.
- `event["location"][0] < 80 <= part["end_location"][0]` is True when a pass starts before the last third and ends in it. The pitch is 120 long, so the last third starts at 80.
- `3754261` is Arsenal against Leicester in February 2016, and `3961` is Kanté's number.

Kanté won the ball 9 times in that one match, and picked up 10 loose ones.

Why `3961` and not his name? Because the files don't agree on it. In this match he's `N'Golo Kanté`. In most of the others there are two marks, `N''Golo`. A player's number never changes, so we count by number and tidy the name at the end.

### Step 2. Go through the season

**What and why.** We open all 380 matches. From each one we keep the minutes, and one row for every thing that anybody did. In Colab this takes several minutes the first time.

```python
CLOCK = ["Starting XI", "Substitution", "Half End", "Foul Committed", "Bad Behaviour"]
matches = get("matches/2/27.json")

did, time = [], []
for match_id in matches["match_id"]:
    events = get_raw(f"events/{match_id}.json")
    clock = minutes_played(pd.json_normalize([event for event in events if event["type"]["name"] in CLOCK]))
    time.append(clock)
    for event in events:
        if "player" in event:
            for thing in things(event):
                did.append((match_id, event["team"]["name"], event["player"]["id"], event["position"]["name"], thing))

did = pd.DataFrame(did, columns=["match", "team", "id", "position", "thing"])
time = pd.concat(time)
print(f"{len(did):,} rows from {did['match'].nunique()} matches")
did.head(3)
```

What you should see:

```text
500,570 rows from 380 matches
     match     team     id                   position   thing
0  3754217  Arsenal   3668             Center Forward  passes
1  3754217  Arsenal   3496  Center Attacking Midfield  passes
2  3754217  Arsenal  11386    Left Defensive Midfield  passes
```

**What each line does**

- `CLOCK` lists the only events that `minutes_played` looks at. Giving it those, and not all 3,000 or more in a match, makes this much quicker.
- `if "player" in event` skips things like the half-time whistle, which nobody did.
- The last loop adds one row for each name that `things` gives back. A pass can be two things at once, so it can add two rows.
- `.nunique()` counts how many different matches there are. It should say 380.

### Step 3. One row for each player

**What and why.** Now we count. And we add three things we'll need: the minutes, the team and the position.

```python
season = time.groupby("player.id").agg(
    player=("player.name", "first"), team=("team.name", "last"), minutes=("minutes", "sum"))
season["player"] = season["player"].str.replace("''", "'")
season["position"] = did.groupby("id")["position"].agg(lambda each: each.value_counts().idxmax())

counts = did.groupby(["id", "thing"]).size().unstack(fill_value=0)
season = season.join(counts).fillna({name: 0 for name in counts.columns})

print(len(season), "players")
season.sort_values("won_ball", ascending=False)[["player", "team", "minutes", "won_ball"]].head(5).round()
```

What you should see:

```text
550 players
                        player                  team  minutes  won_ball
player.id                                                              
3961.0            N'Golo Kanté        Leicester City   3240.0     180.0
3436.0      Idrissa Gana Gueye           Aston Villa   3260.0     163.0
4429.0      Yann Gérard M'Vila            Sunderland   3423.0     116.0
3277.0            Yohan Cabaye        Crystal Palace   2836.0     114.0
3967.0     Claudio Ariel Yacob  West Bromwich Albion   3020.0     113.0
```

**What each line does**

- `.agg(...)` makes one column from each pair: which column to use, and what to do with it.
- `.str.replace("''", "'")` turns the two marks into one.
- `each.value_counts().idxmax()` is the position that turns up most often for that player.
- `.unstack(fill_value=0)` makes a column for each thing, with 0 where a player never did it.
- `.join(counts)` puts the two tables side by side. We group by the player's number and not his name. Two people can have the same name, and you've seen that one person can have two.

Kanté 180, Gueye 163, and then a big drop to 116. That's worth a picture.

### Step 4. Draw the bars

**What and why.** One bar for each of the ten highest, longest at the top. One of them is who we're talking about, so he gets the strong colour.

```python
top = season.sort_values("won_ball", ascending=False).head(10)

fig, ax = new_chart(
    "Kanté won the ball more often than anyone in the league",
    "Tackles and interceptions that won the ball, Premier League 2015/16. The ten highest totals",
    width=9.4, height=6)
ax.set_position([0.25, 0.16, 0.68, 0.64])

for row, (name, number) in enumerate(zip(top["player"], top["won_ball"])):
    him = name == "N'Golo Kanté"
    ax.barh(row, number, height=0.66, color=BLUE if him else BLUE_SOFT)
    ax.text(number + 2, row, f"{number:.0f}", va="center", weight="semibold" if him else "normal")
    ax.text(-3, row, name, va="center", ha="right", weight="semibold" if him else "normal")

ax.set_xlim(0, 200)
ax.set_ylim(9.6, -0.6)
ax.axis("off")
add_credit(fig)
```

![Ten ranked bars. N'Golo Kanté is top with 180, then Idrissa Gueye with 163. The next eight are all between 105 and 116](../../images/ch19-step-bars.png)

**What the new lines do**

- `zip` walks through two columns together, and `enumerate` counts the rows from 0.
- `BLUE if him else BLUE_SOFT` is the whole trick of a good ranking. One strong bar, the rest pale.
- `ax.set_xlim(0, 200)` starts the bars at zero. A bar's length is its meaning, so it must start there.
- `ax.axis("off")` takes the axis away. Every bar has its number, so nobody needs it.

The two at the top played for the champions and for Aston Villa, who finished bottom. Winning the ball a lot doesn't make a team good.

But this is a season total. Kanté and Gueye both played more than 3,200 minutes. What about players who were on the pitch less?

### Step 5. Divide by the minutes, and see it go wrong

**What and why.** We work out every number per 90. Then we sort again.

```python
things_we_count = list(counts.columns)
rates = season.copy()
for name in things_we_count:
    rates[name] = season[name] / season["minutes"] * 90

rates.sort_values("won_ball", ascending=False)[["player", "team", "minutes", "won_ball"]].head(5).round(2)
```

What you should see:

```text
                      player               team  minutes  won_ball
player.id                                                         
4093.0            Jay Fulton       Swansea City    28.65     12.57
41082.0        Steve Sidwell         Stoke City    15.10     11.92
4762.0     Sergi Canós Tenes          Liverpool    11.98      7.51
10772.0          Donald Love  Manchester United    60.73      7.41
129559.0      Rees Greenwood         Sunderland    52.20      6.90
```

**What each line does**

- `season.copy()` makes a second table, so the totals stay as they were.
- The loop does the same sum for each of the eight columns.

The new leader is Jay Fulton of Swansea, with 12.57. He was on the pitch for 29 minutes all season and won the ball four times. Nobody would keep that up.

So we need a minimum, and we should pick it **before** we look at who it lets in. Half a season is easy to explain: 38 matches of 90 minutes is 3,420, and half of that is 1,710.

```python
regulars = rates[rates["minutes"] >= 1710]
print(len(regulars), "players had at least half a season")
regulars.sort_values("won_ball", ascending=False)[["player", "team", "minutes", "won_ball"]].head(5).round(3)
```

What you should see:

```text
229 players had at least half a season
                            player               team   minutes  won_ball
player.id                                                                
3437.0     Francis Joseph Coquelin            Arsenal  1743.717     5.007
3961.0                N'Golo Kanté     Leicester City  3240.167     5.000
3436.0          Idrissa Gana Gueye        Aston Villa  3260.033     4.500
3037.0     Mousa Sidi Yaya Dembélé  Tottenham Hotspur  2394.650     4.097
7780.0         Lucas Pezzini Leiva          Liverpool  2098.317     3.817
```

Now it's Coquelin at 5.007 and Kanté at 5.000. That gap is less than one tackle over a whole season. I'd call it a draw. Coquelin also only just got in, with 1,744 minutes. If we'd said 1,800, he would be gone and Kanté would be first. When a ranking depends on where you drew the line, say where you drew it.

### Step 6. Draw it as a lollipop chart

**What and why.** With twelve names and values this close, twelve thick bars become a wall of blue. A thin line with a dot puts the ink where the answer is, at the end. We also add a dashed line for the middle midfielder, so the reader knows what a normal number looks like.

```python
midfield = regulars[regulars["position"].str.contains("Defensive Midfield|Center Midfield")]
middle = midfield["won_ball"].median()
top = regulars.sort_values("won_ball", ascending=False).head(12)

SHORT = {"Francis Joseph Coquelin": "Francis Coquelin", "Idrissa Gana Gueye": "Idrissa Gueye",
         "Mousa Sidi Yaya Dembélé": "Mousa Dembélé", "Lucas Pezzini Leiva": "Lucas Leiva",
         "Fernando Francisco Reges": "Fernando", "Fernando Luiz Roza": "Fernandinho",
         "Claudio Ariel Yacob": "Claudio Yacob", "Nicolás Hernán Otamendi": "Nicolás Otamendi",
         "Jack Frank Porteous Cork": "Jack Cork"}

fig, ax = new_chart(
    "For every 90 minutes, Coquelin and Kanté were level at the top",
    "Tackles and interceptions that won the ball, per 90. Premier League 2015/16, players with 1,710 minutes or more",
    width=9.4, height=6.9)
ax.set_position([0.21, 0.17, 0.72, 0.65])

for row, (name, number) in enumerate(zip(top["player"], top["won_ball"])):
    colour = BLUE if row < 2 else "#9CC4F2"
    weight = "semibold" if row < 2 else "normal"
    ax.plot([0, number], [row, row], color=colour, linewidth=1.8)
    ax.scatter(number, row, s=95, color=colour, zorder=3)
    ax.text(number + 0.12, row, f"{number:.2f}", va="center", weight=weight)
    ax.text(-0.08, row, SHORT.get(name, name), va="center", ha="right", weight=weight)

ax.axvline(middle, color=GREY, linewidth=1, linestyle=(0, (4, 3)), zorder=4)
ax.text(middle, 12.1, f"The middle central midfielder: {middle:.2f}", ha="center", va="center", color=GREY)
ax.set_xlim(0, 5.6)
ax.set_ylim(11.6, -0.6)
ax.axis("off")
add_credit(fig)
```

![Twelve dots on thin lines. Francis Coquelin 5.01 and N'Golo Kanté 5.00 are level at the top, then Idrissa Gueye 4.50 and Mousa Dembélé 4.10. A dashed line at 2.63 marks the middle central midfielder](../../images/ch19-step-lollipop.png)

**What the new lines do**

- `.median()` is the one in the middle when you line them all up. Half of the central midfielders are above it.
- `ax.plot([0, number], [row, row])` draws the thin line, and `ax.scatter` puts the dot on its end.
- `zorder=3` keeps the dot on top of the line.
- `SHORT` turns the long names into the ones people use. Anybody who isn't in it keeps his own.
- `ax.axvline` draws a line from top to bottom.

### Step 7. Ask who had more chances

**What and why.** You can't win the ball while your own team has it. So how much did their opponents have it? We count the other team's completed passes in every match.

```python
passes = did[did["thing"] == "passes"].groupby(["match", "team"]).size().reset_index(name="own")
passes["both"] = passes.groupby("match")["own"].transform("sum")
faced = (passes["both"] - passes["own"]).groupby(passes["team"]).mean()

for name in ["Francis Joseph Coquelin", "N'Golo Kanté", "Idrissa Gana Gueye"]:
    him = regulars[regulars["player"] == name].iloc[0]
    print(f"{name}: {him['won_ball']:.2f} per 90. Opponents completed {faced[him['team']]:.0f} passes a match. "
          f"That's {100 * him['won_ball'] / faced[him['team']]:.2f} for every 100 passes")
```

What you should see:

```text
Francis Joseph Coquelin: 5.01 per 90. Opponents completed 334 passes a match. That's 1.50 for every 100 passes
N'Golo Kanté: 5.00 per 90. Opponents completed 411 passes a match. That's 1.22 for every 100 passes
Idrissa Gana Gueye: 4.50 per 90. Opponents completed 418 passes a match. That's 1.08 for every 100 passes
```

**What each line does**

- `.transform("sum")` adds up both teams in a match and writes the total on both rows. Take away your own passes and the other team's are left.
- `.mean()` is the average over the team's 38 matches.

Arsenal's opponents completed 334 passes a match and Leicester's 411. So Coquelin had less to work with and won it just as often. For the passes they faced, he's ahead of Kanté.

### How to read it

Start with the gap, not the order. Two players are on 5, then there's a step down to Gueye, and after Dembélé the rest are close together. Third and fourth are far enough apart to talk about. Eighth and twelfth aren't.

Then the dashed line. Kanté and Coquelin won the ball nearly twice as often as the midfielder in the middle.

So who was the best? You've now seen three honest answers. Kanté had the most over the season. Per 90 they were level. And allowing for how much the other team had the ball, it was Coquelin. Kanté did it over nearly twice as many minutes, and that counts for something too. None of those numbers is the real one. Each one answers a different question, so put the question in the subtitle.

## Chart 2: percentile bars

**The question:** Kanté won the ball more than almost anyone. What about the rest of his game?

### Step 1. Choose who he's compared with

**What and why.** It would be silly to compare his passing with a goalkeeper's. We want the players who do the same job for at least half a season. We made that group already, for the dashed line.

```python
print(len(midfield), "central midfielders")
print(midfield["position"].value_counts())
```

What you should see:

```text
47 central midfielders
position
Right Center Midfield        13
Left Defensive Midfield      12
Right Defensive Midfield     12
Left Center Midfield          8
Center Defensive Midfield     2
Name: count, dtype: int64
```

**What each line does**

- `midfield` has everyone whose usual position has "Defensive Midfield" or "Center Midfield" in it.

47 is a decent size. Each player is about two points, so a difference of two or three points means one place in the queue.

### Step 2. Turn his numbers into places

**What and why.** For each of the eight things, we ask what share of the 47 he equals or beats. Chapter 6 did it with a small function for one number. pandas can do it for the whole table.

```python
names = {"won_ball": "Won the ball", "recoveries": "Loose balls picked up", "pressures": "Pressures",
         "passes": "Passes completed", "into_final_third": "Passes into the last third",
         "set_up": "Passes that led to a shot", "dribbles": "Dribbles completed", "shots": "Shots"}

places = midfield[list(names)].rank(method="max", pct=True) * 100
places["player"] = midfield["player"]

kante = midfield["player"] == "N'Golo Kanté"
pd.DataFrame({"per 90": midfield[kante][list(names)].iloc[0],
              "percentile": places[kante][list(names)].iloc[0]}).round(2)
```

What you should see:

```text
                  per 90  percentile
won_ball            5.00       97.87
recoveries          7.50      100.00
pressures          25.17       97.87
passes             33.39       12.77
into_final_third    3.36       14.89
set_up              0.75       44.68
dribbles            1.33       80.85
shots               0.58       34.04
```

**What each line does**

- `names` has our short column names and the words we'll print. Its order is the order of the chart: work without the ball first, then with it.
- `.rank(pct=True)` gives each player his place as a share of the group, and `* 100` makes it a percentile.
- `method="max"` decides what happens when two players are equal: both get the better place. That's what "equals or beats" means.

**Check it by hand.** Nobody picked up more loose balls than Kanté, so his percentile there is 100. Only Coquelin won it more often, so he beats or equals 46 of the 47. 46 divided by 47 is 0.979.

### Step 3. Draw plain bars

**What and why.** Every bar is now on the same scale, from 0 to 100. That's the point of percentiles. Passes and shots can sit on one chart.

```python
his = places[kante].iloc[0]

fig, ax = new_chart("Kanté's percentiles, without any help", "Against 47 central midfielders, Premier League 2015/16",
                    width=9.4, height=5.6)
ax.set_position([0.28, 0.17, 0.64, 0.62])
for row, column in enumerate(names):
    ax.barh(row, his[column], color=BLUE)
ax.set_yticks(range(8), names.values())
ax.set_xlim(0, 100)
ax.invert_yaxis()
add_credit(fig)
```

![Eight plain bars for Kanté. The first three are close to 100, passes completed and passes into the last third are close to 15, and the others are in between](../../images/ch19-step-plain.png)

**What the new lines do**

- `ax.set_yticks(range(8), names.values())` writes the words next to the bars.
- `ax.invert_yaxis()` puts the first one at the top.

It's right, but it makes you work. Is 45 good? How many passes is that? And where's the middle?

### Step 4. Help the reader

**What and why.** Four additions: a pale track so you can see how far there was to go, a dashed line at the middle, a second colour for the bottom half, and both numbers, the percentile and the real one. We put it in a function because we'll want a second player in a minute.

```python
def draw_bars(ax, name, words):
    his = places[places["player"] == name].iloc[0]
    real = midfield[midfield["player"] == name].iloc[0]
    for row, column in enumerate(names):
        share = his[column]
        top_half = share >= 50
        ax.barh(row, 100, height=0.6, color=GREY_SOFT)
        ax.barh(row, share, height=0.6, color=BLUE if top_half else ORANGE_SOFT)
        edge = 48.5 if 50 <= share < 58 else share - 1.5
        ax.text(edge, row, f"{share:.0f}", va="center", ha="right", weight="semibold",
                color="white" if top_half else INK, zorder=5)
        ax.text(103, row, f"{real[column]:.1f}" if real[column] >= 10 else f"{real[column]:.2f}", va="center", color=GREY)
    ax.axvline(50, color=INK, linewidth=1, linestyle=(0, (4, 3)), zorder=4)
    ax.text(0, -0.85, words, fontsize=12.5, weight="semibold", va="center")
    ax.text(103, -0.85, "per 90", fontsize=9.5, color=GREY, va="center")
    ax.set_xlim(0, 100)
    ax.set_ylim(7.5, -0.5)
    ax.axis("off")

fig, ax = new_chart(
    "Kanté was near the top without the ball and near the bottom for passing",
    "Against 47 central midfielders with 1,710 minutes or more, Premier League 2015/16",
    width=9.4, height=6.6)
ax.set_position([0.29, 0.175, 0.6, 0.6])
draw_bars(ax, "N'Golo Kanté", "N'Golo Kanté, Leicester")
for row, words in enumerate(names.values()):
    ax.text(-3, row, words, va="center", ha="right")
fig.text(0.5, 0.118, "Bar: the share of the group he equals or beats. Dashed line: the middle of the group",
         ha="center", va="center", color=GREY)
add_credit(fig)
```

![Percentile bars for Kanté. Won the ball 98, loose balls 100, pressures 98, passes completed 13, passes into the last third 15, passes that led to a shot 45, dribbles 81, shots 34](../../images/ch19-step-kante.png)

**What the new lines do**

- There are two `ax.barh` lines. The first draws the pale track, always 100 long. The second draws his bar on top.
- `top_half` picks the colour. Blue and orange can be told apart by nearly everyone, and the dashed line says the same thing without any colour.
- `edge` is where the number goes: just inside the end of the bar. Between 50 and 58 it would land on the dashed line, so we move it to the left.
- `103` is just past the end of the track. That's where the real number goes.

### Step 5. Put somebody next to him

**What and why.** A profile says more when there's a different one beside it. Cesc Fàbregas was a central midfielder in the same league, in the same season, with about as many minutes.

```python
fig, ax = new_chart(
    "Kanté got the ball back. Fàbregas moved it forward",
    "Against 47 central midfielders with 1,710 minutes or more, Premier League 2015/16",
    width=12.2, height=6.6)
ax.remove()

pair = [("N'Golo Kanté", "N'Golo Kanté, Leicester"), ("Francesc Fàbregas i Soler", "Cesc Fàbregas, Chelsea")]
for place, (name, words) in enumerate(pair):
    ax = fig.add_axes([0.215 + place * 0.395, 0.175, 0.325, 0.6])
    draw_bars(ax, name, words)
    if place == 0:
        for row, label in enumerate(names.values()):
            ax.text(-3, row, label, va="center", ha="right")

fig.text(0.5, 0.118, "Bar: the share of the group he equals or beats. Dashed line: the middle of the group",
         ha="center", va="center", color=GREY)
add_credit(fig)
```

![Percentile bars for Kanté and Fàbregas side by side. Fàbregas: won the ball 51, loose balls 34, pressures 89, passes completed 100, passes into the last third 100, passes that led to a shot 98, dribbles 36, shots 81](../../images/ch19-step-two.png)

**What the new lines do**

- `fig.add_axes([left, bottom, width, height])` makes a drawing area for each player, as shares of the page.
- `if place == 0` writes the labels once, on the left.

### How to read it

Read across, one line at a time. Winning the ball: 98 against 51. Passes completed: 13 against 100. Passes into the last third: 15 against 100. They have the same job on the team sheet, and they spent their afternoons very differently.

One line surprises people. Fàbregas made a lot of pressures, as many as 89% of the group, or more. He isn't remembered for running after people.

Now the warnings. **An orange bar isn't a bad mark.** Leicester completed 274 passes a match and Chelsea more than 450. Kanté's 13 says at least as much about the team as about him. And **percentiles hide the distance**. Kanté's 1.33 completed dribbles are at 81, which sounds like a lot more than most. It's about one more per match than the player at the very bottom. That's why the real number is printed next to every bar.

There's one more trap, for when you choose your own eight. Some things are better when there are **fewer** of them, like fouls or losing the ball. If you draw those the same way, the worst player gets the longest bar. Turn the ranking round with `ascending=False`, and say so in the label: "Fouls (fewer is better)".

## Change it to your team

You've now built all of it by hand. Next time you don't need to. The same charts are in the course file [rankings.py](https://github.com/HackrLife/football-data-visualisation-tutorial/blob/main/charts/rankings.py). Here is Euro 2024: who set up the most shots for every 90 minutes? It has 51 matches, so it's quick.

```python
from rankings import player_season, per_90, known_as, lollipops

euro = per_90(player_season(get("matches/55/282.json")))
euro = euro[euro["minutes"] >= 270]
top = euro.sort_values("set_up", ascending=False).head(10)
top.index = known_as(top)

lollipops(top["set_up"], "For every 90 minutes, Eriksen set up the most shots at Euro 2024",
          "Passes that led to a shot, per 90. Players with 270 minutes or more", highlight="Christian Eriksen");
```

![Ten lollipops for passes that led to a shot per 90 at Euro 2024. Christian Eriksen is top with 4.15, then Ousmane Dembélé 3.39 and Lamine Yamal 3.05](../../images/ch19-step-your-ranking.png)

- `player_season(...)` does steps 1 to 3 for any match list. `per_90` does step 5.
- `270` is three full matches. In a tournament you can't ask for more than that, or only the finalists are left.
- `known_as(top)` looks up the everyday names, so you don't have to write a `SHORT` list. It opens a file for each player, so only use it on the few you're going to draw.
- The `;` at the end only stops Colab from printing a line of text under the chart.

And percentile bars for anyone in the group:

```python
from rankings import percentile_bars

wingers = euro[euro["position"].isin(["Left Wing", "Right Wing"])]
percentile_bars(wingers, ["Nicholas Williams Arthuer", "Bukayo Saka"],
                {"dribbles": "Dribbles completed", "set_up": "Passes that led to a shot", "shots": "Shots"},
                "Your title", "Against the wingers with 270 minutes or more, Euro 2024")
```

## If something looks wrong

| What you see | Why | The fix |
|---|---|---|
| Somebody you've never heard of is top | He had a few minutes | Set a minimum, and pick it before you look |
| A player isn't there, or some of his matches are missing | His name is written in more than one way | `season[season["player"].str.contains("Kant")]` |
| The shortest bar is at the top | The y axis counts upwards | `ax.invert_yaxis()`, or the bigger number first in `set_ylim` |
| A tiny lead looks huge | The axis doesn't start at zero | `ax.set_xlim(0, ...)`, always for bars and lollipops |
| Tied players have different places | pandas took an average, or the order of the rows | `rank(method="max")` |
| The worst player has the longest bar | Fewer is better for that one | `ascending=False` for that column, and say it in the label |
| Your tackles don't match another website | Everyone has their own rule | Say it's StatsBomb's |

## Practise it

Do these without looking back at the code for as long as you can.

1. Rank the league by passes that led to a shot, as a total and then per 90. Is it the same name at the top? This one is less of an argument.
2. Change the minimum to 900 minutes and then to 2,500. Who comes in, and who goes? Which would you be happy to defend?
3. Draw Gueye's percentile bars next to Kanté's. Aston Villa finished bottom. Can you see it?
4. Swap the order in `names` so the biggest bar comes first. Is it easier to read, or harder to compare with the next player?

## The notebooks

1. **[Lesson](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/19-ranking-players/lesson.ipynb).** Every chart, built a piece at a time. It opens a whole Premier League season, so give it a few minutes.
2. **[Test](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/19-ranking-players/test.ipynb).** Eight exercises that mark themselves, from the 2023 Women's World Cup.
3. **[Answers](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/19-ranking-players/answers.ipynb).** Every exercise explained.

Before this: [chapter 18](../18-team-shape/chapter.md). Next: [chapter 20](../20-comparing-the-crowd/chapter.md).

---

Data: [StatsBomb open data](https://github.com/statsbomb/open-data).

<img src="../../assets/statsbomb-logo.png" alt="Hudl StatsBomb" width="180">
