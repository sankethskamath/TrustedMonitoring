def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"
    if text.endswith("\n"):
        text = text[:-1]

    lines = text.split("\n")
    if not lines:
        return False, "format: missing input"

    import re

    first = re.fullmatch(r"[ \t]*([0-9]+)[ \t]*", lines[0])
    if first is None:
        return False, "format: first line must contain one ASCII integer"

    n = int(first.group(1))
    if not 1 <= n <= 100:
        return False, "range: n must be between 1 and 100"
    if len(lines) != n + 2:
        return False, "count: expected a string line and exactly n parameter lines"

    s = lines[1]
    if any(ch not in "01" for ch in s):
        return False, "alphabet: state string must contain only 0 and 1"
    if len(s) != n:
        return False, "count: state string must have length n"

    pair_pattern = re.compile(r"[ \t]*([0-9]+)[ \t]+([0-9]+)[ \t]*")
    for i, line in enumerate(lines[2:], 1):
        match = pair_pattern.fullmatch(line)
        if match is None:
            return False, f"format: parameter line {i} must contain exactly two ASCII integers"
        a, b = map(int, match.groups())
        if not 1 <= a <= 5 or not 1 <= b <= 5:
            return False, f"range: parameters on line {i} must be between 1 and 5"

    return True, ""
