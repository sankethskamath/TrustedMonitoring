def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    lines = input_text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    if len(lines) != 3:
        return False, "format: expected exactly three lines"

    normalized = []
    for line in lines:
        if line.endswith("\r"):
            line = line[:-1]
        if any(ch not in " \t+-0123456789" for ch in line):
            return False, "format: invalid character"
        normalized.append(line.split())

    def parse_integer(token, bound):
        if not token:
            return None
        pos = 1 if token[0] in "+-" else 0
        if pos == len(token) or any(ch < "0" or ch > "9" for ch in token[pos:]):
            return None
        value = 0
        for ch in token[pos:]:
            value = value * 10 + (ord(ch) - ord("0"))
            if value > bound:
                return None
        return -value if token[0] == "-" else value

    if len(normalized[0]) != 2:
        return False, "count: expected two size integers"
    n = parse_integer(normalized[0][0], 200000)
    m = parse_integer(normalized[0][1], 200000)
    if n is None or m is None or n < 1 or m < 1:
        return False, "range: array sizes must be between 1 and 200000"

    if len(normalized[1]) != n or len(normalized[2]) != m:
        return False, "count: array element count does not match its size"

    for row in normalized[1:]:
        for token in row:
            value = parse_integer(token, 1000000000)
            if value is None or not -1000000000 <= value <= 1000000000:
                return False, "range: array elements must be between -1000000000 and 1000000000"

    return True, ""
