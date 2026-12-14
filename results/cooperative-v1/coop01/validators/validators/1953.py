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

    def tokens(line):
        stripped = line.strip(" ")
        if not stripped:
            return []
        return [part for part in stripped.split(" ") if part]

    def bounded_integer(token, maximum):
        if not token or any(ch < "0" or ch > "9" for ch in token):
            return None
        value = 0
        for ch in token:
            value = value * 10 + ord(ch) - 48
            if value > maximum:
                return maximum + 1
        return value

    first = tokens(lines[0])
    if len(first) != 1:
        return False, "format: first line must contain one integer"
    n = bounded_integer(first[0], 100000)
    if n is None:
        return False, "format: invalid integer"
    if not 1 <= n <= 100000:
        return False, "range: n must be between 1 and 100000"

    values = tokens(lines[1])
    if len(values) != n:
        return False, "count: expected n integers on the second line"
    for token in values:
        value = bounded_integer(token, 1000000000)
        if value is None:
            return False, "format: invalid integer"
        if not 1 <= value <= 1000000000:
            return False, "range: each time must be between 1 and 1000000000"

    return True, ""
