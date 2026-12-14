import re

def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    lines = input_text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    if not lines:
        return False, "format: missing header"

    lines = [line[:-1] if line.endswith("\r") else line for line in lines]

    def fields(line):
        text = line.strip(" \t")
        if not text or re.fullmatch(r"[+-]?[0-9]+(?:[ \t]+[+-]?[0-9]+)*", text) is None:
            return None
        return re.split(r"[ \t]+", text)

    header = fields(lines[0])
    if header is None or len(header) != 3:
        return False, "format: header must contain three integers"
    try:
        n, m, k = map(int, header)
    except (ValueError, OverflowError):
        return False, "range: header integer is out of range"

    if not (1 <= n <= 20 and 1 <= m <= 1000 and 1 <= k <= n):
        return False, "range: invalid n, m, or k"

    if len(lines) != m + 2:
        return False, "count: expected exactly m+1 army lines"

    maximum = (1 << n) - 1
    for i, line in enumerate(lines[1:], 1):
        row = fields(line)
        if row is None or len(row) != 1:
            return False, f"format: army line {i} must contain one integer"
        try:
            x = int(row[0])
        except (ValueError, OverflowError):
            return False, f"range: army value on line {i} is out of range"
        if not 1 <= x <= maximum:
            return False, f"range: army value on line {i} is out of range"

    return True, ""
