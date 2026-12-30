"""Answers and hints for the chapter 11 test.

Everything is worked out from the live files, because StatsBomb corrects its data
from time to time.
"""
from functools import lru_cache

import numpy as np
import pandas as pd

from course_check import make_check
from course_data import get_raw


@lru_cache(maxsize=None)
def _final():
    """One row for each shot in the 2005 Champions League final, shootout left out."""
    rows = [(shot["team"]["name"], *shot["location"][:2], shot["shot"]["statsbomb_xg"], shot["possession"])
            for shot in get_raw("events/2302764.json")
            if shot["type"]["name"] == "Shot" and shot["period"] < 5]
    return pd.DataFrame(rows, columns=["team", "x", "y", "xg", "possession"])


def _attacks(shots):
    return shots.groupby("possession")["xg"].apply(lambda xg: 1 - (1 - xg).prod())


def _shots(answer):
    return len(answer) == len(_final()) and np.allclose(answer["xg"], _final()["xg"])


def _totals(answer):
    sums = _final().groupby("team")["xg"].sum()
    return len(answer) == 2 and np.allclose(answer, [sums["AC Milan"], sums["Liverpool"]], atol=0.006)


def _attack(answer):
    shots = _final()
    return abs(float(answer) - _attacks(shots[shots["possession"] == 145]).iloc[0]) < 0.006


def _corrected(answer):
    shots = _final()
    return abs(float(answer) - _attacks(shots[shots["team"] == "Liverpool"]).sum()) < 0.006


def _running(answer):
    want = _final().groupby("team")["xg"].cumsum()
    return len(answer) == len(want) and np.allclose(answer, want)


@lru_cache(maxsize=None)
def _faced():
    count = 0
    for match in get_raw("matches/53/315.json"):
        teams = match["home_team"]["home_team_name"], match["away_team"]["away_team_name"]
        if "England Women's" in teams:
            count += sum(event["type"]["name"] == "Shot" and event["period"] < 5
                         and event["team"]["name"] != "England Women's"
                         and event["shot"]["type"]["name"] != "Penalty"
                         for event in get_raw(f"events/{match['match_id']}.json"))
    return count


def _map(ax):
    """Every shot once, Liverpool turned round, area in step with xG, one set of colours for each team."""
    dots = []
    for group in ax.collections:
        places, sizes, paint = np.asarray(group.get_offsets()), group.get_sizes(), group.get_facecolor()
        if len(places) == 1 and sizes[0] == 6 and places[0][1] == 40:      # the spots on the pitch
            continue
        dots += [(*place, sizes[row % len(sizes)], tuple(paint[row % len(paint)]))
                 for row, place in enumerate(places)]
    shots, colours = _final(), {"AC Milan": set(), "Liverpool": set()}
    if len(dots) != len(shots):
        return False
    scale = sum(dot[2] for dot in dots) / shots["xg"].sum()
    for shot in shots.itertuples():
        turned = shot.team == "Liverpool"
        across, down = (120 - shot.x, 80 - shot.y) if turned else (shot.x, shot.y)
        found = [dot for dot in dots if abs(dot[0] - across) < 0.01 and abs(dot[1] - down) < 0.01
                 and abs(dot[2] - scale * shot.xg) < 0.01 * scale]
        if not found:
            return False
        colours[shot.team].add(found[0][3])
    title = ax.figure.texts[0].get_text().strip()
    return not colours["AC Milan"] & colours["Liverpool"] and title not in ("", "Write your title here")


check = make_check({
    1: (_shots,
        "The shootout is period 5. Keep the rows where everything[\"period\"] is below 5.",
        "Those kicks would have changed every total after this."),
    2: (_totals,
        "shots.groupby(\"team\")[\"xg\"].sum() gives you both. Put Milan's first.",
        "More than a goal between them, in a match that finished level."),
    3: (_attack,
        "The chance that a shot misses is 1 - xg. Multiply the two misses together, then do 1 minus that. "
        "In one go: 1 - (1 - alonso[\"xg\"]).prod()",
        "A very good attack, and still less than one goal."),
    4: (_corrected,
        "Keep Liverpool's shots, then .groupby(\"possession\")[\"xg\"].apply(attack_xg).sum(). "
        "The answer is smaller than their total in exercise 2.",
        "Always say which of the two sums you used."),
    5: (_running,
        "shots.groupby(\"team\")[\"xg\"].cumsum(). Without the groupby you would mix the two teams.",
        "That column is the height of the stairs."),
    6: (46 + 10 / 60 + 17 / 60,
        "All of the first half has been played: 46 minutes and 10 seconds, or 46 + 10 / 60. "
        "How far into the second half is 45:17?",
        "The clock went back at half-time. Yours didn't."),
    7: (lambda answer: int(answer) == answer and answer == _faced(),
        "Two conditions joined by &, each in brackets: the team is not England, and the kind is not \"Penalty\". "
        "Then .sum() counts the Trues.",
        "The same table, with one sign changed, gives you the attack."),
    8: (_map,
        "Liverpool's dots go to 120 - x and 80 - y. Use ax.scatter once for each team, with s=900 * the xg column "
        "and a different color. Leave the shootout out, and change the title.",
        "Where, how good, and who. That is a shot map."),
})
