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

    def tokens(line: str):
        line = line.strip(" \t")
        if not line:
            return None
        parts = []
        current = []
        for ch in line:
            if ch in " \t":
                if current:
                    parts.append("".join(current))
                    current = []
            else:
                current.append(ch)
        if current:
            parts.append("".join(current))
        return parts

    def bounded_integer(token: str, limit: int):
        if not token or any(ch < "0" or ch > "9" for ch in token):
            return None
        value = 0
        for ch in token:
            value = value * 10 + ord(ch) - ord("0")
            if value > limit:
                return limit + 1
        return value

    first = tokens(lines[0])
    if first is None or len(first) != 1:
        return False, "format: first line must contain one integer"
    n = bounded_integer(first[0], 2000)
    if n is None:
        return False, "format: invalid integer for n"
    if not 1 <= n <= 2000:
        return False, "range: n must be between 1 and 2000"

    values = tokens(lines[1])
    if values is None:
        return False, "format: second line must contain array elements"
    if len(values) != n:
        return False, "count: expected exactly n array elements"

    for token in values:
        value = bounded_integer(token, 10**9)
        if value is None:
            return False, "format: array elements must be integers"
        if not 1 <= value <= 10**9:
            return False, "range: array elements must be between 1 and 10^9"

    return True, ""
