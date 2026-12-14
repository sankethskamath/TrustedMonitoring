def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: invalid line ending"
        if text.endswith("\n"):
            text = text[:-1]

        lines = text.split("\n")
        if len(lines) != 2:
            return False, "format: expected exactly two lines"

        integer = r"[+-]?[0-9]+"
        if re.fullmatch(r"[ \t]*" + integer + r"[ \t]*", lines[0]) is None:
            return False, "format: invalid n line"
        if re.fullmatch(
            r"[ \t]*" + integer + r"(?:[ \t]+" + integer + r")*[ \t]*",
            lines[1],
        ) is None:
            return False, "format: invalid rod lengths line"

        def bounded_int(token: str, upper: int):
            negative = token.startswith("-")
            digits = token[1:] if token[:1] in "+-" else token
            significant = digits.lstrip("0") or "0"
            if len(significant) > len(str(upper)):
                return None
            value = int(significant)
            if negative:
                value = -value
            return value

        n = bounded_int(lines[0].strip(), 100000)
        if n is None or not 3 <= n <= 100000:
            return False, "range: n must be between 3 and 100000"

        rods = lines[1].split()
        if len(rods) != n:
            return False, "count: expected exactly n rod lengths"

        lengths = []
        for token in rods:
            value = bounded_int(token, 10**9)
            if value is None or not 1 <= value <= 10**9:
                return False, "range: rod lengths must be between 1 and 1000000000"
            lengths.append(value)

        largest = max(lengths)
        if largest < sum(lengths) - largest:
            return False, "promise: the existing rods can form a nonzero-area polygon"

        return True, ""
    except Exception:
        return False, "format: malformed input"


import re
