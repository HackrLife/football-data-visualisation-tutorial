"""Heatmaps and zone maps. Chapter 15 builds each one a step at a time.

What is in here:
    touches()          every open-play touch in one match, with the place it happened
    heatmap()          where one or two players had their touches
    open_play_passes() where every open-play pass began, over as many matches as you like
    zone_shares()      the share of the passes that began in each zone, out of 100
    zone_map()         one or two teams on the same grid of equal zones
    difference_map()   where one or two teams pass from more or less than the average team

    from heatmaps import heatmap
    heatmap(3869685, ["Lionel Andrés Messi Cuccittini", "Kylian Mbappé Lottin"], "Your title")

StatsBomb has no event called a touch. Here it means a pass, a shot, a take-on,
or losing the ball under your feet. Set pieces are left out, because the ball
was put there and nobody chose the place.
"""
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap

from course_data import get, get_raw
from course_style import GREY, INK, add_credit, draw_pitch, new_chart

SET_PIECES = ["Corner", "Free Kick", "Throw-in", "Goal Kick", "Kick Off"]
TOUCHES = ["Pass", "Shot", "Dribble", "Miscontrol", "Dispossessed"]
ACROSS, DOWN = np.linspace(0, 120, 7), np.linspace(0, 80, 6)      # the edges of the 30 zones

BLUES = LinearSegmentedColormap.from_list("blues", ["white", "#BBD7F7", "#6FAEF0"])
MORE_OR_LESS = LinearSegmentedColormap.from_list("more or less", ["#F79A6B", "white", "#6FAEF0"])


def _pages(title, subtitle, count, key):
    """The page for one or two pitches. Gives back the page and a function that adds a pitch."""
    width, height = (12.6, 6.2) if count > 1 else (9.4, 7.2)
    fig, whole = new_chart(title, subtitle, width=width, height=height)
    whole.remove()
    fig.text(0.5, 0.72 / height, key, ha="center", va="center", color=GREY)

    def add(place, heading, note):
        left = 0.02 + place * 0.49
        ax = fig.add_axes([left, 0.95 / height, 0.47 if count > 1 else 0.96, 1 - 2.72 / height])
        fig.text(left + 0.012, 1 - 1.32 / height, heading, fontsize=12.5, weight="semibold", va="center")
        fig.text(left + 0.012, 1 - 1.58 / height, note, color=GREY, va="center")
        draw_pitch(ax, colour="#9AA2AE")
        return ax

    return fig, add


def touches(match_id):
    """Every open-play touch in one match: player, x and y."""
    events = get(f"events/{match_id}.json")
    events = events[events["type.name"].isin(TOUCHES) & (events["period"] < 5)
                    & ~events["pass.type.name"].isin(SET_PIECES)
                    & (events["shot.type.name"].isna() | events["shot.type.name"].eq("Open Play"))]
    return pd.DataFrame({"player": events["player.name"], "team": events["team.name"],
                         "x": events["location"].str[0], "y": events["location"].str[1]})


def spread(table, width=8):
    """Turn dots into a smooth surface. Every touch becomes a small hill, and the hills are added up."""
    grid_x, grid_y = np.meshgrid(np.linspace(0, 120, 121), np.linspace(0, 80, 81))
    heat = np.zeros_like(grid_x)
    for x, y in zip(table["x"], table["y"]):
        heat += np.exp(-((grid_x - x) ** 2 + (grid_y - y) ** 2) / (2 * width ** 2))
    return grid_x, grid_y, heat / len(table)


def heatmap(match_id, players, title, subtitle="", width=8):
    """A smooth heatmap for one or two players, on the same colour scale."""
    players = [players] if isinstance(players, str) else list(players)
    table = touches(match_id)
    names = {player["player_name"]: player["player_nickname"] or player["player_name"]
             for team in get_raw(f"lineups/{match_id}.json") for player in team["lineup"]}
    surfaces = []
    for name in players:
        if name not in set(table["player"]):
            raise ValueError(f"No player called {name!r}. These are the names: " + ", ".join(sorted(table["player"].unique())))
        surfaces.append(spread(table[table["player"] == name], width))
    top = max(heat.max() for _, _, heat in surfaces)
    fig, add = _pages(title, subtitle or "Touches in open play. The attack goes to the right", len(players),
                      "Darker: a bigger share of the player's touches.  Each dot is one touch")
    for place, (name, (grid_x, grid_y, heat)) in enumerate(zip(players, surfaces)):
        ours = table[table["player"] == name]
        ax = add(place, names.get(name, name), f"{len(ours)} touches, {(ours['x'] >= 60).sum()} in the opponents' half")
        ax.contourf(grid_x, grid_y, heat, levels=np.linspace(top * 0.08, top, 9), cmap=BLUES, zorder=0)
        ax.scatter(ours["x"], ours["y"], s=9, color=INK, alpha=0.55, linewidth=0, zorder=3)
    add_credit(fig)
    return fig


def open_play_passes(match_ids):
    """Where every open-play pass by both teams began: match_id, team, x and y."""
    rows = []
    for match_id in match_ids:
        for event in get_raw(f"events/{match_id}.json"):
            if event["type"]["name"] == "Pass" and event["pass"].get("type", {}).get("name") not in SET_PIECES:
                rows.append((match_id, event["team"]["name"], *event["location"][:2]))
    return pd.DataFrame(rows, columns=["match_id", "team", "x", "y"])


def zone_shares(table):
    """The share of the rows in each of the 30 zones. The shares add up to 100."""
    count, _, _ = np.histogram2d(table["y"], table["x"], bins=[DOWN, ACROSS])
    return 100 * count / count.sum()


def _fill(ax, numbers, colours, words):
    """Colour the 30 zones and write a number in each."""
    ax.pcolormesh(ACROSS, DOWN, numbers, cmap=colours[0], vmin=colours[1], vmax=colours[2],
                  edgecolor="white", linewidth=1.5, zorder=0)
    for row in range(5):
        for column in range(6):
            ax.text(ACROSS[column] + 10, DOWN[row] + 8, words(numbers[row, column]), ha="center", va="center",
                    fontsize=10, zorder=4, bbox=dict(boxstyle="round,pad=0.15", color="white", alpha=0.6, linewidth=0))


def zone_map(tables, title, subtitle=""):
    """One or two teams. tables is a dictionary such as {"Leverkusen": passes, "Their opponents": others}."""
    shares = {name: zone_shares(table) for name, table in tables.items()}
    top = max(share.max() for share in shares.values())
    fig, add = _pages(title, subtitle or "Where open-play passes began. The attack goes to the right", len(tables),
                      "The number is the share of the passes that began in that zone, in %")
    for place, (name, share) in enumerate(shares.items()):
        ax = add(place, name, f"{len(tables[name]):,} passes, {share[:, 3:].sum():.0f}% in the opponents' half")
        _fill(ax, share, (BLUES, 0, top), lambda number: f"{number:.1f}")
    add_credit(fig)
    return fig


def difference_map(passes, teams, title, subtitle=""):
    """One or two teams against the average of every team in the table."""
    teams = [teams] if isinstance(teams, str) else list(teams)
    shares = {team: zone_shares(table) for team, table in passes.groupby("team")}
    average = sum(shares.values()) / len(shares)
    gaps = [shares[team] - average for team in teams]
    limit = max(abs(gap).max() for gap in gaps)
    fig, add = _pages(title, subtitle or f"Where open-play passes began, against the average of {len(shares)} teams",
                      len(teams), "Percentage points.  Blue: more than the average team.  Orange: less")
    for place, (team, gap) in enumerate(zip(teams, gaps)):
        ax = add(place, team, f"{(passes['team'] == team).sum():,} passes")
        _fill(ax, gap, (MORE_OR_LESS, -limit, limit), signed)
    add_credit(fig)
    return fig


def signed(number):
    """+0.5 or -0.5, and plain 0.0 when the number rounds to nothing."""
    return "0.0" if abs(number) < 0.05 else f"{number:+.1f}"
