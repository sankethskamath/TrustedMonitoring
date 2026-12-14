def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: invalid line ending"

        lines = text.split("\n")
        if lines and lines[-1] == "":
            lines.pop()

        def parse_integer_line(line: str, expected: int) -> list[int] | None:
            if any(not (ch.isascii() and (ch.isdigit() or ch in " \t")) for ch in line):
                return None
            tokens = line.split()
            if len(tokens) != expected or any(not token.isascii() or not token.isdigit() for token in tokens):
                return None
            return [int(token) for token in tokens]

        if not lines:
            return False, "format: missing test count"
        first = parse_integer_line(lines[0], 1)
        if first is None:
            return False, "format: expected one integer for test count"
        t = first[0]
        if not 1 <= t <= 10:
            return False, "range: test count must be between 1 and 10"

        pos = 1
        for _ in range(t):
            if pos >= len(lines):
                return False, "format: missing test case dimensions"
            dims = parse_integer_line(lines[pos], 2)
            if dims is None:
                return False, "format: expected two integers for dimensions"
            n, m = dims
            if not 1 <= n <= 100 or not 1 <= m <= 100:
                return False, "range: dimensions must be between 1 and 100"
            pos += 1

            if len(lines) - pos < n:
                return False, "format: missing grid row"
            for i in range(n):
                row = lines[pos]
                if len(row) != m:
                    return False, "format: grid row has incorrect length"
                for j, ch in enumerate(row):
                    if i == n - 1 and j == m - 1:
                        if ch != "C":
                            return False, "structure: bottom-right cell must be C"
                    elif ch not in "RD":
                        return False, "alphabet: non-final cells must contain only R or D"
                pos += 1

        if pos != len(lines):
            return False, "format: extra lines after test cases"
        return True, ""
    except Exception:
        return False, "format: malformed input"
