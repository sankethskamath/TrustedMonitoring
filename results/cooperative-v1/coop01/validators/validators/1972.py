def validate(input_text: str) -> tuple[bool, str]:
    def fail(reason: str) -> tuple[bool, str]:
        return False, reason

    def parse_line(line: str, expected: int):
        if not line or any(ch not in " \t+-0123456789" for ch in line):
            return None
        tokens = line.split()
        if len(tokens) != expected:
            return None
        values = []
        for token in tokens:
            digits = token[1:] if token[:1] in "+-" else token
            if not digits or any(ch < "0" or ch > "9" for ch in digits):
                return None
            try:
                values.append(int(token))
            except (ValueError, OverflowError):
                return None
        return values

    try:
        if not isinstance(input_text, str):
            return fail("format: input must be text")
        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return fail("format: invalid line ending")
        if text.endswith("\n"):
            text = text[:-1]
        lines = text.split("\n")
        if not lines or not lines[0]:
            return fail("format: missing query count")

        first = parse_line(lines[0], 1)
        if first is None:
            return fail("format: invalid query count")
        q = first[0]
        if not 1 <= q <= 500000:
            return fail("range: query count must be between 1 and 500000")
        if len(lines) != q + 1:
            return fail("count: expected exactly q query lines")

        has_type_two = False
        for i in range(1, q + 1):
            row = parse_line(lines[i], 3)
            if row is None:
                return fail(f"format: invalid query line {i}")
            t, x, y = row
            if t not in (1, 2):
                return fail(f"range: query type on line {i} must be 1 or 2")
            if not 1 <= x <= 500000:
                return fail(f"range: x on line {i} must be between 1 and 500000")
            if t == 1:
                if not -1000 <= y <= 1000:
                    return fail(f"range: update value on line {i} must be between -1000 and 1000")
            else:
                has_type_two = True
                if not 0 <= y < x:
                    return fail(f"range: remainder on line {i} must satisfy 0 <= y < x")

        if not has_type_two:
            return fail("promise: at least one query must have type 2")
        return True, ""
    except Exception:
        return fail("format: malformed input")
