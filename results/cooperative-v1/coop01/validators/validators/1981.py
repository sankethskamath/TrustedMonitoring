def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: invalid line ending"
        lines = text.split("\n")
        if lines and lines[-1] == "":
            lines.pop()

        def fields(line):
            stripped = line.strip(" \t")
            if not stripped:
                return None
            parts = stripped.split()
            if any(not part.isascii() or not part.isdigit() for part in parts):
                return None
            return parts

        if not lines:
            return False, "format: missing header"
        header = fields(lines[0])
        if header is None or len(header) != 2:
            return False, "format: header must contain two integers"

        try:
            n, m = map(int, header)
        except ValueError:
            return False, "format: invalid header integer"

        if not 2 <= n <= 10**5:
            return False, "range: n must be between 2 and 100000"
        if not 1 <= m <= n:
            return False, "range: m must be between 1 and n"
        if len(lines) != n + 1:
            return False, "count: expected one cat row and n-1 edge rows"

        cats = fields(lines[1])
        if cats is None or len(cats) != n:
            return False, "format: cat row must contain exactly n integers"
        if any(value not in ("0", "1") for value in cats):
            return False, "range: cat values must be 0 or 1"

        parent = list(range(n))
        size = [1] * n

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        for row in lines[2:]:
            edge = fields(row)
            if edge is None or len(edge) != 2:
                return False, "format: each edge row must contain two integers"
            try:
                x, y = map(int, edge)
            except ValueError:
                return False, "format: invalid edge integer"
            if not (1 <= x <= n and 1 <= y <= n):
                return False, "range: edge endpoint outside 1..n"
            if x == y:
                return False, "structure: self-loop in tree"

            a = find(x - 1)
            b = find(y - 1)
            if a == b:
                return False, "structure: edges contain a cycle or duplicate"
            if size[a] < size[b]:
                a, b = b, a
            parent[b] = a
            size[a] += size[b]

        root = find(0)
        if any(find(v) != root for v in range(n)):
            return False, "structure: edges are not connected"

        return True, ""
    except Exception:
        return False, "format: malformed input"
