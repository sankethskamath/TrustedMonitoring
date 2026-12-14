import re


def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    match = re.fullmatch(
        r"[ \t]*([+-]?[0-9]+)[ \t]+([+-]?[0-9]+)[ \t]+"
        r"([+-]?[0-9]+)[ \t]+([+-]?[0-9]+)[ \t]+"
        r"([+-]?[0-9]+)[ \t]*(?:\r?\n)?",
        input_text,
    )
    if match is None:
        return False, "format: expected five space-separated integers on one line"

    try:
        r, x, y, xp, yp = (int(value) for value in match.groups())
    except (ValueError, OverflowError):
        return False, "format: malformed integer"

    if not 1 <= r <= 10**5:
        return False, "range: radius must be between 1 and 100000"
    if any(not -10**5 <= value <= 10**5 for value in (x, y, xp, yp)):
        return False, "range: coordinates must be between -100000 and 100000"

    return True, ""
