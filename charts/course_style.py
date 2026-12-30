"""The look shared by every chart in the course.

What is in here:
    new_chart()         a blank chart with a title and the course fonts
    draw_pitch()        a football pitch in StatsBomb's measurements (120 by 80)
    draw_half_pitch()   the attacking end, turned so that the goal is at the top
    draw_move()         one passing move, numbered from the first pass to the shot
    add_credit()        the credit line at the bottom

You do not need to read this file to follow the course. Chapter 10 takes it
apart line by line.
"""
import os
import urllib.request

import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Arc, Circle, Rectangle

COURSE = ("https://raw.githubusercontent.com/HackrLife/"
          "football-data-visualisation-tutorial/main/")

# Colours. Each strong colour has a soft partner used to fill shapes.
# Blue, orange and green can be told apart with the common kinds of colour blindness.
INK = "#22272E"
GREY = "#6B7280"
LINE = "#D5D9DF"
BLUE, BLUE_SOFT = "#257DE0", "#BBD7F7"
ORANGE, ORANGE_SOFT = "#F47230", "#FBD0B8"
GREEN, GREEN_SOFT = "#00B894", "#A9E8DB"
GREY_SOFT = "#E9ECF0"


def _course_file(path):
    """Return a local copy of a course file, downloading it the first time."""
    local = os.path.join("course_files", os.path.basename(path))
    if not os.path.exists(local):
        os.makedirs("course_files", exist_ok=True)
        urllib.request.urlretrieve(COURSE + path, local)
    return local


def _use_fonts():
    try:
        for name in ("IBMPlexSans-Regular.ttf", "IBMPlexSans-SemiBold.ttf"):
            font_manager.fontManager.addfont(_course_file("assets/fonts/" + name))
        family = ["IBM Plex Sans", "DejaVu Sans"]
    except OSError:
        family = ["DejaVu Sans"]  # always available, so the chart still draws
    plt.rcParams.update({
        "font.family": family, "font.size": 11, "text.color": INK,
        "axes.edgecolor": LINE, "axes.labelcolor": GREY,
        "xtick.color": GREY, "ytick.color": INK,
        "axes.spines.top": False, "axes.spines.right": False,
        "figure.facecolor": "white", "axes.facecolor": "white",
        "savefig.facecolor": "white",
    })


_use_fonts()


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


def draw_pitch(ax, colour="#B8BEC8"):
    """Draw a pitch 120 long and 80 wide. The attack goes left to right."""
    style = dict(fill=False, edgecolor=colour, linewidth=1.2, zorder=1)
    ax.add_patch(Rectangle((0, 0), 120, 80, **style))
    ax.plot([60, 60], [0, 80], color=colour, linewidth=1.2, zorder=1)
    ax.add_patch(Circle((60, 40), 10, **style))
    for left in (True, False):
        ax.add_patch(Rectangle((0 if left else 102, 18), 18, 44, **style))    # penalty area
        ax.add_patch(Rectangle((0 if left else 114, 30), 6, 20, **style))     # six-yard box
        ax.add_patch(Rectangle((-2 if left else 120, 36), 2, 8, **style))     # goal
        spot = 12 if left else 108
        ax.scatter(spot, 40, s=6, color=colour, zorder=1)
        ax.add_patch(Arc((spot, 40), 20, 20, theta1=-53 if left else 127,
                         theta2=53 if left else 233, edgecolor=colour, linewidth=1.2, zorder=1))
    ax.scatter(60, 40, s=6, color=colour, zorder=1)
    ax.set_xlim(-3, 123)
    ax.set_ylim(83, -3)              # StatsBomb counts y from the top, so the axis is flipped
    ax.set_aspect("equal")
    ax.axis("off")


def draw_half_pitch(ax, colour="#B8BEC8", start=60):
    """Draw the attacking end with the goal at the top.

    Everything is turned, so plot StatsBomb's y across and its x up:
    ax.scatter(table["y"], table["x"]). start is where the drawing is cut off:
    60 is the halfway line, 75 is closer to goal.
    """
    style = dict(fill=False, edgecolor=colour, linewidth=1.2, zorder=1)
    ax.plot([0, 0, 80, 80], [start, 120, 120, start], color=colour, linewidth=1.2, zorder=1)
    ax.add_patch(Rectangle((18, 102), 44, 18, **style))                       # penalty area
    ax.add_patch(Rectangle((30, 114), 20, 6, **style))                        # six-yard box
    ax.add_patch(Rectangle((36, 120), 8, 2, **style))                         # goal
    ax.add_patch(Arc((40, 108), 20, 20, theta1=217, theta2=323, edgecolor=colour,
                     linewidth=1.2, zorder=1))
    ax.scatter(40, 108, s=6, color=colour, zorder=1)
    if start <= 60:
        ax.plot([0, 80], [60, 60], color=colour, linewidth=1.2, zorder=1)
        ax.add_patch(Arc((40, 60), 20, 20, theta1=0, theta2=180, edgecolor=colour,
                         linewidth=1.2, zorder=1))
    ax.set_xlim(-2, 82)
    ax.set_ylim(start - 1, 123)
    ax.set_aspect("equal")
    ax.axis("off")


def draw_move(table, title, subtitle="", practice=False):
    """Draw one move. The table needs the columns
    action, player, x, y, end_x, end_y (positions in StatsBomb's 120 by 80 pitch)."""
    fig, ax = new_chart(title, subtitle, width=10.6, height=6.9)
    ax.set_position([0.3 / 10.6, 1.05 / 6.9, 7.2 / 10.6, 4.85 / 6.9])
    draw_pitch(ax)
    steps = table[table["action"].isin(["Pass", "Carry", "Shot"])]
    # Tiny carries are a player taking a touch. Drawing them would only add clutter.
    size = ((steps["end_x"] - steps["x"]) ** 2 + (steps["end_y"] - steps["y"]) ** 2) ** 0.5
    steps = steps[(steps["action"] != "Carry") | (size >= 3)]
    lines_of_key = []
    for number, (_, step) in enumerate(steps.iterrows(), start=1):
        shot = step["action"] == "Shot"
        colour = ORANGE if shot else BLUE
        ax.annotate("", xy=(step["end_x"], step["end_y"]), xytext=(step["x"], step["y"]),
                    arrowprops=dict(arrowstyle="-|>", color=colour, linewidth=2.2 if shot else 1.7,
                                    linestyle="--" if step["action"] == "Carry" else "-",
                                    shrinkA=0, shrinkB=0 if shot else 8.5), zorder=3)
        ax.scatter(step["x"], step["y"], s=230, color=ORANGE_SOFT if shot else BLUE_SOFT,
                   edgecolor=colour, linewidth=1.4, zorder=4)
        ax.text(step["x"], step["y"], str(number), ha="center", va="center", fontsize=9.5,
                weight="semibold", zorder=5)
        lines_of_key.append((number, step["player"], {"Pass": "passes", "Carry": "runs",
                                                      "Shot": "shoots"}[step["action"]]))
    gap = min(0.42, 4.7 / max(len(lines_of_key), 1))
    top = 1.05 + 4.85 / 2 + gap * (len(lines_of_key) - 1) / 2
    for i, (number, player, what) in enumerate(lines_of_key):
        y = (top - i * gap) / 6.9
        fig.text(7.92 / 10.6, y, str(number), weight="semibold", ha="right", va="baseline", fontsize=10.5)
        fig.text(8.05 / 10.6, y, f"{player} {what}", va="baseline", fontsize=10.5)
    middle = (0.3 + 7.2 / 2) / 10.6
    fig.text(middle, 0.78 / 6.9, "Attack goes left to right.  Solid line: pass.  "
             "Dashed line: run with the ball.", ha="center", fontsize=9.5, color=GREY)
    add_credit(fig, practice)
    return fig, ax
