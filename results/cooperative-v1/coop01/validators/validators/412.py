import re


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

        def tokens(line: str):
            line = line.strip(" \t")
            return re.split(r"[ \t]+", line) if line else []

        first = tokens(lines[0])
        if len(first) != 1 or re.fullmatch(r"[+-]?[0-9]+", first[0]) is None:
            return False, "format: first line must contain one integer"

        def bounded_integer(token: str, maximum: int):
            if re.fullmatch(r"[+-]?[0-9]+", token) is None:
                return None
            negative = token.startswith("-")
            digits = token.lstrip("+-").lstrip("0") or "0"
            limit = str(maximum)
            if (negative and digits != "0") or len(digits) > len(limit) or (
                len(digits) == len(limit) and digits > limit
            ):
                return None
            return int(digits)

        n = bounded_integer(first[0], 100)
        if n is None or n < 1:
            return False, "range: n must be between 1 and 100"

        values = tokens(lines[1])
        if len(values) != n:
            return False, "count: expected exactly n sequence values"

        for token in values:
            value = bounded_integer(token, 10**9)
            if value is None or value < 1:
                return False, "range: sequence values must be between 1 and 10^9"

        return True, ""
    except Exception:
        return False, "format: malformed input"
