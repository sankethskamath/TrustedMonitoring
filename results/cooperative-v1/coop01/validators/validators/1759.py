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
        if not lines:
            return False, "format: missing input"

        def tokens_on_line(line):
            if not line or any(ch not in "0123456789 \t" for ch in line):
                return None
            tokens = line.split()
            return tokens if tokens else None

        def bounded_value(token, limit):
            significant = token.lstrip("0") or "0"
            limit_text = str(limit)
            if len(significant) > len(limit_text):
                return limit + 1
            return int(significant)

        first = tokens_on_line(lines[0])
        if first is None or len(first) != 2:
            return False, "format: first line must contain two integers"

        m = bounded_value(first[0], 50000)
        n = bounded_value(first[1], 5)
        if not (1 <= m <= 50000) or not (1 <= n <= 5):
            return False, "range: m or n is outside the allowed range"

        if len(lines) != m + 1:
            return False, "count: expected one line per picture"

        for i in range(1, m + 1):
            row = tokens_on_line(lines[i])
            if row is None or len(row) != n:
                return False, "format: picture line must contain n integers"
            for token in row:
                value = bounded_value(token, 1000)
                if not 1 <= value <= 1000:
                    return False, "range: painting time is outside the allowed range"

        return True, ""
    except Exception:
        return False, "format: malformed input"
