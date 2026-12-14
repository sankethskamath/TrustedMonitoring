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

        def tokens(line):
            line = line.strip(" \t")
            return [] if not line else __import__("re").split(r"[ \t]+", line)

        first = tokens(lines[0])
        if len(first) != 1:
            return False, "format: first line must contain one integer"

        def parse_integer(token):
            import re
            if re.fullmatch(r"[+-]?[0-9]+", token) is None:
                return None
            digits = token.lstrip("+-").lstrip("0") or "0"
            sign = -1 if token.startswith("-") else 1
            return sign * int(digits)

        n = parse_integer(first[0])
        if n is None:
            return False, "format: invalid integer"
        if not 1 <= n <= 10**5:
            return False, "range: n must be between 1 and 100000"

        values = tokens(lines[1])
        if len(values) != n:
            return False, "count: expected exactly n integers"

        for token in values:
            value = parse_integer(token)
            if value is None:
                return False, "format: invalid integer"
            if not 1 <= value <= 10**9:
                return False, "range: each a_i must be between 1 and 1000000000"

        return True, ""
    except Exception:
        return False, "format: malformed input"
