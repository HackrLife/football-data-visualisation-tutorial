"""Answers and hints for the chapter 10 test.

The answers about the goals are worked out from the live files, because StatsBomb
corrects its data from time to time.
"""
from functools import lru_cache

import numpy as np

from course_check import make_check
from course_data import get_raw


@lru_cache(maxsize=None)
def _goals():
    """x, y and inside (True or False) for every goal at the 2022 Women's Euro."""
    goals = []
    for match in get_raw("matches/53/106.json"):
        for event in get_raw(f"events/{match['match_id']}.json"):
            if (event["type"]["name"] == "Shot" and event["period"] < 5
                    and event["shot"]["outcome"]["name"] == "Goal"):
                x, y = event["location"][:2]
                goals.append((x, y, x >= 102 and 18 <= y <= 62))
    return goals


def _box(answer):
    return (answer.get_x(), answer.get_y(), answer.get_width(), answer.get_height()) == (0, 18, 18, 44)


def _repair(answer):
    plain = str(answer).replace(" ", "").replace("'", '"').rstrip(";")
    return plain in ('ax.set_aspect("equal")', 'ax.set_aspect(1)', 'ax.axis("equal")',
                     'ax.set_aspect("equal",adjustable="box")')


def _names(answer):
    return sorted(str(name).strip().lower() for name in answer) == ["charcoal", "slate"]


def _inside(answer):
    return [bool(value) for value in answer] == [inside for _, _, inside in _goals()]


def _outside(answer):
    return abs(float(answer) - 100 * np.mean([not inside for _, _, inside in _goals()])) < 0.06


def _chart(ax):
    """Every goal drawn once, inside and outside in different colours, with title, legend and credit."""
    want = {(round(y, 3), round(x, 3)): inside for x, y, inside in _goals()}
    colours, dots = {True: set(), False: set()}, 0
    for group in ax.collections:
        places, paint = np.asarray(group.get_offsets()), group.get_facecolor()
        if [tuple(place) for place in places] == [(40, 108)]:      # the penalty spot belongs to the pitch
            continue
        for number, place in enumerate(places):
            inside = want[tuple(round(float(value), 3) for value in place)]
            colours[inside].add(tuple(paint[number % len(paint)]))
            dots += 1
    words = [text.get_text().strip() for text in ax.figure.texts]
    return (dots == len(_goals()) and not colours[True] & colours[False]
            and words[0] not in ("", "Write your title here")
            and ax.get_legend() is not None and any("StatsBomb" in text for text in words))


check = make_check({
    1: (_box,
        "Rectangle((x, y), width, height). The corner is the smallest x and the smallest y. "
        "The height is how far it is from 18 to 62. Add fill=False after the height if you like.",
        "A corner, a width and a height. The other penalty area starts at (102, 18)."),
    2: ("left",
        "In StatsBomb's data y = 0 is the top edge of the pitch. Imagine standing there and attacking to the right.",
        "Small y is the attacking team's left."),
    3: (_repair,
        "It makes one step across the same size as one step up. You used it in draw_pitch.",
        "Round circles, true distances."),
    4: ("c",
        "Look for the one that is a finding, and that this chart on its own can prove.",
        "A reader gets the point before looking at the first dot."),
    5: (_names,
        "Try contrast(\"#64748B\"), or go through them all: "
        "[name for name, colour in greys.items() if contrast(colour) >= 4.5]",
        "Two for words, two for background lines."),
    6: (_inside,
        "(goals[\"x\"] >= 102) & goals[\"y\"].between(18, 62). Keep the brackets around the first part.",
        "One True or False for each goal, ready to colour by."),
    7: (_outside,
        "~goals[\"inside\"] is True for the goals from outside. Use .mean() on that, then multiply by 100. "
        "Remember the brackets: (~goals[\"inside\"]).mean() * 100",
        "The title survives."),
    8: (_chart,
        "Use ax.scatter twice, once with goals[goals[\"inside\"]] and once with goals[~goals[\"inside\"]]. "
        "Put y first, then x. Give each a color and a label, then ax.legend() and add_credit(fig). "
        "Change the title too.",
        "That is a finished chart. Save it and show somebody."),
})
