"""Answers and hints for the chapter 18 test.

Everything is worked out from the live files, because StatsBomb corrects its data
from time to time.
"""
from functools import lru_cache

import numpy as np

from course_check import make_check
from course_data import get

STOP = 60 * 60 + 41


@lru_cache(maxsize=None)
def _touches(team, period, stop=10 ** 6):
    from team_shape import team_touches
    return team_touches(3943043, team, period, 0, stop / 60)


@lru_cache(maxsize=None)
def _spain():
    from team_shape import average_positions
    return average_positions(3943043, _touches("Spain", 1))


def _came_on(answer):
    events = get("events/3943043.json")
    change = events[(events["type.name"] == "Substitution") & (events["team.name"] == "Spain")].iloc[0]
    return str(answer).strip() == change["substitution.replacement.name"]


def _place(answer):
    his = _touches("England", 1)
    his = his[his["player"] == "Jude Bellingham"]
    x, y = (float(number) for number in answer)
    return abs(x - his["x"].mean()) < 0.6 and abs(y - his["y"].mean()) < 0.6


def _moved():
    return _touches("England", 2, STOP)["x"].mean() - _touches("England", 1)["x"].mean()

def _whole(right):
    return lambda answer: (isinstance(answer, (int, float, np.integer)) and not isinstance(answer, bool)
                           and answer == right)


def _near(right, room):
    return lambda answer: not isinstance(answer, bool) and abs(float(answer) - right()) < room


def _pair(right):
    return lambda answer: [float(number) for number in answer] == [float(number) for number in right()]



def _shape(ax):
    """Eleven circles in the right places, the right shirt number on each, and a new title."""
    places = {(round(x, 1), round(y, 1)) for dots in ax.collections for x, y in np.asarray(dots.get_offsets(), dtype=float)}
    numbers = {}
    for words in ax.texts:
        text = words.get_text().strip()
        if text.replace(".0", "").isdigit():
            numbers[int(float(text))] = words.get_position()
    for _, one in _spain().iterrows():
        x, y = numbers.get(one["number"], (-99, -99))
        if (round(one["x"], 1), round(one["y"], 1)) not in places or np.hypot(x - one["x"], y - one["y"]) > 4:
            return False
    title = ax.figure.texts[0].get_text().strip()
    return len(numbers) == len(_spain()) and title not in ("", "Write your title here")


check = make_check({
    1: (_came_on,
        "Keep the rows where type.name is \"Substitution\" and team.name is \"Spain\". The one who comes on is in substitution.replacement.name.",
        "Spain had a new midfielder from the first minute of the second half."),
    2: (lambda answer: _whole(len(_touches("England", 2, STOP)))(answer),
        "Three conditions: the team, period 2, and a clock below 60 * 60 + 41. Then len().",
        "The same eleven all the way through, so the window is clean."),
    3: (_place,
        "Keep his rows in period 1. Then take the .mean() of x and the .mean() of y.",
        "Just past halfway, on England's left."),
    4: (lambda answer: str(answer).strip() == _spain()["near"].idxmin(),
        "Make a table of Spain's touches in period 1 and give it to average_positions. Then [\"near\"].idxmin().",
        "He was hardly ever where the map puts him."),
    5: (lambda answer: [float(number) for number in answer] == [60, 0],
        "Add up the four numbers and divide by four. Then see how far each one is from that.",
        "An average can land where nothing happened."),
    6: (_near(_moved, 0.15),
        "Take the mean x of the window, and take away the mean x of the first half.",
        "Forward, but by less than the women's team in the lesson."),
    7: (_whole(3),
        "Look for words like \"stood\" and \"all the time\". Can an average show that?",
        "It talks about the average touch, which is what the table has."),
    8: (_shape,
        "Go through the rows with average.iterrows(). For each one, ax.scatter at its x and y, and ax.text with its number in the same place. And change the title.",
        "Eleven circles, and you know which ones to lean on."),
})
