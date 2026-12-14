def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: expected text"
    try:
        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: invalid line ending"
        if text.endswith("\n"):
            text = text[:-1]
        lines = text.split("\n")
        if len(lines) != 2:
            return False, "format: expected exactly two lines"

        allowed = set("0123456789+- \t")
        for line in lines:
            if any(ch not in allowed for ch in line):
                return False, "format: invalid character"

        def tokens(line):
            return line.split()

        def valid_integer(token):
            if not token:
                return False
            digits = token[1:] if token[0] in "+-" else token
            return bool(digits) and all("0" <= ch <= "9" for ch in digits)

        first = tokens(lines[0])
        if len(first) != 2 or not all(valid_integer(x) for x in first):
            return False, "format: first line must contain two integers"
        try:
            n, m = map(int, first)
        except ValueError:
            return False, "range: integer out of range"
        if not 1 <= n <= 200_000:
            return False, "range: n must be between 1 and 200000"
        if not 1 <= m <= 1_000_000_000:
            return False, "range: m must be between 1 and 1000000000"

        second = tokens(lines[1])
        if len(second) != n or not all(valid_integer(x) for x in second):
            return False, "format: second line must contain exactly n integers"
        try:
            values = [int(x) for x in second]
        except ValueError:
            return False, "range: caffeine dosage out of range"
        if any(not 1 <= x <= 1_000_000_000 for x in values):
            return False, "range: caffeine dosages must be between 1 and 1000000000"
        return True, ""
    except Exception:
        return False, "format: malformed input"
