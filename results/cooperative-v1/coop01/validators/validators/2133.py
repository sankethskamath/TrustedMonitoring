def validate(input_text: str) -> tuple[bool, str]:
    def fail(reason: str) -> tuple[bool, str]:
        return False, reason

    def tokens(line: str) -> list[str] | None:
        line = line.strip(" \t")
        if not line:
            return None
        parts = re.split(r"[ \t]+", line)
        if any(re.fullmatch(r"-?[0-9]+", part) is None for part in parts):
            return None
        return parts

    try:
        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return fail("format: invalid line ending")
        lines = text.split("\n")
        if lines and lines[-1] == "":
            lines.pop()

        if not lines:
            return fail("format: missing vertex count")
        first = tokens(lines[0])
        if first is None or len(first) != 1:
            return fail("format: expected one vertex count")

        try:
            n = int(first[0])
        except ValueError:
            return fail("range: invalid vertex count")
        if not 1 <= n <= 200_000:
            return fail("range: vertex count out of bounds")

        if len(lines) != n + 1:
            return fail("count: expected a color line and exactly n-1 edge lines")

        color_tokens = tokens(lines[1])
        if color_tokens is None or len(color_tokens) != n:
            return fail("count: expected exactly n colors")
        for color in color_tokens:
            try:
                value = int(color)
            except ValueError:
                return fail("range: color out of bounds")
            if value not in (0, 1):
                return fail("range: color out of bounds")

        parent = list(range(n))
        size = [1] * n

        def find(x: int) -> int:
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        seen: set[tuple[int, int]] = set()
        for i in range(2, len(lines)):
            edge = tokens(lines[i])
            if edge is None or len(edge) != 2:
                return fail("format: each edge line must contain exactly two integers")
            try:
                u, v = int(edge[0]), int(edge[1])
            except ValueError:
                return fail("range: edge endpoint out of bounds")
            if not (1 <= u <= n and 1 <= v <= n):
                return fail("range: edge endpoint out of bounds")
            if u == v:
                return fail("structure: self-loop")
            pair = (min(u, v), max(u, v))
            if pair in seen:
                return fail("distinctness: repeated edge")
            seen.add(pair)

            a, b = find(u - 1), find(v - 1)
            if a == b:
                return fail("structure: cycle")
            if size[a] < size[b]:
                a, b = b, a
            parent[b] = a
            size[a] += size[b]

        if len({find(i) for i in range(n)}) != 1:
            return fail("structure: tree is disconnected")
        return True, ""
    except Exception:
        return False, "format: malformed input"


import re
