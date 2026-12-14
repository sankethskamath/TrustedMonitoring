def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"
    if text.endswith("\n"):
        text = text[:-1]

    lines = text.split("\n")
    if len(lines) != 2:
        return False, "format: expected exactly two lines"

    def tokens_on_line(line: str) -> list[str] | None:
        if not line or any(ch not in " \t+-0123456789" for ch in line):
            return None
        tokens = line.split()
        if not tokens or any(
            __import__("re").fullmatch(r"[+-]?[0-9]+", token) is None
            for token in tokens
        ):
            return None
        return tokens

    first = tokens_on_line(lines[0])
    if first is None or len(first) != 2:
        return False, "format: first line must contain two integers"

    def bounded_integer(token: str) -> int:
        sign = 1
        if token[0] in "+-":
            if token[0] == "-":
                sign = -1
            token = token[1:]
        digits = token.lstrip("0") or "0"
        if len(digits) > 3:
            return sign * 101
        return sign * int(digits)

    n, k = map(bounded_integer, first)
    if not 1 <= n <= 100 or not 1 <= k <= 100:
        return False, "range: n and k must be between 1 and 100"

    second = tokens_on_line(lines[1])
    if second is None:
        return False, "format: second line must contain integers"
    if len(second) != n:
        return False, "count: second line must contain exactly n integers"

    for token in second:
        value = bounded_integer(token)
        if not 1 <= value <= 100:
            return False, "range: each difficulty must be between 1 and 100"

    return True, ""
