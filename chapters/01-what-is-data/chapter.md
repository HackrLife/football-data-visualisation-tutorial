# How football data works: a World Cup final goal in 13 rows

Chapter 1 of 33 in the free [football data course](../../README.md). You can also [read it on barcafutbol.com](https://www.barcafutbol.com/analytics-course-1-what-is-data/).

[![Open the lesson in Colab](https://img.shields.io/badge/Open%20in%20Colab-Lesson-F47230?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/01-what-is-data/lesson.ipynb)
[![Open the test in Colab](https://img.shields.io/badge/Open%20in%20Colab-Test-257DE0?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/01-what-is-data/test.ipynb)
[![Open the answers in Colab](https://img.shields.io/badge/Open%20in%20Colab-Answers-00B894?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/01-what-is-data/answers.ipynb)

At 35 minutes and 12 seconds of the 2022 World Cup final, Nahuel Molina plays a pass from deep in Argentina's half. Ten seconds later Ángel Di María scores.

You can describe that goal in a sentence. You can show a clip of it. Or you can write it down as 13 rows in a table, and then a computer can draw it, count it and compare it with every other goal in the tournament.

![Six numbered actions on a pitch, from Nahuel Molina's pass to Ángel Di María's shot](../../images/ch01-di-maria-goal.png)

This chapter is about the third way. By the end you will have made that picture yourself, and you'll know what football data looks like, who writes it down, and what it leaves out. We get there in three parts:

1. [A table you could write on paper](#part-1-a-table-you-could-write-on-paper)
2. [One attack, one row for each action](#part-2-one-attack-one-row-for-each-action)
3. [The real goal, in 13 rows](#part-3-the-real-goal-in-13-rows)

## Before you start

**You need no coding for this chapter.** The grey boxes hold code that is already written. All you do is run them, and change a word or a number here and there. I'll tell you which one.

**How to follow along.** The boxes run in Google Colab, a free web page from Google. You need a free Google account and nothing else. There are two ways to do it:

- **The easy way.** Press **Open in Colab** at the top of this page. The notebook is this same page with every box in place. Click on a box and press the round play button on its left.
- **The typing way.** [Open an empty notebook](https://colab.research.google.com/#create=true), copy the first grey box into it, and press play. Then add a new box for the next one.

Either way, go from top to bottom, because later boxes use what earlier ones made. Google may warn you that it didn't write the notebook. That is normal for any notebook opened from GitHub, so choose **Run anyway**.

## Get the tools ready

**What and why.** This box fetches the course's drawing tools from the internet. It prints a line when it's done.

```python
import urllib.request
import pandas as pd

COURSE = "https://raw.githubusercontent.com/HackrLife/football-data-visualisation-tutorial/main/"
urllib.request.urlretrieve(COURSE + "charts/course_style.py", "course_style.py")
from course_style import draw_move

print("Ready. Go to the next box.")
```

What you should see:

```text
Ready. Go to the next box.
```

You don't have to understand any of that yet. If you're curious:

- `import` opens a box of tools that somebody has already written. `pandas` is the one for tables.
- `urlretrieve` downloads a small file from the course's page on GitHub.
- `draw_move` is a tool in that file. It draws an attack on a pitch, and we'll use it three times.
- `print` puts a message on the screen.

## Part 1: a table you could write on paper

Data is what somebody wrote down. Six friends play five-a-side on a Tuesday night, and one of them keeps notes on a phone: who played, for how long, who scored. Those notes are data.

### Step 1. Make the table

**What and why.** Nearly all the data in this course is a table, so let's look at a very small one. The players and numbers are made up.

```python
tuesday = pd.DataFrame({
    "player":  ["Amara", "Bilal", "Chen", "Dita", "Emeka", "Fran"],
    "team":    ["Bibs", "Bibs", "Bibs", "No bibs", "No bibs", "No bibs"],
    "minutes": [40, 40, 25, 40, 40, None],
    "goals":   [2, 0, 1, 3, 0, 1],
    "keeper":  [False, True, False, False, True, False],
})
tuesday
```

What you should see:

```text
  player     team  minutes  goals  keeper
0  Amara     Bibs     40.0      2   False
1  Bilal     Bibs     40.0      0    True
2   Chen     Bibs     25.0      1   False
3   Dita  No bibs     40.0      3   False
4  Emeka  No bibs     40.0      0    True
5   Fran  No bibs      NaN      1   False
```

**What each line does**

- `tuesday = ...` gives the table a name, so that we can ask for it again.
- `pd.DataFrame` means "make a table". DataFrame is the pandas word for one.
- Each line after that is a column. The word before the colon is its name, and the list after it goes down the page: Amara, Bilal, Chen and so on.
- `tuesday` on a line of its own means "show me".

### Step 2. Learn three words

![A table of five players with one row, one column and one value marked](../../images/ch01-row-column-value.png)

The picture shows the first five friends and leaves out the keeper column.

- A **row** is one thing. Here, each row is a player.
- A **column** is one fact, noted for everybody.
- A **value** is what you find where a row and a column cross. Dita's row crosses the goals column at 3.

The bold numbers on the far left of your table, 0 to 5, are row labels that Python adds. It starts counting at 0, which takes some getting used to.

When you open a table you have never seen before, ask what one row stands for. In a league table, a row is a club. In a fixture list, a row is a match. If you get this wrong, every sum you do afterwards is wrong too.

### Step 3. Look at the kinds of value

Your table has three kinds in it:

| Kind | Where it is | What you can do with it |
|---|---|---|
| Number | minutes, goals | Add it up, average it |
| Text | player, team | Count how often each one appears |
| True or false | keeper | Ask "how many were true?" |

Some values look like numbers and aren't really quantities. A shirt number is a label. If a team's shirt numbers average 12.4, you have learned nothing about the team.

### Step 4. Find the value that isn't there

Look at Fran's minutes. The table says `NaN`, which means "nothing was recorded". That is very different from 0. Fran scored, so Fran was clearly on the pitch. Nobody noted for how long.

The other minutes read `40.0` where we typed `40`. A column with a gap in it gets shown with decimals. The numbers haven't changed.

Football data is full of gaps. Mixing up "none" with "not recorded" is one of the easiest ways to publish something false.

### Step 5. Ask the table a question

**What and why.** This is the reason for writing things down neatly. Once they're in a table, you can ask. How many goals did each team score?

```python
tuesday.groupby("team")["goals"].sum()
```

What you should see:

```text
team
Bibs       3
No bibs    4
```

- `groupby("team")` makes two piles, Bibs and No bibs.
- `["goals"].sum()` adds up the goals in each pile.

No bibs won 4-3.

### Now you try

1. In the first table box, change Chen's goals from 1 to 4 and run it again. Then run the box that adds up the goals. Who wins now?
2. Suppose Fran remembers playing 30 minutes. Replace `None` with `30` and run the box. What happens to the decimals?

## Part 2: one attack, one row for each action

The Tuesday table tells you Amara scored twice. It can't tell you how. For that you need a row for every **event**, meaning every single thing that happened on the ball.

### Step 1. Write an attack down

**What and why.** Here is one made-up attack with a row for each action. The new thing is *where*. We give every spot on the pitch two numbers:

- `x` is how far along the pitch. 0 is your own goal line and 120 is the goal you're attacking.
- `y` is how far across. 0 is one touchline and 80 is the other.

Those are StatsBomb's numbers, so they'll be the same when we get to the real goal.

```python
made_up_move = pd.DataFrame(
    [
        ["12:01", "Bilal", "Pass",  12, 40, 38, 14],
        ["12:04", "Chen",  "Carry", 38, 14, 70, 12],
        ["12:09", "Chen",  "Pass",  70, 12, 96, 30],
        ["12:11", "Amara", "Pass",  96, 30, 106, 46],
        ["12:12", "Chen",  "Shot",  106, 46, 120, 38],
    ],
    columns=["clock", "player", "action", "x", "y", "end_x", "end_y"],
)
made_up_move
```

What you should see:

```text
   clock player action    x   y  end_x  end_y
0  12:01  Bilal   Pass   12  40     38     14
1  12:04   Chen  Carry   38  14     70     12
2  12:09   Chen   Pass   70  12     96     30
3  12:11  Amara   Pass   96  30    106     46
4  12:12   Chen   Shot  106  46    120     38
```

- This time we typed the table a row at a time, and put the column names at the end. It comes out the same.
- `x` and `y` are where the action started. `end_x` and `end_y` are where it finished.

Read it aloud, a row at a time. At 12:01 Bilal passed from 12 along and 40 across, which is right in front of goal, to 38 along and 14 across, out wide. A "carry" means running with the ball.

Every row answers the same four questions: when, who, what, where.

### Step 2. Draw it

**What and why.** Because the "where" is a pair of numbers, a computer can put it on a pitch.

```python
draw_move(made_up_move, "Chen starts it, Chen finishes it", "A made-up attack, five events", practice=True);
```

![A made-up attack on a pitch in five numbered actions. Bilal passes out wide, Chen runs and passes inside, Amara passes to Chen, and Chen shoots](../../images/ch01-step-move.png)

- `draw_move` is the drawing tool from the first box. We give it the table, a title and a smaller line for under the title.
- `practice=True` writes "Made-up practice data" at the bottom. Every chart in the course says where its numbers come from.

Put your finger on number 1 and follow the arrows. Each number is a row of the table.

### Now you try

1. In the table box, change where Chen shoots from. Type `95, 60` in place of `106, 46` in the last row. Run the table box and the drawing box again.
2. A gap opens up between Amara's pass and Chen's shot, because the pass still ends at `106, 46`. Fix Amara's row so that the pass reaches Chen.

You have just found and repaired an error in a dataset. A good deal of analysis is this.

## Part 3: the real goal, in 13 rows

Now the real thing. StatsBomb is a company that records football matches this way and sells the data to clubs. It also gives some of it away for free, and the 2022 World Cup final is in there.

### Step 1. Fetch the match

**What and why.** This box downloads the final from StatsBomb and makes a small tool, `get_move`, that picks out one attack. It's longer than the others and uses things we haven't covered. Run it and move on. By the end of [chapter 5](../05-cleaning/chapter.md) you'll be able to read it. It takes a few seconds.

```python
DATA = "https://raw.githubusercontent.com/statsbomb/open-data/master/data/"
final = pd.read_json(DATA + "events/3869685.json")
lineups = pd.read_json(DATA + "lineups/3869685.json")

short_name = {p["player_name"]: p["player_nickname"] or p["player_name"]
              for team in lineups["lineup"] for p in team}
short_name.update({"Alexis Mac Allister": "Alexis Mac Allister", "Randal Kolo Muani": "Randal Kolo Muani",
                   "Dayotchanculle Upamecano": "Dayot Upamecano", "Enzo Fernandez": "Enzo Fernández"})


def get_move(number):
    rows = []
    for _, event in final[final["possession"] == number].iterrows():
        if event["team"]["name"] != event["possession_team"]["name"] or not isinstance(event["location"], list):
            continue
        action = event["type"]["name"].replace("*", "")
        end = event[action.lower()]["end_location"] if action in ("Pass", "Carry", "Shot") else event["location"]
        rows.append([f"{event['minute']}:{event['second']:02d}", short_name[event["player"]["name"]], action,
                     *event["location"], *end[:2]])
    return pd.DataFrame(rows, columns=["clock", "player", "action", "x", "y", "end_x", "end_y"])


print(f"The whole match, shootout included, is {len(final):,} rows.")
```

What you should see:

```text
The whole match, shootout included, is 4,407 rows.
```

**What it does, in four lines of English**

- The first part downloads two files: everything that happened in the match, and the list of players.
- `short_name` swaps full legal names for the ones you know. Lionel Messi is "Lionel Andrés Messi Cuccittini" in the file.
- `get_move(52)` will mean "give me spell of possession number 52". StatsBomb numbers every spell a team has the ball.
- The last line counts the rows.

### Step 2. See what kinds of row there are

**What and why.** 4,407 rows is one match. What are they all? Count them by kind.

```python
kinds = final["type"].map(lambda kind: kind["name"]).value_counts()
print(kinds.head(6))
print("Shots:", kinds["Shot"])
```

What you should see:

```text
type
Pass             1263
Ball Receipt*    1114
Carry             940
Pressure          361
Ball Recovery     115
Duel               98
Name: count, dtype: int64
Shots: 38
```

- `value_counts()` counts how many times each kind appears, and `.head(6)` shows the six biggest.

Here's the same thing as a chart, with shots added at the bottom.

![Bar chart of the most common events in the 2022 World Cup final, led by 1,263 passes, with 38 shots](../../images/ch01-event-types.png)

A few of those names need explaining. A **ball receipt** is a player receiving a pass. A **carry** is a player moving with the ball at their feet. A **pressure** is a player closing down an opponent who has it.

Look at the bottom bar. There were 38 shots, and eight of those were penalties in the shootout. Shots get most of our attention, and they are fewer than one row in a hundred.

### Step 3. Pick out the goal

**What and why.** Di María's goal is spell number 52. Ask for it.

```python
goal = get_move(52)
goal
```

What you should see:

```text
    clock               player        action      x     y  end_x  end_y
0   35:12        Nahuel Molina          Pass   25.9  71.8   41.6   59.2
1   35:14  Alexis Mac Allister  Ball Receipt   41.6  59.2   41.6   59.2
2   35:14  Alexis Mac Allister          Pass   41.8  59.0   53.1   61.8
3   35:15         Lionel Messi  Ball Receipt   53.1  61.8   53.1   61.8
4   35:15         Lionel Messi         Carry   53.1  61.8   52.9   61.8
5   35:15         Lionel Messi          Pass   52.9  61.8   62.5   68.2
6   35:17       Julián Álvarez  Ball Receipt   62.5  68.2   62.5   68.2
7   35:17       Julián Álvarez         Carry   62.5  68.2   63.2   68.2
8   35:17       Julián Álvarez          Pass   63.2  68.2   99.3   54.9
9   35:20  Alexis Mac Allister  Ball Receipt   99.3  54.9   99.3   54.9
10  35:20  Alexis Mac Allister          Pass   99.3  54.9  111.8   32.1
11  35:22       Ángel Di María  Ball Receipt  111.8  32.1  111.8   32.1
12  35:22       Ángel Di María          Shot  111.8  32.1  120.0   41.7
```

Same seven columns as the made-up attack, and you can read it the same way.

The clock goes from 35:12 to 35:22. Ten seconds. Look for Alexis Mac Allister, who appears near the start of the move and again near the end of it.

### Step 4. Draw the goal

```python
draw_move(goal, "Five passes and a finish in ten seconds",
          "Ángel Di María's goal for Argentina, 2022 World Cup final, 36th minute");
```

![Di María's goal drawn from the data. Five passes by Molina, Mac Allister, Messi, Álvarez and Mac Allister again, then Di María's shot](../../images/ch01-step-goal.png)

There it is, the picture from the top of the page. Every dot is a pair of numbers from the table.

The picture has six numbers and the table has 13 rows. Ball receipts aren't drawn, because they happen where the pass ended. Very short carries, which are just a player taking a touch, are left out too.

### Step 5. Notice what isn't there

Follow Mac Allister. He plays pass 2 inside his own half. By pass 5 he is on the edge of France's penalty area. That's about 50 metres further on, six seconds later.

No row says he sprinted. He didn't have the ball, so nothing was recorded. You only know because he turns up in two places.

A great deal of football lives in that gap. A striker drags a centre-back out of position. A midfielder stands in a passing lane, and the pass is never played. Event data is a record of the ball, so it is kindest to the players who touch it a lot. Keep that in mind each time a chart in this course seems to say that somebody did nothing.

### Now you try

This box draws Lionel Messi's goal in extra time.

```python
move = get_move(228)
draw_move(move, "Messi puts Argentina 3-2 up", "2022 World Cup final, extra time");
```

![Messi's extra-time goal in the 2022 World Cup final, drawn as numbered actions on a pitch](../../images/ch01-step-messi.png)

1. Compare it with Di María's goal. Which one covered more of the pitch?
2. Change `228` to `165` and run it again. That is Kylian Mbappé's volley for 2-2. It's a messier picture. Passes 7 and 8 went astray, and France won the ball back both times. The second time, Kingsley Coman took it off Messi, and you can see him set off at number 9.
3. Change the title, inside the quote marks, to describe what you see.

## Three sizes of football data

The same match can be written down in more or less detail. You've just used the middle one.

| Kind | One row is | What it can tell you | What it can't |
|---|---|---|---|
| **Match data** | a match | Argentina and France drew 3-3 before penalties | How |
| **Event data** | something that happened on the ball | Who passed, when, and from where to where | What players did without the ball |
| **Tracking data** | where everybody is, many times a second | The defender who was two metres too deep | Hard to get. Clubs and leagues rarely share it |

Event data is what we use in the course. Shot maps, pass maps and passing networks are all drawn from it. If you're curious about tracking data, the company Metrica Sports has put [a few sample matches](https://github.com/metrica-sports/sample-data) online.

There is something in between. For some matches, StatsBomb adds a snapshot to each event showing where the other players in the camera shot were standing. They call it **360 data**, and we'll come back to it later in the course.

## Who writes it all down?

People do, with help from software. Hudl, which owns StatsBomb, says it collects more than 3,400 events a match using computer vision and that human collectors check them ([Hudl StatsBomb](https://www.hudl.com/en_gb/products/statsbomb)).

That means somebody decided what counts. When does a dribble become a carry? Is a hopeful punt upfield a pass or a clearance? Each company writes its own rules, so two companies can watch the same match and report different totals, and both can be right by their own rules.

Here is how much a rule can move a number. How much of the ball did Argentina have in that final? One common way to answer is to take a team's share of all the passes.

| What we count | Argentina | France | Argentina's share |
|---|---|---|---|
| Every pass attempted | 693 | 570 | 54.9% |
| Only passes that reached a team-mate | 560 | 434 | 56.3% |

It is the same match and the same data. The answer changes because the question changed slightly. So when you quote a number, say where it came from and how it was counted. You'll save yourself a lot of arguments.

## The deal that comes with the data

The free part of StatsBomb's data is called [StatsBomb open data](https://github.com/statsbomb/open-data), and it is the only real football data in this course. In return for it, they ask you to:

- name them as the source and show their logo on anything you publish
- not sell the data or pass copies of it around
- register your details on their [resource centre](https://statsbomb.com/resource-centre/)

That's my summary. Read their [user agreement](https://github.com/statsbomb/open-data/blob/master/LICENSE.pdf) before you publish anything. It is short.

Every chart we make from real data carries the credit. When we use made-up numbers to practise on, the chart says "Made-up practice data", so you can always tell which is which.

## If something looks wrong

| What you see | Why | The fix |
|---|---|---|
| Nothing happens when you press play | Colab is still starting up, or you aren't signed in | Wait a few seconds, and check for a "Sign in" button at the top right |
| A warning that Google didn't write this | You opened a notebook from GitHub | Choose **Run anyway** |
| `NameError: name 'tuesday' is not defined` | You skipped the box that makes the table | Run the boxes above it first |
| `SyntaxError` after you changed something | A comma, a quote mark or a bracket went missing | Compare your line with the ones next to it |
| The arrows don't join up | One action starts somewhere the last one didn't end | That's what the "Now you try" in Part 2 is about |

## Practise it

1. Watch five minutes of any match and write down every pass as a row: when, who, from where, to where. How far did you get before you fell behind?
2. Look at your notes. What did you leave out, and would somebody else have left out the same things?
3. Find a football statistic online today. Can you tell who counted it, and by what rule?

## The notebooks

1. **[Lesson](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/01-what-is-data/lesson.ipynb).** Read and change a small table, then draw a made-up attack and three real goals. No coding needed.
2. **[Test](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/01-what-is-data/test.ipynb).** Seven short questions. Wrong answers get a hint.
3. **[Answers](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/01-what-is-data/answers.ipynb).** Every question explained.

Next: [chapter 2](../02-colab-and-python/chapter.md).

---

Data: [StatsBomb open data](https://github.com/statsbomb/open-data).

<img src="../../assets/statsbomb-logo.png" alt="Hudl StatsBomb" width="180">
