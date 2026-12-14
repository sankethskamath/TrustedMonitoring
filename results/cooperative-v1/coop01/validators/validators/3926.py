import re

def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    lines = input_text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    lines = [line[:-1] if line.endswith("\r") else line for line in lines]

    if len(lines) < 3:
        return False, "format: expected three header lines"

    pair_pattern = r"[ \t]*[0-9]+[ \t]+[0-9]+[ \t]*"
    values = []
    for i in range(3):
        if re.fullmatch(pair_pattern, lines[i]) is None:
            return False, f"format: malformed header line {i + 1}"
        values.append([int(part) for part in re.split(r"[ \t]+", lines[i].strip())])

    n, m = values[0]
    r, c = values[1]
    x, y = values[2]

    if not (1 <= n <= 2000 and 1 <= m <= 2000):
        return False, "range: n and m must be between 1 and 2000"
    if not (1 <= r <= n and 1 <= c <= m):
        return False, "range: starting coordinates are outside the labyrinth"
    if not (0 <= x <= 10**9 and 0 <= y <= 10**9):
        return False, "range: movement limits must be between 0 and 10^9"
    if len(lines) != n + 3:
        return False, "count: expected exactly n labyrinth rows"

    for i, row in enumerate(lines[3:]):
        if len(row) != m:
            return False, f"format: labyrinth row {i + 1} must have length m"
        if any(ch not in ".*" for ch in row):
            return False, f"alphabet: invalid character in labyrinth row {i + 1}"

    if lines[2 + r][c - 1] != ".":
        return False, "promise: starting cell must be free"

    return True, ""
