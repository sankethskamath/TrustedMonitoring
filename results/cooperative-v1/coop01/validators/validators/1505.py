import re

def validate(input_text: str) -> tuple[bool, str]:
    try:
        text = input_text
        if text.endswith("\r\n"):
            text = text[:-2]
        elif text.endswith("\n"):
            text = text[:-1]

        if "\n" in text or "\r" in text:
            return False, "format: expected exactly one line"

        if re.fullmatch(r"[ \t]*[+-]?[0-9]+(?:[ \t]+[+-]?[0-9]+){7}[ \t]*", text) is None:
            return False, "format: expected eight ASCII integers on one line"

        values = [int(token) for token in text.split()]
        px, py, vx, vy, a, b, c, d = values

        if any(value < -1000 or value > 1000 for value in (px, py, vx, vy)):
            return False, "range: point and vector coordinates must be between -1000 and 1000"
        if vx == 0 and vy == 0:
            return False, "promise: vector must be nonzero"
        if any(value < 1 or value > 1000 for value in (a, b, c, d)):
            return False, "range: a, b, c, and d must be between 1 and 1000"
        if a <= c:
            return False, "promise: a must be greater than c"

        return True, ""
    except Exception:
        return False, "format: malformed input"
