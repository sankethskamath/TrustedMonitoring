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
        return False, "format: first line must contain one ASCII integer"
    if re.fullmatch(r"[ \t]*[0-9]+(?:[ \t]+[0-9]+)*[ \t]*", lines[1]) is None:
        return False, "format: second line must contain ASCII integers"

    try:
        n = int(lines[0].strip())
    except ValueError:
        return False, "range: invalid server count"
    if not 1 <= n <= 100_000:
        return False, "range: server count must be between 1 and 100000"

    values = re.split(r"[ \t]+", lines[1].strip())
    if len(values) != n:
        return False, "count: expected exactly n task counts"

    try:
        for value in values:
            if not 0 <= int(value) <= 20_000:
                return False, "range: task counts must be between 0 and 20000"
    except ValueError:
        return False, "range: invalid task count"

    return True, ""
