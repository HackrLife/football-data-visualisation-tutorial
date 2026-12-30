"""Three ways to draw shots. Chapter 11 builds each one a step at a time.

What is in here:
    match_shots()         a table with one row for each shot in a match
    shot_map()            both teams' shots in one match, on a full pitch
    shots_conceded()      a table of every shot a team faced in a season
    shots_conceded_map()  those shots on the end of the pitch they defended
    xg_timeline()         expected goals adding up through a match

Shots in a penalty shootout are always left out. Own goals are nobody's shot, so
they are not in any of the tables.

    from shot_charts import shot_map, xg_timeline
    shot_map(3869685, "Argentina had twice as many shots as France")
"""
import pandas as pd
from matplotlib.patheffects import withStroke

from course_data import get, get_raw
from course_style import (BLUE, BLUE_SOFT, GREY, INK, LINE, ORANGE, ORANGE_SOFT,
                          add_credit, draw_half_pitch, draw_pitch, new_chart)

KICK_OFF = {1: 0, 2: 45, 3: 90, 4: 105}           # what the clock says when each period starts
LOOK = [(BLUE, BLUE_SOFT, "white"), (ORANGE, ORANGE_SOFT, INK)]  # strong, soft, numbers on top


def _known_as(match_id):
    """The name each player is known by. StatsBomb gives the full name when there is no other."""
    return {player["player_name"]: player["player_nickname"] or player["player_name"]
            for team in get_raw(f"lineups/{match_id}.json") for player in team["lineup"]}


def _short(team):
    """StatsBomb writes "Spain Women's". The subtitle can say which competition it was."""
    return team.removesuffix(" Women's")


def _surname(name):
    """Drop the first name: "Ángel Di María" becomes "Di María". Very long names keep the last part only."""
    parts = name.split()
    return parts[-1] if len(parts) > 3 else " ".join(parts[1:]) or name


def _minute(period, minute):
    """23 for the 23rd minute, 45+2 for the second minute of added time."""
    last = {1: 45, 2: 90, 3: 105, 4: 120}[period]
    return f"{last}+{minute - last + 1}" if minute >= last else str(minute + 1)


def _clock(events):
    """Minutes since kick-off with added time counted, and how long each period lasted."""
    into_period = events["minute"] + events["second"] / 60 - events["period"].map(KICK_OFF)
    length = into_period[events["type.name"] == "Half End"].groupby(events["period"]).max()
    before = length.cumsum().shift(fill_value=0)
    return into_period + events["period"].map(before), length


def match_shots(match_id):
    """One row for each shot, in the order they were taken."""
    events = get(f"events/{match_id}.json")
    events = events[events["period"] < 5].copy()
    events["clock"], _ = _clock(events)
    shots = events[events["type.name"] == "Shot"]
    return pd.DataFrame({
        "minute": [_minute(*when) for when in zip(shots["period"], shots["minute"])],
        "clock": shots["clock"],
        "player": shots["player.name"].map(_known_as(match_id)),
        "team": shots["team.name"],
        "x": shots["location"].str[0],
        "y": shots["location"].str[1],
        "xg": shots["shot.statsbomb_xg"],
        "goal": shots["shot.outcome.name"] == "Goal",
        "penalty": shots["shot.type.name"] == "Penalty",
    }).reset_index(drop=True)


def _teams(match_id):
    """The two teams, in the order StatsBomb lists them."""
    return [team["team_name"] for team in get_raw(f"lineups/{match_id}.json")]


def shot_map(match_id, title, subtitle="", teams=None):
    """Every shot in a match. The first team attacks to the right, the second to the left.

    teams changes the order or picks the two sides, for example ["France", "Argentina"].
    """
    shots = match_shots(match_id)
    teams = teams or _teams(match_id)
    fig, ax = new_chart(title, subtitle, width=10.6, height=7.2)
    ax.set_position([0.3 / 10.6, 1.35 / 7.2, 7.4 / 10.6, 4.55 / 7.2])
    draw_pitch(ax)

    shots["across"], shots["down"] = shots["x"], shots["y"]
    away = shots["team"] == teams[1]
    shots.loc[away, "across"] = 120 - shots["x"]
    shots.loc[away, "down"] = 80 - shots["y"]

    goals = shots[shots["goal"]]
    number = {row: place for place, row in enumerate(goals.index, start=1)}
    for team, (strong, soft, writing), middle, name in zip(teams, LOOK, (90, 30), ("right", "left")):
        ours = shots[shots["team"] == team]
        missed, scored = ours[~ours["goal"]], ours[ours["goal"]]
        ax.scatter(missed["across"], missed["down"], s=900 * missed["xg"], color=soft,
                   edgecolor=strong, linewidth=1.1, zorder=3)
        ax.scatter(scored["across"], scored["down"], s=900 * scored["xg"], color=strong,
                   edgecolor=INK, linewidth=1.1, zorder=4)
        # goals from exactly the same place, such as two penalties, share one label
        for (across, down), same in scored.groupby(["across", "down"]):
            words = ", ".join(str(number[row]) for row in same.index)
            small = same["xg"].max() < 0.15        # no room inside, so the number goes beside it
            ax.annotate(words, (across, down), xytext=(9, 7) if small else (0, 0),
                        textcoords="offset points", ha="center", va="center", fontsize=9.5,
                        weight="semibold", color=INK if small else writing, zorder=6,
                        path_effects=[withStroke(linewidth=2.5, foreground="white")] if small else [])
        ax.text(middle, 5.5, f"{_short(team)}: {len(ours)} shots, {ours['xg'].sum():.2f} xG", ha="center",
                va="center", fontsize=11, weight="semibold", zorder=5)

    ax.text(119, 76, f"{_short(teams[0])} attack this way  →", ha="right", va="center", fontsize=9.5, color=GREY)
    ax.text(1, 76, f"←  {_short(teams[1])} attack this way", ha="left", va="center", fontsize=9.5, color=GREY)

    left, top, gap = 8.0 / 10.6, 5.55 / 7.2, 0.31 / 7.2
    fig.text(left, top, "Goals", weight="semibold", fontsize=11.5)
    for place, (row, goal) in enumerate(goals.iterrows(), start=1):
        up = top - 0.06 / 7.2 - place * gap
        extra = " pen" if goal["penalty"] else ""
        fig.text(left + 0.16 / 10.6, up, str(number[row]), weight="semibold", ha="right", fontsize=10.5)
        fig.text(left + 0.26 / 10.6, up, f"{_surname(goal['player'])} {goal['minute']}'{extra}", fontsize=10.5)

    key = fig.add_axes([0.35 / 10.6, 0.62 / 7.2, 7.3 / 10.6, 0.6 / 7.2])
    key.set_xlim(0, 7.3)
    key.set_ylim(0, 0.6)
    key.axis("off")
    key.text(0, 0.3, "Size shows the chance (xG):", va="center", fontsize=10, color=GREY)
    for across, value in ((2.1, 0.05), (2.75, 0.3), (3.55, 0.78)):
        key.scatter(across, 0.3, s=900 * value, color="white", edgecolor=GREY, linewidth=1.1)
        key.text(across + 0.1 + 0.25 * value ** 0.5, 0.3, f"{value}", va="center", fontsize=10, color=GREY)
    key.text(4.75, 0.3, "Strong colour: goal", va="center", fontsize=10, color=GREY)
    add_credit(fig)
    return fig, ax


def shots_conceded(team, matches, penalties=False):
    """Every shot taken against a team. matches is a match list, for example get("matches/2/27.json")."""
    played = matches[(matches["home_team.home_team_name"] == team)
                     | (matches["away_team.away_team_name"] == team)].sort_values("match_date")
    tables = []
    for number, (_, match) in enumerate(played.iterrows(), start=1):
        events = get(f"events/{match['match_id']}.json")
        shots = events[(events["type.name"] == "Shot") & (events["team.name"] != team)
                       & (events["period"] < 5)]
        tables.append(pd.DataFrame({
            "match": number, "date": match["match_date"], "opponent": shots["team.name"],
            "player": shots["player.name"], "x": shots["location"].str[0], "y": shots["location"].str[1],
            "xg": shots["shot.statsbomb_xg"], "goal": shots["shot.outcome.name"] == "Goal",
            "penalty": shots["shot.type.name"] == "Penalty"}))
    shots = pd.concat(tables, ignore_index=True)
    return shots if penalties else shots[~shots["penalty"]].reset_index(drop=True)


def shots_conceded_map(panels, title, subtitle=""):
    """Shots a team faced. panels is a dictionary of one or two tables, with a heading for each:
    {"August to December": first, "January to May": second}"""
    count = len(panels)
    width, height = (11.4, 6.3) if count == 2 else (9, 6.9)
    fig, whole = new_chart(title, subtitle, width=width, height=height)
    whole.remove()
    space = (width - 0.7 - 0.4 * (count - 1)) / count
    longest = min(shots["x"].min() for shots in panels.values())
    start = min(78, int(longest) - 2)              # far enough back to show every shot
    for place, (heading, shots) in enumerate(panels.items()):
        left = 0.35 + place * (space + 0.4)
        ax = fig.add_axes([left / width, 1.15 / height, space / width, (height - 3.0) / height])
        draw_half_pitch(ax, start=start)
        other, goals = shots[~shots["goal"]], shots[shots["goal"]]
        ax.scatter(other["y"], other["x"], s=420 * other["xg"], color=BLUE_SOFT, edgecolor=BLUE,
                   linewidth=0.8, zorder=2)
        ax.scatter(goals["y"], goals["x"], s=420 * goals["xg"], color=ORANGE, edgecolor=INK,
                   linewidth=0.8, zorder=3)
        fig.text((left + 0.05) / width, 1 - 1.3 / height, heading, fontsize=12.5, weight="semibold")
        fig.text((left + 0.05) / width, 1 - 1.55 / height,
                 f"{len(shots)} shots, {shots['xg'].sum():.1f} xG, {len(goals)} goals", fontsize=11, color=GREY)

    key = fig.add_axes([0.35 / width, 0.55 / height, 8.3 / width, 0.5 / height])
    key.set_xlim(0, 8.3)
    key.set_ylim(0, 0.5)
    key.axis("off")
    key.scatter(0.12, 0.25, s=70, color=ORANGE, edgecolor=INK, linewidth=0.8)
    key.text(0.27, 0.25, "Goal", va="center", fontsize=10.5)
    key.scatter(0.95, 0.25, s=70, color=BLUE_SOFT, edgecolor=BLUE, linewidth=0.8)
    key.text(1.1, 0.25, "No goal", va="center", fontsize=10.5)
    key.text(2.2, 0.25, "Size shows the chance (xG):", va="center", fontsize=10.5, color=GREY)
    for across, value in ((4.2, 0.05), (4.85, 0.3), (5.55, 0.7)):
        key.scatter(across, 0.25, s=420 * value, color="white", edgecolor=GREY, linewidth=1)
        key.text(across + 0.09 + 0.17 * value ** 0.5, 0.25, f"{value}", va="center", fontsize=10.5, color=GREY)
    add_credit(fig)
    return fig


def xg_timeline(match_id, title, subtitle="", teams=None, move=None):
    """Expected goals adding up minute by minute, with every goal marked.

    move shifts a goal's label when two are on top of each other. It is a dictionary from
    the minute, as printed, to how far to go across and up in points: {"81": (8, 10)}.
    """
    events = get(f"events/{match_id}.json")
    events = events[events["period"] < 5]
    _, length = _clock(events)
    end = length.sum()
    shots = match_shots(match_id)
    teams, move = teams or _teams(match_id), move or {}

    fig, ax = new_chart(title, subtitle, width=10.6, height=6.4)
    ax.set_position([0.6 / 10.6, 1.05 / 6.4, 8.15 / 10.6, 4.05 / 6.4])
    totals = [shots.loc[shots["team"] == team, "xg"].sum() for team in teams]
    top = max(totals) * 1.12
    for team, total, (strong, _, _) in zip(teams, totals, LOOK):
        ours = shots[shots["team"] == team].copy()
        ours["so_far"] = ours["xg"].cumsum()
        ax.step([0, *ours["clock"], end], [0, *ours["so_far"], total], where="post",
                color=strong, linewidth=2.4, zorder=3)
        goals = ours[ours["goal"]]
        ax.scatter(goals["clock"], goals["so_far"], s=85, color=strong, edgecolor=INK, linewidth=1.1, zorder=4)
        for _, goal in goals.iterrows():
            across, up = move.get(goal["minute"], (-7, 7) if goal["clock"] > 14 else (7, 9))
            extra = " pen" if goal["penalty"] else ""
            ax.annotate(f"{_surname(goal['player'])} {goal['minute']}'{extra}", (goal["clock"], goal["so_far"]),
                        xytext=(across, up), textcoords="offset points", ha="right" if across < 0 else "left",
                        va="center", fontsize=10, zorder=5,
                        path_effects=[withStroke(linewidth=3, foreground="white")])
        ax.text(end + 1.2, total, f"{_short(team)}\n{total:.2f} xG", va="center", fontsize=11, weight="semibold")

    # The clock goes back to 45:00 after half-time, so each period gets its own ticks.
    places, names, start = [0], ["0"], 0
    for period, minutes in length.items():
        for step in (15, 30, 45):
            if step <= minutes and KICK_OFF[period] + step <= {1: 45, 2: 90, 3: 105, 4: 120}[period]:
                places.append(start + step)
                names.append(str(KICK_OFF[period] + step))
        start += minutes
        if period < length.index.max():
            ax.axvline(start, color=LINE, linewidth=1.2, zorder=1)
            ax.text(start, top * 1.01, {1: "Half-time", 2: "90 minutes over", 3: "Break"}[period],
                    ha="center", va="bottom", fontsize=9.5, color=GREY)
    ax.set_xticks(places, names)
    ax.set_xlim(0, end)
    ax.set_ylim(0, top)
    ax.grid(axis="y", color=LINE, linewidth=0.7)
    ax.set_axisbelow(True)
    ax.tick_params(length=0)
    ax.set_xlabel("Minute")
    ax.set_ylabel("Expected goals (xG) so far")
    add_credit(fig)
    return fig, ax
