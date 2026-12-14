def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    try:
        lines = input_text.split("\n")
        if lines and lines[-1] == "":
            lines.pop()

        def fields(line):
            if line.endswith("\r"):
                line = line[:-1]
            line = line.strip(" \t")
            if not line:
                return None
            return __import__("re").split(r"[ \t]+", line)

        def number(token, upper):
            if not token or any(c < "0" or c > "9" for c in token):
                return None
            normalized = token.lstrip("0") or "0"
            limit = str(upper)
            if len(normalized) > len(limit) or (
                len(normalized) == len(limit) and normalized > limit
            ):
                return -1
            return int(normalized)

        if not lines:
            return False, "format: missing input"

        first = fields(lines[0])
        if first is None or len(first) != 1:
            return False, "format: first line must contain one integer"
        n = number(first[0], 100000)
        if n is None:
            return False, "format: invalid shop count"
        if n == -1 or n < 1:
            return False, "range: shop count must be between 1 and 100000"

        if len(lines) < 3:
            return False, "format: missing required lines"

        prices = fields(lines[1])
        if prices is None or len(prices) != n:
            return False, "count: price line must contain exactly n integers"
        for token in prices:
            value = number(token, 100000)
            if value is None:
                return False, "format: invalid price"
            if value == -1 or value < 1:
                return False, "range: prices must be between 1 and 100000"

        third = fields(lines[2])
        if third is None or len(third) != 1:
            return False, "format: third line must contain one integer"
        q = number(third[0], 100000)
        if q is None:
            return False, "format: invalid query count"
        if q == -1 or q < 1:
            return False, "range: query count must be between 1 and 100000"

        if len(lines) != q + 3:
            return False, "count: expected exactly q query lines"
        for line in lines[3:]:
            query = fields(line)
            if query is None or len(query) != 1:
                return False, "format: each query line must contain one integer"
            value = number(query[0], 10**9)
            if value is None:
                return False, "format: invalid query amount"
            if value == -1 or value < 1:
                return False, "range: query amounts must be between 1 and 1000000000"

        return True, ""
    except Exception:
        return False, "format: malformed input"
