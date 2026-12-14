def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: invalid line ending"
        if text.endswith("\n"):
            text = text[:-1]

        lines = text.split("\n")
        if not lines:
            return False, "format: missing input"

        def fields(line: str):
            if any(not (c.isascii() and (c.isdigit() or c in " \t")) for c in line):
                return None
            return line.split()

        def bounded_integer(token: str, cap: int):
            if not token or any(c < "0" or c > "9" for c in token):
                return None
            value = 0
            for c in token:
                value = min(cap + 1, value * 10 + ord(c) - ord("0"))
            return value

        first = fields(lines[0])
        if first is None or len(first) != 2:
            return False, "format: first line must contain two integers"

        n = bounded_integer(first[0], 5000)
        m = bounded_integer(first[1], 100)
        if n is None or m is None:
            return False, "format: invalid integer"
        if not 1 <= n <= 5000 or not 1 <= m <= 100:
            return False, "range: n or m is out of bounds"
        if len(lines) != n + 1:
            return False, "count: expected exactly n supermarket lines"

        for i in range(1, n + 1):
            row = fields(lines[i])
            if row is None or len(row) != 2:
                return False, f"format: supermarket line {i} must contain two integers"
            a = bounded_integer(row[0], 100)
            b = bounded_integer(row[1], 100)
            if a is None or b is None:
                return False, f"format: invalid integer on supermarket line {i}"
            if not 1 <= a <= 100 or not 1 <= b <= 100:
                return False, f"range: values on supermarket line {i} must be 1..100"

        return True, ""
    except Exception:
        return False, "format: malformed input"
