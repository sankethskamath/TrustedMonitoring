def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"
    if not text.isascii():
        return False, "format: non-ASCII character"

    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    if len(lines) != 2:
        return False, "format: expected exactly two lines"

    first = lines[0].strip(" \t").split()
    if len(first) != 2 or any(not token or any(c not in "0123456789" for c in token) for token in first):
        return False, "format: first line must contain two decimal integers"

    second = lines[1].strip(" \t")
    if not second or any(c not in "0123456789" for c in second):
        return False, "format: second line must contain a decimal integer"

    values = []
    for token in first:
        normalized = token.lstrip("0") or "0"
        if len(normalized) > 6:
            return False, "range: n and k are out of range"
        values.append(int(normalized))
    n, k = values

    if not 1 <= n <= 200000:
        return False, "range: n must be between 1 and 200000"
    if not 0 <= k <= n:
        return False, "range: k must be between 0 and n"
    if len(second) != n:
        return False, "count: S must contain exactly n digits"
    if n > 1 and second[0] == "0":
        return False, "promise: S must not have leading zeroes"

    return True, ""
