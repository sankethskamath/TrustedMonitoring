import re


def validate(input_text: str) -> tuple[bool, str]:
    def fail(category: str, message: str) -> tuple[bool, str]:
        return False, f"{category}: {message}"

    if not isinstance(input_text, str):
        return fail("format", "input must be text")

    raw_lines = input_text.split("\n")
    if raw_lines[-1] == "" and input_text.endswith("\n"):
        raw_lines.pop()

    lines = []
    for i, line in enumerate(raw_lines):
        if "\r" in line:
            if i < len(raw_lines) - 1 and line.endswith("\r"):
                line = line[:-1]
            if "\r" in line:
                return fail("format", "unexpected carriage return")
        lines.append(line)

    if not lines or re.fullmatch(r"[ \t]*[+-]?[0-9]+[ \t]*", lines[0]) is None:
        return fail("format", "first line must contain one integer")

    try:
        n = int(lines[0].strip())
    except ValueError:
        return fail("range", "invalid segment count")
    if not 1 <= n <= 10**5:
        return fail("range", "segment count must be between 1 and 100000")
    if len(lines) != n + 1:
        return fail("count", "expected exactly n segment lines")

    seen = set()
    pattern = re.compile(r"[ \t]*([+-]?[0-9]+)[ \t]+([+-]?[0-9]+)[ \t]*")
    for i, line in enumerate(lines[1:], 1):
        match = pattern.fullmatch(line)
        if match is None:
            return fail("format", f"segment line {i} must contain exactly two integers")
        try:
            left, right = map(int, match.groups())
        except ValueError:
            return fail("range", f"invalid coordinate on segment line {i}")
        if not (1 <= left <= right <= 10**9):
            return fail("range", f"invalid endpoints on segment line {i}")
        pair = (left, right)
        if pair in seen:
            return fail("distinctness", "two segments coincide")
        seen.add(pair)

    return True, ""
