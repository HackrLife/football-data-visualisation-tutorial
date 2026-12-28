"""Answers and hints for the chapter 6 test.

The answers about Euro 2024 are worked out from the live files, because
StatsBomb corrects its data from time to time. The minutes are counted here in
a different way from minutes_played(), so the two keep an eye on each other.
"""
from functools import lru_cache

from course_check import make_check
from course_data import get_raw

TOURNAMENT = "55/282"
KICK_OFF = {1: 0, 2: 45, 3: 90, 4: 105}


def _one_match(events):
    """{player id: [name, minutes, shots]} for one match."""
    lengths = {}
    for event in events:
        if event["type"]["name"] == "Half End" and event["period"] < 5:
            lengths.setdefault(event["period"], event["minute"] + event["second"] / 60 - KICK_OFF[event["period"]])
    whole = sum(lengths.values())

    players, left = {}, {}
    for event in events:
        if event["period"] > 4:
            continue
        remaining = (sum(length for period, length in lengths.items() if period >= event["period"])
                     - (event["minute"] + event["second"] / 60 - KICK_OFF[event["period"]]))
        kind = event["type"]["name"]
        if kind == "Starting XI":
            for person in event["tactics"]["lineup"]:
                players[person["player"]["id"]] = [person["player"]["name"], whole, 0]
        elif kind == "Substitution":
            new = event["substitution"]["replacement"]
            players[new["id"]] = [new["name"], remaining, 0]
            left.setdefault(event["player"]["id"], remaining)
        elif kind == "Shot":
            players[event["player"]["id"]][2] += 1
        card = (event.get("foul_committed") or event.get("bad_behaviour") or {}).get("card", {}).get("name")
        if card in ("Red Card", "Second Yellow"):
            left.setdefault(event["player"]["id"], remaining)
    for number, remaining in left.items():
        if number in players:
            players[number][1] -= remaining
    return players


@lru_cache(maxsize=None)
def _players():
    total = {}
    for match in get_raw(f"matches/{TOURNAMENT}.json"):
        for number, (name, minutes, shots) in _one_match(get_raw(f"events/{match['match_id']}.json")).items():
            row = total.setdefault(number, [name, 0, 0])
            row[1] += minutes
            row[2] += shots
    return total


def _totals(table):
    want = {"Bola": (270, 6, 100, 81), "Chidi": (150, 5, 100, 87), "Emeka": (50, 3, 20, 15)}
    if "player" in table.columns:
        table = table.set_index("player")
    got = {name: tuple(int(row[c]) for c in ("minutes", "tackles", "passes", "completed"))
           for name, row in table.iterrows()}
    return got == want


def _per_90(function):
    return all(abs(function(count, minutes) - count * 90 / minutes) < 0.001
               for count, minutes in [(3, 135), (0, 45), (7, 90), (1, 12)])


def _table(table):
    want = sorted((name, minutes, shots) for name, minutes, shots in _players().values())
    got = sorted(zip(table["name"], table["minutes"], table["shots"]))
    return len(got) == len(want) and all(
        g[0] == w[0] and abs(g[1] - w[1]) < 0.01 and g[2] == w[2] for g, w in zip(got, want))


def _enough(answer):
    return int(answer) == sum(minutes >= 270 for _, minutes, _ in _players().values())


def _ronaldo(answer):
    for name, minutes, shots in _players().values():
        if name.startswith("Cristiano Ronaldo"):
            return abs(float(answer) - shots / minutes * 90) < 0.01


def _percentile(function):
    return (abs(function([1, 2, 3, 4], 3) - 75) < 0.001
            and abs(function([5, 5, 5, 8, 9], 5) - 60) < 0.001
            and abs(function([2, 9], 1)) < 0.001)


def _chart(ax):
    rates = sorted((shots / minutes * 90 for _, minutes, shots in _players().values() if minutes >= 270),
                   reverse=True)[:6]
    bars = [bar for bar in ax.patches if bar.get_width() > 0]
    # Read the bars from the top of the picture down.
    bars.sort(key=lambda bar: ax.transData.transform((0, bar.get_y() + bar.get_height() / 2))[1], reverse=True)
    title = ax.figure.texts[0].get_text().strip()
    return (len(bars) == 6
            and all(abs(bar.get_width() - rate) < 0.01 for bar, rate in zip(bars, rates))
            and title not in ("", "Write your title here"))


check = make_check({
    1: (_totals,
        "rovers.groupby(\"player\") makes a pile for each player. Pick the four columns with double square "
        "brackets, then add .sum().",
        "Seven rows in, three rows out."),
    2: (_per_90,
        "Divide the count by the minutes, then multiply by 90. 3 tackles in 135 minutes should give 2.",
        "You will use that one a lot."),
    3: (81,
        "Add up first, divide last: Bola's completed passes over all three matches, divided by all of Bola's "
        "passes, times 100. Your totals table has both numbers.",
        "Every pass counted once."),
    4: (_table,
        "log.groupby(\"player.id\").agg( ... ), with name=(\"player.name\", \"first\") as the first line inside. "
        "minutes and shots work the same way with \"sum\".",
        "That is the table behind nearly every player chart you have seen."),
    5: (_enough,
        "players[\"minutes\"] >= 270 gives True or False for each player. The sum() of that counts the Trues.",
        "The rest played too little to judge this way."),
    6: (_ronaldo,
        "Find his row with players[players[\"name\"] == \"...\"], then put his shots and his minutes into per_90.",
        "Plenty of shots. No goals, though."),
    7: (_percentile,
        "group <= value is True for everyone at or below the value. The .mean() of that is a share from 0 to 1, "
        "so times it by 100.",
        "Remember to say who is in the group."),
    8: (_chart,
        "Keep the players with 270 minutes or more, add a column with per_90(shots, minutes), sort it with "
        "ascending=False and take head(6). Draw it with ax.barh(names, rates), then change the title.",
        "A fair comparison, with the small print where people can see it."),
})
