def validate(input_text: str) -> tuple[bool, str]:
    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: unexpected carriage return"

    if text.endswith("\n"):
        text = text[:-1]
    lines = text.split("\n")
    if len(lines) != 2:
        return False, "format: expected exactly two lines"

    import re

    integer_pattern = re.compile(r"[+-]?[0-9]+\Z")
    tokens = [re.findall(r"[^ \t]+", line) for line in lines]

    if len(tokens[0]) != 1 or not integer_pattern.fullmatch(tokens[0][0]):
        return False, "format: first line must contain one ASCII integer"
    try:
        n = int(tokens[0][0])
    except ValueError:
        return False, "range: n is outside the supported integer range"
    if not 1 <= n <= 100:
        return False, "range: n must be between 1 and 100"

    if len(tokens[1]) != n:
        return False, "count: expected exactly n apple weights"
    for token in tokens[1]:
        if not integer_pattern.fullmatch(token):
            return False, "format: apple weights must be ASCII integers"
        try:
            weight = int(token)
        except ValueError:
            return False, "alphabet: apple weights must be 100 or 200"
        if weight not in (100, 200):
            return False, "alphabet: apple weights must be 100 or 200"

    return True, ""
