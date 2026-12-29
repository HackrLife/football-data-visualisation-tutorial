"""Answers and hints for the chapter 8 test.

The answers about Arsenal are worked out from the live files, because StatsBomb
corrects its data from time to time.
"""
from functools import lru_cache

import numpy as np
import pandas as pd

from course_check import make_check
from course_data import get_raw


@lru_cache(maxsize=None)
def _season():
    """One row for each Arsenal shot, and one row for each match in date order."""
    shots, matches = [], []
    for match in sorted(get_raw("matches/2/44.json"), key=lambda match: match["match_date"]):
        ours = theirs = goals = 0
        for event in get_raw(f"events/{match['match_id']}.json"):
            if event["type"]["name"] != "Shot":
                continue
            xg = event["shot"]["statsbomb_xg"]
            if event["team"]["name"] == "Arsenal":
                goal = event["shot"]["outcome"]["name"] == "Goal"
                shots.append((event["player"]["name"], goal))
                ours, goals = ours + xg, goals + goal
            else:
                theirs += xg
        matches.append((goals, ours, theirs))
    return (pd.DataFrame(shots, columns=["player", "goal"]),
            pd.DataFrame(matches, columns=["goals", "xg", "xg_against"]))


def _letters(answer):
    return sorted(str(letter).strip().lower() for letter in answer) == ["a", "d"]


def _charts(answer):
    names = [str(name).strip().lower().replace(" chart", "").replace(" plot", "") for name in answer]
    return names == ["bar", "scatter", "line", "histogram"]


def _players(answer):
    if "player" in answer.columns:
        answer = answer.set_index("player")
    want = _season()[0].groupby("player")["goal"].agg(["size", "sum"])
    goals = answer["goals"].tolist()
    return (len(answer) == len(want) and answer["shots"].to_dict() == want["size"].to_dict()
            and answer["goals"].to_dict() == want["sum"].to_dict() and goals == sorted(goals, reverse=True))


def _henry(answer):
    goals = _season()[0].query("goal")["player"]
    return abs(float(answer) - (goals == "Thierry Henry").mean() * 100) < 0.06


def _running(answer):
    return list(answer) == list(_season()[1]["goals"].cumsum())


def _better():
    season = _season()[1]
    return (season["xg"] > season["xg_against"]).sum()


def _chart(ax):
    dots = np.vstack([np.asarray(group.get_offsets()) for group in ax.collections])
    want = _season()[1][["xg", "xg_against"]].to_numpy()
    title = ax.figure.texts[0].get_text().strip()
    return (dots.shape == want.shape and title not in ("", "Write your title here")
            and np.allclose(sorted(dots.tolist()), sorted(want.tolist()), atol=0.006))


check = make_check({
    1: (_charts,
        "One question asks who has the most, one asks if two things go together, one follows something "
        "from match to match, and one asks how a pile of numbers is spread out. Put the names in quote marks.",
        "The question picked the chart each time."),
    2: (_letters,
        "Which ones are drawn with bars? Bars are read by their length.",
        "Bars from zero, dots and lines wherever they need to be."),
    3: (4,
        "You only see the part of each bar above 60. How tall is each of those parts? Divide the first by the second.",
        "Check where the axis starts before you believe a bar chart."),
    4: (_players,
        "shots.groupby(\"player\").agg(shots=(\"xg\", \"size\"), goals=(\"goal\", \"sum\")) gives you the table. "
        "Then use .sort_values(\"goals\", ascending=False).",
        "One row for each player, ready for a ranking or a scatter."),
    5: (_henry,
        "players.loc[\"Thierry Henry\", \"goals\"] is his total. Divide it by players[\"goals\"].sum() and "
        "multiply by 100.",
        "More than two in every five."),
    6: (_running,
        "season[\"goals\"] followed by .cumsum() keeps a running total.",
        "That column is ready to become a line."),
    7: (lambda answer: int(answer) == answer and answer == _better(),
        "season[\"xg\"] > season[\"xg_against\"] gives True or False for each match. Put brackets around it "
        "and add .sum() to count the Trues.",
        "That number would make a good title for the next chart."),
    8: (_chart,
        "ax.scatter(season[\"xg\"], season[\"xg_against\"]) draws all 38 dots, with Arsenal's xG across. "
        "Then change the title so that it says what you can see.",
        "Two numbers for each match, one dot for each match."),
})
