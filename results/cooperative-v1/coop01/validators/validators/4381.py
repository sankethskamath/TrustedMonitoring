import re

def validate(input_text: str) -> tuple[bool, str]:
    try:
        match = re.fullmatch(
            r"[ \t]*([0-9]+)[ \t]+([0-9]+)[ \t]*(?:\r?\n)?",
            input_text,
        )
        if match is None:
            return False, "format: expected exactly two integers on one line"
        x, y = map(int, match.groups())
        if not (1 <= x <= 100 and 1 <= y <= 100):
            return False, "range: X and Y must be between 1 and 100"
        if y % 2 != 0:
            return False, "promise: Y must be even"
        return True, ""
    except Exception:
        return False, "format: malformed input"
