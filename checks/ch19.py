"""Answers and hints for the chapter 19 test.

Everything is worked out from the live files, because StatsBomb corrects its data
from time to time.
"""
from functools import lru_cache

import numpy as np

from course_check import make_check
from course_data import get

UCHEIBE = "Christy Onyenaturuchi Ucheibe"


@lru_cache(maxsize=None)
def _season():
    from rankings import player_season
    return player_season(get("matches/72/107.json"))


@lru_cache(maxsize=None)
def _regulars():
    from rankings import per_90
    rates = per_90(_season())
    return rates[rates["minutes"] >= 270]


def _midfield():
    return _regulars()[_regulars()["position"].str.contains("Defensive Midfield|Center Midfield")]


def _leader(table):
    return lambda answer: str(answer).strip() == table().sort_values("won_ball", ascending=False)["player"].iloc[0]


def _place():
    hers = _midfield().set_index("player").loc[UCHEIBE, "passes"]
    return 100 * (_midfield()["passes"] <= hers).mean()


def _whole(right):
    return lambda answer: (isinstance(answer, (int, float, np.integer)) and not isinstance(answer, bool)
                           and answer == right)


def _near(right, room):
    return lambda answer: not isinstance(answer, bool) and abs(float(answer) - right()) < room


def _bars(ax):
    """Eight bars from zero, the highest at the top, each with its number beside it, and a new title."""
    wanted = _regulars()["dribbles"].sort_values(ascending=False).head(8).to_numpy()
    bars = sorted(ax.patches, key=lambda bar: bar.get_y())
    if not ax.yaxis_inverted():
        bars = bars[::-1]
    if len(bars) != 8 or any(abs(bar.get_x()) > 1e-9 for bar in bars):
        return False
    if not np.allclose([bar.get_width() for bar in bars], wanted, atol=0.001) or abs(ax.get_xlim()[0]) > 1e-9:
        return False
    words = [(text.get_text().strip(), text.get_position()[1]) for text in ax.texts]
    numbered = all(any(text in (f"{number:.1f}", f"{number:.2f}") and abs(height - bar.get_y() - bar.get_height() / 2) < 0.5
                       for text, height in words) for bar, number in zip(bars, wanted))
    title = ax.figure.texts[0].get_text().strip()
    return numbered and title not in ("", "Write your title here")


check = make_check({
    1: (_leader(_season),
        "Sort season by won_ball with ascending=False. The name is in the first row.",
        "One more than the next two, in far fewer minutes."),
    2: (_leader(_regulars),
        "Keep the rows of rates where minutes is at least 270, then sort by won_ball.",
        "A new name at the top, and she has enough minutes to be taken seriously."),
    3: (lambda answer: _whole(len(_midfield()))(answer),
        "regulars[\"position\"].str.contains(\"Defensive Midfield|Center Midfield\") is True for the ones you want. Then len().",
        "A good size for percentiles."),
    4: (_near(_place, 0.6),
        "Find her number first. Then (midfield[\"passes\"] <= her number).mean() is the share she equals or beats. Times 100.",
        "A specialist. She won the ball and left the passing to others."),
    5: (_whole(60),
        "How many of the five have 2 or fewer? Divide by five, then times 100.",
        "Both of the players with 2 get the same place."),
    6: (lambda answer: np.allclose([float(number) for number in answer], [0.8, 1.0], atol=0.001) and len(answer) == 2,
        "Divide how often each one won it by the opponents' passes, then times 100.",
        "The order turns round when you ask how many chances there were."),
    7: (_whole(2),
        "Check whether each title is about the total or about per 90. Then look at how close the numbers are.",
        "When three players are level, say they're level."),
    8: (_bars,
        "For each player, ax.barh(row, number) and ax.text(number + 0.05, row, f\"{number:.2f}\"). Turn the y axis round so the highest is at the top, and change the title.",
        "Sorted, numbered, and starting from zero."),
})
