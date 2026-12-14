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

    def tokens(line):
        line = line.strip(" \t")
        if not line:
            return []
        return line.split()

    first = tokens(lines[0])
    second = tokens(lines[1])
    if len(first) != 1:
        return False, "format: first line must contain one integer"

    def parse_uint(token):
        if not token or any(ch < "0" or ch > "9" for ch in token):
            return None
        try:
            return int(token)
        except ValueError:
            return None

    n = parse_uint(first[0])
    if n is None:
        return False, "format: invalid integer on first line"
    if not 1 <= n <= 100_000:
        return False, "range: n must be between 1 and 100000"
    if len(second) != n:
        return False, "count: expected n cycle sizes on the second line"

    for token in second:
        value = parse_uint(token)
        if value is None:
            return False, "format: invalid cycle size"
        if not 1 <= value <= 1_000_000_000:
            return False, "range: cycle sizes must be between 1 and 1000000000"

    return True, ""
