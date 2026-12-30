# Chapter 10: Design basics and your first finished chart

[![Open the lesson in Colab](https://img.shields.io/badge/Open%20in%20Colab-Lesson-F47230?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/10-design-basics/lesson.ipynb)
[![Open the test in Colab](https://img.shields.io/badge/Open%20in%20Colab-Test-257DE0?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/10-design-basics/test.ipynb)
[![Open the answers in Colab](https://img.shields.io/badge/Open%20in%20Colab-Answers-00B894?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/10-design-basics/answers.ipynb)

Ask Python to plot the 103 goals from the 2025 Women's Euro and you get the picture on the left. The one on the right takes a bit more code, and you'll write all of it.

![The same 103 goals drawn twice. On the left a plain plot of blue dots with numbered axes. On the right the goals sit on a pitch, with the 12 from outside the penalty area in orange](../../images/ch10-before-after.png)

Same goals, same positions. The left one makes you do the work. The right one has done it for you.

Everything until now in this course has used my drawing code, so that you could think about football first. In this chapter you write that code yourself. After it, nothing on a chart will be there by magic.

## The pitch is only shapes

StatsBomb's pitch is 120 long and 80 wide. The whole thing is rectangles, a line, a circle and two bits of circle.

| Piece | Starts at | Size |
|--|--|--|
| Pitch | (0, 0) | 120 by 80 |
| Penalty area, right | (102, 18) | 18 by 44 |
| Six-yard box, right | (114, 30) | 6 by 20 |
| Goal, right | (120, 36) | 8 across the mouth |
| Penalty spot, right | (108, 40) | a dot |
| Centre circle | centre (60, 40) | 10 from middle to edge |

In code, a penalty area is one line: the corner, then the width, then the height.

```python
ax.add_patch(Rectangle((102, 18), 18, 44, fill=False))
```

Two mistakes catch nearly everyone. The first is a pitch that has been stretched, which you'll spot because the centre circle turns into an egg. `ax.set_aspect("equal")` fixes it. The second is worse because it still looks fine. StatsBomb counts y from the **top** of the pitch, and Python counts from the bottom. Forget to turn the axis over and every left winger is playing on the right.

For shots and goals I like to turn the pitch so that the goal is at the top. You only need one end of it, and it fits a phone screen better. All you do is swap the two numbers: y goes across and x goes up.

## Six things a finished chart needs

![The finished chart with six numbered parts: title, subtitle, pitch, coloured dots, legend and credit](../../images/ch10-anatomy.png)

1. **A title that says what you found.** "Goal locations, Women's Euro 2025" describes the chart. "Only 12 of the 103 goals came from outside the box" tells me something. Then check it, because a title is a claim.
2. **A subtitle that says what I'm looking at.** Which competition, which season, and what has been left out. Here the penalties are in. Without them it would be 12 of 95, so I have to say.
3. **A quiet background.** The pitch is there so you know where you are. Pale grey, thin lines, and no more than that.
4. **Colour used for the answer.** Soft blue for the goals that give context, orange for the 12 we're talking about. If everything is bright, nothing stands out.
5. **A legend, or labels.** If there are only two or three things to name, writing next to them is even better than a legend, because nobody has to look back and forth.
6. **A credit.** Where the numbers came from and who made it. StatsBomb gives this data away for free and asks for its name and logo in return. Your name goes there too. Charts travel further than the post they were in.

What isn't on the list matters as well. No shadows, no 3D, no grass texture, no player photo behind the dots. Take away anything that doesn't help somebody read it.

## Colours everyone can see

About [1 in 12 men and 1 in 200 women](https://www.colourblindawareness.org/colour-blindness/) are colour blind. If a thousand men see your chart, that is around eighty of them. Red against green is the pair to avoid, and football charts use it all the time for good and bad.

![Red and green dots next to orange and blue dots, each shown with typical colour vision and as simulated for someone without green vision. The red and green dots turn the same brown, and the orange and blue ones stay apart](../../images/ch10-colour-blind.png)

(The right-hand side is a simulation, made with [the method of Machado, Oliveira and Fernandes](https://doi.org/10.1109/TVCG.2009.113).)

This course uses blue and orange for that reason. Go one step further and never let colour do the job alone. In our chart the orange dots are also bigger, and the line of the penalty area tells you the same story in black and white.

Then there is contrast. Pale grey words look smart on a big screen and disappear on a phone outdoors. The web has [a standard for text](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html), a score of at least 4.5 against the background, and the lesson has a small function that works it out for any colour. The dark ink used here scores 15 on white. The soft blue scores 1.5, so it fills shapes and never writes words.

## Test it on your phone

Save the picture, send it to yourself and open it on your phone without zooming. Can you read the smallest words? Show it to somebody for five seconds and ask what it said. If they tell you about the colours and not the goals, the title needs work.

## Your turn

1. **[Lesson](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/10-design-basics/lesson.ipynb).** Draw a pitch from nothing, take the goals chart from plain to finished in four steps, then open the course's own drawing file and read it line by line.
2. **[Test](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/10-design-basics/test.ipynb).** Eight exercises. In the last one you make a finished chart of the 2022 tournament.
3. **[Answers](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/10-design-basics/answers.ipynb).** With the reasoning.

Before this: [Chapter 9, turning analysis into insight](../09-insight/chapter.md). Next: [Chapter 11, shots and chances](../11-shots-and-chances/chapter.md)

---

Data: [StatsBomb open data](https://github.com/statsbomb/open-data).

<img src="../../assets/statsbomb-logo.png" alt="Hudl StatsBomb" width="180">
