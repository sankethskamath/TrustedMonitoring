def validate(input_text: str) -> tuple[bool, str]:
    import re

    if not isinstance(input_text, str):
        return False, "format: input must be text"

    parts = input_text.split("\n")
    if input_text.endswith("\n"):
        parts.pop()

    lines = []
    for i, line in enumerate(parts):
        if i < len(parts) - 1 and line.endswith("\r"):
            line = line[:-1]
        lines.append(line)

    def parse_line(line, count):
        pattern = r"[ \t]*[+-]?[0-9]+"
        pattern += r"(?:[ \t]+[+-]?[0-9]+)" * (count - 1)
        pattern += r"[ \t]*"
        if re.fullmatch(pattern, line) is None:
            return None
        return re.findall(r"[+-]?[0-9]+", line)

    def bounded_value(token, low, high):
        negative = token.startswith("-")
        digits = token.lstrip("+-").lstrip("0")
        if not digits:
            return 0 if low <= 0 <= high else None
        if len(digits) > 10:
            return None
        value = int(digits)
        if negative:
            value = -value
        return value if low <= value <= high else None

    if not lines:
        return False, "format: missing testcase count"
    tokens = parse_line(lines[0], 1)
    if tokens is None:
        return False, "format: expected one integer on the first line"
    t = bounded_value(tokens[0], 1, 100)
    if t is None:
        return False, "range: testcase count must be between 1 and 100"
    if len(lines) != 1 + 2 * t:
        return False, "count: expected exactly two lines per testcase"

    for case in range(t):
        xy_tokens = parse_line(lines[1 + 2 * case], 2)
        if xy_tokens is None:
            return False, "format: expected two integers for x and y"
        for token in xy_tokens:
            if bounded_value(token, 0, 10**9) is None:
                return False, "range: x and y must be between 0 and 10^9"

        cost_tokens = parse_line(lines[2 + 2 * case], 2)
        if cost_tokens is None:
            return False, "format: expected two integers for a and b"
        for token in cost_tokens:
            if bounded_value(token, 1, 10**9) is None:
                return False, "range: a and b must be between 1 and 10^9"

    return True, ""
