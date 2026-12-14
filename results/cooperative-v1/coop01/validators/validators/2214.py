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
            return False, "format: missing header"

        header = lines[0]
        parts = header.split()
        if (
            not parts
            or len(parts) != 2
            or any(not part.isascii() or not part.isdigit() for part in parts)
        ):
            return False, "format: expected two ASCII integers on the first line"

        def parse_bounded_decimal(s: str) -> int:
            significant = s.lstrip("0") or "0"
            if len(significant) > 7:
                return 1_000_001
            return int(significant)

        n = parse_bounded_decimal(parts[0])
        m = parse_bounded_decimal(parts[1])
        if not (1 <= n <= 10**6 and 1 <= m <= 10**6):
            return False, "range: n and m must be between 1 and 1000000"
        if n > m:
            return False, "range: n must not exceed m"
        if n * m > 10**6:
            return False, "range: n times m must not exceed 1000000"

        if len(lines) != n + 1:
            return False, "count: expected exactly n matrix rows"

        for row in lines[1:]:
            if len(row) != m:
                return False, "format: each matrix row must contain exactly m characters"
            if any(ch not in "01" for ch in row):
                return False, "alphabet: matrix rows may contain only 0 and 1"

        return True, ""
    except Exception:
        return False, "format: malformed input"
