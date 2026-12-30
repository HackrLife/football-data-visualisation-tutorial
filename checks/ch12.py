"""Answers and hints for the chapter 12 test.

Everything is worked out from the live files, because StatsBomb corrects its data
from time to time.
"""
from functools import lru_cache

import numpy as np
import pandas as pd

from course_check import make_check
from course_data import get, get_raw

TEAMS = ["Spain Women's", "England Women's"]
THREE = ["Lionel Messi", "Luis Suárez", "Neymar"]


def _count(rule):
    """How many events of each team pass the rule, Spain first."""
    events = get_raw("events/3906390.json")
    return [sum(event["team"]["name"] == team and rule(event) for event in events) for team in TEAMS]


def _is_pass(event):
    return event["type"]["name"] == "Pass"


def _on_target(answer):
    want = _count(lambda event: event["type"]["name"] == "Shot"
                  and event["shot"]["outcome"]["name"] in ("Goal", "Saved", "Saved to Post"))
    return [int(number) for number in answer] == want


def _completed(answer):
    want = _count(lambda event: _is_pass(event) and "outcome" not in event["pass"])
    return [int(number) for number in answer] == want


def _length(answer):
    xg = {team: 0 for team in TEAMS}
    for event in get_raw("events/3906390.json"):
        if event["type"]["name"] == "Shot":
            xg[event["team"]["name"]] += event["shot"]["statsbomb_xg"]
    return abs(float(answer) - xg[TEAMS[0]] / sum(xg.values())) < 0.006


def _pressing(answer):
    england = _count(lambda event: event["type"]["name"] == "Pressure")[1]
    return abs(float(answer) - 100 * england / _count(_is_pass)[0]) < 0.06


@lru_cache(maxsize=None)
def _totals():
    from match_charts import player_totals
    return player_totals("Barcelona", get("matches/11/27.json")).loc[THREE]


def _rate(answer):
    totals = _totals()
    want = totals["goals_no_pens"] / totals["minutes"] * 90
    given = answer if isinstance(answer, pd.Series) else pd.Series(list(answer), index=THREE)
    return len(given) == 3 and np.allclose(given[THREE].astype(float), want, atol=0.006)


def _best_chances(answer):
    totals = _totals()
    return str(answer).strip() == (totals["xg"] / totals["shots"]).idxmax()


def _bars(ax):
    """Each row has two bars going opposite ways, both in step with the teams' shares, and its name written down."""
    from match_charts import match_stats
    stats = match_stats(3906390)[["Spain", "England"]].iloc[[0, 1, 2, 3, 5]]
    share = stats.div(stats.sum(axis=1), axis=0)
    bars = [[] for _ in stats.index]
    for bar in ax.patches:
        row = bar.get_y() + bar.get_height() / 2
        if abs(row - round(row)) < 0.01 and 0 <= round(row) < len(bars):
            bars[round(row)].append((abs(bar.get_width()), min(bar.get_x(), bar.get_x() + bar.get_width())))

    def fits(full, spain_left):
        for row, (spain, england) in zip(bars, share.to_numpy()):
            ours = [(start, start + width) for width, start in row if abs(width - full * spain) < 0.006 * full]
            theirs = [(start, start + width) for width, start in row if abs(width - full * england) < 0.006 * full]
            pairs = [(one, other) if spain_left else (other, one) for one in ours for other in theirs]
            if not any(left[1] <= right[0] + 0.001 * full for left, right in pairs):     # they may touch, not overlap
                return False
        return True

    in_step = any(fits(width / share.iloc[0, 0], side) for width, _ in bars[0] if width for side in (True, False))
    words = " ".join([text.get_text() for text in ax.texts] + [label.get_text() for label in ax.get_yticklabels()])
    title = ax.figure.texts[0].get_text().strip()
    return in_step and all(name in words for name in stats.index) and title not in ("", "Write your title here")


check = make_check({
    1: (_on_target,
        "events[\"shot.outcome.name\"].isin([...]) keeps the three kinds. Then count each team. Spain goes first.",
        "The definition comes first, then the count."),
    2: (_completed,
        "Two conditions joined by &: the type is \"Pass\", and events[\"pass.outcome.name\"].isna().",
        "An empty box means it arrived."),
    3: (_length,
        "Add up shot.statsbomb_xg for each team. Then divide Spain's total by the two totals together.",
        "The bar shows the share. The number beside it shows the 2.19."),
    4: (_pressing,
        "100 * 234 / the number of passes Spain tried. Leave the outcome alone, so that failed passes count too.",
        "Now the number says something about England, and not only about Spain."),
    5: (_rate,
        "totals[\"goals_no_pens\"] / totals[\"minutes\"] * 90. The answer has three numbers in it.",
        "A goal a game, from a striker who also played the most minutes of the three."),
    6: (_best_chances,
        "Divide the xg column by the shots column. Minutes don't come into it. Then find the name beside the highest number.",
        "Shooting often and shooting from good places are two different things."),
    7: (lambda answer: isinstance(answer, (int, float, np.integer)) and answer == 3,
        "Check each title against the rows: shots, pressures, led_to_shot, and xg divided by shots. "
        "Then ask if the words after \"because\" or \"so\" are really in the table.",
        "A title may only say what the table shows."),
    8: (_bars,
        "First share = stats.div(stats.sum(axis=1), axis=0). In row number row, draw ax.barh(row, -share for Spain) and "
        "ax.barh(row, share for England). Write every row's name with ax.text, and change the title.",
        "Eight numbers or eighty, the reader compares one row at a time."),
})
