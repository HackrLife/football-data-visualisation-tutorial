# How to clean football data in Python with pandas

Chapter 5 of 33 in the free [football data course](../../README.md). You can also [read it on barcafutbol.com](https://www.barcafutbol.com/analytics-course-5-cleaning/).

[![Open the lesson in Colab](https://img.shields.io/badge/Open%20in%20Colab-Lesson-F47230?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/05-cleaning/lesson.ipynb)
[![Open the test in Colab](https://img.shields.io/badge/Open%20in%20Colab-Test-257DE0?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/05-cleaning/test.ipynb)
[![Open the answers in Colab](https://img.shields.io/badge/Open%20in%20Colab-Answers-00B894?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/05-cleaning/answers.ipynb)

Spain and England played 915 passes in the final of Euro 2024. In StatsBomb's file, 772 of them have nothing in the outcome column.

If you had been told to "remove missing data" before you start, you would delete those 772 rows. You would then be left with nothing but failed passes, because the empty ones are the passes that were completed.

Cleaning is mostly about knowing what you are looking at. The code is short. On this page we clean a small messy sheet, learn to read the gaps in a real match, and then collect every goal of Euro 2024 into one chart:

![Every goal of Euro 2024 as a dot on the match clock, with added time in orange](../../images/ch05-goals-on-the-clock.png)

1. [Clean a messy sheet](#part-1-clean-a-messy-sheet)
2. [Read the gaps](#part-2-read-the-gaps) in a real match, and ask for the rows you want
3. [Collect every goal](#part-3-collect-every-goal-of-euro-2024) of a tournament
4. [Draw them on the clock](#part-4-draw-the-goals-on-the-clock)

## Before you start

### How to follow along

You need Google Colab, a free page that runs Python in your browser. [Open an empty notebook](https://colab.research.google.com/#create=true), copy the first grey box from this page into it, and press the play button beside it. Then add a new box for the next piece of code. Go from top to bottom, because later boxes use what the earlier ones made.

If you'd rather not copy anything, press **Open in Colab** above. That notebook is this same page, with the code already in place.

### What you should know already

How to open a match file and filter it, from [chapter 3](../03-getting-data/chapter.md), and what an event is, from [chapter 4](../04-reading-data/chapter.md).

## Get the tools ready

```python
import urllib.request
import pandas as pd

COURSE = "https://raw.githubusercontent.com/HackrLife/football-data-visualisation-tutorial/main/"
for file in ["charts/course_style.py", "charts/course_data.py"]:
    urllib.request.urlretrieve(COURSE + file, file.split("/")[-1])
from course_style import new_chart, add_credit, BLUE, BLUE_SOFT, ORANGE, ORANGE_SOFT, GREY, LINE
from course_data import get, get_raw

print("Ready.")
```

What you should see:

```text
Ready.
```

`get` and `get_raw` are the functions you wrote out in chapters 3 and 4. From here on they come ready made, in a file called `course_data`. They also keep a copy of each file they fetch, so nothing is downloaded twice.

## Part 1: clean a messy sheet

Riverside Rovers keep a sheet of minutes played, and several people have typed in it. The club and the numbers are made up. The mess is the usual kind.

![A messy sheet of six rows next to the clean version, with stray spaces, capitals, text numbers, a repeat and a gap marked](../../images/ch05-messy-clean.png)

### Step 1. Look at it

```python
sheet = pd.DataFrame({
    "player":   ["Amara", "Ben ", "Chidi", "chidi", "Dita", "Dita", "Elif", "Farah"],
    "position": ["Midfield", "defence", "Defence", "Defence", "FORWARD", "FORWARD", "Goalkeeper", "midfield"],
    "minutes":  ["1,020", "885", "640", "640", "970", "970", "1,080", "310"],
    "goals":    [4, 1, 0, 0, 9, 9, None, 2],
})
sheet
```

What you should see:

```text
  player    position minutes  goals
0  Amara    Midfield   1,020    4.0
1   Ben      defence     885    1.0
2  Chidi     Defence     640    0.0
3  chidi     Defence     640    0.0
4   Dita     FORWARD     970    9.0
5   Dita     FORWARD     970    9.0
6   Elif  Goalkeeper   1,080    NaN
7  Farah    midfield     310    2.0
```

`None` is how you write an empty box in Python. The table shows it as `NaN`, which is how pandas says "nothing here".

How many problems can you find before you read on?

### Step 2. Ask pandas what it thinks

**What and why.** Two questions do most of the work. What kind of value is in each column, and where are the gaps?

```python
print(sheet.dtypes)
print()
print(sheet.isna().sum())
```

What you should see:

```text
player       object
position     object
minutes      object
goals       float64
dtype: object

player      0
position    0
minutes     0
goals       1
dtype: int64
```

- `minutes` is `object`, which means text, because of the commas.
- `isna()` marks each empty box, and `sum()` counts the marks. One value of `goals` is missing.

### Step 3. See what happens if you ignore it

**What and why.** Try to add up the minutes as they are.

```python
sheet["minutes"].sum()
```

What you should see:

```text
'1,0208856406409709701,080310'
```

Python has stuck the pieces of text together, end to end. It didn't warn you, because joining text is a perfectly good thing to do.

### Step 4. Tidy the text

**What and why.** `Chidi`, `chidi` and `Chidi ` with a space on the end are one person to you and three to Python. We take off stray spaces and use the same capitals everywhere. We work on a copy, so the original is still there to compare with.

```python
clean = sheet.copy()
clean["player"] = clean["player"].str.strip().str.title()
clean["position"] = clean["position"].str.strip().str.title()
clean
```

What you should see:

```text
  player    position minutes  goals
0  Amara    Midfield   1,020    4.0
1    Ben     Defence     885    1.0
2  Chidi     Defence     640    0.0
3  Chidi     Defence     640    0.0
4   Dita     Forward     970    9.0
5   Dita     Forward     970    9.0
6   Elif  Goalkeeper   1,080    NaN
7  Farah    Midfield     310    2.0
```

- `.str` means "do this to the text in every row".
- `strip` takes the spaces off both ends.
- `title` gives each word a capital and makes the rest small.

### Step 5. Turn the text into numbers

```python
clean["minutes"] = pd.to_numeric(clean["minutes"].str.replace(",", ""))
print(clean["minutes"].tolist())
print("Total:", clean["minutes"].sum())
```

What you should see:

```text
[1020, 885, 640, 640, 970, 970, 1080, 310]
Total: 6515
```

- `replace(",", "")` swaps each comma for nothing, which deletes it.
- `pd.to_numeric` turns the text that's left into real numbers.

Now they add up. The total is still wrong, though, because two players are in there twice.

### Step 6. Take out the repeats

```python
print("Repeated rows before cleaning:", sheet.duplicated().sum())
print("Repeated rows after cleaning: ", clean.duplicated().sum())

clean = clean.drop_duplicates().reset_index(drop=True)
print("Total:", clean["minutes"].sum())
clean
```

What you should see:

```text
Repeated rows before cleaning: 1
Repeated rows after cleaning:  2
Total: 4905
  player    position  minutes  goals
0  Amara    Midfield     1020    4.0
1    Ben     Defence      885    1.0
2  Chidi     Defence      640    0.0
3   Dita     Forward      970    9.0
4   Elif  Goalkeeper     1080    NaN
5  Farah    Midfield      310    2.0
```

**What each line does**

- `duplicated` marks a row that is exactly the same as an earlier one.
- `drop_duplicates` removes those rows.
- `reset_index(drop=True)` numbers the rows again from 0.

Before cleaning, pandas found one repeat and missed the other, because `Chidi` and `chidi` are different text. So the order matters: **tidy the text first, then look for repeats**.

### Step 7. Decide about the gap

**What and why.** Elif is a goalkeeper and her goals are blank. Did she score none, or did nobody write it down? The sheet can't tell you. Look at what your choice does to the average.

```python
print("Average, skipping the gap: ", clean["goals"].mean())
print("Average, calling the gap 0:", round(clean["goals"].fillna(0).mean(), 2))
```

What you should see:

```text
Average, skipping the gap:  3.2
Average, calling the gap 0: 2.67
```

- `mean` skips empty boxes without telling you.
- `fillna(0)` fills them with 0 first.

Two different averages from one empty box, and neither is a mistake by the computer. Filling a gap with 0 is a claim. It says "this didn't happen". If you know the answer, fill it in. If you don't, leave it empty and say so.

### Now you try

1. Add a ninth player to `sheet` called `" gita"` with 1,150 minutes. (Every list needs one more value.) Run the steps again. Does she come out clean?
2. Swap the order: drop the repeats first, then tidy the text. How many rows do you end up with?
3. Sort the clean table with `clean.sort_values("minutes", ascending=False)`.

## Part 2: read the gaps

StatsBomb's data is far tidier than Rovers' sheet. It is full of gaps all the same, and most of them are there on purpose.

### Step 1. Count the outcomes

**What and why.** We open the Euro 2024 final, Spain 2, England 1, keep the passes and see how they ended.

```python
events = get("events/3943043.json")
passes = events[events["type.name"] == "Pass"]
print(len(passes), "passes")

passes["pass.outcome.name"].value_counts(dropna=False)
```

What you should see:

```text
915 passes
pass.outcome.name
NaN             772
Incomplete      121
Out              19
Unknown           2
Pass Offside      1
```

- `value_counts` counts each different value in a column.
- It normally hides the gaps. `dropna=False` tells it to show them, as `NaN`.

Of the 915 passes, 772 have no outcome. Is most of the data missing?

No. StatsBomb writes down an outcome when a pass goes wrong. **An empty outcome means the pass was completed.** Their [guide](https://github.com/statsbomb/open-data/tree/master/doc) says so, and there is no way to tell from the table alone.

That is why you find out what a gap means before you touch it. There are three kinds:

| The gap means | Example | What to do |
|---|---|---|
| It has a meaning of its own | No outcome on a StatsBomb pass: it was completed | Give it its proper name |
| It doesn't apply | No pass length on a shot | Leave it alone |
| Nobody knows | A blank in the goals column of a team sheet | Find out, or leave it empty and say so |

### Step 2. Give the gap its name

```python
passes = passes.copy()
passes["outcome"] = passes["pass.outcome.name"].fillna("Complete")
passes["pressed"] = passes["under_pressure"].notna()

passes[["team.name", "player.name", "outcome", "pressed"]].head()
```

What you should see:

```text
   team.name                   player.name   outcome  pressed
4    England                 Kobbie Mainoo  Complete    False
7    England               Jordan Pickford       Out    False
9      Spain           Unai Simón Mendibil  Complete    False
12     Spain  Robin Aime Robert Le Normand  Complete    False
16     Spain         Daniel Carvajal Ramos  Complete    False
```

**What each line does**

- `copy()` makes a table of its own, so that adding columns doesn't upset the big one.
- `fillna("Complete")` puts a word in every gap.
- `under_pressure` says True when a defender was closing the passer down, and is empty when nobody was. `notna()` turns that into a plain True or False.

### Step 3. Join conditions together

**What and why.** You have used one condition at a time. Most football questions need two or three: Spain's passes, that were completed, under pressure.

```python
spain = passes["team.name"] == "Spain"
completed = passes["outcome"] == "Complete"
pressed = passes["pressed"]

print("Spain passes:               ", spain.sum())
print("Spain passes completed:     ", (spain & completed).sum())
print("Spain passes under pressure:", (spain & pressed).sum())
print("Completed under pressure:   ", (spain & pressed & completed).sum())
print("England passes completed:   ", (~spain & completed).sum())
```

What you should see:

```text
Spain passes:                592
Spain passes completed:      518
Spain passes under pressure: 88
Completed under pressure:    74
England passes completed:    254
```

- `&` means "and": both must be true.
- `|` means "or": at least one is true.
- `~` means "not". `~spain` is everyone who isn't Spain, which here is England.
- `sum()` counts the rows that said True.

Giving each condition a name keeps a long filter readable. After every filter, look at how many rows are left. If the number surprises you, find out why before you go on.

### Step 4. Two that save typing

**What and why.** `isin` checks against a list, and `between` checks a range. Here are the passes by two Spain midfielders in the first quarter of an hour.

```python
midfielders = passes["player.name"].isin(["Fabián Ruiz Peña", "Rodrigo Hernández Cascante"])
opening = passes["minute"].between(0, 14)

passes[midfielders & opening][["minute", "player.name", "outcome", "pass.length"]].head(6)
```

What you should see:

```text
     minute                 player.name   outcome  pass.length
45        1  Rodrigo Hernández Cascante  Complete    26.340273
159       3  Rodrigo Hernández Cascante  Complete    21.645323
220       5            Fabián Ruiz Peña  Complete    21.371477
227       5  Rodrigo Hernández Cascante  Complete    25.614449
246       5            Fabián Ruiz Peña  Complete    14.733974
253       5            Fabián Ruiz Peña  Complete    15.534800
```

`between(0, 14)` includes both ends, so it covers minutes 0 to 14.

### Step 5. Put them in order

**What and why.** What were the longest completed passes from open play? We leave out set pieces, then sort with the biggest first.

```python
set_pieces = passes["pass.type.name"].isin(["Goal Kick", "Free Kick", "Corner", "Throw-in", "Kick Off"])

longest = passes[completed & ~set_pieces].sort_values("pass.length", ascending=False)
longest[["minute", "team.name", "player.name", "pass.length"]].head(5)
```

What you should see:

```text
      minute team.name            player.name  pass.length
2436      62   England        Jordan Pickford    89.005394
2175      56   England            Kyle Walker    73.086525
596       16   England              Luke Shaw    70.776550
2882      77     Spain  Daniel Carvajal Ramos    66.575140
587       15   England            John Stones    65.766400
```

- `~set_pieces` keeps the passes that were not one of those five kinds.
- `sort_values` sorts, and `ascending=False` puts the biggest at the top.

### Now you try

1. Find the five **shortest** completed passes. What do you have to change?
2. How many England passes went `"Out"`?
3. How many passes did Spain play in the last ten minutes of normal time? (Try `between(80, 89)`.)

## Part 3: collect every goal of Euro 2024

### Step 1. Stack 51 matches

**What and why.** One match is one file, and the tournament had 51. A loop can open them all, keep the goals from each, and stack them into one table. This box takes about half a minute.

```python
matches = get("matches/55/282.json")

pieces = []
for match_id in matches["match_id"]:
    rows = get(f"events/{match_id}.json")
    is_goal = (rows["shot.outcome.name"] == "Goal") | (rows["type.name"] == "Own Goal For")
    keep = rows[is_goal & (rows["period"] < 5)]
    pieces.append(keep[["period", "minute", "second", "team.name", "player.name", "type.name"]])

goals = pd.concat(pieces, ignore_index=True)
goals.columns = ["period", "minute", "second", "team", "player", "type"]

print(len(goals), "goals in the events")
print(matches["home_score"].sum() + matches["away_score"].sum(), "goals in the scores")
```

What you should see:

```text
117 goals in the events
117 goals in the scores
```

**What each line does**

- The two lines in the middle are the filter from chapter 3. It keeps own goals and leaves out shootouts.
- `pieces` ends up as a list of 51 small tables.
- `pd.concat` stacks them on top of each other.
- `goals.columns = [...]` gives the columns shorter names.

The two totals agree, so nothing has been lost on the way. Do this check every time you stack files. If one had failed, the table would only have been a little shorter.

### Step 2. See who scored

```python
goals["player"].value_counts(dropna=False).head(12)
```

What you should see:

```text
player
NaN                          10
Georges Mikautadze            3
Daniel Olmo Carvajal          3
Harry Kane                    3
Cody Mathès Gakpo             3
Ivan Schranz                  3
Jamal Musiala                 3
Niclas Füllkrug               2
Nicholas Williams Arthuer     2
Răzvan Gabriel Marin          2
Kai Havertz                   2
Florian Wirtz                 2
```

Ten goals have no player. Those are the own goals. `Own Goal For` belongs to a team, and nobody on that team scored it.

The names are full legal names. You can't put "Daniel Olmo Carvajal" on a chart when everyone calls him Dani Olmo.

### Step 3. Build a list of short names

**What and why.** The line-up files have a nickname column. We collect the nicknames into a **dictionary**, which is a list of pairs: look up the first thing, get the second.

```python
known_as = {}
for match_id in matches["match_id"]:
    for team in get_raw(f"lineups/{match_id}.json"):
        for person in team["lineup"]:
            if person["player_nickname"]:
                known_as[person["player_name"]] = person["player_nickname"]

for name in ["Jorge Luiz Frello Filho", "Daniel Olmo Carvajal", "Khvicha Kvaratskhelia", "Randal Kolo Muani"]:
    print(name, "->", known_as[name])
```

What you should see:

```text
Jorge Luiz Frello Filho -> Jorginho
Daniel Olmo Carvajal -> Daniel Olmo
Khvicha Kvaratskhelia -> Kvara
Randal Kolo Muani -> Randal Kolo
```

- `{}` is an empty dictionary.
- Three loops, one inside the other: each match, each team, each person.
- `known_as[full name] = nickname` stores one pair.

Mostly good. Jorge Luiz Frello Filho is Jorginho, and now a reader will know that.

Two are worse than what we started with. "Kvara" looks odd in a chart next to full names, and Randal Kolo Muani has lost half of his surname.

### Step 4. Mend the bad ones by hand

**What and why.** Automatic cleaning nearly always leaves a few like this, and no clever code will spot them. Print the list, read it, and fix them in your code, where you and everyone else can see what you changed.

```python
known_as["Khvicha Kvaratskhelia"] = "Khvicha Kvaratskhelia"
known_as["Randal Kolo Muani"] = "Randal Kolo Muani"
known_as["Daniel Olmo Carvajal"] = "Dani Olmo"

goals["name"] = goals["player"].map(known_as).fillna(goals["player"]).fillna("Own goal")
goals["name"].value_counts().head(8)
```

What you should see:

```text
name
Own goal              10
Georges Mikautadze     3
Dani Olmo              3
Harry Kane             3
Cody Gakpo             3
Ivan Schranz           3
Jamal Musiala          3
Niclas Füllkrug        2
```

Read the line that makes `name` from left to right:

- `map(known_as)` looks each player up in the dictionary. Anyone without a nickname comes back empty.
- The first `fillna` puts their full name in.
- The second deals with the own goals, which have no name at all.

Six players finished level on three goals.

### Step 5. Put the goals in order, the wrong way

**What and why.** The obvious way is to sort by minute. Let's do that and look at the middle of the list.

```python
goals.sort_values(["minute", "second"]).iloc[46:53][["period", "minute", "second", "name", "team"]]
```

What you should see:

```text
     period  minute  second              name         team
82        1      38      10             Rodri        Spain
4         1      44      42  Michel Aebischer  Switzerland
93        2      45      27      Ruben Vargas  Switzerland
113       1      45      35       Kai Havertz      Germany
53        2      46       9     Nico Williams        Spain
63        2      46      12        Cody Gakpo  Netherlands
12        1      46      54   Daniel Carvajal        Spain
```

Look at the `period` column. Ruben Vargas scored 27 seconds into a **second half**, and he has landed in between goals from first halves.

That is because the clock starts again at 45:00 after the break. The minutes 45, 46, 47 and so on happen twice in every match.

### Step 6. Put them in order, the right way

```python
goals = goals.sort_values(["period", "minute", "second"]).reset_index(drop=True)
goals.iloc[46:54][["period", "minute", "second", "name", "team"]]
```

What you should see:

```text
    period  minute  second                name         team
46       1      38      10               Rodri        Spain
47       1      44      42    Michel Aebischer  Switzerland
48       1      45      35         Kai Havertz      Germany
49       1      46      54     Daniel Carvajal        Spain
50       1      48      20  Georges Mikautadze      Georgia
51       2      45      27        Ruben Vargas  Switzerland
52       2      46       9       Nico Williams        Spain
53       2      46      12          Cody Gakpo  Netherlands
```

`sort_values` takes a list. It sorts by the first column, then uses the second to settle ties, and so on. So sort by `period` first, every time you put events in order.

### Now you try

1. List every goal by Spain in order. Use one filter on the sorted table.
2. Which team got the most own goals from its opponents? (Filter on `type` first, then count `team`.)

## Part 4: draw the goals on the clock

### Step 1. Mark the added time

**What and why.** Added time is the interesting part. In a first half it is anything from 45:00 on. In a second half it is anything from 90:00 on.

```python
first_added = (goals["period"] == 1) & (goals["minute"] >= 45)
second_added = (goals["period"] == 2) & (goals["minute"] >= 90)
goals["added"] = first_added | second_added

print("First-half added time: ", first_added.sum())
print("Second-half added time:", second_added.sum())
goals[second_added][["minute", "second", "name", "team"]]
```

What you should see:

```text
First-half added time:  3
Second-half added time: 13
     minute  second                 name         team
102      90       0        Ollie Watkins      England
103      91       6      Niclas Füllkrug      Germany
104      91      11  Francisco Conceição     Portugal
105      92      32             Emre Can      Germany
106      92      40         Breel Embolo  Switzerland
107      92      42        Donyell Malen  Netherlands
108      93      45           Cenk Tosun       Turkey
109      94      23        Klaus Gjasula      Albania
110      94      33      Jude Bellingham      England
111      94      59           Luka Jović       Serbia
112      96      29     Kerem Aktürkoglu       Turkey
113      97      21      Mattia Zaccagni        Italy
114      99      33        Kevin Csoboth      Hungary
```

Thirteen of the 117 goals, one in nine, came in added time at the end of the second half. The first of them, by Ollie Watkins, was so close to the mark that some reports call it the 90th minute.

### Step 2. Work out where each dot goes

**What and why.** Each goal will be a dot. How far across it goes depends on how long that half had been going. How high it goes depends on which half it was. And goals in the same minute have to sit on top of each other, or they would hide.

```python
clock_start = {1: 0, 2: 45, 3: 90, 4: 90}
row_height = {1: 2, 2: 1, 3: 0, 4: 0}

goals["into_half"] = goals["minute"] - goals["period"].map(clock_start)
goals["row"] = goals["period"].map(row_height)
goals["stack"] = goals.groupby(["row", "into_half"]).cumcount()

goals[["period", "minute", "into_half", "row", "stack", "name"]].tail(6)
```

What you should see:

```text
     period  minute  into_half  row  stack              name
111       2      94         49    1      2        Luka Jović
112       2      96         51    1      0  Kerem Aktürkoglu
113       2      97         52    1      0   Mattia Zaccagni
114       2      99         54    1      0     Kevin Csoboth
115       3      90          0    0      0        Harry Kane
116       4     118         28    0      0      Mikel Merino
```

**What each line does**

- `clock_start` and `row_height` are two small dictionaries. Period 2 starts at 45 on the clock and goes on row 1.
- Both halves of extra time share the bottom row, counted from the 90th minute.
- `into_half` is the minute, less the minute that period started from.
- `groupby(...).cumcount()` numbers the goals that share a row and a minute: 0, 1, 2. That is how high up its pile each dot sits. [Chapter 6](../06-setting-up/chapter.md) is all about `groupby`.

### Step 3. Just the dots

```python
fig, ax = new_chart("One Euro 2024 goal in nine came in second-half added time",
                    "All 117 goals by the minute they were scored. Shootouts left out", width=10, height=6.2)
ax.set_position([0.125, 0.205, 0.845, 0.615])
ax.scatter(goals["into_half"], goals["row"] + goals["stack"] * 0.15, s=95, color=BLUE_SOFT,
           edgecolor=BLUE, linewidth=1.3, zorder=3)
```

![Blue dots in three rows, one row for each half and one for extra time, with no names on the rows and a plain scale of numbers](../../images/ch05-step-dots.png)

- Across is `into_half`. Up is the row, plus a small lift of 0.15 for each goal already in the pile.
- `ax.set_position` leaves room on the left for the names of the rows.

All 117 are there. Now the reader needs to know what the rows are, and which dots are in added time.

### Step 4. The finished chart

```python
fig, ax = new_chart("One Euro 2024 goal in nine came in second-half added time",
                    "All 117 goals by the minute they were scored. Shootouts left out", width=10, height=6.2)
ax.set_position([0.125, 0.205, 0.845, 0.615])

for added, soft, strong, words in [(False, BLUE_SOFT, BLUE, "Normal or extra time"),
                                   (True, ORANGE_SOFT, ORANGE, "Added time")]:
    part = goals[goals["added"] == added]
    ax.scatter(part["into_half"], part["row"] + part["stack"] * 0.15, s=95, color=soft,
               edgecolor=strong, linewidth=1.3, label=words, zorder=3)

for row in [0, 1, 2]:
    ax.axhline(row - 0.1, color=LINE, linewidth=1)
ax.axvline(44.5, ymin=0.31, color=GREY, linewidth=1, linestyle=":")

ax.text(54.9, 1.0, "Csoboth", va="center", fontsize=10, color=GREY)

ax.set_yticks([2.05, 1.05, 0.05], ["First half", "Second half", "Extra time"])
ax.set_xticks([0, 15, 30, 45], ["Kick-off", "15 min", "30 min", "45 min"])
ax.set_xlim(-1.5, 60)
ax.set_ylim(-0.25, 2.95)
ax.tick_params(length=0)
for side in ["left", "bottom"]:
    ax.spines[side].set_visible(False)
ax.legend(loc="upper right", bbox_to_anchor=(1, 0.24), frameon=False)
add_credit(fig)
```

![Every goal of Euro 2024 as a dot, in rows for first half, second half and extra time. Goals in added time are orange, and the one furthest right is labelled Csoboth](../../images/ch05-step-clock.png)

**What the new lines do**

- The first loop goes round twice, once for ordinary goals in blue and once for added time in orange. `label=words` puts each one in the legend.
- `ax.axhline` draws a line right across, one under each row. `ax.axvline` draws one from top to bottom, dotted, where 45 minutes are up.
- `ax.set_yticks` and `ax.set_xticks` put words on the scales in place of numbers.
- `ax.set_xlim` and `ax.set_ylim` set the edges, so that no dot is cut off.
- `bbox_to_anchor` puts the legend in the empty corner.

### How to read it

Each dot is a goal, placed by how long that half had been going. Orange dots are in added time. The one furthest right is Kevin Csoboth's winner for Hungary against Scotland, almost ten minutes past the 90.

The first half has 51 goals and the second has 64. Three of the first-half goals were in added time, against 13 in the second.

Before you decide that teams fall apart at the end, think about what else could be going on. The added time at the end of a match is usually longer than at half-time, so there are more minutes to score in. The chart shows when the goals came. Why they came then is another job, and [chapter 9](../09-insight/chapter.md) is where we start on it.

### Now you try

1. Colour the own goals instead of the added-time goals. (Make a column `goals["own"] = goals["type"] == "Own Goal For"` and use it in the loop. Change the title and the labels to match.)
2. Change `55/282` to `72/107` for the 2023 Women's World Cup, in part 3, step 1. It has 64 matches, so give it a minute. Which numbers in the title have to change?

## If something looks wrong

| What you see | What happened | The fix |
|---|---|---|
| A very long number when you add up a column | The column is text, and the pieces were joined | Take out the commas, then `pd.to_numeric` |
| `ValueError: Unable to parse string` | There is still a letter, comma or space in there | Print the column and look for the odd one |
| A repeat that won't go away | Two spellings of the same thing | Tidy the text first, then drop the repeats |
| `ValueError: The truth value of a Series is ambiguous` | You wrote `and` or `or` between two conditions | Use `&` for "and", or the upright line for "or", with each condition in brackets |
| All your passes are failures | You dropped the rows with an empty outcome | Fill the gap with `"Complete"` instead |
| Goals in a strange order | You sorted by minute only | Sort by `period` first |
| `KeyError` with a player's name | There is no nickname for that player | `known_as.get(name, name)` gives the full name back |

Work on a copy and keep the original. Clean in code, one small step at a time, and look at the table after each step. Check the total against something you trust. It feels slow at first. Then one day it saves you from posting a chart that's wrong.

## Practise it

1. Copy a table from something you know, a five-a-side league or your own fantasy team, and type it in with three mistakes. Give it to a friend to clean, or clean it yourself tomorrow.
2. Open another match from Euro 2024 and work out what share of each team's passes were completed.
3. Pick a team and list its goals at the tournament with the scorers' short names. Check the total against the scores.

## The notebooks

1. **[Lesson](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/05-cleaning/lesson.ipynb).** A messy sheet, a real final, then every goal of a tournament.
2. **[Test](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/05-cleaning/test.ipynb).** Eight exercises, ending with a chart of Women's Euro 2025.
3. **[Answers](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/05-cleaning/answers.ipynb).** With the reasoning.

Before this: [chapter 4](../04-reading-data/chapter.md). Next: [chapter 6](../06-setting-up/chapter.md).

---

Data: [StatsBomb open data](https://github.com/statsbomb/open-data).

<img src="../../assets/statsbomb-logo.png" alt="Hudl StatsBomb" width="180">
