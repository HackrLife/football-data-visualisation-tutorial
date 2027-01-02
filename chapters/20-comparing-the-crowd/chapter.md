# How to compare every team and player in Python with scatter plots and beeswarms

Chapter 20 of 33 in the free [football data course](../../README.md). You can also [read it on barcafutbol.com](https://www.barcafutbol.com/analytics-course-20-comparing-the-crowd/).

[![Open the lesson in Colab](https://img.shields.io/badge/Open%20in%20Colab-Lesson-F47230?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/20-comparing-the-crowd/lesson.ipynb)
[![Open the test in Colab](https://img.shields.io/badge/Open%20in%20Colab-Test-257DE0?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/20-comparing-the-crowd/test.ipynb)
[![Open the answers in Colab](https://img.shields.io/badge/Open%20in%20Colab-Answers-00B894?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/20-comparing-the-crowd/answers.ipynb)

Lionel Messi completed 5.69 dribbles for every 90 minutes in the 2015/16 La Liga season. Is that a lot?

You can't tell from the number. You could make a ranking, as in [chapter 19](../19-ranking-players/chapter.md), and see that he was first. But a ranking of ten leaves out everybody else, and everybody else is the answer. The attacker in the middle of the league completed 1.38.

So in this chapter we stop showing only the top. We draw all 20 teams, and then all 69 attackers, and let the reader see where one of them stands.

You'll build two charts:

1. A [scatter with average lines](#chart-1-the-scatter-with-average-lines): two numbers for every team. Does having the ball lead to better chances?
2. A [beeswarm](#chart-2-the-beeswarm): one number for every player, one dot each. How far from the crowd is Messi?

Each chart is built in small steps. Every step has the same four parts: what we're doing and why, the code, what the new lines mean, and what you should see when you run it.

## Before you start

**How to follow along.** You need Google Colab, a free page that runs Python in your browser. [Open an empty notebook](https://colab.research.google.com/#create=true), copy the first grey box from this page into it, and press the play button beside it. The answer appears underneath. Then add a new box for the next piece of code. Go from top to bottom, because later boxes use what the earlier ones made.

If you'd rather not copy anything, press **Open in Colab** above. That notebook is this same page, with the code already in place.

**What you should know already.** [Chapter 11](../11-shots-and-chances/chapter.md) explains expected goals, or xG. [Chapter 19](../19-ranking-players/chapter.md) makes the table of players that we use for the second chart.

### Five words you need

| Word | What it means here |
|---|---|
| **Scatter** | A chart with one dot for each team or player. Left to right is one number, up and down is another |
| **Average line** | A line across the chart at the average, so you can see who's above it and who's below |
| **Share of the passes** | A team's completed passes as a percentage of both teams' completed passes. It's our stand-in for possession |
| **xG difference** | The chances a team made, minus the chances it gave away, per match |
| **Beeswarm** | A row of dots where the ones that would overlap are pushed up or down. It ends up looking like a swarm of bees |

### Which chart answers which question?

| Chart | The question it answers | Leave it out when |
|---|---|---|
| **Scatter with average lines** | Do two things go together, and who breaks the pattern? | The two numbers are really the same thing, such as shots and shots on target. They'll always go together |
| **Beeswarm** | Where does one player stand in the whole crowd? | There are fewer than about 20 dots, or more than about 300. Few dots don't make a shape, and too many won't fit |

### Get the tools ready

**What and why.** We fetch four small files made for this course, then tell Python which parts of them we want. You do this once, at the top of the notebook.

```python
import urllib.request
import pandas as pd

COURSE = "https://raw.githubusercontent.com/HackrLife/football-data-visualisation-tutorial/main/"
for file in ["charts/course_style.py", "charts/course_data.py", "charts/rankings.py", "charts/crowd.py"]:
    urllib.request.urlretrieve(COURSE + file, file.split("/")[-1])

from course_style import new_chart, add_credit, INK, GREY, BLUE, BLUE_SOFT, ORANGE
from course_data import get, get_raw
from rankings import player_season, per_90

print("Ready.")
```

What you should see:

```text
Ready.
```

**What each part does**

- `get` opens a StatsBomb file as a table, and `get_raw` opens it as a plain list, which is faster.
- `player_season` and `per_90` are what you built by hand in [chapter 19](../19-ranking-players/chapter.md).

## Chart 1: the scatter with average lines

**The question:** Did the teams with more of the ball also make the better chances?

### Step 1. Count both teams in every match

**What and why.** We want two numbers for each team: its share of the passes and its xG difference. Both need the opponent too. So for every match we write down two rows, one for each side, and each row has both teams' numbers.

Penalties are left out of the xG. They're worth nearly 0.8 each and they say more about the referee's afternoon than about how a team plays.

```python
matches = get("matches/11/27.json")

rows = []
for match in matches.to_dict("records"):
    home, away = match["home_team.home_team_name"], match["away_team.away_team_name"]
    passes, xg = {home: 0, away: 0}, {home: 0, away: 0}
    for event in get_raw(f"events/{match['match_id']}.json"):
        kind, team = event["type"]["name"], event["team"]["name"]
        if kind == "Pass" and "outcome" not in event["pass"]:
            passes[team] += 1
        if kind == "Shot" and event["shot"]["type"]["name"] != "Penalty":
            xg[team] += event["shot"]["statsbomb_xg"]
    goals = {home: match["home_score"], away: match["away_score"]}
    for team, other in [(home, away), (away, home)]:
        points = 3 if goals[team] > goals[other] else 1 if goals[team] == goals[other] else 0
        rows.append((team, passes[team], passes[other], xg[team], xg[other], points))

rows = pd.DataFrame(rows, columns=["team", "passes", "their_passes", "xg", "their_xg", "points"])
print(len(rows), "rows from", len(matches), "matches")
rows.head(2).round(2)
```

What you should see:

```text
760 rows from 380 matches
             team  passes  their_passes    xg  their_xg  points
0     Real Madrid     701           307  2.22      0.66       3
1  Sporting Gijón     307           701  0.66      2.22       0
```

**What each line does**

- `matches.to_dict("records")` turns the match list into something we can walk through one match at a time.
- `{home: 0, away: 0}` is a scoreboard. It starts at nil-nil and we add to it.
- `"outcome" not in event["pass"]` means the pass was completed. StatsBomb only writes an outcome when a pass went wrong.
- The last loop goes round twice: once from the home team's side and once from the away team's.
- `3 if ... else 1 if ... else 0` gives the points: a win, a draw or a defeat.

### Step 2. One row for each team

**What and why.** Every team now has 38 rows. We add them up.

```python
teams = rows.groupby("team").agg(passes=("passes", "sum"), their_passes=("their_passes", "sum"),
                                 xg=("xg", "mean"), their_xg=("their_xg", "mean"), points=("points", "sum"))
teams["share"] = 100 * teams["passes"] / (teams["passes"] + teams["their_passes"])
teams["xg_difference"] = teams["xg"] - teams["their_xg"]

teams.sort_values("points", ascending=False)[["points", "share", "xg_difference"]].head(5).round(2)
```

What you should see:

```text
                 points  share  xg_difference
team                                         
Barcelona            91  69.91           1.17
Real Madrid          90  58.79           0.86
Atlético Madrid      88  48.00           0.70
Villarreal           64  45.23          -0.07
Athletic Club        62  48.98           0.29
```

**What each line does**

- `"sum"` adds the passes of the whole season. `"mean"` gives the average xG per match.
- `share` is a percentage: own passes divided by everybody's passes in those matches.

**Check it against something you know.** Barcelona 91 points, Real Madrid 90, Atlético Madrid 88. That's the final table of 2015/16, so no match is missing.

Now look at the third row. Atlético had 48% of the passes, less than their opponents.

### Step 3. Draw the plain scatter

**What and why.** One dot for each team. Share of the passes goes from left to right, xG difference goes up.

```python
fig, ax = new_chart("Twenty dots and no story yet", "La Liga 2015/16", width=9.4, height=6.4)
ax.set_position([0.1, 0.17, 0.85, 0.66])
ax.scatter(teams["share"], teams["xg_difference"], s=95, color=BLUE)
ax.set_xlabel("Share of the completed passes (%)")
ax.set_ylabel("xG difference per match, without penalties")
add_credit(fig)
```

![Twenty dots with no names. One is far out in the top right corner. Most of the others are in a loose cloud on the left](../../images/ch20-step-plain.png)

**What the new lines do**

- `ax.scatter(x, y)` takes two whole columns. The first says how far right each dot goes, the second how high.
- `s=95` is the size of the dots.

You can see a slope, from the bottom left to the top right. But who is who? And what counts as high?

### Step 4. Add the average lines

**What and why.** Two lines cut the chart into four corners, and each corner means something. Top right: more of the ball and better chances. Top left: less of the ball and still better chances. That's the corner to look at first.

```python
average_share = teams["share"].mean()
average_difference = teams["xg_difference"].mean()
print(f"Average share {average_share:.1f}%, average xG difference {average_difference:.2f}")

fig, ax = new_chart("Two lines make four corners", "La Liga 2015/16. Dashed lines: the average of the 20 teams", width=9.4, height=6.4)
ax.set_position([0.1, 0.17, 0.85, 0.66])
ax.axvline(average_share, color=GREY, linewidth=1, linestyle=(0, (4, 3)))
ax.axhline(average_difference, color=GREY, linewidth=1, linestyle=(0, (4, 3)))
ax.scatter(teams["share"], teams["xg_difference"], s=95, color=BLUE, zorder=3)
ax.set_xlabel("Share of the completed passes (%)")
ax.set_ylabel("xG difference per match, without penalties")
add_credit(fig)
```

What you should see:

```text
Average share 49.7%, average xG difference 0.00
```

![The same dots with a dashed line down at 49.7% and a dashed line across at zero. Three dots are in the top left corner, above the line across but left of the line down](../../images/ch20-step-lines.png)

**What the new lines do**

- `ax.axvline` draws a line from top to bottom, `ax.axhline` one from side to side.
- `zorder=3` keeps the dots on top of the lines.

The average xG difference is zero, and it has to be. Every chance one team makes is a chance another team gives away, so it all cancels out. If you ever draw this chart for a full league and the line isn't at zero, something is missing from your data.

### Step 5. Say who matters

**What and why.** Writing 20 names would fill the chart with letters. We name the ones the reader will look for, and the ones that break the pattern. Atlético get the strong colour, because they're what the chart is about.

```python
side = {"Barcelona": "left", "Real Madrid": "right", "Atlético Madrid": "left", "Sevilla": "right", "Athletic Club": "left",
        "Celta Vigo": "above", "Rayo Vallecano": "right", "Las Palmas": "right", "Villarreal": "above", "Granada": "left",
        "Sporting Gijón": "above", "Valencia": "right"}

fig, ax = new_chart("Atlético finished third with less than half of the passes",
                    "Every team in La Liga 2015/16. Dashed lines: the average of the 20 teams", width=9.4, height=7)
ax.set_position([0.1, 0.16, 0.85, 0.67])
ax.axvline(average_share, color=GREY, linewidth=1, linestyle=(0, (4, 3)))
ax.axhline(average_difference, color=GREY, linewidth=1, linestyle=(0, (4, 3)))

move = {"left": (-0.6, 0, "right", "center"), "right": (0.6, 0, "left", "center"), "above": (0, 0.085, "center", "bottom")}
for name, team in teams.iterrows():
    him = name == "Atlético Madrid"
    ax.scatter(team["share"], team["xg_difference"], s=95, color=BLUE if him else "#9CC4F2", zorder=3)
    if name in side:
        right, up, ha, va = move[side[name]]
        ax.text(team["share"] + right, team["xg_difference"] + up, name, ha=ha, va=va, weight="semibold" if him else "normal", zorder=4)

corner = dict(color=GREY, fontsize=9.5, style="italic")
ax.text(37.8, 1.36, "Less of the ball, better chances", va="top", **corner)
ax.text(74.7, 1.36, "More of the ball, better chances", va="top", ha="right", **corner)
ax.text(37.8, -0.76, "Less of the ball, worse chances", **corner)
ax.text(74.7, -0.76, "More of the ball, worse chances", ha="right", **corner)

ax.set_xlim(37.5, 75)
ax.set_ylim(-0.8, 1.4)
ax.set_xlabel("Share of the completed passes (%)")
ax.set_ylabel("xG difference per match, without penalties")
ax.spines[["top", "right"]].set_visible(False)
add_credit(fig)
```

![Scatter of the 20 La Liga teams with names. Barcelona, 69.9% and plus 1.17, are far out in the top right, then Real Madrid. Atlético Madrid are in the top left corner with 48.0% and plus 0.70. Las Palmas are at the bottom with 56.0% and minus 0.57](../../images/ch20-step-scatter.png)

**What the new lines do**

- `side` has the names we want to write, and which side of the dot they go on. A few can't be on the right, because another dot or a line is in the way. You find that out by drawing it once and looking.
- `move` turns those words into a small step away from the dot, and says which edge of the name should be there.
- `teams.iterrows()` goes through the table one team at a time.
- `corner` holds the style of the four small labels, and `**corner` hands it over each time.

### Step 6. Put a number on the pattern

**What and why.** The dots slope upwards, but how tightly do they go together? A correlation answers that with one number. 1 means they always rise together, and 0 means there's no connection.

```python
teams[["share", "xg_difference", "points"]].corr().round(2)
```

What you should see:

```text
               share  xg_difference  points
share           1.00           0.62     0.6
xg_difference   0.62           1.00     0.9
points          0.60           0.90     1.0
```

**What the new line does**

- `.corr()` compares every column with every other one.

Share of the passes and xG difference: 0.62. They go together, loosely. xG difference and points: 0.90, which is very close. Share and points: 0.60.

A correlation doesn't tell you **why**. Good teams have more of the ball, and they also make better chances. That doesn't mean a weak team would get better by passing more. Las Palmas passed a lot.

### How to read it

Find the big pattern first. More of the ball and better chances go together, and Barcelona are so far out that they nearly make the pattern by themselves. Then look for who breaks it.

Atlético had 48.0% of the passes and an xG difference of +0.70. Only Barcelona and Real Madrid did better, and they had 69.9% and 58.8%. Sevilla and Athletic Club are in the same corner, closer to the middle.

In the opposite corner is Las Palmas: 56.0% of the passes and the worst xG difference in the league, -0.57. They had the ball and the other team had the chances.

One team isn't explained by this chart at all. Villarreal finished fourth with 64 points, and their dot is just below the line, at -0.07. A dot far from where the league table would put it isn't a mistake. It's where you go and look next.

## Chart 2: the beeswarm

**The question:** How unusual was Messi's 5.69?

### Step 1. Make the crowd

**What and why.** We compare attackers with attackers, and only those with at least half a season. The table comes from `player_season`, and the minimum is the 1,710 minutes we used in chapter 19.

```python
season = per_90(player_season(matches))
regulars = season[season["minutes"] >= 1710]

in_front = regulars["position"].str.contains("Forward|Wing|Attacking|Left Midfield|Right Midfield")
at_the_back = regulars["position"].str.contains("Back")
attackers = regulars[in_front & ~at_the_back]

print(len(attackers), "attackers")
print(attackers["dribbles"].describe().round(2))
```

What you should see:

```text
69 attackers
count    69.00
mean      1.55
std       0.99
min       0.30
25%       0.87
50%       1.38
75%       1.86
max       5.69
Name: dribbles, dtype: float64
```

**What each line does**

- The `|` in the text means "or". The position has to have one of those words in it.
- `~at_the_back` means "not". Without it we'd let in wing-backs, because "Left Wing Back" has the word "Wing" in it.
- `.describe()` gives the average, the middle, the lowest and the highest.

69 attackers. The middle one completed 1.38 dribbles per 90, and three in four completed fewer than 1.9. The highest is 5.69.

### Step 2. Put everybody on one line

**What and why.** We only have one number for each player, so the dots only need one direction. Let's put them all at the same height.

```python
fig, ax = new_chart("Everybody on one line", "Dribbles completed per 90. 69 attackers, La Liga 2015/16", width=9.4, height=3.6)
ax.set_position([0.05, 0.3, 0.9, 0.35])
ax.scatter(attackers["dribbles"], [0] * len(attackers), s=95, color=BLUE)
ax.set_xlim(0, 6.1)
ax.set_yticks([])
ax.spines[["top", "right", "left"]].set_visible(False)
add_credit(fig)
```

![A single row of overlapping dots. Most are between 0 and 3 and lie on top of each other. Two are on their own far to the right](../../images/ch20-step-line.png)

**What the new lines do**

- `[0] * len(attackers)` makes a list with a zero for every player. That's the height.
- `ax.set_yticks([])` takes the numbers off the side. Up and down mean nothing here. The line after it takes away the sides of the box.

You can already see two players away from the rest. But on the left the dots are on top of each other, and you can't count them. Is that 20 players or 50?

### Step 3. Push the dots apart

**What and why.** We go through the players from the lowest to the highest. Each dot tries to sit on the line. If it would touch one that's already there, it tries a little higher, then a little lower, then higher again, until there's room.

It's easiest to measure everything in dots. Two dots don't touch when their centres are at least one dot apart.

```python
WIDTH, DOT = 9.4 * 0.9, 11 / 72
LOW, HIGH = 0, 6.1
across = WIDTH / DOT / (HIGH - LOW)

placed, height = [], {}
for name, number in attackers["dribbles"].sort_values().items():
    step = 0
    while True:
        up = 0.1 * ((step + 1) // 2) * (1 if step % 2 else -1)
        if all((number * across - x) ** 2 + (up - y) ** 2 >= 1 for x, y in placed):
            break
        step += 1
    placed.append((number * across, up))
    height[name] = up

height = pd.Series(height)[attackers.index]
print(f"{across:.1f} dots fit between 0 and 1. The swarm is {height.max() - height.min() + 1:.1f} dots tall")
```

What you should see:

```text
9.1 dots fit between 0 and 1. The swarm is 7.0 dots tall
```

**What each line does**

- The page is 9.4 inches wide and the drawing area is 0.9 of it. There are 72 points in an inch, and we want dots that are 11 points wide, so `DOT` is the width of one in inches.
- `across` is how many dots fit side by side between 0 dribbles and 1 dribble.
- `up` goes 0, 0.1, -0.1, 0.2, -0.2 and so on as `step` counts up.
- `(number * across - x) ** 2 + (up - y) ** 2` is the distance between two dots, squared. It's the same rule for triangles you learned at school.
- `while True` keeps trying until `break` stops it.

The number never changes. A dot only moves up or down, so its place from left to right is still exact.

If you've used the library seaborn, it has this ready as [`swarmplot`](https://seaborn.pydata.org/generated/seaborn.swarmplot.html). Doing it once by hand shows you that the height means nothing.

### Step 4. Draw the swarm

**What and why.** Pale dots for the crowd, strong ones for the two we're talking about, and a dashed line for the middle. With a pale crowd the reader sees the shape first and then the names.

```python
fig, ax = new_chart("No other attacker dribbled past people like Messi and Neymar",
                    "Dribbles completed per 90. One dot for each of the 69 attackers with 1,710 minutes or more, La Liga 2015/16",
                    width=9.4, height=4.3)
ax.set_position([0.05, 0.27, 0.9, 0.47])
ax.set_xlim(LOW, HIGH)
room = 4.3 * 0.47 / DOT / 2
ax.set_ylim(-room, room)

stars = {"Lionel Andrés Messi Cuccittini": "Messi", "Neymar da Silva Santos Junior": "Neymar"}
for who, player in attackers.iterrows():
    star = player["player"] in stars
    ax.scatter(player["dribbles"], height[who], s=12 ** 2 if star else 9.8 ** 2, color=BLUE if star else BLUE_SOFT, zorder=3)
    if star:
        ax.text(player["dribbles"], 1.1, f"{stars[player['player']]}\n{player['dribbles']:.2f}", ha="center", va="bottom", weight="semibold")

middle = attackers["dribbles"].median()
ax.axvline(middle, color=GREY, linewidth=1, linestyle=(0, (4, 3)), zorder=1)
ax.text(middle + 0.06, -room, f"The attacker in the middle: {middle:.2f}", color=GREY, va="bottom")
ax.set_yticks([])
ax.spines[["top", "right", "left"]].set_visible(False)
add_credit(fig)
```

![Beeswarm of 69 attackers by completed dribbles per 90. Most are between 0.3 and 3.5, with the middle at 1.38. Neymar at 4.81 and Messi at 5.69 are on their own on the right](../../images/ch20-step-swarm.png)

**What the new lines do**

- `room` is half the height of the drawing area, measured in dots. With that, one dot up is as big as one dot across, and the spacing we worked out is right on the page.
- `s=9.8 ** 2` is the size. matplotlib wants the width squared. 9.8 is a bit less than 11, so there's a small gap between the dots.
- `\n` starts a new line, so the number goes under the name.

### Step 5. The same crowd, three questions

**What and why.** One measure can flatter a player. So we ask three things at once: dribbles, passes that led to a shot, and shots. Luis Suárez joins the other two. You've built a swarm by hand now, so this time we let the course file do it.

```python
from crowd import beeswarm

table = attackers.set_index("player").rename(index={**stars, "Luis Alberto Suárez Díaz": "Suárez"})
table = table[["dribbles", "set_up", "shots"]]
table.columns = ["Dribbles completed", "Passes that led to a shot", "Shots, without penalties"]

beeswarm(table, "Messi was near the front of the crowd for all three",
         "Per 90. One dot for each of the 69 attackers with 1,710 minutes or more, La Liga 2015/16",
         highlight=["Messi", "Neymar", "Suárez"]);
```

![Three beeswarms for the same attackers, with Messi, Neymar and Suárez picked out. Dribbles: 5.69, 4.81 and 1.38. Passes that led to a shot: 2.35, 2.67 and 1.65. Shots: 4.80, 3.30 and 3.69](../../images/ch20-step-three.png)

**What the new lines do**

- `.set_index("player")` makes the names the labels of the rows, and `.rename` swaps three of them for short ones.
- `beeswarm` makes one row for each column of the table. Each row has its own scale, because 2 dribbles and 2 shots aren't the same thing.
- `highlight` takes up to three names. With more than that nobody stands out.

### How to read it

Look at the shape before the names. For dribbles there's a thick crowd between 0.5 and 2, then a few on their own, and then a gap of more than one whole dribble before Neymar. No other gap in the crowd is that wide. Third among these attackers was Éver Banega with 3.47. Messi wasn't the best of a close group. He and Neymar were somewhere else.

Now compare the other two rows. For passes that led to a shot, Neymar is first and Messi is fourth, but the dots thin out slowly and there's no gap. Six players are between 2.2 and 2.7. They're ahead of the crowd, and they aren't out of reach. For shots, the dot on the far right is Cristiano Ronaldo with 5.96.

And Suárez? For dribbles he's the attacker exactly in the middle: 34 completed more and 34 completed fewer. He scored more goals than either of the others that season. What a player doesn't do isn't always a weakness.

Two warnings. **The height means nothing.** A dot at the top isn't better than one at the bottom. Readers ask this, so it's worth a line in your text. And **the crowd is a choice**. Isco completed 4.14 dribbles per 90 for Real Madrid. He isn't on the chart, because he mostly played in central midfield, and with him the gap would be smaller. Say who the dots are in the subtitle.

## Change it to your team

Both charts are in the course file [crowd.py](https://github.com/HackrLife/football-data-visualisation-tutorial/blob/main/charts/crowd.py), and `team_season` does steps 1 and 2 of the scatter for any list of matches. Here are the 24 teams of Euro 2024:

```python
from crowd import team_season, crowd_scatter

euro = team_season(get("matches/55/282.json"))
crowd_scatter(euro["share"], euro["xg_difference"],
              "England reached the final without making better chances than their opponents",
              "Every team at Euro 2024. Dashed lines: the average of the 24 teams",
              "Share of the completed passes (%)", "xG difference per match, without penalties",
              names={"Spain": "right", "Germany": "right", "Portugal": "left", "France": "left", "England": "right",
                     "Georgia": "right", "Slovenia": "above", "Switzerland": "left", "Netherlands": "right"},
              highlight="England");
```

![Scatter of the 24 teams at Euro 2024. Portugal had the largest share of the passes, 68.5%, and the best xG difference, plus 1.00. Spain had 59.8% and plus 0.70. England had 56.0% and minus 0.04. Georgia are far below everybody with minus 1.93](../../images/ch20-step-your-scatter.png)

- `names` says whose name to write and where: `"right"`, `"left"`, `"above"` or `"below"`.
- Be more careful with a tournament. Some teams played three matches and England played seven. Three matches against strong teams can put anybody in the bottom corner.
- This time the line across isn't at zero. Every match still cancels out, but teams with seven matches count the same as teams with three.

For your own beeswarm, give it any column from `per_90`, with the names as labels:

```python
players = per_90(player_season(get("matches/55/282.json")))
players = players[players["minutes"] >= 270].set_index("player")
beeswarm(players["passes"], "Your title", "Completed passes per 90, Euro 2024", highlight="Toni Kroos")
```

## If something looks wrong

| What you see | Why | The fix |
|---|---|---|
| Names on top of each other | The dots are close together | Move one to the other side, or leave it out |
| The average line isn't where you expected | You left out some teams, or the average is pulled by one of them | Count the rows. Try `.median()` as well |
| A beeswarm that's one thick block | Too many dots for the width | Smaller dots, or a smaller group |
| Dots that overlap in the beeswarm | The height of the chart changed after the spacing was worked out | Work out `across` and `room` again for the new size |
| Gaps like stripes in the beeswarm | The numbers are whole, such as goals | Use a number per 90, or draw a simple bar for each count |
| A KeyError with a name | The name is written differently in the data | `season[season["player"].str.contains("Messi")]` |

## Practise it

Do these without looking back at the code for as long as you can.

1. Draw the scatter with points going up, in place of xG difference. Where does Villarreal go?
2. Use `.median()` for the two lines in the first chart. Which one moves more, and why?
3. Make a beeswarm of `xg` for the same attackers. Who's out in front this time?
4. Make the swarm again with dots 16 points wide. Change `DOT`, and change the size in `ax.scatter` to match. What happens to the height?

## The notebooks

1. **[Lesson](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/20-comparing-the-crowd/lesson.ipynb).** Every chart, built a piece at a time. It opens a whole La Liga season twice, so give it a few minutes.
2. **[Test](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/20-comparing-the-crowd/test.ipynb).** Eight exercises that mark themselves, from the 2022 World Cup.
3. **[Answers](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/20-comparing-the-crowd/answers.ipynb).** Every exercise explained.

Before this: [chapter 19](../19-ranking-players/chapter.md). Next: [chapter 21](../21-change-over-time/chapter.md).

---

Data: [StatsBomb open data](https://github.com/statsbomb/open-data).

<img src="../../assets/statsbomb-logo.png" alt="Hudl StatsBomb" width="180">
