import re


def validate(input_text: str) -> tuple[bool, str]:
    try:
        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: invalid line ending"
        if text.endswith("\n"):
            text = text[:-1]
        lines = text.split("\n")

        def parse_line(line: str, count: int):
            pattern = r"[ \t]*[+-]?[0-9]+(?:[ \t]+[+-]?[0-9]+){" + str(count - 1) + r"}[ \t]*"
            if re.fullmatch(pattern, line) is None:
                return None
            tokens = re.findall(r"[+-]?[0-9]+", line)
            values = []
            for token in tokens:
                negative = token.startswith("-")
                digits = token.lstrip("+-").lstrip("0") or "0"
                if len(digits) > 5:
                    value = 10001
                else:
                    value = int(digits)
                values.append(-value if negative else value)
            return values

        if len(lines) < 2:
            return False, "format: missing required lines"

        header = parse_line(lines[0], 2)
        if header is None:
            return False, "format: first line must contain two integers"
        n, m = header
        if not (1 <= n <= 10**4 and 1 <= m <= 10**4):
            return False, "range: n and m must be between 1 and 10000"
        if len(lines) != m + 2:
            return False, "count: expected one permutation line and exactly m query lines"

        permutation = parse_line(lines[1], n)
        if permutation is None:
            return False, "format: permutation line must contain exactly n integers"
        if any(not 1 <= value <= n for value in permutation):
            return False, "range: permutation values must be between 1 and n"
        if len(set(permutation)) != n:
            return False, "distinctness: permutation values must be distinct"

        for index in range(m):
            query = parse_line(lines[index + 2], 3)
            if query is None:
                return False, "format: each query line must contain exactly three integers"
            left, right, position = query
            if not (1 <= left <= position <= right <= n):
                return False, "range: each query must satisfy 1 <= l <= x <= r <= n"

        return True, ""
    except Exception:
        return False, "format: malformed input"
