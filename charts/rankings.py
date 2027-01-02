"""Season tables and rankings. Chapter 19 builds each one a step at a time.

What is in here:
    player_season()      one row for each player in a list of matches: minutes, position and ten counts
    per_90()             the same counts for every 90 minutes on the pitch
    known_as()           the everyday names of a few players
    ranked_bars()        one bar for each player, longest first
    lollipops()          the same ranking as dots on thin lines
    percentiles()        where each player stands in his group, from 0 to 100
    percentile_bars()    one or two players measured against a group

    from rankings import player_season, per_90, ranked_bars
    season = player_season(get("matches/55/282.json"))
    ranked_bars(season.set_index("player")["won_ball"], "Your title")
"""
import pandas as pd

from course_data import get_raw, minutes_played
from course_style import BLUE, BLUE_SOFT, GREY, GREY_SOFT, INK, LINE, ORANGE, ORANGE_SOFT, add_credit, new_chart

WON = ["Won", "Success", "Success In Play", "Success Out"]
CLOCK = ["Starting XI", "Substitution", "Half End", "Foul Committed", "Bad Behaviour"]     # all that minutes_played needs
COUNTS = ["won_ball", "recoveries", "pressures", "passes", "into_final_third", "set_up", "dribbles", "shots", "goals"]


def things(event):
    """The names of everything this one event counts as."""
    kind = event["type"]["name"]
    part = event.get(kind.lower().replace(" ", "_"), {})
    sort = part.get("type", {}).get("name")
    outcome = part.get("outcome", {}).get("name")
    completed = kind == "Pass" and outcome is None
    shot = kind == "Shot" and sort != "Penalty"
    found = {
        "won_ball": (sort == "Tackle" or kind == "Interception") and outcome in WON,
        "recoveries": kind == "Ball Recovery" and not part.get("recovery_failure"),
        "pressures": kind == "Pressure",
        "passes": completed,
        "into_final_third": completed and event["location"][0] < 80 <= part["end_location"][0],
        "set_up": "shot_assist" in part or "goal_assist" in part,
        "dribbles": kind == "Dribble" and outcome == "Complete",
        "shots": shot,
        "goals": shot and outcome == "Goal",
    }
    return [name for name, yes in found.items() if yes]


def player_season(matches):
    """One row for each player. matches is a match list, such as get("matches/2/27.json").

    Shots, goals and xG leave out penalties. The position is the one where the player did most of these things.
    """
    did, time, chances = [], [], []
    for match_id in matches["match_id"]:
        events = [event for event in get_raw(f"events/{match_id}.json") if event["period"] < 5]
        clock = minutes_played(pd.json_normalize([event for event in events if event["type"]["name"] in CLOCK]))
        clock["match_id"] = match_id
        time.append(clock)
        for event in events:
            if "player" in event:
                who = event["player"]["id"]
                did += [(who, event["position"]["name"], thing) for thing in things(event)]
                if event["type"]["name"] == "Shot" and event["shot"]["type"]["name"] != "Penalty":
                    chances.append((who, event["shot"]["statsbomb_xg"]))
    time = pd.concat(time)
    did = pd.DataFrame(did, columns=["id", "position", "thing"])
    chances = pd.DataFrame(chances, columns=["id", "xg"])
    season = time.groupby("player.id").agg(player=("player.name", "first"), team=("team.name", "last"),
                                           minutes=("minutes", "sum"), a_match=("match_id", "last"))
    season["player"] = season["player"].str.replace("''", "'")
    season.insert(2, "position", did.groupby("id")["position"].agg(lambda each: each.value_counts().idxmax()))
    season["position"] = season["position"].fillna("Unknown")
    season = season.join(did.groupby(["id", "thing"]).size().unstack(fill_value=0).reindex(columns=COUNTS, fill_value=0))
    season["xg"] = chances.groupby("id")["xg"].sum()
    return season.fillna({name: 0 for name in COUNTS + ["xg"]}).astype({name: int for name in COUNTS})


def per_90(season):
    """Divide the counts by the minutes and multiply by 90. Names, teams, positions and minutes stay as they are."""
    rates = season.copy()
    for name in COUNTS + ["xg"]:
        rates[name] = season[name] / season["minutes"] * 90
    return rates


def known_as(season):
    """Everyday names, one for each row: "Mesut Özil", "Pedro". Opens one line-up file for each player,
    so use it on the few you are going to draw."""
    names = []
    for who, match_id, name in zip(season.index, season["a_match"], season["player"]):
        for team in get_raw(f"lineups/{match_id}.json"):
            for player in team["lineup"]:
                if player["player_id"] == who:
                    name = (player["player_nickname"] or name).replace("''", "'")
        names.append(name)
    return names


def _ranking(values, title, subtitle, show, highlight, digits, average, lollipop):
    values = values.sort_values(ascending=False, kind="stable").head(show)
    highlight = [highlight] if isinstance(highlight, str) else list(highlight or [])
    digits = digits if digits is not None else 0 if (values == values.round()).all() else 1 if values.max() >= 10 else 2
    height = 2.35 + 0.37 * len(values)
    fig, ax = new_chart(title, subtitle, width=9.4, height=height)
    ax.set_position([0.25, 0.95 / height, 0.68, 1 - (1.75 if subtitle else 1.5) / height - 0.25 / height])
    for row, (name, value) in enumerate(values.items()):
        strong = not highlight or name in highlight
        if lollipop:
            ax.plot([0, value], [row, row], color=BLUE if strong else "#9CC4F2", linewidth=1.8, zorder=2)
            ax.scatter(value, row, s=95, color=BLUE if strong else "#9CC4F2", zorder=3)
        else:
            ax.barh(row, value, height=0.66, color=BLUE if strong else BLUE_SOFT, zorder=2)
        ax.text(value + values.max() * (0.025 if lollipop else 0.012), row, f"{value:,.{digits}f}", va="center",
                weight="semibold" if name in highlight else "normal")
        ax.text(-values.max() * 0.015, row, name, va="center", ha="right", weight="semibold" if name in highlight else "normal")
    if average is not None:
        ax.axvline(average, color=GREY, linewidth=1, linestyle=(0, (4, 3)), zorder=4 if lollipop else 1)
    ax.set_xlim(0, values.max() * 1.1)
    ax.set_ylim(len(values) - 0.4, -0.6)
    ax.axis("off")
    add_credit(fig)
    return fig, ax


def ranked_bars(values, title, subtitle="", show=10, highlight=None, digits=None):
    """values is one column with the players' names as its labels. highlight is a name, or a list of names."""
    return _ranking(values, title, subtitle, show, highlight, digits, None, False)


def lollipops(values, title, subtitle="", show=12, highlight=None, digits=None, average=None):
    """The same ranking as dots on thin lines. average draws a dashed line: say what it is in the subtitle."""
    return _ranking(values, title, subtitle, show, highlight, digits, average, True)


def percentiles(group, columns, fewer_is_better=()):
    """For each player in the group, the share of the group he equals or beats, from 0 to 100."""
    place = group[list(columns)].rank(method="max", pct=True) * 100
    for name in fewer_is_better:
        place[name] = group[name].rank(method="max", ascending=False, pct=True) * 100
    return place


def percentile_bars(group, players, measures, title, subtitle="", fewer_is_better=(), names=None):
    """One or two players against their group.

    group      a table with one row for each player, such as per_90(season)
    players    one or two full names, as written in the column player
    measures   which columns to show and what to call them: {"passes": "Passes completed"}
    """
    players = [players] if isinstance(players, str) else list(players)
    missing = [name for name in players if name not in set(group["player"])]
    if missing:
        raise ValueError(f"Not in this group: {', '.join(missing)}")
    place = percentiles(group, measures, fewer_is_better)
    rows = len(measures)
    height = 2.75 + 0.5 * rows
    fig, whole = new_chart(title, subtitle, width=12.2 if len(players) > 1 else 9.4, height=height)
    whole.remove()
    words, wide = (0.215, 0.325) if len(players) > 1 else (0.3, 0.58)
    for spot, name in enumerate(players):
        here = group.index[group["player"] == name][0]
        ax = fig.add_axes([words + spot * (wide + 0.07), 1.15 / height, wide, 0.5 * rows / height])
        for row, (column, label) in enumerate(measures.items()):
            share = place.loc[here, column]
            high = share >= 50
            ax.barh(row, 100, height=0.6, color=GREY_SOFT, zorder=1)
            ax.barh(row, share, height=0.6, color=BLUE if high else ORANGE_SOFT, zorder=2)
            inside = share >= 12
            edge = 48.5 if 50 <= share < 58 else share - 1.5        # keeps the number off the dashed line
            ax.text(edge if inside else share + 1.5, row, f"{share:.0f}", va="center", ha="right" if inside else "left",
                    color="white" if high else INK, weight="semibold", zorder=5)
            ax.text(103, row, f"{group.loc[here, column]:.{1 if group[column].max() >= 10 else 2}f}", va="center", color=GREY)
            if spot == 0:
                ax.text(-3, row, label, va="center", ha="right")
        ax.axvline(50, color=INK, linewidth=1, linestyle=(0, (4, 3)), zorder=4)
        ax.text(0, -0.85, (names or {}).get(name, name), fontsize=12.5, weight="semibold", va="center")
        ax.text(103, -0.85, "per 90", va="center", color=GREY, fontsize=9.5)
        ax.set_xlim(0, 100)
        ax.set_ylim(rows - 0.5, -0.5)
        ax.axis("off")
    fig.text(0.5, 0.78 / height, "Bar: the share of the group this player equals or beats. Dashed line: the middle of the group",
             ha="center", va="center", color=GREY)
    add_credit(fig)
    return fig
