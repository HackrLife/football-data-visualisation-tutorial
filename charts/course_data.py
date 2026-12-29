"""Fetching and counting tools used from chapter 5 onwards.

What is in here:
    get()             open one StatsBomb file as a table (written out in chapter 3)
    get_raw()         open one StatsBomb file without flattening it (chapter 4)
    minutes_played()  how long each player was on the pitch (written out in chapter 6)

get() and get_raw() keep a copy of each file in a folder called statsbomb_files,
so a file is only downloaded once in a session.
"""
import json
import os
import time

import pandas as pd
import requests

DATA = "https://raw.githubusercontent.com/statsbomb/open-data/master/data/"


def get_raw(path):
    """Open one file, for example get_raw("lineups/3943043.json")."""
    local = os.path.join("statsbomb_files", path)
    if not os.path.exists(local):
        for wait in (0, 5, 20, 60):               # GitHub asks us to slow down now and then
            time.sleep(wait)
            answer = requests.get(DATA + path)
            if answer.status_code != 429:         # 429 means "too many requests"
                break
        answer.raise_for_status()
        os.makedirs(os.path.dirname(local), exist_ok=True)
        with open(local, "wb") as file:
            file.write(answer.content)
    with open(local, encoding="utf-8") as file:
        return json.load(file)


def get(path):
    """Open one file as a table, for example get("events/3943043.json")."""
    return pd.json_normalize(get_raw(path))


def minutes_played(events):
    """Minutes on the pitch for everyone who played in one match.

    Added time and extra time count. The shootout does not. Someone who is sent
    off stops counting at that moment. Give it the events table of one match.
    """
    kick_off = {1: 0, 2: 45, 3: 90, 4: 105}       # what the clock says when each period starts
    events = events[events["period"] < 5].copy()
    events["into_period"] = (events["minute"] + events["second"] / 60
                             - events["period"].map(kick_off))

    ends = events[events["type.name"] == "Half End"].drop_duplicates("period")
    length = ends.set_index("period")["into_period"]
    played_before = {period: length[length.index < period].sum() for period in length.index}
    events["elapsed"] = events["into_period"] + events["period"].map(played_before)

    on, off, who = {}, {}, {}
    for _, row in events[events["type.name"] == "Starting XI"].iterrows():
        for person in row["tactics.lineup"]:
            number = person["player"]["id"]
            on[number] = 0
            who[number] = (person["player"]["name"], row["team.name"])

    for _, row in events[events["type.name"] == "Substitution"].iterrows():
        off[row["player.id"]] = row["elapsed"]
        number = row["substitution.replacement.id"]
        on[number] = row["elapsed"]
        who[number] = (row["substitution.replacement.name"], row["team.name"])

    for column in ["foul_committed.card.name", "bad_behaviour.card.name"]:
        if column in events.columns:
            sent_off = events[events[column].isin(["Red Card", "Second Yellow"])]
            for _, row in sent_off.iterrows():
                off.setdefault(row["player.id"], row["elapsed"])

    rows = [[number, *who[number], off.get(number, length.sum()) - start]
            for number, start in on.items()]
    return pd.DataFrame(rows, columns=["player.id", "player.name", "team.name", "minutes"])
