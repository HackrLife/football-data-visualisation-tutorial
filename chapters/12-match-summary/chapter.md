# Chapter 12: Summing up a match

[![Open the lesson in Colab](https://img.shields.io/badge/Open%20in%20Colab-Lesson-F47230?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/12-match-summary/lesson.ipynb)
[![Open the test in Colab](https://img.shields.io/badge/Open%20in%20Colab-Test-257DE0?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/12-match-summary/test.ipynb)
[![Open the answers in Colab](https://img.shields.io/badge/Open%20in%20Colab-Answers-00B894?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/12-match-summary/answers.ipynb)

You've seen the first of these charts on television at every half-time. Two teams, a column of numbers, a bar growing out on each side. It looks like the simplest graphic in football. It's also an easy one to get wrong.

The second one is the table people argue over: three players, ten numbers, who's better? This chapter builds both.

## 1. The need

| Chart | Who asks | The question |
|--|--|--|
| **Match stats bars** | A fan, a presenter, anyone writing a match report | How did the two teams compare in this match? |
| **Player comparison table** | A fan, a scout, a journalist | How do a few players compare, number by number? |

## 2. What each one shows, and when not to use it

**Match stats bars** put the same number for two teams side by side, one row for each. A reader takes in the whole match in a few seconds. Leave them out when you have one point to make. If your story is that Spain had better chances, a shot map shows it and eight rows of bars bury it.

**A comparison table** gives the actual numbers and lets the reader pick the ones they care about. It works for two to four players in the same position. With ten players nobody can hold it in their head, and a scatter chart (chapter 20) does better. Don't put a striker next to a centre-back. Every row would be about their jobs, and none about how well they do them.

Neither chart says **why**. They tell you where to look next.

## 3. The data

StatsBomb's open data has no file of match statistics. It has a list of everything that happened, and we count. That's more work, and it means you know exactly what each number is.

- **Match stats:** the Euro 2024 final, Spain 2-1 England, match 3943043.
- **Player table:** Harry Kane, Jamie Vardy and Sergio Agüero in the 2015/16 Premier League. That takes all 108 matches that Tottenham, Leicester and Manchester City played.

You won't find possession in our chart. The open data doesn't give a percentage, and there is more than one way to work it out. Completed passes do a similar job, and nobody has to guess what they mean.

## 4. Setting it up

**Write a rule for each number.** A rule gives True or False for every row in the match, and adding up the Trues counts them.

```python
rules = pd.DataFrame({
    "Shots": kind == "Shot",
    "Shots on target": events["shot.outcome.name"].isin(["Goal", "Saved", "Saved to Post"]),
    "Passes completed": (kind == "Pass") & events["pass.outcome.name"].isna(),
})
stats = rules.groupby(events["team.name"]).sum().T
```

Look at the last rule. StatsBomb only writes an outcome for a pass that **failed**, so a completed pass is an empty box. If you go looking for the word "Complete" you'll find nothing.

| | Spain | England |
|--|--|--|
| Shots | 16 | 9 |
| Shots on target | 6 | 3 |
| Passes completed | 518 | 254 |

**For the match, turn each row into shares.** Spain had 16 of the 25 shots, so 64%.

```python
share = stats.div(stats.sum(axis=1), axis=0)
```

**For players, divide by minutes.** Chapter 6 did this. Kane played over 1,000 minutes more than Agüero, so season totals would mostly show who played.

```python
rates = totals.div(totals["minutes"], axis=0) * 90
```

One row is different. The xG of an average shot is xG divided by **shots**. Minutes have nothing to do with it.

## 5. Drawing it

Here is why the shares matter. Both sides of this picture hold the same eight rows.

![On the left, counts on one axis: 518 passes flatten everything else to a sliver. On the right, each row shows the two teams' shares and all eight rows can be read](../../images/ch12-one-ruler.png)

On the left, passes and corners share one ruler, and all you learn is that there are more passes than corners in a football match. On the right each row has its own.

The bars then start at a gap in the middle, which is where the words go. A bar with a negative length grows to the left.

```python
ax.barh(row, -share.loc[name, "Spain"], left=-gap, color=BLUE)
ax.barh(row, share.loc[name, "England"], left=gap, color=ORANGE)
```

The table is `ax.text` in a loop inside a loop, with a thin bar under each number to show how close it is to the highest in the row.

```python
for row, name in enumerate(table.columns):
    for place, value in enumerate(table[name]):
        ax.text(place, row - 0.1, f"{value:.2f}")
        ax.barh(row + 0.2, 0.8 * value / table[name].max(), left=place, height=0.13)
```

The lesson builds both from nothing. The finished versions are in [`match_charts.py`](../../charts/match_charts.py).

## 6. The finished charts, and how to read them

![Match stats bars for the Euro 2024 final. Spain have the higher number in seven rows, including 1.79 xG to 0.73 and 518 completed passes to 254. England made 165 pressures to Spain's 162](../../images/ch12-match-stats.png)

Read the strong colour first. It's nearly all on one side. Then look for the row that breaks the pattern: pressures, 165 against 162.

Level, then? Not really. Spain tried 592 passes and England 323, so England had many more chances to press. For every 100 passes the other team tried, Spain made 50 pressures and England 28. The row that looked even was one of the biggest differences in the match.

![Comparison table. Kane 25 goals, Vardy 24, Agüero 24. Without penalties and per 90 minutes: 0.51, 0.51 and 0.73. Vardy's average shot was the best at 0.16 xG](../../images/ch12-comparison-table.png)

Read along the lines and never down them. The first line says the three had the same season. The second says they didn't. Leave out penalties and Agüero scored 0.73 goals every 90 minutes, against 0.51 for the other two. He got there in about 2,500 minutes, and they both played well over 3,000.

Then the shots. Agüero took the most, over four in every 90 minutes. Vardy took the fewest, and his were the best, worth 0.16 xG each. Two ways to score 24 goals.

The strong colour marks the **highest** number, and highest isn't always best. Vardy made the most pressures in a Leicester side that had 43% of the passes in its matches. He had more to press.

## 7. Change it to your team

A match takes one line. Find the number as in chapter 3.

```python
from match_charts import match_stats_bars

match_stats_bars(3869685, "Your title", "2022 World Cup final", teams=["Argentina", "France"])
```

To choose your own rows, make the table yourself and hand it over in place of the number.

```python
from course_data import get
from match_charts import player_totals, per_90, comparison_table

totals = player_totals("Barcelona", get("matches/11/27.json"))
two = per_90(totals.loc[["Lionel Messi", "Neymar"]])
comparison_table(two[["shots", "led_to_shot", "dribbles"]], "Your title", "La Liga 2015/16, per 90 minutes")
```

Pick your rows before you look at the numbers. If you choose them afterwards, you'll pick the ones that agree with you.

## 8. Common mistakes

| What you see | Why | The fix |
|--|--|--|
| One huge bar and seven slivers | Different things on one axis | Turn each row into shares |
| 1 against 0 looks like a thrashing | A share of a tiny total | Always print the real numbers, or drop the row |
| No completed passes at all | You looked for the word "Complete" | `.isna()`, the empty box |
| Your numbers don't match another website | Companies define shots on target, tackles and dribbles in their own way | Say whose data it is, and never mix two in one chart |
| Whoever played most wins every row | Season totals | Per 90, with the minutes printed under the name |
| A substitute tops the table | Per 90 from a handful of minutes | Set a minimum, as in chapter 6 |
| Everything is bold | You marked more than one thing in each row | One strong colour, for the highest |
| "He worked hardest" | The title says more than the table does | Say what was counted |

## 9. Practice

1. **[Lesson](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/12-match-summary/lesson.ipynb).** Both charts, built a piece at a time. The second example opens 108 matches, so let it run for a few minutes.
2. **[Test](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/12-match-summary/test.ipynb).** Eight exercises: the 2023 Women's World Cup final, then Messi, Suárez and Neymar.
3. **[Answers](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/12-match-summary/answers.ipynb).** With the reasoning.

Before this: [Chapter 11, shots and chances](../11-shots-and-chances/chapter.md). Next: chapter 13, passes.

---

Data: [StatsBomb open data](https://github.com/statsbomb/open-data).

<img src="../../assets/statsbomb-logo.png" alt="Hudl StatsBomb" width="180">
