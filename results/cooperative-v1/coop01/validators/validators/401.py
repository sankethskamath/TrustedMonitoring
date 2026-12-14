def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"
    if text.endswith("\n"):
        text = text[:-1]

    lines = text.split("\n")
    if len(lines) != 3:
        return False, "format: expected exactly three lines"

    def parse_line(line: str):
        import re

        if re.fullmatch(r"[ \t]*[0-9]+(?:[ \t]+[0-9]+)*[ \t]*", line) is None:
            return None
        return re.findall(r"[0-9]+", line)

    first = parse_line(lines[0])
    second = parse_line(lines[1])
    third = parse_line(lines[2])
    if first is None or second is None or third is None:
        return False, "format: expected ASCII integers separated by horizontal whitespace"
    if len(first) != 2:
        return False, "count: first line must contain exactly two integers"

    def small_value(token: str) -> int:
        value = 0
        for char in token:
            value = min(10, value * 10 + ord(char) - 48)
        return value

    n, m = (small_value(token) for token in first)
    if not (1 <= n <= 9 and 1 <= m <= 9):
        return False, "range: n and m must be from 1 to 9"
    if len(second) != n or len(third) != m:
        return False, "count: digit-list lengths must match n and m"

    for tokens in (second, third):
        values = [small_value(token) for token in tokens]
        if any(not 1 <= value <= 9 for value in values):
            return False, "range: list digits must be from 1 to 9"
        if len(set(values)) != len(values):
            return False, "distinctness: digits within each list must be distinct"

    return True, ""
