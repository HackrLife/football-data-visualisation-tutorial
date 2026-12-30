"""Two ways to sum things up in numbers. Chapter 12 builds each one a step at a time.

What is in here:
    match_stats()        a table of the main numbers in one match, one column for each team
    match_stats_bars()   those numbers as bars that grow out from the middle
    player_totals()      season totals for every player in a team
    per_90()             the same totals for every 90 minutes on the pitch
    comparison_table()   a few players side by side, number by number

    from match_charts import match_stats_bars
    match_stats_bars(3943043, "Spain had twice as many shots on target as England",
                     teams=["Spain", "England"])

Penalty shootouts are always left out.
"""
import pandas as pd

from course_data import get, get_raw, minutes_played
from course_style import (BLUE, BLUE_SOFT, GREY, GREY_SOFT, INK, LINE, ORANGE, ORANGE_SOFT,
                          add_credit, new_chart)

ON_TARGET = ["Goal", "Saved", "Saved to Post"]


def _in_box(events):
    """True for everything that happened in the penalty area the team was attacking."""
    x, y = events["location"].str[0], events["location"].str[1]
    return (x >= 102) & y.between(18, 62)


def _marks(events):
    """One True or False column for each thing we count."""
    kind = events["type.name"]

    def column(name):
        return events[name] if name in events else pd.Series(index=events.index, dtype=object)

    shot, passed = kind == "Shot", kind == "Pass"
    scored = shot & (column("shot.outcome.name") == "Goal")
    penalty = shot & (column("shot.type.name") == "Penalty")
    return pd.DataFrame({
        "shot": shot,
        "on_target": shot & column("shot.outcome.name").isin(ON_TARGET),
        "goal": scored,
        "penalty": penalty,
        "completed": passed & column("pass.outcome.name").isna(),
        "corner": passed & (column("pass.type.name") == "Corner"),
        "led_to_shot": passed & (column("pass.shot_assist").eq(True) | column("pass.goal_assist").eq(True)),
        "dribble": (kind == "Dribble") & (column("dribble.outcome.name") == "Complete"),
        "received_in_box": (kind == "Ball Receipt*") & column("ball_receipt.outcome.name").isna() & _in_box(events),
        "pressure": kind == "Pressure",
        "foul": kind == "Foul Committed",
    })


def match_stats(match_id):
    """The main numbers in one match. One row for each number, one column for each team."""
    events = get(f"events/{match_id}.json")
    events = events[events["period"] < 5]
    marks = _marks(events)
    names = {"shot": "Shots", "on_target": "Shots on target", "completed": "Passes completed",
             "received_in_box": "Passes received in the box", "corner": "Corners",
             "pressure": "Pressures", "foul": "Fouls"}
    counts = marks[list(names)].groupby(events["team.name"]).sum().rename(columns=names)
    counts.insert(0, "Expected goals (xG)", events.groupby("team.name")["shot.statsbomb_xg"].sum())
    return counts.T.rename(columns=lambda team: team.removesuffix(" Women's")).rename_axis(columns=None)


def match_stats_bars(match, title, subtitle="", teams=None):
    """Bars that grow out from the middle. Give it a match number, or your own table
    with one row for each number and one column for each team.

    teams puts them in the order you want, for example ["Spain", "England"].
    """
    table = match if isinstance(match, pd.DataFrame) else match_stats(match)
    table = table[teams] if teams else table
    fig, ax = new_chart(title, subtitle, width=9.6, height=2.55 + 0.52 * len(table))
    left_team, right_team = table.columns
    gap = 0.36                                     # half of the space kept for the words
    for row, (name, (left, right)) in enumerate(table.iterrows()):
        both = left + right
        digits = 0 if left % 1 == right % 1 == 0 else 2         # 518, but 1.79
        ax.text(0, row, name, ha="center", va="center", fontsize=11)
        for value, other, side, strong, soft in [(left, right, -1, BLUE, BLUE_SOFT),
                                                 (right, left, 1, ORANGE, ORANGE_SOFT)]:
            share = value / both if both else 0
            ax.barh(row, side, left=side * gap, height=0.56, color=GREY_SOFT, zorder=1)
            ax.barh(row, side * share, left=side * gap, height=0.56, zorder=2,
                    color=strong if value > other else soft)
            ax.text(side * (gap + 1.03), row, f"{value:,.{digits}f}", ha="left" if side > 0 else "right", va="center",
                    fontsize=11.5, weight="semibold" if value > other else "normal")
    for team, side, colour in [(left_team, -1, BLUE), (right_team, 1, ORANGE)]:
        ax.text(side * (gap + 0.5), -0.85, team, ha="center", va="center", fontsize=12.5, weight="semibold")
        ax.plot([side * gap, side * (gap + 1)], [-0.5, -0.5], color=colour, linewidth=2.4)
    ax.set_xlim(-1.56, 1.56)
    ax.set_ylim(len(table) - 0.5, -1.15)
    ax.axis("off")
    fig.text(0.5, 0.62 / fig.get_figheight(), "Bar length: a team's share of the two teams' total. Strong colour: the higher number",
             ha="center", fontsize=9.5, color=GREY)
    add_credit(fig)
    return fig, ax


def player_totals(team, matches):
    """Season totals for everyone who played for a team.

    matches is a match list, for example get("matches/2/27.json").
    """
    played = matches[(matches["home_team.home_team_name"] == team) | (matches["away_team.away_team_name"] == team)]
    tables, known_as = [], {}
    for match_id in played["match_id"]:
        events = get(f"events/{match_id}.json")
        minutes = minutes_played(events)
        minutes = minutes[minutes["team.name"] == team].set_index("player.id")["minutes"]
        events = events[(events["period"] < 5) & (events["team.name"] == team)]
        marks = _marks(events)
        open_play = marks["shot"] & ~marks["penalty"]
        counted = pd.DataFrame({
            "goals": marks["goal"],
            "goals_no_pens": marks["goal"] & ~marks["penalty"],
            "shots": open_play,
            "xg": events["shot.statsbomb_xg"].where(open_play, 0),
            "led_to_shot": marks["led_to_shot"],
            "dribbles": marks["dribble"],
            "received_in_box": marks["received_in_box"],
            "pressures": marks["pressure"],
        }).groupby(events["player.id"]).sum()
        tables.append(counted.join(minutes, how="outer").fillna(0))
        for side in get_raw(f"lineups/{match_id}.json"):
            known_as |= {player["player_id"]: player["player_nickname"] or player["player_name"]
                         for player in side["lineup"]}
    totals = pd.concat(tables).groupby(level=0).sum()
    totals.insert(0, "minutes", totals.pop("minutes"))
    totals.index = totals.index.map(known_as).rename("player")
    whole = totals.columns.difference(["minutes", "xg"])
    return totals.astype({name: int for name in whole})


def per_90(totals):
    """Divide every column by the minutes and multiply by 90. The minutes themselves stay."""
    rates = totals.drop(columns="minutes").div(totals["minutes"], axis=0) * 90
    rates.insert(0, "minutes", totals["minutes"])
    return rates


def comparison_table(table, title, subtitle="", under=None):
    """A few players side by side. One row for each player, one column for each number.

    under is a list of short notes to write below the names, such as the club.
    The bars compare players within one line only. The highest gets the strong colour.
    """
    count, lines = len(table), len(table.columns)
    fig, ax = new_chart(title, subtitle, width=max(9, 4 + 1.95 * count), height=2.75 + 0.62 * lines)
    for place, player in enumerate(table.index):
        ax.text(place, -0.95, player, fontsize=12.5, weight="semibold", va="center")
        if under:
            ax.text(place, -0.6, under[place], fontsize=9.5, color=GREY, va="center")
    for row, name in enumerate(table.columns):
        values = table[name]
        digits = 0 if (values == values.round()).all() else 2 if values.max() < 10 else 1
        shown = values.round(digits)
        ax.plot([-1.42, count - 0.12], [row - 0.42, row - 0.42], color=LINE, linewidth=0.8)
        ax.text(-1.42, row, name, va="center")
        for place, value in enumerate(values):
            top = shown.iloc[place] == shown.max()
            ax.text(place, row - 0.1, f"{value:,.{digits}f}", va="center", fontsize=11.5,
                    weight="semibold" if top else "normal")
            ax.barh(row + 0.2, 0.8, left=place, height=0.13, color=GREY_SOFT)
            ax.barh(row + 0.2, 0.8 * value / values.max() if values.max() else 0, left=place, height=0.13,
                    color=BLUE if top else BLUE_SOFT)
    ax.set_xlim(-1.45, count - 0.1)
    ax.set_ylim(lines - 0.45, -1.2)
    ax.axis("off")
    fig.text(0.35 / fig.get_figwidth(), 0.62 / fig.get_figheight(),
             "Compare the bars along one line only. Strong colour: the highest", fontsize=9.5, color=GREY)
    add_credit(fig)
    return fig, ax
