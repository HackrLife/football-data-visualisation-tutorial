"""Charts about one player against another. Chapter 17 builds each one a step at a time.

What is in here:
    take_ons()       every take-on, bad touch and lost ball in one match
    take_on_map()    one or two players: where they beat an opponent, and where they lost the ball
    aerial_duels()   every ball contested in the air, over as many matches as you like
    aerial_bars()    won and lost, one bar for each player, in one or two groups
    aerial_map()     where one player's aerial duels were, and how many they won there

    from duels import take_on_map
    take_on_map(3869685, ["Kylian Mbappé Lottin"], "Your title")
"""
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap

from course_data import get, get_raw
from course_style import BLUE, BLUE_SOFT, GREY, INK, ORANGE, add_credit, draw_pitch, new_chart

LOOKS = {"beat the opponent": ("o", BLUE, INK), "take-on failed": ("o", "white", BLUE),
         "tackled": ("^", ORANGE, INK), "bad touch": ("s", "#9AA2AE", INK)}
ACROSS, DOWN = np.linspace(0, 120, 7), np.linspace(0, 80, 4)      # the edges of the 18 zones
BLUES = LinearSegmentedColormap.from_list("blues", ["white", BLUE_SOFT, "#6FAEF0"])


def take_ons(match_id):
    """Every take-on, bad touch and lost ball: player, team, minute, x, y, what happened and whether it ran away."""
    events = get(f"events/{match_id}.json")
    events = events[events["type.name"].isin(["Dribble", "Miscontrol", "Dispossessed"]) & (events["period"] < 5)]
    what = events["type.name"].map({"Dribble": "take-on failed", "Miscontrol": "bad touch", "Dispossessed": "tackled"})
    what = what.where(events["dribble.outcome.name"] != "Complete", "beat the opponent")
    overrun = events["dribble.overrun"] if "dribble.overrun" in events else pd.Series(index=events.index, dtype=object)
    return pd.DataFrame({"player": events["player.name"], "team": events["team.name"], "minute": events["minute"] + 1,
                         "x": events["location"].str[0], "y": events["location"].str[1],
                         "what": what, "ran_away": overrun.eq(True)})


def take_on_map(match_id, players, title, subtitle=""):
    """One or two players in one match."""
    players = [players] if isinstance(players, str) else list(players)
    table = take_ons(match_id)
    names = {player["player_name"]: player["player_nickname"] or player["player_name"]
             for team in get_raw(f"lineups/{match_id}.json") for player in team["lineup"]}
    two = len(players) > 1
    width, height = (12.6, 6.2) if two else (9.4, 7.2)
    fig, whole = new_chart(title, subtitle or "Take-ons and lost balls. The attack goes to the right", width=width, height=height)
    whole.remove()
    for place, name in enumerate(players):
        if name not in set(table["player"]):
            raise ValueError(f"No player called {name!r}. These are the names: " + ", ".join(sorted(table["player"].unique())))
        ours = table[table["player"] == name]
        count = ours["what"].value_counts()
        won, failed = count.get("beat the opponent", 0), count.get("take-on failed", 0)
        left = 0.02 + place * 0.49
        ax = fig.add_axes([left, 0.95 / height, 0.47 if two else 0.96, 1 - 2.72 / height])
        draw_pitch(ax)
        for what, (shape, face, edge) in LOOKS.items():
            some = ours[ours["what"] == what]
            ax.scatter(some["x"], some["y"], s=90, marker=shape, color=face, edgecolor=edge,
                       linewidth=1.8 if face == "white" else 0.9, zorder=4, label=what)
        fig.text(left + 0.012, 1 - 1.32 / height, names.get(name, name), fontsize=12.5, weight="semibold", va="center")
        fig.text(left + 0.012, 1 - 1.58 / height, f"{won} of {won + failed} take-ons worked. Lost the ball another way: "
                 f"{len(ours) - won - failed}", color=GREY, va="center")
    fig.legend(*ax.get_legend_handles_labels(), loc="center", bbox_to_anchor=(0.5, 0.72 / height), ncol=4,
               frameon=False, labelcolor=GREY)
    add_credit(fig)
    return fig


def aerial_duels(match_ids):
    """Every ball contested in the air. Each one gives two rows: the player who won it and the player who didn't."""
    rows = []
    for match_id in match_ids:
        for event in get_raw(f"events/{match_id}.json"):
            lost = event.get("duel", {}).get("type", {}).get("name") == "Aerial Lost"
            won = any(event.get(part, {}).get("aerial_won") for part in ["pass", "clearance", "shot", "miscontrol"])
            if (won or lost) and event["period"] < 5:
                rows.append((match_id, event["player"]["name"], event["team"]["name"], event["position"]["name"],
                             event["location"][0], event["location"][1], won))
    return pd.DataFrame(rows, columns=["match_id", "player", "team", "position", "x", "y", "won"])


def aerial_bars(table, groups, title, subtitle="", names=None):
    """One bar for each player, won and lost. groups is a dictionary: {"Forwards": [names], "Centre-backs": [names]}."""
    names = names or {}
    count = table.groupby("player")["won"].agg(tried="size", won="sum")
    rows = max(len(players) for players in groups.values())
    top = max(count.loc[players, "tried"].max() for players in groups.values())
    height = 2.75 + 0.44 * rows
    fig, whole = new_chart(title, subtitle or "Balls contested in the air", width=12.6, height=height)
    whole.remove()
    for place, (group, players) in enumerate(groups.items()):
        left = 0.155 + place * 0.49
        ax = fig.add_axes([left, 1.0 / height, 0.315, 0.44 * rows / height])
        for row, name in enumerate(players):
            tried, won = count.loc[name]
            ax.barh(row, won, color=BLUE, height=0.62)
            ax.barh(row, tried - won, left=won, color="#D5D9DF", height=0.62)
            ax.text(tried + top * 0.02, row, f"{won / tried:.0%} of {tried}", va="center", fontsize=10.5)
            ax.text(-top * 0.02, row, names.get(name, name), va="center", ha="right", fontsize=10.5)
        ax.set_xlim(0, top * 1.22)
        ax.set_ylim(rows - 0.5, -0.5)
        ax.axis("off")
        fig.text(left, (1.25 + 0.44 * rows) / height, group, fontsize=12.5, weight="semibold", va="center")
    fig.text(0.5, 0.72 / height, "Blue: won.  Grey: lost.  A longer bar is more balls contested", ha="center", va="center", color=GREY)
    add_credit(fig)
    return fig


def aerial_map(table, player, title, subtitle="", least=20):
    """Where one player's aerial duels were. The share won is left out of zones with fewer than `least`."""
    if player not in set(table["player"]):
        raise ValueError(f"No player called {player!r} in this table")
    ours = table[table["player"] == player]
    tried = np.histogram2d(ours["y"], ours["x"], bins=[DOWN, ACROSS])[0]
    won = np.histogram2d(ours["y"][ours["won"]], ours["x"][ours["won"]], bins=[DOWN, ACROSS])[0]
    fig, whole = new_chart(title, subtitle or f"{player}'s aerial duels. The attack goes to the right", width=9.4, height=7.2)
    whole.remove()
    ax = fig.add_axes([0.02, 0.95 / 7.2, 0.96, 1 - 2.2 / 7.2])
    draw_pitch(ax, colour="#9AA2AE")
    ax.pcolormesh(ACROSS, DOWN, tried, cmap=BLUES, vmin=0, edgecolor="white", linewidth=1.5, zorder=0)
    for row in range(3):
        for column in range(6):
            x, y, number = ACROSS[column] + 10, DOWN[row] + 40 / 3, tried[row, column]
            patch = dict(boxstyle="round,pad=0.15", color="white", alpha=0.6, linewidth=0)
            ax.text(x, y - (3 if number >= least else 0), f"{number:.0f}", ha="center", va="center", fontsize=12, weight="semibold",
                    zorder=4, bbox=patch)
            if number >= least:
                ax.text(x, y + 4, f"won {won[row, column] / number:.0%}", ha="center", va="center", fontsize=9.5, zorder=4, bbox=patch)
    fig.text(0.5, 0.72 / 7.2, f"The number is how many. The share won is only shown for {least} or more",
             ha="center", va="center", color=GREY)
    add_credit(fig)
    return fig
