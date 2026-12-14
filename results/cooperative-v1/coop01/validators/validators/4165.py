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

    tokens_by_line = []
    for line in lines:
        if any(ch not in "0123456789 \t" for ch in line):
            return False, "format: expected ASCII decimal integers"
        tokens = line.split()
        if not tokens:
            return False, "format: empty line"
        tokens_by_line.append(tokens)

    if len(tokens_by_line[0]) != 1:
        return False, "count: expected one value for N"

    def bounded_decimal(token: str, upper: int) -> int | None:
        normalized = token.lstrip("0") or "0"
        if len(normalized) > len(str(upper)):
            return None
        value = int(normalized)
        return value if value <= upper else None

    n = bounded_decimal(tokens_by_line[0][0], 10)
    if n is None or n < 3:
        return False, "range: N must be from 3 to 10"

    sides = tokens_by_line[1]
    if len(sides) != n:
        return False, "count: expected exactly N side lengths"

    for token in sides:
        length = bounded_decimal(token, 100)
        if length is None or length < 1:
            return False, "range: side lengths must be from 1 to 100"

    return True, ""
