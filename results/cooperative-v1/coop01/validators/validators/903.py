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
        if len(lines) != 2:
            return False, "format: expected exactly two input lines"

        def parse_line(line: str) -> list[int] | None:
            parts = line.split()
            if not parts:
                return None
            values = []
            for part in parts:
                start = 1 if part[:1] in ("+", "-") else 0
                if start == len(part) or not all("0" <= c <= "9" for c in part[start:]):
                    return None
                values.append(int(part))
            return values

        header = parse_line(lines[0])
        if header is None or len(header) != 2:
            return False, "format: expected two integers on the first line"
        n, k = header
        if not (1 <= n <= 200_000) or n % 2 == 0:
            return False, "range: n must be odd and between 1 and 200000"
        if not (1 <= k <= 1_000_000_000):
            return False, "range: k must be between 1 and 1000000000"

        values = parse_line(lines[1])
        if values is None or len(values) != n:
            return False, "count: second line must contain exactly n integers"
        if any(not (1 <= a <= 1_000_000_000) for a in values):
            return False, "range: array elements must be between 1 and 1000000000"

        return True, ""
    except Exception:
        return False, "format: malformed input"
