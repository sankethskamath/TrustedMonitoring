def validate(input_text: str) -> tuple[bool, str]:
    import re

    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        lines = input_text.split("\n")
        if lines and lines[-1] == "":
            lines.pop()  # Allow one ordinary trailing newline.
        lines = [line[:-1] if line.endswith("\r") else line for line in lines]

        def tokens(line):
            stripped = line.strip(" \t")
            if not stripped:
                return []
            return re.split(r"[ \t]+", stripped)

        def integer(token):
            if re.fullmatch(r"[+-]?[0-9]+", token) is None:
                return None
            return int(token)

        if not lines:
            return False, "format: missing input"

        first = tokens(lines[0])
        if len(first) != 2:
            return False, "format: expected N and M"
        n, m = integer(first[0]), integer(first[1])
        if n is None or m is None:
            return False, "format: N and M must be ASCII integers"
        if not 1 <= n <= 300:
            return False, "range: N must be from 1 to 300"
        if not 1 <= m <= 300:
            return False, "range: M must be from 1 to 300"

        if len(lines) != 3 + m:
            return False, "format: expected exactly three data lines followed by M edge lines"

        a_tokens = tokens(lines[1])
        b_tokens = tokens(lines[2])
        if len(a_tokens) != n or len(b_tokens) != n:
            return False, "count: expected exactly N values on each vertex-data line"

        a_values = [integer(token) for token in a_tokens]
        b_values = [integer(token) for token in b_tokens]
        if any(value is None for value in a_values + b_values):
            return False, "format: vertex values must be ASCII integers"
        if any(not 1 <= value <= 10**6 for value in a_values):
            return False, "range: each A_i must be from 1 to 1000000"
        if any(not -10**6 <= value <= 10**6 for value in b_values):
            return False, "range: each B_i must be from -1000000 to 1000000"

        edges = set()
        for line in lines[3:]:
            edge_tokens = tokens(line)
            if len(edge_tokens) != 2:
                return False, "format: each edge line must contain exactly two vertices"
            u, v = integer(edge_tokens[0]), integer(edge_tokens[1])
            if u is None or v is None:
                return False, "format: edge vertices must be ASCII integers"
            if not 1 <= u <= n or not 1 <= v <= n:
                return False, "range: edge vertices must be from 1 to N"
            if u == v:
                return False, "structure: self-loops are not allowed"
            edge = (min(u, v), max(u, v))
            if edge in edges:
                return False, "distinctness: multiple edges are not allowed"
            edges.add(edge)

        return True, ""
    except Exception:
        return False, "format: malformed input"
