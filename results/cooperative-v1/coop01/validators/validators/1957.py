def validate(input_text: str) -> tuple[bool, str]:
    import re

    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text
    if text.endswith("\n"):
        text = text[:-1]

    lines = text.split("\n")
    if len(lines) != 2:
        return False, "format: expected exactly two lines"

    lines = [line[:-1] if line.endswith("\r") else line for line in lines]
    pattern = r"[ \t]*[0-9]+(?:[ \t]+[0-9]+)*[ \t]*"
    if any(re.fullmatch(pattern, line) is None for line in lines):
        return False, "format: expected ASCII integers separated by whitespace"

    def bounded_uint(token: str, upper: int):
        digits = token.lstrip("0") or "0"
        limit = str(upper)
        if len(digits) > len(limit) or (
            len(digits) == len(limit) and digits > limit
        ):
            return None
        return int(digits)

    first = lines[0].split()
    if len(first) != 3:
        return False, "count: expected three integers on the first line"

    n = bounded_uint(first[0], 100000)
    a = bounded_uint(first[1], 10000)
    b = bounded_uint(first[2], 10000)
    if n is None or not 1 <= n <= 100000:
        return False, "range: n must be between 1 and 100000"
    if a is None or not 1 <= a <= 10000:
        return False, "range: A must be between 1 and 10000"
    if b is None or not 1 <= b <= 10000:
        return False, "range: B must be between 1 and 10000"
    if b > a:
        return False, "order: B must not exceed A"

    sizes = lines[1].split()
    if len(sizes) != n:
        return False, "count: expected exactly n hole sizes"

    for token in sizes:
        size = bounded_uint(token, 10000)
        if size is None or not 1 <= size <= 10000:
            return False, "range: each hole size must be between 1 and 10000"

    return True, ""
