"""Answers and hints for the chapter 20 test.

Everything is worked out from the live files, because StatsBomb corrects its data
from time to time.
"""
from functools import lru_cache

import numpy as np

from course_check import make_check
from course_data import get


@lru_cache(maxsize=None)
def _teams():
    from crowd import team_season
    return team_season(get("matches/43/106.json"))


@lru_cache(maxsize=None)
def _attackers():
    from rankings import per_90, player_season
    players = per_90(player_season(get("matches/43/106.json")))
    place = players["position"]
    return players[(players["minutes"] >= 270) & ~place.str.contains("Back")
                   & place.str.contains("Forward|Wing|Attacking|Left Midfield|Right Midfield")]


def _corner():
    teams = _teams()
    return int(((teams["share"] < teams["share"].mean()) & (teams["xg_difference"] > teams["xg_difference"].mean())).sum())


def _whole(right):
    return lambda answer: (isinstance(answer, (int, float, np.integer)) and not isinstance(answer, bool)
                           and answer == right)


def _near(right, room):
    return lambda answer: not isinstance(answer, bool) and abs(float(answer) - right()) < room


def _scatter(ax):
    """Every team in the right place, a line at each average, three names by their own dots, and a new title."""
    teams = _teams()
    dots = np.vstack([np.asarray(group.get_offsets(), dtype=float) for group in ax.collections] or [np.empty((0, 2))])
    for x, y in teams[["share", "xg_difference"]].to_numpy():
        if not (np.hypot(dots[:, 0] - x, dots[:, 1] - y) < 0.01).any():
            return False
    down = across = False
    for line in ax.lines:
        xs, ys = np.asarray(line.get_xdata(), dtype=float), np.asarray(line.get_ydata(), dtype=float)
        down = down or (np.allclose(xs, teams["share"].mean(), atol=0.05) and np.ptp(ys) > 0)
        across = across or (np.allclose(ys, teams["xg_difference"].mean(), atol=0.005) and np.ptp(xs) > 0)
    named = 0
    for words in ax.texts:
        name = words.get_text().strip()
        if name in teams.index:
            x, y = getattr(words, "xy", words.get_position())
            if abs(x - teams.loc[name, "share"]) > 4 or abs(y - teams.loc[name, "xg_difference"]) > 0.25:
                return False
            named += 1
    title = ax.figure.texts[0].get_text().strip()
    return down and across and named >= 3 and title not in ("", "Write your title here")


check = make_check({
    1: (_near(lambda: _teams().loc["Morocco", "share"], 0.1),
        "teams.loc[\"Morocco\"] is their row. Divide passes by passes plus their_passes, then times 100.",
        "About a third of the ball, and a semi-final."),
    2: (lambda answer: str(answer).strip() == (_teams()["xg"] - _teams()["their_xg"]).idxmax(),
        "Take their_xg away from xg. Then .idxmax() gives the name of the highest.",
        "And they were out in the quarter-finals. Good chances don't win a shoot-out."),
    3: (lambda answer: _whole(_corner())(answer),
        "Make two conditions, one for each average, and join them with &. Then .sum() counts the True ones.",
        "The corner for teams that do a lot with a little."),
    4: (_near(lambda: -0.3, 0.001),
        "What do the xG differences of a whole league add up to?",
        "It's a quick way to see if any matches are missing."),
    5: (_near(lambda: _attackers()["dribbles"].median(), 0.006),
        "attackers[\"dribbles\"].median()",
        "That's the dashed line in a beeswarm."),
    6: (_near(lambda: 0.8, 0.005),
        "Across squared plus up squared has to be 1. Across is 0.6.",
        "That's all the code in the lesson does, over and over."),
    7: (_whole(2),
        "Look at the minutes. And check which sentences are about a total, when the column is per 90.",
        "It says what the chart shows, and how much to trust it."),
    8: (_scatter,
        "ax.scatter for the dots, ax.axvline and ax.axhline at the two averages, and ax.text at a team's own numbers for each name. And change the title.",
        "Everybody is on it, and the reader knows where to look."),
})
