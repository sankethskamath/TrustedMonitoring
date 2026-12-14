def validate(input_text: str) -> tuple[bool, str]:
    import re

    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: invalid line ending"

        lines = text.split("\n")
        if lines and lines[-1] == "":
            lines.pop()

        integer_line = re.compile(r"[ \t]*[+-]?[0-9]+(?:[ \t]+[+-]?[0-9]+)*[ \t]*")
        integer_token = re.compile(r"[+-]?[0-9]+")

        def parse_line(line):
            if not integer_line.fullmatch(line):
                return None
            return [int(token) for token in re.findall(r"[+-]?[0-9]+", line)]

        if not lines:
            return False, "count: missing header"

        header = parse_line(lines[0])
        if header is None:
            return False, "format: invalid header"
        if len(header) != 2:
            return False, "count: header must contain two integers"

        n, m = header
        if not 1 <= n <= 1000 or not 0 <= m <= 2000:
            return False, "range: n or m is outside its allowed range"
        if len(lines) != m + 2:
            return False, "count: expected one values line and exactly m edge lines"

        values = parse_line(lines[1])
        if values is None:
            return False, "format: invalid values line"
        if len(values) != n:
            return False, "count: values line must contain exactly n integers"
        if any(value < 0 or value > 100000 for value in values):
            return False, "range: a part value is outside 0..100000"

        edges = set()
        for i in range(m):
            edge = parse_line(lines[i + 2])
            if edge is None:
                return False, "format: invalid edge line"
            if len(edge) != 2:
                return False, "count: each edge line must contain two integers"
            x, y = edge
            if not (1 <= x <= n and 1 <= y <= n):
                return False, "range: edge endpoint is outside 1..n"
            if x == y:
                return False, "structure: self-ropes are not allowed"
            pair = (min(x, y), max(x, y))
            if pair in edges:
                return False, "distinctness: duplicate rope"
            edges.add(pair)

        return True, ""
    except Exception:
        return False, "format: malformed input"
