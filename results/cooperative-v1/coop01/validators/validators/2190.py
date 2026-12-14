def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        lines = input_text.split("\n")
        if lines and lines[-1] == "":
            lines.pop()
        if len(lines) != 2:
            return False, "format: expected exactly two lines"

        # Accept CRLF line endings, but not stray carriage returns.
        lines = [
            line[:-1] if i < len(lines) - 1 and line.endswith("\r") else line
            for i, line in enumerate(lines)
        ]

        def parse_line(line: str) -> list[int] | None:
            if any(not (c.isascii() and (c.isdigit() or c in " \t\v\f")) for c in line):
                return None
            tokens = line.split()
            if not tokens or any(not token.isascii() or not token.isdigit() for token in tokens):
                return None
            return [int(token) for token in tokens]

        first = parse_line(lines[0])
        if first is None or len(first) != 2:
            return False, "format: first line must contain exactly two integers"
        n, k = first
        if not 2 <= n <= 10**5 or not 2 <= k <= 100:
            return False, "range: n or k is out of bounds"

        values = parse_line(lines[1])
        if values is None or len(values) != n:
            return False, "count: second line must contain exactly n integers"
        if any(not 1 <= value <= 10**5 for value in values):
            return False, "range: a_i is out of bounds"

        return True, ""
    except Exception:
        return False, "format: malformed input"
