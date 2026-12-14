def validate(input_text: str) -> tuple[bool, str]:
    import re

    if not isinstance(input_text, str):
        return False, "format: input must be text"

    lines = input_text.split("\n")
    if lines[-1] == "":
        lines.pop()  # Allow one ordinary trailing newline.

    normalized = []
    for line in lines:
        if line.endswith("\r"):
            line = line[:-1]  # Allow CRLF line endings.
        if "\r" in line:
            return False, "format: invalid line ending"
        normalized.append(line)

    if len(normalized) != 2:
        return False, "format: expected exactly two lines"

    int_pattern = re.compile(r"[+-]?[0-9]+")
    first = normalized[0].strip(" \t")
    if not int_pattern.fullmatch(first):
        return False, "format: first line must contain one integer"

    try:
        n = int(first)
    except ValueError:
        return False, "range: invalid n"

    if not 1 <= n <= 10**5:
        return False, "range: n must be between 1 and 100000"

    tokens = re.findall(r"[^ \t]+", normalized[1])
    if len(tokens) != n:
        return False, "count: expected exactly n permutation elements"

    seen = bytearray(n)
    for token in tokens:
        if not int_pattern.fullmatch(token):
            return False, "format: permutation elements must be integers"
        try:
            value = int(token)
        except ValueError:
            return False, "range: invalid permutation element"
        if not 0 <= value < n:
            return False, "range: permutation element outside 0..n-1"
        if seen[value]:
            return False, "distinctness: duplicate permutation element"
        seen[value] = 1

    return True, ""
