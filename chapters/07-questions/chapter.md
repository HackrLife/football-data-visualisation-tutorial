# Chapter 7: Asking a good football question

[![Open the lesson in Colab](https://img.shields.io/badge/Open%20in%20Colab-Lesson-F47230?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/07-questions/lesson.ipynb)
[![Open the test in Colab](https://img.shields.io/badge/Open%20in%20Colab-Test-257DE0?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/07-questions/test.ipynb)
[![Open the answers in Colab](https://img.shields.io/badge/Open%20in%20Colab-Answers-00B894?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/07-questions/answers.ipynb)

Spain tried 1,068 passes against Morocco at the 2022 World Cup. Morocco tried 365. After two hours it was 0-0, and Morocco won on penalties.

So did Spain play well? You could argue about that all evening. Now try this one: did Spain have more shots on target than Morocco? No. They had one, and Morocco had two.

Both are fair things to wonder about. Only the second can be settled by a table. This chapter is about getting from the first kind of question to the second kind without losing what made you curious.

## The trouble with "best"

Here is a made-up club, Riverside Rovers, choosing a player of the season.

![One vague question turned into four: most goals is Amara, most goals per 90 is Dita, most completed passes is Chidi, most tackles is Bola](../../images/ch07-one-question-four-answers.png)

Four people could each bring a number and each be right. They aren't disagreeing about the numbers. They have answered different questions, because "best" let them.

Listen for words like that: best, good, dominant, in form, clinical, deserved. Each one hides a decision about what to count. Make the decision yourself, in the open.

## Four blanks

I fill in four blanks before I write any code for a chart.

| Blank | Vague | Better |
|--|--|--|
| **Who or what?** | strikers | forwards with 900 minutes or more |
| **What do I count?** | good finishing | goals for every 100 shots, penalties left out |
| **Which matches?** | lately | the 2015/16 Premier League season |
| **Compared with what?** | (nothing) | the average of the same group |

Read the right-hand column as one sentence and you have your question.

The last blank is the one people forget. "He scored from 14% of his shots" means very little until you know what the others did.

It looks fussy written down like this. But those four answers are also the title, the subtitle and the small print of your chart. You would have to write them sooner or later.

## Can this data answer it?

Some good questions can't be answered with the data you have. Find out early.

| You want to know | Where to look |
|--|--|
| Scores, dates, stadiums, referees | The matches file |
| Who was in the squad, who started | The line-ups file |
| Passes, shots, tackles, and where and when they happened | The events file |
| Where the other players were standing | 360 data, for some matches |
| How far or how fast someone ran | Tracking data. StatsBomb's open files don't have it |
| Whether a player was tired, or what the coach had asked for | No table. Ask the people who were there |

If your question lands in one of the last two rows, there may be a neighbour that you can answer. "Did the full-back get tired?" can't be counted. "Did he make fewer runs with the ball after the hour?" can. It isn't the same question, so don't put the first one in the title of a chart about the second.

## One match, five ways to ask

Back to Spain and Morocco. "Did Spain dominate?" can be turned into at least five counts.

![Five bars splitting Spain and Morocco: Spain well ahead on passes and shots, Morocco ahead on shots on target and just ahead on expected goals](../../images/ch07-spain-morocco.png)

The last bar uses **expected goals**, or xG. It gives every shot a number from 0 to 1 for how likely a shot like that is to be scored, so a tap-in counts for more than a hopeful effort from 35 yards. StatsBomb supply it with each shot and [explain it here](https://www.hudl.com/blog/expected-goals-xg-explained). Chapter 11 looks at it closely.

Spain dominated the ball. They didn't dominate the chances. If you had drawn only the top bar, or only the fourth, you could have told whichever story you liked.

When versions of a question disagree like this, show the disagreement. It is usually the most interesting thing you have.

## Decide first, look second

This is the habit I'd most like you to take from this chapter. Fill in the blanks before you see the answer.

If you look first, it is very easy to choose the count, the matches or the minimum that happens to make your favourite player look good. You may not even notice that you are doing it. We saw in chapter 6 how four different minimums gave four different top shooters.

So write the card, make a guess, then run the code. If you change the card afterwards, that's allowed. Just say so.

## An old argument

Do teams with more of the ball win? On a card it looks like this.

- **Who or what:** the team that tried more passes in each match
- **What I count:** how many of them won, drew and lost
- **Which matches:** all 64 at the 2022 World Cup, with shootouts left out
- **Compared with:** the other team in the same match

What would you guess, out of 64?

![64 matches as dots in three rows, showing 24 wins, 15 draws and 25 defeats for the team with more passes](../../images/ch07-pass-share-results.png)

They won 24, drew 15 and lost 25. Spain had 81% of the passes twice. They beat Costa Rica 7-0 and lost 2-1 to Japan.

Be careful what you do with that. It answers the question on the card. It doesn't say that having the ball is bad for you, since a team that goes behind will often have more of the ball *because* it is behind. We'll test that in chapter 9.

And change one blank, the matches, and you get another answer. At the 2023 Women's World Cup the team with more passes won 38, drew 12 and lost 13, with one match level on passes.

## Your turn

1. **[Lesson](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/07-questions/lesson.ipynb).** The Rovers vote, Spain against Morocco, then all 64 matches.
2. **[Test](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/07-questions/test.ipynb).** Eight exercises, ending with Women's Euro 2025.
3. **[Answers](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/07-questions/answers.ipynb).** With the reasoning.

Before this: [Chapter 6, setting data up](../06-setting-up/chapter.md). Next: [Chapter 8, choosing the right analysis and chart](../08-choosing-charts/chapter.md)

---

Data: [StatsBomb open data](https://github.com/statsbomb/open-data). Riverside Rovers are made up.

<img src="../../assets/statsbomb-logo.png" alt="Hudl StatsBomb" width="180">
