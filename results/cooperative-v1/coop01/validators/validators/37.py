import re

def validate(input_text: str) -> tuple[bool, str]:
    try:
        match = re.fullmatch(
            r"[ \t]*([0-9]+)[ \t]+([0-9]+)[ \t]+([0-9]+)[ \t]*(?:\r?\n)?",
            input_text,
        )
        if not match:
            return False, "format: expected three integers on one line"
        a, b, c = map(int, match.groups())
        if not (1 <= a <= 100 and 1 <= b <= 100 and 1 <= c <= 10000):
            return False, "range: integer outside specified bounds"
        return True, ""
    except Exception:
        return False, "format: malformed input"
