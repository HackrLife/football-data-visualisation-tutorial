"""The marking for every test notebook in the course.

Each chapter has its own file next to this one (ch01.py, ch02.py ...) that lists
its answers and hints. Looking in there is allowed. Trying first is more fun.
"""
import numbers


def _same(got, want):
    if isinstance(want, bool) or isinstance(got, bool):
        return got is want or (type(got).__name__ in ("bool", "bool_") and bool(got) == want)
    if isinstance(want, numbers.Number):
        if isinstance(got, str):          # "3" is text, 3 is a number
            return False
        try:
            return abs(float(got) - float(want)) < 0.006
        except (TypeError, ValueError):
            return False
    if isinstance(want, str):
        return isinstance(got, str) and " ".join(got.lower().split()) == " ".join(want.lower().split())
    if isinstance(want, (list, tuple)):
        try:
            got = list(got)
        except TypeError:
            return False
        return len(got) == len(want) and all(_same(g, w) for g, w in zip(got, want))
    return got == want


def _blank(answer):
    """True for the three dots, and for a list or part of a table that still holds nothing else."""
    if answer is ... or answer is None:
        return True
    if isinstance(answer, (list, tuple)):
        return len(answer) > 0 and all(value is ... for value in answer)
    if hasattr(answer, "iloc"):
        values = answer.to_numpy().ravel()
        return len(values) > 0 and all(value is ... for value in values)
    return False


def make_check(questions):
    """Build the check() function a test notebook uses.

    questions is a dictionary: number -> (what is right, hint, praise).
    'What is right' is the answer itself, or a function that returns True or False.
    """
    done = set()

    def check(number, answer=...):
        want, hint, praise = questions[number]
        if _blank(answer):
            print(f"Question {number}: nothing to mark yet. Replace the ... with your answer, "
                  "run that cell, then run this one again.")
            print("Hint:", hint)
            return
        try:
            right = want(answer) if callable(want) else _same(answer, want)
        except Exception:
            right = False
        if right:
            done.add(number)
            print(f"Question {number}: correct. {praise}")
            print(f"{len(done)} of {len(questions)} done.")
        else:
            if hasattr(answer, "patches"):
                shown = "a chart that is not finished yet"
            else:
                shown = "your function" if callable(answer) else " ".join(repr(answer).split())
            shown = shown[:120] + "..." if len(shown) > 120 else shown
            print(f"Question {number}: not yet. You gave {shown}.")
            if isinstance(answer, str) and answer.strip().replace(".", "", 1).isdigit():
                print("That is text, because of the quote marks. Numbers go in without them.")
            print("Hint:", hint)

    return check
