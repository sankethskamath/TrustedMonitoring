def validate(input_text: str) -> tuple[bool, str]:
    import re

    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"

    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()

    def tokens(line: str):
        if any(ch not in " \t+-0123456789" for ch in line):
            return None
        return line.split()

    def parse_integer(token: str):
        if re.fullmatch(r"[+-]?[0-9]+", token) is None:
            return None
        try:
            return int(token)
        except ValueError:
            return None

    if not lines:
        return False, "format: missing input"

    first = tokens(lines[0])
    if first is None or len(first) != 1:
        return False, "format: expected one integer for N"
    n = parse_integer(first[0])
    if n is None:
        return False, "format: invalid integer for N"
    if not 1 <= n <= 200000:
        return False, "range: N must be between 1 and 200000"

    if len(lines) != n + 1:
        return False, "count: expected one color line and N-1 edge lines"

    color_tokens = tokens(lines[1])
    if color_tokens is None or len(color_tokens) != n:
        return False, "format: color line must contain exactly N integers"
    for token in color_tokens:
        value = parse_integer(token)
        if value is None:
            return False, "format: invalid color integer"
        if not 1 <= value <= n:
            return False, "range: color must be between 1 and N"

    parent = list(range(n))
    size = [1] * n

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for line in lines[2:]:
        edge_tokens = tokens(line)
        if edge_tokens is None or len(edge_tokens) != 2:
            return False, "format: each edge line must contain exactly two integers"

        endpoints = []
        for token in edge_tokens:
            value = parse_integer(token)
            if value is None:
                return False, "format: invalid edge integer"
            if not 1 <= value <= n:
                return False, "range: edge endpoint must be between 1 and N"
            endpoints.append(value - 1)

        a, b = endpoints
        if a == b:
            return False, "structure: tree edge cannot be a self-loop"
        ra, rb = find(a), find(b)
        if ra == rb:
            return False, "structure: edges contain a cycle"
        if size[ra] < size[rb]:
            ra, rb = rb, ra
        parent[rb] = ra
        size[ra] += size[rb]

    return True, ""
