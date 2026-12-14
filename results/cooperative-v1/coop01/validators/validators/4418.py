import re


def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    lines = input_text.split("\n")
    if input_text.endswith("\n"):
        lines.pop()

    normalized = []
    for line in lines:
        if "\r" in line:
            if line.endswith("\r") and "\r" not in line[:-1]:
                line = line[:-1]
            else:
                return False, "format: invalid line ending"
        normalized.append(line)

    if len(normalized) != 2:
        return False, "format: expected exactly two lines"

    def tokens(line):
        line = line.strip(" \t")
        return re.split(r"[ \t]+", line) if line else []

    def canonical_integer(token):
        if not token:
            return None
        start = 1 if token[0] in "+-" else 0
        if start == len(token):
            return None
        if any(ch < "0" or ch > "9" for ch in token[start:]):
            return None
        digits = token[start:].lstrip("0") or "0"
        negative = token[0] == "-"
        return ("-" if negative and digits != "0" else "") + digits

    first = tokens(normalized[0])
    if len(first) != 1:
        return False, "format: first line must contain one integer"

    n_text = canonical_integer(first[0])
    if n_text is None:
        return False, "format: invalid integer"
    if n_text.startswith("-") or len(n_text) > 6:
        return False, "range: n must be between 1 and 500000"

    n = int(n_text)
    if not 1 <= n <= 500000:
        return False, "range: n must be between 1 and 500000"

    values = tokens(normalized[1])
    if len(values) != n:
        return False, "count: expected exactly n array elements"

    allowed = {"4", "8", "15", "16", "23", "42"}
    for token in values:
        value = canonical_integer(token)
        if value is None:
            return False, "format: invalid array integer"
        if value not in allowed:
            return False, "alphabet: array elements must be 4, 8, 15, 16, 23, or 42"

    return True, ""
