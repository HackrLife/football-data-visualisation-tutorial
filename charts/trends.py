"""How things change over time. Chapter 21 builds each chart a step at a time.

What is in here:
    team_matches()    one row for each match a team played, in the right order
    season_lines()    one or two numbers, match by match
    rolling_xg()      chances made and given away over the last few matches
    in_final_third()  how often each side got the ball into the last third, in blocks of five minutes
    momentum()        the same as a chart, with the goals

    from trends import team_matches, rolling_xg
    chelsea = team_matches(get("matches/2/27.json"), "Chelsea")
    rolling_xg(chelsea, "Your title", "Your subtitle")
"""
import numpy as np
import pandas as pd

from course_data import get_raw
from course_style import BLUE, BLUE_SOFT, GREY, INK, LINE, ORANGE, ORANGE_SOFT, add_credit, new_chart


def team_matches(matches, team):
    """One row for each match, first to last. Penalties are left out of the xG, and so are shoot-outs."""
    rows = []
    for match in matches.to_dict("records"):
        home, away = match["home_team.home_team_name"], match["away_team.away_team_name"]
        if team not in (home, away):
            continue
        other = away if team == home else home
        passes, chances = {home: 0, away: 0}, {home: 0, away: 0}
        for event in get_raw(f"events/{match['match_id']}.json"):
            kind, side = event["type"]["name"], event["team"]["name"]
            if event["period"] == 5:
                continue
            if kind == "Pass" and "outcome" not in event["pass"]:
                passes[side] += 1
            if kind == "Shot" and event["shot"]["type"]["name"] != "Penalty":
                chances[side] += event["shot"]["statsbomb_xg"]
        goals = {home: match["home_score"], away: match["away_score"]}
        rows.append({"date": match["match_date"], "match_id": match["match_id"], "opponent": other, "at_home": team == home,
                     "goals": goals[team], "their_goals": goals[other], "passes": passes[team], "their_passes": passes[other],
                     "xg": chances[team], "their_xg": chances[other]})
    if not rows:
        raise ValueError(f"{team} is not in this match list. Check how the name is written there.")
    table = pd.DataFrame(rows).sort_values("date", ignore_index=True)
    table["points"] = np.select([table["goals"] > table["their_goals"], table["goals"] == table["their_goals"]], [3, 1], 0)
    table.index = table.index + 1
    table.index.name = "match"
    return table


def _axes(title, subtitle, height=6.2):
    fig, ax = new_chart(title, subtitle, width=10.4, height=height)
    ax.set_position([0.075, 0.17, 0.79, 0.64])
    ax.spines[["top", "right"]].set_visible(False)
    return fig, ax


def _ends(ax, x, values, words, colours, gap):
    """Write the names at the ends of the lines, and push them apart if they would touch."""
    order = np.argsort(values)
    places = np.array(values, dtype=float)
    if len(places) == 2 and abs(places[0] - places[1]) < gap:
        places[order] = places.mean() + np.array([-gap / 2, gap / 2])
    for place, word, colour in zip(places, words, colours):
        ax.text(x, place, word, color=colour, weight="semibold", va="center")


def season_lines(table, mine, theirs=None, title="", subtitle="", names=("This team", "Opponents"), average=None, y_label=""):
    """mine and theirs are column names, such as "passes" and "their_passes".

    average    how many matches to average over. The single matches are then drawn as pale dots.
    """
    fig, ax = _axes(title, subtitle)
    ends, words, colours = [], [], []
    for column, name, colour, soft in zip([mine, theirs], names, [BLUE, ORANGE], [BLUE_SOFT, ORANGE_SOFT]):
        if column is None:
            continue
        line = table[column]
        if average:
            ax.scatter(table.index, line, s=26, color=soft, zorder=2)
            line = line.rolling(average).mean()
        ax.plot(table.index, line, color=colour, linewidth=2.4, marker=None if average else "o", markersize=4.5, zorder=3)
        ends.append(line.iloc[-1])
        words.append(name)
        colours.append(colour)
    low, high = ax.get_ylim()
    ax.set_ylim(min(0, low), high)
    _ends(ax, len(table) + 0.7, ends, words, colours, (high - min(0, low)) * 0.055)
    ax.set_xlim(0.3, len(table) + 0.5)
    ax.set_xlabel("Match of the season")
    ax.set_ylabel(y_label)
    add_credit(fig)
    return fig, ax


def rolling_xg(table, title, subtitle="", matches=10, names=("Chances made", "Chances given away"), mark=None):
    """The average xG over the last few matches. Blue where the team made more, orange where it gave away more.

    mark   a line down the chart, such as {16: "New manager"}: after match 16
    """
    made, given = table["xg"].rolling(matches).mean().dropna(), table["their_xg"].rolling(matches).mean().dropna()
    fig, ax = _axes(title, subtitle)
    ax.fill_between(made.index, made, given, where=made >= given, interpolate=True, color=BLUE_SOFT, alpha=0.55, linewidth=0)
    ax.fill_between(made.index, made, given, where=made <= given, interpolate=True, color=ORANGE_SOFT, alpha=0.7, linewidth=0)
    ax.plot(made.index, made, color=BLUE, linewidth=2.4)
    ax.plot(given.index, given, color=ORANGE, linewidth=2.4)
    top = max(made.max(), given.max()) * 1.18
    _ends(ax, len(table) + 0.5, [made.iloc[-1], given.iloc[-1]], [name.replace(" given", "\ngiven") for name in names],
          [BLUE, ORANGE], top * 0.09)
    for after, words in (mark or {}).items():
        ax.axvline(after + 0.5, color=INK, linewidth=1, linestyle=(0, (4, 3)))
        ax.text(after + 0.8, top * 0.985, words, va="top")
    ax.set_xlim(matches - 0.5, len(table) + 0.2)
    ax.set_ylim(0, top)
    ax.set_xlabel(f"Match of the season. Each point is the average of the last {matches} matches")
    ax.set_ylabel("xG per match, without penalties")
    add_credit(fig)
    return fig, ax


def _block(event):
    """Which five minutes an event belongs to. Time added on stays with the last block of its own half."""
    last = {1: 8, 2: 17, 3: 20, 4: 23}[event["period"]]
    return min(event["minute"] // 5, last)


def in_final_third(match_id):
    """One row for each block of five minutes, one column for each team.

    It counts completed passes, carries and shots that end in the last third.
    """
    counted, teams = [], []
    for event in get_raw(f"events/{match_id}.json"):
        kind = event["type"]["name"]
        if event["period"] == 5:
            continue
        if kind == "Starting XI":
            teams.append(event["team"]["name"])
        if kind not in ("Pass", "Carry", "Shot"):
            continue
        part = event[kind.lower()]
        if kind == "Pass" and "outcome" in part:
            continue
        if part["end_location"][0] >= 80:
            counted.append((_block(event), event["team"]["name"]))
    counted = pd.DataFrame(counted, columns=["block", "team"])
    table = counted.groupby(["block", "team"]).size().unstack(fill_value=0)
    length = 24 if table.index.max() > 17 else 18
    return table.reindex(index=range(length), columns=teams, fill_value=0)


def momentum(match_id, title, subtitle="", names=None):
    """The first team in the file is drawn upwards and the other downwards. names gives them shorter names."""
    table = in_final_third(match_id)
    up, down = table.columns
    names = names or {}
    lead = table[up] - table[down]
    goals = []
    for event in get_raw(f"events/{match_id}.json"):
        kind, side = event["type"]["name"], event["team"]["name"]
        scored = kind == "Shot" and event["shot"]["outcome"]["name"] == "Goal"
        if event["period"] < 5 and (scored or kind == "Own Goal For"):
            goals.append((_block(event), side))
    fig, ax = new_chart(title, subtitle, width=10.4, height=6)
    ax.set_position([0.075, 0.17, 0.89, 0.62])
    ax.bar(lead.index + 0.5, lead, width=0.84, color=[BLUE if number >= 0 else ORANGE for number in lead], zorder=2)
    ax.axhline(0, color=INK, linewidth=1, zorder=3)
    reach = abs(lead).max()
    stacked = {}
    for block, side in goals:
        sign = 1 if side == up else -1
        start = max(0, lead[block] * sign) + reach * 0.1
        place = start + reach * 0.13 * stacked.get((block, side), 0)
        stacked[(block, side)] = stacked.get((block, side), 0) + 1
        ax.scatter(block + 0.5, sign * place, s=95, color="white", edgecolor=BLUE if side == up else ORANGE, linewidth=2.4, zorder=4)
    room = reach * (1.32 + 0.13 * max(list(stacked.values()) + [1]))
    ax.set_ylim(-room, room)
    ax.set_xlim(0, len(lead))
    for place in range(9, len(lead), 9) if len(lead) == 18 else (9, 18, 21):
        ax.axvline(place, color=GREY, linewidth=1, linestyle=(0, (4, 3)), zorder=1)
    ax.text(0.15, room * 0.97, f"{names.get(up, up)} on top", color=BLUE, weight="semibold", va="top")
    ax.text(0.15, -room * 0.97, f"{names.get(down, down)} on top", color=ORANGE, weight="semibold", va="bottom")
    ticks = range(0, len(lead) + 1, 3)
    ax.set_xticks(ticks, [place * 5 for place in ticks])
    ax.set_xlabel("Minute, in blocks of five. Time added on is in the last block of each half. Ring: a goal")
    ax.set_yticks([])
    ax.spines[["top", "right", "left"]].set_visible(False)
    add_credit(fig)
    return fig, ax
