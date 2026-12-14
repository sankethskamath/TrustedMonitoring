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
    if not lines or re.fullmatch(r"[ \t]*[0-9]+[ \t]*", lines[0]) is None:
        return False, "format: expected n on the first line"

    n = int(lines[0].strip())
    if not 1 <= n <= 10**5:
        return False, "range: n must be between 1 and 100000"
    if len(lines) != n + 1:
        return False, "count: expected exactly n point lines"

    point_pattern = re.compile(r"[ \t]*([0-9]+)[ \t]+([0-9]+)[ \t]*")
    for i, line in enumerate(lines[1:], 1):
        match = point_pattern.fullmatch(line)
        if match is None:
            return False, f"format: malformed point line {i}"
        x, y = map(int, match.groups())
        if not (1 <= x <= 10**9 and 1 <= y <= 10**9):
            return False, f"range: coordinates on point line {i} must be between 1 and 1000000000"

    return True, ""
