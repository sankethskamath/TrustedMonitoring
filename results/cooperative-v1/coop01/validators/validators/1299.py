def validate(input_text: str) -> tuple[bool, str]:
    import re

    if not isinstance(input_text, str):
        return False, "format: input must be text"
    if not input_text.isascii():
        return False, "format: input must contain only ASCII characters"

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"
    if text.endswith("\n"):
        text = text[:-1]

    lines = text.split("\n")
    if len(lines) != 2:
        return False, "format: expected exactly two lines"

    pattern = re.compile(r"[ \t]*[0-9]+(?:[ \t]+[0-9]+)*[ \t]*")
    if any(pattern.fullmatch(line) is None for line in lines):
        return False, "format: each line must contain ASCII integers"

    first = lines[0].split()
    values = lines[1].split()
    if len(first) != 2:
        return False, "count: first line must contain exactly two integers"

    def bounded_integer(token: str, limit: int):
        canonical = token.lstrip("0") or "0"
        bound = str(limit)
        if len(canonical) > len(bound) or (
            len(canonical) == len(bound) and canonical > bound
        ):
            return None
        return int(canonical)

    n = bounded_integer(first[0], 200_000)
    k = bounded_integer(first[1], 200_000)
    if n is None or k is None:
        return False, "range: n or k exceeds its allowed maximum"
    if n < 2:
        return False, "range: n must be at least 2"
    if k < 1 or 2 * k > n:
        return False, "range: k must be positive and satisfy 2k <= n"

    if len(values) != n:
        return False, "count: expected exactly n absurdity values"

    for token in values:
        x = bounded_integer(token, 1_000_000_000)
        if x is None or x < 1:
            return False, "range: absurdity values must be between 1 and 10^9"

    return True, ""
