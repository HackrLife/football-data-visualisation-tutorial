"""Answers and hints for the chapter 21 test.

Everything is worked out from the live files, because StatsBomb corrects its data
from time to time.
"""
from functools import lru_cache

import numpy as np

from course_check import make_check
from course_data import get


@lru_cache(maxsize=None)
def _leicester():
    from trends import team_matches
    return team_matches(get("matches/2/27.json"), "Leicester City")


@lru_cache(maxsize=None)
def _spell():
    from trends import in_final_third
    final = in_final_third(3869685)
    return int((final["France"] - final["Argentina"]).idxmax() * 5)


def _rolling():
    return _leicester()[["xg", "their_xg"]].rolling(10).mean().dropna()


def _whole(right):
    return lambda answer: (isinstance(answer, (int, float, np.integer)) and not isinstance(answer, bool)
                           and answer == right)


def _near(right, room):
    return lambda answer: not isinstance(answer, bool) and abs(float(answer) - right()) < room


def _by_hand(answer):
    answer = [float(number) for number in answer]
    return len(answer) == 3 and np.allclose(answer, [2, 5 / 3, 1], atol=0.011)


def _lines(ax):
    """Both rolling lines against the match number, an axis from zero, two names and a new title."""
    for column in ["xg", "their_xg"]:
        wanted = _rolling()[column]
        found = False
        for line in ax.lines:
            points = np.column_stack([np.asarray(line.get_xdata(), dtype=float), np.asarray(line.get_ydata(), dtype=float)])
            points = points[~np.isnan(points).any(axis=1)]
            found = found or (len(points) == len(wanted) and np.allclose(points[:, 0], wanted.index)
                              and np.allclose(points[:, 1], wanted, atol=0.005))
        if not found:
            return False
    names = [words.get_text().strip() for words in ax.texts]
    if ax.get_legend():
        names += [words.get_text().strip() for words in ax.get_legend().get_texts() if not words.get_text().startswith("_")]
    title = ax.figure.texts[0].get_text().strip()
    return abs(ax.get_ylim()[0]) < 1e-9 and len([name for name in names if name]) >= 2 and title not in ("", "Write your title here")


check = make_check({
    1: (lambda answer: _whole(int(_leicester()["points"].head(19).sum()))(answer),
        "leicester.sort_values(\"date\") first. Then .head(19) takes the first 19 rows, and .sum() adds up their points.",
        "More than two points a match, halfway through."),
    2: (lambda answer: _whole(int((_leicester()["passes"] > _leicester()["their_passes"]).sum()))(answer),
        "Compare the two columns with >, and count the True ones with .sum().",
        "You don't need the ball to win a league."),
    3: (_near(lambda: _rolling().loc[15, "xg"], 0.006),
        "Sort by date, number the matches from 1, then [\"xg\"].rolling(10).mean(). The answer is the one at match 15.",
        "That was the highest point of their autumn."),
    4: (_by_hand,
        "The first window is matches 1, 2 and 3. Then move one along: 2, 3 and 4.",
        "Five matches, three points on the line."),
    5: (_whole(18),
        "The first match is number 13. How many do you need before the window is full?",
        "Until then the line belongs to both of them."),
    6: (lambda answer: _whole(_spell())(answer),
        "Take Argentina's column away from France's. .idxmax() gives the block, and each block is five minutes.",
        "France were pushing well before the goals came."),
    7: (_whole(3),
        "Check the numbers first. Then look for titles that explain why. Can a table of totals do that?",
        "Two things changed, both are in the table, and it doesn't claim a reason."),
    8: (_lines,
        "Make the two rolling columns from the sorted table, with the matches numbered from 1. Then ax.plot for each one, ax.text for the names, ax.set_ylim(0, 2), and change the title.",
        "Two lines with one story, and the reader can see where it turns."),
})
