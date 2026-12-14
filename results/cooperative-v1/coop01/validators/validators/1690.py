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

    def tokens(line: str) -> list[str] | None:
        stripped = line.strip(" \t")
        if not stripped:
            return None
        parts = re.split(r"[ \t]+", stripped)
        if any(re.fullmatch(r"[0-9]+", part) is None for part in parts):
            return None
        return parts

    def bounded_decimal(token: str, low: int, high: int) -> int | None:
        significant = token.lstrip("0")
        if not significant:
            value = 0
        elif len(significant) > len(str(high)):
            return None
        else:
            value = int(significant)
        if not low <= value <= high:
            return None
        return value

    first = tokens(lines[0])
    if first is None or len(first) != 1:
        return False, "format: first line must contain one integer"
    n = bounded_decimal(first[0], 1, 200_000)
    if n is None:
        return False, "range: n must be between 1 and 200000"

    values = tokens(lines[1])
    if values is None:
        return False, "format: second line must contain integers"
    if len(values) != n:
        return False, "count: expected n chocolate counts"

    for token in values:
        if bounded_decimal(token, 1, 1_000_000_000) is None:
            return False, "range: each chocolate count must be between 1 and 1000000000"

    return True, ""
