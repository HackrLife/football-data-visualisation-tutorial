"""Everybody on one chart. Chapter 20 builds both a step at a time.

What is in here:
    team_season()     one row for each team in a list of matches: share of the passes, xG for and against, points
    crowd_scatter()   two numbers for everybody, with average lines
    spread()          how far to move each dot up or down so that none of them touch
    beeswarm()        one number for everybody, one dot each, with a few names

    from crowd import team_season, crowd_scatter
    teams = team_season(get("matches/55/282.json"))
    crowd_scatter(teams["share"], teams["xg_difference"], "Your title", "Your subtitle",
                  "Share of the passes (%)", "xG difference per match", names=["Spain", "England"])
"""
import numpy as np
import pandas as pd
from matplotlib.patheffects import withStroke

from course_data import get_raw
from course_style import BLUE, BLUE_SOFT, GREY, INK, LINE, ORANGE, add_credit, new_chart

COLOURS = [BLUE, ORANGE, INK]


def team_season(matches):
    """One row for each team. matches is a match list, such as get("matches/11/27.json").

    share is the team's share of all completed passes in its matches. Penalties are left out of the xG.
    Points are three for a win and one for a draw, so they only mean something in a league.
    """
    rows = []
    for match in matches.to_dict("records"):
        home, away = match["home_team.home_team_name"], match["away_team.away_team_name"]
        passes, chances = {home: 0, away: 0}, {home: 0, away: 0}
        for event in get_raw(f"events/{match['match_id']}.json"):
            kind, team = event["type"]["name"], event["team"]["name"]
            if event["period"] == 5:
                continue
            if kind == "Pass" and "outcome" not in event["pass"]:
                passes[team] += 1
            if kind == "Shot" and event["shot"]["type"]["name"] != "Penalty":
                chances[team] += event["shot"]["statsbomb_xg"]
        for team, other, scored, conceded in [(home, away, match["home_score"], match["away_score"]),
                                              (away, home, match["away_score"], match["home_score"])]:
            points = 3 if scored > conceded else 1 if scored == conceded else 0
            rows.append((team, passes[team], passes[other], chances[team], chances[other], points))
    rows = pd.DataFrame(rows, columns=["team", "passes", "their_passes", "xg", "their_xg", "points"])
    season = rows.groupby("team").agg(matches=("team", "size"), passes=("passes", "sum"), their_passes=("their_passes", "sum"),
                                      xg=("xg", "mean"), their_xg=("their_xg", "mean"), points=("points", "sum"))
    season["share"] = 100 * season["passes"] / (season["passes"] + season["their_passes"])
    season["xg_difference"] = season["xg"] - season["their_xg"]
    return season


def _names(names):
    """names can be a list, or a dictionary that says where each name goes: {"Spain": "left"}."""
    return dict(names) if isinstance(names, dict) else {name: "right" for name in names or []}


def crowd_scatter(x, y, title, subtitle="", x_label="", y_label="", names=None, highlight=None, lines="mean"):
    """One dot for everybody. x and y are columns with the same labels.

    names      whose name to write, and on which side: "right", "left", "above" or "below"
    highlight  one name, or a list of names, to draw in the strong colour
    lines      "mean" or "median"
    """
    highlight = [highlight] if isinstance(highlight, str) else list(highlight or [])
    fig, ax = new_chart(title, subtitle, width=9.4, height=7)
    ax.set_position([0.1, 0.16, 0.85, 0.67])
    strong = [name in highlight for name in x.index]
    ax.scatter(x, y, s=95, color=[BLUE if yes else BLUE_SOFT for yes in strong], edgecolor="white", linewidth=0.8, zorder=3)
    middle = {"mean": (x.mean(), y.mean()), "median": (x.median(), y.median())}[lines]
    ax.axvline(middle[0], color=GREY, linewidth=1, linestyle=(0, (4, 3)), zorder=1)
    ax.axhline(middle[1], color=GREY, linewidth=1, linestyle=(0, (4, 3)), zorder=1)
    side = {"right": (9, 0, "left", "center"), "left": (-9, 0, "right", "center"),
            "above": (0, 8, "center", "bottom"), "below": (0, -8, "center", "top")}
    for name, where in _names(names).items():
        right, up, ha, va = side[where]
        ax.annotate(name, (x[name], y[name]), xytext=(right, up), textcoords="offset points", ha=ha, va=va, zorder=4,
                    path_effects=[withStroke(linewidth=3, foreground="white")],
                    weight="semibold" if name in highlight else "normal")
    ax.margins(0.09)
    ax.set_xlabel(x_label)
    ax.set_ylabel(y_label)
    ax.spines[["top", "right"]].set_visible(False)
    add_credit(fig)
    return fig, ax


def spread(values, across):
    """How far up or down each dot has to move so that no two dots touch.

    values are the numbers, and across is how many dots fit side by side in one unit of them.
    The answer is counted in dots too: 1 means one dot up.
    """
    placed, heights = [], {}
    for name, value in values.sort_values().items():
        step = 0
        while True:
            height = 0.1 * ((step + 1) // 2) * (1 if step % 2 else -1) + 0.0
            if all((value * across - x) ** 2 + (height - y) ** 2 >= 1 for x, y in placed):
                break
            step += 1
        placed.append((value * across, height))
        heights[name] = height
    return pd.Series(heights)[values.index]


def beeswarm(columns, title, subtitle="", highlight=(), size=11):
    """One dot for everybody, in one row or more.

    columns    a table. Each column becomes a row of the chart, and its name is the label.
    highlight  up to three names, each in its own colour. They are written above the row.
    size       how wide a dot is, in points
    """
    highlight = [highlight] if isinstance(highlight, str) else list(highlight)
    if len(highlight) > len(COLOURS):
        raise ValueError("Three names at most. With more than that nobody stands out.")
    columns = columns.to_frame() if isinstance(columns, pd.Series) else columns
    rows, tall, wide = len(columns.columns), 2.05, 9.4
    height = 2.15 + tall * rows
    fig, whole = new_chart(title, subtitle, width=wide, height=height)
    whole.remove()
    for row, name in enumerate(columns):
        values = columns[name].dropna()
        ax = fig.add_axes([0.05, (1.2 + tall * (rows - 1 - row)) / height, 0.9, (tall - 0.75) / height])
        low, high = min(0, values.min()), values.max() * 1.06
        up = spread(values, 0.9 * wide * 72 / size / (high - low)) * size / 72
        ax.set_xlim(low, high)
        room = (tall - 0.75) / 2
        ax.set_ylim(-room, room)
        others = ~values.index.isin(highlight)
        ax.scatter(values[others], up[others], s=(size - 1.2) ** 2, color=BLUE_SOFT, linewidth=0, zorder=2)
        ax.axvline(values.median(), color=GREY, linewidth=1, linestyle=(0, (4, 3)), zorder=1)
        for colour, who in zip(COLOURS, highlight):
            if who in values.index:
                ax.scatter(values[who], up[who], s=(size + 1) ** 2, color=colour, edgecolor="white", linewidth=0.8, zorder=4)
        edge = 1.0
        for colour, who in list(zip(COLOURS, highlight))[::-1]:      # the names, from right to left on one line
            number = f"{values[who]:.2f}" if who in values.index else "not here"
            words = ax.text(edge, 1.06, f"{who} {number}", transform=ax.transAxes, weight="semibold", color=colour, ha="right", va="bottom")
            fig.canvas.draw()
            edge -= (words.get_window_extent().width / ax.get_window_extent().width) + 0.025
        ax.text(0, 1.06, name, transform=ax.transAxes, weight="semibold", va="bottom")
        ax.text(values.median(), -room, f" middle: {values.median():.2f}", color=GREY, fontsize=9, va="bottom", zorder=5,
                path_effects=[withStroke(linewidth=3, foreground="white")])
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.set_yticks([])
    add_credit(fig)
    return fig
