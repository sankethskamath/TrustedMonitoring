def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"
    if text.endswith("\n"):
        text = text[:-1]

    lines = text.split("\n")
    if len(lines) != 3:
        return False, "format: expected exactly three lines"

    def tokens(line):
        if any(
            not ("0" <= ch <= "9" or ch in "+- \t")
            for ch in line
        ):
            return None
        stripped = line.strip(" \t")
        if not stripped:
            return []
        return re.split(r"[ \t]+", stripped)

    import re

    parsed = [tokens(line) for line in lines]
    if any(row is None for row in parsed):
        return False, "format: invalid character"
    if any(not row for row in parsed):
        return False, "format: empty line"
    if len(parsed[0]) != 2:
        return False, "format: first line must contain two integers"

    def integer(token):
        if not re.fullmatch(r"[+-]?[0-9]+", token):
            return None
        try:
            return int(token)
        except ValueError:
            return None

    header = [integer(token) for token in parsed[0]]
    if any(value is None for value in header):
        return False, "format: invalid integer"
    n, m = header
    if not (1 <= n <= 200000 and 1 <= m <= n):
        return False, "range: n or m is outside its allowed range"

    if len(parsed[1]) != n:
        return False, "count: second line must contain n colors"
    if len(parsed[2]) != m:
        return False, "count: third line must contain m counts"

    colors = [integer(token) for token in parsed[1]]
    if any(value is None for value in colors):
        return False, "format: invalid color integer"
    if any(not 1 <= color <= m for color in colors):
        return False, "range: color must be between 1 and m"

    counts = [integer(token) for token in parsed[2]]
    if any(value is None for value in counts):
        return False, "format: invalid count integer"
    if any(count < 0 for count in counts):
        return False, "range: desired counts must be nonnegative"
    total = sum(counts)
    if not 1 <= total <= n:
        return False, "range: sum of desired counts must be between 1 and n"

    return True, ""
