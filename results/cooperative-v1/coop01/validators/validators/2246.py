def validate(input_text: str) -> tuple[bool, str]:
    try:
        import re

        if not isinstance(input_text, str):
            return False, "format: input must be text"

        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: invalid line ending"
        if text.endswith("\n"):
            text = text[:-1]
        lines = text.split("\n")

        integer = r"[+-]?[0-9]+"
        n_match = re.fullmatch(r"[ \t]*(" + integer + r")[ \t]*", lines[0])
        if n_match is None:
            return False, "format: expected one integer on the first line"

        try:
            n = int(n_match.group(1))
        except ValueError:
            return False, "range: n is out of range"
        if not 1 <= n <= 100000:
            return False, "range: n must be between 1 and 100000"
        if len(lines) != n:
            return False, "count: expected exactly n-1 road lines"

        edge_pattern = re.compile(
            r"[ \t]*(" + integer + r")[ \t]+(" + integer + r")[ \t]*"
        )
        parent = list(range(n + 1))
        size = [1] * (n + 1)

        def find(x: int) -> int:
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        for line_number, line in enumerate(lines[1:], start=2):
            match = edge_pattern.fullmatch(line)
            if match is None:
                return False, f"format: invalid road line {line_number}"
            try:
                u = int(match.group(1))
                v = int(match.group(2))
            except ValueError:
                return False, f"range: endpoint on line {line_number} is out of range"

            if not (1 <= u <= n and 1 <= v <= n):
                return False, f"range: endpoint on line {line_number} is outside 1..n"
            if u == v:
                return False, f"distinctness: road on line {line_number} is a self-loop"

            ru, rv = find(u), find(v)
            if ru == rv:
                return False, f"structure: road on line {line_number} creates a cycle"
            if size[ru] < size[rv]:
                ru, rv = rv, ru
            parent[rv] = ru
            size[ru] += size[rv]

        root = find(1)
        if any(find(city) != root for city in range(2, n + 1)):
            return False, "structure: roads are not connected"
        return True, ""
    except Exception:
        return False, "format: malformed input"
