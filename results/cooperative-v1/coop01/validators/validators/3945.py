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

        def tokens_on_line(line: str):
            if any(ch not in " \t+-0123456789" for ch in line):
                return None
            return line.split()

        def parse_integer(token: str):
            if not token:
                return None
            start = 1 if token[0] in "+-" else 0
            digits = token[start:]
            if not digits or any(ch < "0" or ch > "9" for ch in digits):
                return None
            significant = digits.lstrip("0") or "0"
            if len(significant) > 10:
                return None
            value = int(significant)
            return -value if token[0] == "-" else value

        if not lines:
            return False, "format: missing header"
        header = tokens_on_line(lines[0])
        if header is None or len(header) != 2:
            return False, "format: header must contain two integers"

        n = parse_integer(header[0])
        m = parse_integer(header[1])
        if n is None or m is None:
            return False, "format: invalid header integer"
        if not (1 <= n <= 1000 and 1 <= m <= 1000):
            return False, "range: n and m must be between 1 and 1000"

        if len(lines) != n + 1:
            return False, "count: expected exactly n matrix rows"

        for i in range(1, n + 1):
            row = tokens_on_line(lines[i])
            if row is None:
                return False, f"format: invalid character on row {i}"
            if len(row) != m:
                return False, f"count: row {i} must contain exactly m integers"
            for token in row:
                value = parse_integer(token)
                if value is None:
                    return False, f"format: invalid integer on row {i}"
                if not (1 <= value <= 10**9):
                    return False, f"range: matrix value on row {i} is out of bounds"

        return True, ""
    except Exception:
        return False, "format: malformed input"
