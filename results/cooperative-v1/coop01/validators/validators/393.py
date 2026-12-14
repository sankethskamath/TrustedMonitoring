def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    lines = input_text.split("\n")
    if input_text.endswith("\n"):
        lines.pop()
    if len(lines) != 2:
        return False, "format: expected exactly two lines"

    first, seating = lines
    if first.endswith("\r"):
        first = first[:-1]
    if seating.endswith("\r"):
        seating = seating[:-1]

    import re

    match = re.fullmatch(r"[ \t]*([0-9]+)[ \t]*", first)
    if match is None:
        return False, "format: expected one ASCII integer on the first line"

    digits = match.group(1).lstrip("0")
    if not digits:
        return False, "range: n must be between 1 and 1000"
    if len(digits) > 4:
        return False, "range: n must be between 1 and 1000"
    n = int(digits)
    if not 1 <= n <= 1000:
        return False, "range: n must be between 1 and 1000"

    if re.fullmatch(r"[01]+", seating) is None:
        return False, "alphabet: seating must contain only 0 and 1"
    if len(seating) != n:
        return False, "count: seating length must equal n"

    return True, ""
