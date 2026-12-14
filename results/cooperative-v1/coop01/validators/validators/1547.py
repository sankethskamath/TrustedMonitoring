def validate(input_text: str) -> tuple[bool, str]:
    try:
        import re

        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: invalid line ending"

        lines = text.split("\n")
        if lines and lines[-1] == "":
            lines.pop()

        line_pattern = re.compile(
            r"[ \t\v\f]*[0-9]+(?:[ \t\v\f]+[0-9]+)*[ \t\v\f]*"
        )

        def fields(line):
            if not line_pattern.fullmatch(line):
                return None
            return re.findall(r"[0-9]+", line)

        def bounded_integer(token, limit):
            value = token.lstrip("0") or "0"
            limit_text = str(limit)
            if len(value) > len(limit_text):
                return None
            if len(value) == len(limit_text) and value > limit_text:
                return None
            return int(value)

        if not lines:
            return False, "format: missing header"
        header = fields(lines[0])
        if header is None or len(header) != 3:
            return False, "format: header must contain three integers"

        n = bounded_integer(header[0], 5000)
        m = bounded_integer(header[1], 5000)
        k = bounded_integer(header[2], 100000)
        if n is None or m is None or k is None:
            return False, "range: header value exceeds its maximum"
        if n < 1 or m < 1 or k < 1:
            return False, "range: header value below its minimum"
        if n * m > 100000:
            return False, "range: n*m exceeds 100000"

        if len(lines) != k + 1:
            return False, "count: expected exactly k query lines"

        for i, line in enumerate(lines[1:], 1):
            query = fields(line)
            if query is None or len(query) != 3:
                return False, f"format: query line {i} must contain three integers"

            kind = bounded_integer(query[0], 2)
            if kind is None or kind < 1:
                return False, f"range: invalid query type on line {i}"

            coordinate_limit = n if kind == 1 else m
            coordinate = bounded_integer(query[1], coordinate_limit)
            if coordinate is None or coordinate < 1:
                return False, f"range: invalid coordinate on query line {i}"

            color = bounded_integer(query[2], 1000000000)
            if color is None or color < 1:
                return False, f"range: invalid color on query line {i}"

        return True, ""
    except Exception:
        return False, "format: malformed input"
