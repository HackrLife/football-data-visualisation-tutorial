# Chapter 8: Choosing the right analysis and chart

[![Open the lesson in Colab](https://img.shields.io/badge/Open%20in%20Colab-Lesson-F47230?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/08-choosing-charts/lesson.ipynb)
[![Open the test in Colab](https://img.shields.io/badge/Open%20in%20Colab-Test-257DE0?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/08-choosing-charts/test.ipynb)
[![Open the answers in Colab](https://img.shields.io/badge/Open%20in%20Colab-Answers-00B894?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/08-choosing-charts/answers.ipynb)

Bayer Leverkusen went through the 2023/24 Bundesliga without losing. Which chart would you draw?

You can't say yet, and that is the point. Nobody has asked you anything. Are we wondering who scored the goals, whether it was luck, or when it became obvious? Each of those has a natural chart, and it's a different one each time.

Many people start from the other end. They see a good-looking radar, want to make one, and go hunting for numbers to put in it. This chapter is the other way round.

## What are you comparing?

Every football chart compares something. Once you can name the kind of comparison, there are only a few sensible pictures left.

| You want to see | An example | One row is | Start with | Practised in |
|--|--|--|--|--|
| **A ranking** | Who made the most tackles? | a player | Sorted bars | Chapter 19 |
| **A relationship** | Do players who shoot more score more? | a player | Scatter | Chapter 20 |
| **Change over time** | Has the team's xG been rising? | a match | Line | Chapter 21 |
| **A spread** | How good was a typical shot? | a shot | Histogram, or a dot for each | Chapter 20 |
| **A share** | How were the goals split up? | a group | Bars showing percentages | Chapter 24 |
| **A place** | Where did the shots come from? | a shot | A pitch | Chapters 11 to 18 |

Read the third column again. It is the one people skip. Get "one row is" right and the drawing is usually a single line of code. Get it wrong and nothing you do to the chart will help.

## One season, four charts

Here are four of those questions, asked of the same Leverkusen season.

![Four small charts of Leverkusen's season: bars of the top scorers, a scatter of shots and goals, two running total lines and a histogram of shot quality](../../images/ch08-four-questions.png)

Each one hides what the others show. The bars tell you Boniface scored most, and say nothing about how many shots he needed. The scatter shows Jonas Hofmann taking 62 shots for 4 goals, and you'd never find him in a list of top scorers. The lines tell you when, and the histogram tells you what an ordinary shot looked like, which was a long way from a good chance.

None of the four is the best chart. Each is the best answer to its own question.

(They finished with 89 goals. The charts use 86, because three were own goals by the other side.)

## Why bars turn up so often

In 1984 William Cleveland and Robert McGill [tested how well people read different kinds of chart](https://doi.org/10.1080/01621459.1984.10478080). People judged positions along a shared scale more accurately than lengths that didn't line up, and more accurately than angles. Areas and shades of colour sit further down their list.

That gives you a useful rule of thumb. Put the comparison that matters most on a shared scale, as bars or dots. Use size and colour for the extras.

It is also the trouble with pie charts. Two slices, 16% and 13%, look about the same. As two bars you see it straight away. If you have two or three slices a pie does no harm. Leverkusen had 16 scorers.

## Four ways to go wrong

**Cutting the bottom off a bar.** You read a bar by its length, so the length has to be honest.

![Two bar charts of 86 goals and 73 expected goals. With the axis starting at 70 the first bar looks six times as tall, and starting at zero it is about a fifth taller](../../images/ch08-cut-axis.png)

Bars start at zero. Lines and dots are read by position, so they can start wherever suits the numbers.

**Joining things that have no order.** A line says "this came after that". It works for matches and months. Draw a line from Wirtz to Grimaldo to Frimpong and you suggest a journey that never happened.

**Two scales on one chart.** Goals on the left axis, passes on the right. By stretching either side you can make the lines cross wherever you want. Draw two charts, one above the other.

**Too many colours.** If all twenty teams have their own colour, nobody can find anything. Colour the one you are talking about and leave the rest grey.

## Sometimes it isn't a chart

If the answer is one number, write the number. "Arsenal had the better chances in 31 of their 38 matches" doesn't need a picture to be understood.

If people will want to look up exact values, give them a small table. A chart is for seeing a shape: a gap, a climb, a cluster, somebody standing on their own.

## Your turn

1. **[Lesson](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/08-choosing-charts/lesson.ipynb).** The same numbers drawn three ways, the four Leverkusen charts, and two bad charts to repair.
2. **[Test](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/08-choosing-charts/test.ipynb).** Eight exercises on Arsenal's 2003/04 league season, another one without a defeat.
3. **[Answers](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/08-choosing-charts/answers.ipynb).** With the reasoning.

Before this: [Chapter 7, asking a good football question](../07-questions/chapter.md). Next: [Chapter 9, turning analysis into insight](../09-insight/chapter.md)

---

Data: [StatsBomb open data](https://github.com/statsbomb/open-data).

<img src="../../assets/statsbomb-logo.png" alt="Hudl StatsBomb" width="180">
