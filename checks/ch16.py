"""Answers and hints for the chapter 16 test.

Everything is worked out from the live files, because StatsBomb corrects its data
from time to time.
"""
from functools import lru_cache

import numpy as np

from course_check import make_check
from course_data import get

ENZO = "Enzo Fernandez"


@lru_cache(maxsize=None)
def _final():
    events = get("events/3869685.json")
    return events[events["period"] < 5]


@lru_cache(maxsize=None)
def _actions():
    from defending import defensive_actions
    return defensive_actions(3869685)


def _pressures(team):
    return _final()[(_final()["type.name"] == "Pressure") & (_final()["team.name"] == team)]


def _france_high():
    return 100 * (_pressures("France")["location"].str[0] >= 60).mean()


def _rate():
    return 100 * len(_pressures("Argentina")) / ((_final()["type.name"] == "Pass") & (_final()["team.name"] == "France")).sum()


def _regains():
    from defending import ball_wins
    wins = ball_wins(3869685)
    high = wins[(wins["team"] == "Argentina") & (wins["x"] >= 60)]
    return [len(high), high["quick"].sum()]

def _whole(right):
    return lambda answer: (isinstance(answer, (int, float, np.integer)) and not isinstance(answer, bool)
                           and answer == right)


def _near(right, room):
    return lambda answer: not isinstance(answer, bool) and abs(float(answer) - right()) < room


def _pair(right):
    return lambda answer: [float(number) for number in answer] == [float(number) for number in right()]



def _map(ax):
    """Every action is a mark in the right place, the two kinds look different, and the title is new."""
    looks = {}
    for dots in ax.collections:
        faces, edges = dots.get_facecolors(), dots.get_edgecolors()
        shape = tuple(np.round(dots.get_paths()[0].vertices[:4].ravel(), 2)) if dots.get_paths() else ()
        for number, (x, y) in enumerate(np.asarray(dots.get_offsets(), dtype=float)):
            face = tuple(np.round(faces[number % len(faces)], 2)) if len(faces) else ()
            edge = tuple(np.round(edges[number % len(edges)], 2)) if len(edges) else ()
            looks.setdefault((round(x, 1), round(y, 1)), set()).add((face, edge, shape))
    good, bad = set(), set()
    for _, one in _actions()[_actions()["player"] == ENZO].iterrows():
        place = (round(one["x"], 1), round(one["y"], 1))
        if place not in looks:
            return False
        (good if one["worked"] else bad).update(looks[place])
    title = ax.figure.texts[0].get_text().strip()
    return bool(good) and bool(bad) and not good & bad and title not in ("", "Write your title here")


check = make_check({
    1: (lambda answer: _whole((_final()["duel.type.name"] == "Tackle").sum())(answer),
        "Look in the column duel.type.name for \"Tackle\". (... == \"Tackle\").sum() counts them.",
        "The rest of the duels are lost headers."),
    2: (lambda answer: str(answer).strip() == _actions()["player"].value_counts().idxmax(),
        "Count the names with value_counts(). The first one is the answer, and idxmax() picks it for you.",
        "A midfielder, and not one of the centre-backs."),
    3: (_near(_france_high, 0.6),
        "Keep the rows where type.name is \"Pressure\" and team.name is \"France\". Then 100 * (x >= 60).mean().",
        "Nearly half of it, in the other team's half."),
    4: (_near(_rate, 0.15),
        "Argentina's pressures on top, France's passes underneath, times 100.",
        "You can only press a team that has the ball."),
    5: (lambda answer: str(answer).strip().lower() == "argentina",
        "x is measured for the player who did it. Which way does that player's team attack?",
        "Every event is measured for the player who did it."),
    6: (_pair(_regains),
        "Keep the rows where team is \"Argentina\" and x is 60 or more. len() counts them, and the sum of quick counts the quick ones.",
        "More than one in three were quick."),
    7: (_whole(3),
        "Check each title against the table. Then ask if every word in it is something the table can show.",
        "Every word of it is in the table."),
    8: (_map,
        "Split enzo into two tables with worked. Then use ax.scatter(x, y) once for each, with different colours, and change the title.",
        "Now a reader can see the work and how it turned out."),
})
