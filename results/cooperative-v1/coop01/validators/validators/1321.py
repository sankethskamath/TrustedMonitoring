import re

def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    lines = input_text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    lines = [line[:-1] if line.endswith("\r") else line for line in lines]

    if not lines or re.fullmatch(r"[ \t]*[0-9]+[ \t]*", lines[0]) is None:
        return False, "format: expected integer n on the first line"

    n = int(lines[0].strip())
    if not 2 <= n <= 200_000:
        return False, "range: n must be between 2 and 200000"
    if len(lines) != n + 1:
        return False, "count: expected exactly n friend lines"

    pair_pattern = re.compile(r"[ \t]*([0-9]+)[ \t]+([0-9]+)[ \t]*")
    for i, line in enumerate(lines[1:], 1):
        match = pair_pattern.fullmatch(line)
        if match is None:
            return False, f"format: friend line {i} must contain exactly two integers"
        w, h = map(int, match.groups())
        if not 1 <= w <= 10:
            return False, f"range: width on friend line {i} must be between 1 and 10"
        if not 1 <= h <= 1000:
            return False, f"range: height on friend line {i} must be between 1 and 1000"

    return True, ""
