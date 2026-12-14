def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"
    if text.endswith("\n"):
        text = text[:-1]

    lines = text.split("\n")
    if not lines or not lines[0]:
        return False, "format: missing mine count"

    import re

    integer = re.compile(r"[+-]?[0-9]+")
    count_match = re.fullmatch(r"[ \t]*([+-]?[0-9]+)[ \t]*", lines[0])
    if count_match is None:
        return False, "format: invalid mine count"

    n = int(count_match.group(1))
    if not 2 <= n <= 1000:
        return False, "range: mine count must be between 2 and 1000"
    if len(lines) != n + 1:
        return False, "count: expected exactly one coordinate line per mine"

    point_pattern = re.compile(
        r"[ \t]*([+-]?[0-9]+)[ \t]+([+-]?[0-9]+)[ \t]*"
    )
    points = set()
    for line_no, line in enumerate(lines[1:], start=2):
        match = point_pattern.fullmatch(line)
        if match is None:
            return False, f"format: invalid coordinate pair on line {line_no}"
        x, y = int(match.group(1)), int(match.group(2))
        if not (-10**9 <= x <= 10**9 and -10**9 <= y <= 10**9):
            return False, f"range: coordinate out of bounds on line {line_no}"
        point = (x, y)
        if point in points:
            return False, "distinctness: mine coordinates must be pairwise distinct"
        points.add(point)

    return True, ""
