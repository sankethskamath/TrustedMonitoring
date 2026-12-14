import re


def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"

    lines = text.split("\n")
    if text.endswith("\n"):
        lines.pop()
    if not lines:
        return False, "format: missing input"

    def parse_bounded_decimal(token: str, limit: int) -> int | None:
        value = 0
        for char in token:
            digit = ord(char) - ord("0")
            if not 0 <= digit <= 9:
                return None
            value = value * 10 + digit
            if value > limit:
                return None
        return value

    first = re.fullmatch(r"[ \t]*([0-9]+)[ \t]*", lines[0])
    if first is None:
        return False, "format: first line must contain one integer"

    n = parse_bounded_decimal(first.group(1), 100000)
    if n is None or n < 1:
        return False, "range: n must be between 1 and 100000"

    if len(lines) != n + 1:
        return False, "count: expected exactly n rectangle lines"

    row_pattern = re.compile(r"[ \t]*([0-9]+)[ \t]+([0-9]+)[ \t]*")
    for i, line in enumerate(lines[1:], 1):
        match = row_pattern.fullmatch(line)
        if match is None:
            return False, f"format: rectangle line {i} must contain two integers"

        width = parse_bounded_decimal(match.group(1), 10**9)
        height = parse_bounded_decimal(match.group(2), 10**9)
        if width is None or height is None or width < 1 or height < 1:
            return False, f"range: rectangle dimensions on line {i} must be between 1 and 1000000000"

    return True, ""
