def validate(input_text: str) -> tuple[bool, str]:
    import re

    try:
        text = input_text.replace("\r\n", "\n").replace("\r", "\n")
        if text.endswith("\n"):
            text = text[:-1]
        lines = text.split("\n")
        if len(lines) != 3:
            return False, "count: expected exactly three input lines"

        values = []
        pattern = re.compile(r"[ \t]*([+-]?[0-9]+)[ \t]+([+-]?[0-9]+)[ \t]*")
        for line in lines:
            match = pattern.fullmatch(line)
            if match is None:
                return False, "format: each line must contain exactly two ASCII integers"
            values.extend((int(match.group(1)), int(match.group(2))))

        w, h, u1, d1, u2, d2 = values
        if not 0 <= w <= 100 or not 1 <= h <= 100:
            return False, "range: initial weight or height is out of bounds"
        if not 0 <= u1 <= 100 or not 1 <= d1 <= h:
            return False, "range: first stone weight or height is out of bounds"
        if not 0 <= u2 <= 100 or not 1 <= d2 <= h:
            return False, "range: second stone weight or height is out of bounds"
        if d1 == d2:
            return False, "distinctness: stone heights must differ"

        return True, ""
    except Exception:
        return False, "format: malformed input"
