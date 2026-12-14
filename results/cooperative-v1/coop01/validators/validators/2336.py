def validate(input_text: str) -> tuple[bool, str]:
    import re

    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"

    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()

    def fields(line: str, count: int):
        pattern = r"[ \t]*[0-9]+(?:[ \t]+[0-9]+){" + str(count - 1) + r"}[ \t]*"
        if re.fullmatch(pattern, line) is None:
            return None
        return re.findall(r"[0-9]+", line)

    def number(token: str):
        normalized = token.lstrip("0") or "0"
        if len(normalized) > 6:
            return None
        return int(normalized)

    if not lines:
        return False, "format: missing header"
    header = fields(lines[0], 3)
    if header is None:
        return False, "format: header must contain three ASCII integers"

    values = [number(token) for token in header]
    if any(value is None for value in values):
        return False, "range: header value exceeds allowed bounds"
    n, k, q = values
    if not (1 <= n <= 200000 and 1 <= k <= n and 1 <= q <= 200000):
        return False, "range: invalid n, k, or q"

    expected = 1 + n + q
    if len(lines) != expected:
        return False, "count: expected exactly n recipe lines and q question lines"

    for i in range(1, 1 + n):
        pair = fields(lines[i], 2)
        if pair is None:
            return False, "format: recipe line must contain two ASCII integers"
        l, r = (number(token) for token in pair)
        if l is None or r is None or not (1 <= l <= r <= 200000):
            return False, "range: invalid recipe interval"

    for i in range(1 + n, expected):
        pair = fields(lines[i], 2)
        if pair is None:
            return False, "format: question line must contain two ASCII integers"
        a, b = (number(token) for token in pair)
        if a is None or b is None or not (1 <= a <= b <= 200000):
            return False, "range: invalid question interval"

    return True, ""
