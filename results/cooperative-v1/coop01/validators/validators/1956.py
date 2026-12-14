def validate(input_text: str) -> tuple[bool, str]:
    try:
        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: unexpected carriage return"
        if text.endswith("\n"):
            text = text[:-1]

        lines = text.split("\n")
        if not lines:
            return False, "format: missing input"

        def fields(line: str, expected: int, label: str):
            if any(ch not in "0123456789 \t" for ch in line):
                return None, f"format: invalid character in {label}"
            parts = line.split()
            if len(parts) != expected:
                return None, f"format: expected {expected} integer field(s) in {label}"
            return parts, ""

        first, error = fields(lines[0], 1, "first line")
        if error:
            return False, error
        token = first[0]
        significant = token.lstrip("0") or "0"
        if len(significant) > 6:
            return False, "range: t must be between 1 and 100000"
        t = int(significant)
        if not 1 <= t <= 100000:
            return False, "range: t must be between 1 and 100000"

        if len(lines) != t + 1:
            return False, "count: expected exactly t round lines"

        for i in range(1, t + 1):
            parts, error = fields(lines[i], 2, f"round line {i}")
            if error:
                return False, error

            values = []
            for token in parts:
                significant = token.lstrip("0") or "0"
                if len(significant) > 19:
                    return False, f"range: round {i} values must be between 1 and 10^18"
                values.append(int(significant))

            s, e = values
            if not (1 <= s <= e <= 10**18):
                return False, f"range: round {i} must satisfy 1 <= s <= e <= 10^18"

        return True, ""
    except Exception:
        return False, "format: malformed input"
