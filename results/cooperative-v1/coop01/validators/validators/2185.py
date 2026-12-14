def validate(input_text: str) -> tuple[bool, str]:
    import re

    try:
        text = input_text.replace("\r\n", "\n")
        lines = text.split("\n")
        if lines and lines[-1] == "":
            lines.pop()

        def tokens(line):
            line = line.strip(" \t")
            return re.split(r"[ \t]+", line) if line else []

        def integer(token):
            if re.fullmatch(r"[+-]?[0-9]+", token) is None:
                return None
            sign = -1 if token.startswith("-") else 1
            digits = token.lstrip("+-").lstrip("0")
            if not digits:
                return 0
            if len(digits) > 12:
                return sign * 10**12
            return sign * int(digits)

        if not lines:
            return False, "format: missing test-count line"

        first = tokens(lines[0])
        if len(first) != 1:
            return False, "format: expected one test count"
        t = integer(first[0])
        if t is None:
            return False, "format: invalid test count"
        if not 1 <= t <= 20:
            return False, "range: test count must be between 1 and 20"
        if len(lines) != 1 + 3 * t:
            return False, "format: expected exactly three lines per test case"

        total_n = 0
        for case in range(t):
            base = 1 + 3 * case

            n_tokens = tokens(lines[base])
            if len(n_tokens) != 1:
                return False, "format: expected one array length"
            n = integer(n_tokens[0])
            if n is None:
                return False, "format: invalid array length"
            if not 1 <= n <= 100_000:
                return False, "range: array length must be between 1 and 100000"
            total_n += n
            if total_n > 100_000:
                return False, "range: sum of array lengths exceeds 100000"

            for offset, name in ((1, "a"), (2, "b")):
                row = tokens(lines[base + offset])
                if len(row) != n:
                    return False, f"count: array {name} must contain exactly n integers"
                for token in row:
                    value = integer(token)
                    if value is None:
                        return False, f"format: invalid integer in array {name}"
                    if not 1 <= value <= 1000:
                        return False, f"range: array {name} elements must be between 1 and 1000"

        return True, ""
    except Exception:
        return False, "format: malformed input"
