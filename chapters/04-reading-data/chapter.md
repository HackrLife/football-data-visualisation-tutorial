# Chapter 4: Reading football data

[![Open the lesson in Colab](https://img.shields.io/badge/Open%20in%20Colab-Lesson-F47230?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/04-reading-data/lesson.ipynb)
[![Open the test in Colab](https://img.shields.io/badge/Open%20in%20Colab-Test-257DE0?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/04-reading-data/test.ipynb)
[![Open the answers in Colab](https://img.shields.io/badge/Open%20in%20Colab-Answers-00B894?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/04-reading-data/answers.ipynb)

In the 29th minute of the 2023 Women's World Cup final, Lucy Bronze carried the ball off England's right wing and into the centre circle. She lost it there. Eleven seconds after Spain picked it up, Olga Carmona had scored the only goal of the game.

The data file for that match has 3,581 rows. The goal and everything that led to it fits in about fifteen of them. This chapter is about finding those fifteen and reading them.

## Three files, three jobs

You met the drawers in chapter 3. Here is what each one is good for.

**Matches.** One row for each game: the date, the teams, the score, the stage of the competition. Use it to find a game, and to check your work against the score.

**Line-ups.** Everyone named in each squad, with shirt numbers, the positions they played and when. Use it to find out who was on the pitch.

**Events.** One row for each thing that happened, in order. Nearly every chart in this course starts here.

## An event is a sentence

Every event says who did what, where and when. This is Bronze setting off, with the columns that matter.

| Column | Value |
|--|--|
| `minute`, `second` | 28, 12 |
| `team.name` | England Women's |
| `player.name` | Lucy Bronze |
| `type.name` | Carry |
| `location` | [27.6, 70.4] |
| `carry.end_location` | [62.3, 38.4] |

Put it into words. "After 28 minutes and 12 seconds, Lucy Bronze of England ran with the ball from (27.6, 70.4) to (62.3, 38.4)." If you can say a row out loud like that, you have understood it.

The type of event is the verb. The common ones are `Pass`, `Ball Receipt*` (taking a pass), `Carry` (moving with the ball), `Pressure` (closing somebody down), `Ball Recovery` (picking up a loose ball) and `Shot`.

Most of the 120 columns belong to one kind of event only. A pass has a receiver and a shot has an outcome, so on any one row most of the columns are empty. That's normal.

There is also a column called `possession`. It is a counter that goes up as the ball changes hands, so every event in one attack carries the same number. Filter on it and you have the whole move in order.

## Where on the pitch

`location` is two numbers, x and then y.

![A pitch with its corners numbered from (0, 0) at the top left to (120, 80) at the bottom right](../../images/ch04-pitch-numbers.png)

**x** goes from 0 at a team's own goal line to 120 at the goal they attack. **y** goes from 0 to 80 across the pitch.

Look at which way y runs. It starts at the top, like the lines on this page, so the left wing is near 0 and the right wing is near 80. Most drawing tools expect the opposite. Forget to turn the axis over and all your left backs become right backs.

The numbers are the same for every match, whatever the size of the real pitch. One unit is about a yard, which is good enough for a feel of distance.

Other companies use other scales. If you ever mix sources, look this up before you draw anything.

## Everybody attacks to the right

This one surprises nearly everyone.

Teams change ends at half-time. In StatsBomb's data they don't. Each event is written from the point of view of the team doing it, and that team always attacks towards x = 120. Both teams, both halves.

If you are drawing one team, this is a gift. A right winger's touches all land on one side, and you never have to think about which half it was.

With two teams it needs care. Bronze's pass was blocked by Aitana Bonmatí. The ball was in one place, but the two rows disagree about where that was.

![Two pitches. In England's view the pass ends at (65.0, 35.9). In Spain's view the block is at (55.1, 44.2)](../../images/ch04-two-views.png)

Neither is wrong. They are looking from opposite ends. To put two teams on one pitch, turn one of them round:

```python
def turn_round(spot):
    return [120 - spot[0], 80 - spot[1]]
```

Both numbers change. If you turn x round and forget y, the player ends up on the wrong wing, and the chart will look perfectly believable.

## When it happened

You know from chapter 3 that minutes are counted once they are complete, so 28:29 is the 29th minute.

There is one more thing to know. The clock goes back at half-time. A first half with five added minutes runs up to 49:59, and then the second half starts again at 45:00. So "minute 47" can mean two different moments. The `period` column tells you which, and chapter 5 shows what goes wrong if you ignore it.

## Reading the goal

Put all that together and you can draw the goal from the file. England's run has been turned round so that everything points Spain's way.

![A pitch showing Bronze's run from the wing into the centre circle in orange, and Spain's move through the area she left in blue](../../images/ch04-carmona-goal.png)

Follow the orange line in, then the blue lines out. Mariona Caldentey received the ball about ten units from where Bronze had begun her run, twelve seconds after she began it.

I like this goal as an example because it shows what event data does well, and where it stops. You can see everywhere the ball went. You can't see the players who never touched it. Whether an England midfielder should have dropped into that space is a good question, and these rows can't answer it.

## Your turn

1. **[Lesson](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/04-reading-data/lesson.ipynb).** Put touches on a pitch, find out who played, then follow Carmona's goal from start to finish.
2. **[Test](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/04-reading-data/test.ipynb).** Eight exercises, ending with a goal from the Women's Euro 2022 final.
3. **[Answers](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/04-reading-data/answers.ipynb).** With the reasoning.

StatsBomb explains every column in its [event guide](https://github.com/statsbomb/open-data/tree/master/doc). Keep it open in another tab. Nobody remembers all of them.

Before this: [Chapter 3, getting free football data](../03-getting-data/chapter.md). Next: [Chapter 5, cleaning, sorting and filtering](../05-cleaning/chapter.md)

---

Data: [StatsBomb open data](https://github.com/statsbomb/open-data).

<img src="../../assets/statsbomb-logo.png" alt="Hudl StatsBomb" width="180">
