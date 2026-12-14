import re


def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: unexpected carriage return"
        if text.endswith("\n"):
            text = text[:-1]

        lines = text.split("\n")
        if len(lines) != 2:
            return False, "format: expected exactly two lines"

        def tokens_on_line(line: str) -> list[str]:
            line = line.strip(" \t")
            return re.split(r"[ \t]+", line) if line else []

        def parse_integer(token: str):
            if re.fullmatch(r"[+-]?[0-9]+", token) is None:
                return None
            negative = token[0] == "-"
            digits = token[1:] if token[0] in "+-" else token
            value = 0
            for char in digits:
                value = min(1_000_001, value * 10 + ord(char) - ord("0"))
            return -value if negative else value

        first = tokens_on_line(lines[0])
        if len(first) != 1:
            return False, "format: first line must contain one integer"
        n = parse_integer(first[0])
        if n is None:
            return False, "format: invalid integer for n"
        if not 1 <= n <= 4000:
            return False, "range: n must be between 1 and 4000"

        values = tokens_on_line(lines[1])
        if len(values) != n:
            return False, "count: expected exactly n sequence values"

        for token in values:
            value = parse_integer(token)
            if value is None:
                return False, "format: invalid sequence integer"
            if not 1 <= value <= 1_000_000:
                return False, "range: sequence values must be between 1 and 1000000"

        return True, ""
    except Exception:
        return False, "format: malformed input"
