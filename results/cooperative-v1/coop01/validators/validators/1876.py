def validate(input_text: str) -> tuple[bool, str]:
    import re

    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"
    if text.endswith("\n"):
        text = text[:-1]
    lines = text.split("\n")

    def parse_line(line: str):
        stripped = line.strip(" \t")
        if not stripped:
            return None
        tokens = re.split(r"[ \t]+", stripped)
        values = []
        for token in tokens:
            if not re.fullmatch(r"[+-]?[0-9]+", token):
                return None
            try:
                values.append(int(token))
            except ValueError:
                return None
        return values

    if not lines:
        return False, "format: missing input"
    header = parse_line(lines[0])
    if header is None or len(header) != 2:
        return False, "format: expected two integers on the first line"

    n, k = header
    if not 2 <= n <= 100000 or not 2 <= k <= 100:
        return False, "range: n or k is out of bounds"
    if len(lines) != n:
        return False, "count: expected exactly n-1 edge lines"

    parent = list(range(n))
    size = [1] * n

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for i in range(1, n):
        edge = parse_line(lines[i])
        if edge is None or len(edge) != 3:
            return False, f"format: edge line {i} must contain three integers"
        u, v, color = edge
        if not (1 <= u <= n and 1 <= v <= n):
            return False, f"range: endpoint out of bounds on edge line {i}"
        if color not in (0, 1):
            return False, f"range: invalid edge color on line {i}"

        a, b = find(u - 1), find(v - 1)
        if a == b:
            return False, f"structure: cycle detected at edge line {i}"
        if size[a] < size[b]:
            a, b = b, a
        parent[b] = a
        size[a] += size[b]

    if any(find(i) != find(0) for i in range(n)):
        return False, "structure: graph is disconnected"
    return True, ""
