def validate(input_text: str) -> tuple[bool, str]:
    import re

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

    def parse_line(line):
        stripped = line.strip(" \t")
        if not stripped:
            return None
        tokens = re.split(r"[ \t]+", stripped)
        if any(re.fullmatch(r"[+-]?[0-9]+", token) is None for token in tokens):
            return None
        return [int(token) for token in tokens]

    first = parse_line(lines[0])
    second = parse_line(lines[1])
    if first is None or second is None:
        return False, "format: expected ASCII integer tokens"
    if len(first) != 3:
        return False, "count: first line must contain three integers"

    n, m, k = first
    if not (1 <= k <= n <= 200_000 and 1 <= m <= 1_000_000):
        return False, "range: n, m, or k is outside its allowed bounds"
    if len(second) != n:
        return False, "count: expected exactly n alarm times"
    if any(not 1 <= a <= 1_000_000 for a in second):
        return False, "range: alarm times must be between 1 and 1000000"
    if len(set(second)) != n:
        return False, "distinctness: alarm times must be distinct"

    return True, ""
