# Chapter 2: Getting started in Colab, and just enough Python

[![Open the lesson in Colab](https://img.shields.io/badge/Open%20in%20Colab-Lesson-F47230?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/02-colab-and-python/lesson.ipynb)
[![Open the test in Colab](https://img.shields.io/badge/Open%20in%20Colab-Test-257DE0?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/02-colab-and-python/test.ipynb)
[![Open the answers in Colab](https://img.shields.io/badge/Open%20in%20Colab-Answers-00B894?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/02-colab-and-python/answers.ipynb)

This is where we end up:

![Bar chart: Kylian Mbappé 6 shots, Randal Kolo Muani 2, Youssouf Fofana 1, Adrien Rabiot 1](../../images/ch02-france-shots.png)

It is a small chart, and by the end of the lesson you will have run every line that makes it. By the end of the test you will have drawn one for Argentina yourself.

If you have never written code, that may sound like a stretch. The amount of Python you need for football charts is small. It is seven or eight ideas, used again and again. This chapter introduces them, and the rest of the course gives you the practice.

## Python and Colab, in a paragraph each

**Python** is a language for giving instructions to a computer. You write lines, and it follows them in order. We use it because it is free, it reads a bit like English, and many people have already written good tools for football charts in it.

**Google Colab** is a website that runs Python for you. There is nothing to install. The code runs on one of Google's computers and you see the results in your browser. It is free, and you need a Google account to run anything.

## Finding your way around

A Colab page is called a **notebook**. It is a stack of boxes, called **cells**.

![A notebook drawn as three boxes: a text cell, a code cell and the output below it](../../images/ch02-notebook.png)

Text cells are for reading. Code cells are for running. Click on a code cell and press the round play button, or hold **Shift** and press **Enter**. The result appears just below.

A few habits will save you trouble.

Save your own copy before you change anything. Choose File, then Save a copy in Drive. When you open a notebook from this course you are looking at the shared one, and your changes to it are lost when you close the page.

Run the cells from top to bottom. Later cells use things made in earlier ones. If you jump ahead, Python will complain that it has never heard of something.

When a notebook gets in a muddle, start clean. Choose Runtime, then Restart session, and run the cells again from the top. This clears everything Python was holding in its memory and leaves your code alone.

Colab forgets. If you leave a notebook alone for a while, Google shuts down the computer behind it, and the free version stops after 12 hours at most ([Colab's own FAQ](https://research.google.com/colaboratory/faq.html)). Your text and code are safe. You just run the cells again.

Colab may also offer to finish your code for you, in grey, as you type. For these first few chapters I would ignore it. You are here to learn what the lines do, and that is hard to do if someone else keeps writing them.

## The Python you need

Read this once to get the idea, then open the lesson and use it.

### A variable is a name for a value

```python
amara_goals = 9
```

From now on, wherever you write `amara_goals`, Python sees 9. The `=` sign means "store this under that name". If Amara scores again you change it in one place.

Text needs quote marks and numbers don't. `"9"` is a piece of text that happens to look like a number, and you can't do sums with it.

### Sums look like sums

`+` and `-` are what you expect. `*` is multiply and `/` is divide.

```python
amara_goals / 1800 * 90
```

That is 9 goals in 1,800 minutes, worked out per 90 minutes. The answer is 0.45. You will see "per 90" everywhere in football analysis. It puts a player who starts every week on the same footing as one who comes off the bench.

### A list holds several values in order

```python
goals = [2, 0, 1, 3, 0, 1, 1, 4]
```

That could be a team's goals in eight matches. `sum(goals)` adds them up and `len(goals)` counts them. To pick one out, write its position in square brackets. Python counts from 0, so the first match is `goals[0]`. That feels odd for about a week.

### A loop does the same thing to every item

```python
for g in goals:
    print("Scored", g)
```

"For each `g` in `goals`, print it." With eight matches you could do it by hand. With 380 you would not want to.

### An if makes a choice

```python
if g == 0:
    print("They drew a blank")
```

The line that is pushed in runs only when the condition is true. One `=` stores a value. Two of them, `==`, ask whether two things are the same.

### A function is a saved recipe

```python
def per_90(count, minutes):
    return count / minutes * 90
```

You write it once. Then `per_90(9, 1800)` gives 0.45, and `per_90(7, 1050)` gives 0.6, and you never have to think about the sum again.

### A library is a box of tools somebody else made

```python
import pandas
```

We will use three all through the course. **pandas** handles tables. **matplotlib** draws charts. **mplsoccer** draws pitches and football charts, and joins us later. Colab already has the first two.

## Reading an error message

You will get errors. So does everyone who does this for a living, all day long. The message looks alarming because it is long and red, and most of it can be skipped.

![An error message with the last line and the arrow picked out](../../images/ch02-error.png)

Read the last line first. It gives the kind of error and what caused it. Then look for the arrow, which marks the line where Python stopped.

| Last line starts with | It usually means |
|--|--|
| `NameError` | A spelling mistake, or you skipped an earlier cell |
| `SyntaxError` | A missing bracket, quote mark or colon |
| `IndentationError` | A line is pushed in too far, or not far enough |
| `TypeError` | Text and numbers got mixed up |
| `KeyError` | You asked for a column that isn't in the table |

If you are still stuck after a minute, copy the last line into a search engine. Somebody has had the same error before you.

## Typing beats copying

You can run the whole lesson by pressing play, and it will all work, and you will remember very little of it. When you get to a "Now you try", type the change yourself. Break something on purpose and see what Python says. I promise it is quicker in the end.

## Your turn

1. **[Lesson](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/02-colab-and-python/lesson.ipynb).** Four worked examples, ending with the chart at the top of this page.
2. **[Test](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/02-colab-and-python/test.ipynb).** Eight exercises. The last one is a chart from scratch.
3. **[Answers](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/02-colab-and-python/answers.ipynb).** With the reasoning.

Before this: [Chapter 1, what data is](../01-what-is-data/chapter.md). Next: [Chapter 3, getting free football data and opening it](../03-getting-data/chapter.md)

---

Data in the France chart: [StatsBomb open data](https://github.com/statsbomb/open-data). Amara and her numbers are made up.

<img src="../../assets/statsbomb-logo.png" alt="Hudl StatsBomb" width="180">
