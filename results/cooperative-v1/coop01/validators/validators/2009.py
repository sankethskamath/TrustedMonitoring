def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    try:
        input_text.encode("ascii")
    except (UnicodeEncodeError, AttributeError):
        return False, "format: input must contain only ASCII characters"

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"
    if text.endswith("\n"):
        text = text[:-1]
    lines = text.split("\n")

    def tokens(line: str, count: int):
        import re

        if not re.fullmatch(r"[ \t]*[+-]?[0-9]+(?:[ \t]+[+-]?[0-9]+){0," + str(count - 1) + r"}[ \t]*", line):
            return None
        parts = line.split()
        if len(parts) != count:
            return None
        values = []
        for part in parts:
            sign = -1 if part.startswith("-") else 1
            digits = part.lstrip("+-").lstrip("0") or "0"
            if len(digits) > 18:
                values.append(sign * 10**19)
            else:
                values.append(sign * int(digits))
        return values

    if not lines or (header := tokens(lines[0], 1)) is None:
        return False, "format: expected one integer on the first line"
    n = header[0]
    if not 1 <= n <= 50:
        return False, "range: n must be between 1 and 50"

    if len(lines) != n + 3:
        return False, "count: expected exactly n grid rows after the coordinate lines"

    start = tokens(lines[1], 2)
    goal = tokens(lines[2], 2)
    if start is None or goal is None:
        return False, "format: each coordinate line must contain exactly two integers"

    for r, c in (start, goal):
        if not (1 <= r <= n and 1 <= c <= n):
            return False, "range: coordinates must lie within the grid"

    grid = lines[3:]
    for row in grid:
        if len(row) != n:
            return False, "format: each grid row must contain exactly n characters"
        if any(ch not in "01" for ch in row):
            return False, "alphabet: grid rows may contain only 0 and 1"

    for r, c in (start, goal):
        if grid[r - 1][c - 1] != "0":
            return False, "promise: both specified cells must be land"

    return True, ""
