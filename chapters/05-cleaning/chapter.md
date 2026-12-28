# Chapter 5: Cleaning, sorting and filtering

[![Open the lesson in Colab](https://img.shields.io/badge/Open%20in%20Colab-Lesson-F47230?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/05-cleaning/lesson.ipynb)
[![Open the test in Colab](https://img.shields.io/badge/Open%20in%20Colab-Test-257DE0?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/05-cleaning/test.ipynb)
[![Open the answers in Colab](https://img.shields.io/badge/Open%20in%20Colab-Answers-00B894?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/05-cleaning/answers.ipynb)

Spain and England played 915 passes in the final of Euro 2024. In StatsBomb's file, 772 of them have nothing in the outcome column.

If you had been told to "remove missing data" before you start, you would delete those 772 rows. You would then be left with a table of nothing but failed passes, because the empty ones are the passes that were completed.

Cleaning is mostly about knowing what you are looking at. The code is short.

## Four things that go wrong

Any table that people have typed into will have some of these.

![A messy sheet of six rows next to the clean version, with stray spaces, capitals, text numbers, a repeat and a gap marked](../../images/ch05-messy-clean.png)

**The same thing written in different ways.** `Chidi`, `chidi` and `Chidi ` with a space on the end are one person to you and three to Python. Take off stray spaces and settle on one use of capitals.

**Numbers that are really text.** `"1,020"` has a comma in it, so pandas keeps it as text. Add up a column like that and Python glues the pieces together into one very long number. No warning, no error.

**Repeats.** The same row twice counts twice. Tidy the text first and look for repeats second, or you will miss the ones that are spelled differently.

**Gaps.** An empty box needs a decision, and that gets its own section.

## What a gap means

There are three kinds, and you treat each one differently.

| The gap means | Example | What to do |
|--|--|--|
| It has a meaning of its own | No outcome on a StatsBomb pass: it was completed | Give it its proper name |
| It doesn't apply | No pass length on a shot | Leave it alone |
| Nobody knows | A blank in the goals column of a team sheet | Find out, or leave it empty and say so |

Filling a gap with 0 is a claim. It says "this didn't happen". Sometimes that's right. Often it quietly drags an average down.

How do you know which kind you have? Read the guide that comes with the data. StatsBomb's [event guide](https://github.com/statsbomb/open-data/tree/master/doc) says that passes without an outcome are completed. It also says that `under_pressure` is only filled in when it is true.

## Keeping the rows you want

You have been filtering since chapter 3. A condition asks every row a question, and you keep the ones that answer True. Joining conditions is where people slip.

```python
spain = passes["team.name"] == "Spain"
completed = passes["outcome"] == "Complete"

passes[spain & completed]       # both are true
passes[spain | completed]       # at least one is true
passes[spain & ~completed]      # Spain's passes that went wrong
```

Give each condition a name, as here, and the filter reads almost like English. After every filter, look at how many rows are left. If the number surprises you, find out why before you go on.

## Putting rows in order

`sort_values("pass.length", ascending=False)` puts the longest pass on top. It could hardly be simpler, and there is one trap in football data that is worth a whole section.

The match clock goes back at half-time. If a first half has four added minutes it runs up to 48:59, and then the second half starts again at 45:00. Sort by minute and those two stretches get shuffled together. Daniel Carvajal's goal for Spain against Croatia, in first-half added time, ends up after goals from the start of other second halves.

Sort by `period` first and by the clock second. Every time you put events in order.

## Names people recognise

StatsBomb's event files use full legal names. The line-up files add a nickname, so Jorge Luiz Frello Filho turns into Jorginho.

It isn't perfect. Randal Kolo Muani comes out as "Randal Kolo". There will always be a few like that, and no clever code will spot them. Print the list, read it, and mend them by hand in your code, where you and everyone else can see what you changed. If you mend them in a spreadsheet, you will have to do it again next time and you won't remember what you did.

## 51 matches, one table

In the lesson you open every match of Euro 2024, keep the goals and stack them up. Then you check: 117 goals in the events, 117 in the scores. After that you can sort them and draw them.

![Every goal of Euro 2024 as a dot on the match clock, with added time in orange](../../images/ch05-goals-on-the-clock.png)

Thirteen of those goals came in added time at the end of the second half. That is one in nine.

I would be slow to say teams get tired or lose their heads, though both may be true. There is usually more added time at the end of a match than at half-time, so there is more time to score in it. The chart shows when the goals came. Why they came then is another job, and chapter 9 is where we start on it.

## A habit worth having

Work on a copy and keep the original. Do the cleaning in code, one small step at a time, and look at the table after each step. Check the total against something you trust.

It feels slow at first. Then one day it saves you from posting a chart that's wrong.

## Your turn

1. **[Lesson](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/05-cleaning/lesson.ipynb).** A messy sheet, a real final, then every goal of a tournament.
2. **[Test](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/05-cleaning/test.ipynb).** Eight exercises, ending with a chart of Women's Euro 2025.
3. **[Answers](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/05-cleaning/answers.ipynb).** With the reasoning.

Before this: [Chapter 4, reading football data](../04-reading-data/chapter.md). Next: [Chapter 6, setting data up](../06-setting-up/chapter.md)

---

Data: [StatsBomb open data](https://github.com/statsbomb/open-data). The messy sheet is made up.

<img src="../../assets/statsbomb-logo.png" alt="Hudl StatsBomb" width="180">
