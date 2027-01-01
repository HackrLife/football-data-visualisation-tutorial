"""Answers and hints for the chapter 17 test.

Everything is worked out from the live files, because StatsBomb corrects its data
from time to time.
"""
from functools import lru_cache

import numpy as np

from course_check import make_check
from course_data import get

NAMES = ["Olivier Giroud", "Laurent Koscielny", "Ignacio Monreal Eraso", "Per Mertesacker"]
CALDENTEY = "María Francesca Caldentey Oliver"


@lru_cache(maxsize=None)
def _ground():
    from duels import take_ons
    return take_ons(3906390)


@lru_cache(maxsize=None)
def _arsenal():
    from duels import aerial_duels
    matches = get("matches/2/27.json")
    ours = matches[(matches["home_team.home_team_name"] == "Arsenal") | (matches["away_team.away_team_name"] == "Arsenal")]
    table = aerial_duels(ours["match_id"])
    return table[table["team"] == "Arsenal"]


def _take_ons():
    won = (_ground()["what"] == "beat the opponent").sum()
    return [won + (_ground()["what"] == "take-on failed").sum(), won]


def _rate():
    from heatmaps import touches
    hers = _ground()[_ground()["player"] == CALDENTEY]
    return 100 * (hers["what"] != "beat the opponent").sum() / (touches(3906390)["player"] == CALDENTEY).sum()


def _giroud():
    return 100 * _arsenal()[_arsenal()["player"] == NAMES[0]]["won"].mean()

def _whole(right):
    return lambda answer: (isinstance(answer, (int, float, np.integer)) and not isinstance(answer, bool)
                           and answer == right)


def _near(right, room):
    return lambda answer: not isinstance(answer, bool) and abs(float(answer) - right()) < room


def _pair(right):
    return lambda answer: [float(number) for number in answer] == [float(number) for number in right()]



def _bars(ax):
    """Each player has two parts next to each other, won first and then lost, and the title is new."""
    parts = {}
    for bar in ax.patches:
        parts.setdefault(round(bar.get_y() + bar.get_height() / 2), []).append((round(bar.get_x()), round(bar.get_width()),
                                                                              tuple(np.round(bar.get_facecolor(), 2))))
    table = _arsenal().groupby("player")["won"].agg(tried="size", won="sum").loc[NAMES]
    wanted = sorted([(0, int(won)), (int(won), int(tried - won))] for tried, won in table.itertuples(index=False))
    drawn = sorted(sorted((start, size) for start, size, _ in row) for row in parts.values())
    two_colours = all(len({colour for _, _, colour in row}) == 2 for row in parts.values())
    title = ax.figure.texts[0].get_text().strip()
    return drawn == wanted and two_colours and title not in ("", "Write your title here")


check = make_check({
    1: (_pair(_take_ons),
        "Two of the words in the column what are take-ons: the ones that worked and the ones that failed. Count each, then add them up for the first number.",
        "More than two in three worked."),
    2: (lambda answer: str(answer).strip() == _ground()[_ground()["what"] == "beat the opponent"]["player"].value_counts().idxmax(),
        "Keep the rows where what is \"beat the opponent\", then count the names with value_counts().",
        "Six tries, and six times past somebody."),
    3: (_near(_rate, 0.15),
        "Count her rows in ground that aren't \"beat the opponent\". Divide by her rows in on_ball, then times 100.",
        "Nobody in the final had more touches, so she had more chances to lose it."),
    4: (lambda answer: str(answer).strip() == _arsenal()["player"].value_counts().idxmax(),
        "Count the names in arsenal with value_counts().",
        "The long balls go to the centre-forward."),
    5: (_near(_giroud, 0.6),
        "Keep his rows in arsenal. won is True or False, so .mean() is the share. Times 100 makes it a percentage.",
        "Well above what most centre-forwards manage."),
    6: (_whole(0.5),
        "Every duel gives two rows, one for the winner and one for the loser. What share of the rows is True?",
        "And it's a good test for any table of duels you make yourself."),
    7: (_whole(2),
        "Check each title against the table. Then ask if every word in it is something the table can show.",
        "It says which number it means, the count or the share."),
    8: (_bars,
        "For each player, ax.barh(row, won) and then ax.barh(row, lost, left=won), in two colours. Lost is tried minus won. And change the title.",
        "Length for how often, colour for how well."),
})
