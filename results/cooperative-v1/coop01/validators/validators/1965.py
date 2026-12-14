def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"
    if text.endswith("\n"):
        text = text[:-1]
    lines = text.split("\n")

    def tokens(line: str) -> list[str]:
        stripped = line.strip(" \t")
        if not stripped:
            return []
        return re.split(r"[ \t]+", stripped)

    def parse_integer(token: str):
        if re.fullmatch(r"-?[0-9]+", token) is None:
            return None
        negative = token.startswith("-")
        digits = token[1:] if negative else token
        digits = digits.lstrip("0") or "0"
        if len(digits) > 10:
            return -10**10 if negative else 10**10
        value = int(digits)
        return -value if negative else value

    if not lines:
        return False, "format: missing input"
    first = tokens(lines[0])
    if len(first) != 1:
        return False, "format: first line must contain one integer"
    t = parse_integer(first[0])
    if t is None:
        return False, "format: invalid integer"
    if not 1 <= t <= 100:
        return False, "range: test-case count must be between 1 and 100"
    if len(lines) != 1 + 2 * t:
        return False, "count: expected exactly two lines per test case"

    for case in range(t):
        header = tokens(lines[1 + 2 * case])
        if len(header) != 2:
            return False, "format: each test-case header must contain two integers"
        n = parse_integer(header[0])
        x = parse_integer(header[1])
        if n is None or x is None:
            return False, "format: invalid integer"
        if not 2 <= n <= 1000:
            return False, "range: n must be between 2 and 1000"
        if not -4000 <= x <= 4000:
            return False, "range: x must be between -4000 and 4000"

        ratings = tokens(lines[2 + 2 * case])
        if len(ratings) != n:
            return False, "count: rating line must contain exactly n integers"
        for token in ratings:
            rating = parse_integer(token)
            if rating is None:
                return False, "format: invalid integer"
            if not -4000 <= rating <= 4000:
                return False, "range: ratings must be between -4000 and 4000"

    return True, ""


import re
