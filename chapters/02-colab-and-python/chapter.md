# How to start Python for football analysis in Google Colab

Chapter 2 of 33 in the free [football data course](../../README.md). You can also [read it on barcafutbol.com](https://www.barcafutbol.com/analytics-course-2-colab-and-python/).

[![Open the lesson in Colab](https://img.shields.io/badge/Open%20in%20Colab-Lesson-F47230?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/02-colab-and-python/lesson.ipynb)
[![Open the test in Colab](https://img.shields.io/badge/Open%20in%20Colab-Test-257DE0?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/02-colab-and-python/test.ipynb)
[![Open the answers in Colab](https://img.shields.io/badge/Open%20in%20Colab-Answers-00B894?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/02-colab-and-python/answers.ipynb)

This is where we end up:

![Bar chart: Kylian Mbappé 6 shots, Randal Kolo Muani 2, Youssouf Fofana 1, Adrien Rabiot 1](../../images/ch02-france-shots.png)

It is a small chart, and by the end of this page you'll have run every line that makes it. By the end of the test you'll have drawn one for Argentina yourself.

If you have never written code, that may sound like a stretch. The amount of Python you need for football charts is small. It is seven or eight ideas, used again and again. We'll meet them one at a time:

1. [Two strikers, one question](#part-1-two-strikers-one-question): names, sums and sentences
2. [A team's last eight matches](#part-2-a-teams-last-eight-matches): lists, loops, choices and recipes
3. [When it goes wrong](#part-3-when-it-goes-wrong): how to read an error
4. [Your first real chart](#part-4-your-first-real-chart)

## Before you start

**Python** is a language for giving instructions to a computer. You write lines, and it follows them in order. We use it because it is free, it reads a bit like English, and many people have already written good tools for football charts in it.

**Google Colab** is a website that runs Python for you. There is nothing to install. The code runs on one of Google's computers and you see the results in your browser. It is free, and you need a Google account to run anything.

### Open a notebook

A Colab page is called a **notebook**. It is a stack of boxes, called **cells**.

![A notebook drawn as three boxes: a text cell, a code cell and the output below it](../../images/ch02-notebook.png)

1. [Open an empty notebook](https://colab.research.google.com/#create=true). Sign in with your Google account if it asks.
2. Click inside the first grey box and type `2 + 2`.
3. Press the round play button on its left, or hold **Shift** and press **Enter**. The answer appears just below.
4. To get another box, move your mouse to the bottom edge of the last one and choose **+ Code**.

That's all there is to it. Copy each box from this page into a box of your own and run it.

If you'd rather not copy anything, press **Open in Colab** above. That notebook is this same page, with the code already in place. Choose **File**, then **Save a copy in Drive** before you change it, or your changes will be lost when you close the page.

### Four habits that save trouble

- **Go from top to bottom.** Later boxes use things made in earlier ones. If you jump ahead, Python will complain that it has never heard of something.
- **When you're in a muddle, start clean.** Choose **Runtime**, then **Restart session**, and run the boxes again from the top. This clears what Python was holding in its memory and leaves your code alone.
- **Don't worry when Colab forgets.** If you leave a notebook alone for a while, Google shuts down the computer behind it, and the free version stops after 12 hours at most ([Colab's own FAQ](https://research.google.com/colaboratory/faq.html)). Your text and code are safe. Run the boxes again.
- **Type it yourself.** Colab may offer to finish your code for you, in grey, as you type. For these first few chapters I would ignore it. You're here to learn what the lines do, and that's hard if someone else keeps writing them.

## Get the tools ready

**What and why.** This box fetches one small file that we need for the chart at the end. Run it and forget about it for now.

```python
import urllib.request

COURSE = "https://raw.githubusercontent.com/HackrLife/football-data-visualisation-tutorial/main/"
urllib.request.urlretrieve(COURSE + "charts/course_style.py", "course_style.py")

print("Ready.")
```

What you should see:

```text
Ready.
```

## Part 1: two strikers, one question

Amara has 9 goals this season. Bilal has 7. Who has been scoring more often?

You need to know how long each has played. Amara has had 1,800 minutes, Bilal 1,050. Both players are made up.

### Step 1. Give the numbers names

**What and why.** We're going to use Amara's numbers more than once, so we store them under names. A named value is called a **variable**.

```python
amara_goals = 9
amara_minutes = 1800

amara_goals
```

What you should see:

```text
9
```

**What each line does**

- `amara_goals = 9` means "store 9 under the name `amara_goals`". From now on, wherever you write the name, Python sees 9.
- The last line has only a name on it, so Python shows you what's stored there.

Three rules to remember:

- Names can't contain spaces, which is why there's an underscore.
- Big numbers are typed without a comma, so 1,800 is `1800`.
- Text needs quote marks and numbers don't. `"9"` in quote marks is a piece of text that happens to look like a number, and you can't do sums with it.

### Step 2. Do a sum

**What and why.** To compare players fairly we ask how many goals each scores for every 90 minutes played, one full match. Divide goals by minutes, then multiply by 90.

```python
amara_per_90 = amara_goals / amara_minutes * 90
amara_per_90
```

What you should see:

```text
0.45
```

- `/` is divide and `*` is multiply. `+` and `-` are what you expect.
- The answer goes into a new variable, `amara_per_90`.

Amara scores 0.45 goals every 90 minutes, a little under one every two matches. You'll see "per 90" everywhere in football analysis. It puts a player who starts every week on the same footing as one who comes off the bench.

### Step 3. Say it in a sentence

**What and why.** Bilal next, in one go. And this time we print a proper sentence for both.

```python
bilal_goals = 7
bilal_minutes = 1050
bilal_per_90 = bilal_goals / bilal_minutes * 90

print(f"Amara: {amara_per_90:.2f} goals per 90")
print(f"Bilal: {bilal_per_90:.2f} goals per 90")
```

What you should see:

```text
Amara: 0.45 goals per 90
Bilal: 0.60 goals per 90
```

`print()` shows whatever is inside its brackets. The odd-looking part is the text inside:

| Piece | What it does |
|---|---|
| `f"..."` | text with gaps to fill in |
| `{bilal_per_90}` | fill this gap with the variable |
| `{bilal_per_90:.2f}` | the same, with two numbers after the decimal point |

Bilal has fewer goals and scores more often. That is your first piece of analysis.

### Now you try

1. Bilal scores twice in the next match and plays all 90 minutes. Change the goals to 9 and the minutes to 1140, and run the box again.
2. Change `:.2f` to `:.1f` and see what happens. Then put it back.
3. Delete the `f` in front of one of the quote marks and run it. This is a mistake you'll make by accident one day, and now you know what it looks like.

## Part 2: a team's last eight matches

Amara's club have played eight matches. We could make eight variables, one for each. There's a better way.

### Step 1. Put them in a list

**What and why.** A **list** holds several values in order, inside square brackets.

```python
goals = [2, 0, 1, 3, 0, 1, 1, 4]

print("Matches:", len(goals))
print("Total goals:", sum(goals))
print("First match:", goals[0])
print("Last match:", goals[-1])
```

What you should see:

```text
Matches: 8
Total goals: 12
First match: 2
Last match: 4
```

**What each line does**

- `len` is short for length. It counts the items.
- `sum` adds them up.
- `goals[0]` picks one item out. Python counts from 0, so the first match is number 0. That feels odd for about a week.
- `goals[-1]` counts from the back, so it's the last one.

### Step 2. Do something for every match

**What and why.** Suppose you want one line for each match. You could write eight `print` lines. A **loop** does it for you.

```python
for g in goals:
    print("Scored", g)
```

What you should see:

```text
Scored 2
Scored 0
Scored 1
Scored 3
Scored 0
Scored 1
Scored 1
Scored 4
```

- Read it as "for each `g` in `goals`, do this".
- On the first trip `g` is 2, on the second it is 0, and so on until the list runs out.
- The space at the start of the second line matters. It tells Python that the line belongs to the loop. Colab adds the space when you press Enter after the colon.

With eight matches you could do it by hand. With 380 you wouldn't want to.

### Step 3. Make a choice

**What and why.** In how many matches did they fail to score? Go round the loop and add one to a count, but only when the match was a blank. That "only when" is an `if`.

```python
blanks = 0
for g in goals:
    if g == 0:
        blanks = blanks + 1

print(f"They failed to score in {blanks} of {len(goals)} matches.")
```

What you should see:

```text
They failed to score in 2 of 8 matches.
```

**What each line does**

- `blanks = 0` starts the count.
- `if g == 0:` asks a question. The lines pushed in under it run only when the answer is yes.
- `==` with two equals signs asks "are these the same?" One equals sign stores something. Everyone mixes them up at first.
- `blanks = blanks + 1` looks impossible as a piece of maths. In Python it means "take what is in `blanks`, add one, and store it back".

### Step 4. Save a recipe

**What and why.** Per-90 sums will come up over and over in this course, so let's save the recipe. That is what a **function** is: a few lines with a name, which you can use again with different numbers.

```python
def per_90(count, minutes):
    return count / minutes * 90

print(per_90(9, 1800))
print(per_90(7, 1050))
```

What you should see:

```text
0.45
0.6000000000000001
```

**What each line does**

- `def` starts the recipe and gives it a name.
- `count` and `minutes` are the ingredients. You decide what they are each time you use it.
- `return` hands back the result.
- Nothing appears until you use the function by writing its name and giving it two numbers.

The second answer came out as `0.6000000000000001`. Computers store decimals in a way that leaves tiny crumbs like that. It's harmless, and `:.2f` sweeps it away when you print.

### Now you try

1. Add a ninth match to the `goals` list with 5 goals, then run every box in this part again, in order.
2. In the `if` box, change `g == 0` to `g >= 3`. What does the count mean now? Fix the sentence so that it says so.
3. Use `per_90` to work out a midfielder's rate: 48 chances created in 2,160 minutes. You should get 2.

## Part 3: when it goes wrong

You will get errors. So does everyone who does this for a living, all day long. The message looks alarming because it is long and red, and most of it can be skipped.

![An error message with the last line and the arrow picked out](../../images/ch02-error.png)

### Step 1. Read it in the right order

1. Go to the **last line**. It names the kind of error and says what caused it.
2. Then look for the **arrow**. It points at the line where Python stopped.

### Step 2. Meet the three you'll see this week

**A name Python doesn't know.** You type this:

```python
print(amara_gaols)
```

And the last line says:

```text
NameError: name 'amara_gaols' is not defined
```

Either there is a typing mistake (there is), or you skipped the box that creates the variable. Fix the spelling, or go back and run the earlier box.

**Text and numbers mixed up.**

```python
print("Goals: " + 9)
```

```text
TypeError: can only concatenate str (not "int") to str
```

"Concatenate" means join, `str` is text and `int` is a whole number. You tried to glue a number to some text, and Python won't guess what you meant. An f-string solves it: `f"Goals: {9}"`.

**An item that isn't there.**

```python
print(goals[50])
```

```text
IndexError: list index out of range
```

There is no item 50 in a list of eight.

### Step 3. Fix one yourself

This box has a faulty line that is switched off by the `#` in front of it. Python ignores anything after a `#`.

```python
scorer = "Bilal"
# print(f"{scorrer} scored again")
```

1. Delete that `#` and the space after it, then run the box. You get a real error message, in red.
2. Read the last line, fix the mistake, and run it again until it prints a sentence.

## Part 4: your first real chart

In the 2022 World Cup final, France had 10 shots, counting extra time and leaving out the shootout. The totals below come from StatsBomb's record of the match. In [chapter 5](../05-cleaning/chapter.md) you'll do the counting yourself. For now we type them in by hand.

### Step 1. Two lists

**What and why.** The chart needs names and numbers. The first name goes with the first number, and so on down.

```python
players = ["Kylian Mbappé", "Randal Kolo Muani", "Youssouf Fofana", "Adrien Rabiot"]
shots = [6, 2, 1, 1]

print(sum(shots), "shots in total")
```

What you should see:

```text
10 shots in total
```

### Step 2. The bars, and nothing else

**What and why.** Drawing is done by a **library**, which is a box of tools somebody else wrote. `import` opens the box. Three come up all through the course: **pandas** handles tables, **matplotlib** draws charts, and **mplsoccer** draws pitches. The course also has a small one of its own, `course_style`, that sets the fonts and colours so all our charts match.

```python
from course_style import new_chart, add_credit, BLUE, BLUE_SOFT

fig, ax = new_chart("Mbappé took six of France's ten shots",
                    "2022 World Cup final, extra time included, shootout left out",
                    width=9, height=4.6)
ax.barh(players, shots, height=0.6, color=BLUE_SOFT, edgecolor=BLUE)
```

![A first try. Four plain bars, with the biggest at the bottom and the longest name cut off at the left edge](../../images/ch02-step-bars.png)

**What each line does**

- `new_chart` starts a chart with a title, a smaller line under it, and a size in inches.
- It hands back two things. `ax` is the drawing area and `fig` is the whole page, title and margins included. You'll see those two names in almost every chart you ever make in Python.
- `ax.barh` draws bars lying down, one for each player. `height` is how thick they are, `color` fills them and `edgecolor` draws the outline.

It works, and it isn't nice yet. The biggest is at the bottom, the names don't fit, and nobody is credited for the data.

### Step 3. Tidy it

**What and why.** Same bars, with a few lines to fix each of those. The note after each `#` says what the line is for.

```python
fig, ax = new_chart("Mbappé took six of France's ten shots",
                    "2022 World Cup final, extra time included, shootout left out",
                    width=9, height=4.6)

ax.barh(players, shots, height=0.6, color=BLUE_SOFT, edgecolor=BLUE)

for row, number in enumerate(shots):                    # write each total next to its bar
    ax.text(number + 0.08, row, number, va="center")

ax.invert_yaxis()                                       # biggest at the top
ax.set_xticks([])                                       # the totals are written, so no scale needed
ax.spines["bottom"].set_visible(False)                  # so the line at the bottom can go too
ax.tick_params(length=0)                                # no little marks beside the names
ax.set_position([0.2, 0.22, 0.74, 0.5])                 # leave room for the names

add_credit(fig)                                         # StatsBomb credit and logo
```

![The finished bar chart. Kylian Mbappé 6 shots, Randal Kolo Muani 2, Youssouf Fofana 1, Adrien Rabiot 1](../../images/ch02-step-france.png)

**What the new lines do**

- `enumerate` is a loop that also counts for you. `row` goes 0, 1, 2, 3 while `number` goes 6, 2, 1, 1.
- `ax.text(across, up, what)` writes something at a spot in the chart. `number + 0.08` is just past the end of the bar.
- `ax.set_position([left, bottom, width, height])` says where on the page the drawing goes. The numbers are shares of the page, from 0 to 1. A bigger first number leaves more room on the left.
- `add_credit(fig)` names StatsBomb, who recorded the match. That's part of the deal for using their data.

### Step 4. Read your own chart

That is a finished chart of a real match, with a title that says what it shows.

One more thing to see in it. Fourteen other France players appeared in the match and none of them had a shot. A chart of shots leaves out everyone who had none, unless you put them in on purpose.

### Now you try

1. Swap `BLUE_SOFT` and `BLUE` for `ORANGE_SOFT` and `ORANGE`. You'll need to change the `import` line too, or Python will tell you it has never heard of orange.
2. Take out the `ax.invert_yaxis()` line and run it. Which way up is easier to read?
3. Rewrite the title in your own words. Keep it to something the bars can prove.

## If something looks wrong

| The last line starts with | It usually means | The fix |
|---|---|---|
| `NameError` | A spelling mistake, or you skipped an earlier box | Check the name, or run the boxes above |
| `SyntaxError` | A missing bracket, quote mark or colon | Look at the line with the arrow, and the one before it |
| `IndentationError` | A line is pushed in too far, or not far enough | Line it up with its neighbours |
| `TypeError` | Text and numbers got mixed up | Check for quote marks around a number |
| `ModuleNotFoundError` for `course_style` | The first box hasn't run since Colab restarted | Run "Get the tools ready" again |
| `ValueError: shape mismatch` | Your two lists have different lengths | One number for each name |

If you're still stuck after a minute, copy the last line into a search engine. Somebody has had the same error before you.

You have used variables, lists, a loop, `if`, a function and a library. That is most of the Python this course needs.

## Practise it

1. Change the two lists to a team you follow. Count the shots yourself while you watch a match, and draw them. Leave out `add_credit(fig)`, since the numbers will be yours and not StatsBomb's.
2. Write a function that turns shots and goals into shots per goal. What happens when a player has no goals?
3. Close this page and try to write the loop from Part 2 from memory.

## The notebooks

1. **[Lesson](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/02-colab-and-python/lesson.ipynb).** Two strikers, a run of matches, three errors, and the chart at the top of this page.
2. **[Test](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/02-colab-and-python/test.ipynb).** Eight exercises. The last one is a chart from scratch.
3. **[Answers](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/02-colab-and-python/answers.ipynb).** Every exercise explained.

Before this: [chapter 1](../01-what-is-data/chapter.md). Next: [chapter 3](../03-getting-data/chapter.md).

---

Data: [StatsBomb open data](https://github.com/statsbomb/open-data).

<img src="../../assets/statsbomb-logo.png" alt="Hudl StatsBomb" width="180">
