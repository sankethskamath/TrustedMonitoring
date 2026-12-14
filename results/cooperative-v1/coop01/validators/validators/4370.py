import re

def validate(input_text: str) -> tuple[bool, str]:
    try:
        match = re.fullmatch(
            r"[ \t]*([+-]?[0-9]+)[ \t]+([+-]?[0-9]+)[ \t]*(?:\r?\n)?",
            input_text,
        )
        if match is None:
            return False, "format: expected two ASCII integers on one line"
        a, b = map(int, match.groups())
        if not (1 <= a <= 16 and 1 <= b <= 16):
            return False, "range: A and B must be between 1 and 16"
        if a + b > 16:
            return False, "range: A+B must be at most 16"
        return True, ""
    except Exception:
        return False, "format: malformed input"
