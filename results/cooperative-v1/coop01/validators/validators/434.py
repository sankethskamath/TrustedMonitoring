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
        return False, "format: invalid n"
    n = int(lines[0].strip())
    if not 1 <= n <= 200000:
        return False, "range: n must be between 1 and 200000"

    values_line = lines[1]
    if re.fullmatch(
        r"[ \t]*" + integer + r"(?:[ \t]+" + integer + r")*[ \t]*",
        values_line,
    ) is None:
        return False, "format: invalid sequence line"

    values = re.findall(integer, values_line)
    if len(values) != n:
        return False, "count: expected exactly n sequence values"

    for token in values:
        value = int(token)
        if value != -1 and not 1 <= value <= 10**9:
            return False, "range: each value must be -1 or between 1 and 1000000000"

    return True, ""
