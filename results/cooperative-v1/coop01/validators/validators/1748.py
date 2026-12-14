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

    tokens_by_line = []
    for line in lines:
        if any(not (c in " \t" or "0" <= c <= "9") for c in line):
            return False, "format: expected ASCII integers and whitespace"
        tokens = line.split()
        if not tokens:
            return False, "format: empty line"
        tokens_by_line.append(tokens)

    if len(tokens_by_line[0]) != 1:
        return False, "format: first line must contain one integer"

    def bounded_value(token: str, maximum: int):
        canonical = token.lstrip("0") or "0"
        limit = str(maximum)
        if len(canonical) > len(limit) or (
            len(canonical) == len(limit) and canonical > limit
        ):
            return None
        return int(canonical)

    n = bounded_value(tokens_by_line[0][0], 100000)
    if n is None or n < 1:
        return False, "range: N must be between 1 and 100000"

    for label, tokens in (("V", tokens_by_line[1]), ("T", tokens_by_line[2])):
        if len(tokens) != n:
            return False, f"count: expected N integers on the {label} line"
        for token in tokens:
            value = bounded_value(token, 10**9)
            if value is None:
                return False, f"range: {label} values must be between 0 and 1000000000"

    return True, ""
