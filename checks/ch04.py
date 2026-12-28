"""Answers and hints for the chapter 4 test.

The answers about the real match are worked out from the live files, because
StatsBomb corrects its data from time to time.
"""
from functools import lru_cache

from course_check import make_check
from course_data import get, get_raw

MATCH = "3847567"


@lru_cache(maxsize=None)
def _events():
    return get(f"events/{MATCH}.json")


def _toone_goal():
    events = _events()
    return events[(events["player.name"] == "Ella Toone") & (events["shot.outcome.name"] == "Goal")].iloc[0]


def _last(player, kind):
    events = _events()
    attack = events[events["possession"] == _toone_goal()["possession"]]
    return attack[(attack["player.name"] == player) & (attack["type.name"] == kind)].iloc[-1]


def _close(got, want, room=0.11):
    got, want = list(got)[:2], list(want)[:2]
    return len(got) == 2 and all(abs(float(g) - float(w)) < room for g, w in zip(got, want))


def _turned(function):
    return (_close(function([30, 10]), [90, 70]) and _close(function([0, 0]), [120, 80])
            and _close(function([62.3, 38.4]), [57.7, 41.6]))


def _germany(answer):
    team = [t for t in get_raw(f"lineups/{MATCH}.json") if t["team_name"] == "Germany Women's"][0]
    return int(answer) == sum(1 for person in team["lineup"] if person["positions"])


def _last_third(answer):
    events = _events()
    passes = events[(events["team.name"] == "England Women's") & (events["type.name"] == "Pass")]
    return int(answer) == int((passes["location"].str[0] >= 80).sum())


def _chart(ax):
    lines = [(note.xyann, note.xy) for note in ax.texts if getattr(note, "arrow_patch", None) is not None]
    lines += [(line.get_xydata()[0], line.get_xydata()[-1]) for line in ax.lines]
    throw, run, goal = _last("Keira Walsh", "Pass"), _last("Ella Toone", "Carry"), _toone_goal()
    wanted = [(throw["location"], throw["pass.end_location"]), (run["location"], run["carry.end_location"]),
              (goal["location"], goal["shot.end_location"])]
    drawn = all(any(_close(a, start) and _close(b, end) for a, b in lines) for start, end in wanted)
    title = ax.figure.texts[0].get_text().strip()
    return drawn and title not in ("", "Write your title here")


check = make_check({
    1: ("right",
        "She attacks from left to right, and y counts down from the top. So y = 0 is the touchline on her left. "
        "Is 72 nearer to 0 or to 80?",
        "y = 80 is the right touchline."),
    2: (_turned,
        "Count from the other end, 120 minus x, and from the other side, 80 minus y. spot[0] is x and spot[1] is y. "
        "Put the two in square brackets with a comma between them.",
        "You will use this whenever two teams share a pitch."),
    3: (_germany,
        "Go through germany[\"lineup\"] with a loop and count the people whose \"positions\" list isn't empty. "
        "Counting everyone in the squad gives too many.",
        "Eleven starters and six substitutes."),
    4: (62,
        "Find the goals with events[events[\"shot.outcome.name\"] == \"Goal\"] and read her minute. "
        "Then remember that StatsBomb counts minutes that have been completed.",
        "61 minutes were complete, so it was the 62nd."),
    5: (lambda answer: _close(answer, _last("Keira Walsh", "Pass")["pass.end_location"]),
        "Look for Walsh's last row in the attack where type.name is \"Pass\". The answer is in its "
        "pass.end_location column. Its location column is where the pass started.",
        "That is where Toone ran on to it."),
    6: (_last_third,
        "First x = england_passes[\"location\"].str[0]. Then count how many are True in x >= 80.",
        "England's events always point towards x = 120, in both halves and in extra time."),
    7: ([100.9, 45.2],
        "Use your turn_round function from exercise 2 on [19.1, 34.8].",
        "Very close to Toone, who shot from (103.7, 46.9)."),
    8: (_chart,
        "You need three arrows: the pass (location to pass.end_location), the run (location to "
        "carry.end_location) and the shot (location to shot.end_location). Then change the title.",
        "A real goal, read from the file and drawn by you."),
})
