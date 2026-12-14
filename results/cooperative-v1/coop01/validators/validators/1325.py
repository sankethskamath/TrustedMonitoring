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

    match = re.fullmatch(r"[ \t]*([0-9]+)[ \t]+([0-9]+)[ \t]*", lines[0])
    if match is None:
        return False, "format: expected two space-separated integers"

    def bounded_integer(token: str, upper: int) -> int | None:
        normalized = token.lstrip("0") or "0"
        limit = str(upper)
        if len(normalized) > len(limit) or (
            len(normalized) == len(limit) and normalized > limit
        ):
            return None
        return int(normalized)

    n = bounded_integer(match.group(1), 100000)
    if n is None or n < 1:
        return False, "range: n must be between 1 and 100000"

    p = bounded_integer(match.group(2), n)
    if p is None or p < 1:
        return False, "range: p must be between 1 and n"

    s = lines[1]
    if len(s) != n:
        return False, "count: string length must equal n"
    if any(ch < "a" or ch > "z" for ch in s):
        return False, "alphabet: string must contain lowercase English letters"

    return True, ""
