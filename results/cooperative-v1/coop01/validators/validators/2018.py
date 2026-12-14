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

        def fields(line: str) -> list[str]:
            return [part for part in line.strip(" \t").replace("\t", " ").split(" ") if part]

        def bounded_integer(token: str, maximum: int) -> tuple[int | None, bool]:
            if not token:
                return None, False
            negative = token[0] == "-"
            start = 1 if token[0] in "+-" else 0
            if start == len(token):
                return None, False
            digits = token[start:]
            if any(ch < "0" or ch > "9" for ch in digits):
                return None, False
            canonical = digits.lstrip("0") or "0"
            if negative:
                return (-1 if canonical != "0" else 0), True
            limit = str(maximum)
            if len(canonical) > len(limit) or (
                len(canonical) == len(limit) and canonical > limit
            ):
                return maximum + 1, True
            return int(canonical), True

        if not lines:
            return False, "format: missing header"
        header = fields(lines[0])
        if len(header) != 3:
            return False, "format: header must contain three integers"

        parsed = []
        for token, maximum in zip(header, (10**18, 10**18, 10**4)):
            value, valid = bounded_integer(token, maximum)
            if not valid:
                return False, "format: malformed integer"
            parsed.append(value)

        n, m, q = parsed
        if not 1 <= n <= 10**18 or not 1 <= m <= 10**18 or not 1 <= q <= 10**4:
            return False, "range: header values out of bounds"
        if len(lines) != q + 1:
            return False, "count: expected exactly q query lines"

        for line in lines[1:]:
            query = fields(line)
            if len(query) != 4:
                return False, "format: each query must contain four integers"

            values = []
            for token in query:
                value, valid = bounded_integer(token, 10**18)
                if not valid:
                    return False, "format: malformed integer"
                values.append(value)

            sx, sy, ex, ey = values
            if sx not in (1, 2) or ex not in (1, 2):
                return False, "range: area index must be 1 or 2"
            if not 1 <= sy <= (n if sx == 1 else m):
                return False, "range: starting sector index out of bounds"
            if not 1 <= ey <= (n if ex == 1 else m):
                return False, "range: ending sector index out of bounds"

        return True, ""
    except Exception:
        return False, "format: malformed input"
