def validate(input_text: str) -> tuple[bool, str]:
    try:
        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: invalid line ending"
        if any(ord(ch) > 127 or ch not in "0123456789 \t\n" for ch in text):
            return False, "format: invalid character"

        lines = text.split("\n")
        if lines and lines[-1] == "":
            lines.pop()
        if not lines:
            return False, "format: missing input"

        def fields(line):
            return line.split()

        def number(token):
            value = 0
            for ch in token:
                value = value * 10 + (ord(ch) - 48)
                if value > 1_000_000_000:
                    return value
            return value

        first = fields(lines[0])
        if len(first) != 1:
            return False, "format: first line must contain one integer"
        if not first[0] or any(ch < "0" or ch > "9" for ch in first[0]):
            return False, "format: invalid integer"
        t = number(first[0])
        if not 1 <= t <= 10_000:
            return False, "range: t must be between 1 and 10000"

        pos = 1
        total_m = 0
        for case in range(t):
            if case:
                if pos >= len(lines) or fields(lines[pos]):
                    return False, "format: test cases must be separated by a blank line"
                pos += 1

            if pos >= len(lines):
                return False, "format: missing test case header"
            header = fields(lines[pos])
            pos += 1
            if len(header) != 2 or any(
                not token or any(ch < "0" or ch > "9" for ch in token)
                for token in header
            ):
                return False, "format: test case header must contain two integers"

            n, m = map(number, header)
            if not 1 <= n <= 1_000_000_000:
                return False, "range: n must be between 1 and 1000000000"
            if not 1 <= m <= 100_000:
                return False, "range: m must be between 1 and 100000"
            total_m += m
            if total_m > 100_000:
                return False, "count: sum of m exceeds 100000"

            for _ in range(m):
                if pos >= len(lines):
                    return False, "format: missing flower type line"
                row = fields(lines[pos])
                pos += 1
                if len(row) != 2 or any(
                    not token or any(ch < "0" or ch > "9" for ch in token)
                    for token in row
                ):
                    return False, "format: flower type line must contain two integers"
                a, b = map(number, row)
                if not 0 <= a <= 1_000_000_000 or not 0 <= b <= 1_000_000_000:
                    return False, "range: flower values must be between 0 and 1000000000"

        if pos != len(lines):
            return False, "format: extra lines after the test cases"
        return True, ""
    except Exception:
        return False, "format: malformed input"
