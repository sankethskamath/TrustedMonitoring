def validate(input_text: str) -> tuple[bool, str]:
    def fail(reason: str) -> tuple[bool, str]:
        return False, reason

    try:
        if not isinstance(input_text, str):
            return fail("format: input must be text")

        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return fail("format: invalid line ending")
        if text.endswith("\n"):
            text = text[:-1]
        lines = text.split("\n")

        def parse_line(line: str, expected: int, label: str):
            if any(ch not in "0123456789- \t" for ch in line):
                return None, "format: invalid character in " + label
            tokens = line.split()
            if len(tokens) != expected:
                return None, "count: wrong number of fields in " + label
            values = []
            for token in tokens:
                if token.startswith("-"):
                    digits = token[1:]
                else:
                    digits = token
                if not digits or any(ch < "0" or ch > "9" for ch in digits):
                    return None, "format: invalid integer in " + label
                values.append(int(token))
            return values, ""

        if not lines:
            return fail("format: missing input")
        header, error = parse_line(lines[0], 3, "header")
        if error:
            return fail(error)

        n, m, x = header
        if not 1 <= n <= 12:
            return fail("range: N must be between 1 and 12")
        if not 1 <= m <= 12:
            return fail("range: M must be between 1 and 12")
        if not 1 <= x <= 100000:
            return fail("range: X must be between 1 and 100000")
        if len(lines) != n + 1:
            return fail("count: expected exactly N book lines")

        for i in range(n):
            row, error = parse_line(lines[i + 1], m + 1, "book line")
            if error:
                return fail(error)
            cost = row[0]
            if not 1 <= cost <= 100000:
                return fail("range: book cost must be between 1 and 100000")
            if any(not 0 <= value <= 100000 for value in row[1:]):
                return fail("range: algorithm increases must be between 0 and 100000")

        return True, ""
    except Exception:
        return False, "format: malformed input"
