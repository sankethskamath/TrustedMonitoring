def validate(input_text: str) -> tuple[bool, str]:
    import re

    def fail(reason: str) -> tuple[bool, str]:
        return False, reason

    if not isinstance(input_text, str):
        return fail("format: input must be text")

    lines = input_text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()

    # Accept conventional CRLF line endings, but not embedded carriage returns.
    lines = [line[:-1] if line.endswith("\r") else line for line in lines]

    integer_line = re.compile(r"[ \t]*([+-]?[0-9]+)[ \t]*")
    if not lines:
        return fail("format: missing first line")

    match = integer_line.fullmatch(lines[0])
    if match is None:
        return fail("format: first line must contain one integer")

    token = match.group(1)
    negative = token.startswith("-")
    digits = token[1:] if token[:1] in "+-" else token
    magnitude = digits.lstrip("0") or "0"
    if len(magnitude) > 6:
        return fail("range: n must be between 1 and 200000")
    n = int(magnitude)
    if negative:
        n = -n
    if not 1 <= n <= 200000:
        return fail("range: n must be between 1 and 200000")

    if len(lines) != n + 1:
        return fail("format: expected exactly n value lines")

    for index, line in enumerate(lines[1:], 1):
        match = integer_line.fullmatch(line)
        if match is None:
            return fail(f"format: line {index + 1} must contain one integer")

        token = match.group(1)
        negative = token.startswith("-")
        digits = token[1:] if token[:1] in "+-" else token
        magnitude = digits.lstrip("0") or "0"
        if magnitude == "0":
            return fail(f"range: value on line {index + 1} must be nonzero")
        if len(magnitude) > 10 or (
            len(magnitude) == 10 and magnitude > "1000000000"
        ):
            return fail(f"range: value on line {index + 1} exceeds 10^9")

    return True, ""
