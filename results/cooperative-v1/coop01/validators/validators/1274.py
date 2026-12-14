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

        def parse_line(line):
            if any(ch not in " \t+-0123456789" for ch in line):
                return None
            fields = line.split()
            values = []
            for field in fields:
                digits = field[1:] if field[:1] in ("+", "-") else field
                if not digits or any(ch < "0" or ch > "9" for ch in digits):
                    return None
                values.append(int(field))
            return values

        header = parse_line(lines[0])
        if header is None or len(header) != 2:
            return False, "format: expected N and M"
        n, m = header
        if not 1 <= n <= 10**5:
            return False, "range: N must be between 1 and 100000"
        if not 1 <= m <= 10**5:
            return False, "range: M must be between 1 and 100000"

        if len(lines) != n + 1:
            return False, "count: expected exactly N job lines"

        for i, line in enumerate(lines[1:], 1):
            row = parse_line(line)
            if row is None or len(row) != 2:
                return False, f"format: job line {i} must contain two integers"
            a, b = row
            if not 1 <= a <= 10**5:
                return False, f"range: A on job line {i} must be between 1 and 100000"
            if not 1 <= b <= 10**4:
                return False, f"range: B on job line {i} must be between 1 and 10000"

        return True, ""
    except Exception:
        return False, "format: malformed input"
