import re

def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str) or not input_text.isascii():
            return False, "format: input must contain only ASCII characters"

        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: invalid line ending"

        lines = text.split("\n")
        if lines and lines[-1] == "":
            lines.pop()

        int_token = r"[+-]?[0-9]+"
        first = re.fullmatch(
            rf"[ \t]*({int_token})[ \t]+({int_token})[ \t]+({int_token})[ \t]*",
            lines[0],
        ) if lines else None
        if first is None:
            return False, "format: expected n, m and k on the first line"

        n, m, k = map(int, first.groups())
        if not (3 <= n <= 1000 and 3 <= m <= 1000):
            return False, "range: n and m must be between 3 and 1000"
        if not (1 <= k <= min(n * m, 100_000)):
            return False, "range: k is outside the allowed bounds"
        if len(lines) != 1 + n + k:
            return False, "count: expected exactly n grid lines and k query lines"

        grid = lines[1:1 + n]
        for i, row in enumerate(grid):
            if len(row) != m or any(c not in ".*" for c in row):
                return False, "alphabet: each grid line must contain exactly m '.' or '*' symbols"
            if (i == 0 or i == n - 1) and row != "*" * m:
                return False, "promise: all border cells must be impassable"
        if any(grid[i][0] != "*" or grid[i][-1] != "*" for i in range(n)):
            return False, "promise: all border cells must be impassable"

        query_pattern = re.compile(
            rf"[ \t]*({int_token})[ \t]+({int_token})[ \t]*"
        )
        for line in lines[1 + n:]:
            match = query_pattern.fullmatch(line)
            if match is None:
                return False, "format: each query line must contain two integers"
            x, y = map(int, match.groups())
            if not (1 <= x <= n and 1 <= y <= m):
                return False, "range: query position is outside the grid"
            if grid[x - 1][y - 1] != ".":
                return False, "promise: every starting position must be empty"

        return True, ""
    except Exception:
        return False, "format: malformed input"
