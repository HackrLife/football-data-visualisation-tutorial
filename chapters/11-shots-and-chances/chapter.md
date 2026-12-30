# Chapter 11: Shots and chances

[![Open the lesson in Colab](https://img.shields.io/badge/Open%20in%20Colab-Lesson-F47230?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/11-shots-and-chances/lesson.ipynb)
[![Open the test in Colab](https://img.shields.io/badge/Open%20in%20Colab-Test-257DE0?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/11-shots-and-chances/test.ipynb)
[![Open the answers in Colab](https://img.shields.io/badge/Open%20in%20Colab-Answers-00B894?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/11-shots-and-chances/answers.ipynb)

France lost the 2022 World Cup final on penalties after a 3-3 draw. They scored three times and very nearly won it at the end. They also went more than an hour without a single shot.

The score can't tell you that. Three charts can, and they are the ones you'll see most often after any big match: the shot map, the shots conceded map and the xG timeline. From this chapter on, we build real designs, one step at a time.

## First, what is xG?

**Expected goals**, or xG, gives every shot a number from 0 to 1 for how likely it was to be scored. A shot worth 0.2 is one you'd expect to go in twice in every ten tries.

The number comes from a model that has seen thousands of earlier shots and what became of them. [StatsBomb explain theirs here](https://www.hudl.com/blog/expected-goals-xg-explained). Most models look at the distance, the angle, the part of the body and the kind of pass that came before. StatsBomb add where the goalkeeper and the defenders were standing, and how high the ball was. All penalties get the same value, 0.78.

Can you trust it? You don't have to take anyone's word. Here are all 9,817 shots from the 2015/16 Premier League without penalties, sorted into groups.

![Bars showing how often shots in each xG group were scored, rising from 3% for the weakest chances to 67% for the best. A diamond on each bar marks the average xG, and it sits almost exactly on top](../../images/ch11-xg-check.png)

The bars are what happened. The diamonds are what the model said. Across a whole season they nearly touch.

That is a lot of shots, though. For one shot, or one match, anything can happen, and that's the first thing to remember with all three charts.

## 1. The need

| Chart | Who asks | The question |
|--|--|--|
| **Shot map** | A fan, or an analyst after a match | Where did the shots come from, and how good were they? |
| **Shots conceded map** | A coach, before or after a run of matches | Where do opponents get their shots against us? |
| **Cumulative xG timeline** | Anyone who missed the match | Who had the better chances, and **when**? |

## 2. What each one shows, and when not to use it

**The shot map** puts a dot where each shot was taken. The bigger the dot, the better the chance. It is about place and quality. It has no clock, so it can't tell you that a team did all its shooting in the last ten minutes. Leave it out if there were only four or five shots in total. A sentence will do.

**The shots conceded map** is the same picture seen from the other end. It works best over many matches, or as two maps side by side. Don't use it to judge a goalkeeper. It shows the chances they faced and says nothing about how well the ball was struck. (Chapter 26 has a chart for that.)

**The timeline** adds up each team's xG as the match goes on. It is about time, so it loses the places. Don't read it as who "deserved" to win. A team that is two goals up may stop attacking on purpose, and its line goes flat.

If you'd like to see how the professionals use one, Opta Analyst put a timeline in [their match reports](https://theanalyst.com/articles/manchester-city-vs-chelsea-stats-premier-league-december-2026).

## 3. The data

Everything here is in the StatsBomb event files from chapter 3. For each shot we need the place, the xG, the outcome, the team and the time.

- **Shot map and timeline:** the 2022 World Cup final, match 3869685.
- **Shots conceded:** Leicester City's 38 matches in the 2015/16 Premier League, the season they won it.

Two things get left out. The penalty shootout is period 5 in the file, and those kicks aren't part of the match. Own goals aren't there either, since nobody took a shot.

## 4. Setting it up

One row is a shot. Then each chart needs one extra step, and forgetting it is what goes wrong most often.

**Shot map: turn one team round.** StatsBomb records every team as attacking to the right. Without this, both sides shoot at the same goal.

```python
shots.loc[france, "across"] = 120 - shots["x"]
shots.loc[france, "down"] = 80 - shots["y"]
```

**Shots conceded: keep the other team's shots.** One sign separates attack from defence.

```python
against = events[(events["type.name"] == "Shot") & (events["team.name"] != TEAM)]
```

**Timeline: repair the clock.** In the final, the first half ended at 52:34 and the second half started again at 45:00. Minutes 45 to 52 happened twice. So we count how far into the period each shot was, and add everything that was played before.

## 5. Drawing it

The shot map is one idea. The area of the dot is the xG times a fixed number, so a chance twice as good gets twice the ink.

```python
ax.scatter(missed["across"], missed["down"], s=900 * missed["xg"], color=soft, edgecolor=strong, zorder=3)
ax.scatter(scored["across"], scored["down"], s=900 * scored["xg"], color=strong, edgecolor=INK, zorder=4)
```

The timeline is one idea too. Nothing changes between two shots, so we draw stairs and not slopes.

```python
timeline["so_far"] = timeline.groupby("team")["xg"].cumsum()
ax.step(ours["clock"], ours["so_far"], where="post")
```

The lesson builds all three from the first dot to the finished chart, with each new line explained. When you've done that, the finished versions are waiting in [`shot_charts.py`](../../charts/shot_charts.py), so next time it takes one line.

## 6. The finished charts, and how to read them

![Shot map of the 2022 World Cup final. Argentina have 20 shots worth 2.76 xG on the right, France 10 shots worth 2.27 on the left. The six goals are numbered with a key](../../images/ch11-shot-map.png)

Start with the big dots. France's biggest is the penalty spot, and it's really two dots in the same place, goals 3 and 6. Take those two penalties away and France are left with eight shots worth 0.71. Argentina without their penalty still have 1.97.

![Timeline of the same final. Argentina's line climbs from the fifth minute. France's stays at zero until the 68th minute, then jumps with Mbappé's three goals](../../images/ch11-xg-timeline.png)

Same match, and now you can see when. The orange line lies on the floor until the 68th minute. Then a penalty and a volley, less than two minutes apart. Look for three things on any timeline: long flat stretches, tall steps, and which line is higher at the end.

![Two maps of the shots Leicester conceded. Before New Year there were 248 shots, 24.4 xG and 23 goals. After it there were 265 shots, 18.6 xG and 9 goals](../../images/ch11-shots-conceded.png)

Leicester conceded 23 goals before New Year and nine after it, leaving penalties aside. The easy guess is that they gave away fewer shots. They didn't. They faced more, and poorer ones. Chances worth 0.3 or more fell from 19 to 8, and goals from close range in front of the posts fell from ten to one.

That explains part of it. Nine goals from 18.6 xG is still far fewer than you'd expect, and good goalkeeping, poor finishing and luck are all possible. The map can't separate them.

## 7. Change it to your team

Swap the match number for any match in the open data. Chapter 3 shows how to find one.

```python
from shot_charts import shot_map, xg_timeline

shot_map(3906390, "Your title", "2023 Women's World Cup final")
xg_timeline(3943043, "Your title", "Euro 2024 final")
```

For shots conceded, give it a team and a match list:

```python
from course_data import get
from shot_charts import shots_conceded, shots_conceded_map

table = shots_conceded("Aston Villa", get("matches/2/27.json"))
shots_conceded_map({"All season": table}, "Your title")
```

Look at the chart before you write the title. The one from my example won't be true of your match.

## 8. Common mistakes

| What you see | Why | The fix |
|--|--|--|
| Both teams shoot at the same goal | One team hasn't been turned round | `120 - x` and `80 - y` for one of them |
| Shots on the wrong wing | You turned x and forgot y | Turn both |
| Goals missing from the map | Two penalties on exactly the same spot | Number them, or say so |
| Far too many penalties | The shootout is still in there | `events["period"] < 5` |
| The timeline folds back on itself at half-time | The clock restarts at 45:00 | Count from the start of each period |
| Your total doesn't match another website | Each company has its own model, and some correct for rebounds | Say whose xG it is. The lesson shows [how StatsBomb handle rebounds](https://support.hudl.com/s/article/cumulative-expected-goals?language=en_US&topic=Statsbomb_Global_Football_Data_Glossary) |
| "They won the xG, so they should have won" | One match is a handful of shots | "They had the better chances" is all you can say |

## 9. Practice

1. **[Lesson](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/11-shots-and-chances/lesson.ipynb).** All three charts, built a piece at a time, each with something to change yourself.
2. **[Test](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/11-shots-and-chances/test.ipynb).** Eight exercises on Liverpool against Milan in 2005, including a saved penalty and its rebound.
3. **[Answers](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/11-shots-and-chances/answers.ipynb).** With the reasoning.

Before this: [Chapter 10, design basics and your first finished chart](../10-design-basics/chapter.md). Next: [Chapter 12, summing up a match](../12-match-summary/chapter.md)

---

Data: [StatsBomb open data](https://github.com/statsbomb/open-data).

<img src="../../assets/statsbomb-logo.png" alt="Hudl StatsBomb" width="180">
