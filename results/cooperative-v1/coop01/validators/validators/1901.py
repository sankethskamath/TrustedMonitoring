def validate(input_text: str) -> tuple[bool, str]:
    def fail(category: str, detail: str) -> tuple[bool, str]:
        return False, f"{category}: {detail}"

    try:
        if not isinstance(input_text, str):
            return fail("format", "input must be text")

        # Split only on LF; accept CRLF, but reject stray carriage returns.
        raw_lines = input_text.split("\n")
        if input_text.endswith("\n"):
            raw_lines.pop()
        lines = []
        for line in raw_lines:
            if line.endswith("\r"):
                line = line[:-1]
            if "\r" in line:
                return fail("format", "unexpected carriage return")
            if any(ch not in "0123456789+- \t" for ch in line):
                return fail("format", "line contains an invalid character")
            lines.append(line)

        def tokens_at(index: int, expected: int) -> list[str] | None:
            if index >= len(lines):
                return None
            parts = lines[index].split()
            if len(parts) != expected:
                return None
            for part in parts:
                if not part or any(ch not in "0123456789+-" for ch in part):
                    return None
                body = part[1:] if part[0] in "+-" else part
                if not body or any(ch not in "0123456789" for ch in body):
                    return None
            return parts

        def number(token: str) -> int:
            sign = ""
            body = token
            if body[0] in "+-":
                sign, body = body[0], body[1:]
            significant = body.lstrip("0")
            if not significant:
                return 0
            if len(significant) > 20:
                raise OverflowError
            return int(sign + significant)

        header = tokens_at(0, 2)
        if header is None:
            return fail("format", "first line must contain exactly two integers")
        try:
            n, m = map(number, header)
        except (ValueError, OverflowError):
            return fail("range", "header integer is outside the allowed range")
        if not (1 <= n <= 10**5 and 0 <= m <= 10**5):
            return fail("range", "n or m is outside its allowed range")

        if len(lines) != m + 2:
            return fail("count", "expected one cost line and exactly m edge lines")

        costs = tokens_at(1, n)
        if costs is None:
            return fail("format", "second line must contain exactly n integers")
        for token in costs:
            try:
                cost = number(token)
            except (ValueError, OverflowError):
                return fail("range", "cost is outside its allowed range")
            if not 0 <= cost <= 10**9:
                return fail("range", "cost is outside [0, 10^9]")

        edges = set()
        for i in range(m):
            parts = tokens_at(i + 2, 2)
            if parts is None:
                return fail("format", f"edge line {i + 1} must contain exactly two integers")
            try:
                x, y = map(number, parts)
            except (ValueError, OverflowError):
                return fail("range", f"endpoint on edge line {i + 1} is outside its allowed range")
            if not (1 <= x <= n and 1 <= y <= n):
                return fail("range", f"endpoint on edge line {i + 1} is outside [1, n]")
            if x == y:
                return fail("structure", f"edge line {i + 1} is a self-edge")
            edge = (min(x, y), max(x, y))
            if edge in edges:
                return fail("distinctness", "an undirected friend pair is listed more than once")
            edges.add(edge)

        return True, ""
    except Exception:
        return False, "format: malformed input"
