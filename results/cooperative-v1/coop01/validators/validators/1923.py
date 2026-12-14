def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"

    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    if len(lines) != 2:
        return False, "format: expected exactly two lines"

    import re

    if re.fullmatch(r"[0-9]+", lines[0]) is None:
        return False, "format: N must be an ASCII integer"
    n = int(lines[0])
    if not 1 <= n <= 100:
        return False, "range: N must be between 1 and 100"

    if re.fullmatch(r"[0-9]+(?:[ \t]+[0-9]+)*", lines[1]) is None:
        return False, "format: invalid skewer lengths line"
    values = re.split(r"[ \t]+", lines[1])
    if len(values) != 2 * n:
        return False, "count: expected exactly 2N skewer lengths"
    for value in values:
        length = int(value)
        if not 1 <= length <= 100:
            return False, "range: skewer lengths must be between 1 and 100"

    return True, ""
