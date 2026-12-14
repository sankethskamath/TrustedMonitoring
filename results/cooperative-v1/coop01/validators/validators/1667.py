def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: unexpected carriage return"

    if text.endswith("\n"):
        text = text[:-1]
    lines = text.split("\n")
    if len(lines) != 2:
        return False, "format: expected exactly two lines"

    for line in lines:
        if any(ch not in " \t" and not ("0" <= ch <= "9") for ch in line):
            return False, "alphabet: expected ASCII decimal integers and whitespace"

    header = lines[0].split()
    if len(header) != 1:
        return False, "format: first line must contain one integer"

    def bounded_integer(token: str, maximum: int) -> int | None:
        digits = token.lstrip("0")
        if not digits:
            return 0
        limit = str(maximum)
        if len(digits) > len(limit) or (len(digits) == len(limit) and digits > limit):
            return None
        return int(digits)

    n = bounded_integer(header[0], 100000)
    if n is None or n < 1:
        return False, "range: n must be between 1 and 100000"

    values = lines[1].split()
    if len(values) != n:
        return False, "count: expected exactly n distances"

    seen = set()
    for token in values:
        value = bounded_integer(token, 1000000000)
        if value is None or value < 1:
            return False, "range: distances must be between 1 and 1000000000"
        if value in seen:
            return False, "distinctness: distances must be distinct"
        seen.add(value)

    return True, ""
