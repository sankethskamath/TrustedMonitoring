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

    if re.fullmatch(r"[ \t]*[0-9]+[ \t]*", lines[0]) is None:
        return False, "format: first line must contain a single integer"
    n = int(lines[0].strip())
    if not 5 <= n <= 10:
        return False, "range: n must be between 5 and 10"

    if re.fullmatch(r"[ \t]*[0-9]+(?:[ \t]+[0-9]+){%d}[ \t]*" % (n - 1), lines[1]) is None:
        return False, "count: second line must contain exactly n integers"

    values = [int(value) for value in re.split(r"[ \t]+", lines[1].strip())]
    if any(not 1 <= value <= 32 for value in values):
        return False, "range: each a_i must be between 1 and 32"

    return True, ""
