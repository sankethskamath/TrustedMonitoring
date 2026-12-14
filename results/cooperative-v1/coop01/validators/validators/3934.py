def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"

    lines = text.split("\n")
    if lines and lines[-1] == "" and text.endswith("\n"):
        lines.pop()

    def parse_line(line):
        for char in line:
            if char not in " \t+-" and not ("0" <= char <= "9"):
                return None
        tokens = line.split()
        values = []
        for token in tokens:
            pos = 0
            sign = 1
            if token and token[0] in "+-":
                if token[0] == "-":
                    sign = -1
                pos = 1
            if pos == len(token):
                return None
            value = 0
            for char in token[pos:]:
                if not ("0" <= char <= "9"):
                    return None
                value = min(1000001, value * 10 + ord(char) - ord("0"))
            values.append(sign * value)
        return values

    if not lines:
        return False, "format: missing input"
    first = parse_line(lines[0])
    if first is None or len(first) != 1:
        return False, "format: first line must contain one integer"
    n = first[0]
    if not 2 <= n <= 100000:
        return False, "range: n must be between 2 and 100000"
    if len(lines) != n:
        return False, "count: expected exactly n-1 edge lines"

    parent = list(range(n + 1))
    size = [1] * (n + 1)

    def find(node):
        while parent[node] != node:
            parent[node] = parent[parent[node]]
            node = parent[node]
        return node

    seen_edges = set()
    for i in range(1, n):
        fields = parse_line(lines[i])
        if fields is None or len(fields) != 2:
            return False, f"format: edge line {i + 1} must contain two integers"
        u, v = fields
        if not (1 <= u <= n and 1 <= v <= n):
            return False, f"range: edge endpoint on line {i + 1} is outside 1..n"
        if u == v:
            return False, f"range: edge on line {i + 1} must have distinct endpoints"

        edge = (min(u, v), max(u, v))
        if edge in seen_edges:
            return False, f"distinctness: duplicate edge on line {i + 1}"
        seen_edges.add(edge)

        root_u, root_v = find(u), find(v)
        if root_u == root_v:
            return False, f"structure: cycle found at edge line {i + 1}"
        if size[root_u] < size[root_v]:
            root_u, root_v = root_v, root_u
        parent[root_v] = root_u
        size[root_u] += size[root_v]

    root = find(1)
    if any(find(node) != root for node in range(2, n + 1)):
        return False, "structure: edges do not form a connected tree"
    return True, ""
