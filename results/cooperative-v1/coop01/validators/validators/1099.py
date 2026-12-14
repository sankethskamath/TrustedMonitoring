def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    raw_lines = input_text.split("\n")
    if raw_lines and raw_lines[-1] == "":
        raw_lines.pop()

    lines = []
    for i, line in enumerate(raw_lines):
        if i < len(raw_lines) - 1 and line.endswith("\r"):
            line = line[:-1]
        if "\r" in line:
            return False, "format: invalid line ending"
        lines.append(line)

    if not lines:
        return False, "format: missing input"

    import re

    integer_line = re.compile(r"[ \t]*[0-9]+[ \t]*\Z")
    edge_line = re.compile(r"[ \t]*[0-9]+[ \t]+[0-9]+[ \t]*\Z")

    if integer_line.fullmatch(lines[0]) is None:
        return False, "format: expected vertex count"
    n = int(lines[0].strip(" \t"))
    if not 3 <= n <= 200_000:
        return False, "range: vertex count must be between 3 and 200000"

    if len(lines) != n:
        return False, "count: expected exactly n-1 edge lines"

    parent = list(range(n + 1))
    size = [1] * (n + 1)

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    seen = set()
    for i in range(1, n):
        line = lines[i]
        if edge_line.fullmatch(line) is None:
            return False, "format: each edge line must contain two integers"
        u, v = map(int, line.split())
        if not (1 <= u <= n and 1 <= v <= n) or u == v:
            return False, "range: invalid edge endpoint"

        edge = (min(u, v), max(u, v))
        if edge in seen:
            return False, "distinctness: duplicate edge"
        seen.add(edge)

        ru, rv = find(u), find(v)
        if ru == rv:
            return False, "structure: edges contain a cycle"
        if size[ru] < size[rv]:
            ru, rv = rv, ru
        parent[rv] = ru
        size[ru] += size[rv]

    if len({find(v) for v in range(1, n + 1)}) != 1:
        return False, "structure: graph is disconnected"

    return True, ""
