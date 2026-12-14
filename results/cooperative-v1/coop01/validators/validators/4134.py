def validate(input_text: str) -> tuple[bool, str]:
    import re

    def fail(reason: str) -> tuple[bool, str]:
        return False, reason

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return fail("format: invalid line ending")

    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()

    if not lines:
        return fail("format: missing first line")

    pattern = r"[ \t]*[+-]?[0-9]+(?:[ \t]+[+-]?[0-9]+)*[ \t]*"

    def parse_line(line: str, expected: int, label: str):
        if not re.fullmatch(pattern, line):
            return None, f"format: invalid {label}"
        tokens = re.findall(r"[+-]?[0-9]+", line)
        if len(tokens) != expected:
            return None, f"count: {label} must contain {expected} integers"
        return tokens, ""

    def bounded_integer(token: str, upper: int):
        negative = token.startswith("-")
        digits = token[1:] if token[:1] in "+-" else token
        magnitude = digits.lstrip("0") or "0"
        if negative and magnitude != "0":
            return None
        bound = str(upper)
        if len(magnitude) > len(bound) or (
            len(magnitude) == len(bound) and magnitude > bound
        ):
            return None
        return int(magnitude)

    first, error = parse_line(lines[0], 3, "first line")
    if error:
        return fail(error)

    n = bounded_integer(first[0], 20)
    m = bounded_integer(first[1], 20)
    k = bounded_integer(first[2], 10**18)
    if n is None or n < 1 or m is None or m < 1:
        return fail("range: n and m must be between 1 and 20")
    if k is None:
        return fail("range: k must be between 0 and 10^18")

    if len(lines) != n + 1:
        return fail(f"count: expected {n} grid rows")

    for i in range(1, n + 1):
        row, error = parse_line(lines[i], m, f"grid row {i}")
        if error:
            return fail(error)
        for token in row:
            if bounded_integer(token, 10**18) is None:
                return fail(f"range: grid value in row {i} must be between 0 and 10^18")

    return True, ""
