def validate(input_text: str) -> tuple[bool, str]:
    def fail(reason: str) -> tuple[bool, str]:
        return False, reason

    if not isinstance(input_text, str):
        return fail("format: input must be text")

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return fail("format: invalid line ending")

    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()

    def parse_integer(line: str, label: str):
        token = line.strip(" \t")
        if not token or any(ch < "0" or ch > "9" for ch in token):
            return None, f"format: invalid {label}"
        return int(token), ""

    if not lines:
        return fail("format: missing test count")

    k, error = parse_integer(lines[0], "test count")
    if error:
        return fail(error)
    if not 1 <= k <= 10:
        return fail("range: test count must be between 1 and 10")

    pos = 1
    for case in range(k):
        if pos >= len(lines):
            return fail("format: missing string length")
        n, error = parse_integer(lines[pos], "string length")
        if error:
            return fail(error)
        pos += 1
        if not 2 <= n <= 10_000:
            return fail("range: string length must be between 2 and 10000")

        if pos + 1 >= len(lines):
            return fail("format: missing string line")
        s, t = lines[pos], lines[pos + 1]
        pos += 2

        if len(s) != n or len(t) != n:
            return fail("count: string length does not match n")
        if any(ch < "a" or ch > "z" for ch in s + t):
            return fail("alphabet: strings must contain only lowercase English letters")
        if s == t:
            return fail("promise: strings must be different")

    if pos != len(lines):
        return fail("format: extra input lines")

    return True, ""
