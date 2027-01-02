# How to show football trends in Python with rolling xG and match momentum

Chapter 21 of 33 in the free [football data course](../../README.md). You can also [read it on barcafutbol.com](https://www.barcafutbol.com/analytics-course-21-change-over-time/).

[![Open the lesson in Colab](https://img.shields.io/badge/Open%20in%20Colab-Lesson-F47230?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/21-change-over-time/lesson.ipynb)
[![Open the test in Colab](https://img.shields.io/badge/Open%20in%20Colab-Test-257DE0?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/21-change-over-time/test.ipynb)
[![Open the answers in Colab](https://img.shields.io/badge/Open%20in%20Colab-Answers-00B894?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/21-change-over-time/answers.ipynb)

Chelsea won the Premier League in May 2015. By the middle of December they had lost nine of their first 16 matches, and José Mourinho was gone.

They took 15 points from those 16 matches, and 35 from the 22 after them. So the new manager fixed it?

Look at the chances and it's harder to say. Under Mourinho, Chelsea were already making slightly better chances than they gave away. Afterwards the gap was a little bigger for a while, and by May it had gone. The results changed a lot more than the chances did.

A table can't show you that, because a table adds everything up. To see something change, you have to put time along the bottom of the chart. And once you do, you have a new problem: football jumps up and down from one week to the next, and most of the jumps mean nothing.

You'll build three charts:

1. [Season lines](#chart-1-season-lines): one number, match by match, for a team and its opponents.
2. A [rolling xG chart](#chart-2-rolling-xg): is a team getting better or worse at making chances?
3. A [momentum chart](#chart-3-match-momentum): inside one match, who was on top and when?

Each chart is built in small steps. Every step has the same four parts: what we're doing and why, the code, what the new lines mean, and what you should see when you run it.

## Before you start

**How to follow along.** You need Google Colab, a free page that runs Python in your browser. [Open an empty notebook](https://colab.research.google.com/#create=true), copy the first grey box from this page into it, and press the play button beside it. The answer appears underneath. Then add a new box for the next piece of code. Go from top to bottom, because later boxes use what the earlier ones made.

If you'd rather not copy anything, press **Open in Colab** above. That notebook is this same page, with the code already in place.

**What you should know already.** [Chapter 11](../11-shots-and-chances/chapter.md) explains expected goals, or xG. [Chapter 12](../12-match-summary/chapter.md) has the xG race, which shows time inside one match.

### Five words you need

| Word | What it means here |
|---|---|
| **Trend** | The direction something is moving in, once you look past the jumps |
| **Rolling average** | The average of the last few matches, worked out again after every match. Also called a running average |
| **Window** | How many matches go into a rolling average. We use 5 and then 10 |
| **Noise** | The ups and downs that come from luck and from who you happened to play |
| **Momentum** | Which team is on top at this moment. There's no official way to measure it, so we'll make our own and say exactly what it counts |

### Which chart answers which question?

| Chart | The question it answers | Leave it out when |
|---|---|---|
| **Season lines** | What happened in each match? | You want the direction. Single matches jump too much |
| **Rolling xG** | Is the team getting better or worse? | There are fewer than about 15 matches. Most of them would be used up by the first point |
| **Momentum** | Who was on top, and when? | You want to know who deserved to win. Use [the xG race](../12-match-summary/chapter.md) for that |

### Get the tools ready

**What and why.** We fetch three small files made for this course, then tell Python which parts of them we want. You do this once, at the top of the notebook.

```python
import urllib.request
import pandas as pd

COURSE = "https://raw.githubusercontent.com/HackrLife/football-data-visualisation-tutorial/main/"
for file in ["charts/course_style.py", "charts/course_data.py", "charts/trends.py"]:
    urllib.request.urlretrieve(COURSE + file, file.split("/")[-1])

from course_style import new_chart, add_credit, INK, GREY, BLUE, BLUE_SOFT, ORANGE, ORANGE_SOFT
from course_data import get, get_raw

print("Ready.")
```

What you should see:

```text
Ready.
```

**What each part does**

- `get` opens a StatsBomb file as a table, and `get_raw` opens it as a plain list, which is faster.
- The colours are the course colours. Blue is always our team and orange is the other one.

## Chart 1: season lines

**The question:** Bayer Leverkusen won the 2023/24 Bundesliga without losing a match. How much of the ball did they have, week after week?

### Step 1. Make a row for every match

**What and why.** We need one row for each match, with both teams' numbers. We write it as a function, because Chelsea will need the same thing later. It counts completed passes for this chart and xG for the next one.

```python
def season_of(team, matches):
    rows = []
    for match in matches.to_dict("records"):
        home, away = match["home_team.home_team_name"], match["away_team.away_team_name"]
        if team not in (home, away):
            continue
        other = away if team == home else home
        passes, xg = {home: 0, away: 0}, {home: 0, away: 0}
        for event in get_raw(f"events/{match['match_id']}.json"):
            kind, side = event["type"]["name"], event["team"]["name"]
            if kind == "Pass" and "outcome" not in event["pass"]:
                passes[side] += 1
            if kind == "Shot" and event["shot"]["type"]["name"] != "Penalty":
                xg[side] += event["shot"]["statsbomb_xg"]
        goals = {home: match["home_score"], away: match["away_score"]}
        rows.append({"date": match["match_date"], "opponent": other, "goals": goals[team], "their_goals": goals[other],
                     "passes": passes[team], "their_passes": passes[other], "xg": xg[team], "their_xg": xg[other]})
    return pd.DataFrame(rows)

leverkusen = season_of("Bayer Leverkusen", get("matches/9/281.json"))
print(len(leverkusen), "matches")
leverkusen.head(4).round(2)
```

What you should see:

```text
34 matches
         date           opponent  goals  their_goals  passes  their_passes    xg  their_xg
0  2024-04-06       Union Berlin      1            0     625           281  1.78      0.55
1  2024-04-27      VfB Stuttgart      2            2     425           453  1.65      1.80
2  2023-12-03  Borussia Dortmund      1            1     608           251  2.14      0.81
3  2023-10-08            FC Köln      3            0     711           355  2.94      1.19
```

**What each line does**

- `continue` skips to the next match when our team didn't play in this one.
- `{home: 0, away: 0}` is a scoreboard that starts at zero for both.
- `"outcome" not in event["pass"]` means the pass was completed. StatsBomb only writes an outcome when it went wrong.
- Penalties are left out of the xG. They're worth nearly 0.8 each, and one of them can bend a whole line.

Look at the dates. They're all over the place. The file isn't in the order the matches were played.

### Step 2. Put them in order

**What and why.** On a chart of time the order **is** the chart. If you forget this step you still get a line, and it looks fine, and it's nonsense.

```python
leverkusen = leverkusen.sort_values("date", ignore_index=True)
leverkusen.index = leverkusen.index + 1

more = leverkusen["passes"] > leverkusen["their_passes"]
print("More completed passes than the opponent in", more.sum(), "of", len(leverkusen))
leverkusen[~more][["date", "opponent", "passes", "their_passes", "goals", "their_goals"]]
```

What you should see:

```text
More completed passes than the opponent in 28 of 34
          date             opponent  passes  their_passes  goals  their_goals
1   2023-08-19           RB Leipzig     396           512      3            2
4   2023-09-15        Bayern Munich     522           545      2            2
14  2023-12-10        VfB Stuttgart     478           528      1            1
21  2024-02-10        Bayern Munich     372           615      3            0
31  2024-04-27        VfB Stuttgart     425           453      2            2
32  2024-05-05  Eintracht Frankfurt     373           476      5            1
```

**What each line does**

- `.sort_values("date", ignore_index=True)` puts the oldest match first and numbers the rows again.
- `leverkusen.index + 1` makes them start at 1 and not at 0, so row 1 is the first match.
- `~more` means "not more". These are the matches where the other team had more.

28 of 34. And in the six where they had fewer, they won three and drew three.

Sort by the date, not by the match week. Matches get postponed. Chelsea's match of week 30 was played in May, as their second-last of the season.

### Step 3. Draw two plain lines

**What and why.** One line for Leverkusen and one for whoever they played. Time always goes from left to right.

```python
fig, ax = new_chart("Two lines, match by match", "Completed passes, Bayer Leverkusen and their opponents, Bundesliga 2023/24", width=10.4, height=5.6)
ax.set_position([0.075, 0.18, 0.89, 0.61])
ax.plot(leverkusen.index, leverkusen["passes"], color=BLUE)
ax.plot(leverkusen.index, leverkusen["their_passes"], color=ORANGE)
add_credit(fig)
```

![Two jagged lines over 34 matches. The blue one is mostly between 500 and 800 passes, the orange one mostly between 200 and 500. They cross a few times](../../images/ch21-step-plain.png)

**What the new lines do**

- `ax.plot(across, up)` joins the points with a line, in the order of the table.

You can see who had more. You can't see who is who, or which matches were the odd ones out.

### Step 4. Help the reader

**What and why.** We write the names at the ends of the lines, so nobody has to look for a legend. A ring marks the six matches where the opponent had more. And the axis starts at zero.

```python
fig, ax = new_chart("Leverkusen had more of the ball in 28 of their 34 matches",
                    "Completed passes in each match, Bundesliga 2023/24. Ring: the opponent completed more", width=10.4, height=6.2)
ax.set_position([0.075, 0.17, 0.79, 0.64])

for column, name, colour in [("passes", "Leverkusen", BLUE), ("their_passes", "Opponents", ORANGE)]:
    ax.plot(leverkusen.index, leverkusen[column], color=colour, linewidth=2, marker="o", markersize=4)
    ax.text(34.8, leverkusen[column].iloc[-1], name, color=colour, weight="semibold", va="center")

fewer = leverkusen[~more]
ax.scatter(fewer.index, fewer["passes"], s=150, facecolor="none", edgecolor=INK, linewidth=1.4, zorder=4)

highest = leverkusen["passes"].idxmax()
ax.annotate("909 passes, and a 0-0\nwith Mönchengladbach", (highest, 909), xytext=(highest + 1, 940), va="center", fontsize=9.5)

ax.set_xlim(0.3, 34.5)
ax.set_ylim(0, 1000)
ax.set_xlabel("Match of the season")
ax.set_ylabel("Completed passes")
ax.spines[["top", "right"]].set_visible(False)
add_credit(fig)
```

![Leverkusen's completed passes in blue and their opponents' in orange over 34 matches. Six rings mark matches where the opponent had more: matches 1, 4, 14, 21, 31 and 32. The highest point is 909 passes in match 19](../../images/ch21-step-lines.png)

**What the new lines do**

- `.iloc[-1]` is the last number in the column, which is where the line ends.
- `facecolor="none"` makes a circle with nothing inside, so the point underneath still shows.
- `.idxmax()` finds the match with the highest number.

The match with the most passes of the whole season is one they didn't win. They had 28 shots in it, too. A lot of passes can mean you're in charge. It can also mean the other team is happy to sit and wait.

### Step 5. Look past the jumps

**What and why.** From 909 to 372 in two matches: did they change their style? No, they played Bayern Munich. To see the direction we take the average of the last five matches, and do that again after every match.

```python
average = leverkusen[["passes", "their_passes"]].rolling(5).mean()
print(average.loc[[4, 5, 28, 33]].round(0))

fig, ax = new_chart("Leverkusen had less of the ball in the last weeks of the season",
                    "Completed passes, Bundesliga 2023/24. Line: average of the last five matches. Dot: one match", width=10.4, height=6.2)
ax.set_position([0.075, 0.17, 0.79, 0.64])

for column, name, colour, soft in [("passes", "Leverkusen", BLUE, BLUE_SOFT), ("their_passes", "Opponents", ORANGE, ORANGE_SOFT)]:
    ax.scatter(leverkusen.index, leverkusen[column], s=26, color=soft)
    ax.plot(average.index, average[column], color=colour, linewidth=2.6)
    ax.text(34.8, average[column].iloc[-1], name, color=colour, weight="semibold", va="center")

ax.axvline(29, color=INK, linewidth=1, linestyle=(0, (4, 3)))
ax.text(28.7, 985, "Match 29: champions", ha="right", va="top")
ax.set_xlim(0.3, 34.5)
ax.set_ylim(0, 1000)
ax.set_xlabel("Match of the season")
ax.set_ylabel("Completed passes")
ax.spines[["top", "right"]].set_visible(False)
add_credit(fig)
```

What you should see:

```text
    passes  their_passes
4      NaN           NaN
5    620.0         393.0
28   732.0         255.0
33   490.0         409.0
```

![Two smooth lines over pale dots. Leverkusen's average is between 600 and 730 until match 28, and then falls to 490 at match 33. The opponents' average rises from about 255 to 420 at match 32](../../images/ch21-step-average.png)

**What the new lines do**

- `.rolling(5).mean()` slides a window of five matches down the table and takes the average each time.
- The first four answers are `NaN`, which means "no number". After four matches there aren't five to average. That's why the lines start at match 5.
- The dots keep the single matches on the chart. A smooth line with nothing behind it hides how much was smoothed away.

### How to read it

The blue line stays between 600 and 735 for most of the season. Then it drops, to 490 after match 33, and the orange line comes up to meet it.

Leverkusen [became champions in match 29](https://bundesliga.com/en/bundesliga/news/bayer-leverkusen-werder-bremen-xabi-alonso-champions-title-free-highlights-26914), on 14 April. So they took it easy after that? It fits, and it's tempting to write it. But look at who came next: Dortmund away, Stuttgart at home and Frankfurt away. Stuttgart had already had more of the ball in the first meeting. The chart shows you **when** something changed. It doesn't show you why, and with two possible reasons you should give both.

## Chart 2: rolling xG

**The question:** Did Chelsea get better after Mourinho left?

### Step 1. Get Chelsea's season

**What and why.** The function from chart 1 does the work. This time we want xG, the quality of the chances.

```python
chelsea = season_of("Chelsea", get("matches/2/27.json")).sort_values("date", ignore_index=True)
chelsea.index = chelsea.index + 1
chelsea.loc[14:19, ["date", "opponent", "goals", "their_goals", "xg", "their_xg"]].round(2)
```

What you should see:

```text
          date           opponent  goals  their_goals    xg  their_xg
14  2015-11-29  Tottenham Hotspur      0            0  0.27      0.51
15  2015-12-05    AFC Bournemouth      0            1  1.34      1.71
16  2015-12-14     Leicester City      1            2  2.06      0.64
17  2015-12-19         Sunderland      3            1  2.37      1.62
18  2015-12-26            Watford      2            2  1.43      0.83
19  2015-12-28  Manchester United      0            0  0.88      1.29
```

**What each line does**

- `.loc[14:19]` shows the matches from number 14 to number 19.

Mourinho's last match was number 16, the defeat at Leicester on 14 December. He [left on the 17th](https://www.npr.org/sections/thetwo-way/2015/12/17/460137311/chelsea-coach-jose-mourinho-fired-after-teams-losing-start), and two days later they beat Sunderland.

### Step 2. See why single matches don't help

**What and why.** Before we smooth anything, look at what we're smoothing.

```python
fig, ax = new_chart("One match at a time, it's only noise", "xG in each match, Chelsea and their opponents, Premier League 2015/16", width=10.4, height=5.4)
ax.set_position([0.075, 0.18, 0.89, 0.6])
ax.plot(chelsea.index, chelsea["xg"], color=BLUE)
ax.plot(chelsea.index, chelsea["their_xg"], color=ORANGE)
ax.set_xlabel("Match of the season")
add_credit(fig)
```

![Two very jagged lines of xG per match for Chelsea, crossing each other more than ten times. No direction can be seen](../../images/ch21-step-noise.png)

Nothing new in the code. And there's no story you could tell from this, or rather there are ten, and you could pick the one you like.

### Step 3. Choose a window and check it

**What and why.** We average over ten matches. With five, one big win still moves the line a lot. With twenty, you've used up half the season before the first point. Ten is a compromise, and it's only fair if you choose it before you look at the picture.

```python
rolling = chelsea[["xg", "their_xg"]].rolling(10).mean()
rolling["difference"] = rolling["xg"] - rolling["their_xg"]

print("By hand, matches 7 to 16:", round(chelsea.loc[7:16, "xg"].mean(), 2))
rolling.loc[[10, 16, 26, 38]].round(2)
```

What you should see:

```text
By hand, matches 7 to 16: 1.04
      xg  their_xg  difference
10  1.20      1.25       -0.06
16  1.04      0.87        0.17
26  1.64      1.04        0.60
38  1.21      1.49       -0.29
```

**What each line does**

- `rolling(10)` needs ten matches, so the first number is at match 10.
- The `print` works out one of them by hand. The point at match 16 is the average of matches 7 to 16. It gives 1.04 both ways, so we know what the window does.

### Step 4. Draw it, and fill the gap

**What and why.** What matters is the gap between the lines. When Chelsea made more than they gave away we fill it with blue, and when they gave away more we fill it with orange. Then the reader sees the answer before reading a number.

```python
made, given = rolling["xg"], rolling["their_xg"]

fig, ax = new_chart("Chelsea were already making the better chances when Mourinho left",
                    "Average xG of the last ten matches, without penalties. Premier League 2015/16", width=10.4, height=6.4)
ax.set_position([0.075, 0.17, 0.78, 0.64])

ax.fill_between(rolling.index, made, given, where=made >= given, interpolate=True, color=BLUE_SOFT, alpha=0.55, linewidth=0)
ax.fill_between(rolling.index, made, given, where=made <= given, interpolate=True, color=ORANGE_SOFT, alpha=0.7, linewidth=0)
ax.plot(rolling.index, made, color=BLUE, linewidth=2.6)
ax.plot(rolling.index, given, color=ORANGE, linewidth=2.6)
ax.text(38.4, made.iloc[-1], "Chances made", color=BLUE, weight="semibold", va="center")
ax.text(38.4, given.iloc[-1], "Chances\ngiven away", color=ORANGE, weight="semibold", va="center")

ax.axvline(16.5, color=INK, linewidth=1, linestyle=(0, (4, 3)))
ax.text(16.8, 1.96, "Mourinho leaves", va="top")
ax.axvline(26, ymax=0.84, color=GREY, linewidth=1, linestyle=(0, (1, 2)))
ax.text(26.3, 1.76, "The first point with none\nof Mourinho's matches in it", va="top", fontsize=9.5, color=GREY)

ax.set_xlim(9.5, 38.2)
ax.set_ylim(0, 2)
ax.set_xlabel("Match of the season")
ax.set_ylabel("xG per match")
ax.spines[["top", "right"]].set_visible(False)
add_credit(fig)
```

![Rolling ten-match xG for Chelsea. At match 10 the lines are level at about 1.2. The blue area is widest at match 26, 1.64 against 1.04. From match 36 the orange line is on top, and it ends at 1.49 against 1.21. A dashed line after match 16 marks Mourinho's exit](../../images/ch21-step-rolling.png)

**What the new lines do**

- `ax.fill_between(across, one, other)` paints the area between two lines. `where` says in which places.
- `interpolate=True` makes the colour change exactly where the lines cross, and not at the nearest match.
- `ymax=0.84` stops the dotted line before it runs into the words.

### Step 5. Put the two halves side by side

**What and why.** A line can fool you, so we check it with plain averages: the 16 matches before and the 22 after.

```python
chelsea["points"] = [3 if us > them else 1 if us == them else 0 for us, them in zip(chelsea["goals"], chelsea["their_goals"])]
chelsea["when"] = ["with Mourinho" if match <= 16 else "after him" for match in chelsea.index]

chelsea.groupby("when", sort=False).agg(
    matches=("points", "size"), points=("points", "mean"), goals=("goals", "mean"), their_goals=("their_goals", "mean"),
    xg=("xg", "mean"), their_xg=("their_xg", "mean")).round(2)
```

What you should see:

```text
               matches  points  goals  their_goals    xg  their_xg
when                                                              
with Mourinho       16    0.94   1.12         1.62  1.18      1.08
after him           22    1.59   1.86         1.23  1.40      1.25
```

**What each line does**

- The first line walks through the two goal columns together and gives 3, 1 or 0 points.
- `.agg` works out the averages for each group, and `sort=False` keeps them in the order of the season.

### How to read it

First the blue area. It's there before the dashed line, so Chelsea were making slightly better chances than their opponents while they were losing. It gets wider until match 26. Then it shrinks, and by the end it has turned orange.

Now the table. The points went from 0.94 a match to 1.59. The xG difference went from +0.10 to +0.15. So the results got much better, and the chances hardly moved compared with the other side's. With Mourinho they scored 18 and let in 26, from chances worth about 19 and 17 without penalties. A lot of that was bad finishing, good finishing by the others, and luck. That sort of thing rarely lasts, whoever is in charge.

Two things to remember about every rolling chart. **It's always late.** The point at match 20 has six of Mourinho's matches in it. Only from match 26 are they all gone. If you see a rise straight after a new manager arrives, some of it may belong to the old one. And **a point isn't a match**. The line goes down when a good match drops out of the window, even if the team played the same as last week.

For more examples, read [StatsBomb's article on trend charts](https://blogarchive.statsbomb.com/articles/soccer/trend-ing-topics-how-basic-data-vis-can-show-incredibly-important-football-info/). It's a good next step after this.

## Chart 3: match momentum

**The question:** In the Euro 2024 final, Spain beat England 2-1. Who was on top, and when?

You've seen momentum charts in apps and on television. Each company has its own formula, and most of them don't say what it is. So we'll make our own, and write down exactly what it counts.

**Our rule:** a team gets one point for every completed pass, every carry and every shot that ends in the last third of the pitch. We add them up in blocks of five minutes.

It's simple on purpose. Anyone can check it, and you can explain it in one line under the chart.

### Step 1. Count in blocks of five minutes

**What and why.** We go through the match, find the events that fit the rule, and write down which block each one belongs to.

```python
events = get_raw("events/3943043.json")

def block_of(event):
    return min(event["minute"] // 5, 8 if event["period"] == 1 else 17)

counted = []
for event in events:
    kind = event["type"]["name"]
    if kind in ["Pass", "Carry", "Shot"]:
        part = event[kind.lower()]
        completed = kind != "Pass" or "outcome" not in part
        if completed and part["end_location"][0] >= 80:
            counted.append((block_of(event), event["team"]["name"]))

counted = pd.DataFrame(counted, columns=["block", "team"])
blocks = counted.groupby(["block", "team"]).size().unstack(fill_value=0).reindex(range(18), fill_value=0)
print(blocks.sum())
blocks.loc[9:17].T
```

What you should see:

```text
team
England    135
Spain      293
dtype: int64
block    9   10  11  12  13  14  15  16  17
team                                       
England   1  20  16  29   1  17   0   0   9
Spain    13   6  17   0  19   3  25  51   5
```

**What each line does**

- `event["minute"] // 5` divides by five and throws away the rest. Minutes 0 to 4 are block 0, minutes 5 to 9 are block 1.
- `min(..., 8)` puts the time added on to the first half into block 8, the last one before the break. Without it, minute 46 of the first half would land in the same block as the start of the second half.
- `part["end_location"][0] >= 80` is the last third. The pitch is 120 long, and every team attacks towards 120 in this data.
- `.reindex(range(18))` makes sure all 18 blocks are there, even one where nothing happened.

Spain 293, England 135. But that's a total, and we want to know when.

### Step 2. Draw both teams

**What and why.** Spain go up and England go down, from the same line in the middle.

```python
fig, ax = new_chart("Both teams in every block", "Passes, carries and shots that end in the last third. Euro 2024 final", width=10.4, height=5.6)
ax.set_position([0.075, 0.18, 0.89, 0.61])
ax.bar(blocks.index + 0.5, blocks["Spain"], width=0.84, color=BLUE)
ax.bar(blocks.index + 0.5, -blocks["England"], width=0.84, color=ORANGE)
ax.axhline(0, color=INK, linewidth=1)
add_credit(fig)
```

![Bars for 18 blocks of five minutes. Spain's blue bars go up and England's orange bars go down. Spain have a bar in nearly every block. England's are mostly small in the first half and largest between 50 and 65 minutes](../../images/ch21-step-mirror.png)

**What the new lines do**

- `-blocks["England"]` turns the numbers negative, so the bars hang down.
- `blocks.index + 0.5` puts each bar in the middle of its five minutes.

It's all there, and it's hard work. You have to compare an upward bar with a downward one, 18 times.

### Step 3. Draw the difference, and add the goals

**What and why.** One bar for each block: Spain's number minus England's. Up means Spain were on top, down means England were. The goals go on as rings, because that's the first thing anyone looks for.

```python
lead = blocks["Spain"] - blocks["England"]

fig, ax = new_chart("England had their spells after the break. Spain had the last big one",
                    "Euro 2024 final, Spain 2-1 England. Passes, carries and shots that end in the last third: Spain's minus England's",
                    width=10.4, height=6)
ax.set_position([0.075, 0.17, 0.89, 0.62])
ax.bar(lead.index + 0.5, lead, width=0.84, color=[BLUE if number >= 0 else ORANGE for number in lead], zorder=2)
ax.axhline(0, color=INK, linewidth=1, zorder=3)
ax.axvline(9, color=GREY, linewidth=1, linestyle=(0, (4, 3)), zorder=1)

scorers = {"Nicholas Williams Arthuer": "Williams", "Cole Palmer": "Palmer", "Mikel Oyarzabal Ugarte": "Oyarzabal"}
for event in events:
    if event["type"]["name"] == "Shot" and event["shot"]["outcome"]["name"] == "Goal":
        block, name = block_of(event), scorers[event["player"]["name"]]
        up = 1 if event["team"]["name"] == "Spain" else -1
        height = up * (max(0, up * lead[block]) + 5)
        ax.scatter(block + 0.5, height, s=95, color="white", edgecolor=BLUE if up == 1 else ORANGE, linewidth=2.4, zorder=4)
        ax.text(block + 0.12, height + up * 4, f"{name} {event['minute'] + 1}'", va="bottom" if up == 1 else "top", fontsize=9.5)

ax.text(0.15, 62, "Spain on top", color=BLUE, weight="semibold", va="top")
ax.text(0.15, -45, "England on top", color=ORANGE, weight="semibold", va="bottom")
ax.text(9.15, 62, "Half-time", color=GREY, va="top", fontsize=9.5)
ax.set_xlim(0, 18.8)
ax.set_ylim(-46, 63)
ax.set_xticks(range(0, 19, 3), range(0, 91, 15))
ax.set_yticks([])
ax.set_xlabel("Minute, in blocks of five. Time added on is in the last block of each half. Ring: a goal")
ax.spines[["top", "right", "left"]].set_visible(False)
add_credit(fig)
```

![Momentum bars for the Euro 2024 final. Spain are on top in every block of the first half. England are on top at 50 to 55, 60 to 65, 70 to 75 and just in the last block. Spain's highest bar is at 80 to 85. Rings show goals by Williams, Palmer and Oyarzabal](../../images/ch21-step-momentum.png)

**What the new lines do**

- `[BLUE if number >= 0 else ORANGE for number in lead]` makes a list with one colour for each bar.
- `up` is 1 for Spain and -1 for England, so the same lines of code put a ring above a blue bar or below an orange one.
- `event["minute"] + 1` is how a goal is written in the newspaper. The clock showed 46 minutes and something, and that's the 47th minute.

### How to read it

The first half is all blue. Spain were on top in every block, and it was 0-0. Two minutes after the break Williams scored.

Then England came. They were on top from 50 to 55, and from 60 to 65 they had 29 to Spain's 0. Palmer's equaliser came in another orange spell. But from 75 to 85 Spain had 76 and England had none, and Oyarzabal scored just after that.

It's tempting to say that the goals came from the pressure. Be careful. This is one match with three goals, and England's biggest spell gave them nothing. If you want to know whether pressure leads to goals, you'd have to count over hundreds of matches.

And a point for a harmless pass near the corner flag is worth as much here as a shot from six yards. That's the price of a simple rule. **Momentum tells you where the match was played. It doesn't tell you who had the better chances.**

## Change it to your team

All three charts are in the course file [trends.py](https://github.com/HackrLife/football-data-visualisation-tutorial/blob/main/charts/trends.py). Here is another team from the same league. Tottenham finished third that season:

```python
from trends import team_matches, season_lines, rolling_xg, momentum

tottenham = team_matches(get("matches/2/27.json"), "Tottenham Hotspur")
rolling_xg(tottenham, "In every spell of ten matches, Tottenham made the better chances",
           "Tottenham, Premier League 2015/16. Average xG of the last ten matches, without penalties");
```

![Rolling ten-match xG for Tottenham. The blue area is there from start to finish. It is narrowest around match 21, 1.17 against 0.99, and widest at match 36, 1.96 against 0.85](../../images/ch21-step-your-team.png)

The blue area never closes, and it's at its widest in May. Even so, they took two points from their last four matches and fell from second to third. That's the kind of thing a rolling chart is good at putting in its place.

- `team_matches` sorts by date for you.
- `mark={16: "New manager"}` adds a dashed line after match 16.
- `matches=5` changes the window.

And the other two:

```python
season_lines(tottenham, "passes", "their_passes", "Your title", "Your subtitle",
             names=("Tottenham", "Opponents"), average=5, y_label="Completed passes")
momentum(3869685, "Your title", "World Cup final 2022, Argentina and France")
```

`momentum` works for any match in the data, and it knows about extra time. Only use this kind of chart for leagues where you have every match. StatsBomb's free La Liga seasons mostly have Barcelona's matches only, which is fine for Barcelona and no good for anybody else. [Chapter 3](../03-getting-data/chapter.md) shows how to check what's there.

## If something looks wrong

| What you see | Why | The fix |
|---|---|---|
| A line that zigzags from side to side | The matches aren't sorted | `sort_values("date")` before you plot |
| The line starts late | The window needs that many matches first | That's right. Say so in the subtitle |
| No line at all, only an empty chart | The window is longer than the season | A smaller number in `rolling(...)` |
| The rolling line changes before the new manager arrived | You marked the wrong match, or averaged forwards | Count the matches, and check one point by hand |
| A very tall bar just after half-time | First-half added time is counted in the second half | Use the period as well as the minute |
| A goal is missing from the momentum chart | It was an own goal | They have their own event type, "Own Goal For" |

## Practise it

Do these without looking back at the code for as long as you can.

1. Draw Chelsea's rolling chart with a window of 5 and then of 15. Would you tell the same story each time?
2. Draw the rolling chart with goals in place of xG. Is the change after match 16 bigger or smaller?
3. Make the momentum chart with blocks of ten minutes. What do you lose?
4. Change the rule: count only what ends in the penalty area. Does England's spell after the hour still look as big?

## The notebooks

1. **[Lesson](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/21-change-over-time/lesson.ipynb).** Every chart, built a piece at a time.
2. **[Test](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/21-change-over-time/test.ipynb).** Eight exercises that mark themselves, from Leicester's title season and the 2022 World Cup final.
3. **[Answers](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/21-change-over-time/answers.ipynb).** Every exercise explained.

Before this: [chapter 20](../20-comparing-the-crowd/chapter.md).

---

Data: [StatsBomb open data](https://github.com/statsbomb/open-data).

<img src="../../assets/statsbomb-logo.png" alt="Hudl StatsBomb" width="180">
