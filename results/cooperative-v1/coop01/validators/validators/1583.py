import re

def validate(input_text: str) -> tuple[bool, str]:
    try:
        match = re.fullmatch(
            r"[ \t]*([+-]?[0-9]+)[ \t]+([+-]?[0-9]+)[ \t]+([+-]?[0-9]+)[ \t]*(?:\r?\n)?",
            input_text,
        )
        if match is None:
            return False, "format: expected a b x on one line"

        a, b, x = map(int, match.groups())
        if not 1 <= a <= 100:
            return False, "range: a must be between 1 and 100"
        if not 1 <= b <= 100:
            return False, "range: b must be between 1 and 100"
        if not 1 <= x <= a * a * b:
            return False, "range: x must be between 1 and a^2*b"
        return True, ""
    except Exception:
        return False, "format: malformed input"
