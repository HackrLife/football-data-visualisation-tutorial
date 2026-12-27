"""Answers and hints for the chapter 2 test."""
from course_check import make_check


def _close(answer, want):
    """Accept a rounded answer: 6.67, 6.7 and 6.6666 are all fine."""
    return abs(float(answer) - want) < 0.05


def _result(function):
    tries = [((2, 1), "win"), ((0, 0), "draw"), ((1, 3), "loss"), ((4, 0), "win")]
    return all(function(*scores) == word for scores, word in tries)


def _saves(function):
    return abs(function(3, 4) - 75) < 0.01 and abs(function(1, 5) - 20) < 0.01


def _chart(ax):
    widths = sorted(round(bar.get_width()) for bar in ax.patches)
    words = [text.get_text() for text in ax.get_yticklabels()]
    right_way = dict(zip(words, [round(bar.get_width()) for bar in ax.patches]))
    return (widths == [1, 1, 2, 2, 2, 3, 4, 5]
            and right_way.get("Lionel Messi") == 5 and right_way.get("Gonzalo Montiel") == 1)


check = make_check({
    1: (lambda a: _close(a, 20 / 3),
        "Divide the shots by the goals, using the two variables: shots / goals.",
        "A goal from roughly every seven shots."),
    2: ("Dita scored 4 goals",
        "Put an f before the first quote mark, and put each variable's name in curly brackets. "
        "The spaces and capital letters count too.",
        "You will write a lot of chart titles this way."),
    3: (11,
        "sum() adds up a list. It needs the name of the list inside its brackets.",
        "And it still works if the list has 380 matches in it."),
    4: (3,
        "Text goes inside quote marks and numbers do not. \"2\" + \"1\" sticks two bits of text together.",
        "Real files sometimes hold numbers saved as text, so remember this one."),
    5: (4,
        "Start clean_sheets at 0. Inside the loop, add 1 when the goals conceded == 0. "
        "Check that the last line is pushed in under the if.",
        "The loop and the if did the counting for you."),
    6: (_result,
        "You need three cases. If scored is greater than conceded, return \"win\". "
        "If they are equal (==), return \"draw\". Otherwise return \"loss\". Use return, not print.",
        "It gave the right word for every score we tried."),
    7: (_saves,
        "Saves divided by shots on target, times 100. Start the last line of the function with return.",
        "Three saves from four is 75%, and your function agrees."),
    8: (_chart,
        "The bars should be Messi 5, Lautaro Martínez 4, Mac Allister 3, then three players on 2 and two on 1. "
        "Check that both lists have eight items, in the same order, and that ax.barh() gets players first and shots second.",
        "Eight bars, 20 shots, and your first chart from a blank box."),
})
