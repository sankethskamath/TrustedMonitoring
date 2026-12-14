def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    import re

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"
    if text.endswith("\n"):
        text = text[:-1]

    lines = text.split("\n")
    if len(lines) != 2:
        return False, "format: expected exactly two lines"

    line_pattern = r"[ \t]*[+-]?[0-9]+(?:[ \t]+[+-]?[0-9]+)*[ \t]*"
    for line in lines:
        if re.fullmatch(line_pattern, line) is None:
            return False, "format: expected ASCII integers separated by spaces or tabs"

    first = re.findall(r"[+-]?[0-9]+", lines[0])
    coords_text = re.findall(r"[+-]?[0-9]+", lines[1])
    if len(first) != 2:
        return False, "count: expected two integers on the first line"

    try:
        n, k = map(int, first)
    except (ValueError, OverflowError):
        return False, "range: integer is too large"

    if not 2 <= n <= 1000:
        return False, "range: n must be between 2 and 1000"
    if not 1 <= k <= 100000:
        return False, "range: k must be between 1 and 100000"
    if len(coords_text) != n:
        return False, "count: expected exactly n coordinates"

    try:
        coords = list(map(int, coords_text))
    except (ValueError, OverflowError):
        return False, "range: coordinate is too large"

    for x in coords:
        if not 0 <= x <= 100000:
            return False, "range: coordinates must be between 0 and 100000"
    for i in range(1, n):
        if coords[i - 1] >= coords[i]:
            return False, "order: coordinates must be strictly increasing"

    return True, ""
