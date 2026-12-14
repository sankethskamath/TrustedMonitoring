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
        return False, "format: missing first line"

    match = re.fullmatch(
        r"[ \t]*([+-]?[0-9]+)[ \t]+([+-]?[0-9]+)[ \t]+([+-]?[0-9]+)[ \t]*",
        lines[0],
    )
    if match is None:
        return False, "format: first line must contain exactly three integers"

    values = []
    for token in match.groups():
        digits = token.lstrip("+-").lstrip("0") or "0"
        if len(digits) > 10:
            return False, "range: integer outside allowed bounds"
        values.append(int(token))

    n, m, mod = values
    if not 2 <= n <= 500:
        return False, "range: n must be between 2 and 500"
    if not 0 <= m <= n:
        return False, "range: m must be between 0 and n"
    if not 2 <= mod <= 10**9:
        return False, "range: mod must be between 2 and 10^9"

    if len(lines) != m + 1:
        return False, "count: expected exactly m matrix rows"

    column_ones = [0] * n
    for i, row in enumerate(lines[1:]):
        if len(row) != n:
            return False, f"format: row {i + 1} must contain exactly n characters"
        ones = 0
        for j, char in enumerate(row):
            if char != "0" and char != "1":
                return False, f"alphabet: invalid character in row {i + 1}"
            if char == "1":
                ones += 1
                column_ones[j] += 1
        if ones != 2:
            return False, f"promise: row {i + 1} must contain exactly two ones"

    if any(count > 2 for count in column_ones):
        return False, "promise: a given column contains more than two ones"

    return True, ""
