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
    if len(lines) != 2:
        return False, "format: expected exactly two lines"

    def fields(line: str) -> list[str]:
        line = line.strip(" \t")
        return re.split(r"[ \t]+", line) if line else []

    def is_ascii_integer(token: str) -> bool:
        return bool(token) and all("0" <= char <= "9" for char in token)

    def parse_bounded(token: str, ceiling: int) -> int:
        value = 0
        for char in token:
            value = value * 10 + ord(char) - ord("0")
            if value > ceiling:
                return ceiling + 1
        return value

    first = fields(lines[0])
    if len(first) != 1 or not is_ascii_integer(first[0]):
        return False, "format: first line must contain one ASCII integer"

    n = parse_bounded(first[0], 100000)
    if not 3 <= n <= 100000:
        return False, "range: n must be between 3 and 100000"

    values = fields(lines[1])
    if len(values) != n:
        return False, "count: expected exactly n array elements"

    for token in values:
        if not is_ascii_integer(token):
            return False, "format: array elements must be ASCII integers"
        value = parse_bounded(token, 10**9)
        if not 1 <= value <= 10**9:
            return False, "range: array elements must be between 1 and 1000000000"

    return True, ""
