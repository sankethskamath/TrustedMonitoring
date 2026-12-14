def validate(input_text: str) -> tuple[bool, str]:
    import re

    try:
        if not isinstance(input_text, str) or not input_text:
            return False, "format: expected two input lines"
        if any(ord(ch) > 127 for ch in input_text):
            return False, "format: input must be ASCII"
        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: invalid line ending"

        lines = text.split("\n")
        if lines[-1] == "":
            lines.pop()
        if len(lines) != 2:
            return False, "format: expected exactly two input lines"

        integer = r"[+-]?[0-9]+"
        if re.fullmatch(r"[ \t]*" + integer + r"[ \t]*", lines[0]) is None:
            return False, "format: invalid n line"
        if re.fullmatch(
            r"[ \t]*" + integer + r"(?:[ \t]+" + integer + r")*[ \t]*",
            lines[1],
        ) is None:
            return False, "format: invalid destination line"

        def bounded_value(token: str, low: int, high: int):
            negative = token.startswith("-")
            digits = token[1:] if token[:1] in "+-" else token
            magnitude = digits.lstrip("0") or "0"
            if negative:
                return None
            limit = str(high)
            if len(magnitude) > len(limit) or (
                len(magnitude) == len(limit) and magnitude > limit
            ):
                return None
            value = int(magnitude)
            return value if low <= value <= high else None

        n = bounded_value(lines[0].strip(" \t"), 2, 100000)
        if n is None:
            return False, "range: n must be between 2 and 100000"

        tokens = lines[1].split()
        if len(tokens) != n:
            return False, "count: expected exactly n destinations"

        seen = set()
        for token in tokens:
            value = bounded_value(token, 1, 10_000_000)
            if value is None:
                return False, "range: destinations must be between 1 and 10000000"
            if value in seen:
                return False, "distinctness: destinations must be distinct"
            seen.add(value)

        return True, ""
    except Exception:
        return False, "format: malformed input"
