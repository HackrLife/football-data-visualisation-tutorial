"""Maps of the work a team does without the ball. Chapter 16 builds each one a step at a time.

What is in here:
    defensive_actions()   every tackle, interception, recovery, block and clearance in one match
    defensive_map()       where one or two players defended
    pressure_map()        where both teams pressed, on a grid of 18 equal zones
    ball_wins()           every time a player won the ball or picked it up, and whether it was quick
    regain_map()          where both teams got the ball back in the other half

    from defending import pressure_map
    pressure_map(3943043, "Your title")

What counts as a tackle, a pressure or a counterpress is StatsBomb's decision.
"""
import numpy as np
import pandas as pd

from course_data import get, get_raw
from course_style import (BLUE, BLUE_SOFT, GREEN, GREY, INK, ORANGE, add_credit, draw_pitch, new_chart)
from matplotlib.colors import LinearSegmentedColormap

KINDS = {"Tackle": "won it", "Interception": "won it", "Ball Recovery": "loose ball",
         "Block": "in the way", "Clearance": "in the way"}
LOOKS = {"won it": ("o", BLUE, "tackle or interception"), "loose ball": ("s", GREEN, "recovery"),
         "in the way": ("^", ORANGE, "block or clearance")}
LOST = ["Lost", "Lost In Play", "Lost Out"]

ACROSS, DOWN = np.linspace(0, 120, 7), np.linspace(0, 80, 4)      # the edges of the 18 zones
BLUES = LinearSegmentedColormap.from_list("blues", ["white", BLUE_SOFT, "#6FAEF0"])


def _column(table, name):
    """A column, or an empty one when nothing of that kind happened in the match."""
    return table[name] if name in table else pd.Series(index=table.index, dtype=object)


def _open(match_id):
    """One match without the shootout, with x, y and a clock in seconds."""
    events = get(f"events/{match_id}.json")
    events = events[events["period"] < 5].copy()
    events["x"], events["y"] = events["location"].str[0], events["location"].str[1]
    events["clock"] = events["minute"] * 60 + events["second"]
    return events


def _pages(title, subtitle, count):
    """The page for one or two pitches. Gives back the page and a function that adds a pitch."""
    width, height = (12.6, 6.2) if count > 1 else (9.4, 7.2)
    fig, whole = new_chart(title, subtitle, width=width, height=height)
    whole.remove()

    def add(place, heading, note):
        left = 0.02 + place * 0.49
        ax = fig.add_axes([left, 0.95 / height, 0.47 if count > 1 else 0.96, 1 - 2.72 / height])
        fig.text(left + 0.012, 1 - 1.32 / height, heading, fontsize=12.5, weight="semibold", va="center")
        fig.text(left + 0.012, 1 - 1.58 / height, note, color=GREY, va="center")
        draw_pitch(ax, colour="#9AA2AE")
        return ax

    return fig, add


def _key(fig, marks):
    """One row under the pitches that explains the marks."""
    fig.legend(handles=marks, loc="center", bbox_to_anchor=(0.5, 0.72 / fig.get_size_inches()[1]),
               ncol=len(marks), frameon=False, fontsize=10.5, labelcolor=GREY, handletextpad=0.3, columnspacing=1.8)


def defensive_actions(match_id):
    """Every defensive action in one match: player, team, x, y, kind, group and whether it worked."""
    events = _open(match_id)
    kind = events["type.name"].where(events["type.name"] != "Duel", _column(events, "duel.type.name"))
    events = events.assign(kind=kind)[kind.isin(KINDS)]
    lost = (_column(events, "duel.outcome.name").isin(LOST) | _column(events, "interception.outcome.name").isin(LOST)
            | _column(events, "ball_recovery.recovery_failure").eq(True))
    return pd.DataFrame({"player": events["player.name"], "team": events["team.name"],
                         "x": events["x"], "y": events["y"], "kind": events["kind"],
                         "group": events["kind"].map(KINDS), "worked": ~lost})


def defensive_map(match_id, players, title, subtitle=""):
    """Where one or two players defended. Empty marks are the tries that didn't win the ball."""
    players = [players] if isinstance(players, str) else list(players)
    table = defensive_actions(match_id)
    names = {player["player_name"]: player["player_nickname"] or player["player_name"]
             for team in get_raw(f"lineups/{match_id}.json") for player in team["lineup"]}
    fig, add = _pages(title, subtitle or "Defensive actions. The attack goes to the right", len(players))
    for place, name in enumerate(players):
        if name not in set(table["player"]):
            raise ValueError(f"No player called {name!r}. These are the names: " + ", ".join(sorted(table["player"].unique())))
        ours = table[table["player"] == name]
        ax = add(place, names.get(name, name), f"{len(ours)} actions, {(ours['x'] >= 60).sum()} in the opponents' half")
        for group, (shape, colour, _) in LOOKS.items():
            for worked, face in [(False, "white"), (True, colour)]:
                some = ours[(ours["group"] == group) & (ours["worked"] == worked)]
                ax.scatter(some["x"], some["y"], s=85, marker=shape, color=face, edgecolor=INK if worked else colour,
                           linewidth=0.8 if worked else 1.8, zorder=4)
    marks = [ax.scatter([], [], s=75, marker=shape, color=colour, edgecolor=INK, linewidth=0.8, label=words)
             for shape, colour, words in LOOKS.values()]
    marks.append(ax.scatter([], [], s=75, color="white", edgecolor=GREY, linewidth=1.8, label="empty: didn't win the ball"))
    _key(fig, marks)
    add_credit(fig)
    return fig


def pressure_map(match_id, title, subtitle=""):
    """Where both teams pressed. The number in a zone is how many times."""
    events = _open(match_id)
    teams = events["team.name"].unique()[:2]
    presses = {team: events[(events["type.name"] == "Pressure") & (events["team.name"] == team)] for team in teams}
    counts = {team: np.histogram2d(table["y"], table["x"], bins=[DOWN, ACROSS])[0] for team, table in presses.items()}
    top = max(count.max() for count in counts.values())
    fig, add = _pages(title, subtitle or "Where each team put pressure on the ball. Both attack to the right", 2)
    for place, team in enumerate(teams):
        theirs = presses[team]
        passes = ((events["type.name"] == "Pass") & (events["team.name"] != team)).sum()
        ax = add(place, team.replace(" Women's", ""), f"{len(theirs)} pressures, {(theirs['x'] >= 60).sum()} in the other half. "
                 f"{100 * len(theirs) / passes:.0f} for every 100 passes by the opponents")
        ax.pcolormesh(ACROSS, DOWN, counts[team], cmap=BLUES, vmin=0, vmax=top, edgecolor="white", linewidth=1.5, zorder=0)
        for row in range(3):
            for column in range(6):
                ax.text(ACROSS[column] + 10, DOWN[row] + 40 / 3, f"{counts[team][row, column]:.0f}", ha="center", va="center",
                        fontsize=11, zorder=4, bbox=dict(boxstyle="round,pad=0.15", color="white", alpha=0.6, linewidth=0))
    fig.text(0.5, 0.72 / 6.2, "The number is how many times they pressed in that zone", ha="center", va="center", color=GREY)
    add_credit(fig)
    return fig


def ball_wins(match_id):
    """Every ball a player won or picked up. quick is True when the same team counterpressed in the 5 seconds before."""
    events = _open(match_id)
    table = defensive_actions(match_id)
    table = table[table["worked"] & table["group"].isin(["won it", "loose ball"])]
    table = table.join(events[["period", "clock"]])
    flagged = events[_column(events, "counterpress").eq(True)]
    quick = []
    for _, win in table.iterrows():
        before = win["clock"] - flagged["clock"]
        quick.append(((flagged["team.name"] == win["team"]) & (flagged["period"] == win["period"])
                      & before.between(0, 5)).any())
    table["quick"] = quick
    return table


def regain_map(match_id, title, subtitle=""):
    """Where both teams got the ball back in the other half, and which ones came right after a counterpress."""
    events = _open(match_id)
    table = ball_wins(match_id)
    high = table[table["x"] >= 60]
    flagged = events[_column(events, "counterpress").eq(True)]
    fig, add = _pages(title, subtitle or "Balls won or picked up in the other half. Both teams attack to the right", 2)
    for place, team in enumerate(events["team.name"].unique()[:2]):
        ours, effort = high[high["team"] == team], flagged[flagged["team.name"] == team]
        ax = add(place, team.replace(" Women's", ""), f"{len(ours)} high regains, {ours['quick'].sum()} within 5 seconds of a counterpress")
        ax.scatter(effort["x"], effort["y"], s=26, color="#C5CAD2", zorder=2)
        for quick, face, edge in [(False, "white", ORANGE), (True, BLUE, INK)]:
            some = ours[ours["quick"] == quick]
            ax.scatter(some["x"], some["y"], s=95, color=face, edgecolor=edge, linewidth=0.9 if quick else 1.8, zorder=4)
    _key(fig, [ax.scatter([], [], s=85, color=BLUE, edgecolor=INK, linewidth=0.9, label="high regain, right after a counterpress"),
               ax.scatter([], [], s=85, color="white", edgecolor=ORANGE, linewidth=1.8, label="any other high regain"),
               ax.scatter([], [], s=26, color="#C5CAD2", label="counterpress action")])
    add_credit(fig)
    return fig
