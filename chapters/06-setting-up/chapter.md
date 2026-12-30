# How to calculate per 90 stats from football data in Python

Chapter 6 of 33 in the free [football data course](../../README.md). You can also [read it on barcafutbol.com](https://www.barcafutbol.com/analytics-course-6-setting-up/).

[![Open the lesson in Colab](https://img.shields.io/badge/Open%20in%20Colab-Lesson-F47230?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/06-setting-up/lesson.ipynb)
[![Open the test in Colab](https://img.shields.io/badge/Open%20in%20Colab-Test-257DE0?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/06-setting-up/test.ipynb)
[![Open the answers in Colab](https://img.shields.io/badge/Open%20in%20Colab-Answers-00B894?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/06-setting-up/answers.ipynb)

Remina Chiba had the highest shooting rate at the 2023 Women's World Cup: 21.6 shots for every 90 minutes. The busiest shooter among the regulars managed 4.5.

Chiba came on for Japan for a little over eight minutes and had two shots. That is all there is to it. The sum is right and the ranking is useless.

Events tell you what happened, one row at a time. A chart of players needs one row for each player, with numbers you can compare fairly. On this page we get from one to the other, and finish with every player at that World Cup on one chart:

![Shots per 90 against minutes for all 619 players, wildly spread on the left and settling down past 270 minutes](../../images/ch06-minutes-and-rates.png)

1. [Turn matches into players](#part-1-turn-matches-into-players), with three made-up ones
2. [Count the minutes](#part-2-count-the-minutes) somebody really played
3. [Do it for a whole World Cup](#part-3-do-it-for-a-whole-world-cup), and decide how much football is enough
4. [Say whether a number is good](#part-4-say-whether-a-number-is-good), with percentiles

## Before you start

### How to follow along

You need Google Colab, a free page that runs Python in your browser. [Open an empty notebook](https://colab.research.google.com/#create=true), copy the first grey box from this page into it, and press the play button beside it. Then add a new box for the next piece of code. Go from top to bottom, because later boxes use what the earlier ones made.

If you'd rather not copy anything, press **Open in Colab** above. That notebook is this same page, with the code already in place.

### What you should know already

How to filter, sort and stack tables, from [chapter 5](../05-cleaning/chapter.md).

### Finish this sentence first

"One dot is one ...". Or one bar, or one line. If a dot is a player, you need a table with one row for each player. If it's a match, you need one row for each match. Decide that before you write any code, because everything on this page follows from it.

## Get the tools ready

```python
import urllib.request
import pandas as pd

COURSE = "https://raw.githubusercontent.com/HackrLife/football-data-visualisation-tutorial/main/"
for file in ["charts/course_style.py", "charts/course_data.py"]:
    urllib.request.urlretrieve(COURSE + file, file.split("/")[-1])
from course_style import new_chart, add_credit, BLUE, BLUE_SOFT, ORANGE, ORANGE_SOFT, GREY
from course_data import get, get_raw, minutes_played

print("Ready.")
```

What you should see:

```text
Ready.
```

`minutes_played` is new. We take it apart in part 2.

## Part 1: turn matches into players

### Step 1. Look at what one row is

**What and why.** Here are three Riverside Rovers players over three matches. The club and the numbers are made up.

```python
log = pd.DataFrame({
    "player":    ["Amara", "Dita", "Farah"] * 3,
    "match":     [1, 1, 1, 2, 2, 2, 3, 3, 3],
    "minutes":   [90, 82, 8, 90, 90, 12, 90, 75, 15],
    "shots":     [2, 3, 1, 1, 4, 1, 3, 3, 1],
    "passes":    [60, 20, 2, 20, 25, 4, 50, 18, 6],
    "completed": [57, 13, 2, 10, 17, 3, 46, 12, 4],
})
log
```

What you should see:

```text
  player  match  minutes  shots  passes  completed
0  Amara      1       90      2      60         57
1   Dita      1       82      3      20         13
2  Farah      1        8      1       2          2
3  Amara      2       90      1      20         10
4   Dita      2       90      4      25         17
5  Farah      2       12      1       4          3
6  Amara      3       90      3      50         46
7   Dita      3       75      3      18         12
8  Farah      3       15      1       6          4
```

`["Amara", "Dita", "Farah"] * 3` repeats the list three times, which saves typing.

One row is **one player in one match**. We want one row for each player.

### Step 2. Group the rows

**What and why.** `groupby` sorts the rows into piles, one pile for each player. Then you say what to do with each pile. Here we add it up.

```python
players = log.groupby("player")[["minutes", "shots", "passes", "completed"]].sum()
players
```

What you should see:

```text
        minutes  shots  passes  completed
player                                   
Amara       270      6     130        113
Dita        247     10      63         42
Farah        35      3      12          9
```

Read the line as a sentence: group the log by player, take these four columns, and sum them.

Nine rows have become three. `sum` isn't the only choice. `mean`, `max` and `size` (how many rows) go in the same place.

### Step 3. Make the shots fair

**What and why.** Dita has 10 shots and Farah has 3. But Farah was on the pitch for 35 minutes in total, against Dita's 247. So we ask how many shots each would have in a full match at the same rate:

**shots ÷ minutes × 90**

```python
players["shots_per_90"] = players["shots"] / players["minutes"] * 90
players.round(2)
```

What you should see:

```text
        minutes  shots  passes  completed  shots_per_90
player                                                 
Amara       270      6     130        113          2.00
Dita        247     10      63         42          3.64
Farah        35      3      12          9          7.71
```

You will see this written as "per 90" or "/90" on nearly every player chart.

Now Farah is miles ahead, with 7.71. Farah has also taken only three shots. Remember that when we get to the real data.

### Step 4. Work out a percentage, two ways

**What and why.** How accurate was Amara's passing? There are two ways to work it out, and they disagree.

```python
amara = log[log["player"] == "Amara"]
each_match = amara["completed"] / amara["passes"] * 100

print("Match by match:         ", each_match.round(1).tolist())
print("Average of those three: ", round(each_match.mean(), 1))
print("All passes together:    ", round(amara["completed"].sum() / amara["passes"].sum() * 100, 1))
```

What you should see:

```text
Match by match:          [95.0, 50.0, 92.0]
Average of those three:  79.0
All passes together:     86.9
```

**What each line does**

- `each_match` is a percentage for each of her three matches.
- `each_match.mean()` averages the three percentages.
- The last line adds up all her completed passes, adds up all her passes, and divides once.

The gap between the two comes from match 2, where she tried only 20 passes and half went astray:

![Three made-up matches with 60, 20 and 50 passes, showing that adding up first gives 87 percent and averaging the percentages gives 79](../../images/ch06-add-up-first.png)

The average gives that match as much say as the one with 60 passes. Adding up first counts every pass once.

So **add up first, divide last**. The same goes for per 90 numbers. If you ever find yourself taking the mean of a column that is already a rate, stop.

### Step 5. Add it to the table the right way

```python
players["pass_pct"] = players["completed"] / players["passes"] * 100
players.round(1)
```

What you should see:

```text
        minutes  shots  passes  completed  shots_per_90  pass_pct
player                                                           
Amara       270      6     130        113           2.0      86.9
Dita        247     10      63         42           3.6      66.7
Farah        35      3      12          9           7.7      75.0
```

`players` already holds the totals, so dividing them now is "add up first, divide last". Amara's 86.9 matches the second answer above.

### Now you try

1. Group the log by `match` instead of `player`. How many shots did these three have between them in each match?
2. Give Farah a fourth match: 90 minutes and one shot. (Each list needs one more value, so write `["Amara", "Dita", "Farah"] * 3 + ["Farah"]` for the players.) What happens to Farah's shots per 90?

## Part 2: count the minutes

The minutes matter as much as the shots, and they are easier to get wrong.

### Step 1. See how long a match lasts

**What and why.** This is the 2023 Women's World Cup final, Spain against England. StatsBomb writes down a `Half End` event when each half stops.

```python
events = get("events/3906390.json")
ends = events[events["type.name"] == "Half End"].drop_duplicates("period")
ends[["period", "minute", "second"]]
```

What you should see:

```text
      period  minute  second
1910       1      46       9
3579       2     104      18
```

There is one `Half End` for each team, so `drop_duplicates("period")` keeps one for each half.

The first half stopped at 46:09. The second started at 45:00 on the clock and went on until 104:18. Add the two together and it comes to more than 105 minutes of football.

A shot in the 100th minute counts as a shot, so the 100th minute has to count as time. If you call that match 90 minutes, everyone who played in it looks busier than they were.

### Step 2. Read the function that counts them

**What and why.** `minutes_played` does the counting. You can print any function to see what is inside it.

```python
import inspect
print(inspect.getsource(minutes_played))
```

What you should see:

```text
def minutes_played(events):
    """Minutes on the pitch for everyone who played in one match.

    Added time and extra time count. The shootout does not. Someone who is sent
    off stops counting at that moment. Give it the events table of one match.
    """
    kick_off = {1: 0, 2: 45, 3: 90, 4: 105}       # what the clock says when each period starts
    events = events[events["period"] < 5].copy()
    events["into_period"] = (events["minute"] + events["second"] / 60
                             - events["period"].map(kick_off))

    ends = events[events["type.name"] == "Half End"].drop_duplicates("period")
    length = ends.set_index("period")["into_period"]
    played_before = {period: length[length.index < period].sum() for period in length.index}
    events["elapsed"] = events["into_period"] + events["period"].map(played_before)

    on, off, who = {}, {}, {}
    for _, row in events[events["type.name"] == "Starting XI"].iterrows():
        for person in row["tactics.lineup"]:
            number = person["player"]["id"]
            on[number] = 0
            who[number] = (person["player"]["name"], row["team.name"])

    for _, row in events[events["type.name"] == "Substitution"].iterrows():
        off[row["player.id"]] = row["elapsed"]
        number = row["substitution.replacement.id"]
        on[number] = row["elapsed"]
        who[number] = (row["substitution.replacement.name"], row["team.name"])

    for column in ["foul_committed.card.name", "bad_behaviour.card.name"]:
        if column in events.columns:
            sent_off = events[events[column].isin(["Red Card", "Second Yellow"])]
            for _, row in sent_off.iterrows():
                off.setdefault(row["player.id"], row["elapsed"])

    rows = [[number, *who[number], off.get(number, length.sum()) - start]
            for number, start in on.items()]
    return pd.DataFrame(rows, columns=["player.id", "player.name", "team.name", "minutes"])
```

You don't have to follow every line today. It does four things:

1. It finds how long each period lasted, from the `Half End` rows.
2. It starts everyone in the starting eleven at 0.
3. For each substitution it stops one player's clock and starts another's.
4. It stops the clock for anyone sent off.

### Step 3. Try it, and check it

**What and why.** Never trust a function because it gave you a number. This one has an easy test. Eleven players on each side for a whole match should add up to 22 times the length of the match.

```python
time = minutes_played(events)
length = time["minutes"].max()

print("Length of the match:", round(length, 1), "minutes")
print("Players' minutes added up, divided by the length:", round(time["minutes"].sum() / length, 2))
time.sort_values("minutes").head(8).round(1)
```

What you should see:

```text
Length of the match: 105.4 minutes
Players' minutes added up, divided by the length: 22.0
    player.id               player.name        team.name  minutes
27    10143.0    Alexia Putellas Segura    Spain Women's     14.7
26    15550.0           Bethany England  England Women's     17.6
25    49831.0         Ivana Andrés Sanz    Spain Women's     31.6
24    49889.0  Oihane Hernández Zurbano    Spain Women's     44.8
20    47521.0             Alessia Russo  England Women's     46.2
16     5058.0               Rachel Daly  England Women's     46.2
23    31531.0              Lauren James  England Women's     59.3
22    15570.0               Chloe Kelly  England Women's     59.3
```

It gives 22, as it should.

Look at Alexia Putellas, who came on for Spain at 89:38. She played nearly 15 minutes. A sum based on "90 minus 89" would have given her one.

### Step 4. See why we don't use the line-up file

**What and why.** The line-ups have `from` and `to` times, and using those would be shorter. But look at Chloe Kelly's, from England against Nigeria in the same tournament.

```python
for team in get_raw("lineups/3901735.json"):
    for person in team["lineup"]:
        if person["player_name"] == "Chloe Kelly":
            for spell in person["positions"]:
                print(spell["position"], "from", spell["from"], "to", spell["to"])
```

What you should see:

```text
Right Midfield from 105:00 to 87:47
Center Forward from 87:47 to None
```

One of those spells ends before it starts. Six of the 64 line-up files at this World Cup have a mix-up like this. The events don't have the problem, so we count from the events.

Even good data has weak spots. A quick test like "does everybody add up to 22?" is how you find them.

### Now you try

1. Run `minutes_played` on the Euro 2024 final, match 3943043. Who played least?
2. Do the 22 check on match 3893813, China against Haiti. It comes to less than 22. One of the China starters has only 27 minutes, and nobody came on in her place. Can you find out why? (The column `foul_committed.card.name` helps.)

## Part 3: do it for a whole World Cup

### Step 1. Build the log

**What and why.** This is the made-up log from part 1, for real: one row for each player in each of the 64 matches. For every match we take the minutes, then count three things for each player. It takes about a minute.

```python
matches = get("matches/72/107.json")

pieces = []
positions = []
for match_id in matches["match_id"]:
    rows = get(f"events/{match_id}.json")
    rows = rows[rows["period"] < 5]

    shots = rows[rows["type.name"] == "Shot"]
    passes = rows[rows["type.name"] == "Pass"]
    completed = passes[passes["pass.outcome.name"].isna()]

    match_log = minutes_played(rows)
    for name, part in [("shots", shots), ("passes", passes), ("completed", completed)]:
        count = part.groupby("player.id").size()
        match_log[name] = match_log["player.id"].map(count).fillna(0)

    pieces.append(match_log)
    positions.append(rows[["player.id", "position.name"]].dropna())

log = pd.concat(pieces, ignore_index=True)
print(len(log), "rows, one for each player in each match")
log.head(3)
```

What you should see:

```text
1902 rows, one for each player in each match
   player.id        player.name        team.name     minutes  shots  passes  completed
0   402656.0  Khadija Er-Rmichi  Morocco Women's  106.866667    0.0    25.0       10.0
1   402658.0  Hanane Aït El Haj  Morocco Women's  106.866667    0.0    42.0       26.0
2   135153.0    Nesryne El Chad  Morocco Women's  106.866667    1.0    21.0       12.0
```

**What each line does**

- `rows["period"] < 5` leaves out shootouts.
- `shots`, `passes` and `completed` are three smaller tables. A pass with no outcome was completed, as you saw in [chapter 5](../05-cleaning/chapter.md).
- `size()` counts the rows in each pile, so `count` holds the number of shots for each player who had one.
- `map(count)` puts those numbers next to the right player.
- `fillna(0)` deals with everyone who isn't in `count`. This time 0 is correct. We know they played, and we know they didn't shoot.
- `positions` keeps every position we see a player in, for part 4.

### Step 2. One row for each player

**What and why.** We group again, by `player.id` and not by name, because two people can share a name. `agg` lets each column have its own treatment.

```python
players = log.groupby("player.id").agg(
    name=("player.name", "first"),
    team=("team.name", "first"),
    minutes=("minutes", "sum"),
    shots=("shots", "sum"),
    passes=("passes", "sum"),
    completed=("completed", "sum"),
)
players["team"] = players["team"].str.replace(" Women's", "").str.replace(" W", "")
players["shots_per_90"] = players["shots"] / players["minutes"] * 90

columns = ["name", "team", "minutes", "shots", "shots_per_90"]
players.sort_values("shots", ascending=False)[columns].head(5).round(2)
```

What you should see:

```text
                               name         team  minutes  shots  shots_per_90
player.id                                                                     
47521.0               Alessia Russo      England   562.27   22.0          3.52
10151.0    Jennifer Hermoso Fuentes        Spain   729.50   21.0          2.59
10137.0            Kadidiatou Diani       France   494.18   19.0          3.46
10649.0               Lieke Martens  Netherlands   544.40   19.0          3.14
15284.0        Aitana Bonmati Conca        Spain   639.33   19.0          2.67
```

**What each line does**

- `minutes=("minutes", "sum")` means: make a column called minutes, from the column minutes, by adding it up.
- `"first"` keeps the first value it sees. A player's name is the same in every row, so one is enough.
- The `replace` line shortens the team names.
- `columns` is a list of the columns we want to look at, so we don't have to type it each time.

Alessia Russo of England had the most shots, 22. She also played seven matches, which most players had no chance to do.

### Step 3. Sort by the rate

```python
players.sort_values("shots_per_90", ascending=False)[columns].head(5).round(2)
```

What you should see:

```text
                                        name      team  minutes  shots  shots_per_90
player.id                                                                           
401933.0                        Remina Chiba     Japan     8.33    2.0         21.60
402133.0   Ana Rute Santos Marques Rodrigues  Portugal     5.37    1.0         16.77
401646.0             Sara Iren Lindbak Hørte    Norway     8.12    1.0         11.09
389365.0                        Maika Hamano     Japan     9.33    1.0          9.64
276289.0                Anna Langås Jøsendal    Norway    21.00    2.0          8.57
```

There is Remina Chiba, at 21.6. At that rate she would take a shot about every four minutes for a whole match, and nobody does that.

The arithmetic is right. There just isn't enough football behind it.

### Step 4. Look at everyone

**What and why.** Rather than argue about one player, put all of them on a chart: minutes along the bottom, shots per 90 up the side.

```python
fig, ax = new_chart("The wildest shooting rates belong to players who barely played",
                    "Every player at the 2023 Women's World Cup, added time and extra time counted", width=10, height=6.6)
ax.set_position([0.075, 0.215, 0.895, 0.6])
ax.scatter(players["minutes"], players["shots_per_90"], s=38, color=BLUE_SOFT, edgecolor=BLUE, linewidth=0.9, alpha=0.85)
```

![A plain scatter of every player, with rates spread from 0 to over 20 on the left and squeezed into a low band on the right](../../images/ch06-step-everyone.png)

Each dot is a player. `alpha=0.85` makes the dots slightly see-through, so you can tell when they pile up.

On the left, where nobody has played much, one shot is the difference between zero and the top of the chart. Move to the right and the dots settle into a narrow band. Those players aren't all alike. They have played long enough for one lucky spell to matter less.

### Step 5. Draw a line, and label it

**What and why.** The usual fix is a **minimum**. We use 270 minutes, which is three full matches, because every team here played at least three. We colour the two sides of the line and name the two players we've talked about.

```python
fig, ax = new_chart("The wildest shooting rates belong to players who barely played",
                    "Every player at the 2023 Women's World Cup, added time and extra time counted", width=10, height=6.6)
ax.set_position([0.075, 0.215, 0.895, 0.6])

enough = players["minutes"] >= 270
for part, soft, strong, words in [(players[~enough], ORANGE_SOFT, ORANGE, "Under 270 minutes"),
                                  (players[enough], BLUE_SOFT, BLUE, "270 minutes or more")]:
    ax.scatter(part["minutes"], part["shots_per_90"], s=38, color=soft, edgecolor=strong,
               linewidth=0.9, alpha=0.85, label=words, zorder=3)

ax.axvline(270, color=GREY, linewidth=1, linestyle=":")
ax.text(26, 21.6, "Remina Chiba: 2 shots in 8 minutes", va="center", fontsize=10)
ax.text(562, 4.5, "Alessia Russo: 22 shots", ha="center", va="center", fontsize=10)

ax.set_xlabel("Minutes played in the tournament")
ax.set_ylabel("Shots per 90 minutes")
ax.set_xticks([0, 90, 180, 270, 360, 450, 540, 630, 720])
ax.set_xlim(-10, 772)
ax.set_ylim(-0.4, 23)
ax.tick_params(length=0, labelcolor=GREY)
ax.legend(loc="upper right", frameon=False)
add_credit(fig)
```

![The same scatter with players under 270 minutes in orange and the rest in blue, a dotted line at 270 minutes, and Remina Chiba and Alessia Russo labelled](../../images/ch06-step-minimum.png)

**What the new lines do**

- `enough` is True for everyone on or past the line, and `~enough` is everyone else.
- The loop draws one group, then the other, as in chapter 5.
- `ax.axvline(270, ...)` draws the dotted line.
- The two `ax.text` lines place the labels by hand. The first two numbers are where the label goes: minutes, then shots per 90.
- `ax.set_xticks` puts a mark every 90 minutes, so a reader can count in matches.

### Step 6. Keep the players past the line

```python
regulars = players[players["minutes"] >= 270].copy()
print(len(players), "players,", len(regulars), "with 270 minutes or more")

regulars.sort_values("shots_per_90", ascending=False)[columns].head(5).round(2)
```

What you should see:

```text
619 players, 264 with 270 minutes or more
                                name           team  minutes  shots  shots_per_90
player.id                                                                        
15178.0               Alexandra Popp        Germany   299.48   15.0          4.51
24706.0            Sophie Roman Haug         Norway   276.10   13.0          4.24
5052.0               Thembi Kgatlana   South Africa   404.72   19.0          4.23
5085.0     Alexandra Morgan Carrasco  United States   376.75   17.0          4.06
85500.0                  Mina Tanaka          Japan   288.70   13.0          4.05
```

This is a list you could show someone. Each of these players had 13 shots or more, so the rate has something behind it. Penalties count as shots here.

### Step 7. Move the line and see what happens

**What and why.** The minimum is a choice, and choices move the answer. Try four of them.

```python
for minimum in [180, 270, 360, 450]:
    group = players[players["minutes"] >= minimum]
    top = group.sort_values("shots_per_90", ascending=False).iloc[0]
    print(f"{minimum}+ minutes: {len(group)} players, top is {top['name']} with {top['shots_per_90']:.2f}")
```

What you should see:

```text
180+ minutes: 359 players, top is Esther Gonzalez Rodríguez with 5.74
270+ minutes: 264 players, top is Alexandra Popp with 4.51
360+ minutes: 129 players, top is Thembi Kgatlana with 4.23
450+ minutes: 63 players, top is Alessia Russo with 3.52
```

- `.iloc[0]` takes the first row, which is the top of the sorted table.
- `:.2f` prints a number with two decimals.

A different name every time. There is no correct minimum. Pick it before you look at who wins, print it on the chart, and be wary of a story that falls over when you move the line a little. Over a league season you would ask for more, and 900 minutes is a common choice.

### Now you try

1. Change 270 to 360 in step 5, in the code and in the legend. Does the title still hold?
2. Change `"Shot"` to `"Dribble"` in the big loop, keep everything else, and see who tops the list among the regulars. (It counts every attempt to take on a player.) Change it back before part 4.

## Part 4: say whether a number is good

Russo had 3.52 shots per 90. Is that a lot? Most readers can't tell. The answer depends on who you put next to her.

### Step 1. Find each player's usual position

**What and why.** A fair group is players who do the same job. We need each player's usual position: the one that turns up most often on her events.

```python
usual = pd.concat(positions).groupby("player.id")["position.name"].agg(lambda values: values.mode()[0])
regulars["position"] = regulars.index.map(usual)
regulars[["name", "team", "position"]].head()
```

What you should see:

```text
                               name            team                   position
player.id                                                                     
4633.0     Magdalena Lilly Eriksson          Sweden           Left Center Back
4638.0                  Drew Spence         Jamaica   Right Defensive Midfield
4642.0                Millie Bright         England                Center Back
4643.0              Georgia Stanway         England   Right Defensive Midfield
4647.0                    So-Yun Ji  Korea Republic  Center Defensive Midfield
```

- `mode()` finds the most common value, and `[0]` takes the first if there is a tie.
- `lambda values: ...` is a small function with no name, written on the spot. It says: for each pile, give me the most common value.

### Step 2. Keep the forwards

```python
is_forward = regulars["position"].str.contains("Forward|Wing") & ~regulars["position"].str.contains("Back")
forwards = regulars[is_forward].copy()
forwards["pass_pct"] = forwards["completed"] / forwards["passes"] * 100
print(len(forwards), "forwards and wingers with 270 minutes or more")
```

What you should see:

```text
45 forwards and wingers with 270 minutes or more
```

`str.contains("Forward|Wing")` keeps any position with either word in it. Wing backs have "Wing" in the name too, so the second half takes them out again.

Look at who is missing. Alexandra Popp, top of our list, isn't in this group, because StatsBomb had her as an attacking midfielder for most of her events. Groups like this always have a few odd edges, so read the names before you trust one.

### Step 3. Work out a percentile

**What and why.** A **percentile** gives the share of a group that a player equals or beats. At the 80th percentile for shots, you match or beat 80 in every 100 players in the group. So that is what we count.

```python
def percentile(group, value):
    return (group <= value).mean() * 100

russo = forwards[forwards["name"] == "Alessia Russo"].iloc[0]
for column, words in [("shots_per_90", "Shots per 90"), ("pass_pct", "Pass completion %")]:
    place = percentile(forwards[column], russo[column])
    print(f"{words}: {russo[column]:.2f}, percentile {place:.0f}")
```

What you should see:

```text
Shots per 90: 3.52, percentile 89
Pass completion %: 72.34, percentile 71
```

`group <= value` is True or False for each player. The `mean` of those is the share that are True.

Here is the same thing as a picture:

![45 forwards as dots on two scales, with Alessia Russo at the 89th percentile for shots and the 71st for passes completed](../../images/ch06-russo-percentiles.png)

### How to read it

Each dot is one of the 45 forwards, and the marked one is Russo. For shots, she equals or beats 89% of the group. For passes completed, 71%. That says far more than "3.52" on its own.

Two things to watch:

- **The group is half the answer.** Against every player at the tournament, goalkeepers included, Russo's number would be higher and would mean less. Name the group on the chart: "45 forwards and wingers with 270 minutes or more".
- **Percentiles hide distance.** The gap between the 50th and the 60th might be tiny, and the gap between the best and the second best might be huge. Keep the real number next to it when you can.

Pizza charts and radars, later in the course, are built on percentiles.

### Now you try

1. Work out both percentiles for another forward. `print(sorted(forwards["name"]))` shows who is in the group.
2. Work out Russo's shooting percentile against all the `regulars`. Which of the two numbers would you put on a chart?
3. Who has the best pass completion among all the `regulars`? Look at their position before you call them the best passer.

## Four questions before you draw

Ask these of any table of players.

1. What is one row?
2. Is it a total or a rate? If it's a rate, what is it divided by?
3. Who has been left out, and where is the line?
4. Who is each player being compared with?

Your reader will want the same four answers, so put as many of them on the chart as you can.

## If something looks wrong

| What you see | What happened | The fix |
|---|---|---|
| Somebody you've never heard of is top | They hardly played | Set a minimum number of minutes |
| Your numbers are a little lower than another site's | Many sites count every full match as 90 minutes, and we count added time | Neither is a mistake, but don't mix the two in one chart |
| `KeyError: 'player'` after `groupby` | The thing you grouped by has become the row label | Add `.reset_index()` to make it a column again |
| `inf` in a rate column | You divided by zero minutes | Leave out anyone with no minutes first |
| An average percentage that looks odd | You averaged rates | Add up first, divide last |
| A low percentile for somebody near the top | You passed the group and the value the wrong way round | The group goes first, then the one value |

## Practise it

1. Do part 3 for Euro 2024, with `55/282` in place of `72/107`. Who shoots most often among players with 270 minutes?
2. Pick one player and write a single sentence about them with a rate, the minimum and the group in it. Read it to somebody who likes football and see if they follow.
3. Look at a player chart you've seen online this week. How many of the four questions does it answer?

## The notebooks

1. **[Lesson](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/06-setting-up/lesson.ipynb).** Three made-up players, then minutes, then 619 real ones.
2. **[Test](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/06-setting-up/test.ipynb).** Eight exercises, ending with the busiest shooters at Euro 2024.
3. **[Answers](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/06-setting-up/answers.ipynb).** With the reasoning.

Before this: [chapter 5](../05-cleaning/chapter.md). Next: [chapter 7](../07-questions/chapter.md).

---

Data: [StatsBomb open data](https://github.com/statsbomb/open-data).

<img src="../../assets/statsbomb-logo.png" alt="Hudl StatsBomb" width="180">
