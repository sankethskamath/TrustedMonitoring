def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        normalized = input_text.replace("\r\n", "\n")
        if "\r" in normalized:
            return False, "format: invalid line ending"

        if any(ch not in " \t\n+-0123456789" for ch in normalized):
            return False, "format: invalid character"

        lines = normalized.split("\n")
        if lines and lines[-1] == "" and normalized.endswith("\n"):
            lines.pop()
        if len(lines) != 3:
            return False, "format: expected exactly three lines"

        def tokens(line: str) -> list[str]:
            return line.strip(" \t").split()

        first = tokens(lines[0])
        if len(first) != 3 or any(
            not token.lstrip("+-").isascii()
            or not token.lstrip("+-").isdigit()
            or token.count("+") + token.count("-") > 1
            or (token[0] in "+-" and len(token) == 1)
            for token in first
        ):
            return False, "format: first line must contain three integers"

        try:
            n, k, p = map(int, first)
        except (ValueError, OverflowError):
            return False, "range: invalid first-line integer"

        if not (1 <= n <= 1000 and n <= k <= 2000 and 1 <= p <= 10**9):
            return False, "range: n, k, or p is out of bounds"

        def parse_positions(line: str, expected: int, label: str):
            fields = tokens(line)
            if len(fields) != expected:
                return None, f"count: expected {expected} {label} positions"
            values = []
            for field in fields:
                digits = field.lstrip("+-")
                if (
                    not digits
                    or not digits.isascii()
                    or not digits.isdigit()
                    or field.count("+") + field.count("-") > 1
                    or (field[0] in "+-" and len(field) == 1)
                ):
                    return None, f"format: invalid {label} position"
                try:
                    value = int(field)
                except (ValueError, OverflowError):
                    return None, f"range: {label} position is out of bounds"
                if not 1 <= value <= 10**9:
                    return None, f"range: {label} position is out of bounds"
                values.append(value)
            if len(set(values)) != len(values):
                return None, f"distinctness: {label} positions must be distinct"
            return values, ""

        people, reason = parse_positions(lines[1], n, "people")
        if reason:
            return False, reason
        _, reason = parse_positions(lines[2], k, "key")
        if reason:
            return False, reason

        return True, ""
    except Exception:
        return False, "format: malformed input"
