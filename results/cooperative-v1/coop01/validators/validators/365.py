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

    def parse_line(line: str, expected: int | None = None):
        if any(ch not in "0123456789 \t" for ch in line):
            return None
        stripped = line.strip(" \t")
        if not stripped:
            return None
        tokens = stripped.split()
        if expected is not None and len(tokens) != expected:
            return None
        if any(not token.isascii() or not token.isdigit() for token in tokens):
            return None
        return [int(token) for token in tokens]

    first = parse_line(lines[0], 2)
    if first is None:
        return False, "format: first line must contain two ASCII integers"
    n, x = first
    if not 1 <= n <= 100000:
        return False, "range: n must be between 1 and 100000"
    if not 1 <= x <= 10**9:
        return False, "range: x must be between 1 and 1000000000"

    values = parse_line(lines[1], n)
    if values is None:
        return False, "count: second line must contain exactly n ASCII integers"
    if any(not 1 <= value <= 10000 for value in values):
        return False, "range: each encoding value must be between 1 and 10000"

    return True, ""
