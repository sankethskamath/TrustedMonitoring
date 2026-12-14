def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"
    if text.endswith("\n"):
        text = text[:-1]

    lines = text.split("\n")
    if len(lines) != 4:
        return False, "count: expected exactly four lines"

    def parse_integer_line(line: str, expected: int):
        if any(ch not in "0123456789 \t" for ch in line):
            return None
        tokens = line.split()
        if len(tokens) != expected:
            return None
        return tokens

    def bounded_value(token: str, maximum: str):
        canonical = token.lstrip("0") or "0"
        if len(canonical) > len(maximum):
            return None
        if len(canonical) == len(maximum) and canonical > maximum:
            return None
        return int(canonical)

    first = parse_integer_line(lines[0], 2)
    if first is None:
        return False, "format: first line must contain two integers"
    second = parse_integer_line(lines[1], 2)
    if second is None:
        return False, "format: second line must contain two integers"

    coordinates = []
    for token in first + second:
        value = bounded_value(token, "1000000000")
        if value is None:
            return False, "range: coordinates must be between 0 and 1000000000"
        coordinates.append(value)

    if coordinates[0] == coordinates[2] and coordinates[1] == coordinates[3]:
        return False, "distinctness: initial and destination coordinates must differ"

    third = parse_integer_line(lines[2], 1)
    if third is None:
        return False, "format: third line must contain one integer"
    n = bounded_value(third[0], "100000")
    if n is None or n == 0:
        return False, "range: n must be between 1 and 100000"

    s = lines[3]
    if len(s) != n:
        return False, "count: string length must equal n"
    if any(ch not in "UDLR" for ch in s):
        return False, "alphabet: string may contain only U, D, L, and R"

    return True, ""
