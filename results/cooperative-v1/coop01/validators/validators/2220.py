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

    def parse_line(line: str) -> list[int] | None:
        parts = line.split()
        if not parts or any(not part.isascii() or not part.isdigit() for part in parts):
            return None
        return [int(part) for part in parts]

    first = parse_line(lines[0])
    if first is None or len(first) != 3:
        return False, "format: first line must contain exactly three integers"
    n, m, k = first

    if not 2 <= n <= 200_000:
        return False, "range: n must be between 2 and 200000"
    if not 1 <= k <= m <= 2_000_000_000:
        return False, "range: require 1 <= k <= m <= 2000000000"

    values = parse_line(lines[1])
    if values is None:
        return False, "format: second line must contain integers"
    if len(values) != n:
        return False, "count: second line must contain exactly n integers"
    if any(not 1 <= value <= 1_000_000_000 for value in values):
        return False, "range: each happiness value must be between 1 and 1000000000"

    return True, ""
