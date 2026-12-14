import re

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

    pattern = r"[ \t]*[0-9]+(?:[ \t]+[0-9]+)*[ \t]*"
    for line in lines:
        if re.fullmatch(pattern, line) is None:
            return False, "format: expected ASCII integers separated by whitespace"

    first = [int(x) for x in re.split(r"[ \t]+", lines[0].strip(" \t"))]
    if len(first) != 3:
        return False, "count: first line must contain three integers"

    n, m, k = first
    if not (1 <= n <= 50 and 1 <= m <= 50 and 1 <= k <= 50):
        return False, "range: n, m, and k must be between 1 and 50"

    sockets = [int(x) for x in re.split(r"[ \t]+", lines[1].strip(" \t"))]
    if len(sockets) != n:
        return False, "count: second line must contain exactly n integers"
    if any(not 1 <= a <= 50 for a in sockets):
        return False, "range: each filter socket count must be between 1 and 50"

    return True, ""
