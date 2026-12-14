import re


def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"

    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    if len(lines) != 2:
        return False, "format: expected exactly two lines"

    def tokens(line: str) -> list[str]:
        stripped = line.strip(" \t")
        return re.split(r"[ \t]+", stripped) if stripped else []

    first = tokens(lines[0])
    if len(first) != 2:
        return False, "count: first line must contain two integers"

    integer_pattern = re.compile(r"[+-]?[0-9]+")
    if any(integer_pattern.fullmatch(token) is None for token in first):
        return False, "format: invalid integer"

    def bounded_integer(token: str, cap: int = 101) -> int:
        sign = 1
        if token[0] in "+-":
            if token[0] == "-":
                sign = -1
            token = token[1:]
        value = 0
        for char in token:
            value = min(cap, value * 10 + ord(char) - ord("0"))
        return sign * value

    n, k = (bounded_integer(token) for token in first)
    if not (1 <= k <= n <= 100):
        return False, "range: require 1 <= k <= n <= 100"
    if n % k != 0:
        return False, "promise: n must be divisible by k"

    sequence = tokens(lines[1])
    if len(sequence) != n:
        return False, "count: sequence must contain exactly n elements"
    for token in sequence:
        if integer_pattern.fullmatch(token) is None:
            return False, "format: invalid array element"
        if bounded_integer(token, 3) not in (1, 2):
            return False, "range: array elements must be 1 or 2"

    return True, ""
