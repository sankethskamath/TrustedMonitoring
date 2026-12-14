import re


def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"
    if text.endswith("\n"):
        text = text[:-1]

    lines = text.split("\n")
    if len(lines) != 3:
        return False, "format: expected exactly three lines"

    def parse_line(line):
        line = line.strip(" \t")
        if not line or re.fullmatch(r"[0-9]+(?:[ \t]+[0-9]+)*", line) is None:
            return None
        return line.split()

    def bounded_integer(token, maximum):
        significant = token.lstrip("0") or "0"
        limit = str(maximum)
        if len(significant) > len(limit) or (
            len(significant) == len(limit) and significant > limit
        ):
            return None
        return int(significant)

    first = parse_line(lines[0])
    if first is None or len(first) != 1:
        return False, "format: first line must contain one integer"

    n = bounded_integer(first[0], 100000)
    if n is None or n < 1:
        return False, "range: n must be between 1 and 100000"

    for line in lines[1:]:
        tokens = parse_line(line)
        if tokens is None:
            return False, "format: expected a line of integers"
        if len(tokens) != n:
            return False, "count: each array must contain n integers"

        for token in tokens:
            value = bounded_integer(token, 1000000)
            if value is None or value < 1:
                return False, "range: array values must be between 1 and 1000000"

    return True, ""
