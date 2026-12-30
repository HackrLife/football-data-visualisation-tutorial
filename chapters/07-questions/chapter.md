# How to ask a football question that data can answer

Chapter 7 of 33 in the free [football data course](../../README.md). You can also [read it on barcafutbol.com](https://www.barcafutbol.com/analytics-course-7-questions/).

[![Open the lesson in Colab](https://img.shields.io/badge/Open%20in%20Colab-Lesson-F47230?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/07-questions/lesson.ipynb)
[![Open the test in Colab](https://img.shields.io/badge/Open%20in%20Colab-Test-257DE0?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/07-questions/test.ipynb)
[![Open the answers in Colab](https://img.shields.io/badge/Open%20in%20Colab-Answers-00B894?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/07-questions/answers.ipynb)

Spain tried 1,068 passes against Morocco at the 2022 World Cup. Morocco tried 365. After two hours it was 0-0, and Morocco won on penalties.

So did Spain play well? You could argue about that all evening. Now try this one: did Spain have more shots on target than Morocco? No. They had one, and Morocco had two.

Only the second question can be settled by a table. This page is about getting from the first kind to the second kind without losing what made you curious. We'll do it three times:

1. [A vote for player of the season](#part-1-who-was-the-best-player), with a tiny made-up table
2. [Spain against Morocco](#part-2-did-spain-dominate-morocco), asked five different ways
3. [All 64 matches of a World Cup](#part-3-do-teams-with-more-of-the-ball-win), to test an old football argument

## Before you start

**How to follow along.** You need Google Colab, a free page that runs Python in your browser. [Open an empty notebook](https://colab.research.google.com/#create=true), copy the first grey box from this page into it, and press the play button beside it. Then add a new box for the next piece of code. Go from top to bottom, because later boxes use what the earlier ones made.

If you'd rather not copy anything, press **Open in Colab** above. That notebook is this same page, with the code already in place.

**What you should know already.** How to filter a table with square brackets ([chapter 5](../05-cleaning/chapter.md)), and what "per 90 minutes" means ([chapter 6](../06-setting-up/chapter.md)).

## Get the tools ready

**What and why.** We fetch two small files from the course. One opens match data and the other draws our charts in the same style each time.

```python
import urllib.request
import pandas as pd

COURSE = "https://raw.githubusercontent.com/HackrLife/football-data-visualisation-tutorial/main/"
for file in ["charts/course_style.py", "charts/course_data.py"]:
    urllib.request.urlretrieve(COURSE + file, file.split("/")[-1])
from course_style import (new_chart, add_credit, INK, GREY, LINE, BLUE, BLUE_SOFT,
                          ORANGE, ORANGE_SOFT, GREY_SOFT)
from course_data import get

print("Ready.")
```

What you should see:

```text
Ready.
```

**What each line does**

- `pandas` works with tables. We call it `pd`.
- The `for` loop saves the two course files next to your notebook.
- `new_chart` starts a chart and `add_credit` finishes it. The words in capitals are colours. [Chapter 10](../10-design-basics/chapter.md) opens that file and shows you what's inside.
- `get` opens a StatsBomb file as a table.

## Part 1: who was the best player?

Riverside Rovers are holding a vote for player of the season. They don't exist, and neither do their numbers.

### Step 1. Look at the table

```python
rovers = pd.DataFrame({
    "player":    ["Amara", "Bola", "Chidi", "Dita", "Farah"],
    "minutes":   [900, 860, 930, 540, 95],
    "goals":     [6, 3, 1, 5, 2],
    "passes":    [410, 520, 480, 120, 30],
    "completed": [369, 442, 456, 84, 22],
    "tackles":   [12, 31, 22, 9, 1],
}).set_index("player")
rovers
```

What you should see:

```text
        minutes  goals  passes  completed  tackles
player                                            
Amara       900      6     410        369       12
Bola        860      3     520        442       31
Chidi       930      1     480        456       22
Dita        540      5     120         84        9
Farah        95      2      30         22        1
```

- `pd.DataFrame({...})` builds a table by hand. Each line is a column: its name, then its values.
- `.set_index("player")` moves the names to the front, so each row is labelled with a player.

Who gets your vote? Try to sort this table by "best". You can't, because there's no such column.

### Step 2. Swap "best" for something you can count

**What and why.** Every number here could be somebody's idea of best. Let's ask three of them.

```python
print("Most goals:           ", rovers["goals"].idxmax())
print("Most completed passes:", rovers["completed"].idxmax())
print("Most tackles:         ", rovers["tackles"].idxmax())
```

What you should see:

```text
Most goals:            Amara
Most completed passes: Chidi
Most tackles:          Bola
```

- `.idxmax()` gives you the name of the row with the biggest value. `.max()` would give you the value itself.

Three questions, three players.

### Step 3. Ask how often, and not only how many

**What and why.** Dita played 540 minutes and Amara played 900, so it isn't a fair race. In chapter 6 we fixed that by counting per 90 minutes.

```python
rovers["goals_per_90"] = rovers["goals"] / rovers["minutes"] * 90
regulars = rovers[rovers["minutes"] >= 450]

print("Most goals per 90, everyone:           ", rovers["goals_per_90"].idxmax())
print("Most goals per 90, 450 minutes or more:", regulars["goals_per_90"].idxmax())
rovers[["minutes", "goals", "goals_per_90"]].round(2)
```

What you should see:

```text
Most goals per 90, everyone:            Farah
Most goals per 90, 450 minutes or more: Dita
        minutes  goals  goals_per_90
player                              
Amara       900      6          0.60
Bola        860      3          0.31
Chidi       930      1          0.10
Dita        540      5          0.83
Farah        95      2          1.89
```

- The first line makes a new column: goals, divided by minutes, times 90.
- `regulars` is a smaller table with only the players who reached 450 minutes. That's five full matches.
- `.round(2)` keeps two decimals, for reading. The real numbers don't change.

Farah comes out on top until we ask for 450 minutes, and then it's Dita.

![One vague question turned into four: most goals is Amara, most goals per 90 is Dita, most completed passes is Chidi, most tackles is Bola](../../images/ch07-one-question-four-answers.png)

Four people could each bring a number to the vote and each be right. They aren't disagreeing about the numbers. They have answered different questions, because "best" let them.

Listen for words like that: best, good, dominant, in form, clinical, deserved. Each one hides a decision about what to count.

### Step 4. Fill in the question card

**What and why.** I fill in four blanks before I write any code for a chart. Here they are with an example from real football:

| Blank | Vague | Better |
|---|---|---|
| **Who or what?** | strikers | forwards with 900 minutes or more |
| **What do I count?** | good finishing | goals for every 100 shots, penalties left out |
| **Which matches?** | lately | the 2015/16 Premier League season |
| **Compared with what?** | (nothing) | the average of the same group |

The last blank is the one people forget. "He scored from 14% of his shots" means very little until you know what the others did.

Now the card for our vote. I keep it in the notebook, next to the work.

```python
card = {
    "Who or what": "Rovers players with 450 minutes or more",
    "What I count": "goals for every 90 minutes",
    "Which matches": "this season's league matches so far",
    "Compared with": "each other",
}
for blank, answer in card.items():
    print(f"{blank}: {answer}")
```

What you should see:

```text
Who or what: Rovers players with 450 minutes or more
What I count: goals for every 90 minutes
Which matches: this season's league matches so far
Compared with: each other
```

- Curly brackets with `name: value` pairs make a **dictionary**. You look something up by its name.
- `.items()` hands the loop one pair at a time, the blank and its answer.
- The `f` in front of the quotes lets you put a value inside the words, in curly brackets.

Read down the card and you get a question with only one answer: **"Of the Rovers players with 450 minutes or more, who has scored most often for every 90 minutes this season?"**

It's longer than "who was best?". It's also one that two people can check and agree on. And you'll need those four answers anyway, because they become the title, the subtitle and the small print of your chart.

### Now you try

1. Fill in a card for "Who was Rovers' best passer?" Decide what you'll count before you look at the table again.
2. Work out the answer. Then change one blank on your card and see if the name changes.

## Part 2: did Spain dominate Morocco?

They met in the last 16 of the 2022 World Cup. "Did Spain dominate?" has the same trouble as "who was best?", so we'll break it into things that can be counted.

### Step 1. Get the match

**What and why.** We open the events file, which has one row for everything that happened on the ball. The shootout goes, because those kicks aren't part of the match we're judging.

```python
events = get("events/3869220.json")
events = events[events["period"] < 5].copy()
events["x"] = events["location"].str[0]
print(len(events), "events")
```

What you should see:

```text
4732 events
```

- `3869220` is StatsBomb's number for this match. [Chapter 3](../03-getting-data/chapter.md) shows where to find them.
- Period 5 is the shootout, so `< 5` keeps everything before it. `.copy()` makes a fresh table that's safe to change.
- `location` holds a pair of numbers. `.str[0]` takes the first one, which is how far up the pitch the ball was. The pitch is 120 long and every team attacks towards 120.

### Step 2. Write five ways to ask it

**What and why.** We start with four that are simple counts. Each one is a **condition**: a list of True and False, one for each event. Later we count the Trues for each team.

```python
is_pass = events["type.name"] == "Pass"
is_shot = events["type.name"] == "Shot"
on_target = events["shot.outcome.name"].isin(["Goal", "Saved", "Saved to Post"])

versions = {
    "Passes": is_pass,
    "Passes from the attacking third": is_pass & (events["x"] >= 80),
    "Shots": is_shot,
    "Shots on target": is_shot & on_target,
}
print(is_shot.sum(), "shots by both teams")
```

What you should see:

```text
18 shots by both teams
```

- `==` asks "is it the same?". The answer is True or False for every row.
- `.isin([...])` is True when the value is anywhere in that list. Those three outcomes are the ones that count as on target.
- `&` means both have to be true.
- The attacking third starts at 80, because a third of 120 is 40.
- `.sum()` on True and False counts the Trues.

### Step 3. Count each one for both teams

```python
rows = []
for name, condition in versions.items():
    count = events[condition].groupby("team.name").size()
    rows.append([name, count["Spain"], count["Morocco"]])

answers = pd.DataFrame(rows, columns=["measure", "Spain", "Morocco"])
answers
```

What you should see:

```text
                           measure  Spain  Morocco
0                           Passes   1068      365
1  Passes from the attacking third    258       46
2                            Shots     12        6
3                  Shots on target      1        2
```

- `rows = []` is an empty list. We add to it as we go.
- `events[condition]` keeps the rows where the condition is True.
- `.groupby("team.name").size()` makes a pile for each team and counts the rows in it.
- `rows.append([...])` adds one line to our list.
- The last step turns the list into a table.

Look at the last two rows. Spain had twice as many shots, and fewer on target.

### Step 4. Add how good the chances were

**What and why.** A tap-in and a hopeful shot from 35 yards both count as one shot. That's a bit silly. **Expected goals**, or xG, gives each shot a number from 0 to 1 for how likely a shot like that is to go in. An xG of 0.10 means about one in ten. StatsBomb work it out from things like the distance, the angle and who is in the way ([their explanation](https://www.hudl.com/blog/expected-goals-xg-explained)), and they put it on every shot.

Add up a team's xG and you get a rough idea of how good its chances were. [Chapter 11](../11-shots-and-chances/chapter.md) goes into it properly.

```python
xg = events[is_shot].groupby("team.name")["shot.statsbomb_xg"].sum()
answers.loc[len(answers)] = ["Expected goals (xG)", round(xg["Spain"], 2), round(xg["Morocco"], 2)]

answers["spain_share"] = answers["Spain"] / (answers["Spain"] + answers["Morocco"]) * 100
answers.round(2)
```

What you should see:

```text
                           measure    Spain  Morocco  spain_share
0                           Passes  1068.00   365.00        74.53
1  Passes from the attacking third   258.00    46.00        84.87
2                            Shots    12.00     6.00        66.67
3                  Shots on target     1.00     2.00        33.33
4              Expected goals (xG)     0.49     0.57        46.23
```

- The first line adds up the xG of each team's shots.
- `answers.loc[len(answers)] = [...]` puts one more row at the bottom of the table.
- `spain_share` is Spain's part of the total, out of 100. Now passes and xG are on the same scale, so we can draw them side by side.

### Step 5. Draw all five at once

**What and why.** Each bar is 100% of something, split between the two teams. If the split is past the middle, Spain had more.

```python
fig, ax = new_chart("Spain had three-quarters of the passes and one shot on target",
                    "Morocco 0-0 Spain, 2022 World Cup last 16, 120 minutes and added time. Shootout left out",
                    width=10, height=5.4)
ax.set_position([0.27, 0.2, 0.69, 0.55])

ax.barh(answers["measure"], answers["spain_share"], height=0.62, color=BLUE_SOFT, edgecolor=BLUE)
ax.barh(answers["measure"], 100 - answers["spain_share"], left=answers["spain_share"],
        height=0.62, color=ORANGE_SOFT, edgecolor=ORANGE)

for row, line in answers.iterrows():
    decimals = 2 if "xG" in line["measure"] else 0
    ax.text(1.5, row, f"{line['Spain']:.{decimals}f}", va="center")
    ax.text(98.5, row, f"{line['Morocco']:.{decimals}f}", va="center", ha="right")

ax.axvline(50, color=INK, linewidth=1, linestyle=":")
ax.text(0, -0.55, "Spain", weight="semibold", va="bottom")
ax.text(100, -0.55, "Morocco", weight="semibold", va="bottom", ha="right")
ax.text(50, -0.55, "Even", color=GREY, va="bottom", ha="center")
ax.set_xlim(0, 100)
ax.set_ylim(4.5, -0.6)
ax.set_xticks([])
ax.tick_params(length=0)
for side in ["left", "bottom"]:
    ax.spines[side].set_visible(False)
add_credit(fig)
```

![Five bars, each split between Spain and Morocco. Spain have most of the passes and shots. Morocco have more shots on target and slightly more expected goals](../../images/ch07-step-bars.png)

**What each part does**

- `new_chart(title, subtitle, ...)` gives us the paper with the words on it. `ax` is the area we draw in.
- `ax.set_position([left, bottom, width, height])` leaves room on the left for the names. The numbers are shares of the paper, from 0 to 1.
- `ax.barh` draws bars that lie down. The first one is Spain's share.
- The second `barh` is Morocco's. `left=` tells it to start where Spain's bar stopped.
- The `for` loop writes the real counts on the bars. xG gets two decimals and everything else gets none.
- `ax.axvline(50)` is the dotted line in the middle.
- `ax.set_ylim(4.5, -0.6)` has the big number first, which puts the first row at the top.
- The last few lines remove the frame and the little marks. Then comes the credit.

### Step 6. Read it

Start at the top and work down. Spain had the ball, and they had it close to Morocco's goal. They took twice as many shots. Then it turns. Morocco had more of them on target, and by xG the chances were about even, 0.57 to 0.49, with Morocco just ahead.

So "Spain dominated the ball" is true, and "Spain dominated the chances" isn't. If you only say "Spain dominated", your reader has to guess which one you meant.

If I'd drawn only the top bar, or only the fourth, I could have told whichever story I liked. When versions of a question disagree like this, show the disagreement.

One shot on target against two is a very small difference, by the way. I wouldn't build an argument on it.

### Now you try

1. Add a sixth version: passes from inside the penalty area. The area runs from x = 102, and from y = 18 to y = 62. You'll need `events["y"] = events["location"].str[1]`.
2. Change the match to 3857255, Japan 2-1 Spain. You'll have to swap Morocco for Japan in the code, the labels and the title.

## Part 3: do teams with more of the ball win?

One match can't settle that. A whole tournament can at least give us some evidence.

### Step 1. Fill in the card first

```python
card = {
    "Who or what": "the team that tried more passes in each match",
    "What I count": "how many of those teams won, drew and lost",
    "Which matches": "all 64 at the 2022 World Cup, shootouts left out",
    "Compared with": "the other team in the same match",
}
for blank, answer in card.items():
    print(f"{blank}: {answer}")
```

What you should see:

```text
Who or what: the team that tried more passes in each match
What I count: how many of those teams won, drew and lost
Which matches: all 64 at the 2022 World Cup, shootouts left out
Compared with: the other team in the same match
```

Two decisions are hiding in there, so let's say them out loud.

- **"More of the ball" means more passes.** You could also time it with a stopwatch. We have the passes, and they're easy to check.
- **A match that went to a shootout counts as a draw.** All the passes were played before the penalties.

### Step 2. Write down your guess

**What and why.** This is the habit I'd most like you to take from this chapter: decide first, look second. If you look first, it's very easy to choose the count, the matches or the minimum that makes your favourite player look good. You may not even notice you're doing it.

Out of 64, how many will the team with more passes win?

```python
my_guess = 40      # change this to yours
```

If you change the card after seeing the answer, that's allowed. Just say so.

### Step 3. Do it for one match

**What and why.** Before a loop over 64 matches, get one right. Then you know what the loop is repeating.

```python
matches = get("matches/43/106.json")
match = matches[matches["match_id"] == 3869220].iloc[0]

events = get("events/3869220.json")
passes = events[(events["type.name"] == "Pass") & (events["period"] < 5)]
count = passes.groupby("team.name").size()

print(match["home_team.home_team_name"], match["home_score"], "-",
      match["away_score"], match["away_team.away_team_name"])
print(count)
```

What you should see:

```text
Morocco 0 - 0 Spain
team.name
Morocco     365
Spain      1068
dtype: int64
```

- `matches/43/106.json` lists the matches. The 43 is the World Cup and the 106 is 2022.
- `.iloc[0]` takes the first row of the filtered table. There's only one, and now it's a single match.
- `count` has the number of passes for each team.

Spain passed more, and the match was a draw. That's one mark in the "Drew" column.

### Step 4. Repeat it 64 times

**What and why.** For each match: count the passes, see who had more, and look up how it ended for them. This takes about a minute.

```python
rows = []
for _, match in matches.iterrows():
    events = get(f"events/{match['match_id']}.json")
    passes = events[(events["type.name"] == "Pass") & (events["period"] < 5)]
    count = passes.groupby("team.name").size()

    home, away = match["home_team.home_team_name"], match["away_team.away_team_name"]
    if count[home] > count[away]:
        more, less = home, away
        scored, conceded = match["home_score"], match["away_score"]
    else:
        more, less = away, home
        scored, conceded = match["away_score"], match["home_score"]

    if scored > conceded:
        result = "Won"
    elif scored < conceded:
        result = "Lost"
    else:
        result = "Drew"
    rows.append([more, less, count[more], count[less], scored, conceded, result])

table = pd.DataFrame(rows, columns=["more", "less", "passes", "their_passes", "scored", "conceded", "result"])
table["share"] = table["passes"] / (table["passes"] + table["their_passes"]) * 100

print(len(table), "matches")
table.head(4).round(1)
```

What you should see:

```text
64 matches
          more     less  passes  their_passes  scored  conceded result  share
0       Canada  Morocco     562           393       1         2   Lost   58.8
1      England     Iran     846           247       6         2    Won   77.4
2      Belgium  Croatia     630           609       0         0   Drew   50.8
3  Netherlands  Ecuador     552           463       1         1   Drew   54.4
```

**What the new lines do**

- `matches.iterrows()` hands over one match at a time. It also gives the row's number, which we don't need, so we call it `_`.
- The first `if` asks who passed more. `more` is that team and `less` is the other one. `scored` and `conceded` are the goals from the side of the team with more passes.
- The second `if` turns the score into a word. `elif` means "if not, then try this".
- `share` is their part of all the passes.

### Step 5. Check for ties, then count

```python
print("Same number of passes:", (table["passes"] == table["their_passes"]).sum())
print("My guess:", my_guess)
table["result"].value_counts()
```

What you should see:

```text
Same number of passes: 0
My guess: 40
result
Lost    25
Won     24
Drew    15
```

- The first line checks that no match was level on passes. The `else` in our loop would have given a tie to the away side.
- `value_counts()` counts how often each word appears.

24 wins, 15 draws and 25 defeats. At this World Cup, the team with more passes lost slightly more often than it won.

### Step 6. Draw every match

**What and why.** Was that because the matches were close, with 51% against 49%? A picture answers that quicker than another table. One dot is one match. Two dots with the same share would cover each other, so we stack them.

```python
table["place"] = (table["share"] / 1.2).round() * 1.2        # line the dots up in thin columns
table = table.sort_values("share")
table["stack"] = table.groupby(["result", "place"]).cumcount()

fig, ax = new_chart("At the 2022 World Cup, more of the ball did not mean more wins",
                    "Each dot is a match, placed by the pass share of the team that passed more. Shootouts count as draws",
                    width=10, height=6)
ax.set_position([0.13, 0.225, 0.83, 0.585])

look = {"Won": (2, BLUE_SOFT, BLUE), "Drew": (1, GREY_SOFT, GREY), "Lost": (0, ORANGE_SOFT, ORANGE)}
for result, (row, soft, strong) in look.items():
    part = table[table["result"] == result]
    ax.axhline(row - 0.1, color=LINE, linewidth=1)
    ax.scatter(part["place"], row + part["stack"] * 0.135, s=95, color=soft, edgecolor=strong,
               linewidth=1.3, zorder=3)
    ax.text(48.6, row + 0.16, f"{result}\n{len(part)}", ha="right", va="center", fontsize=12,
            weight="semibold", linespacing=1.3)

ax.text(81.6, 2.17, "Spain 7-0 Costa Rica", ha="center", fontsize=10)
ax.text(81.6, 0.17, "Spain 1-2 Japan", ha="center", fontsize=10)
ax.text(74.4, 1.17, "Spain 0-0 Morocco", ha="center", fontsize=10)
ax.text(69.6, 0.17, "Argentina 1-2\nSaudi Arabia", ha="center", fontsize=10, linespacing=1.2)

ax.set_xlim(49.2, 87)
ax.set_ylim(-0.25, 2.85)
ax.set_yticks([])
for side in ["left", "bottom"]:
    ax.spines[side].set_visible(False)
ax.set_xticks([50, 60, 70, 80], ["50%", "60%", "70%", "80%"])
ax.tick_params(length=0, labelcolor=GREY)
ax.set_xlabel("Share of the passes")
add_credit(fig)
```

![64 matches as dots in three rows, showing 24 wins, 15 draws and 25 defeats for the team with more passes. The most one-sided matches appear among both the wins and the defeats](../../images/ch07-step-dots.png)

**What each part does**

- `place` rounds every share to the nearest 1.2, so the dots stand in neat columns.
- `.cumcount()` numbers the dots in each column: 0, 1, 2 and so on. That number decides how high the dot sits.
- `look` holds the row and the two colours for each result.
- Inside the loop we take one result, draw its line, draw its dots and write its name with the count. `\n` starts a new line.
- The four `ax.text` lines name the matches you might remember. I placed them by hand.
- `ax.set_xticks([50, ...], ["50%", ...])` says where the marks go, then what they say.

### Step 7. Read it, and stop there

The further right a dot is, the more one-sided the passing was. If having the ball won matches, the dots on the right would mostly be in the top row. They aren't. Spain sit at the far right twice, with 81% of the passes both times. They beat Costa Rica 7-0 and lost 2-1 to Japan.

That answers the question on the card, and nothing wider. It would be easy to go one step too far and say that having the ball makes you lose. Think about what a team does when it goes a goal down. It pushes for an equaliser, and the other side is often happy to sit back. So losing might be what gives a team the ball. [Chapter 9](../09-insight/chapter.md) checks that.

It's also one tournament. At the 2023 Women's World Cup the same sum gives 38 wins, 12 draws and 13 defeats, with one match level on passes. We changed one blank on the card, "which matches", and got a different answer.

### Now you try

1. Change "what I count" from passes to shots. In the loop, look for `"Shot"` where it says `"Pass"`, and check for ties before you trust the total. The match level on shots will need to come out: `table = table[table["passes"] != table["their_passes"]]`.
2. Run the 2023 Women's World Cup yourself, with `72/107`. The labels for Spain and Argentina have to go, and so does the title.

## Can this data answer your question?

Some good questions can't be answered with the data you have. Find out early.

| You want to know | Where to look |
|---|---|
| Scores, dates, stadiums, referees | The matches file |
| Who was in the squad, who started | The line-ups file |
| Passes, shots, tackles, and where and when they happened | The events file |
| Where the other players were standing | 360 data, for some matches |
| How far or how fast someone ran | Tracking data. StatsBomb's open files don't have it |
| Whether a player was tired, or what the coach had asked for | No table. Ask the people who were there |

If your question lands in one of the last two rows, there may be a neighbour you can answer. "Did the full-back get tired?" can't be counted. "Did he make fewer runs with the ball after the hour?" can. It isn't the same question, so don't put the first one in the title of a chart about the second.

## If something looks wrong

| What you see | Why | The fix |
|---|---|---|
| `KeyError: 'Morocco'` | You changed the match, and Morocco aren't in it | Use the names in `events["team.name"].unique()` |
| `KeyError` for a team that did play | It had none of what you counted, so it got no pile | Use `count.get("Spain", 0)`, which gives 0 when there's nothing |
| You count more shots than I do | The shootout is still in | Filter with `events["period"] < 5` |
| The bars don't add up to 100% | One of the two teams has the wrong `left=` | It has to be the other team's share |
| The names are cut off on the left | They need more room | Make the first number in `set_position` bigger |
| Your total isn't 64 | The loop stopped early, or ran twice into the same list | Run the box again from `rows = []` |

## Practise it

1. Write a card for a question you care about. Then use the table above to see if this data can answer it.
2. Find a claim about a team or a player in something you read this week. Which of the four blanks did the writer leave empty?
3. Fill those blanks in two different ways. Would both give the same answer?

## The notebooks

1. **[Lesson](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/07-questions/lesson.ipynb).** A made-up vote, one World Cup match, then all 64.
2. **[Test](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/07-questions/test.ipynb).** Eight exercises that mark themselves, ending with a chart of Women's Euro 2025.
3. **[Answers](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/07-questions/answers.ipynb).** Every exercise explained.

Before this: [chapter 6](../06-setting-up/chapter.md). Next: [chapter 8](../08-choosing-charts/chapter.md).

---

Data: [StatsBomb open data](https://github.com/statsbomb/open-data).

<img src="../../assets/statsbomb-logo.png" alt="Hudl StatsBomb" width="180">
