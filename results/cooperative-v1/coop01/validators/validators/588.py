import re

def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()

    def parse_bounded(token: str, bound: int):
        negative = token.startswith("-")
        digits = token[1:] if negative else token
        significant = digits.lstrip("0") or "0"
        bound_text = str(bound)
        if len(significant) > len(bound_text):
            return None
        value = int(significant)
        if value > bound:
            return None
        return -value if negative else value

    if not lines or re.fullmatch(r"[ \t]*-?[0-9]+[ \t]*", lines[0]) is None:
        return False, "format: expected N on the first line"

    n_token = lines[0].strip(" \t")
    n = parse_bounded(n_token, 100)
    if n is None or n < 1:
        return False, "range: N must be between 1 and 100"

    if len(lines) != n + 1:
        return False, "count: expected exactly N coordinate lines"

    pair_pattern = re.compile(r"[ \t]*(-?[0-9]+)[ \t]+(-?[0-9]+)[ \t]*")
    for i, line in enumerate(lines[1:], 1):
        match = pair_pattern.fullmatch(line)
        if match is None:
            return False, f"format: coordinate line {i} must contain two integers"
        x = parse_bounded(match.group(1), 1_000_000)
        y = parse_bounded(match.group(2), 1_000_000)
        if x is None or y is None:
            return False, f"range: coordinate on line {i} is outside the allowed range"

    return True, ""
