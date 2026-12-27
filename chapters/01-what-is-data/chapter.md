# Chapter 1: What data is, and what football data is

[![Open the lesson in Colab](https://img.shields.io/badge/Open%20in%20Colab-Lesson-F47230?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/01-what-is-data/lesson.ipynb)
[![Open the test in Colab](https://img.shields.io/badge/Open%20in%20Colab-Test-257DE0?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/01-what-is-data/test.ipynb)
[![Open the answers in Colab](https://img.shields.io/badge/Open%20in%20Colab-Answers-00B894?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/01-what-is-data/answers.ipynb)

At 35 minutes and 12 seconds of the 2022 World Cup final, Nahuel Molina plays a pass from deep in Argentina's half. Ten seconds later Ángel Di María scores.

You can describe that goal in a sentence. You can show a clip of it. Or you can write it down as 13 rows in a table, and then a computer can draw it, count it and compare it with every other goal in the tournament.

This chapter is about the third way. There is no code in it. By the end you will know what football data looks like, who writes it down, and what it leaves out.

## Data is what somebody wrote down

Five friends play five-a-side. One of them keeps notes on her phone: who played, for how long, who scored. Those notes are data.

![A table of five players with one row, one column and one value marked](../../images/ch01-row-column-value.png)

Nearly all the data in this course has this shape.

A **row** is one thing. In this table each row is a player. A **column** is one fact, noted for everybody. A **value** is what you find where a row and a column cross. Dita's row crosses the goals column at 3.

When you open a table you have never seen before, ask what one row stands for. In a league table, a row is a club. In a fixture list, a row is a match. If you get this wrong, every sum you do afterwards is wrong too.

## Kinds of value

"Bibs" is text. 40 is a number. "Did she play in goal?" has a yes or no answer, which programmers call **true or false**.

It matters because you can do different things with each. You can add up goals. You cannot add up team names, although you can count how many times each one appears.

Some values look like numbers and are not really quantities. A shirt number is a label. If a team's shirt numbers average 12.4, you have learned nothing about the team.

Then there is the value that isn't there. Suppose nobody noted how long Emeka played. The honest thing to write is nothing at all, a gap. Writing 0 would say he never got on the pitch. Football data is full of gaps, and mixing up "none" with "not recorded" is one of the easiest ways to publish something false.

## Three sizes of football data

The same match can be written down in more or less detail.

**Match data** gives one row to a whole match: date, teams, score, stadium. It is enough to build a league table. It can tell you that Argentina and France drew 3-3 before penalties in December 2022, and it knows nothing about how.

**Event data** gives one row to each thing that happens: a pass, a tackle, a shot. The row says who did it, when, and where on the pitch. This is what we use in the course. Shot maps, pass maps and passing networks are all drawn from it.

**Tracking data** follows every player and the ball, many times a second, whether or not they are involved. It can show you the defender who was two metres too deep. Clubs and leagues rarely share it, though the company Metrica Sports has put [a few sample matches](https://github.com/metrica-sports/sample-data) online for anyone who is curious.

There is something in between. For some matches, StatsBomb adds a snapshot to each event showing where the other players in the camera shot were standing. They call it **360 data**, and we will come back to it later in the course.

## What a match looks like as events

StatsBomb's record of that World Cup final has 4,407 rows, including the penalty shootout. Here are the most common kinds, with shots added at the bottom.

![Bar chart of the most common events in the 2022 World Cup final, led by 1,263 passes, with 38 shots](../../images/ch01-event-types.png)

A few of those names need explaining. A **ball receipt** is a player receiving a pass. A **carry** is a player moving with the ball at their feet. A **pressure** is a player closing down an opponent who has it.

Look at the bottom bar. There were 38 shots, and eight of those were penalties in the shootout. Shots get most of our attention, and they are fewer than one row in a hundred.

Now take 13 of the 4,407 rows, the ones for Di María's goal, and draw them.

![Six numbered actions on a pitch, from Nahuel Molina's pass to Ángel Di María's shot](../../images/ch01-di-maria-goal.png)

Every dot is a pair of numbers from the table: how far along the pitch, and how far across. Joining them up gives you the goal. You will make this picture yourself in the lesson.

## Who writes it all down?

People do, with help from software. Hudl, which owns StatsBomb, says it collects more than 3,400 events a match using computer vision and that human collectors check them ([Hudl StatsBomb](https://www.hudl.com/en_gb/products/statsbomb)).

That means somebody decided what counts. When does a dribble become a carry? Is a hopeful punt upfield a pass or a clearance? Each company writes its own rules, so two companies can watch the same match and report different totals, and both can be right by their own rules.

Here is how much a rule can move a number. How much of the ball did Argentina have in that final? One common way to answer is to take a team's share of all the passes.

| What we count | Argentina | France | Argentina's share |
|--|--|--|--|
| Every pass attempted | 693 | 570 | 54.9% |
| Only passes that reached a team-mate | 560 | 434 | 56.3% |

It is the same match and the same data. The answer changes because the question changed slightly. So when you quote a number, say where it came from and how it was counted. You will save yourself a lot of arguments.

## What the table can't see

Go back to the picture of Di María's goal. Alexis Mac Allister plays pass 2 in his own half. He then plays pass 5 from the edge of France's penalty area, about 50 metres further on and six seconds later.

No row says he sprinted. He didn't have the ball, so nothing was recorded. You can only tell because he turns up in two places.

A great deal of football lives in that gap. A striker drags a centre-back out of position. A midfielder stands in a passing lane, and the pass is never played. Event data is a record of the ball, so it is kindest to the players who touch it a lot. Keep that in mind each time a chart in this course seems to say that somebody did nothing.

## The data we use, and the deal that comes with it

StatsBomb sells data to clubs. It also gives a slice of it away for free, for research and for people who love the game. That slice is called [StatsBomb open data](https://github.com/statsbomb/open-data), and it is the only real football data in this course.

In return they ask you to name them as the source and show their logo on anything you publish. Their [user agreement](https://github.com/statsbomb/open-data/blob/master/LICENSE.pdf) also says you can't sell the data or pass copies of it around, and it asks you to register your details on their [resource centre](https://statsbomb.com/resource-centre/). Read it before you publish anything. It is short.

Every chart we make from real data carries the credit. When we use made-up numbers to practise on, the chart says "Made-up practice data", so you can always tell which is which.

## Your turn

1. **[Lesson](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/01-what-is-data/lesson.ipynb).** Read and edit a small table, then draw a made-up attack and two or three real goals. No coding needed. You will need a free Google account to run it.
2. **[Test](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/01-what-is-data/test.ipynb).** Seven questions. Wrong answers get a hint.
3. **[Answers](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/01-what-is-data/answers.ipynb).** For afterwards.

Next: [Chapter 2, getting started in Colab and just enough Python](../02-colab-and-python/chapter.md)

---

Data: [StatsBomb open data](https://github.com/statsbomb/open-data)

<img src="../../assets/statsbomb-logo.png" alt="Hudl StatsBomb" width="180">
