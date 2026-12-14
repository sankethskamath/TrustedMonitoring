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

    def tokens_on_line(line: str):
        if any(ch not in "0123456789 \t" for ch in line):
            return None
        return line.split()

    first = tokens_on_line(lines[0])
    if first is None or len(first) != 1:
        return False, "format: first line must contain one ASCII integer"

    def bounded_integer(token: str, maximum: int):
        if not token or any(ch < "0" or ch > "9" for ch in token):
            return None
        normalized = token.lstrip("0") or "0"
        limit = str(maximum)
        if len(normalized) > len(limit):
            return maximum + 1
        value = int(normalized)
        return value

    n = bounded_integer(first[0], 100000)
    if n is None:
        return False, "format: invalid integer for n"
    if n < 1 or n > 100000:
        return False, "range: n must be between 1 and 100000"

    second = tokens_on_line(lines[1])
    if second is None:
        return False, "alphabet: pile sizes must be ASCII integers"
    if len(second) != n:
        return False, "count: expected exactly n pile sizes"

    for token in second:
        value = bounded_integer(token, 1000000000)
        if value is None:
            return False, "format: invalid pile size integer"
        if value < 0 or value > 1000000000:
            return False, "range: pile sizes must be between 0 and 1000000000"

    return True, ""
