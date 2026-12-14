import re

def validate(input_text: str) -> tuple[bool, str]:
    try:
        match = re.fullmatch(
            r"[ \t]*([+-]?[0-9]+)[ \t]+([+-]?[0-9]+)[ \t]+([+-]?[0-9]+)[ \t]*(?:\r?\n)?",
            input_text,
        )
        if match is None:
            return False, "format: expected three integers on one line"
        values = [int(group) for group in match.groups()]
        if any(value < 1 or value > 100 for value in values):
            return False, "range: each integer must be between 1 and 100"
        return True, ""
    except Exception:
        return False, "format: malformed input"
