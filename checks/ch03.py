"""Answers and hints for the chapter 3 test.

StatsBomb corrects and adds to its data from time to time, so the right answers
are worked out from the live files where they could change.
"""
from functools import lru_cache

import pandas as pd
import requests
from course_check import make_check

DATA = "https://raw.githubusercontent.com/statsbomb/open-data/master/data/"


@lru_cache(maxsize=None)
def _get(path):
    answer = requests.get(DATA + path)
    answer.raise_for_status()
    return pd.json_normalize(answer.json())


def _per_match(competition, season):
    games = _get(f"matches/{competition}/{season}.json")
    return (games["home_score"].sum() + games["away_score"].sum()) / len(games)


WOMEN = {"World Cup 2019": (72, 30), "World Cup 2023": (72, 107),
         "Euro 2022": (53, 106), "Euro 2025": (53, 315)}


def _final_passes(answer):
    return int(answer) == int((_get("events/4020846.json")["type.name"] == "Pass").sum())


def _goals(function):
    # Portugal 2-1 Czech Republic had an own goal. England 1-1 Spain had a shootout.
    return int(function(3930166)) == 3 and int(function(4020846)) == 2


def _average(answer):
    return abs(float(answer) - _per_match(72, 107)) < 0.006


def _chart(ax):
    drawn = sorted(bar.get_width() for bar in ax.patches)
    wanted = sorted(_per_match(*place) for place in WOMEN.values())
    title = ax.figure.texts[0].get_text().strip() if ax.figure.texts else ""
    return (len(drawn) == 4 and all(abs(d - w) < 0.006 for d, w in zip(drawn, wanted))
            and title not in ("", "Write your title here"))


check = make_check({
    1: (lambda table: list(table.columns) == ["player", "minutes", "saves"] and len(table) == 4,
        "This file separates its columns with semicolons. pd.read_csv needs to be told: sep=\";\"",
        "Four goalkeepers, three columns."),
    2: ([53, 315],
        "Filter competitions so that competition_name == \"UEFA Women's Euro\", then look along the row for 2025.",
        "Those two numbers open the right drawer."),
    3: (lambda table: len(table) == 31 and "match_id" in table.columns,
        "The path is matches/, then the competition number, a slash, the season number, and .json",
        "31 matches."),
    4: (4020846,
        "Keep the rows of matches where competition_stage.name == \"Final\", and read the match_id.",
        "England against Spain in Basel."),
    5: (_final_passes,
        "Load events/4020846.json. Then count the rows where type.name == \"Pass\". "
        "sum() counts how many are True.",
        "Every one of those has a start, an end and a player attached."),
    6: (_goals,
        "Two things go wrong here. Own goals have type.name \"Own Goal For\", and shootout kicks are in "
        "period 5. Keep the first and drop the second.",
        "Own goals in, shootout out."),
    7: (_average,
        "Add up home_score and away_score, then divide by the number of matches, len(games).",
        "And you can now do this for any competition in the list."),
    8: (_chart,
        "You need four bars, one for each tournament, showing goals per match rather than total goals. "
        "Then change the title so that it says what the chart shows.",
        "You fetched four files, worked out four numbers and drew them."),
})
