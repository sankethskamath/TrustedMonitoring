def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"

    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    if len(lines) != 3:
        return False, "format: expected exactly three lines"

    def parse_line(line: str):
        line = line.strip(" \t")
        if not line:
            return None
        tokens = line.split()
        values = []
        for token in tokens:
            if token[0] in "+-":
                digits = token[1:]
            else:
                digits = token
            if not digits or any(ch < "0" or ch > "9" for ch in digits):
                return None
            try:
                values.append(int(token, 10))
            except (ValueError, OverflowError):
                return None
        return values

    first = parse_line(lines[0])
    if first is None or len(first) != 2:
        return False, "format: first line must contain two integers"
    n, m = first
    if not (1 <= n <= 100000 and 1 <= m <= 100000):
        return False, "range: block counts must be between 1 and 100000"

    x = parse_line(lines[1])
    y = parse_line(lines[2])
    if x is None or y is None:
        return False, "format: block lengths must be ASCII integers"
    if len(x) != n or len(y) != m:
        return False, "count: block lengths do not match the declared counts"
    if any(value < 1 or value > 1000000 for value in x + y):
        return False, "range: block lengths must be between 1 and 1000000"

    sum_x = sum(x)
    sum_y = sum(y)
    if sum_x != sum_y:
        return False, "promise: the two total lengths must be equal"
    if sum_x > 1000000:
        return False, "range: total length must not exceed 1000000"

    return True, ""
