"""Three ways to draw passes and carries. Chapter 13 builds each one a step at a time.

What is in here:
    match_moves()     a player's passes or carries in one match, one row for each
    pass_map()        those passes as arrows on a pitch
    carry_map()       the carries of one or two players
    box_passes()      a team's open-play passes into the penalty area over many matches
    box_pass_maps()   those passes for two or three players, side by side

    from pass_charts import pass_map
    pass_map(3943043, "Marc Cucurella Saseta", "One pass into the box, and it won the final")

Penalty shootouts are always left out.
"""
import pandas as pd

from course_data import get, get_raw, minutes_played
from course_style import (BLUE, GREY, INK, ORANGE, add_credit, draw_half_pitch, draw_pitch, new_chart)

SET_PIECES = ["Corner", "Free Kick", "Throw-in", "Goal Kick", "Kick Off"]


def _in_box(place):
    """True for places in the penalty area the team is attacking."""
    x, y = place.str[0], place.str[1]
    return (x >= 102) & y.between(18, 62)


def _known_as(match_id):
    """The name each player is known by. StatsBomb gives the full name when there is no other."""
    return {player["player_name"]: player["player_nickname"] or player["player_name"]
            for team in get_raw(f"lineups/{match_id}.json") for player in team["lineup"]}


def _arrow(ax, start, end, colour=BLUE, **look):
    look = {"linewidth": 1.4, "alpha": 0.7, "linestyle": "-", "mutation_scale": 10} | look
    ax.annotate("", xy=end, xytext=start, zorder=look.pop("zorder", 3),
                arrowprops=dict(arrowstyle="-|>", color=colour, shrinkA=0, shrinkB=0, **look))


def match_moves(match_id, player, kind="Pass"):
    """One row for each pass (or kind="Carry") by a player. Use the player's full name."""
    events = get(f"events/{match_id}.json")
    events = events[events["period"] < 5]
    if player not in set(events["player.name"].dropna()):
        raise ValueError(f"No player called {player!r} in this match. These are the names: "
                         + ", ".join(sorted(events["player.name"].dropna().unique())))
    moves = events[(events["type.name"] == kind) & (events["player.name"] == player)]
    end = moves[f"{kind.lower()}.end_location"]

    def column(name):
        return moves[name] if name in moves else pd.Series(index=moves.index, dtype=object)

    table = pd.DataFrame({
        "minute": moves["minute"] + 1,
        "x": moves["location"].str[0], "y": moves["location"].str[1],
        "end_x": end.str[0], "end_y": end.str[1],
        "arrived": column("pass.outcome.name").isna(),
        "assist": column("pass.goal_assist").eq(True),
        "pressed": column("under_pressure").eq(True),
    }).reset_index(drop=True)
    table["length"] = ((table["end_x"] - table["x"]) ** 2 + (table["end_y"] - table["y"]) ** 2) ** 0.5
    return table


def pass_map(match_id, player, title, subtitle=""):
    """Every pass by one player. Passes that led straight to a goal are orange."""
    passes = match_moves(match_id, player)
    fig, ax = new_chart(title, subtitle, width=9.6, height=7.1)
    draw_pitch(ax)
    for _, one in passes.iterrows():
        colour = ORANGE if one["assist"] else BLUE if one["arrived"] else GREY
        look = dict(linewidth=3, alpha=1, mutation_scale=18, zorder=4) if one["assist"] else {}
        _arrow(ax, (one["x"], one["y"]), (one["end_x"], one["end_y"]), colour,
               **look, linestyle="-" if one["arrived"] else "--")
    good, bad = passes["arrived"].sum(), (~passes["arrived"]).sum()
    words = f"Blue: arrived ({good - passes['assist'].sum()}).  Grey and dashed: went astray ({bad}).  "
    if passes["assist"].any():
        words += f"Orange: led to a goal ({passes['assist'].sum()}).  "
    ax.text(60, 86, words + "The attack goes to the right", ha="center", va="center", color=GREY)
    ax.set_ylim(89, -3)
    add_credit(fig)
    return fig, ax


def carry_map(match_id, players, title, subtitle="", shortest=10):
    """Runs with the ball by one or two players. Carries shorter than `shortest` are left out."""
    players = [players] if isinstance(players, str) else list(players)
    names = _known_as(match_id)
    two = len(players) > 1
    width, height = (12.6, 6.0) if two else (9.6, 7.0)
    subtitle = subtitle or f"Carries of {shortest} yards or more. Dot: where it began. The attack goes to the right"
    fig, whole = new_chart(title, subtitle, width=width, height=height)
    whole.remove()
    for place, player in enumerate(players):
        carries = match_moves(match_id, player, "Carry")
        long = carries[carries["length"] >= shortest]
        left = 0.02 + place * 0.49
        ax = fig.add_axes([left, 0.11, 0.47 if two else 0.96, 0.6 if two else 0.65])
        draw_pitch(ax)
        for _, one in long.iterrows():
            _arrow(ax, (one["x"], one["y"]), (one["end_x"], one["end_y"]), linewidth=1.8, alpha=1)
        ax.scatter(long["x"], long["y"], s=14, color=INK, zorder=4)
        fig.text(left + 0.012, 0.765 if two else 0.81, names.get(player, player), fontsize=12.5, weight="semibold")
        fig.text(left + 0.012, 0.72 if two else 0.773,
                 f"{len(long)} long carries. All carries together: {carries['length'].sum():.0f} yards", color=GREY)
    add_credit(fig)
    return fig


def box_passes(team, matches):
    """Every open-play pass a team aimed into the penalty area from outside it.

    matches is a match list, for example get("matches/9/281.json"). The minutes
    column is how long that player was on the pitch over all of these matches.
    """
    played = matches[(matches["home_team.home_team_name"] == team) | (matches["away_team.away_team_name"] == team)]
    tables, minutes, names = [], [], {}
    for match_id in played["match_id"]:
        events = get(f"events/{match_id}.json")
        minutes.append(minutes_played(events))
        names |= _known_as(match_id)
        passes = events[(events["type.name"] == "Pass") & (events["team.name"] == team)
                        & ~events["pass.type.name"].isin(SET_PIECES) & (events["period"] < 5)
                        & _in_box(events["pass.end_location"]) & ~_in_box(events["location"])]
        tables.append(pd.DataFrame({
            "match_id": match_id, "player": passes["player.name"],
            "x": passes["location"].str[0], "y": passes["location"].str[1],
            "end_x": passes["pass.end_location"].str[0], "end_y": passes["pass.end_location"].str[1],
            "arrived": passes["pass.outcome.name"].isna()}))
    table = pd.concat(tables, ignore_index=True)
    table["known_as"] = table["player"].map(names)
    table["minutes"] = table["player"].map(pd.concat(minutes).groupby("player.name")["minutes"].sum())
    return table


def box_pass_maps(table, players, title, subtitle=""):
    """Completed passes into the box for two or three players. table comes from box_passes()."""
    count = len(players)
    subtitle = subtitle or "Completed passes into the penalty area in open play. Dot: where the pass began"
    fig, whole = new_chart(title, subtitle, width=4.2 * max(count, 2), height=6.1)
    whole.remove()
    first = table.loc[table["player"].isin(players) & table["arrived"], "x"].min()
    start = 60 if first >= 60 else int(first) - 2       # far enough back to show every pass
    for place, name in enumerate(players):
        ours = table[(table["player"] == name) & table["arrived"]]
        if ours.empty:
            raise ValueError(f"No passes by {name!r}. These are the names: " + ", ".join(sorted(table["player"].unique())))
        left = 0.025 + place * 0.975 / count
        ax = fig.add_axes([left, 0.12, 0.9 / count, 0.58])
        draw_half_pitch(ax, start=start)
        for _, one in ours.iterrows():
            _arrow(ax, (one["y"], one["x"]), (one["end_y"], one["end_x"]), linewidth=1.1, alpha=0.55, mutation_scale=8)
        ax.scatter(ours["y"], ours["x"], s=9, color=INK, zorder=4)
        fig.text(left + 0.012, 0.755, ours["known_as"].iloc[0], fontsize=12.5, weight="semibold")
        fig.text(left + 0.012, 0.71, f"{len(ours)} passes, {len(ours) / ours['minutes'].iloc[0] * 90:.1f} per 90", color=GREY)
    add_credit(fig)
    return fig
