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

    import re

    integer = re.compile(r"[+-]?[0-9]+\Z")
    first = lines[0].strip(" \t")
    if not integer.fullmatch(first):
        return False, "format: first line must contain one integer"
    try:
        n = int(first)
    except ValueError:
        return False, "range: invalid n"
    if not 1 <= n <= 500_000:
        return False, "range: n must be between 1 and 500000"

    second = lines[1].strip(" \t")
    if not second:
        return False, "count: expected n integers on the second line"
    tokens = re.split(r"[ \t]+", second)
    if len(tokens) != n:
        return False, "count: second line must contain exactly n integers"

    for token in tokens:
        if not integer.fullmatch(token):
            return False, "format: invalid integer on second line"
        try:
            value = int(token)
        except ValueError:
            return False, "range: invalid slime value"
        if not -1_000_000_000 <= value <= 1_000_000_000:
            return False, "range: slime values must be between -1000000000 and 1000000000"

    return True, ""
