# Chapter 6: Setting data up for a chart

[![Open the lesson in Colab](https://img.shields.io/badge/Open%20in%20Colab-Lesson-F47230?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/06-setting-up/lesson.ipynb)
[![Open the test in Colab](https://img.shields.io/badge/Open%20in%20Colab-Test-257DE0?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/06-setting-up/test.ipynb)
[![Open the answers in Colab](https://img.shields.io/badge/Open%20in%20Colab-Answers-00B894?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/06-setting-up/answers.ipynb)

Remina Chiba had the highest shooting rate at the 2023 Women's World Cup: 21.6 shots for every 90 minutes. The most prolific regular managed 4.5.

She came on for Japan for a little over eight minutes and had two shots. That is all there is to it. The sum is right and the ranking is useless.

Events tell you what happened, one row at a time. A chart of players needs one row for each player, with numbers you can compare fairly. Getting from one to the other is this chapter.

## One row for each thing you draw

Before you write any code, finish this sentence: "one dot is one ...". Or one bar, or one line. If a dot is a player, you need a table with one row for each player.

`groupby` does that. It sorts the rows into piles, then does the same thing to every pile.

```python
players = log.groupby("player")[["minutes", "shots", "passes"]].sum()
```

Group by team and you get a table of teams. Group by match and you get matches. The events don't change, only what you pile them by.

## Per 90

A player with 20 shots in seven matches has not been busier than one with 18 shots in four. So we divide by time on the pitch:

**shots ÷ minutes × 90**

It reads as "how many in a full match, at this rate". You will see it written as "per 90" or "/90" on nearly every player chart.

The minutes matter as much as the shots. The final of that World Cup went on for 105 minutes once you count the time added on. Treat it as 90 and you flatter everyone who played it. The `minutes_played` function in the course tools counts the time really played, stops when someone goes off, and leaves the shootout out. In the lesson you read through it and check that it adds up.

If you compare your numbers with another site, expect small differences. Many sites count every full match as 90. Neither way is a mistake, but don't mix the two in one chart.

## Percentages: add up first

Amara completed 95% of her passes in one match, 50% in the next and 92% in the third. The average of those is 79%. Her real figure is 87%.

![Three made-up matches with 60, 20 and 50 passes, showing that adding up first gives 87 percent and averaging the percentages gives 79](../../images/ch06-add-up-first.png)

She tried only 20 passes in the poor match. Averaging the percentages lets those 20 count as much as the 60 in the first one. So add up all the completed passes, add up all the passes, and divide once at the end.

It is an easy mistake to make, and nothing warns you about it. If you ever find yourself taking the mean of a column that is already a rate, stop.

## How much football is enough?

Here is every player at that World Cup.

![Shots per 90 against minutes for all 619 players, wildly spread on the left and settling down past 270 minutes](../../images/ch06-minutes-and-rates.png)

On the left, a single shot is the difference between zero and the top of the chart. Further right the dots settle.

The usual fix is a minimum. I have used 270 minutes here, three full matches, because every team at that tournament played at least three. Over a league season you would ask for more, and 900 is a common choice.

A minimum is still a choice, and you should know what it does to your answer. Ask for 180 minutes and Esther González is top. Ask for 270 and it is Alexandra Popp, for 360 Thembi Kgatlana, for 450 Alessia Russo. Four different "best" shooters from one table.

So pick the line before you see who wins, and write it on the chart.

## Percentiles

Russo had 3.52 shots per 90. Most readers can't tell whether that is a lot.

A percentile answers that. It gives the share of a group that a player equals or beats. Line up the 45 forwards and wingers who played 270 minutes, and Russo matches or beats 89% of them. For pass completion the figure is 71%.

![45 forwards as dots on two scales, with Alessia Russo at the 89th percentile for shots and the 71st for passes completed](../../images/ch06-russo-percentiles.png)

Two things to watch.

**The group is half the answer.** Against every player at the tournament, goalkeepers included, Russo's number would be higher and would mean less. Name the group on the chart.

**Percentiles hide distance.** The gap between the 50th and the 60th might be tiny, and the gap between the best and the second best might be huge. Both look tidy. Keep the real number next to it when you can.

Pizza charts and radars, later in the course, are built on percentiles. This is the chapter they lean on.

## Before you draw

I'd run through four questions with any table of players.

1. What is one row?
2. Is it a total or a rate? If it's a rate, what is it divided by?
3. Who has been left out, and where is the line?
4. Who is each player being compared with?

Your reader will want the same four answers, so put as many of them on the chart as you can.

## Your turn

1. **[Lesson](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/06-setting-up/lesson.ipynb).** Three made-up players, then minutes, then 619 real ones.
2. **[Test](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/06-setting-up/test.ipynb).** Eight exercises, ending with the busiest shooters at Euro 2024.
3. **[Answers](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/06-setting-up/answers.ipynb).** With the reasoning.

Before this: [Chapter 5, cleaning data](../05-cleaning/chapter.md). Next: [Chapter 7, asking a good football question](../07-questions/chapter.md)

---

Data: [StatsBomb open data](https://github.com/statsbomb/open-data). Amara is made up.

<img src="../../assets/statsbomb-logo.png" alt="Hudl StatsBomb" width="180">
