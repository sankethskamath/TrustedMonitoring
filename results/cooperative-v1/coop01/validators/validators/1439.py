def validate(input_text: str) -> tuple[bool, str]:
    try:
        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: invalid line ending"

        lines = text.split("\n")
        if lines and lines[-1] == "":
            lines.pop()
        if len(lines) != 2:
            return False, "format: expected exactly two lines"

        def fields(line: str) -> list[str] | None:
            if any(not (ch.isascii() and (ch.isdigit() or ch in " \t")) for ch in line):
                return None
            return line.split()

        first = fields(lines[0])
        second = fields(lines[1])
        if first is None or second is None:
            return False, "format: invalid character"
        if len(first) != 2:
            return False, "count: first line must contain exactly two integers"
        if any(not token.isascii() or not token.isdigit() for token in first):
            return False, "format: invalid integer"
        if any(not token.isascii() or not token.isdigit() for token in second):
            return False, "format: invalid integer"

        n, m = map(int, first)
        if not 1 <= n <= 10**6:
            return False, "range: n must be between 1 and 1000000"
        if not 2 <= m <= 10**3:
            return False, "range: m must be between 2 and 1000"
        if len(second) != n:
            return False, "count: second line must contain exactly n integers"
        if any(not 0 <= int(token) <= 10**9 for token in second):
            return False, "range: array values must be between 0 and 1000000000"

        return True, ""
    except Exception:
        return False, "format: malformed input"
