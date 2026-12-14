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

        def fields(line: str):
            if any(ch not in "0123456789+- \t" for ch in line):
                return None
            return line.split()

        q_fields = fields(lines[0])
        if q_fields is None or len(q_fields) != 1:
            return False, "format: first line must contain one integer"
        if not q_fields[0].isascii() or not q_fields[0].lstrip("+-").isdigit():
            return False, "format: invalid query count"
        q = int(q_fields[0])
        if not 1 <= q <= 100000:
            return False, "range: query count must be between 1 and 100000"
        if len(lines) != q + 1:
            return False, "count: expected exactly one line per query"

        for i, line in enumerate(lines[1:], 1):
            row = fields(line)
            if row is None or len(row) != 4:
                return False, f"format: query {i} must contain four integers"
            if any(not token.isascii() or not token.lstrip("+-").isdigit() for token in row):
                return False, f"format: invalid integer in query {i}"
            k, n, a, b = map(int, row)
            if not (1 <= k <= 10**9 and 1 <= n <= 10**9 and
                    1 <= b < a <= 10**9):
                return False, f"range: invalid values in query {i}"

        return True, ""
    except Exception:
        return False, "format: malformed input"
