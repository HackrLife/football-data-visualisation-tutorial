# How to get free football data in Python with StatsBomb

Chapter 3 of 33 in the free [football data course](../../README.md). You can also [read it on barcafutbol.com](https://www.barcafutbol.com/analytics-course-3-getting-data/).

[![Open the lesson in Colab](https://img.shields.io/badge/Open%20in%20Colab-Lesson-F47230?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/03-getting-data/lesson.ipynb)
[![Open the test in Colab](https://img.shields.io/badge/Open%20in%20Colab-Test-257DE0?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/03-getting-data/test.ipynb)
[![Open the answers in Colab](https://img.shields.io/badge/Open%20in%20Colab-Answers-00B894?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/03-getting-data/answers.ipynb)

Germany beat Scotland 5-1 in the opening match of Euro 2024. Ask the data for that match's goals in the obvious way and it gives you five, all German. Scotland's goal has vanished.

It is in there. You have to know where to look. On this page you'll get hold of real match data, open it, find that missing goal, and finish with this chart of ten tournaments:

![Bar chart of goals per match in ten tournaments, from 3.42 at Women's Euro 2025 to 2.19 at Copa América 2024](../../images/ch03-goals-per-match.png)

We'll do it in four parts:

1. [Open a simple file](#part-1-open-a-simple-file)
2. [Find a real match](#part-2-find-a-real-match) among thousands
3. [Check that you can trust it](#part-3-check-that-you-can-trust-it)
4. [Compare ten tournaments](#part-4-compare-ten-tournaments)

## Before you start

### How to follow along

You need Google Colab, a free page that runs Python in your browser. [Open an empty notebook](https://colab.research.google.com/#create=true), copy the first grey box from this page into it, and press the play button beside it. Then add a new box for the next piece of code. Go from top to bottom, because later boxes use what the earlier ones made.

If you'd rather not copy anything, press **Open in Colab** above. That notebook is this same page, with the code already in place.

### What you should know already

Variables, lists, loops and functions, all from [chapter 2](../02-colab-and-python/chapter.md).

### Where the data comes from

Plenty of websites show football numbers. Being able to read a page doesn't mean you may copy it into your own work, so look for a site's terms before you build anything on it.

We use one source of real data in this course, StatsBomb open data. Its terms are written down, and they allow what we want to do. In short:

- You can use it for research and out of interest in the game, and you can publish what you find.
- You name StatsBomb as the source and show their logo.
- You can't sell it, and you can't pass copies of the files around.
- They ask you to register your name and email on their [resource centre](https://statsbomb.com/resource-centre/).

That is my summary. The [agreement itself](https://github.com/statsbomb/open-data/blob/master/LICENSE.pdf) is what counts, so read it before you publish.

It is a slice of what they collect, chosen by them. You will find complete men's and women's World Cups and Euros, some full league seasons, and a lot of matches from Lionel Messi's years at Barcelona. You won't find last weekend's game. Check that the matches exist before you fall in love with an idea.

## Get the tools ready

**What and why.** We need **pandas** for tables, **requests** to fetch files from the web, and the course's own chart style.

```python
import urllib.request
import pandas as pd
import requests

COURSE = "https://raw.githubusercontent.com/HackrLife/football-data-visualisation-tutorial/main/"
urllib.request.urlretrieve(COURSE + "charts/course_style.py", "course_style.py")

print("Ready.")
```

What you should see:

```text
Ready.
```

`import pandas as pd` gives pandas a short nickname, `pd`, because you will type it a lot.

## Part 1: open a simple file

A **CSV** file is a table saved as plain text. CSV stands for "comma-separated values". Each line is a row, and commas mark where one column ends and the next begins.

### Step 1. Make a file to practise on

**What and why.** We write a small one ourselves, so that you can see exactly what is in it. It holds five matches of Riverside Rovers, a made-up club.

```python
text = """date,opponent,at_home,scored,conceded
2025-08-09,Hilltop,yes,2,1
2025-08-16,Docklands,no,0,0
2025-08-23,Old Mill,yes,1,1
2025-08-30,Station Road,yes,3,0
2025-09-06,Eastfield,no,1,2
"""

with open("rovers.csv", "w") as file:
    file.write(text)

print("Saved.")
```

What you should see:

```text
Saved.
```

**What each line does**

- Three quote marks let a piece of text run over several lines. The first line holds the column names.
- `open("rovers.csv", "w")` makes a file with that name. The `"w"` means "for writing".
- `file.write(text)` puts the text into it.

Click the folder picture on the left edge of Colab and you will see `rovers.csv`. It sits on the borrowed computer and disappears when the session ends.

### Step 2. Open it as a table

```python
rovers = pd.read_csv("rovers.csv")
rovers
```

What you should see:

```text
         date      opponent at_home  scored  conceded
0  2025-08-09       Hilltop     yes       2         1
1  2025-08-16     Docklands      no       0         0
2  2025-08-23      Old Mill     yes       1         1
3  2025-08-30  Station Road     yes       3         0
4  2025-09-06     Eastfield      no       1         2
```

One line, and it is a proper table. In pandas a table is called a **DataFrame**.

### Step 3. Ask it three questions

**What and why.** Do this every time you open something new. How big is it? What are the columns called? What kind of value is in each?

```python
print(rovers.shape)
print(list(rovers.columns))
print(rovers.dtypes)
```

What you should see:

```text
(5, 5)
['date', 'opponent', 'at_home', 'scored', 'conceded']
date        object
opponent    object
at_home     object
scored       int64
conceded     int64
dtype: object
```

- `shape` gives rows first, then columns: 5 matches, 5 columns.
- `columns` is the list of names. You need to spell them exactly as they appear here.
- `dtypes` is the kind of value. `int64` means whole numbers and `object` means text.

Look at `date`. pandas has read it as text, so it doesn't know that these are days in a calendar.

### Step 4. Tell it which column holds dates

```python
rovers = pd.read_csv("rovers.csv", parse_dates=["date"])
rovers["date"].dt.day_name()
```

What you should see:

```text
0    Saturday
1    Saturday
2    Saturday
3    Saturday
4    Saturday
```

**What each line does**

- `parse_dates=["date"]` opens the file again and reads that column as dates.
- `rovers["date"]` picks out one column. Put its name, in quote marks, inside square brackets.
- `.dt.day_name()` asks each date which day of the week it was. All Saturdays. You couldn't have asked that of plain text.

### Now you try

1. Add a sixth match to the text in step 1. Run that box, then the `read_csv` box. Did the table grow?
2. In the text, change every comma in the first line to a semicolon and run both boxes. The table comes out in a mess. Some countries' files use semicolons all the way through, and for those you write `pd.read_csv("rovers.csv", sep=";")`. Put the commas back afterwards.
3. Show only the `scored` column, then try `rovers["scored"].sum()`.

## Part 2: find a real match

StatsBomb's free data is a set of files on a website. Think of them as a set of drawers. You can't go straight to the match you want. You open one drawer to find the number of the next.

![Three steps: the competitions file gives 55 and 282, the matches file gives 3943043, the events file gives 3,304 rows](../../images/ch03-drawers.png)

We're looking for the final of Euro 2024.

### Step 1. Write a function that opens a drawer

**What and why.** We'll fetch a lot of files, always in the same way, so it's worth saving the recipe.

```python
DATA = "https://raw.githubusercontent.com/statsbomb/open-data/master/data/"

def get(path):
    answer = requests.get(DATA + path)
    answer.raise_for_status()
    return pd.json_normalize(answer.json())

print("The function is ready.")
```

What you should see:

```text
The function is ready.
```

**What each line does**

- `DATA` is the start of every address. Only the end changes.
- `requests.get` fetches a web address, as your browser does.
- `raise_for_status` stops with an error if the address is wrong, so we never carry on with half a file.
- `pd.json_normalize` turns the file into a table.

That last one needs a word. These files aren't CSV. They are **JSON**, a format that allows boxes inside boxes. Here is part of a match, cut down:

```text
{
  "match_date": "2024-07-14",
  "home_score": 2,
  "home_team": {
    "home_team_name": "Spain",
    "country": { "name": "Spain" }
  }
}
```

The home team isn't a single value. It is a box with more values in it. `json_normalize` flattens all of that into ordinary columns.

### Step 2. Open the first drawer

**What and why.** The first file lists every competition and season you can have.

```python
competitions = get("competitions.json")
competitions[["competition_id", "season_id", "competition_name", "season_name"]].head(8)
```

What you should see:

```text
   competition_id  season_id        competition_name season_name
0               9        281           1. Bundesliga   2023/2024
1               9         27           1. Bundesliga   2015/2016
2            1267        107  African Cup of Nations        2023
3              16          4        Champions League   2018/2019
4              16          1        Champions League   2017/2018
5              16          2        Champions League   2016/2017
6              16         27        Champions League   2015/2016
7              16         26        Champions League   2014/2015
```

- Two pairs of square brackets pick out several columns.
- `.head(8)` shows the first eight rows.

### Step 3. Keep only the rows you want

**What and why.** We want the Euros. So we ask every row whether its name matches, and keep the ones that say yes.

```python
euros = competitions[competitions["competition_name"] == "UEFA Euro"]
euros[["competition_id", "season_id", "season_name"]]
```

What you should see:

```text
    competition_id  season_id season_name
73              55        282        2024
74              55         43        2020
```

Read the first line from the inside out:

- `competitions["competition_name"] == "UEFA Euro"` asks each row the question and gets back True or False.
- The outer `competitions[...]` keeps the rows that said True.

This is called **filtering**. You will use it more than any other move in the course.

Euro 2024 is competition 55, season 282. Those two numbers are the address of its matches.

### Step 4. Open the second drawer and find the final

```python
matches = get("matches/55/282.json")
print(matches.shape)

final = matches[matches["competition_stage.name"] == "Final"]
final[["match_id", "match_date", "home_team.home_team_name", "away_team.away_team_name", "home_score", "away_score"]]
```

What you should see:

```text
(51, 42)
    match_id  match_date home_team.home_team_name away_team.away_team_name  home_score  away_score
22   3943043  2024-07-14                    Spain                  England           2           1
```

- There were 51 matches, which is right for a Euro with 24 teams.
- The second part is the same filter as before, on another column.
- The dots in names like `home_team.home_team_name` come from flattening: "the name, inside the home team box".

Spain 2, England 1, on 14 July 2024. The `match_id` is 3943043, and that opens the last drawer.

### Step 5. Open the match

**What and why.** This is the file with everything that happened on the pitch, one row for each event.

```python
events = get("events/3943043.json")
print(f"{len(events):,} rows and {len(events.columns)} columns")

events[["minute", "team.name", "player.name", "type.name"]].iloc[100:108]
```

What you should see:

```text
3,304 rows and 117 columns
     minute team.name                   player.name      type.name
100       2     Spain           Unai Simón Mendibil           Pass
101       2     Spain  Robin Aime Robert Le Normand  Ball Receipt*
102       2     Spain  Robin Aime Robert Le Normand          Carry
103       2     Spain  Robin Aime Robert Le Normand           Pass
104       2     Spain         Daniel Carvajal Ramos  Ball Receipt*
105       2     Spain         Daniel Carvajal Ramos          Carry
106       2     Spain         Daniel Carvajal Ramos           Pass
107       2     Spain  Robin Aime Robert Le Normand  Ball Receipt*
```

- `:,` inside the f-string puts a comma in big numbers.
- `iloc[100:108]` shows rows 100 to 107. Python stops just before the second number.

There are more than a hundred columns because every kind of event brings its own. A shot needs a column for how it ended, and that column is empty for all the passes. [Chapter 4](../04-reading-data/chapter.md) goes through the ones that matter.

### Now you try

1. Which matches did Scotland play? Try `matches[matches["home_team.home_team_name"] == "Scotland"]`, then the same with `away_team.away_team_name`.
2. Change the filter in step 3 from `"UEFA Euro"` to `"La Liga"`. How many seasons are there?
3. Count the kinds of event in the final with `events["type.name"].value_counts()`.

## Part 3: check that you can trust it

When a file opens and the table looks right, it is tempting to start drawing. First test it against something you already know. For a match, that is the score.

### Step 1. Count the goals in the final

**What and why.** We know it finished 2-1. Goals are shots whose outcome says "Goal", so we filter for those.

```python
def goals_in(match_id):
    rows = get(f"events/{match_id}.json")
    scored = rows[rows["shot.outcome.name"] == "Goal"]
    return scored[["period", "minute", "team.name", "player.name"]]

goals_in(3943043)
```

What you should see:

```text
      period  minute team.name                player.name
1764       2      46     Spain  Nicholas Williams Arthuer
2701       2      72   England                Cole Palmer
3211       2      85     Spain     Mikel Oyarzabal Ugarte
```

- `f"events/{match_id}.json"` puts the match number into the address, so the function works for any match.
- The last line of the function hands back four columns.

Two for Spain and one for England. It matches.

The minutes may look one too low. Mikel Oyarzabal's winner is usually given as the 86th minute, and here it says 85. StatsBomb counts minutes that have been completed, so anything between 85:00 and 85:59 is minute 85. Football reports count the minute being played. Add one and they agree.

### Step 2. Try the match with the missing goal

```python
goals_in(3930158)
```

What you should see:

```text
      period  minute team.name      player.name
449        1       9   Germany    Florian Wirtz
878        1      18   Germany    Jamal Musiala
1652       1      45   Germany      Kai Havertz
2559       2      67   Germany  Niclas Füllkrug
3367       2      92   Germany         Emre Can
```

Five goals, all Germany's. Scotland's isn't there.

Nothing is broken. Antonio Rüdiger scored it, for the wrong team. An own goal isn't a shot by Scotland, so StatsBomb gives it an event of its own, called `Own Goal For`. If you count only shots, you lose every own goal. There were ten of them at Euro 2024.

### Step 3. Try a match with a shootout

**What and why.** There is a trap in the other direction as well. The 2022 World Cup final finished 3-3.

```python
world_cup_final = goals_in(3869685)
world_cup_final.groupby("team.name").size()
```

What you should see:

```text
team.name
Argentina    7
France       5
```

`groupby("team.name").size()` sorts the rows into one pile for each team and counts each pile.

It says 7 and 5. The penalty shootout is in there, because each kick is recorded as a shot. The `period` column is the way out. 1 and 2 are the halves, 3 and 4 are extra time, and 5 is the shootout.

### Step 4. Write a counter that gets it right

**What and why.** We put both lessons into one function. It keeps own goals and drops the shootout.

```python
def real_goals(match_id):
    rows = get(f"events/{match_id}.json")
    is_goal = (rows["shot.outcome.name"] == "Goal") | (rows["type.name"] == "Own Goal For")
    scored = rows[is_goal & (rows["period"] < 5)]
    return scored.groupby("team.name").size()

print(real_goals(3930158))
print()
print(real_goals(3869685))
```

What you should see:

```text
team.name
Germany     5
Scotland    1
dtype: int64

team.name
Argentina    3
France       3
dtype: int64
```

**What the new lines do**

- `|` means "or". A row counts if it is a goal from a shot, or an own goal.
- `&` means "and". It must also have happened before period 5.
- Each condition sits in its own round brackets. Leave them out and Python joins the pieces up in the wrong order.

5-1 and 3-3. Both scores are right.

The data was right both times. The question we asked it was a little careless. You catch that by checking against the score, and nothing else on the screen will warn you.

### Now you try

1. Portugal beat Slovenia on penalties at Euro 2024 after a 0-0 draw. Find that match in `matches`, and run both `goals_in` and `real_goals` on its `match_id`. What should each one show? (An empty answer that says `Series([])` means no goals.)
2. Pick any other match from the tournament, look up its score, and check it with `real_goals`.

## Part 4: compare ten tournaments

Once you can open one tournament you can open ten. Which had the most goals per match?

### Step 1. List the ten

**What and why.** Each line holds a name, a competition number, a season number, and whether it was a women's or men's tournament. All the numbers came from the `competitions` table.

```python
tournaments = [
    ("Women's World Cup 2019", 72, 30, "Women"),
    ("Women's World Cup 2023", 72, 107, "Women"),
    ("Women's Euro 2022", 53, 106, "Women"),
    ("Women's Euro 2025", 53, 315, "Women"),
    ("World Cup 2018", 43, 3, "Men"),
    ("World Cup 2022", 43, 106, "Men"),
    ("Euro 2020", 55, 43, "Men"),
    ("Euro 2024", 55, 282, "Men"),
    ("Copa América 2024", 223, 282, "Men"),
    ("Africa Cup of Nations 2023", 1267, 107, "Men"),
]
print(len(tournaments), "tournaments")
```

What you should see:

```text
10 tournaments
```

### Step 2. Go round the loop

**What and why.** We don't need the events this time. The list of matches already has every score, so one small file for each tournament is enough.

```python
rows = []
for name, competition, season, group in tournaments:
    games = get(f"matches/{competition}/{season}.json")
    goals = games["home_score"].sum() + games["away_score"].sum()
    rows.append([name, group, len(games), goals, goals / len(games)])

table = pd.DataFrame(rows, columns=["tournament", "group", "matches", "goals", "per_match"])
table = table.sort_values("per_match", ascending=False)
table.round(2)
```

What you should see:

```text
                   tournament  group  matches  goals  per_match
3           Women's Euro 2025  Women       31    106       3.42
2           Women's Euro 2022  Women       31     95       3.06
0      Women's World Cup 2019  Women       52    146       2.81
6                   Euro 2020    Men       51    142       2.78
5              World Cup 2022    Men       64    172       2.69
4              World Cup 2018    Men       64    169       2.64
1      Women's World Cup 2023  Women       64    164       2.56
7                   Euro 2024    Men       51    117       2.29
9  Africa Cup of Nations 2023    Men       52    119       2.29
8           Copa América 2024    Men       32     70       2.19
```

**What each line does**

- The `for` line takes one tournament at a time and gives its four pieces a name each.
- `goals` adds up the home goals and the away goals.
- `rows.append([...])` puts one finished row at the end of the list.
- `pd.DataFrame(rows, columns=[...])` turns the list into a table.
- `sort_values(..., ascending=False)` puts the biggest first.

### Step 3. Draw it

```python
from course_style import new_chart, add_credit, BLUE, BLUE_SOFT, ORANGE, ORANGE_SOFT

fig, ax = new_chart("Women's Euro 2025 had the most goals per match",
                    "Ten international tournaments, extra time included, shootouts left out",
                    width=9, height=6.6)

for group, strong, soft in [("Women", ORANGE, ORANGE_SOFT), ("Men", BLUE, BLUE_SOFT)]:
    ax.barh(table["tournament"], table["per_match"].where(table["group"] == group),
            height=0.62, color=soft, edgecolor=strong, label=group)

for row, number in enumerate(table["per_match"]):
    ax.text(number + 0.04, row, f"{number:.2f}", va="center")

ax.invert_yaxis()
ax.set_xticks([])
ax.spines["bottom"].set_visible(False)
ax.tick_params(length=0)
ax.set_position([0.26, 0.155, 0.68, 0.655])
ax.legend(loc="lower right", frameon=False)
add_credit(fig)
```

![Bar chart of goals per match. Women's Euro 2025 is top with 3.42 and Copa América 2024 is bottom with 2.19. Women's tournaments are orange and men's are blue](../../images/ch03-step-tournaments.png)

**What the new lines do**

- The first loop draws the bars twice, once in orange for the women's tournaments and once in blue for the men's.
- `.where(...)` keeps the numbers for one group and blanks out the rest. That is how each group gets its own colour.
- `label=group` gives each colour a name, and `ax.legend` shows the names in a corner.

The rest is the same tidying you did in chapter 2.

### Step 4. Doubt it a little

**What and why.** The top three are all women's tournaments. It would be easy to write "women's football has more goals" and move on. But Women's Euro 2025 had only 31 matches, so a few big scores can move the average a lot. Here are its biggest.

```python
games = get("matches/53/315.json")
games["goals"] = games["home_score"] + games["away_score"]
games.sort_values("goals", ascending=False)[
    ["home_team.home_team_name", "away_team.away_team_name", "home_score", "away_score", "goals"]].head(5)
```

What you should see:

```text
   home_team.home_team_name away_team.away_team_name  home_score  away_score  goals
23            Spain Women's          Belgium Women's           6           2      8
11          England Women's                  Wales W           6           1      7
0            Norway Women's          Iceland Women's           4           3      7
12      Netherlands Women's           France Women's           2           5      7
13           Poland Women's          Denmark Women's           3           2      5
```

`games["goals"] = ...` makes a new column, one total for each match.

Four matches with seven goals or more. How much of the lead is down to them? To find out fairly, take the four highest-scoring matches away from **every** tournament and compare again. Doing it to one and not the others would be cheating.

```python
def without_top_four(competition, season):
    games = get(f"matches/{competition}/{season}.json")
    goals = games["home_score"] + games["away_score"]
    return goals.sort_values(ascending=False).iloc[4:].mean()

for name, competition, season, group in tournaments:
    print(f"{name}: {without_top_four(competition, season):.2f}")
```

What you should see:

```text
Women's World Cup 2019: 2.42
Women's World Cup 2023: 2.25
Women's Euro 2022: 2.63
Women's Euro 2025: 2.85
World Cup 2018: 2.37
World Cup 2022: 2.40
Euro 2020: 2.49
Euro 2024: 2.06
Copa América 2024: 1.82
Africa Cup of Nations 2023: 2.06
```

- `iloc[4:]` means "from row 4 to the end". Python counts from 0, so rows 0 to 3, the four biggest, are left out.
- `mean()` is the average of what's left.

Women's Euro 2025 drops from 3.42 to 2.85, the biggest fall of the ten. It is still first, though by less: 0.22 ahead of the next one, where it was about 0.35 ahead before.

### How to read it

The title holds, and we can say a bit more: "Women's Euro 2025 had 3.42 goals a match, the most of these ten, with some help from four very high-scoring games".

What we can't say is that women's tournaments always have more goals. Women's World Cup 2023 is below both men's World Cups on the chart. Ten tournaments won't settle that question. We come back to small samples in [chapter 9](../09-insight/chapter.md).

Be careful with extra time too. A match that goes to 120 minutes has longer to produce a goal, and a league has no extra time at all. So don't put these numbers next to a league's without saying so.

### Now you try

1. In `without_top_four`, change the 4 to 1 so that only the single biggest score goes. Which tournament changes most, and which match was it? (Try 2019.)
2. Change the chart to show only the four women's tournaments. (Start with `table = table[table["group"] == "Women"]`.) Does the title still hold?

## Keep a copy of your table

`index=False` leaves out the row numbers.

```python
table.to_csv("goals_per_match.csv", index=False)
print("Saved.")
```

What you should see:

```text
Saved.
```

Find the file in the folder panel on the left, and download it from there. Keep files like this for your own work. StatsBomb's agreement doesn't allow you to pass their data on, so don't upload their files anywhere public. If someone wants to repeat your chart, give them your code and a link to the [original files](https://github.com/statsbomb/open-data).

## A shortcut you will see elsewhere

StatsBomb also publishes a small Python library, `statsbombpy`, that does the fetching for you. You'll meet it in other people's notebooks. This is how it looks, if you want to try it:

```python
%pip install -q statsbombpy==1.22.0

from statsbombpy import sb
euro_matches = sb.matches(competition_id=55, season_id=282)
euro_matches[["match_date", "home_team", "away_team", "home_score", "away_score"]].head()
```

It prints a reminder that you are using the free data without a login, which is fine. The column names are shorter, so code written for one way won't run on the other without changes. In this course we use our own `get`, since it leaves nothing hidden.

## If something looks wrong

| What you see | What happened | The fix |
|---|---|---|
| `NameError: name 'get' is not defined` | The box that makes `get` hasn't run | Run part 2, step 1 |
| `HTTPError: 404` | The address is wrong, usually a wrong number | Read the numbers off the `competitions` table again |
| `KeyError: 'home_team_name'` | The column name isn't complete | Print `list(matches.columns)` and copy the name from there |
| A table with no rows | Nothing matched your filter | Check the spelling and the capitals. `"Uefa Euro"` isn't `"UEFA Euro"` |
| Everything lands in one column | The file uses semicolons | `pd.read_csv("file.csv", sep=";")` |
| `FileNotFoundError: 'rovers.csv'` | Colab restarted and the file went with it | Run part 1, step 1 again |
| Too many goals in a match | The shootout is in there | Keep only `period` below 5 |

## Practise it

1. Pick a tournament from the `competitions` table that isn't in our ten. Add it to the list and run part 4 again.
2. Find the match with the most goals in it. Check its score with `real_goals`.
3. Write one sentence about your chart that a friend could check, and one that you would like to be true but can't prove from it.

## The notebooks

1. **[Lesson](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/03-getting-data/lesson.ipynb).** Open a small file, find a real final, check the score, compare ten tournaments.
2. **[Test](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/03-getting-data/test.ipynb).** Eight exercises, mostly on Women's Euro 2025.
3. **[Answers](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/03-getting-data/answers.ipynb).** With the reasoning.

Before this: [chapter 2](../02-colab-and-python/chapter.md). Next: [chapter 4](../04-reading-data/chapter.md).

---

Data: [StatsBomb open data](https://github.com/statsbomb/open-data).

<img src="../../assets/statsbomb-logo.png" alt="Hudl StatsBomb" width="180">
