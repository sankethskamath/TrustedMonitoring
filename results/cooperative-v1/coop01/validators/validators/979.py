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

    integer = re.compile(r"[+-]?[0-9]+")
    first = re.fullmatch(r"[ \t]*([+-]?[0-9]+)[ \t]+([+-]?[0-9]+)[ \t]*", lines[0])
    if first is None:
        return False, "format: first line must contain exactly two integers"

    n, m = (int(first.group(i)) for i in (1, 2))
    if not 2 <= n <= 200000:
        return False, "range: n must be between 2 and 200000"
    if not 1 <= m <= 1000:
        return False, "range: m must be between 1 and 1000"

    second = lines[1]
    if not re.fullmatch(r"[ \t]*[+-]?[0-9]+(?:[ \t]+[+-]?[0-9]+)*[ \t]*", second):
        return False, "format: second line must contain integers only"

    values = re.findall(r"[+-]?[0-9]+", second)
    if len(values) != n:
        return False, "count: second line must contain exactly n integers"
    for token in values:
        if not 0 <= int(token) <= 10**9:
            return False, "range: each a_i must be between 0 and 1000000000"

    return True, ""
