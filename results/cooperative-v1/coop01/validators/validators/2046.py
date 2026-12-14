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
    if re.fullmatch(r"[ \t]*" + integer + r"[ \t]*", lines[0]) is None:
        return False, "format: first line must contain one integer"

    token = lines[0].strip(" \t")
    digits = token.lstrip("+-").lstrip("0")
    if len(digits) > 6:
        return False, "range: n must be between 1 and 100000"
    n = int(digits or "0")
    if token.startswith("-") or not 1 <= n <= 100000:
        return False, "range: n must be between 1 and 100000"

    if re.fullmatch(
        r"[ \t]*" + integer + r"(?:[ \t]+" + integer + r")*[ \t]*",
        lines[1],
    ) is None:
        return False, "format: second line must contain integers"

    values = lines[1].split()
    if len(values) != n:
        return False, "count: expected exactly n snack sizes"

    seen = set()
    for value in values:
        digits = value.lstrip("+-").lstrip("0")
        if len(digits) > len(str(n)):
            return False, "range: snack sizes must be between 1 and n"
        size = int(digits or "0")
        if value.startswith("-") or not 1 <= size <= n:
            return False, "range: snack sizes must be between 1 and n"
        if size in seen:
            return False, "distinctness: snack sizes must be distinct"
        seen.add(size)

    return True, ""
