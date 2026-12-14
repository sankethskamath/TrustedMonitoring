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

    integer = r"[+-]?[0-9]+"
    if re.fullmatch(r"[ \t]*" + integer + r"[ \t]*", lines[0]) is None:
        return False, "format: first line must contain one integer"
    try:
        n = int(lines[0].strip())
    except ValueError:
        return False, "range: invalid city count"
    if not 2 <= n <= 10**5:
        return False, "range: city count must be between 2 and 100000"

    sequence_pattern = (
        r"[ \t]*" + integer + r"(?:[ \t]+" + integer + r")*[ \t]*"
    )
    if re.fullmatch(sequence_pattern, lines[1]) is None:
        return False, "format: invalid coordinate line"
    tokens = lines[1].split()
    if len(tokens) != n:
        return False, "count: expected exactly n coordinates"

    try:
        coordinates = [int(token) for token in tokens]
    except ValueError:
        return False, "range: invalid coordinate"

    if any(x < -10**9 or x > 10**9 for x in coordinates):
        return False, "range: coordinate outside [-1000000000, 1000000000]"
    if any(coordinates[i] >= coordinates[i + 1] for i in range(n - 1)):
        return False, "order: coordinates must be strictly ascending"

    return True, ""
