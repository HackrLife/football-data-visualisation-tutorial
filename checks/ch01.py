"""Answers and hints for the chapter 1 test."""
from course_check import make_check

check = make_check({
    1: (6, "Each row is one match. Count the rows in the table, not the numbers on the left, which start at 0.",
        "Six matches, six rows."),
    2: ("shots", "Look for NaN. Then look up to the name at the top of that column.",
        "NaN means nobody wrote it down. It does not mean there were no shots."),
    3: ("true or false", "The column can only ever hold one of two things.",
        "Columns like this are handy for picking out rows, such as home matches only."),
    4: (3, "A match lasts about 90 minutes. Check the minute column against that.",
        "Nobody gets booked in minute 670. It was probably 67, but only the person who kept the notes can say."),
    5: ("tracking", "Which kind of data follows players who do not have the ball?",
        "Event data would only show him when he touched the ball."),
    6: (5, "Count the rows where action is Pass. Leave out Ball Receipt and Carry.",
        "Five passes, starting deep in Argentina's own half."),
    7: ("Alexis Mac Allister", "Find the Shot row, then read upwards until you meet a Pass.",
        "He gets the assist. He also made the second pass of the move."),
})
