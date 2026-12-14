def validate(input_text: str) -> tuple[bool, str]:
    import re

    def fail(category, message):
        return False, f"{category}: {message}"

    try:
        if not isinstance(input_text, str):
            return fail("format", "input must be text")

        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return fail("format", "invalid line ending")
        if text.endswith("\n"):
            text = text[:-1]
        lines = text.split("\n")
        if not lines or any(not line for line in lines):
            return fail("format", "missing or blank line")

        row_pattern = re.compile(r"[+-]?[0-9]+(?: +[+-]?[0-9]+)*")

        def parse_row(line, expected_fields):
            if not row_pattern.fullmatch(line):
                return None
            fields = line.split()
            if len(fields) != expected_fields:
                return None
            try:
                return [int(field, 10) for field in fields]
            except (ValueError, OverflowError):
                return None

        first = parse_row(lines[0], 3)
        if first is None:
            return fail("format", "first line must contain N M S")
        n, m, s = first

        if not 2 <= n <= 50:
            return fail("range", "N must be between 2 and 50")
        if not n - 1 <= m <= 100:
            return fail("range", "M must be between N-1 and 100")
        if not 0 <= s <= 10**9:
            return fail("range", "S must be between 0 and 10^9")
        if len(lines) != 1 + m + n:
            return fail("count", "expected exactly M railroad lines and N exchange lines")

        adjacency = [[] for _ in range(n)]
        seen_edges = set()

        for i in range(m):
            row = parse_row(lines[1 + i], 4)
            if row is None:
                return fail("format", f"railroad line {i + 1} must contain four integers")
            u, v, a, b = row
            if not (1 <= u < v <= n):
                return fail("range", f"railroad {i + 1} endpoints must satisfy 1 <= U < V <= N")
            if not 1 <= a <= 50:
                return fail("range", f"railroad {i + 1} fare must be between 1 and 50")
            if not 1 <= b <= 10**9:
                return fail("range", f"railroad {i + 1} travel time must be between 1 and 10^9")
            edge = (u, v)
            if edge in seen_edges:
                return fail("distinctness", "duplicate railroad endpoint pair")
            seen_edges.add(edge)
            adjacency[u - 1].append(v - 1)
            adjacency[v - 1].append(u - 1)

        for i in range(n):
            row = parse_row(lines[1 + m + i], 2)
            if row is None:
                return fail("format", f"exchange line {i + 1} must contain two integers")
            c, d = row
            if not 1 <= c <= 10**9:
                return fail("range", f"exchange rate C_{i + 1} must be between 1 and 10^9")
            if not 1 <= d <= 10**9:
                return fail("range", f"exchange time D_{i + 1} must be between 1 and 10^9")

        visited = {0}
        stack = [0]
        while stack:
            city = stack.pop()
            for neighbor in adjacency[city]:
                if neighbor not in visited:
                    visited.add(neighbor)
                    stack.append(neighbor)
        if len(visited) != n:
            return fail("promise", "every city must be reachable from City 1")

        return True, ""
    except Exception:
        return False, "format: malformed input"
