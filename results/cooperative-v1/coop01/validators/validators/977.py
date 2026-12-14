def validate(input_text: str) -> tuple[bool, str]:
    if type(input_text) is not str:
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

    pattern = r"[ \t]*[0-9]+(?:[ \t]+[0-9]+)*[ \t]*"
    if any(re.fullmatch(pattern, line) is None for line in lines):
        return False, "format: malformed integer line"

    first = [int(token) for token in lines[0].split()]
    second = [int(token) for token in lines[1].split()]

    if len(first) != 2:
        return False, "count: first line must contain two integers"
    n, p = first
    if not 2 <= n <= 2000:
        return False, "range: n must be between 2 and 2000"
    if not 2 <= p <= n:
        return False, "range: p must be between 2 and n"
    if len(second) != n:
        return False, "count: second line must contain n integers"
    if any(not 1 <= a <= 2000 for a in second):
        return False, "range: each a_i must be between 1 and 2000"

    d = 2
    while d * d <= p:
        if p % d == 0:
            return False, "promise: p must be prime"
        d += 1

    return True, ""
