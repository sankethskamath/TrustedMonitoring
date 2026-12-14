import re


def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        text = input_text.replace("\r\n", "\n")
        if text.endswith("\n"):
            text = text[:-1]
        lines = text.split("\n")
        if len(lines) != 3:
            return False, "format: expected exactly three lines"

        token_line = re.compile(r"[ \t]*[+-]?[0-9]+(?:[ \t]+[+-]?[0-9]+)*[ \t]*")

        def tokens(line):
            if not token_line.fullmatch(line):
                return None
            return re.split(r"[ \t]+", line.strip(" \t"))

        def integer(token):
            sign = -1 if token.startswith("-") else 1
            digits = token.lstrip("+-").lstrip("0")
            if not digits:
                return 0
            if len(digits) > 5:
                return sign * 1001
            return sign * int(digits)

        first = tokens(lines[0])
        if first is None:
            return False, "format: invalid first line"
        if len(first) != 2:
            return False, "count: first line must contain two integers"

        n, s = map(integer, first)
        if not (2 <= s <= n <= 1000):
            return False, "range: require 2 <= s <= n <= 1000"

        arrays = []
        for line in lines[1:]:
            row = tokens(line)
            if row is None:
                return False, "format: invalid station line"
            if len(row) != n:
                return False, "count: each station line must contain n integers"
            values = [integer(token) for token in row]
            if any(value not in (0, 1) for value in values):
                return False, "alphabet: station values must be 0 or 1"
            arrays.append(values)

        return True, ""
    except Exception:
        return False, "format: malformed input"
