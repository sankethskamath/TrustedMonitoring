def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"

    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    if len(lines) != 2:
        return False, "format: expected exactly two lines"

    def tokens(line: str) -> list[str]:
        return [part for part in line.strip(" \t").replace("\t", " ").split(" ") if part]

    def parse_integer(token: str, limit: int):
        if not token:
            return None
        sign = 1
        digits = token
        if token[0] in "+-":
            sign = -1 if token[0] == "-" else 1
            digits = token[1:]
        if not digits or any(ch < "0" or ch > "9" for ch in digits):
            return None
        magnitude = digits.lstrip("0") or "0"
        limit_text = str(limit)
        if len(magnitude) > len(limit_text) or (
            len(magnitude) == len(limit_text) and magnitude > limit_text
        ):
            return sign * (limit + 1)
        return sign * int(magnitude)

    first = tokens(lines[0])
    if len(first) != 1:
        return False, "format: first line must contain exactly one integer"
    n = parse_integer(first[0], 5000)
    if n is None:
        return False, "format: invalid integer for n"
    if not 1 <= n <= 5000:
        return False, "range: n must be between 1 and 5000"

    heights = tokens(lines[1])
    if len(heights) != n:
        return False, "count: second line must contain exactly n heights"
    for token in heights:
        height = parse_integer(token, 100000)
        if height is None:
            return False, "format: invalid integer height"
        if not 1 <= height <= 100000:
            return False, "range: each height must be between 1 and 100000"

    return True, ""
