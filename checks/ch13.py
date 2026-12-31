"""Answers and hints for the chapter 13 test.

Everything is worked out from the live files, because StatsBomb corrects its data
from time to time.
"""
from collections import Counter

import numpy as np

from course_check import make_check
from course_data import get_raw

BONMATI = "Aitana Bonmati Conca"
SET_PIECES = ["Corner", "Free Kick", "Throw-in", "Goal Kick", "Kick Off"]


def _events(kind, player=None):
    return [event for event in get_raw("events/3906390.json")
            if event["type"]["name"] == kind and (player is None or event["player"]["name"] == player)]


def _arrived(event):
    return "outcome" not in event["pass"]


def _length(event, kind):
    (x, y), (end_x, end_y) = event["location"][:2], event[kind]["end_location"][:2]
    return ((end_x - x) ** 2 + (end_y - y) ** 2) ** 0.5


def _in_box(place):
    return place[0] >= 102 and 18 <= place[1] <= 62


def _into_box():
    return [event for event in _events("Pass") if event["team"]["name"] == "Spain Women's" and _arrived(event)
            and _in_box(event["pass"]["end_location"]) and not _in_box(event["location"])
            and event["pass"].get("type", {}).get("name") not in SET_PIECES]


def _whole(answer, want):
    return not isinstance(answer, (str, bool)) and float(answer) == want


def _tried_arrived(answer):
    hers = _events("Pass", BONMATI)
    return [int(number) for number in answer] == [len(hers), sum(map(_arrived, hers))]


def _forward(answer):
    return _whole(answer, sum(_arrived(event) and event["pass"]["end_location"][0] > event["location"][0]
                              for event in _events("Pass", BONMATI)))


def _longest(answer):
    return abs(float(answer) - max(_length(event, "pass") for event in _events("Pass", BONMATI))) < 0.06


def _who(answer):
    counted = Counter(event["player"]["name"] for event in _into_box())
    return " ".join(str(answer).split()) == counted.most_common(1)[0][0]


def _furthest(answer):
    distance = Counter()
    for event in _events("Carry"):
        distance[event["player"]["name"]] += _length(event, "carry")
    return " ".join(str(answer).split()) == distance.most_common(1)[0][0]


def _map(ax):
    """Every pass is an arrow from start to end, failed passes look different, and the title is new."""
    arrows = {}
    for note in ax.texts:
        patch = getattr(note, "arrow_patch", None)
        if patch is not None:
            ends = tuple(round(float(value), 1) for value in (*note.xyann, *note.xy))
            look = (tuple(round(value, 2) for value in patch.get_edgecolor()[:3]), str(patch.get_linestyle()))
            arrows.setdefault(ends, set()).add(look)
    good, bad = set(), set()
    for event in _events("Pass", BONMATI):
        ends = tuple(round(float(value), 1) for value in (*event["location"][:2], *event["pass"]["end_location"][:2]))
        if ends not in arrows:
            return False
        (good if _arrived(event) else bad).update(arrows[ends])
    title = ax.figure.texts[0].get_text().strip()
    return not good & bad and title not in ("", "Write your title here")


check = make_check({
    1: (_tried_arrived,
        "Keep her rows with passes[passes[\"player\"] == BONMATI]. An empty outcome means the pass arrived.",
        "Two numbers, and the second one is always smaller or the same."),
    2: (_forward,
        "First keep the passes that arrived. Then count the rows where end_x is bigger than x.",
        "The direction was in the table all along. The arrows only make you see it."),
    3: (_longest,
        "((end_x - x) ** 2 + (end_y - y) ** 2) ** 0.5 gives the length of every pass. Then take .max().",
        "From one side of the pitch right to the other."),
    4: (lambda answer: _whole(answer, len(_into_box())),
        "Five conditions: Spain, ends in the box, doesn't start in the box, not a set piece, outcome is empty.",
        "Now you know exactly what the number means, because you wrote the rule."),
    5: (_who,
        "Take the rows you counted in exercise 4 and use [\"player\"].value_counts(). The top name is the answer.",
        "One player, more than half of the team's total."),
    6: (_furthest,
        "Make a length column the way you did in exercise 3. Then groupby(\"player\")[\"length\"].sum() and .idxmax().",
        "Now ask where those yards were, and who was trying to stop her."),
    7: (lambda answer: isinstance(answer, (int, float, np.integer)) and not isinstance(answer, bool) and answer == 3,
        "Tried and arrived are different columns. Check each title against the right one, and look out for ties.",
        "Tries and successes get mixed up all the time. You didn't."),
    8: (_map,
        "Loop over hers.iterrows(). Use ax.annotate(\"\", xy=(end_x, end_y), xytext=(x, y), arrowprops=dict(...)). "
        "Give failed passes another colour or dashes, and change the title.",
        "The same few lines draw any player in any match."),
})
