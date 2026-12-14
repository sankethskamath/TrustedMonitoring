import re


def validate(input_text: str) -> tuple[bool, str]:
    def fail(kind: str, detail: str) -> tuple[bool, str]:
        return False, f"{kind}: {detail}"

    try:
        if not isinstance(input_text, str):
            return fail("format", "input must be text")
        if "\r" in input_text.replace("\r\n", ""):
            return fail("format", "invalid line ending")

        text = input_text.replace("\r\n", "\n")
        if text.endswith("\n"):
            text = text[:-1]
        lines = text.split("\n")
        if not lines or not lines[0].strip(" \t"):
            return fail("format", "missing first line")

        int_re = re.compile(r"[+-]?[0-9]+\Z")

        def fields(line: str, count: int):
            parts = line.strip(" \t").split()
            if len(parts) != count or any(not int_re.fullmatch(p) for p in parts):
                return None
            return [int(p) for p in parts]

        header = fields(lines[0], 3)
        if header is None:
            return fail("format", "first line must contain three integers")
        n, px, py = header
        if not 3 <= n <= 100000:
            return fail("range", "vertex count must be between 3 and 100000")
        if len(lines) != n + 1:
            return fail("count", "expected exactly one line per vertex")

        coords = []
        for line in lines[1:]:
            pair = fields(line, 2)
            if pair is None:
                return fail("format", "each vertex line must contain two integers")
            x, y = pair
            if abs(x) > 1000000 or abs(y) > 1000000:
                return fail("range", "coordinates must have absolute value at most 1000000")
            coords.append((x, y))

        if abs(px) > 1000000 or abs(py) > 1000000:
            return fail("range", "coordinates must have absolute value at most 1000000")
        if len(set(coords)) != n:
            return fail("distinctness", "polygon vertices must be distinct")

        def cross(a, b, c):
            return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

        for i in range(n):
            if cross(coords[i - 1], coords[i], coords[(i + 1) % n]) == 0:
                return fail("promise", "three consecutive vertices are collinear")

        edges = [(coords[i], coords[(i + 1) % n]) for i in range(n)]

        def adjacent(i, j):
            return (i - j) % n in (1, n - 1)

        def on_segment(a, b, p):
            return (
                cross(a, b, p) == 0
                and min(a[0], b[0]) <= p[0] <= max(a[0], b[0])
                and min(a[1], b[1]) <= p[1] <= max(a[1], b[1])
            )

        def intersects(i, j):
            a, b = edges[i]
            c, d = edges[j]
            o1, o2 = cross(a, b, c), cross(a, b, d)
            o3, o4 = cross(c, d, a), cross(c, d, b)
            return (
                (o1 == 0 and on_segment(a, b, c))
                or (o2 == 0 and on_segment(a, b, d))
                or (o3 == 0 and on_segment(c, d, a))
                or (o4 == 0 and on_segment(c, d, b))
                or (o1 < 0 < o2 or o2 < 0 < o1)
                and (o3 < 0 < o4 or o4 < 0 < o3)
            )

        # Sweep nonvertical edges from left to right. The treap keeps active
        # edges ordered by height, with slope breaking ties at event abscissas.
        nonvertical = []
        vertical_at = {}
        starts_at = {}
        ends_at = {}
        for i, (a, b) in enumerate(edges):
            if a[0] == b[0]:
                vertical_at.setdefault(a[0], []).append(i)
            else:
                if a[0] > b[0]:
                    a, b = b, a
                nonvertical.append(i)
                starts_at.setdefault(a[0], []).append(i)
                ends_at.setdefault(b[0], []).append(i)

        xs = sorted(set(starts_at) | set(ends_at) | set(vertical_at))
        left = [-1] * n
        right = [-1] * n
        parent = [-1] * n
        priorities = [((i + 1) * 2654435761) & 0xFFFFFFFF for i in range(n)]
        root = -1
        sweep_x = 0

        def compare_height(i, j):
            a, b = edges[i]
            c, d = edges[j]
            dx1, dx2 = b[0] - a[0], d[0] - c[0]
            num1 = a[1] * dx1 + (sweep_x - a[0]) * (b[1] - a[1])
            num2 = c[1] * dx2 + (sweep_x - c[0]) * (d[1] - c[1])
            v = num1 * dx2 - num2 * dx1
            if v:
                return -1 if v < 0 else 1
            v = (b[1] - a[1]) * dx2 - (d[1] - c[1]) * dx1
            if v:
                return -1 if v < 0 else 1
            return (i > j) - (i < j)

        def compare_y_to(i, y):
            a, b = edges[i]
            dx = b[0] - a[0]
            num = a[1] * dx + (sweep_x - a[0]) * (b[1] - a[1])
            v = num - y * dx
            return (v > 0) - (v < 0)

        def rotate_left(x):
            nonlocal root
            y = right[x]
            right[x] = left[y]
            if left[y] != -1:
                parent[left[y]] = x
            parent[y] = parent[x]
            if parent[x] == -1:
                root = y
            elif x == left[parent[x]]:
                left[parent[x]] = y
            else:
                right[parent[x]] = y
            left[y] = x
            parent[x] = y

        def rotate_right(x):
            nonlocal root
            y = left[x]
            left[x] = right[y]
            if right[y] != -1:
                parent[right[y]] = x
            parent[y] = parent[x]
            if parent[x] == -1:
                root = y
            elif x == right[parent[x]]:
                right[parent[x]] = y
            else:
                left[parent[x]] = y
            right[y] = x
            parent[x] = y

        def predecessor(x):
            if left[x] != -1:
                x = left[x]
                while right[x] != -1:
                    x = right[x]
                return x
            while parent[x] != -1 and x == left[parent[x]]:
                x = parent[x]
            return parent[x]

        def successor(x):
            if right[x] != -1:
                x = right[x]
                while left[x] != -1:
                    x = left[x]
                return x
            while parent[x] != -1 and x == right[parent[x]]:
                x = parent[x]
            return parent[x]

        def insert(i):
            nonlocal root
            p = -1
            cur = root
            while cur != -1:
                p = cur
                if compare_height(i, cur) < 0:
                    cur = left[cur]
                else:
                    cur = right[cur]
            parent[i] = p
            left[i] = right[i] = -1
            if p == -1:
                root = i
            elif compare_height(i, p) < 0:
                left[p] = i
            else:
                right[p] = i
            while parent[i] != -1 and priorities[i] < priorities[parent[i]]:
                if i == left[parent[i]]:
                    rotate_right(parent[i])
                else:
                    rotate_left(parent[i])

        def remove(i):
            nonlocal root
            while left[i] != -1 or right[i] != -1:
                if right[i] == -1 or (
                    left[i] != -1 and priorities[left[i]] < priorities[right[i]]
                ):
                    rotate_right(i)
                else:
                    rotate_left(i)
            p = parent[i]
            if p == -1:
                root = -1
            elif i == left[p]:
                left[p] = -1
            else:
                right[p] = -1
            parent[i] = -1

        def bad_pair(i, j):
            return i != -1 and j != -1 and not adjacent(i, j) and intersects(i, j)

        for sweep_x in xs:
            # Add edges beginning here; check each new edge against its neighbors.
            for i in starts_at.get(sweep_x, ()):
                insert(i)
                p, s = predecessor(i), successor(i)
                if bad_pair(i, p) or bad_pair(i, s):
                    return fail("structure", "polygon edges intersect")

            # Check vertical edges against active nonvertical edges by height range.
            for vi in vertical_at.get(sweep_x, ()):
                a, b = edges[vi]
                lo, hi = sorted((a[1], b[1]))
                cur = root
                candidate = -1
                while cur != -1:
                    if compare_y_to(cur, lo) >= 0:
                        candidate = cur
                        cur = left[cur]
                    else:
                        cur = right[cur]
                while candidate != -1 and compare_y_to(candidate, hi) <= 0:
                    if bad_pair(vi, candidate):
                        return fail("structure", "polygon edges intersect")
                    candidate = successor(candidate)

            # Vertical edges at the same abscissa must not overlap.
            verts = vertical_at.get(sweep_x, ())
            intervals = sorted(
                (min(edges[i][0][1], edges[i][1][1]),
                 max(edges[i][0][1], edges[i][1][1]), i)
                for i in verts
            )
            for k in range(1, len(intervals)):
                if intervals[k][0] <= intervals[k - 1][1]:
                    return fail("structure", "polygon edges intersect")

            # Remove edges ending here and test the newly adjacent pair.
            for i in ends_at.get(sweep_x, ()):
                p, s = predecessor(i), successor(i)
                if bad_pair(p, s):
                    return fail("structure", "polygon edges intersect")
                remove(i)

        # The tied point must be strictly outside the polygon.
        inside = False
        p = (px, py)
        for a, b in edges:
            if on_segment(a, b, p):
                return fail("promise", "point P must be strictly outside the polygon")
            if (a[1] > py) != (b[1] > py):
                c = cross(a, b, p)
                if (b[1] > a[1] and c > 0) or (b[1] < a[1] and c < 0):
                    inside = not inside
        if inside:
            return fail("promise", "point P must be strictly outside the polygon")

        return True, ""
    except Exception:
        return False, "format: malformed input"
