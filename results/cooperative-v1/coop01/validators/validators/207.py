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

    def tokens(line: str):
        if any(ord(ch) > 127 for ch in line):
            return None
        return line.split()

    def integer(token: str):
        if not token:
            return None
        digits = token[1:] if token[0] in "+-" else token
        if not digits or any(ch < "0" or ch > "9" for ch in digits):
            return None
        try:
            return int(token, 10)
        except ValueError:
            return None

    first = tokens(lines[0])
    if first is None or len(first) != 1:
        return False, "format: first line must contain one integer"
    n = integer(first[0])
    if n is None:
        return False, "format: invalid integer on first line"
    if not 1 <= n <= 100:
        return False, "range: n must be between 1 and 100"

    second = tokens(lines[1])
    if second is None:
        return False, "alphabet: input must use ASCII characters"
    if len(second) != n:
        return False, "count: expected exactly n sequence elements"

    for token in second:
        value = integer(token)
        if value is None:
            return False, "format: invalid sequence integer"
        if not 0 <= value <= 100:
            return False, "range: sequence elements must be between 0 and 100"

    return True, ""
