# Chapter 9: Turning analysis into insight

[![Open the lesson in Colab](https://img.shields.io/badge/Open%20in%20Colab-Lesson-F47230?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/09-insight/lesson.ipynb)
[![Open the test in Colab](https://img.shields.io/badge/Open%20in%20Colab-Test-257DE0?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/09-insight/test.ipynb)
[![Open the answers in Colab](https://img.shields.io/badge/Open%20in%20Colab-Answers-00B894?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/09-insight/answers.ipynb)

Thirteen goals at Euro 2024 were scored in added time at the end of the second half. For the minutes played, goals came more than twice as fast as in the rest of the half.

It is tempting to stop there. Tired legs, lost heads, a nice orange chart. But the number doesn't say any of that. It says 13.

This chapter is about the gap between a number and what you say about it. It is where most mistakes in football analysis are made, including by people whose code is perfect.

## Five questions

Before I write a title, I put the number through these.

1. **What do I see?** Only the count, in plain words.
2. **Compared with what?** A number on its own can't be high or low.
3. **Could it be luck?** The fewer things you counted, the more likely that is.
4. **What else could explain it?** Try to think of at least one reason that has nothing to do with yours.
5. **So what can I say?** One sentence that is still true after the first four.

## Luck is bigger than you think

Say a striker takes ten shots, each with a one in ten chance, and scores none. Is something wrong?

The chance of an ordinary striker missing all ten is 0.9 multiplied by itself ten times, which is about 35%. So more than one in three would have the same run without anything being wrong.

![1,000 simulated strikers of equal skill. After ten shots each, 345 have no goals. After 100 shots each nobody is on zero, but totals still range from 2 to 20](../../images/ch09-luck.png)

These thousand strikers don't exist. I gave them all the same skill, so every difference in the picture is luck. After ten shots it is hopeless trying to rank them. After 100 it is better, and still not good: most end up somewhere between 5 and 15 goals.

Keep that picture in mind the next time somebody is "in form" after three matches.

## Look at football you haven't seen yet

Back to those late goals. If added time at Euro 2024 were no different from any other part of the second half, you would get 13 or more goals less than one time in a hundred. That sounds like proof.

There's a catch. We only tested it because it looked odd. Stare at enough charts and something will look odd by luck alone. So the fair test is to take the same question to matches you haven't looked at.

Here are nine tournaments.

![Goals per 90 before and after the clock reaches 90 at nine tournaments. After is far higher at the 2018 World Cup, the 2024 Copa América and Euro 2024, lower at Euro 2020 and the 2023 Women's World Cup, and close at the rest](../../images/ch09-added-time.png)

Euro 2024 isn't alone. The 2018 World Cup looks the same. Then Euro 2020 points the other way, and so does the 2023 Women's World Cup. Look at the right-hand column too: some of these diamonds are resting on five goals.

Take Euro 2024 out, since that's where the idea came from, and put the other eight together. You get 2.65 goals per 90 before the clock reaches 90, and 3.05 after it. That is about 15% more. It might be real. It isn't a doubling, and nobody has shown that anybody's head was lost.

## Which way round is it?

In chapter 7, the team with more passes at the 2022 World Cup lost 25 matches and won 24. One reading is that having the ball doesn't help. Another is that it runs backwards: teams that are losing end up with the ball.

You can test the second one. Compare teams with themselves, in the same match, when the score is level and when they are behind. That way it doesn't matter who is a good side and who isn't.

![Share of the passes when level against when behind, for 64 cases at the 2022 World Cup. 59 are above the line, meaning more of the ball when behind](../../images/ch09-behind.png)

In 59 of 64 cases the team had a bigger share of the passes when it was behind. On average it went from 45% to 57%.

I ran the same check on eight other tournaments and it pointed the same way in all of them, though not always so strongly. A [study of 32 matches in South Africa's Premier Soccer League](https://pmc.ncbi.nlm.nih.gov/articles/PMC6458569/) fits with it as well: the teams that lost had 52% of the ball on average, and the winners 48%.

So a table that says "teams with more possession lose more" may partly be telling you that losing teams get more possession. Two things that go together don't tell you which one came first. For that you have to look at the order they happened in, or find a comparison that keeps everything else the same.

Even now there's something we can't say. Does the losing side take the ball, or does the winning side sit back and let them have it? Passes won't tell you.

## Pick your words

The same result can be written in ways that claim very different things.

| You wrote | What it claims | Is that what you have? |
|--|--|--|
| At the 2022 World Cup, teams usually had more of the ball when behind | What was counted, and where | Yes |
| Teams tend to have more of the ball when behind | A pattern beyond this tournament | Fair, after checking nine of them |
| Going behind makes teams play better | A cause, and a judgement | No |
| Possession is worthless | Something nobody counted | No |

The first two lines are what I would call an insight. They're plain, they're true, and somebody could use them. The next time you see a losing side with 65% of the ball, you'll know not to be too impressed.

Say how big the thing is, say how much football it comes from, and mention the part you don't know. It takes one extra sentence, and it's the reason people will trust the next chart you make.

And leave out the ones that don't hold up. If question two or three finishes off your title, it was never going to be a good one. Nobody will miss it.

## Your turn

1. **[Lesson](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/09-insight/lesson.ipynb).** Simulated strikers, the late goals of Euro 2024, and who has the ball when they're losing.
2. **[Test](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/09-insight/test.ipynb).** Eight exercises. The last four check the World Cup result on Women's Euro 2025.
3. **[Answers](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/09-insight/answers.ipynb).** With the reasoning.

Before this: [Chapter 8, choosing the right analysis and chart](../08-choosing-charts/chapter.md). Next: [Chapter 10, design basics and your first finished chart](../10-design-basics/chapter.md)

---

Data: [StatsBomb open data](https://github.com/statsbomb/open-data). The strikers in the first picture are simulated.

<img src="../../assets/statsbomb-logo.png" alt="Hudl StatsBomb" width="180">
