def validate(input_text: str) -> tuple[bool, str]:
    import re

    def fail(reason: str) -> tuple[bool, str]:
        return False, reason

    if not isinstance(input_text, str):
        return fail("format: input must be text")

    lines = input_text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()  # Allow one ordinary trailing newline.
    lines = [line[:-1] if line.endswith("\r") else line for line in lines]

    integer_line = re.compile(r"[ \t]*[+-]?[0-9]+(?:[ \t]+[+-]?[0-9]+)*[ \t]*\Z")
    if not lines or not integer_line.fullmatch(lines[0]):
        return fail("format: expected n and m on the first line")

    try:
        header = [int(token) for token in lines[0].split()]
    except (ValueError, OverflowError):
        return fail("format: invalid integer in header")
    if len(header) != 2:
        return fail("format: first line must contain exactly two integers")

    n, m = header
    if not 1 <= n <= 100 or not 0 <= m <= 10**4:
        return fail("range: n or m is out of bounds")
    if len(lines) != m + 1:
        return fail("count: expected exactly m debt lines")

    seen = set()
    for i, line in enumerate(lines[1:], 1):
        if not integer_line.fullmatch(line):
            return fail(f"format: invalid debt line {i}")
        try:
            values = [int(token) for token in line.split()]
        except (ValueError, OverflowError):
            return fail(f"format: invalid integer on debt line {i}")
        if len(values) != 3:
            return fail(f"format: debt line {i} must contain exactly three integers")

        a, b, c = values
        if not (1 <= a <= n and 1 <= b <= n and 1 <= c <= 100):
            return fail(f"range: value out of bounds on debt line {i}")
        if a == b:
            return fail(f"distinctness: debt line {i} has identical people")
        if (a, b) in seen or (b, a) in seen:
            return fail(f"distinctness: repeated or reversed pair on debt line {i}")
        seen.add((a, b))

    return True, ""
