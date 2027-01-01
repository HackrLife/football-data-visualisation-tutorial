"""Average positions. Chapter 18 builds the chart a step at a time.

What is in here:
    shape_changes()       every moment when a team changed its players or its formation
    team_touches()        every open-play touch by one team in one stretch of a match
    average_positions()   one row for each player: shirt number, touches, average place, and how honest it is
    shape_map()           one or two stretches side by side

    from team_shape import shape_map
    shape_map(3906390, [("First half", "England Women's", 1), ("Second half", "England Women's", 2, 45, 87)], "Your title")

A stretch is a team, a period (1 is the first half, 2 the second) and, if you like, two minutes
on the match clock. 45, 87 means from 45:00 up to 87:00.
"""
import numpy as np
import pandas as pd

from course_data import get, get_raw
from course_style import BLUE, BLUE_SOFT, GREY, INK, ORANGE, add_credit, draw_pitch, new_chart

SET_PIECES = ["Corner", "Free Kick", "Throw-in", "Goal Kick", "Kick Off"]
TOUCHES = ["Pass", "Shot", "Dribble", "Miscontrol", "Dispossessed"]


def shape_changes(match_id):
    """Line-ups, substitutions and changes of formation, in order."""
    events = get(f"events/{match_id}.json")
    events = events[events["type.name"].isin(["Starting XI", "Tactical Shift", "Substitution"])]
    return pd.DataFrame({
        "period": events["period"], "minute": events["minute"], "second": events["second"], "team": events["team.name"],
        "what": events["type.name"],
        "formation": events["tactics.formation"].map(lambda number: "" if pd.isna(number) else "-".join(str(int(number)))),
        "off": events["player.name"].fillna(""),
        "on": events["substitution.replacement.name"].fillna("") if "substitution.replacement.name" in events else ""})


def team_touches(match_id, team, period=1, start=0, end=200):
    """Where a team touched the ball in open play, from one minute on the match clock up to another."""
    events = get(f"events/{match_id}.json")
    if team not in set(events["team.name"]):
        raise ValueError(f"No team called {team!r}. These are the names: " + ", ".join(sorted(events["team.name"].unique())))
    clock = events["minute"] + events["second"] / 60
    events = events[events["type.name"].isin(TOUCHES) & (events["team.name"] == team) & (events["period"] == period)
                    & (clock >= start) & (clock < end) & ~events["pass.type.name"].isin(SET_PIECES)
                    & (events["shot.type.name"].isna() | events["shot.type.name"].eq("Open Play"))]
    return pd.DataFrame({"player": events["player.name"], "x": events["location"].str[0], "y": events["location"].str[1]})


def average_positions(match_id, touches):
    """One row for each player. near is the share of their touches within 15 yards of the average."""
    shirts = {player["player_name"]: (player["jersey_number"], player["player_nickname"] or player["player_name"])
              for team in get_raw(f"lineups/{match_id}.json") for player in team["lineup"]}
    table = touches.groupby("player").agg(touches=("x", "size"), x=("x", "mean"), y=("y", "mean"))
    table["near"] = [(np.hypot(his["x"] - his["x"].mean(), his["y"] - his["y"].mean()) <= 15).mean()
                     for _, his in touches.groupby("player")]
    table["number"] = [shirts[name][0] for name in table.index]
    table["known_as"] = [shirts[name][1] for name in table.index]
    return table.sort_values("x")


def shape_map(match_id, stretches, title, subtitle="", least=10):
    """One or two stretches. Players with fewer than `least` touches get a pale, dashed circle."""
    two = len(stretches) > 1
    width, height = (12.6, 6.9) if two else (9.4, 7.9)
    fig, whole = new_chart(title, subtitle or "Average place of each player's open-play touches. The attack goes to the right",
                           width=width, height=height)
    whole.remove()
    for place, (heading, *stretch) in enumerate(stretches):
        touches = team_touches(match_id, *stretch)
        table = average_positions(match_id, touches)
        left = 0.02 + place * 0.49
        ax = fig.add_axes([left, 1.65 / height, 0.47 if two else 0.96, 1 - 3.42 / height])
        draw_pitch(ax)
        middle = touches["x"].mean()
        ax.plot([middle, middle], [0, 80], color=ORANGE, linewidth=1.6, linestyle="--", zorder=2)
        for _, one in table.iterrows():
            few = one["touches"] < least
            ax.scatter(one["x"], one["y"], s=130 + 11 * one["touches"], color="white" if few else BLUE_SOFT, edgecolor=BLUE,
                       linewidth=1.3, linestyle="--" if few else "-", zorder=4)
            ax.text(one["x"], one["y"] + 0.2, one["number"], ha="center", va="center", fontsize=10, weight="semibold", zorder=5)
        names = [f"{one['number']} {one['known_as']}" for _, one in table.sort_values("number").iterrows()]
        rows = [names[i:i + 4] for i in range(0, len(names), 4)]
        fig.text(left + 0.012, 1.5 / height, "\n".join("   ".join(row) for row in rows), fontsize=9.5, color=INK, va="top", linespacing=1.45)
        fig.text(left + 0.012, 1 - 1.32 / height, heading, fontsize=12.5, weight="semibold", va="center")
        fig.text(left + 0.012, 1 - 1.58 / height, f"{len(touches)} touches. The average one was {middle:.0f} yards from their own goal line",
                 color=GREY, va="center")
    fig.text(0.5, 0.62 / height, f"A bigger circle is more touches, and dashed is fewer than {least}.  Orange line: the average of all the touches",
             ha="center", va="center", color=GREY)
    add_credit(fig)
    return fig
