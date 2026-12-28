# Chapter 3: Getting free football data and opening it

[![Open the lesson in Colab](https://img.shields.io/badge/Open%20in%20Colab-Lesson-F47230?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/03-getting-data/lesson.ipynb)
[![Open the test in Colab](https://img.shields.io/badge/Open%20in%20Colab-Test-257DE0?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/03-getting-data/test.ipynb)
[![Open the answers in Colab](https://img.shields.io/badge/Open%20in%20Colab-Answers-00B894?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/03-getting-data/answers.ipynb)

Germany beat Scotland 5-1 in the opening match of Euro 2024. Ask the data for that match's goals in the obvious way and it gives you five, all German. Scotland's goal has vanished.

It is in there. You have to know where to look, and why it wasn't where you expected. This chapter is about getting hold of real match data, opening it, and checking it before you believe it.

## Free to look at, free to use

Plenty of websites show football numbers. Being able to read a page doesn't mean you may copy it into your own work. Most sites have terms that say what you can do, and it is worth finding them before you build anything.

We use one source of real data in this course, StatsBomb open data, because its terms are written down and they allow what we want to do. In short:

- You can use it for research and out of interest in the game, and you can publish what you find.
- You name StatsBomb as the source and show their logo.
- You can't sell it, and you can't pass copies of the files around.
- They ask you to register your name and email on their [resource centre](https://statsbomb.com/resource-centre/).

That is my summary. The [agreement itself](https://github.com/statsbomb/open-data/blob/master/LICENSE.pdf) is the thing that counts, so read it before you publish.

It is a slice of what they collect, chosen by them. You will find complete men's and women's World Cups and Euros, some full league seasons, and a lot of matches from Lionel Messi's years at Barcelona. You won't find last weekend's game. When you plan a chart, check that the matches exist before you fall in love with the idea.

## Two kinds of file

Football data usually arrives in one of two shapes.

A **CSV** file is a table saved as plain text. Every line is a row, and commas mark the columns.

```
date,opponent,scored,conceded
2025-08-09,Hilltop,2,1
2025-08-16,Docklands,0,0
```

You can open it in a spreadsheet, and pandas reads it in one line.

A **JSON** file can hold boxes inside boxes. Here is part of a match, cut down.

```
{
  "match_date": "2024-07-14",
  "home_score": 2,
  "home_team": {
    "home_team_name": "Spain",
    "country": { "name": "Spain" }
  }
}
```

The home team isn't a single value. It is a box with more values in it. That suits football, where a pass has a receiver, a start and an end, and a yellow card has none of those. It doesn't fit in a table until it has been flattened, and pandas has a tool for that too.

## How StatsBomb's files fit together

Think of a set of drawers. You can't go straight to the match you want. You open one drawer to find the number of the next.

![Three steps: the competitions file gives 55 and 282, the matches file gives 3943043, the events file gives 3,304 rows](../../images/ch03-drawers.png)

First comes the list of competitions. Euro 2024 turns out to be competition 55, season 282. Those two numbers lead to a file with its 51 matches. In that file the final is match 3943043, and that number leads to its events.

In the lesson you will do this with four short lines of code. The same four lines work for every competition they have released.

## Check it before you chart it

When the file opens and the table looks right, it is tempting to start drawing. Take two minutes first.

Ask how big it is. A Euro with 24 teams has 51 matches. If your table has 38, something is missing.

Look at the column names, and at what kind of value each one holds. Dates that have been read as text can end up in the wrong order later on.

Then test it against something you already know. For a match, that is the score. Count the goals in the events and see whether you get the same answer.

This is where Scotland's goal comes in. It was an own goal by Antonio Rüdiger. A goal in StatsBomb's data is normally a kind of shot, and Scotland didn't take one. Own goals are filed as a separate event, called `Own Goal For`. Count only the shots and you will lose every own goal in the tournament. There were ten of them at Euro 2024.

Shootouts go wrong in the other direction. The 2022 World Cup final finished 3-3, and a simple count gives Argentina 7 and France 5, because every penalty in the shootout is recorded as a shot too. The file marks the shootout as period 5, so you can leave it out.

The data was right both times. The question we asked it was a little careless. You catch that by checking against the score, and nothing else on the screen will warn you.

## Ten tournaments, ten files

Once you can open one tournament you can open ten. This is the chart you will finish the lesson with.

![Bar chart of goals per match in ten tournaments, from 3.42 at Women's Euro 2025 to 2.19 at Copa América 2024](../../images/ch03-goals-per-match.png)

It takes ten small files and one loop. There is a bit of thinking to do afterwards, because a tournament with 31 matches can be pushed around by a few wild scorelines, and Women's Euro 2025 had four matches with seven goals or more. The lesson works out how much difference they made.

Tournament scores in these files include goals in extra time, so compare them with league averages only if you say so.

## Saving your work

You can save any table from Colab to your own computer. Keep StatsBomb's data for your own use and don't upload it anywhere public. If someone wants to repeat your chart, give them your code and a link to the [original files](https://github.com/statsbomb/open-data). That is better for them anyway, since StatsBomb corrects its data from time to time and they will get the latest version.

## Your turn

1. **[Lesson](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/03-getting-data/lesson.ipynb).** Open a small file, find a real final, check the score, compare ten tournaments.
2. **[Test](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/03-getting-data/test.ipynb).** Eight exercises, mostly on Women's Euro 2025.
3. **[Answers](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/03-getting-data/answers.ipynb).** With the reasoning.

Before this: [Chapter 2, getting started in Colab](../02-colab-and-python/chapter.md). Next: [Chapter 4, reading football data](../04-reading-data/chapter.md)

---

Data: [StatsBomb open data](https://github.com/statsbomb/open-data). Hilltop and Docklands are made up.

<img src="../../assets/statsbomb-logo.png" alt="Hudl StatsBomb" width="180">
