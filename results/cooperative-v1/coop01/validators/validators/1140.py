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

    def fields(line: str) -> list[str] | None:
        line = line.strip(" ")
        if not line:
            return None
        parts = line.split(" ")
        parts = [part for part in parts if part]
        if any(any(ch < "0" or ch > "9" for ch in part) for part in parts):
            return None
        return parts

    first = fields(lines[0])
    if first is None:
        return False, "format: invalid first line"
    if len(first) != 1:
        return False, "count: first line must contain one integer"

    def bounded_integer(token: str, limit: int) -> int:
        value = 0
        for ch in token:
            value = value * 10 + (ord(ch) - ord("0"))
            if value > limit:
                return limit + 1
        return value

    n = bounded_integer(first[0], 200000)
    if not 2 <= n <= 200000:
        return False, "range: n must be between 2 and 200000"

    values = fields(lines[1])
    if values is None:
        return False, "format: invalid second line"
    if len(values) != n:
        return False, f"count: expected {n} beauty values"

    for token in values:
        value = bounded_integer(token, 10**9)
        if not 1 <= value <= 10**9:
            return False, "range: beauty values must be between 1 and 1000000000"

    return True, ""
