def validate(input_text: str) -> tuple[bool, str]:
    def fail(reason: str) -> tuple[bool, str]:
        return False, reason

    if not isinstance(input_text, str):
        return fail("format: input must be text")

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return fail("format: invalid line ending")
    if any(ord(ch) > 127 for ch in text):
        return fail("alphabet: non-ASCII character")

    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    if len(lines) != 2:
        return fail("format: expected exactly two lines")

    def get_tokens(line: str):
        if any(ch not in " \t+-0123456789" for ch in line):
            return None
        return line.split()

    def parse_integer(token: str, limit: int):
        if not token:
            return None
        sign = 1
        pos = 0
        if token[0] in "+-":
            sign = -1 if token[0] == "-" else 1
            pos = 1
        if pos == len(token) or any(ch < "0" or ch > "9" for ch in token[pos:]):
            return None
        magnitude = 0
        cap = limit + 1
        for ch in token[pos:]:
            magnitude = magnitude * 10 + ord(ch) - ord("0")
            if magnitude > cap:
                magnitude = cap
                break
        return sign * magnitude

    first = get_tokens(lines[0])
    if first is None or len(first) != 1:
        return fail("format: first line must contain one integer")
    n = parse_integer(first[0], 200000)
    if n is None:
        return fail("format: malformed integer")
    if not 1 <= n <= 200000:
        return fail("range: n must be between 1 and 200000")

    second = get_tokens(lines[1])
    if second is None:
        return fail("format: invalid character on second line")
    if len(second) != n:
        return fail("count: second line must contain exactly n integers")

    for token in second:
        value = parse_integer(token, 10**9)
        if value is None:
            return fail("format: malformed integer")
        if not 1 <= value <= 10**9:
            return fail("range: each a_i must be between 1 and 10^9")

    return True, ""
