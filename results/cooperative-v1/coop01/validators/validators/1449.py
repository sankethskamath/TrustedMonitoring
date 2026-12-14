import re

def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: invalid line ending"
        if text.endswith("\n"):
            text = text[:-1]
        lines = text.split("\n")

        token_pattern = re.compile(r"[+-]?[0-9]+")
        line_pattern = re.compile(
            r"[ \t]*[+-]?[0-9]+(?:[ \t]+[+-]?[0-9]+)*[ \t]*"
        )

        def parse_line(line):
            if not line_pattern.fullmatch(line):
                return None
            tokens = line.split()
            values = []
            for token in tokens:
                if not token_pattern.fullmatch(token):
                    return None
                sign = -1 if token.startswith("-") else 1
                digits = token.lstrip("+-").lstrip("0")
                if not digits:
                    values.append(0)
                elif len(digits) > 4:
                    values.append(sign * 1000000)
                else:
                    values.append(sign * int(digits))
            return values

        if not lines or lines[0] == "":
            return False, "format: missing test count"
        first = parse_line(lines[0])
        if first is None or len(first) != 1:
            return False, "format: first line must contain one integer"
        t = first[0]
        if not 1 <= t <= 100:
            return False, "range: test count must be between 1 and 100"
        if len(lines) != 1 + 2 * t:
            return False, "format: incorrect number of lines"

        pos = 1
        for _ in range(t):
            header = parse_line(lines[pos])
            if header is None or len(header) != 2:
                return False, "format: each test header must contain two integers"
            n, k = header
            if not 1 <= n <= 100 or not 1 <= k <= n:
                return False, "range: n or k is outside its allowed range"

            values = parse_line(lines[pos + 1])
            if values is None or len(values) != n:
                return False, "count: array must contain exactly n integers"
            if any(value < 0 or value > 100 for value in values):
                return False, "range: array values must be between 0 and 100"
            if any(values[i] > values[i + 1] for i in range(n - 1)):
                return False, "order: array must be non-decreasing"
            if values[-1] <= 0:
                return False, "promise: the last array value must be positive"
            pos += 2

        return True, ""
    except Exception:
        return False, "format: malformed input"
