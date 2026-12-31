"""Answers and hints for the chapter 14 test.

Everything is worked out from the live files, because StatsBomb corrects its data
from time to time.
"""
from functools import lru_cache

import numpy as np

from course_check import make_check
from course_data import get, get_raw


@lru_cache(maxsize=None)
def _passes():
    from special_passes import team_passes
    return team_passes("Barcelona", get("matches/11/27.json"))


def _receipts(player):
    """Where each ball meant for a player was, and whether they got it."""
    return [(tuple(event["location"][:2]), "ball_receipt" not in event) for event in get_raw("events/3906390.json")
            if event["type"]["name"] == "Ball Receipt*" and event["player"]["name"] == player]


def _crosses(answer):
    crossed = _passes()[_passes()["cross"]]
    return [int(number) for number in answer] == [len(crossed), int(crossed["arrived"].sum())]


def _best(answer):
    table = _passes()[_passes()["cross"]].groupby("known_as")["arrived"].agg(["size", "mean"])
    return str(answer).strip() == table[table["size"] >= 50]["mean"].idxmax()


def _share(answer):
    through = _passes()[_passes()["through"]]
    return abs(float(answer) - (through["known_as"] == "Lionel Messi").mean()) < 0.006


def _switcher(answer):
    return str(answer).strip() == _passes()[_passes()["switch"]]["known_as"].value_counts().idxmax()


def _found(answer):
    got = [reached for _, reached in _receipts("Salma Paralluelo Ayingono")]
    return abs(float(answer) - sum(got) / len(got)) < 0.006


def _map(ax):
    """Every receipt is a dot in the right place, the two kinds look different, and the title is new."""
    looks = {}
    for dots in ax.collections:
        places = np.asarray(dots.get_offsets(), dtype=float)
        faces, edges = dots.get_facecolors(), dots.get_edgecolors()
        shape = tuple(np.round(dots.get_paths()[0].vertices[:4].ravel(), 2)) if dots.get_paths() else ()
        for number, (x, y) in enumerate(places):
            face = tuple(np.round(faces[number % len(faces)], 2)) if len(faces) else ()
            edge = tuple(np.round(edges[number % len(edges)], 2)) if len(edges) else ()
            looks.setdefault((round(x, 1), round(y, 1)), set()).add((face, edge, shape))
    got, lost = set(), set()
    for (x, y), reached in _receipts("Lauren Hemp"):
        place = (round(x, 1), round(y, 1))
        if place not in looks:
            return False
        (got if reached else lost).update(looks[place])
    title = ax.figure.texts[0].get_text().strip()
    return bool(got) and bool(lost) and not got & lost and title not in ("", "Write your title here")


check = make_check({
    1: (_crosses,
        "passes[passes[\"cross\"]] keeps the crosses. Count the rows, then add up the arrived column.",
        "About three in ten, like almost everybody."),
    2: (_best,
        "Group the crosses by known_as and take [\"arrived\"].agg([\"size\", \"mean\"]). Keep size >= 50, then idxmax() on mean.",
        "Close, though. One more bad cross and the answer changes."),
    3: (_share,
        "Keep the through balls. Then (known_as == \"Lionel Messi\") gives True and False, and .mean() turns that into a share.",
        "One player, one through ball in three."),
    4: (_switcher,
        "Keep passes[passes[\"switch\"]] and count the names with value_counts().",
        "Not a midfielder, but a centre-back with time to look up."),
    5: (lambda answer: [float(number) for number in answer] == [10, 50],
        "The cross started on the right, past y = 40. So take both numbers away from 80.",
        "Both ends flip together, or the cross lands in the wrong place."),
    6: (_found,
        "Keep her rows, then take the .mean() of got_it.",
        "Half of the job of finding a forward belongs to whoever hits the pass."),
    7: (lambda answer: isinstance(answer, (int, float, np.integer)) and not isinstance(answer, bool) and answer == 1,
        "Check each title against the table. Then ask if every word in it is something the table can show.",
        "Every word of it is in the table."),
    8: (_map,
        "Split hemp into two tables with got_it. Then use ax.scatter(x, y) once for each, with different colours, and change the title.",
        "Now you can show both ends of a pass."),
})
