"""Maps for passes that have a name of their own. Chapter 14 builds each one a step at a time.

What is in here:
    team_passes()          every open-play pass by a team over many matches, with its marks
    cross_map()            crosses by one or two players, all turned to come from the left
    through_switch_map()   one player's through balls and switches, side by side
    receipt_map()          where one or two players got the ball in a match, and where it missed them

    from special_passes import receipt_map
    receipt_map(3943043, ["Harry Kane"], "More than half of the balls to Kane never reached him")

What counts as a cross, a through ball or a switch is StatsBomb's decision.
"""
import pandas as pd

from course_data import get, get_raw
from course_style import (BLUE, GREY, INK, ORANGE, add_credit, draw_half_pitch, draw_pitch, new_chart)

SET_PIECES = ["Corner", "Free Kick", "Throw-in", "Goal Kick", "Kick Off"]
PALE = "#C5CAD2"


def _known_as(match_id):
    """The name each player is known by. StatsBomb gives the full name when there is no other."""
    return {player["player_name"]: player["player_nickname"] or player["player_name"]
            for team in get_raw(f"lineups/{match_id}.json") for player in team["lineup"]}


def _column(table, name):
    """A column, or an empty one when nothing of that kind happened in the match."""
    return table[name] if name in table else pd.Series(index=table.index, dtype=object)


def _check(name, names):
    if name not in set(names.dropna()):
        raise ValueError(f"No player called {name!r}. These are the names: " + ", ".join(sorted(names.dropna().unique())))


def _arrow(ax, start, end, **look):
    ax.annotate("", xy=end, xytext=start, zorder=3,
                arrowprops=dict(arrowstyle="-|>", shrinkA=0, shrinkB=0, **look))


def _two_maps(title, subtitle, count, key, half=False):
    """The page for one or two maps. Gives back the page and a function that adds a map with its heading."""
    two = count > 1
    width, height = ((11.8, 6.0) if two else (8.6, 6.6)) if half else ((12.6, 6.2) if two else (9.4, 7.2))
    fig, whole = new_chart(title, subtitle, width=width, height=height)
    whole.remove()
    fig.text(0.5, 0.72 / height, key, ha="center", va="center", color=GREY)

    def add(place, heading, note):
        left = 0.02 + place * 0.49
        ax = fig.add_axes([left, 0.95 / height, 0.47 if two else 0.96, 1 - 2.72 / height])
        fig.text(left + 0.012, 1 - 1.32 / height, heading, fontsize=12.5, weight="semibold", va="center")
        fig.text(left + 0.012, 1 - 1.58 / height, note, color=GREY, va="center")
        return ax

    return fig, add


def team_passes(team, matches):
    """Every open-play pass by a team. matches is a match list, for example get("matches/2/27.json")."""
    played = matches[(matches["home_team.home_team_name"] == team) | (matches["away_team.away_team_name"] == team)]
    tables, names = [], {}
    for match_id in played["match_id"]:
        events = get(f"events/{match_id}.json")
        names |= _known_as(match_id)
        passes = events[(events["type.name"] == "Pass") & (events["team.name"] == team) & (events["period"] < 5)
                        & ~events["pass.type.name"].isin(SET_PIECES)]
        tables.append(pd.DataFrame({
            "match_id": match_id, "player": passes["player.name"],
            "x": passes["location"].str[0], "y": passes["location"].str[1],
            "end_x": passes["pass.end_location"].str[0], "end_y": passes["pass.end_location"].str[1],
            "arrived": passes["pass.outcome.name"].isna(),
            "cross": _column(passes, "pass.cross").eq(True),
            "through": _column(passes, "pass.technique.name").eq("Through Ball"),
            "switch": _column(passes, "pass.switch").eq(True)}))
    table = pd.concat(tables, ignore_index=True)
    table["known_as"] = table["player"].map(names)
    return table


def cross_map(table, players, title, subtitle=""):
    """Crosses by one or two players. Those from the right are flipped, so all of them come from the left."""
    players = [players] if isinstance(players, str) else list(players)
    fig, add = _two_maps(title, subtitle or "Crosses in open play. Right-wing crosses are flipped, so all come from the left",
                         len(players), "Blue: reached a teammate.  Grey: didn't", half=True)
    for place, name in enumerate(players):
        _check(name, table["player"])
        ours = table[(table["player"] == name) & table["cross"]].sort_values("arrived")
        good = ours["arrived"].sum()
        share = f" ({good / len(ours):.0%})" if len(ours) else ""
        ax = add(place, table.loc[table["player"] == name, "known_as"].iloc[0], f"{len(ours)} crosses, {good} arrived{share}")
        draw_half_pitch(ax, start=80)
        for _, one in ours.iterrows():
            flip = one["y"] > 40
            start, end = [(80 - side if flip else side, up) for side, up in
                          ((one["y"], one["x"]), (one["end_y"], one["end_x"]))]
            _arrow(ax, start, end, color=BLUE if one["arrived"] else PALE,
                   linewidth=1.3 if one["arrived"] else 0.8, mutation_scale=9)
    add_credit(fig)
    return fig


def through_switch_map(table, player, title, subtitle=""):
    """One player's through balls on the left and switches on the right."""
    _check(player, table["player"])
    his = table[table["player"] == player]
    fig, add = _two_maps(title, subtitle or f"{his['known_as'].iloc[0]}, open play. The attack goes to the right", 2,
                         "Blue: arrived.  Orange and dashed: didn't")
    for place, (kind, words) in enumerate([("through", "Through balls"), ("switch", "Switches")]):
        ours = his[his[kind]].sort_values("arrived")
        ax = add(place, words, f"{len(ours)} tried, {ours['arrived'].sum()} arrived")
        draw_pitch(ax)
        for _, one in ours.iterrows():
            _arrow(ax, (one["x"], one["y"]), (one["end_x"], one["end_y"]), linewidth=1.4, alpha=0.75,
                   color=BLUE if one["arrived"] else ORANGE, linestyle="-" if one["arrived"] else "--")
    add_credit(fig)
    return fig


def receipt_map(match_id, players, title, subtitle=""):
    """Where one or two players were when a pass was meant for them, in one match."""
    players = [players] if isinstance(players, str) else list(players)
    events = get(f"events/{match_id}.json")
    events = events[events["period"] < 5]
    receipts = events[events["type.name"] == "Ball Receipt*"]
    names = _known_as(match_id)
    fig, add = _two_maps(title, subtitle or "The attack goes to the right", len(players),
                         "Blue: got the ball.  Orange circle: it was meant for them and didn't arrive")
    for place, name in enumerate(players):
        _check(name, events["player.name"])
        ours = receipts[receipts["player.name"] == name]
        x, y = ours["location"].str[0], ours["location"].str[1]
        got = _column(ours, "ball_receipt.outcome.name").isna()
        in_box = (got & (x >= 102) & y.between(18, 62)).sum()
        ax = add(place, names.get(name, name), f"Got it {got.sum()} times out of {len(ours)}, {in_box} in the box")
        draw_pitch(ax)
        ax.scatter(x[got], y[got], s=80, color=BLUE, edgecolor=INK, linewidth=0.9, zorder=4)
        ax.scatter(x[~got], y[~got], s=80, color="white", edgecolor=ORANGE, linewidth=1.8, zorder=3)
    add_credit(fig)
    return fig
