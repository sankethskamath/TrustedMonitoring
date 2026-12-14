import re

def validate(input_text: str) -> tuple[bool, str]:
    try:
        match = re.fullmatch(
            r"([0-9]+)[ \t]+([0-9]+)[ \t]+([0-9]+)(?:\n|\r\n)?",
            input_text,
        )
        if not match:
            return False, "format: expected one line containing three integers"
        values = [int(x) for x in match.groups()]
        if any(value < 1 or value > 20 for value in values):
            return False, "range: A, B, and T must be between 1 and 20"
        return True, ""
    except Exception:
        return False, "format: malformed input"
