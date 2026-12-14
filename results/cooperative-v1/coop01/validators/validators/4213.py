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

    def tokens(line: str) -> list[str]:
        stripped = line.strip(" \t")
        return stripped.split() if stripped else []

    first = tokens(lines[0])
    if len(first) != 1:
        return False, "format: first line must contain exactly one integer"
    if not first[0].isascii() or not first[0].isdigit():
        return False, "format: N must be an ASCII integer"
    try:
        n = int(first[0])
    except ValueError:
        return False, "range: N is out of range"
    if not 2 <= n <= 100:
        return False, "range: N must be between 2 and 100"

    values = tokens(lines[1])
    if len(values) != n:
        return False, "count: expected exactly N values"

    for token in values:
        if not token.isascii() or not token.isdigit():
            return False, "format: values must be ASCII integers"
        try:
            value = int(token)
        except ValueError:
            return False, "range: value is out of range"
        if not 1 <= value <= 10**9:
            return False, "range: values must be between 1 and 1000000000"

    return True, ""
