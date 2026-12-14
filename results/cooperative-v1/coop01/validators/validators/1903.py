def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        lines = input_text.split("\n")
        if lines and lines[-1] == "":
            lines.pop()

        def fields(line: str):
            if line.endswith("\r"):
                line = line[:-1]
            if not line.isascii() or any(ch not in " \t0123456789" for ch in line):
                return None
            return line.split()

        def number(token: str, limit: int):
            if not token or any(ch < "0" or ch > "9" for ch in token):
                return None
            significant = token.lstrip("0")
            if not significant:
                return 0
            if len(significant) > len(str(limit)):
                return None
            value = int(significant)
            return value if value <= limit else None

        if not lines:
            return False, "format: missing first line"

        first = fields(lines[0])
        if first is None or len(first) != 3:
            return False, "format: first line must contain exactly three integers"

        n = number(first[0], 100_000)
        m = number(first[1], 100_000)
        d = number(first[2], 1_000_000_000)
        if n is None or n < 1 or m is None or m < 1 or d is None or d < 1:
            return False, "range: n, m, or d is outside its stated bounds"

        if len(lines) != 1 + n + m:
            return False, "count: expected exactly n + m cup lines"

        for i, line in enumerate(lines[1:]):
            row = fields(line)
            if row is None or len(row) != 2:
                return False, "format: each cup line must contain exactly two integers"
            c = number(row[0], 1_000_000_000)
            w = number(row[1], 1_000_000_000)
            if c is None or c < 1 or w is None or w < 1:
                return False, "range: cup significance and width must be positive and at most 10^9"

        return True, ""
    except Exception:
        return False, "format: malformed input"
