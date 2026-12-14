import re

def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    parts = input_text.split("\n")
    if parts and parts[-1] == "":
        parts.pop()

    lines = []
    for line in parts:
        if line.endswith("\r"):
            line = line[:-1]
        if "\r" in line:
            return False, "format: invalid line ending"
        lines.append(line)

    if len(lines) != 2:
        return False, "format: expected exactly two lines"

    pattern = re.compile(r"[ \t]*([0-9]+(?:[ \t]+[0-9]+)*)[ \t]*")
    parsed = []
    for line in lines:
        match = pattern.fullmatch(line)
        if match is None:
            return False, "format: expected space-separated ASCII integers"
        parsed.append([int(token) for token in match.group(1).split()])

    if len(parsed[0]) != 3:
        return False, "count: first line must contain exactly three integers"
    n, m, w = parsed[0]

    if not (1 <= w <= n <= 100000):
        return False, "range: require 1 <= w <= n <= 100000"
    if not (1 <= m <= 100000):
        return False, "range: m must be between 1 and 100000"

    if len(parsed[1]) != n:
        return False, "count: second line must contain exactly n heights"
    if any(not (1 <= height <= 10**9) for height in parsed[1]):
        return False, "range: heights must be between 1 and 1000000000"

    return True, ""
