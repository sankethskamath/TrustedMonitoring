import re

def validate(input_text: str) -> tuple[bool, str]:
    def fail(reason: str) -> tuple[bool, str]:
        return False, reason

    if not isinstance(input_text, str):
        return fail("format: input must be text")

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return fail("format: invalid line ending")
    if text.endswith("\n"):
        text = text[:-1]

    lines = text.split("\n")
    if len(lines) != 2:
        return fail("format: expected exactly two lines")

    def tokens(line: str) -> list[str]:
        stripped = line.strip(" \t")
        return re.split(r"[ \t]+", stripped) if stripped else []

    def parse_integer(token: str):
        if not token:
            return None
        sign = 1
        digits = token
        if token[0] in "+-":
            if token[0] == "-":
                sign = -1
            digits = token[1:]
        if not digits or any(c < "0" or c > "9" for c in digits):
            return None
        significant = digits.lstrip("0") or "0"
        if len(significant) > 4:
            return sign * 10000
        return sign * int(significant)

    first = tokens(lines[0])
    if len(first) != 1:
        return fail("format: first line must contain one integer")
    n = parse_integer(first[0])
    if n is None:
        return fail("format: invalid integer on first line")
    if not 1 <= n <= 5000:
        return fail("range: n must be between 1 and 5000")

    values = tokens(lines[1])
    if len(values) != n:
        return fail("count: second line must contain exactly n integers")
    for token in values:
        value = parse_integer(token)
        if value is None:
            return fail("format: invalid request count")
        if not 0 <= value <= 5000:
            return fail("range: request counts must be between 0 and 5000")

    return True, ""
