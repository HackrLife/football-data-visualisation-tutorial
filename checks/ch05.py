"""Answers and hints for the chapter 5 test.

The answers about the real tournament are worked out from the live files,
because StatsBomb corrects its data from time to time.
"""
from collections import Counter
from functools import lru_cache

from course_check import make_check
from course_data import get, get_raw

FINAL = "4020846"
TOURNAMENT = "53/315"


@lru_cache(maxsize=None)
def _passes():
    events = get(f"events/{FINAL}.json")
    return events[events["type.name"] == "Pass"]


@lru_cache(maxsize=None)
def _goals():
    """(period, minute, second, team) for every goal, in order."""
    found = []
    for match in get_raw(f"matches/{TOURNAMENT}.json"):
        for event in get_raw(f"events/{match['match_id']}.json"):
            scored = event.get("shot", {}).get("outcome", {}).get("name") == "Goal"
            if event["period"] < 5 and (scored or event["type"]["name"] == "Own Goal For"):
                found.append((event["period"], event["minute"], event["second"], event["team"]["name"]))
    return sorted(found)


def _country(name):
    return {"WNT Finland": "Finland", "Wales W": "Wales"}.get(name, name.replace(" Women's", ""))


def _names(answer):
    # Spaces and capitals are the whole point here, so they have to match exactly.
    return list(answer) == ["Gita", "Hugo", "Ivy", "Ivy", "Jonas", "Kemi", "Kemi"]


def _no_repeats(table):
    rows = sorted((n, float(m)) for n, m in zip(table["name"], table["mins"]))
    return rows == [("Gita", 1140), ("Hugo", 905), ("Ivy", 720), ("Jonas", 1215), ("Kemi", 95), ("Kemi", 430)]


def _england(answer):
    passes = _passes()
    done = (passes["team.name"] == "England Women's") & passes["pass.outcome.name"].isna()
    return int(answer) == int(done.sum())


def _longest(answer):
    passes = _passes()
    done = passes[(passes["team.name"] == "Spain Women's") & passes["pass.outcome.name"].isna()]
    return answer.strip() == done.sort_values("pass.length").iloc[-1]["player.name"]


def _every_goal(table):
    clock = list(zip(table["period"], table["minute"], table["second"]))
    return [tuple(int(n) for n in row) for row in clock] == [goal[:3] for goal in _goals()]


def _teams(names):
    return sorted(names) == sorted(_country(goal[3]) for goal in _goals())


def _chart(ax):
    totals = sorted(Counter(goal[3] for goal in _goals()).values(), reverse=True)[:5]
    bars = [bar for bar in ax.patches if bar.get_width() > 0]
    # Read the bars from the top of the picture down.
    bars.sort(key=lambda bar: ax.transData.transform((0, bar.get_y() + bar.get_height() / 2))[1], reverse=True)
    title = ax.figure.texts[0].get_text().strip()
    return ([round(bar.get_width()) for bar in bars] == totals
            and title not in ("", "Write your title here"))


check = make_check({
    1: (_names,
        "sheet[\"player\"].str.strip() takes off the spaces. Add .str.title() on the end for the capitals.",
        "Now the two Ivys look the same to Python as well."),
    2: ([1140, 905, 720, 720, 1215, 430, 95],
        "First take the commas out with .str.replace(\",\", \"\"). Then wrap the whole thing in pd.to_numeric( ... ).",
        "Numbers you can add up."),
    3: (_no_repeats,
        "Pick the three columns with double square brackets, then add .drop_duplicates() with nothing inside "
        "the round brackets. You should have six rows left. Both Kemi rows stay.",
        "Ivy's repeat has gone and both Kemi rows are still there."),
    4: (_england,
        "In this data an empty pass outcome means the pass was completed. isna() finds the empty ones. "
        "Join it with & to a condition on team.name.",
        "Empty was the answer you wanted."),
    5: (_longest,
        "Keep Spain's completed passes, sort them by \"pass.length\" with ascending=False, and read the player.name "
        "in the first row.",
        "More than 70 yards, and it arrived."),
    6: (_every_goal,
        "Three things to check: own goals are in (type.name \"Own Goal For\"), the shootout is out (period below 5), "
        "and the table is sorted by period, then minute, then second.",
        "And the total matches the scores."),
    7: (_teams,
        "Start from goals[\"team.name\"] and use .str.replace(old, \"\") more than once. There are three patterns to remove: \" Women's\", \"WNT \" "
        "and \" W\". Do them in that order.",
        "One name for each country."),
    8: (_chart,
        "teams.value_counts().head(5) gives the five totals, biggest first. Draw them with "
        "ax.barh(top_five.index, top_five.values) and change the title.",
        "Fetched, cleaned, checked, sorted and drawn."),
})
