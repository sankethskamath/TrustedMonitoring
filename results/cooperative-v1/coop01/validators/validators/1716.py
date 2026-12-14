def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"
        if any(ord(ch) > 127 for ch in input_text):
            return False, "format: non-ASCII character"

        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: invalid line ending"
        if text.endswith("\n"):
            text = text[:-1]
        lines = text.split("\n")

        def parse_line(line):
            if not line or line[0] in " \t" or line[-1] in " \t":
                return None
            if any(ch not in "0123456789 \t" for ch in line):
                return None
            tokens = line.split()
            values = []
            for token in tokens:
                canonical = token.lstrip("0") or "0"
                values.append(int(canonical) if len(canonical) <= 9 else 1_000_000_000)
            return values

        header = parse_line(lines[0])
        if header is None or len(header) != 3:
            return False, "format: expected three integers on the first line"
        n, m, q = header
        if not 1 <= n <= 500 or not 1 <= m <= 200_000 or not 1 <= q <= 100_000:
            return False, "range: N, M, or Q is outside its allowed range"

        if len(lines) != 1 + m + q:
            return False, "count: incorrect number of input lines"

        for i in range(1, 1 + m):
            row = parse_line(lines[i])
            if row is None or len(row) != 2:
                return False, "format: each train line must contain two integers"
            left, right = row
            if not (1 <= left <= right <= n):
                return False, "range: train endpoints must satisfy 1 <= L <= R <= N"

        for i in range(1 + m, 1 + m + q):
            row = parse_line(lines[i])
            if row is None or len(row) != 2:
                return False, "format: each query line must contain two integers"
            left, right = row
            if not (1 <= left <= right <= n):
                return False, "range: query endpoints must satisfy 1 <= p <= q <= N"

        return True, ""
    except Exception:
        return False, "format: malformed input"
