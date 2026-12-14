def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"
    if text.endswith("\n"):
        text = text[:-1]
    lines = text.split("\n")

    def numeric_tokens(line: str):
        if any(ch not in " \t+-0123456789" for ch in line):
            return None
        tokens = line.split()
        if not tokens:
            return None
        return tokens

    def parse_integer(token: str):
        if not token:
            return None
        sign = 1
        digits = token
        if token[0] in "+-":
            sign = -1 if token[0] == "-" else 1
            digits = token[1:]
        if not digits or any(ch < "0" or ch > "9" for ch in digits):
            return None
        significant = digits.lstrip("0")
        if not significant:
            return 0
        if len(significant) > 6:
            return sign * 100001
        return sign * int(significant)

    if not lines:
        return False, "format: missing input"
    first = numeric_tokens(lines[0])
    if first is None or len(first) != 2:
        return False, "format: first line must contain two integers"

    n = parse_integer(first[0])
    q = parse_integer(first[1])
    if n is None or q is None:
        return False, "format: invalid integer on first line"
    if not (1 <= n <= 100000 and 1 <= q <= 100000):
        return False, "range: n and q must be between 1 and 100000"

    if len(lines) != q + 2:
        return False, "count: expected one bit string and exactly q query lines"

    bits = lines[1]
    if len(bits) != n or any(ch not in "01" for ch in bits):
        return False, "alphabet: expected a string of exactly n binary characters"

    for i in range(2, q + 2):
        tokens = numeric_tokens(lines[i])
        if tokens is None or len(tokens) != 2:
            return False, "format: each query line must contain two integers"
        left = parse_integer(tokens[0])
        right = parse_integer(tokens[1])
        if left is None or right is None:
            return False, "format: invalid integer in query"
        if not (1 <= left <= right <= n):
            return False, "range: each query must satisfy 1 <= l <= r <= n"

    return True, ""
