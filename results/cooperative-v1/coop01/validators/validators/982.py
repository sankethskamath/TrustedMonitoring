def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: invalid line ending"
        if any(ord(ch) > 127 for ch in text):
            return False, "format: non-ASCII character"

        if text.endswith("\n"):
            text = text[:-1]
        lines = text.split("\n")

        def tokens(line: str) -> list[str]:
            return [part for part in line.replace("\t", " ").split(" ") if part]

        def parse_integer(token: str):
            if not token:
                return None
            start = 1 if token[0] in "+-" else 0
            digits = token[start:]
            if not digits or any(ch < "0" or ch > "9" for ch in digits):
                return None
            value = digits.lstrip("0")
            if not value:
                number = 0
            elif len(value) > 10:
                number = 10**11
            else:
                number = int(value)
            return -number if token[0] == "-" else number

        if not lines:
            return False, "format: missing test count"
        first = tokens(lines[0])
        if len(first) != 1:
            return False, "format: expected one test count"
        t = parse_integer(first[0])
        if t is None:
            return False, "format: invalid test count"
        if not 1 <= t <= 1000:
            return False, "range: test count must be between 1 and 1000"
        if len(lines) != t + 1:
            return False, "count: expected one line per test case"

        for i in range(1, t + 1):
            fields = tokens(lines[i])
            if len(fields) != 2:
                return False, "format: each test case must contain two integers"
            l = parse_integer(fields[0])
            r = parse_integer(fields[1])
            if l is None or r is None:
                return False, "format: invalid integer"
            if not (1 <= l <= 10**9 and 1 <= r <= 10**9):
                return False, "range: l and r must be between 1 and 10^9"
            if l > r:
                return False, "order: l must not exceed r"

        return True, ""
    except Exception:
        return False, "format: malformed input"
