import re


def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: invalid line ending"

        lines = text.split("\n")
        if lines and lines[-1] == "":
            lines.pop()

        def fields(line):
            stripped = line.strip(" \t")
            if not stripped:
                return None
            return re.split(r"[ \t]+", stripped)

        def read_int(token):
            if not token:
                return None
            value = 0
            for ch in token:
                if ch < "0" or ch > "9":
                    return None
                value = value * 10 + ord(ch) - ord("0")
            return value

        if not lines:
            return False, "format: missing input"

        first = fields(lines[0])
        if first is None or len(first) != 2:
            return False, "format: first line must contain exactly two integers"

        n = read_int(first[0])
        m = read_int(first[1])
        if n is None or m is None:
            return False, "format: invalid integer"
        if not 2 <= n <= 100 or not 1 <= m <= 100:
            return False, "range: n or m out of bounds"

        if len(lines) != m + 2:
            return False, "count: expected one array line and exactly m pair lines"

        arr = fields(lines[1])
        if arr is None or len(arr) != n:
            return False, "count: array line must contain exactly n integers"

        for token in arr:
            value = read_int(token)
            if value is None:
                return False, "format: invalid array integer"
            if not 1 <= value <= 10**9:
                return False, "range: array value out of bounds"

        seen = set()
        for k in range(m):
            pair = fields(lines[k + 2])
            if pair is None or len(pair) != 2:
                return False, "format: each pair line must contain exactly two integers"

            i = read_int(pair[0])
            j = read_int(pair[1])
            if i is None or j is None:
                return False, "format: invalid pair integer"
            if not (1 <= i < j <= n):
                return False, "range: pair indices must satisfy 1 <= i < j <= n"
            if (i + j) % 2 != 1:
                return False, "promise: pair index sum must be odd"

            edge = (i, j)
            if edge in seen:
                return False, "distinctness: good pairs must be distinct"
            seen.add(edge)

        return True, ""
    except Exception:
        return False, "format: malformed input"
