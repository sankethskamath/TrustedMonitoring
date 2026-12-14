def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"
    if any(ord(ch) > 127 for ch in input_text):
        return False, "format: non-ASCII character"

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"

    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()

    if not lines:
        return False, "format: missing dimensions"

    import re

    match = re.fullmatch(r"[ \t]*([0-9]+)[ \t]+([0-9]+)[ \t]*", lines[0])
    if match is None:
        return False, "format: expected n and m on the first line"

    def bounded_integer(digits: str) -> int:
        value = 0
        for ch in digits:
            value = min(101, value * 10 + ord(ch) - ord("0"))
        return value

    n = bounded_integer(match.group(1))
    m = bounded_integer(match.group(2))
    if not 1 <= n <= 100 or not 1 <= m <= 100:
        return False, "range: n and m must be between 1 and 100"

    if len(lines) != n + 1:
        return False, "count: expected exactly n table rows"

    for row in lines[1:]:
        if len(row) != m:
            return False, "format: each row must contain exactly m letters"
        if any(ch < "a" or ch > "z" for ch in row):
            return False, "alphabet: table rows must contain lowercase English letters"

    return True, ""
