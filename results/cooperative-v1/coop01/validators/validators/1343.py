def validate(input_text: str) -> tuple[bool, str]:
    import re

    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: invalid line ending"
        if text.endswith("\n"):
            text = text[:-1]
        lines = text.split("\n")

        def parse_line(line: str, expected: int, label: str):
            pattern = r"[ \t]*[+-]?[0-9]+(?:[ \t]+[+-]?[0-9]+){" + str(expected - 1) + r"}[ \t]*"
            if expected < 1 or re.fullmatch(pattern, line, flags=re.ASCII) is None:
                return None
            try:
                return [int(token) for token in line.split()]
            except (ValueError, OverflowError):
                return None

        header = parse_line(lines[0], 3, "header")
        if header is None:
            return False, "format: expected three integers on the first line"

        n, m, k = header
        if not (1 <= n <= 100_000 and 1 <= m <= 100_000 and 0 <= k <= n):
            return False, "range: n, m, or k is out of bounds"

        expected_lines = 1 + m + (1 if k > 0 else 0)
        if len(lines) != expected_lines:
            return False, "count: incorrect number of input lines"

        for i in range(1, m + 1):
            road = parse_line(lines[i], 3, "road")
            if road is None:
                return False, "format: each road line must contain three integers"
            u, v, length = road
            if not (1 <= u <= n and 1 <= v <= n and 1 <= length <= 1_000_000_000):
                return False, "range: road endpoint or length is out of bounds"
            if u == v:
                return False, "structure: road endpoints must differ"

        if k > 0:
            storages = parse_line(lines[-1], k, "storages")
            if storages is None:
                return False, "format: storage line must contain k integers"
            if any(city < 1 or city > n for city in storages):
                return False, "range: storage city is out of bounds"
            if len(set(storages)) != k:
                return False, "distinctness: storage cities must be distinct"

        return True, ""
    except Exception:
        return False, "format: malformed input"
