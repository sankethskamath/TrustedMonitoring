def validate(input_text: str) -> tuple[bool, str]:
    try:
        parts = input_text.split("\n")
        if input_text.endswith("\n"):
            parts.pop()

        for i in range(len(parts) - 1):
            if parts[i].endswith("\r"):
                parts[i] = parts[i][:-1]

        def fields(line: str) -> list[str]:
            return [part for part in line.strip(" \t").replace("\t", " ").split(" ") if part]

        def parse_integer(token: str):
            if not token:
                return None
            digits = token[1:] if token[0] in "+-" else token
            if not digits or any(c < "0" or c > "9" for c in digits):
                return None
            normalized = digits.lstrip("0") or "0"
            if len(normalized) > 10:
                return None
            value = int(normalized)
            return -value if token[0] == "-" else value

        if not parts:
            return False, "format: missing query count"
        first = fields(parts[0])
        if len(first) != 1:
            return False, "format: expected one query count"
        q = parse_integer(first[0])
        if q is None or not 1 <= q <= 200_000:
            return False, "range: query count must be between 1 and 200000"
        if len(parts) != q + 1:
            return False, "count: expected exactly q query lines"

        counts = {0: 1}
        query_count = 0
        for line in parts[1:]:
            row = fields(line)
            if len(row) != 2 or row[0] not in ("+", "-", "?"):
                return False, "format: each query must contain an operation and integer"
            x = parse_integer(row[1])
            if x is None or not 1 <= x <= 1_000_000_000:
                return False, "range: query integer must be between 1 and 1000000000"

            if row[0] == "+":
                counts[x] = counts.get(x, 0) + 1
            elif row[0] == "-":
                if counts.get(x, 0) == 0:
                    return False, "promise: cannot erase an absent integer"
                counts[x] -= 1
            else:
                query_count += 1

        if query_count == 0:
            return False, "promise: at least one query must have type ?"
        return True, ""
    except Exception:
        return False, "format: malformed input"
