def validate(input_text: str) -> tuple[bool, str]:
    import re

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
        line = line.strip(" \t")
        return re.split(r"[ \t]+", line) if line else []

    first = tokens(lines[0])
    if len(first) != 1 or re.fullmatch(r"[0-9]+", first[0]) is None:
        return False, "format: first line must contain one ASCII integer"

    n = int(first[0])
    if not 1 <= n <= 200000:
        return False, "range: n must be between 1 and 200000"

    values = tokens(lines[1])
    if len(values) != n:
        return False, "count: expected exactly n array elements"
    for value in values:
        if re.fullmatch(r"[0-9]+", value) is None:
            return False, "format: array elements must be ASCII integers"
        a = int(value)
        if not 1 <= a <= n:
            return False, "range: array elements must be between 1 and n"

    return True, ""
