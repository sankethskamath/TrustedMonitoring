import re


def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        input_text = input_text.replace("\r\n", "\n")
        if "\r" in input_text:
            return False, "format: invalid line ending"
        if input_text.endswith("\n"):
            input_text = input_text[:-1]

        lines = input_text.split("\n")
        if len(lines) < 2:
            return False, "format: missing input lines"

        def fields(line):
            line = line.strip(" \t")
            return re.split(r"[ \t]+", line) if line else []

        def parse_int(token):
            if re.fullmatch(r"[0-9]+", token) is None:
                return None
            return int(token)

        first = fields(lines[0])
        if len(first) != 2:
            return False, "format: first line must contain exactly two integers"
        n = parse_int(first[0])
        k = parse_int(first[1])
        if n is None or k is None:
            return False, "format: invalid integer on first line"
        if not 1 <= n <= 200 or not 1 <= k <= 200:
            return False, "range: n and k must be between 1 and 200"

        if len(lines) != n + 1:
            return False, "count: expected one weight line and n-1 edge lines"

        weight_fields = fields(lines[1])
        if len(weight_fields) != n:
            return False, "count: weight line must contain exactly n integers"
        for token in weight_fields:
            weight = parse_int(token)
            if weight is None:
                return False, "format: invalid weight integer"
            if not 1 <= weight <= 100000:
                return False, "range: weights must be between 1 and 100000"

        parent = list(range(n + 1))
        size = [1] * (n + 1)

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        for i in range(n - 1):
            edge_fields = fields(lines[i + 2])
            if len(edge_fields) != 2:
                return False, "format: each edge line must contain exactly two integers"
            u = parse_int(edge_fields[0])
            v = parse_int(edge_fields[1])
            if u is None or v is None:
                return False, "format: invalid edge integer"
            if not (1 <= u <= n and 1 <= v <= n):
                return False, "range: edge endpoint outside 1..n"
            if u == v:
                return False, "structure: self-loop in tree"

            ru, rv = find(u), find(v)
            if ru == rv:
                return False, "structure: edges contain a cycle or duplicate"
            if size[ru] < size[rv]:
                ru, rv = rv, ru
            parent[rv] = ru
            size[ru] += size[rv]

        root = find(1)
        if any(find(v) != root for v in range(2, n + 1)):
            return False, "structure: graph is disconnected"

        return True, ""
    except Exception:
        return False, "format: malformed input"
