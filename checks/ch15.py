"""Answers and hints for the chapter 15 test.

Everything is worked out from the live files, because StatsBomb corrects its data
from time to time.
"""
from functools import lru_cache

import numpy as np
from matplotlib.collections import QuadMesh
from matplotlib.contour import QuadContourSet

from course_check import make_check
from course_data import get

YAMAL = "Lamine Yamal Nasraoui Ebana"


@lru_cache(maxsize=None)
def _final():
    from heatmaps import touches
    return touches(3943043)


@lru_cache(maxsize=None)
def _barcelona():
    from heatmaps import open_play_passes
    matches = get("matches/11/27.json")
    ours = matches[(matches["home_team.home_team_name"] == "Barcelona")
                   | (matches["away_team.away_team_name"] == "Barcelona")]
    season = open_play_passes(ours["match_id"])
    return season[season["team"] == "Barcelona"]


def _williams(answer):
    his = _final()[_final()["player"] == "Nicholas Williams Arthuer"]
    return [int(number) for number in answer] == [len(his), int((his["x"] >= 60).sum())]


def _busiest(answer):
    return str(answer).strip() == _final()["player"].value_counts().idxmax()


def _percent(answer):
    return abs(float(answer) - 100 * (_barcelona()["x"] >= 60).mean()) < 0.6


def _zone(answer):
    from heatmaps import zone_shares
    shares = zone_shares(_barcelona())
    return [int(number) for number in answer] == [int(n) for n in np.unravel_index(shares.argmax(), shares.shape)]


def _whole(right):
    return lambda answer: (isinstance(answer, (int, float, np.integer)) and not isinstance(answer, bool)
                           and answer == right)


def _heatmap(ax):
    """Every touch has its dot, the darkest colour is where most of them are, and the title is new."""
    from heatmaps import spread
    his = _final()[_final()["player"] == YAMAL]
    grid_x, grid_y, heat = spread(his)
    row, column = np.unravel_index(heat.argmax(), heat.shape)
    peak = np.array([grid_x[row, column], grid_y[row, column]])

    colour, dots = [], set()
    for part in ax.collections:
        if isinstance(part, QuadContourSet):
            filled = [path.vertices for path in part.get_paths() if len(path.vertices)]
            colour += [filled[-1].mean(axis=0)] if part.filled and filled else []
        elif isinstance(part, QuadMesh):
            values = np.ma.filled(part.get_array().reshape(part.get_coordinates().shape[0] - 1, -1), 0)
            corner = np.unravel_index(values.argmax(), values.shape)
            colour.append(part.get_coordinates()[corner])
        else:
            dots |= {(round(x, 1), round(y, 1)) for x, y in np.asarray(part.get_offsets(), dtype=float)}
    title = ax.figure.texts[0].get_text().strip()
    return (any(np.hypot(*(place - peak)) < 12 for place in colour)
            and all((round(x, 1), round(y, 1)) in dots for x, y in zip(his["x"], his["y"]))
            and title not in ("", "Write your title here"))


check = make_check({
    1: (_williams,
        "Keep the rows where player is his name. len() counts them, and (his[\"x\"] >= 60).sum() counts the ones past halfway.",
        "Four in five were in England's half."),
    2: (_busiest,
        "Count the names with value_counts(). The first one is the answer, and idxmax() picks it for you.",
        "A centre-back. The busiest player is often one of them."),
    3: (_whole(9),
        "The numbers are the edges and not the columns. Draw three columns on paper and count the lines.",
        "Always one more edge than there are columns."),
    4: (_percent,
        "(barcelona[\"x\"] >= 60) gives True and False. .mean() turns that into a share, and times 100 makes it a percentage.",
        "More than half of their passing, in the other team's half."),
    5: (_zone,
        "Print the grid and find the biggest number. The top row is row 0 and the first column is column 0.",
        "Just past halfway, and right of centre."),
    6: (lambda answer: str(answer).strip().upper() == "B",
        "Work out the area of each zone, length times width. Then divide the percentage by the area.",
        "Smaller zone, busier ground."),
    7: (_whole(2),
        "Look at the columns with passes as well as the ones with %. Then ask if every word in the title is something the table can show.",
        "A share and a count are different things, and this one says which it means."),
    8: (_heatmap,
        "First grid_x, grid_y, heat = spread(yamal, 8). Then ax.contourf(grid_x, grid_y, heat, cmap=BLUES), then ax.scatter for the dots, and change the title.",
        "The dots are there, so nobody has to take your word for it."),
})
