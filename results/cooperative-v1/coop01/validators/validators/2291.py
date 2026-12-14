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

    def fields(line: str) -> list[str] | None:
        stripped = line.strip(" \t")
        if not stripped:
            return None
        return re.split(r"[ \t]+", stripped)

    first = fields(lines[0])
    second = fields(lines[1])
    if first is None or len(first) != 1 or second is None:
        return False, "format: invalid line fields"

    def parse_integer(token: str) -> int | None:
        if re.fullmatch(r"[+-]?[0-9]+", token) is None:
            return None
        digits = token.lstrip("+-").lstrip("0") or "0"
        sign = -1 if token.startswith("-") else 1
        if len(digits) > 10:
            return sign * 10**10
        return sign * int(digits)

    n = parse_integer(first[0])
    if n is None:
        return False, "format: invalid n"
    if not 1 <= n <= 100000:
        return False, "range: n must be between 1 and 100000"
    if len(second) != n:
        return False, "count: expected n array values"

    for token in second:
        value = parse_integer(token)
        if value is None:
            return False, "format: invalid array integer"
        if not 0 <= value <= 1073741823:
            return False, "range: array values must be between 0 and 2^30-1"

    return True, ""
