# How to draw a football pitch in Python and plot goals on it

Chapter 10 of 33 in the free [football data course](../../README.md). You can also [read it on barcafutbol.com](https://www.barcafutbol.com/analytics-course-10-design-basics/).

[![Open the lesson in Colab](https://img.shields.io/badge/Open%20in%20Colab-Lesson-F47230?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/10-design-basics/lesson.ipynb)
[![Open the test in Colab](https://img.shields.io/badge/Open%20in%20Colab-Test-257DE0?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/10-design-basics/test.ipynb)
[![Open the answers in Colab](https://img.shields.io/badge/Open%20in%20Colab-Answers-00B894?logo=googlecolab)](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/10-design-basics/answers.ipynb)

Ask Python to plot the 103 goals from the 2025 Women's Euro and you get the picture on the left. The one on the right takes a bit more code, and by the end of this page you'll have written all of it.

![The same 103 goals drawn twice. On the left a plain plot of blue dots with numbered axes. On the right the goals sit on a pitch, with the 12 from outside the penalty area in orange](../../images/ch10-before-after.png)

Same goals, same positions. The left one makes you do the work. The right one has done it for you.

Until now the course has used my drawing code, so that you could think about football first. Today you write that code yourself:

1. [Draw a pitch](#part-1-draw-a-pitch) from nothing
2. [Make a finished chart](#part-2-from-a-plain-plot-to-a-finished-chart), one improvement at a time
3. [Open the course file](#part-3-open-the-course-file) and see that it holds the same few ideas

## Before you start

**How to follow along.** You need Google Colab, a free page that runs Python in your browser. [Open an empty notebook](https://colab.research.google.com/#create=true), copy the first grey box from this page into it, and press the play button beside it. Then add a new box for the next piece of code. Go from top to bottom, because later boxes use what the earlier ones made.

If you'd rather not copy anything, press **Open in Colab** above. That notebook is this same page, with the code already in place.

**What you should know already.** You can filter a table with square brackets, as in [chapter 5](../05-cleaning/chapter.md), and you know what a loop does, from [chapter 6](../06-setting-up/chapter.md). I explain each new line of drawing code as we reach it.

## Get the tools ready

**What and why.** We bring in the drawing library and two files from the course: one that opens match data, and StatsBomb's logo for the credit.

```python
import urllib.request
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Arc, Circle, Rectangle

COURSE = "https://raw.githubusercontent.com/HackrLife/football-data-visualisation-tutorial/main/"
for file in ["charts/course_data.py", "assets/statsbomb-logo.png"]:
    urllib.request.urlretrieve(COURSE + file, file.split("/")[-1])
from course_data import get

print("Ready.")
```

What you should see:

```text
Ready.
```

**What each line does**

- `matplotlib` is the drawing library. We bring in the part that starts charts and call it `plt`.
- `Rectangle`, `Circle` and `Arc` are the shapes a pitch is made of. An arc is a piece of a circle.
- The `for` loop saves the two files next to your notebook.
- `get` opens a StatsBomb file, as in earlier chapters.

## Part 1: draw a pitch

StatsBomb's pitch is always 120 long and 80 wide, whatever the real ground measures. Everything on it is a rectangle, a line, a circle or a bit of a circle.

| Piece | Where it starts | Size |
|---|---|---|
| Pitch | (0, 0) | 120 by 80 |
| Penalty area, right | (102, 18) | 18 by 44 |
| Six-yard box, right | (114, 30) | 6 by 20 |
| Goal, right | (120, 36) | 8 across the mouth |
| Penalty spot, right | (108, 40) | a dot |
| Centre circle | middle at (60, 40) | 10 from middle to edge |

### Step 1. Draw the outside line

**What and why.** Start with the biggest shape. If the outline is right, everything else has somewhere to go.

```python
fig, ax = plt.subplots(figsize=(8, 5))
ax.add_patch(Rectangle((0, 0), 120, 80, fill=False))
ax.set_xlim(-3, 123)
ax.set_ylim(-3, 83)
```

![An empty rectangle with numbers along two sides, from 0 to 120 across and 0 to 80 up](../../images/ch10-step-outline.png)

**What each line does**

- `plt.subplots(figsize=(8, 5))` gives you two things. `fig` is the sheet of paper, 8 inches by 5. `ax` is the area on it where you draw.
- `Rectangle((0, 0), 120, 80, fill=False)` needs a corner, then a width, then a height. `fill=False` leaves it empty inside.
- `ax.add_patch(...)` puts the shape on the drawing. Matplotlib calls shapes patches.
- `set_xlim` and `set_ylim` say how much to show. We go 3 past each edge, so the lines aren't cut in half.

### Step 2. Add a few more pieces

**What and why.** Now the halfway line, the centre circle and one penalty area. The penalty area starts 18 from the goal line, so its corner is at 120 - 18 = 102.

```python
fig, ax = plt.subplots(figsize=(8, 5))
ax.add_patch(Rectangle((0, 0), 120, 80, fill=False))
ax.plot([60, 60], [0, 80], color="black", linewidth=1)
ax.add_patch(Circle((60, 40), 10, fill=False))
ax.add_patch(Rectangle((102, 18), 18, 44, fill=False))
ax.set_xlim(-3, 123)
ax.set_ylim(-3, 83)
```

![A pitch outline with a halfway line, one penalty area and a centre circle that is stretched into an egg shape](../../images/ch10-step-egg.png)

**What the new lines do**

- `ax.plot([60, 60], [0, 80])` joins two points with a line. The first list holds the two x values and the second holds the two y values. So it goes from (60, 0) to (60, 80).
- `Circle((60, 40), 10, fill=False)` needs the middle, then the distance from the middle to the edge.

Look at the centre circle. It's an egg. Matplotlib stretched the drawing to fill the paper.

### Step 3. Fix it, finish it and keep it

**What and why.** Three things need fixing:

- **The egg.** One step across and one step up must be the same size on the paper.
- **The y axis.** StatsBomb counts y from the **top** of the pitch, and Python counts from the bottom. If you forget this one, the chart still looks fine, but every left winger is playing on the right.
- **The numbers round the edge.** Nobody needs those on a pitch.

We'll put it all in a **function**, so we never have to write it again. The lines are a quiet grey, because the pitch is only the background.

```python
def draw_pitch(ax, colour="#B8BEC8"):
    line = dict(fill=False, edgecolor=colour, linewidth=1.2)
    ax.add_patch(Rectangle((0, 0), 120, 80, **line))
    ax.plot([60, 60], [0, 80], color=colour, linewidth=1.2)
    ax.add_patch(Circle((60, 40), 10, **line))

    ax.add_patch(Rectangle((0, 18), 18, 44, **line))        # left penalty area
    ax.add_patch(Rectangle((0, 30), 6, 20, **line))         # left six-yard box
    ax.add_patch(Rectangle((-2, 36), 2, 8, **line))         # left goal
    ax.add_patch(Rectangle((102, 18), 18, 44, **line))      # and the same on the right
    ax.add_patch(Rectangle((114, 30), 6, 20, **line))
    ax.add_patch(Rectangle((120, 36), 2, 8, **line))

    ax.scatter([12, 60, 108], [40, 40, 40], s=6, color=colour)
    ax.add_patch(Arc((12, 40), 20, 20, theta1=-53, theta2=53, edgecolor=colour, linewidth=1.2))
    ax.add_patch(Arc((108, 40), 20, 20, theta1=127, theta2=233, edgecolor=colour, linewidth=1.2))

    ax.set_xlim(-3, 123)
    ax.set_ylim(83, -3)
    ax.set_aspect("equal")
    ax.axis("off")


fig, ax = plt.subplots(figsize=(8, 5.4))
draw_pitch(ax)
```

![A complete football pitch in thin grey lines, with both penalty areas, six-yard boxes, goals, penalty spots and a round centre circle](../../images/ch10-step-pitch.png)

**What the new lines do**

- `def draw_pitch(ax, colour="#B8BEC8"):` starts a function called `draw_pitch`. Give it a drawing area, and a colour if you want a different one.
- `line = dict(...)` stores the settings that every shape shares. `**line` unpacks them, as if you had typed all three each time.
- Words after a `#` are notes for people. Python skips them.
- `ax.scatter([12, 60, 108], [40, 40, 40], s=6)` draws the three spots.
- `Arc` draws the D outside each box. It needs a middle, a width, a height, and the two angles to draw between. Zero degrees points right.
- `ax.set_ylim(83, -3)` has the big number first. That turns the y axis over, so 0 is at the top.
- `ax.set_aspect("equal")` fixes the egg.
- `ax.axis("off")` hides the numbers and the frame.
- The last two lines, outside the function, are what uses it.

That's a whole pitch, and one short line will draw it whenever you need it.

### Now you try

1. Put a dot on the right-hand penalty spot in a colour you like: `ax.scatter(108, 40, s=100, color="tomato")`. Draw the pitch first.
2. Take `ax.set_aspect("equal")` out of the function and draw again. Then put it back.

## Part 2: from a plain plot to a finished chart

**The question:** how many goals at the 2025 Women's Euro came from outside the penalty area?

### Step 1. Collect every goal

**What and why.** We want a table with one row for each goal. That means opening all 31 matches and keeping every shot that went in. It takes about half a minute.

```python
matches = get("matches/53/315.json")

tables = []
for match_id in matches["match_id"]:
    events = get(f"events/{match_id}.json")
    scored = events[(events["shot.outcome.name"] == "Goal") & (events["period"] < 5)]
    tables.append(pd.DataFrame({
        "player": scored["player.name"],
        "team": scored["team.name"],
        "x": scored["location"].str[0],
        "y": scored["location"].str[1],
        "kind": scored["shot.type.name"],
    }))

goals = pd.concat(tables, ignore_index=True)
print(len(matches), "matches,", len(goals), "goals")
goals.head()
```

What you should see:

```text
31 matches, 103 goals
                     player             team      x     y       kind
0  Sveindís Jane Jónsdóttir  Iceland Women's  117.5  44.6  Open Play
1             Signe Gaupset   Norway Women's  108.1  36.5  Open Play
2             Signe Gaupset   Norway Women's   93.6  35.6  Open Play
3              Frida Maanum   Norway Women's  109.7  36.4  Open Play
4              Frida Maanum   Norway Women's  102.8  36.1  Open Play
```

**What each line does**

- `matches/53/315.json` is the match list. The 53 is the Women's Euro and the 315 is the 2025 season.
- The loop opens one match at a time.
- The `scored` line keeps rows where the shot was a goal **and** the period is below 5. Period 5 is the penalty shootout, and those kicks don't count as goals.
- `.str[0]` takes the first number out of `location`, and `.str[1]` takes the second.
- `pd.concat` sticks the 31 small tables together.

The tournament had 106 goals and we have 103. The other three were own goals. Nobody took a shot, so there's nothing to put on a map.

### Step 2. Answer the question

**What and why.** Before drawing, get the answer. The penalty area runs from x = 102 to the goal line, and from y = 18 to y = 62.

```python
goals["inside"] = (goals["x"] >= 102) & goals["y"].between(18, 62)
goals["inside"].value_counts()
```

What you should see:

```text
inside
True     91
False    12
```

- The first line adds a column called `inside`. It's True when both things are true.
- `value_counts()` counts the Trues and the Falses.

91 inside and 12 outside. Now let's show it.

### Step 3. Look at what you get for free

**What and why.** Draw it with as little code as possible. Then we can see what's missing.

```python
fig, ax = plt.subplots()
ax.scatter(goals["x"], goals["y"])
```

![A plain plot of blue dots with numbered axes and no title. Nothing says that it is about football](../../images/ch10-step-plain.png)

- `ax.scatter(across, up)` draws one dot for each goal.

All 103 goals are there, and it tells you nothing. Where's the goal? What are the numbers? Who made this?

### Step 4. Put it on a pitch, and turn it

**What and why.** Nothing happened in the other half, so we only need one end of the pitch. Goals are also easier to picture with the goal at the top, and it fits a phone better. To turn the pitch, swap the two numbers everywhere: StatsBomb's y goes across, and its x goes up.

```python
def draw_attacking_end(ax, colour="#B8BEC8"):
    line = dict(fill=False, edgecolor=colour, linewidth=1.2)
    ax.plot([0, 0, 80, 80], [82, 120, 120, 82], color=colour, linewidth=1.2)
    ax.add_patch(Rectangle((18, 102), 44, 18, **line))
    ax.add_patch(Rectangle((30, 114), 20, 6, **line))
    ax.add_patch(Rectangle((36, 120), 8, 2, **line))
    ax.scatter(40, 108, s=6, color=colour)
    ax.add_patch(Arc((40, 108), 20, 20, theta1=217, theta2=323, edgecolor=colour, linewidth=1.2))
    ax.set_xlim(-2, 82)
    ax.set_ylim(81, 123)
    ax.set_aspect("equal")
    ax.axis("off")


fig, ax = plt.subplots(figsize=(9, 5))
draw_attacking_end(ax)
ax.scatter(goals["y"], goals["x"])
```

![The goals on one end of a pitch with the goal at the top. All the dots are the same blue and they pile up near the goal](../../images/ch10-step-turned.png)

**What the new lines do**

- `ax.plot([0, 0, 80, 80], [82, 120, 120, 82])` joins four points: up one touchline, along the goal line and down the other side.
- The rectangles are the same ones as before with their numbers swapped. The penalty area was at (102, 18) and is now at (18, 102).
- `ax.set_ylim(81, 123)` shows the last 39 of the pitch and a bit behind the goal.
- In the last line `y` comes first. That's the turn.

Better. You can see where the goals are now. But they pile up into a blob near the goal, and the 12 we care about look like all the others.

### Step 5. Use colour for the answer

**What and why.** Most of the dots are there for context, so they get a soft blue. The 12 from outside are the answer, so they get orange. If everything is bright, nothing stands out.

```python
BLUE, BLUE_SOFT = "#257DE0", "#BBD7F7"
ORANGE, ORANGE_SOFT = "#F47230", "#FBD0B8"
INK, GREY = "#22272E", "#6B7280"

inside, outside = goals[goals["inside"]], goals[~goals["inside"]]

fig, ax = plt.subplots(figsize=(9, 5))
draw_attacking_end(ax)
ax.scatter(inside["y"], inside["x"], s=70, color=BLUE_SOFT, edgecolor=BLUE, linewidth=1, zorder=2)
ax.scatter(outside["y"], outside["x"], s=130, color=ORANGE, edgecolor="white", linewidth=1, zorder=3)
```

![The same goals. Those from inside the box are pale blue with a darker edge, and the 12 from outside are bigger and orange](../../images/ch10-step-colour.png)

**What the new lines do**

- `"#257DE0"` is a colour code, with two characters each for red, green and blue. Any colour picker will give you one.
- `~` means "not", so `goals[~goals["inside"]]` is everything outside.
- `s` is the size of the dot. The orange ones are bigger as well as brighter, so they still stand out for somebody who can't tell the two colours apart.
- `edgecolor` is a thin line round each dot. It lets you count dots that overlap.
- `zorder` decides what goes on top. Higher numbers are drawn later.

### Step 6. Tell the reader what they're looking at

**What and why.** If this picture ends up on somebody's phone with no words around it, they should still know what it says. A finished chart needs six things:

![The finished chart with six numbered parts: title, subtitle, pitch, coloured dots, legend and credit](../../images/ch10-anatomy.png)

1. **A title that says what you found.** "Goal locations, Women's Euro 2025" describes the chart. "Only 12 of the 103 goals came from outside the box" tells me something.
2. **A subtitle that says what the data is.** Which competition, and what was left out.
3. **A quiet background.** Pale grey, thin lines, and no more than that.
4. **Colour used for the answer.** You've done that one.
5. **A legend, or labels.** So nobody has to guess what orange means.
6. **A credit.** Where the numbers came from, and who made it. StatsBomb gives this data away for free and asks for its name and logo in return.

We already have 3 and 4. Now we add the rest, placing each piece by hand.

```python
fig, ax = plt.subplots(figsize=(9, 6.2))
ax.set_position([0.04, 0.12, 0.92, 0.69])
draw_attacking_end(ax)
ax.scatter(inside["y"], inside["x"], s=70, color=BLUE_SOFT, edgecolor=BLUE, linewidth=1, zorder=2,
           label=f"Inside the penalty area ({len(inside)})")
ax.scatter(outside["y"], outside["x"], s=130, color=ORANGE, edgecolor="white", linewidth=1, zorder=3,
           label=f"Outside ({len(outside)})")

# the words
fig.text(0.04, 0.955, "Only 12 of the 103 goals came from outside the box",
         fontsize=17, weight="bold", color=INK, va="top")
fig.text(0.04, 0.895, "Where each goal was shot from, Women's Euro 2025. "
         "Penalties included, own goals and shootouts left out", fontsize=10.5, color=GREY, va="top")
ax.legend(loc="lower left", bbox_to_anchor=(0.02, 0.02), frameon=False, fontsize=10.5)

# the credit
fig.text(0.04, 0.05, "Data: StatsBomb open data", fontsize=9.5, color=GREY, va="center")
logo = plt.imread("statsbomb-logo.png")
corner = fig.add_axes([0.27, 0.034, 0.146, 0.032])
corner.imshow(logo, aspect="auto")
corner.axis("off")
fig.text(0.96, 0.05, "Your name here", fontsize=9.5, color=GREY, va="center", ha="right")

fig.savefig("my-first-chart.png", dpi=200)
```

![Finished chart titled Only 12 of the 103 goals came from outside the box, with a subtitle, a legend, the StatsBomb logo and a space for your name](../../images/ch10-step-finished.png)

**What the new lines do**

- `ax.set_position([left, bottom, width, height])` says where the drawing goes on the paper. All four numbers run from 0 to 1, so 0.5 is halfway.
- `fig.text(across, up, "words")` writes anywhere on the paper, on the same scale. (0, 0) is the bottom left corner and (1, 1) is the top right.
- `va="top"` means the number you gave is the top of the words. `ha="right"` means it's their right-hand end.
- `label=` gives a group of dots a name, and `ax.legend()` collects the names into a key. `loc` and `bbox_to_anchor` put it in an empty corner. `frameon=False` takes away the box around it.
- `plt.imread` opens a picture. `fig.add_axes` adds a second, tiny drawing area to hold it.
- Never stretch or recolour the logo. It's about 6.6 times as wide as it is tall, so the space on the paper needs the same shape.
- `savefig` saves the picture. `dpi=200` means 200 dots per inch, so 9 inches comes out 1,800 pixels wide. In Colab, click the folder on the left to find the file.

That's a finished chart. Change "Your name here" to your own name, because charts travel further than the post they were in.

### Step 7. Check your title

**What and why.** A title is a claim, so check it before you post. What about penalties?

```python
print("Penalties:", (goals["kind"] == "Penalty").sum())
print("Without them:", (goals["kind"] != "Penalty").sum(), "goals,", len(outside), "from outside")
```

What you should see:

```text
Penalties: 8
Without them: 95 goals, 12 from outside
```

"Only 12 of the 103" is true if you count penalties. Leave them out and it's 12 of 95. Both are fair, so the subtitle has to say which one you did. Ours does.

### Now you try

Ask a different question of the same goals. How many came from inside the **six-yard box**? It runs from x = 114, and from y = 30 to y = 50. Make a new column, colour the chart by it and write a new title.

## Part 3: open the course file

You've now written, by hand, nearly everything in [course_style.py](https://github.com/HackrLife/football-data-visualisation-tutorial/blob/main/charts/course_style.py), the file that has drawn every chart so far. Let's open it and check.

### Step 1. How the title is placed

```python
import inspect
urllib.request.urlretrieve(COURSE + "charts/course_style.py", "course_style.py")
import course_style

print(inspect.getsource(course_style.new_chart))
```

What you should see:

```text
def new_chart(title, subtitle="", width=9, height=6):
    """Start a chart. Returns the figure (the page) and the axes (the drawing area)."""
    fig = plt.figure(figsize=(width, height), dpi=110)
    lines = title.count("\n") + 1
    top = 0.35 + 0.33 * lines                      # inches used by the title
    fig.text(0.35 / width, 1 - 0.3 / height, title, fontsize=17, weight="semibold",
             va="top", linespacing=1.2)
    if subtitle:
        fig.text(0.35 / width, 1 - top / height, subtitle, fontsize=11, color=GREY, va="top")
        top += 0.27 * (subtitle.count("\n") + 1)
    bottom = 0.95
    ax = fig.add_axes([0.35 / width, bottom / height,
                       1 - 0.7 / width, 1 - (top + 0.2 + bottom) / height])
    return fig, ax
```

`inspect.getsource` shows you the code of any function.

There's one new idea in it. You placed the title at 0.955 of the way up. On a taller chart, 0.955 would land somewhere else. So `new_chart` thinks in **inches**, and turns them into shares of the paper at the last moment.

| The line | What it does |
|---|---|
| `fig = plt.figure(...)` | A sheet of paper, `width` by `height` inches |
| `lines = title.count("\n") + 1` | `\n` starts a new line, so this counts the lines in the title |
| `top = 0.35 + 0.33 * lines` | How many inches the title needs |
| `fig.text(0.35 / width, 1 - 0.3 / height, ...)` | The title, 0.35 inches from the left and 0.3 from the top, on any size of paper |
| `if subtitle:` | Only when you gave it one |
| `top += 0.27 * (...)` | `+=` adds to what's there. Now `top` includes the subtitle |
| `bottom = 0.95` | Inches kept free underneath for labels and the credit |
| `ax = fig.add_axes([...])` | The drawing gets the space that's left |
| `return fig, ax` | Hands both back to you |

### Step 2. How the credit is placed

```python
print(inspect.getsource(course_style.add_credit))
```

What you should see:

```text
def add_credit(fig, practice=False):
    """Add the credit line. Use practice=True when the numbers are made up."""
    width, height = fig.get_size_inches()
    y = 0.3 / height
    if practice:
        fig.text(0.35 / width, y, "Made-up practice data", fontsize=9.5, color=GREY, va="center")
    else:
        words = fig.text(0.35 / width, y, "Data: StatsBomb open data", fontsize=9.5,
                         color=GREY, va="center")
        fig.canvas.draw()
        end = words.get_window_extent().x1 / fig.bbox.width
        logo = plt.imread(_course_file("assets/statsbomb-logo.png"))
        logo_height = 0.2
        logo_width = logo_height * logo.shape[1] / logo.shape[0]
        box = fig.add_axes([end + 0.12 / width, y - logo_height / 2 / height,
                            logo_width / width, logo_height / height])
        box.imshow(logo, interpolation="antialiased", aspect="auto")
        box.axis("off")
    fig.text(1 - 0.35 / width, y, "Dev Das · @HackrLife", fontsize=9.5, color="#8A919C",
             va="center", ha="right")
```

- `practice=False` is a setting with a usual value. When we made numbers up, we wrote `practice=True`. It then wrote "Made-up practice data" and left out the logo.
- `fig.canvas.draw()` and the line after it measure how wide the words came out, so the logo can sit right behind them. You used 0.27, which I found by trying. This works it out.
- `logo.shape` holds the height and width of the picture. Dividing one by the other keeps its shape right.

The rest of the file is colours, a font and three drawing functions. You wrote `draw_pitch` in part 1 and `draw_half_pitch` in part 2. The third is `draw_move`, from chapter 1.

### Step 3. Your chart again, in fewer lines

**What and why.** Here's the same chart once more, made with the course file. The font is the only thing you hadn't done yourself.

```python
from course_style import new_chart, add_credit, draw_half_pitch

fig, ax = new_chart("Only 12 of the 103 goals came from outside the box",
                    "Where each goal was shot from, Women's Euro 2025. "
                    "Penalties included, own goals and shootouts left out",
                    width=9, height=6.2)
draw_half_pitch(ax, start=82)
ax.scatter(inside["y"], inside["x"], s=70, color=BLUE_SOFT, edgecolor=BLUE, linewidth=1, zorder=2,
           label=f"Inside the penalty area ({len(inside)})")
ax.scatter(outside["y"], outside["x"], s=130, color=ORANGE, edgecolor="white", linewidth=1, zorder=3,
           label=f"Outside ({len(outside)})")
ax.legend(loc="lower left", bbox_to_anchor=(0.02, 0.02), frameon=False, fontsize=11)
add_credit(fig)
```

![The same finished chart, made with the course file. It looks nearly identical, in a different font](../../images/ch10-step-course-file.png)

- `new_chart` did the paper, the title and the subtitle. `add_credit` did the bottom line.
- `start=82` says how far back the drawing goes.

From here on we use these two on every chart, and nothing in them is a mystery.

## Can everyone read it?

### Colours

About [1 in 12 men and 1 in 200 women](https://www.colourblindawareness.org/colour-blindness/) are colour blind. If a thousand men see your chart, that's around eighty of them. Red against green is the pair to avoid, and football charts use it all the time for good and bad.

![Red and green dots next to orange and blue dots, each shown with typical colour vision and as simulated for someone without green vision. The red and green dots turn the same brown, and the orange and blue ones stay apart](../../images/ch10-colour-blind.png)

(The right-hand side is a simulation, made with [the method of Machado, Oliveira and Fernandes](https://doi.org/10.1109/TVCG.2009.113).)

This course uses blue and orange for that reason. And it never lets colour do the job alone. In our chart the orange dots are bigger too, and the line of the penalty area tells the same story in black and white.

### Pale words

Pale words on white look smart on your screen and vanish on a phone in the sun. The web has a [standard for this](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html). It scores two colours from 1 (the same) to 21 (black on white), and asks for at least 4.5 for ordinary text. For [shapes you need to see](https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html) it asks for 3.

This box works out the score against a white page. You don't need to follow the arithmetic. Use it as a tool.

```python
def contrast(colour):
    parts = [int(colour[place:place + 2], 16) / 255 for place in (1, 3, 5)]
    parts = [part / 12.92 if part <= 0.04045 else ((part + 0.055) / 1.055) ** 2.4 for part in parts]
    light = 0.2126 * parts[0] + 0.7152 * parts[1] + 0.0722 * parts[2]
    return round(1.05 / (light + 0.05), 2)


for name, colour in [("INK", INK), ("GREY", GREY), ("BLUE", BLUE),
                     ("ORANGE", ORANGE), ("BLUE_SOFT", BLUE_SOFT)]:
    print(f"{name:10} {contrast(colour)}")
```

What you should see:

```text
INK        15.02
GREY       4.83
BLUE       4.13
ORANGE     2.88
BLUE_SOFT  1.48
```

This is why the words in our charts are dark ink or grey, and never the colour of the dots. The soft blue scores 1.48 and would be useless for text. It works as a filling because each dot also has a darker edge.

The orange lands just under 3. That's close enough for a big dot with a legend next to it. It isn't enough for writing.

### The phone test

Save the picture, send it to yourself and open it on your phone without zooming. Can you read the smallest words? Then show it to somebody for five seconds and ask what it said. If they tell you about the colours and not the goals, the title needs work.

## If something looks wrong

| What you see | Why | The fix |
|---|---|---|
| The centre circle is an egg | The drawing was stretched to fill the paper | `ax.set_aspect("equal")` |
| Left wingers are on the right | y counts from the top in this data | `ax.set_ylim(83, -3)`, big number first |
| Dots are all outside the pitch | You turned the pitch and forgot to swap x and y | `ax.scatter(goals["y"], goals["x"])` |
| Dots hide behind the lines | They were drawn first | Give them a higher `zorder` |
| `FileNotFoundError: statsbomb-logo.png` | The first box hasn't been run in this session | Run it again |
| The logo looks squashed | Its space has the wrong shape | Make it about 6.6 times as wide as it is tall |
| The legend covers some dots | It's in a busy corner | Move it with `bbox_to_anchor` |

## Practise it

Do these without looking back at the code for as long as you can.

1. Draw the pitch again in an empty notebook, from memory. Which piece did you forget?
2. Test a colour from your own team's shirt with `contrast("#......")`. Would you use it for words, for dots, or only as a filling?
3. Change the title of the finished chart to one that describes it without giving the answer. Which of the two would you stop for?
4. Take one thing away from the finished chart. Is it better or worse? Keep going until it gets worse.

## The notebooks

1. **[Lesson](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/10-design-basics/lesson.ipynb).** A pitch from nothing, then one chart taken from plain to finished.
2. **[Test](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/10-design-basics/test.ipynb).** Eight exercises that mark themselves. In the last one you make a finished chart of the 2022 tournament.
3. **[Answers](https://colab.research.google.com/github/HackrLife/football-data-visualisation-tutorial/blob/main/chapters/10-design-basics/answers.ipynb).** Every exercise explained.

Before this: [chapter 9](../09-insight/chapter.md). Next: [chapter 11](../11-shots-and-chances/chapter.md).

---

Data: [StatsBomb open data](https://github.com/statsbomb/open-data).

<img src="../../assets/statsbomb-logo.png" alt="Hudl StatsBomb" width="180">
