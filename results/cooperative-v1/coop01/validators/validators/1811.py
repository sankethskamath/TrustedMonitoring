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

    header, road = lines
    if not header.isascii():
        return False, "format: header must be ASCII"

    import re
    match = re.fullmatch(r"[ \t]*([+-]?[0-9]+)[ \t]+([+-]?[0-9]+)[ \t]*", header)
    if match is None:
        return False, "format: expected two integers"

    values = []
    for token in match.groups():
        digits = token.lstrip("+-").lstrip("0") or "0"
        if len(digits) > 6:
            return False, "range: n and k must not exceed 300000"
        value = int(digits)
        if token.startswith("-"):
            value = -value
        values.append(value)

    n, k = values
    if not 2 <= n <= 300000:
        return False, "range: n must be between 2 and 300000"
    if not 1 <= k <= 300000:
        return False, "range: k must be between 1 and 300000"

    if len(road) != n:
        return False, "format: road must contain exactly n characters"
    if not road.isascii() or any(char not in ".#" for char in road):
        return False, "alphabet: road may contain only '.' and '#'"
    if road[0] != "." or road[-1] != ".":
        return False, "promise: first and last sectors must be clear"

    return True, ""
