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

    for line in lines:
        if any(ch.isspace() and ch not in " \t" for ch in line):
            return False, "format: invalid whitespace"

    first = lines[0].split()
    if len(first) != 1:
        return False, "format: first line must contain one integer"

    def parse_integer(token: str):
        if not token:
            return None
        pos = 0
        negative = False
        if token[0] in "+-":
            negative = token[0] == "-"
            pos = 1
        if pos == len(token):
            return None
        digits = token[pos:]
        if any(ch < "0" or ch > "9" for ch in digits):
            return None
        magnitude = digits.lstrip("0") or "0"
        if len(magnitude) > 13:
            return None
        value = int(magnitude)
        return -value if negative else value

    n = parse_integer(first[0])
    if n is None or not 1 <= n <= 10**5:
        return False, "range: n must be between 1 and 100000"

    values = lines[1].split()
    if len(values) != n:
        return False, "count: expected n integers on the second line"

    previous = 0
    for token in values:
        value = parse_integer(token)
        if value is None or not 1 <= value <= 10**12:
            return False, "range: each value must be between 1 and 10^12"
        if value < previous:
            return False, "order: values must be non-decreasing"
        previous = value

    return True, ""
