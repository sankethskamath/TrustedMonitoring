def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        lines = input_text.split("\n")
        if input_text.endswith("\n"):
            lines.pop()

        def tokens_on_line(line: str):
            if line.endswith("\r"):
                line = line[:-1]
            if any(not ("0" <= c <= "9" or c in " \t") for c in line):
                return None
            return line.split()

        def number(token: str) -> int:
            value = 0
            cap = 1_000_000_001
            for c in token:
                value = min(cap, value * 10 + ord(c) - ord("0"))
            return value

        if not lines:
            return False, "format: missing test count"
        first = tokens_on_line(lines[0])
        if first is None or len(first) != 1:
            return False, "format: first line must contain one ASCII integer"
        t = number(first[0])
        if not 1 <= t <= 1000:
            return False, "range: test count must be from 1 to 1000"
        if len(lines) != 1 + 2 * t:
            return False, "count: expected exactly two lines per test case"

        total_k = 0
        for i in range(t):
            header = tokens_on_line(lines[1 + 2 * i])
            if header is None or len(header) != 3:
                return False, "format: each test header must contain three ASCII integers"
            n, s, k = (number(x) for x in header)

            if not 2 <= n <= 1_000_000_000:
                return False, "range: n must be from 2 to 1000000000"
            if not 1 <= s <= n:
                return False, "range: s must be from 1 to n"
            if not 1 <= k <= min(n - 1, 1000):
                return False, "range: k must be from 1 to min(n-1, 1000)"

            closed = tokens_on_line(lines[2 + 2 * i])
            if closed is None or len(closed) != k:
                return False, "count: restaurant line must contain exactly k ASCII integers"

            floors = [number(x) for x in closed]
            if any(not 1 <= floor <= n for floor in floors):
                return False, "range: closed restaurant floor must be from 1 to n"
            if len(set(floors)) != k:
                return False, "distinctness: closed restaurant floors must be distinct"

            total_k += k
            if total_k > 1000:
                return False, "count: sum of k over test cases must not exceed 1000"

        return True, ""
    except Exception:
        return False, "format: malformed input"
