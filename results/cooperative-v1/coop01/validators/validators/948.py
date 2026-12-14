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
    if not lines:
        return False, "format: missing header"

    match = re.fullmatch(r"[ \t]*([0-9]+)[ \t]+([0-9]+)[ \t]*", lines[0])
    if match is None:
        return False, "format: expected two space-separated integers"

    def bounded_dimension(s: str) -> int:
        value = 0
        for ch in s:
            value = value * 10 + (ord(ch) - ord("0"))
            if value > 50:
                return 51
        return value

    n = bounded_dimension(match.group(1))
    m = bounded_dimension(match.group(2))
    if not 1 <= n <= 50 or not 1 <= m <= 50:
        return False, "range: n and m must be between 1 and 50"

    if len(lines) != n + 1:
        return False, "count: expected exactly n image rows"

    for i, row in enumerate(lines[1:], 1):
        if len(row) != m:
            return False, f"format: row {i} must contain exactly m letters"
        if any(ch < "a" or ch > "z" for ch in row):
            return False, f"alphabet: row {i} must contain lowercase Latin letters"

    return True, ""
