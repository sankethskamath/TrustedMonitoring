def validate(input_text: str) -> tuple[bool, str]:
    import re

    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        if "\r" in input_text:
            input_text = input_text.replace("\r\n", "\n")
            if "\r" in input_text:
                return False, "format: invalid line ending"

        if input_text.endswith("\n"):
            input_text = input_text[:-1]
        lines = input_text.split("\n")
        if len(lines) < 2:
            return False, "format: missing required lines"

        def fields(line):
            stripped = line.strip(" \t")
            return [] if not stripped else re.split(r"[ \t]+", stripped)

        def parse_int(token):
            if re.fullmatch(r"[+-]?[0-9]+", token) is None:
                return None
            try:
                return int(token)
            except ValueError:
                return None

        first = fields(lines[0])
        if len(first) != 2:
            return False, "format: first line must contain exactly two integers"
        n = parse_int(first[0])
        m = parse_int(first[1])
        if n is None or m is None:
            return False, "format: invalid integer on first line"
        if not (1 <= n <= 300000 and 1 <= m <= 300000):
            return False, "range: n and m must be between 1 and 300000"

        if len(lines) != m + 2:
            return False, "count: expected exactly m edge lines after the label string"

        labels = lines[1]
        if len(labels) != n or re.fullmatch(r"[a-z]+", labels) is None:
            return False, "alphabet: label string must contain exactly n lowercase English letters"

        for line in lines[2:]:
            edge = fields(line)
            if len(edge) != 2:
                return False, "format: each edge line must contain exactly two integers"
            x = parse_int(edge[0])
            y = parse_int(edge[1])
            if x is None or y is None:
                return False, "format: invalid integer in edge line"
            if not (1 <= x <= n and 1 <= y <= n):
                return False, "range: edge endpoint is outside 1..n"

        return True, ""
    except Exception:
        return False, "format: malformed input"
