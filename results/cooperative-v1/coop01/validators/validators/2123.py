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

    integer = r"[+-]?[0-9]+"
    if not re.fullmatch(r"[ \t]*" + integer + r"[ \t]*", lines[0]):
        return False, "format: first line must contain one integer"

    try:
        n = int(lines[0].strip(" \t"))
    except ValueError:
        return False, "range: n is outside the supported integer range"

    if not 1 <= n <= 10**5:
        return False, "range: n must be between 1 and 100000"

    values_pattern = r"[ \t]*" + integer + r"(?:[ \t]+" + integer + r")*[ \t]*"
    if not re.fullmatch(values_pattern, lines[1]):
        return False, "format: second line must contain integers"

    tokens = re.findall(integer, lines[1])
    if len(tokens) != n:
        return False, "count: expected exactly n heights"

    for token in tokens:
        try:
            height = int(token)
        except ValueError:
            return False, "range: height is outside the supported integer range"
        if not 1 <= height <= 10**5:
            return False, "range: heights must be between 1 and 100000"

    return True, ""
