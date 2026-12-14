def validate(input_text: str) -> tuple[bool, str]:
    import re

    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        text = input_text.replace("\r\n", "\n").replace("\r", "\n")
        lines = text.split("\n")
        if lines and lines[-1] == "":
            lines.pop()

        integer_pattern = r"[ \t]*[+-]?[0-9]+[ \t]*"
        if not lines or re.fullmatch(integer_pattern, lines[0]) is None:
            return False, "format: expected n on the first line"

        n = int(lines[0].strip())
        if not 4 <= n <= 1000:
            return False, "range: n must be between 4 and 1000"
        if len(lines) != n + 2:
            return False, "count: expected n+1 coordinate lines"

        points = []
        pair_pattern = r"[ \t]*([+-]?[0-9]+)[ \t]+([+-]?[0-9]+)[ \t]*"
        for line in lines[1:]:
            match = re.fullmatch(pair_pattern, line)
            if match is None:
                return False, "format: each coordinate line must contain two integers"
            x, y = int(match.group(1)), int(match.group(2))
            if not (-10000 <= x <= 10000 and -10000 <= y <= 10000):
                return False, "range: coordinates must be between -10000 and 10000"
            points.append((x, y))

        if points[0] != points[-1]:
            return False, "structure: last point must equal the first point"
        if len(set(points[:-1])) != n:
            return False, "distinctness: vertices other than the closing point must be unique"
        if min(points[:-1], key=lambda point: (point[1], point[0])) != points[0]:
            return False, "order: first point must be southernmost, then westernmost"

        directions = []
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[i + 1]
            if x1 == x2 and y1 != y2:
                directions.append("V")
            elif y1 == y2 and x1 != x2:
                directions.append("H")
            else:
                return False, "structure: every section must be a nonzero cardinal segment"

        if directions[0] != "V" or points[1][1] <= points[0][1]:
            return False, "order: the first section must be directed north"
        for i in range(n):
            if directions[i] == directions[(i + 1) % n]:
                return False, "structure: adjacent sections must turn"

        def intersects(i, j):
            a, b = points[i], points[i + 1]
            c, d = points[j], points[j + 1]

            if directions[i] == "H" and directions[j] == "H":
                if a[1] != c[1]:
                    return False
                return max(min(a[0], b[0]), min(c[0], d[0])) <= min(
                    max(a[0], b[0]), max(c[0], d[0])
                )

            if directions[i] == "V" and directions[j] == "V":
                if a[0] != c[0]:
                    return False
                return max(min(a[1], b[1]), min(c[1], d[1])) <= min(
                    max(a[1], b[1]), max(c[1], d[1])
                )

            if directions[i] == "H":
                h1, h2, v1, v2 = a, b, c, d
            else:
                h1, h2, v1, v2 = c, d, a, b
            return (
                min(h1[0], h2[0]) <= v1[0] <= max(h1[0], h2[0])
                and min(v1[1], v2[1]) <= h1[1] <= max(v1[1], v2[1])
            )

        for i in range(n):
            for j in range(i + 1, n):
                if j == i + 1 or (i == 0 and j == n - 1):
                    continue
                if intersects(i, j):
                    return False, "structure: non-neighboring sections must not intersect"

        return True, ""
    except Exception:
        return False, "format: malformed input"
