def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        lines = input_text.split("\n")
        if lines and lines[-1] == "":
            lines.pop()  # Allow one ordinary trailing newline.
        if not lines:
            return False, "format: missing query count"

        def fields(line: str):
            if line.endswith("\r"):
                line = line[:-1]  # Accept CRLF.
            if "\r" in line:
                return None
            stripped = line.strip(" \t")
            if not stripped:
                return None
            parts = __import__("re").split(r"[ \t]+", stripped)
            values = []
            for part in parts:
                if not part:
                    return None
                digits = part[1:] if part[:1] in ("+", "-") else part
                if not digits or any(ch < "0" or ch > "9" for ch in digits):
                    return None
                significant = digits.lstrip("0") or "0"
                if len(significant) > 10:
                    return None
                value = int(significant)
                if part.startswith("-"):
                    value = -value
                values.append(value)
            return values

        first = fields(lines[0])
        if first is None or len(first) != 1:
            return False, "format: expected one query count"
        n = first[0]
        if not 1 <= n <= 100:
            return False, "range: query count must be between 1 and 100"
        if len(lines) != n + 1:
            return False, "count: expected exactly n query lines"

        added = 0
        longest = 0
        for line_no, line in enumerate(lines[1:], 1):
            row = fields(line)
            if row is None or len(row) != 3:
                return False, f"format: query {line_no} must contain exactly three integers"
            kind, u, v = row
            if any(abs(x) > 10**9 for x in row):
                return False, f"range: integer out of bounds in query {line_no}"

            if kind == 1:
                if u >= v:
                    return False, f"order: interval endpoints must satisfy x < y in query {line_no}"
                length = v - u
                if added and length <= longest:
                    return False, f"order: interval lengths must strictly increase in query {line_no}"
                added += 1
                longest = length
            elif kind == 2:
                if u == v:
                    return False, f"distinctness: query indices must differ in query {line_no}"
                if u < 1 or v < 1 or u > added or v > added:
                    return False, f"range: query index refers to an interval not yet added in query {line_no}"
            else:
                return False, f"format: unknown query type in query {line_no}"

        return True, ""
    except Exception:
        return False, "format: malformed input"
