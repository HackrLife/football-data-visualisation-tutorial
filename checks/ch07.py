"""Answers and hints for the chapter 7 test.

The answers about Women's Euro 2025 are worked out from the live files, because
StatsBomb corrects its data from time to time.
"""
from collections import Counter
from functools import lru_cache

import pandas as pd

from course_check import make_check
from course_data import get, get_raw

TOURNAMENT = "53/315"
FINAL = 4020846
ENGLAND, SPAIN = "England Women's", "Spain Women's"


@lru_cache(maxsize=None)
def _count(match_id, kind):
    return Counter(event["team"]["name"] for event in get_raw(f"events/{match_id}.json")
                   if event["type"]["name"] == kind and event["period"] < 5)


@lru_cache(maxsize=None)
def _results():
    """(won, drew, lost) for the team that tried more passes."""
    total = Counter()
    for match in get_raw(f"matches/{TOURNAMENT}.json"):
        passes = _count(match["match_id"], "Pass")
        home, away = match["home_team"]["home_team_name"], match["away_team"]["away_team_name"]
        ahead = (passes[home] - passes[away]) * (match["home_score"] - match["away_score"])
        total["won" if ahead > 0 else "lost" if ahead < 0 else "drew"] += 1
    return total["won"], total["drew"], total["lost"]


def _letters(answer):
    return sorted(str(letter).strip().lower() for letter in answer) == ["a", "c", "e"]


def _files(answer):
    names = [str(name).strip().lower().replace("-", "").removesuffix("s") for name in answer]
    return names in (["matche", "lineup", "event"], ["match", "lineup", "event"])


def _share(answer):
    passes = _count(FINAL, "Pass")
    return abs(float(answer) - passes[ENGLAND] / (passes[ENGLAND] + passes[SPAIN]) * 100) < 0.06


def _passed_more(function):
    small = pd.DataFrame({"type.name": ["Pass", "Pass", "Shot", "Shot", "Shot", "Pass"],
                          "team.name": ["Rovers", "Rovers", "United", "United", "United", "United"]})
    if function(small) != "Rovers":
        return False
    for match in get_raw(f"matches/{TOURNAMENT}.json")[:3]:
        number = match["match_id"]
        if function(get(f"events/{number}.json")) != _count(number, "Pass").most_common(1)[0][0]:
            return False
    return True


def _chart(ax):
    bars = sorted((bar for bar in ax.patches if bar.get_height() > 0), key=lambda bar: bar.get_x())
    title = ax.figure.texts[0].get_text().strip()
    return ([round(bar.get_height()) for bar in bars] == list(_results())
            and title not in ("", "Write your title here"))


check = make_check({
    1: (_letters,
        "Ask of each one: would somebody writing down every touch of the ball have noted this? "
        "Two of the five would need something else.",
        "Knowing what the data can't tell you saves a lot of wasted evenings."),
    2: (_files,
        "One file is about the fixture, one is about who was in the squad, and one is about what "
        "happened on the ball. Write the names in quote marks, separated by commas.",
        "Three files, three kinds of question."),
    3: ("Hugo",
        "There are two parts. Keep the players with 300 minutes or more, then divide tackles by minutes "
        "and multiply by 90. The biggest rate among those who are left is your answer.",
        "You used every word of the question."),
    4: (_share,
        "Keep the rows where final[\"type.name\"] is \"Pass\", group them by \"team.name\" and use .size(). "
        "Then England's count, divided by both counts added together, times 100.",
        "Just over a third of the passes, and they went home with the trophy."),
    5: (lambda answer: int(answer) == answer and answer == _count(FINAL, "Shot")[SPAIN],
        "Two conditions joined with &: the type is \"Shot\" and the team is \"Spain Women's\". The .sum() of "
        "that counts the Trues.",
        "Same match, a different way of asking who was on top."),
    6: (_passed_more,
        "Keep the passes, group them by \"team.name\", use .size() to count, and .idxmax() gives you the name "
        "with the biggest count. Use the word events inside the function, so that it works for any match.",
        "One function, ready for any match you like."),
    7: (lambda answer: int(answer) == answer and answer == _results()[0],
        "table[\"result\"] == \"Won\" gives True or False for each match. Add .sum() to count them. If the "
        "total still looks wrong, go back and check exercise 6.",
        "Now compare that with the 2022 World Cup in the lesson."),
    8: (_chart,
        "heights is a list of three numbers: the matches won, drawn and lost. Draw them with "
        "ax.bar([\"Won\", \"Drew\", \"Lost\"], heights), then change the title.",
        "A short answer to a careful question."),
})
