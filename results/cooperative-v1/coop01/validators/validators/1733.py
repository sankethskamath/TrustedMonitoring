import re

def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        had_final_newline = input_text.endswith("\n")
        lines = input_text.split("\n")
        if had_final_newline:
            lines.pop()

        for i, line in enumerate(lines):
            if line.endswith("\r") and (i < len(lines) - 1 or had_final_newline):
                line = line[:-1]
                lines[i] = line
            if "\r" in line:
                return False, "format: invalid line ending"

        def fields(line: str, count: int):
            pattern = r"[ \t]*[+-]?[0-9]+"
            pattern += r"(?:[ \t]+[+-]?[0-9]+)" * (count - 1)
            pattern += r"[ \t]*"
            if re.fullmatch(pattern, line) is None:
                return None
            return [int(token) for token in re.findall(r"[+-]?[0-9]+", line)]

        if not lines:
            return False, "format: missing first line"
        first = fields(lines[0], 3)
        if first is None:
            return False, "format: first line must contain three integers"

        n, x, y = first
        if not 1 <= n <= 300_000:
            return False, "range: n must be between 1 and 300000"
        if not (1 <= x <= n and 1 <= y <= n):
            return False, "range: special town index out of bounds"
        if x == y:
            return False, "distinctness: special towns must differ"

        if len(lines) != n:
            return False, "count: expected exactly n-1 road lines"

        parent = list(range(n + 1))
        size = [1] * (n + 1)

        def find(a):
            while parent[a] != a:
                parent[a] = parent[parent[a]]
                a = parent[a]
            return a

        for line in lines[1:]:
            edge = fields(line, 2)
            if edge is None:
                return False, "format: each road line must contain two integers"
            a, b = edge
            if not (1 <= a <= n and 1 <= b <= n):
                return False, "range: road endpoint out of bounds"
            if a == b:
                return False, "distinctness: road endpoints must differ"

            ra, rb = find(a), find(b)
            if ra == rb:
                return False, "structure: roads must form a tree"
            if size[ra] < size[rb]:
                ra, rb = rb, ra
            parent[rb] = ra
            size[ra] += size[rb]

        root = find(1)
        if any(find(v) != root for v in range(2, n + 1)):
            return False, "structure: roads must connect all towns"

        return True, ""
    except Exception:
        return False, "format: malformed input"
