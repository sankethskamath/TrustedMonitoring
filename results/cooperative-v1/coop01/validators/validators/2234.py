def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: invalid line ending"

        lines = text.split("\n")
        if lines and lines[-1] == "" and text.endswith("\n"):
            lines.pop()

        def parse_line(line: str, count: int, line_no: int):
            parts = line.strip(" \t").split()
            if len(parts) != count:
                return None, f"format: line {line_no} must contain {count} integer(s)"
            values = []
            for part in parts:
                if not part or part[0] not in "+-0123456789":
                    return None, f"format: invalid integer on line {line_no}"
                digits = part[1:] if part[0] in "+-" else part
                if not digits or any(c not in "0123456789" for c in digits):
                    return None, f"format: invalid integer on line {line_no}"
                values.append(int(part))
            return values, ""

        if not lines:
            return False, "format: missing test count"
        first, error = parse_line(lines[0], 1, 1)
        if error:
            return False, error
        t = first[0]
        if not 1 <= t <= 6000:
            return False, "range: test count must be between 1 and 6000"
        if len(lines) != t + 1:
            return False, "count: expected exactly one line per test case"

        for i in range(1, t + 1):
            pair, error = parse_line(lines[i], 2, i + 1)
            if error:
                return False, error
            n, k = pair
            if not 0 <= n <= 10**6 or not 0 <= k <= 10**6:
                return False, f"range: n and k on line {i + 1} must be between 0 and 1000000"

        return True, ""
    except Exception:
        return False, "format: malformed input"
