def validate(input_text: str) -> tuple[bool, str]:
    import re

    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"

    lines = text.split("\n")
    if text.endswith("\n"):
        lines.pop()

    integer_line = re.compile(r"[ \t]*([+-]?[0-9]+)[ \t]*\Z")
    pair_line = re.compile(r"[ \t]*([+-]?[0-9]+)[ \t]+([+-]?[0-9]+)[ \t]*\Z")

    def bounded_value(token: str, upper: int):
        sign = token[0] if token[0] in "+-" else ""
        digits = token[1:] if sign else token
        normalized = digits.lstrip("0") or "0"

        if sign == "-" and normalized != "0":
            return None
        limit = str(upper)
        if len(normalized) > len(limit) or (
            len(normalized) == len(limit) and normalized > limit
        ):
            return None
        return int(normalized)

    if not lines or not integer_line.fullmatch(lines[0]):
        return False, "format: expected test count on the first line"

    t = bounded_value(integer_line.fullmatch(lines[0]).group(1), 1000)
    if t is None or t < 1:
        return False, "range: test count must be from 1 to 1000"

    if len(lines) != t + 1:
        return False, "count: expected exactly one line per test case"

    for i, line in enumerate(lines[1:], start=1):
        match = pair_line.fullmatch(line)
        if not match:
            return False, f"format: test case {i} must contain exactly two integers"
        for token in match.groups():
            value = bounded_value(token, 10**9)
            if value is None:
                return False, f"range: test case {i} values must be from 0 to 10^9"

    return True, ""
