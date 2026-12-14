def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"

    if text.endswith("\n"):
        text = text[:-1]

    lines = text.split("\n")
    if len(lines) != 2:
        return False, "format: expected exactly two lines"

    for line in lines:
        if not line or any(ch not in " \t0123456789" for ch in line):
            return False, "format: expected ASCII integers separated by spaces or tabs"
        fields = line.split()
        if not fields or any(not field.isascii() or not field.isdigit() for field in fields):
            return False, "format: expected ASCII integers"

    first = lines[0].split()
    if len(first) != 2:
        return False, "count: first line must contain exactly two integers"

    n, k = map(int, first)
    if not (1 <= n <= 200 and 1 <= k <= 200):
        return False, "range: n and k must be between 1 and 200"

    ids = lines[1].split()
    if len(ids) != n:
        return False, "count: second line must contain exactly n IDs"

    for field in ids:
        value = int(field)
        if not 1 <= value <= 10**9:
            return False, "range: each ID must be between 1 and 10^9"

    return True, ""
