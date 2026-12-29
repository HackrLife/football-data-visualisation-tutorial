"""Answers and hints for the chapter 9 test.

The answers about Women's Euro 2025 are worked out from the live files, because
StatsBomb corrects its data from time to time.
"""
from functools import lru_cache

import numpy as np

from course_check import make_check
from course_data import get_raw


def _is_goal(event):
    kind = event["type"]["name"]
    return kind == "Own Goal For" or (kind == "Shot" and event["shot"]["outcome"]["name"] == "Goal")


@lru_cache(maxsize=None)
def _shares():
    """(share while level, share while behind) for each team with enough passes in both."""
    rows = []
    for match in get_raw("matches/53/315.json"):
        events = [event for event in get_raw(f"events/{match['match_id']}.json") if event["period"] < 5]
        teams = list(dict.fromkeys(event["team"]["name"] for event in events))
        for team in teams:
            lead, own, both = 0, {"level": 0, "behind": 0}, {"level": 0, "behind": 0}
            for event in events:
                ours = event["team"]["name"] == team
                if _is_goal(event):
                    lead += 1 if ours else -1
                elif event["type"]["name"] == "Pass" and lead <= 0:
                    now = "level" if lead == 0 else "behind"
                    both[now] += 1
                    own[now] += ours
            if min(both.values()) >= 30:
                rows.append([own[now] / both[now] * 100 for now in ("level", "behind")])
    return np.array(rows)


def _letters(answer):
    return sorted(str(letter).strip().lower() for letter in answer) == ["a", "c"]


def _per_90(function):
    return all(abs(function(goals, minutes) - goals / minutes * 90) < 0.006
               for goals, minutes in [(13, 267), (1, 90), (0, 45), (7, 1000)])


def _state(function):
    return all(function(*score) == word for score, word in
               [((2, 1), "ahead"), ((0, 0), "level"), ((3, 3), "level"), ((0, 1), "behind"), ((1, 4), "behind")])


def _table(answer):
    return answer.shape == _shares().shape and np.allclose(answer.to_numpy(float), _shares(), atol=0.006)


def _change():
    return _shares()[:, 1] - _shares()[:, 0]


def _chart(ax):
    want, _ = np.histogram(_change(), bins=range(-20, 41, 5))
    bars = sorted((bar for bar in ax.patches if bar.get_height() > 0), key=lambda bar: bar.get_x())
    edges = np.arange(-20, 40, 5)[want > 0]
    title = ax.figure.texts[0].get_text().strip()
    return ([round(bar.get_height()) for bar in bars] == want[want > 0].tolist()
            and np.allclose([bar.get_x() for bar in bars], edges)
            and title not in ("", "Write your title here"))


check = make_check({
    1: (_letters,
        "Two of them only repeat the count in words. The others add a cause, or stretch it to matches nobody counted.",
        "You kept to what was counted."),
    2: (0.8 ** 5,
        "What is the chance of missing one? It has to happen five times in a row, so multiply it by itself "
        "with ** 5.",
        "Bad luck looks a lot like bad form."),
    3: (_per_90,
        "Divide goals by minutes to get goals in one minute, then multiply by 90.",
        "Now a short stretch can be compared with a long one."),
    4: (lambda answer: abs(float(answer) - (np.random.default_rng(9).binomial(30, 0.1, size=10_000) == 3).mean() * 100) < 0.1,
        "(goals == 3) gives True or False for each striker, and .mean() of that is the share of Trues. "
        "Multiply by 100 for a percentage.",
        "The expected number turns up less often than you might think."),
    5: (_state,
        "Use if. When scored is bigger than conceded, return \"ahead\". When it is smaller, return \"behind\". "
        "If neither happened, there is one word left.",
        "Football in three words."),
    6: (_table,
        "level is table[\"own_level\"] / table[\"all_level\"] * 100. behind works the same way with the other two columns.",
        "Each team can now be compared with itself."),
    7: (lambda answer: int(answer) == answer and answer == (_change() > 0).sum(),
        "table[\"behind\"] > table[\"level\"] gives True or False for each case. Put brackets around it and "
        "add .sum() to count the Trues.",
        "You tested an idea on football it didn't come from."),
    8: (_chart,
        "change is table[\"behind\"] - table[\"level\"]. Draw it with ax.hist(change, bins=steps), then change the title.",
        "What was seen, where, and no more than that."),
})
