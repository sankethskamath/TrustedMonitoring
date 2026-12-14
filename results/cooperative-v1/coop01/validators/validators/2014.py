def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    lines = input_text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()

    # Accept CRLF line endings, but reject carriage returns elsewhere.
    lines = [line[:-1] if line.endswith("\r") else line for line in lines]

    if not lines:
        return False, "format: missing input"

    def tokens_on_line(line: str):
        if any(ch not in " \t" and ch.isspace() for ch in line):
            return None
        return line.split()

    def parse_integer(token: str):
        if not token:
            return False, 0

        pos = 0
        sign = 1
        if token[0] in "+-":
            sign = -1 if token[0] == "-" else 1
            pos = 1
        if pos == len(token):
            return False, 0

        digits = token[pos:]
        if any(ch < "0" or ch > "9" for ch in digits):
            return False, 0

        significant = digits.lstrip("0") or "0"
        if len(significant) > 6:
            return True, sign * 1_000_000
        return True, sign * int(significant)

    first = tokens_on_line(lines[0])
    if first is None or len(first) != 2:
        return False, "format: first line must contain exactly two integers"

    parsed = [parse_integer(token) for token in first]
    if any(not ok for ok, _ in parsed):
        return False, "format: invalid integer on first line"
    n, k = (value for _, value in parsed)

    if not 1 <= n <= 1000:
        return False, "range: n must be between 1 and 1000"
    if not 2 <= k <= 5:
        return False, "range: k must be between 2 and 5"
    if len(lines) != k + 1:
        return False, "count: expected exactly k permutation lines"

    for row, line in enumerate(lines[1:], start=1):
        tokens = tokens_on_line(line)
        if tokens is None:
            return False, f"format: invalid whitespace on permutation line {row}"
        if len(tokens) != n:
            return False, f"count: permutation line {row} must contain exactly n integers"

        seen = bytearray(n + 1)
        for token in tokens:
            ok, value = parse_integer(token)
            if not ok:
                return False, f"format: invalid integer on permutation line {row}"
            if not 1 <= value <= n:
                return False, f"range: permutation value on line {row} must be in 1..n"
            if seen[value]:
                return False, f"distinctness: repeated value on permutation line {row}"
            seen[value] = 1

    return True, ""
